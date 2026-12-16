"""Check Lean's exact transition weights against matrices produced by V6 add_i2."""

import argparse
import csv
from fractions import Fraction
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

SEQUENCE = [0, 1, 63, 63, 0, 3, 3, 1, 0]
ALPHAS = [(6, 1), (1, 2), (7, 3)]
TOLERANCE = 1e-12


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--lean", default="lean")
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(args.project.resolve() / "Fuzzy_IChing_V6_HaoDong_QueBien"))

    import numpy as np
    import pandas as pd
    import v6_features as v6

    model = Path(__file__).with_name("Transition.lean")
    output = subprocess.check_output([args.lean, "--run", str(model)], text=True)
    inputs = pd.DataFrame({
        f"mu_{name}": [(code >> line) & 1 for code in SEQUENCE]
        for line, name in enumerate(v6.HAO_COLS)
    })
    expected = {}
    for A, B in ALPHAS:
        matrices = []

        def capture(matrix):
            matrices.append(matrix.copy())
            return np.zeros(64)

        with patch.object(v6, "hit_prob", side_effect=capture):
            result = v6.add_i2(inputs, alpha=float(Fraction(A, B)))
        if result["hex_l12"].tolist() != SEQUENCE or len(matrices) != len(SEQUENCE):
            raise ValueError("Unexpected V6 encoding or transition count.")
        expected[A, B] = matrices

    seen = set()
    max_error = 0.0
    for row in csv.reader(output.splitlines()):
        A, B, t, a, b, numerator, denominator = map(int, row)
        key = (A, B, t, a, b)
        if key in seen or not (0 <= t < len(SEQUENCE) and 0 <= a < 64 and 0 <= b < 64):
            raise ValueError(f"Invalid or duplicate Lean row: {key}")
        seen.add(key)
        exact = float(Fraction(numerator, denominator))
        error = abs(exact - expected[A, B][t][a, b])
        if not error <= TOLERANCE:
            raise ValueError(f"Mismatch at {key}: error={error}")
        max_error = max(max_error, error)
    count = len(ALPHAS) * len(SEQUENCE) * 64 * 64
    if len(seen) != count:
        raise ValueError(f"Expected {count} entries, got {len(seen)}.")
    print(f"{count}/{count} entries matched; max absolute error {max_error:.3g}; tolerance {TOLERANCE:.0e}")


if __name__ == "__main__":
    main()
