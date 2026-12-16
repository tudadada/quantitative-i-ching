"""State-based routing with a tool-budget cap and per-step telemetry."""
from dataclasses import dataclass
from time import perf_counter
from typing import Protocol

from .pilot import ANSWER, BUDGET, COSTS, NAMES
from .planner import Decision


@dataclass(frozen=True)
class Observation:
    missing_evidence: bool
    conflict: bool
    unverified: bool
    tool_blocked: bool
    stalled: bool
    missing_primary: bool

    def encode(self) -> int:
        flags = (self.missing_evidence, self.conflict, self.unverified,
                 self.tool_blocked, self.stalled, self.missing_primary)
        if any(type(flag) is not bool for flag in flags):
            raise ValueError("Each observation flag must be a Boolean.")
        return sum(int(flag) << bit for bit, flag in enumerate(flags))


@dataclass(frozen=True)
class Usage:
    tokens: int | None = None

    def __post_init__(self):
        if self.tokens is not None and (type(self.tokens) is not int or self.tokens < 0):
            raise ValueError("Tokens must be a nonnegative integer or None.")


@dataclass(frozen=True)
class Answer:
    text: str
    citations: tuple[str, ...] = ()


class Session(Protocol):
    def observe(self) -> Observation: ...
    def perform(self, action: str) -> Usage: ...
    def answer(self) -> tuple[Answer, Usage]: ...


class Policy(Protocol):
    def decide(self, state: int, budget: int) -> Decision: ...


@dataclass
class Step:
    state: int
    action: str
    budget_before: int
    budget_after: int
    expected_utility: float | None
    options: dict[str, float]
    seconds: float
    tokens: int | None


@dataclass
class Result:
    answer: Answer
    tool_cost: int
    total_tokens: int | None
    elapsed_seconds: float
    trace: list[Step]


def run(session: Session, policy: Policy, *, budget: int = BUDGET) -> Result:
    """Route a single task. The adapter owns tool behavior and answer generation."""
    if type(budget) is not int or not 0 <= budget <= BUDGET:
        raise ValueError("Budget must be an integer in [0, 5].")
    initial_budget = budget
    trace = []
    started = perf_counter()
    while True:
        state = session.observe().encode()
        decision = policy.decide(state, budget)
        action = decision.action
        if type(action) is not int or not 0 <= action < len(COSTS):
            raise ValueError("Policy returned an unknown action.")
        cost = COSTS[action]
        if cost > budget:
            raise ValueError("Policy returned an action that exceeds the remaining budget.")
        before = perf_counter()
        if action == ANSWER:
            answer, usage = session.answer()
        else:
            usage = session.perform(NAMES[action])
        trace.append(Step(state, NAMES[action], budget, budget - cost,
                          decision.expected_utility, decision.options,
                          perf_counter() - before, usage.tokens))
        budget -= cost
        if action == ANSWER:
            tokens = [step.tokens for step in trace]
            total = sum(tokens) if all(token is not None for token in tokens) else None
            return Result(answer, initial_budget - budget, total,
                          perf_counter() - started, trace)
