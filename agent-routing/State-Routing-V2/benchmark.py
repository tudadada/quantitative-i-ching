"""Evaluate rules, myopic planning and finite-horizon planning on matched tasks."""
import argparse
import json
from pathlib import Path

import numpy as np

from pilot import ANSWER, BUDGET, COST_PENALTY, COSTS, NAMES, Document, Task, rules, train
from router import StateRouter

SCENARIOS = {"baseline": 10000, "tool_disruption": 11000, "weak_sources": 12000}


def task_fixture(scenario, identifier):
    task = Task(identifier)
    rng = np.random.default_rng(727 + identifier)
    if scenario == "tool_disruption":
        task.blocked |= rng.random() < 0.40
        task.search = [(doc, failed or rng.random() < 0.24) for doc, failed in task.search]
    if scenario == "weak_sources":
        old = Document(f"R{identifier:05d}-old", 1)
        task.search = [
            (old if doc is not None and doc.rank >= 2 and rng.random() < 0.60 else doc, failed)
            for doc, failed in task.search
        ]
    return task


def episode(scenario, identifier, decide):
    task = task_fixture(scenario, identifier)
    budget = BUDGET
    trace = []
    while True:
        state = task.state()
        decision = decide(state, budget)
        action, options = decision
        trace.append({"state": state, "budget": budget, "action": NAMES[action],
                      "expected_utilities": options})
        if action == ANSWER:
            return {"correct": int(task.answer() == task.gold), "cost": BUDGET - budget,
                    "trace": trace}
        if COSTS[action] > budget:
            raise AssertionError("Action exceeds budget.")
        task.act(action)
        budget -= COSTS[action]


def stats(items):
    correct = sum(item["correct"] for item in items)
    cost = sum(item["cost"] for item in items)
    return {"tasks": len(items), "correct": correct, "accuracy": correct / len(items),
            "mean_cost": cost / len(items), "cost_per_correct": cost / correct if correct else None}


def paired(rows, control):
    groups = []
    disagreements = 0
    for scenario in SCENARIOS:
        a = [r for r in rows if r["scenario"] == scenario and r["policy"] == "multi_step"]
        b = [r for r in rows if r["scenario"] == scenario and r["policy"] == control]
        assert [r["task"] for r in a] == [r["task"] for r in b]
        delta = np.array([
            [x["correct"] - y["correct"], x["cost"] - y["cost"],
             x["correct"] - y["correct"] - COST_PENALTY * (x["cost"] - y["cost"])]
            for x, y in zip(a, b)
        ])
        disagreements += sum(
            [step["action"] for step in x["trace"]] != [step["action"] for step in y["trace"]]
            for x, y in zip(a, b)
        )
        groups.append(delta)
    rng = np.random.default_rng(622)
    replicates = np.mean([
        group[rng.integers(0, len(group), size=(2000, len(group)))].mean(axis=1)
        for group in groups
    ], axis=0)
    average = np.concatenate(groups).mean(axis=0)
    out = {"action_path_disagreements": disagreements}
    for i, name in enumerate(("accuracy", "cost", "utility")):
        out[name] = {"delta": float(average[i]),
                     "ci95": np.quantile(replicates[:, i], [0.025, 0.975]).tolist()}
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    counts, reward = train()
    one = StateRouter(counts, reward, planning_depth=1)
    multi = StateRouter(counts, reward)
    policies = {"rules": lambda state, budget: (rules(state, budget), None)}
    for name, router in (("one_step", one), ("multi_step", multi)):
        def choose(state, budget, router=router):
            decision = router.decide(state, budget)
            return decision.action, decision.options
        policies[name] = choose
    rows = []
    for scenario, start in SCENARIOS.items():
        for task in range(start, start + 400):
            for policy, decide in policies.items():
                rows.append({"scenario": scenario, "task": task, "policy": policy,
                             **episode(scenario, task, decide)})
    summary = {
        "pooled": {policy: stats([r for r in rows if r["policy"] == policy])
                   for policy in policies},
        "scenarios": {
            scenario: {policy: stats([r for r in rows if r["policy"] == policy
                                      and r["scenario"] == scenario])
                       for policy in policies}
            for scenario in SCENARIOS
        },
        "paired_multi_step_minus": {name: paired(rows, name) for name in ("one_step", "rules")},
    }
    summary["supports_incremental_planning"] = (
        summary["paired_multi_step_minus"]["one_step"]["utility"]["ci95"][0] > 0
    )
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "episodes.jsonl").open("w", encoding="utf-8") as sink:
        for row in rows:
            sink.write(json.dumps(row, allow_nan=False) + "\n")
    payload = json.dumps(summary, indent=2, allow_nan=False)
    (args.output / "summary.json").write_text(payload + "\n", encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
