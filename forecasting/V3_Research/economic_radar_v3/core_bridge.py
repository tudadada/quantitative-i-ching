"""Bridge importing the untouched original v3.0 Fuzzy Hypercube core algorithm.

Per project architecture, `aiops_copilot_v3/core/engine_v3.py` remains the canonical
domain-agnostic algorithm and is never duplicated or altered inside domain packages.
"""

import os
import sys

_ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CORE_PKG_DIR = os.path.join(_ROOT_DIR, "aiops_copilot_v3")
if _CORE_PKG_DIR not in sys.path:
    sys.path.insert(0, _CORE_PKG_DIR)

from core.engine_v3 import (  # noqa: E402, F401
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    HierarchicalHypercubeNetwork,
    MultiScaleFilter6,
    MultiScaleFilter36,
    PolarityMode,
)
from core.lexicon import (  # noqa: E402, F401
    HEX_BITS_STR,
    IChingLexicon,
    SemanticLexicon,
)
