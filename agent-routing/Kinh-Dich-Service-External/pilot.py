"""Reproducible pilot: one-bit transition prior for service latency alerts."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

SIGNALS = ["traffic", "cpu", "queue", "memory", "dependency", "retries"]
SCENARIOS = ["gradual", "concurrent", "abrupt"]
HORIZON = 10
SLO = 250
MINUTES = 360


def simulate(run):
    rng = np.random.default_rng(621 + run)
    minutes = np.arange(MINUTES)
    load = 0.31 + 0.10 * np.sin(minutes / 25 + rng.uniform(0, 6))
    dep = np.full(MINUTES, 0.18)
    memory = 0.35 + 0.08 * np.cos(minutes / 45)
    for start in (32, 126, 220, 306):
        onset = start + rng.integers(0, 13)
        age = minutes - onset
        ramp = np.minimum(age / 19, (42 - age) / 13).clip(0, 1)
        amplitude = rng.uniform(0.35, 0.90)
        if run % 3 == 0:
            load += amplitude * ramp
        elif run % 3 == 1:
            load += 0.66 * amplitude * ramp
            dep += 0.73 * amplitude * np.roll(ramp, 5)
            memory += 0.32 * amplitude * ramp
        else:
            load += 0.27 * amplitude * ramp
            dep += 1.35 * amplitude * ((age >= 15) & (age < 29))
    queue = 0.0
    measured = []
    for t in minutes:
        traffic = max(0, load[t] + rng.normal(0, 0.07))
        cpu = max(0, 0.16 + 0.78 * traffic + 0.12 * queue + rng.normal(0, 0.07))
        dependency = max(0, dep[t] + rng.normal(0, 0.065))
        mem = max(0, memory[t] + 0.15 * queue + rng.normal(0, 0.04))
        queue = max(0, 0.81 * queue + 0.66 * (traffic - 0.54) + 0.22 * dependency
                    + rng.normal(0, 0.03))
        retries = max(0, 0.28 * dependency + 0.12 * queue + rng.normal(0, 0.05))
        latency = 47 + 75 * cpu + 110 * queue + 123 * dependency + 28 * mem
        latency = max(1, latency + rng.normal(0, 13))
        measured.append([traffic, cpu, queue, mem, dependency, retries, latency])
    frame = pd.DataFrame(measured, columns=SIGNALS + ["latency"])
    above = frame.latency.ge(SLO)
    sustained = above.rolling(3).sum().eq(3)
    frame["event"] = sustained & ~sustained.shift(fill_value=False)
    frame["target"] = np.logical_or.reduce([
        frame.event.shift(-step, fill_value=False).to_numpy()
        for step in range(1, HORIZON + 1)
    ]).astype(int)
    frame["eligible"] = ~above & (minutes >= 10) & (minutes < MINUTES - HORIZON)
    frame["run"] = run
    frame["minute"] = minutes
    frame["scenario"] = SCENARIOS[run % 3]
    return frame


def transition_features(frame, training):
    states = frame["state"].to_numpy()
    counts = np.zeros((64, 64))
    for _, group in frame.loc[training].groupby("run"):
        codes = group.state.to_numpy()
        np.add.at(counts, (codes[:-1], codes[1:]), 1)
    train_state = frame.loc[training, "state"].to_numpy()
    visits = np.bincount(train_state, minlength=64)
    exceed = np.bincount(train_state, weights=frame.loc[training, "latency"].ge(SLO),
                         minlength=64)
    risk = (exceed + 4 * exceed.sum() / visits.sum()) / (visits + 4)
    frame["local_risk"] = risk[states]
    coords = np.arange(64)
    uniform = np.full((64, 64), 0.30 / 63)
    np.fill_diagonal(uniform, 0.70)
    cube = np.eye(64) * 0.70
    for bit in range(6):
        cube[coords, coords ^ (1 << bit)] = 0.05
    for name, prior in [("uniform_risk", uniform), ("cube_risk", cube)]:
        matrix = (counts + 6 * prior) / (counts.sum(axis=1, keepdims=True) + 6)
        np.testing.assert_allclose(matrix.sum(axis=1), 1)
        future = np.zeros(64)
        for _ in range(HORIZON):
            future = matrix @ (risk + (1 - risk) * future)
        assert np.all((0 <= future) & (future <= 1 + 1e-12))
        frame[name] = future[states]


def load_telemetry(path):
    columns = ["run", "minute", "scenario", "split", "latency"] + SIGNALS
    frame = pd.read_csv(path, usecols=columns)
    if frame.empty or frame[columns].isna().any().any():
        raise ValueError("Required telemetry fields must be complete.")
    numeric = frame[["minute", "latency"] + SIGNALS].to_numpy(dtype=float)
    if not np.isfinite(numeric).all() or (frame.latency < 0).any():
        raise ValueError("Telemetry must be finite with nonnegative p95 latency.")
    if set(frame.split) != {"train", "validation", "test"}:
        raise ValueError("Declare train, validation and test splits.")
    if frame.groupby("run")[["split", "scenario"]].nunique().gt(1).any().any():
        raise ValueError("Each independent run needs a single split and scenario.")
    if frame.groupby("split").run.nunique().min() < 2:
        raise ValueError("Each split requires at least two independent runs.")

    groups = []
    for _, group in frame.groupby("run", sort=False):
        group = group.sort_values("minute").copy()
        if not np.array_equal(group.minute.to_numpy(), np.arange(len(group))):
            raise ValueError("Every run needs consecutive minutes starting at zero.")
        group["minute"] = group.minute.astype(int)
        above = group.latency.ge(SLO)
        sustained = above.rolling(3).sum().eq(3)
        group["event"] = sustained & ~sustained.shift(fill_value=False)
        group["target"] = np.logical_or.reduce([
            group.event.shift(-step, fill_value=False).to_numpy()
            for step in range(1, HORIZON + 1)
        ]).astype(int)
        group["eligible"] = ~above & group.minute.ge(10) & group.minute.lt(len(group) - HORIZON)
        groups.append(group)
    return pd.concat(groups, ignore_index=True)


def prepared_data(input_path=None):
    if input_path is None:
        frame = pd.concat([simulate(run) for run in range(72)], ignore_index=True)
        frame["split"] = np.select(
            [frame.run.lt(40), frame.run.lt(56)], ["train", "validation"], default="test"
        )
    else:
        frame = load_telemetry(input_path)
    training = frame.split.eq("train")
    raw = SIGNALS + ["latency"]
    for column in SIGNALS + ["latency"]:
        group = frame.groupby("run")[column]
        frame[f"{column}_mean"] = group.transform(lambda x: x.rolling(10).mean())
        frame[f"{column}_delta"] = frame[column] - group.shift(5)
        raw += [f"{column}_mean", f"{column}_delta"]
    thresholds = frame.loc[training, SIGNALS].quantile(0.75)
    bits = frame[SIGNALS].ge(thresholds).astype(int)
    frame["state"] = bits.to_numpy() @ (1 << np.arange(6))
    frame["active_bits"] = bits.sum(axis=1)
    previous = frame.groupby("run").state.shift(fill_value=0).to_numpy()
    frame["flipped_bits"] = [int(x).bit_count() for x in frame.state.to_numpy() ^ previous]
    transition_features(frame, training)
    static = raw + ["active_bits", "flipped_bits", "local_risk"]
    return frame, raw, static, thresholds


def score(frame, evaluation, scores, threshold):
    y = evaluation.target.to_numpy().astype(bool)
    flagged = scores >= threshold
    lookup = {(int(run), int(t)): bool(alert)
              for run, t, alert in zip(evaluation.run, evaluation.minute, flagged)}
    leads = []
    for row in frame.loc[frame.event & frame.run.isin(evaluation.run.unique())].itertuples():
        eligible = [lead for lead in range(1, HORIZON + 1)
                    if (row.run, row.minute - lead) in lookup]
        if eligible:
            leads.append(max((lead for lead in eligible
                              if lookup[row.run, row.minute - lead]), default=0))
    return {
        "ap": average_precision_score(y, scores),
        "auc": roc_auc_score(y, scores),
        "false_alert_rate": float(flagged[~y].mean()),
        "events_detected": sum(lead > 0 for lead in leads),
        "events_eligible": len(leads),
        "median_lead_if_detected": float(np.median([lead for lead in leads if lead]))
        if any(leads) else None,
    }


def paired_interval(test, a, b):
    rng = np.random.default_rng(622)
    groups = list(test.groupby("run").indices.values())
    y = test.target.to_numpy()
    samples = []
    for _ in range(400):
        ix = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        if np.unique(y[ix]).size < 2:
            continue
        samples.append(average_precision_score(y[ix], a[ix]) -
                       average_precision_score(y[ix], b[ix]))
    if len(samples) < 200:
        raise ValueError("Too few bootstrap draws with both outcome classes.")
    return np.quantile(samples, [0.025, 0.975]).tolist()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--telemetry", type=Path, help="Canonical minute-level telemetry CSV")
    args = parser.parse_args()
    frame, raw, static, thresholds = prepared_data(args.telemetry)
    train = frame.loc[frame.eligible & frame.split.eq("train")]
    validation = frame.loc[frame.eligible & frame.split.eq("validation")]
    test = frame.loc[frame.eligible & frame.split.eq("test")]
    for name, split in (("train", train), ("validation", validation), ("test", test)):
        if split.run.nunique() < 2 or split.target.nunique() < 2:
            raise ValueError(f"{name} requires at least two eligible runs and both outcome classes.")
    configurations = {
        "raw_logistic": raw, "raw_trees": raw, "state_trees": static,
        "uniform_markov": static + ["uniform_risk"], "one_bit_markov": static + ["cube_risk"],
    }
    validation_scores = {"latency": validation.latency.to_numpy()}
    test_scores = {"latency": test.latency.to_numpy()}
    for name, columns in configurations.items():
        if name == "raw_logistic":
            model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
        else:
            model = HistGradientBoostingClassifier(
                max_iter=100, max_leaf_nodes=15, learning_rate=0.08,
                l2_regularization=1, early_stopping=False, random_state=621)
        model.fit(train[columns], train.target)
        validation_scores[name] = model.predict_proba(validation[columns])[:, 1]
        test_scores[name] = model.predict_proba(test[columns])[:, 1]
    report = {
        "samples": {key: len(value) for key, value in
                    [("train", train), ("validation", validation), ("test", test)]},
        "data_mode": "external_csv" if args.telemetry else "built_in_simulation",
        "positives": int(test.target.sum()), "state_thresholds": thresholds.to_dict(),
        "models": {}, "paired_ap_intervals": {}, "scenarios": {},
    }
    predictions = test[["run", "minute", "scenario", "target", "state"]].copy()
    for name, values in test_scores.items():
        negatives = validation_scores[name][validation.target.to_numpy() == 0]
        cutoff = float(np.nextafter(np.quantile(negatives, 0.95, method="higher"), np.inf))
        result = score(frame, test, values, cutoff)
        result["cutoff"] = cutoff
        if name != "latency":
            result["brier"] = brier_score_loss(test.target, values)
        report["models"][name] = result
        predictions[name] = values
    for control in ("raw_trees", "uniform_markov"):
        report["paired_ap_intervals"][control] = paired_interval(
            test, test_scores["one_bit_markov"], test_scores[control])
    for scenario in sorted(test.scenario.unique()):
        mask = test.scenario.eq(scenario).to_numpy()
        if test.target.to_numpy()[mask].sum() == 0:
            continue
        report["scenarios"][scenario] = {
            name: average_precision_score(test.target.to_numpy()[mask], values[mask])
            for name, values in test_scores.items()
        }
    report["passes_pilot"] = all(
        interval[0] > 0 for interval in report["paired_ap_intervals"].values()
    )
    args.output.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(args.output / "predictions.csv", index=False)
    payload = json.dumps(report, indent=2, allow_nan=False)
    (args.output / "summary.json").write_text(payload + "\n", encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
