"""Bridge importing the untouched original v3.0 Fuzzy Hypercube core algorithm."""

import os
import sys

_SUITE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CORE_PKG_DIR = os.path.join(_SUITE_DIR, "aiops_copilot_v3")
if _CORE_PKG_DIR not in sys.path:
    sys.path.insert(0, _CORE_PKG_DIR)

from core.engine_v3 import (  # noqa: E402, F401
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    MultiScaleFilter6,
    PolarityMode,
)
