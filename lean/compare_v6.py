"""Compare the Lean table with the actual V6 _prior() matrix."""

import argparse
import csv
import os
from pathlib import Path
import subprocess
import sys


V6_DIR = "Fuzzy_IChing_V6_HaoDong_QueBien"
MODEL = Path(__file__).with_name("Hexagram.lean")


def reference_flip(code, line):
    bits = [(code // (2 ** index)) % 2 for index in range(6)]
    bits[line] = 1 - bits[line]
    return sum(bit * 2 ** index for index, bit in enumerate(bits))


def emit_lean(lean):
    subprocess.run([lean, str(MODEL)], check=True)
    result = subprocess.run(
        [lean, "--run", str(MODEL)], check=True, capture_output=True, text=True
    )
    table = {}
    for row in csv.reader(result.stdout.splitlines()):
        code, line, changed = map(int, row)
        if (code, line) in table:
            raise ValueError(f"Duplicate Lean output for {code}, {line}")
        table[code, line] = changed
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--python-only", action="store_true")
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    sys.dont_write_bytecode = True
    sys.path.insert(0, os.fspath(args.project.resolve() / V6_DIR))

    import numpy as np
    from v6_features import _prior

    prior = _prior()
    if prior.shape != (64, 64):
        raise ValueError(f"Unexpected V6 prior shape: {prior.shape}")
    cases = {(code, line) for code in range(64) for line in range(6)}
    table = (
        {case: reference_flip(*case) for case in cases}
        if args.python_only
        else emit_lean(args.lean)
    )
    if table.keys() != cases:
        raise ValueError("The output must cover each of the 384 input pairs exactly once.")

    rows = []
    mismatches = []
    for code in range(64):
        expected_neighbors = set()
        for line in range(6):
            changed = table[code, line]
            expected_neighbors.add(changed)
            weight = prior[code, changed] if 0 <= changed < 64 else None
            matched = (
                changed == reference_flip(code, line)
                and changed != code
                and weight is not None
                and np.isclose(weight, 0.05, rtol=0, atol=1e-12)
            )
            rows.append((code, line + 1, changed, weight, bool(matched)))
            if not matched:
                mismatches.append(f"case {rows[-1]}")

        actual_neighbors = set(np.flatnonzero(prior[code])) - {code}
        if actual_neighbors != expected_neighbors:
            mismatches.append(f"quẻ {code}: sai tập quẻ lân cận")
        if not np.isclose(prior[code, code], 0.70, rtol=0, atol=1e-12):
            mismatches.append(f"quẻ {code}: sai trọng số giữ nguyên")
        if not np.isclose(prior[code].sum(), 1, rtol=0, atol=1e-12):
            mismatches.append(f"quẻ {code}: hàng không có tổng 1")

    if args.csv:
        with args.csv.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(["hexagram_code", "line_1_to_6", "changed_code", "v6_weight", "match"])
            writer.writerows(rows)

    mode = "Python reference (Lean not executed)" if args.python_only else "Lean 4"
    print(f"{mode}: {sum(row[-1] for row in rows)}/384 cases matched V6.")
    for mismatch in mismatches:
        print(mismatch, file=sys.stderr)
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
