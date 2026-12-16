"""Run latest Paired Diagnostic Report (Raw Numbers + V3.5 Structural Risk Archetype) for US, CA, GB, DE."""

from analyzer import format_paired_diagnostic, run_macro_analyzer
from evaluate_macro_analyzer import load_oecd, load_us_full


def main() -> None:
    print("=== V3.5 NON-DILUTING MACROECONOMIC RISK ANALYZER — LATEST READINGS ===\n")
    us = run_macro_analyzer(load_us_full())
    print(format_paired_diagnostic(us.iloc[-1], "US"))
    print()
    for cc in ["CA", "GB", "DE"]:
        df = run_macro_analyzer(load_oecd(cc))
        print(format_paired_diagnostic(df.iloc[-1], cc))
        print()


if __name__ == "__main__":
    main()
