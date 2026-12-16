"""Bridge importing untouched core engine_v3 and shared sector macro loaders."""

import os
import sys

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CORE_PKG_DIR = os.path.join(_ROOT_DIR, "aiops_copilot_v3")
_SR_PKG_DIR = os.path.join(_ROOT_DIR, "sector_rotation_v3")
for p in (_CORE_PKG_DIR, _SR_PKG_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from core.engine_v3 import (  # noqa: E402, F401
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    MultiScaleFilter6,
    PolarityMode,
)
from tournament import compute_v3_fuzzy_matrix, perf_metrics  # noqa: E402, F401
