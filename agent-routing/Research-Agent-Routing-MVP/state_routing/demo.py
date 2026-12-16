"""Offline demonstration with matched research fixtures; no LLM calls."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from .pilot import NAMES, RECOVER, SEARCH, VERIFY, Task, rules, train
from .planner import Decision, StateRouter
from .sdk import Answer, Observation, Usage, run

ACTIONS = {"search": SEARCH, "verify": VERIFY, "recover": RECOVER}


class Rules:
    def decide(self, state, budget):
        return Decision(rules(state, budget), None, {})


class Fixture:
    def __init__(self, task_id):
        self.task = Task(task_id)

    def observe(self):
        state = self.task.state()
        return Observation(*(bool(state & (1 << bit)) for bit in range(6)))

    def perform(self, action):
        self.task.act(ACTIONS[action])
        return Usage(0)

    def answer(self):
        text = self.task.answer()
        citations = tuple(
            f"fixture-doc-{i}" for i, doc in enumerate(self.task.visible) if doc.value == text
        )
        return Answer(text, citations), Usage(0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("demo-results"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    counts, answer_rates = train()
    policies = {"rules": Rules(), "planner": StateRouter(counts, answer_rates)}
    totals = {}
    with (args.output / "traces.jsonl").open("w", encoding="utf-8") as trace:
        for name, policy in policies.items():
            correct = cost = 0
            for task in range(10000, 10400):
                adapter = Fixture(task)
                result = run(adapter, policy)
                matched = result.answer.text == adapter.task.gold
                correct += matched
                cost += result.tool_cost
                trace.write(json.dumps({"task": task, "policy": name, "correct": matched,
                                        **asdict(result)}) + "\n")
            totals[name] = {
                "tasks": 400, "correct": correct, "tool_cost": cost,
                "cost_per_correct": cost / correct if correct else None,
            }
    report = {"source": "synthetic_fixture", "llm_calls": 0, "models": totals}
    (args.output / "summary.json").write_text(json.dumps(report, indent=2) + "\n",
                                             encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
