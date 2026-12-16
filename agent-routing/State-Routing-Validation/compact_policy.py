"""Load a frozen compact policy conforming to the research-agent SDK interface."""
import json
from pathlib import Path

from pilot import BUDGET, COSTS
from router import Decision

BITS = (0, 2, 3)


class CompactPolicy:
    def __init__(self, path):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if data.get("retained_bits") != list(BITS) or data.get("action_costs") != list(COSTS):
            raise ValueError("Policy metadata does not match the SDK state and costs.")
        table = data["actions"]
        if len(table) != BUDGET + 1 or any(len(row) != 8 for row in table):
            raise ValueError("Expected a 6 by 8 action table.")
        for budget, row in enumerate(table):
            if any(type(action) is not int or not 0 <= action < len(COSTS)
                   or COSTS[action] > budget for action in row):
                raise ValueError("Action table contains an invalid or unaffordable action.")
        self._table = table

    def decide(self, state, budget):
        if type(state) is not int or not 0 <= state < 64:
            raise ValueError("State must be an integer in [0, 63].")
        if type(budget) is not int or not 0 <= budget <= BUDGET:
            raise ValueError("Budget outside supported range.")
        reduced = sum(((state >> source) & 1) << target for target, source in enumerate(BITS))
        return Decision(self._table[budget][reduced], None, {})
