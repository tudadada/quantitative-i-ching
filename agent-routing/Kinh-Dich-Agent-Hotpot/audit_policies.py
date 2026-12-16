"""Enumerate frozen policies and audit identifiability in the HotpotQA runner."""
import json

from pilot import BUDGET, NAMES, STATE_COUNT, learned, train


def audit():
    counts, rates = train()
    uniform = learned(counts, rates, False)
    one_bit = learned(counts, rates, True)
    differences = []
    allowed_cells = 0
    for budget in range(BUDGET + 1):
        for state in range(STATE_COUNT):
            allowed = not bool(state & (1 << 3))
            allowed_cells += allowed
            a, b = uniform(state, budget), one_bit(state, budget)
            if a != b:
                differences.append({
                    "state": state,
                    "budget": budget,
                    "tool_blocked": not allowed,
                    "uniform": NAMES[a],
                    "one_bit": NAMES[b],
                })
    return {
        "policy_cells": STATE_COUNT * (BUDGET + 1),
        "cells_with_tool_unblocked": allowed_cells,
        "differences": differences,
        "different_when_unblocked": sum(not row["tool_blocked"] for row in differences),
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
