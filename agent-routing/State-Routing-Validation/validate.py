"""State representation ablation on independent, matched simulated research tasks."""
import argparse
import json
from pathlib import Path

import numpy as np

from benchmark import task_fixture
from pilot import ANSWER, BUDGET, COSTS, Task, affordable, rules

FLAGS = ("missing", "conflict", "unverified", "blocked", "stalled", "no_primary")
REPRESENTATIONS = {
    "six_flags": tuple(range(6)),
    "compact_three": (0, 2, 3),
    **{f"without_{name}": tuple(j for j in range(6) if j != i)
       for i, name in enumerate(FLAGS)},
}
SCENARIOS = ("baseline", "tool_disruption", "weak_sources")
PENALTIES = (0.02, 0.04, 0.06, 0.08, 0.10, 0.14)
UTILITY_COST = 0.06


def collect_histories():
    rng = np.random.default_rng(621)
    counts = np.zeros((len(COSTS), 64, 64))
    visits = np.zeros(64)
    correct = np.zeros(64)
    for task_id in range(800):
        for _ in range(3):
            task = Task(task_id)
            budget = BUDGET
            while True:
                state = task.state()
                visits[state] += 1
                correct[state] += task.answer() == task.gold
                if budget == 0:
                    break
                action = int(rng.choice(affordable(budget)))
                task.act(action)
                counts[action, state, task.state()] += 1
                budget -= COSTS[action]
    return counts, visits, correct


def fit_representation(histories, retained):
    counts, visits, correct = histories
    size = 1 << len(retained)
    projection = np.array([
        sum(((state >> source) & 1) << target for target, source in enumerate(retained))
        for state in range(64)
    ])
    projected = np.zeros((len(COSTS), size, size))
    for action in range(len(COSTS)):
        np.add.at(projected[action], (projection[:, None], projection[None, :]), counts[action])
    visits = np.bincount(projection, weights=visits, minlength=size)
    correct = np.bincount(projection, weights=correct, minlength=size)
    prior = np.full((size, size), 0.30 / (size - 1))
    np.fill_diagonal(prior, 0.70)
    kernel = (projected + 6 * prior) / (projected.sum(axis=2, keepdims=True) + 6)
    np.testing.assert_allclose(kernel.sum(axis=2), 1)
    return projection, kernel, (correct + 2) / (visits + 4)


def plan(model, penalty):
    projection, kernel, rates = model
    values = np.tile(rates, (BUDGET + 1, 1))
    actions = np.zeros_like(values, dtype=int)
    for budget in range(1, BUDGET + 1):
        for action in affordable(budget):
            cost = COSTS[action]
            proposed = kernel[action] @ values[budget - cost] - penalty * cost
            better = proposed > values[budget]
            values[budget, better] = proposed[better]
            actions[budget, better] = action
    return actions[:, projection]


def evaluate(table, pooled_tasks):
    rows = []
    for scenario, task_id in pooled_tasks:
        task = task_fixture(scenario, task_id)
        budget = BUDGET
        while True:
            state = task.state()
            action = rules(state, budget) if table is None else int(table[budget, state])
            if action == ANSWER:
                rows.append((int(task.answer() == task.gold), BUDGET - budget))
                break
            if COSTS[action] > budget:
                raise AssertionError("Action exceeds budget.")
            task.act(action)
            budget -= COSTS[action]
    return np.array(rows)


def summarize(rows):
    correct, cost = rows.T
    total_correct = int(correct.sum())
    return {"tasks": len(rows), "correct": total_correct, "accuracy": float(correct.mean()),
            "mean_cost": float(cost.mean()),
            "cost_per_correct": float(cost.sum() / total_correct) if total_correct else None,
            "utility": float((correct - UTILITY_COST * cost).mean())}


def split(start, per_scenario):
    return [(scenario, start + index * per_scenario + offset)
            for index, scenario in enumerate(SCENARIOS) for offset in range(per_scenario)]


def paired(a, b):
    delta = a - b
    values = np.column_stack((delta, delta[:, 0] - UTILITY_COST * delta[:, 1]))
    rng = np.random.default_rng(622)
    groups = np.split(values, len(SCENARIOS))
    draws = np.mean([
        group[rng.integers(0, len(group), size=(2000, len(group)))].mean(axis=1)
        for group in groups
    ], axis=0)
    return {
        name: {"delta": float(values[:, i].mean()),
               "ci95": np.quantile(draws[:, i], [0.025, 0.975]).tolist()}
        for i, name in enumerate(("accuracy", "cost", "utility"))
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    validation = split(20000, 300)
    test = split(30000, 600)
    histories = collect_histories()
    models = {name: fit_representation(histories, flags)
              for name, flags in REPRESENTATIONS.items()}
    choices = {}
    rows = {"rules": evaluate(None, test)}
    validation_grid = {}
    for name, model in models.items():
        candidates = {}
        for penalty in PENALTIES:
            candidates[penalty] = summarize(evaluate(plan(model, penalty), validation))
        selected = max(candidates, key=lambda penalty: (
            candidates[penalty]["utility"], -candidates[penalty]["mean_cost"], -penalty))
        choices[name] = selected
        validation_grid[name] = candidates
        print(f"{name}: selected penalty {selected}", flush=True)
    for name, model in models.items():
        rows[name] = evaluate(plan(model, choices[name]), test)
    comparison = paired(rows["six_flags"], rows["compact_three"])
    payload = {
        "selected_penalties": choices,
        "validation_grid": validation_grid,
        "test": {name: summarize(data) for name, data in rows.items()},
        "test_by_scenario": {
            scenario: {name: summarize(data[i * 600:(i + 1) * 600]) for name, data in rows.items()}
            for i, scenario in enumerate(SCENARIOS)
        },
        "six_minus_compact": comparison,
        "supports_six_flags": comparison["utility"]["ci95"][0] > 0,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    with (args.output / "task_results.csv").open("w", encoding="utf-8") as file:
        file.write("scenario,task_id,representation,correct,cost\n")
        for name, data in rows.items():
            for (scenario, task_id), (correct, cost) in zip(test, data):
                file.write(f"{scenario},{task_id},{name},{correct},{cost}\n")
    print(json.dumps({"test": payload["test"], "six_minus_compact": comparison}, indent=2))


if __name__ == "__main__":
    main()
