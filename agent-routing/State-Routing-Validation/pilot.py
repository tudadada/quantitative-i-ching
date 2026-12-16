"""Compare rule, uniform-prior and one-bit-prior research-agent routing offline."""

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

ANSWER, SEARCH, VERIFY, RECOVER = range(4)
NAMES = ("answer", "search", "verify", "recover")
COSTS = (0, 1, 2, 1)
BUDGET = 5
COST_PENALTY = 0.06
STATE_COUNT = 64


@dataclass(frozen=True)
class Document:
    value: str
    rank: int


class Task:
    def __init__(self, task_id):
        rng = np.random.default_rng(621 + task_id)
        self.gold = f"R{task_id:05d}-{rng.integers(100, 1000)}"
        wrong = f"R{task_id:05d}-old"
        self.visible = []
        if rng.random() < 0.69:
            self.visible.append(Document(self.gold if rng.random() < 0.62 else wrong, 1))
        self.blocked = rng.random() < 0.22
        self.verified = False
        self.stalled = False
        self.search_index = 0
        self.verify_index = 0
        self.search = []
        self.verification = []
        for _ in range(5):
            u = rng.random()
            doc = None
            if u < 0.37:
                doc = Document(self.gold, 2)
            elif u < 0.69:
                doc = Document(self.gold if rng.random() < 0.45 else wrong, 1)
            self.search.append((doc, rng.random() < 0.13))
            self.verification.append(Document(self.gold, 3) if rng.random() < 0.61 else None)

    def state(self):
        flags = (
            not self.visible,
            len({doc.value for doc in self.visible}) > 1,
            not self.verified,
            self.blocked,
            self.stalled,
            not any(doc.rank >= 2 for doc in self.visible),
        )
        return sum(int(flag) << bit for bit, flag in enumerate(flags))

    def answer(self):
        if not self.visible:
            return ""
        return max(reversed(self.visible), key=lambda doc: doc.rank).value

    def act(self, action):
        before = (tuple(self.visible), self.verified, self.blocked)
        if action == RECOVER:
            self.blocked = False
        elif action == SEARCH and not self.blocked:
            doc, failed = self.search[self.search_index]
            self.search_index += 1
            self.blocked = failed
            if not failed and doc is not None and doc not in self.visible:
                self.visible.append(doc)
        elif action == VERIFY and not self.blocked:
            doc = self.verification[self.verify_index]
            self.verify_index += 1
            if doc is not None:
                self.verified = True
                if doc not in self.visible:
                    self.visible.append(doc)
        self.stalled = before == (tuple(self.visible), self.verified, self.blocked)


def affordable(budget):
    return [a for a in (SEARCH, VERIFY, RECOVER) if COSTS[a] <= budget]


def rules(state, budget):
    missing, conflict, unverified, blocked, stalled, weak = [
        bool(state & (1 << bit)) for bit in range(6)
    ]
    if not budget:
        return ANSWER
    if blocked:
        return RECOVER if budget >= 2 and (missing or unverified and (weak or conflict)) else ANSWER
    if not unverified or not (missing or conflict or weak):
        return ANSWER
    if budget >= 2 and (conflict or stalled):
        return VERIFY
    return SEARCH


def train():
    rng = np.random.default_rng(621)
    transitions = np.zeros((4, STATE_COUNT, STATE_COUNT))
    answers = np.zeros(STATE_COUNT)
    visits = np.zeros(STATE_COUNT)
    for task_id in range(800):
        for _ in range(3):
            task = Task(task_id)
            budget = BUDGET
            while True:
                state = task.state()
                visits[state] += 1
                answers[state] += task.answer() == task.gold
                if not budget:
                    break
                action = int(rng.choice(affordable(budget)))
                task.act(action)
                transitions[action, state, task.state()] += 1
                budget -= COSTS[action]
    return transitions, (answers + 2) / (visits + 4)


def learned(transitions, answer_rate, one_bit):
    states = np.arange(STATE_COUNT)
    if one_bit:
        prior = np.eye(STATE_COUNT) * 0.70
        for bit in range(6):
            prior[states, states ^ (1 << bit)] = 0.05
    else:
        prior = np.full((STATE_COUNT, STATE_COUNT), 0.30 / 63)
        np.fill_diagonal(prior, 0.70)
    kernel = (transitions + 6 * prior) / (transitions.sum(axis=2, keepdims=True) + 6)
    np.testing.assert_allclose(kernel.sum(axis=2), 1)
    value = np.tile(answer_rate, (BUDGET + 1, 1))
    policy = np.zeros_like(value, dtype=int)
    for budget in range(1, BUDGET + 1):
        for action in affordable(budget):
            cost = COSTS[action]
            candidate = kernel[action] @ value[budget - cost] - COST_PENALTY * cost
            better = candidate > value[budget]
            value[budget, better] = candidate[better]
            policy[budget, better] = action
    return lambda state, budget: int(policy[budget, state])


def episode(task_id, policy):
    task = Task(task_id)
    budget = BUDGET
    trace = []
    while True:
        state = task.state()
        action = policy(state, budget)
        trace.append(f"{state}:{NAMES[action]}")
        if action == ANSWER:
            return task.answer() == task.gold, BUDGET - budget, "|".join(trace)
        assert action in affordable(budget)
        task.act(action)
        budget -= COSTS[action]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    transitions, answer_rate = train()
    policies = {
        "rules": rules,
        "uniform": learned(transitions, answer_rate, False),
        "one_bit": learned(transitions, answer_rate, True),
    }
    rows = []
    utilities = {}
    report = {"training_tasks": 800, "test_tasks": 400, "models": {}, "comparisons": {}}
    for name, policy in policies.items():
        outcomes = [episode(task, policy) for task in range(10000, 10400)]
        correct = np.array([item[0] for item in outcomes])
        costs = np.array([item[1] for item in outcomes])
        utilities[name] = correct - COST_PENALTY * costs
        report["models"][name] = {
            "correct": int(correct.sum()),
            "accuracy": float(correct.mean()),
            "mean_cost": float(costs.mean()),
            "cost_per_correct": float(costs.sum() / correct.sum()) if correct.any() else None,
            "utility": float(utilities[name].mean()),
        }
        for task, (ok, cost, trace) in enumerate(outcomes, start=10000):
            rows.append((task, name, int(ok), cost, trace))
    rng = np.random.default_rng(622)
    draws = rng.integers(0, 400, size=(2000, 400))
    for name in ("rules", "uniform"):
        delta = utilities["one_bit"] - utilities[name]
        report["comparisons"][name] = {
            "delta_utility": float(delta.mean()),
            "interval95": np.quantile(delta[draws].mean(axis=1), [0.025, 0.975]).tolist(),
        }
    report["passes"] = all(
        comparison["interval95"][0] > 0 for comparison in report["comparisons"].values()
    )
    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "episodes.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["task", "policy", "correct", "cost", "state_action_trace"])
        writer.writerows(rows)
    result = json.dumps(report, indent=2, allow_nan=False)
    (args.output / "summary.json").write_text(result + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    main()
