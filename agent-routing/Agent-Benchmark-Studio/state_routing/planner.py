"""Reusable budgeted controller for the 64-state research-agent interface."""

from dataclasses import dataclass

import numpy as np

from .pilot import ANSWER, BUDGET, COST_PENALTY, COSTS, NAMES, STATE_COUNT, affordable


@dataclass(frozen=True)
class Decision:
    action: int
    expected_utility: float | None
    options: dict[str, float]


class StateRouter:
    def __init__(self, counts, answer_rates, planning_depth=BUDGET):
        counts = np.array(counts, dtype=float, copy=True)
        answer_rates = np.array(answer_rates, dtype=float, copy=True)
        if counts.shape != (len(COSTS), STATE_COUNT, STATE_COUNT):
            raise ValueError("Invalid transition-count shape.")
        if answer_rates.shape != (STATE_COUNT,):
            raise ValueError("Invalid answer-rate shape.")
        if not np.isfinite(counts).all() or (counts < 0).any():
            raise ValueError("Transition counts must be finite and nonnegative.")
        if not np.isfinite(answer_rates).all() or ((answer_rates < 0) | (answer_rates > 1)).any():
            raise ValueError("Answer rates must be in [0, 1].")
        if type(planning_depth) is not int or not 1 <= planning_depth <= BUDGET:
            raise ValueError("Planning depth must be an integer between 1 and the budget.")
        prior = np.full((STATE_COUNT, STATE_COUNT), 0.30 / (STATE_COUNT - 1))
        np.fill_diagonal(prior, 0.70)
        kernel = (counts + 6 * prior) / (counts.sum(axis=2, keepdims=True) + 6)
        values = np.broadcast_to(
            answer_rates, (planning_depth + 1, BUDGET + 1, STATE_COUNT)
        ).copy()
        options = np.full((BUDGET + 1, STATE_COUNT, len(COSTS)), np.nan)
        options[:, :, ANSWER] = answer_rates
        for depth in range(1, planning_depth + 1):
            for budget in range(1, BUDGET + 1):
                for action in affordable(budget):
                    cost = COSTS[action]
                    candidate = kernel[action] @ values[depth - 1, budget - cost]
                    candidate -= COST_PENALTY * cost
                    values[depth, budget] = np.maximum(values[depth, budget], candidate)
                    if depth == planning_depth:
                        options[budget, :, action] = candidate
        self._options = options

    def decide(self, state, budget):
        if type(state) is not int or not 0 <= state < STATE_COUNT:
            raise ValueError("State must be an integer in [0, 63].")
        if type(budget) is not int or not 0 <= budget <= BUDGET:
            raise ValueError("Budget is outside the supported range.")
        scores = self._options[budget, state]
        action = int(np.nanargmax(scores))
        return Decision(action, float(scores[action]), {
            name: float(value) for name, value in zip(NAMES, scores) if np.isfinite(value)
        })
