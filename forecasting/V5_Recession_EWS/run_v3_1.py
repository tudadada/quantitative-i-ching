"""Chạy V3.1 trên Canada, Anh, Đức (kiểm định thật, ngoài mẫu) và Mỹ (trong mẫu, tham khảo).

    python run_v3_1.py
"""

import os
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from v5.v3_1 import evaluate, make_features, run_engine  # noqa: E402
from v5.evaluate import block_bootstrap_auc  # noqa: E402

DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "results")
RULES = {"V3.1": "v31_alarm_lag1", "C1 đảo ngược 18 tháng": "c1_alarm_lag1", "C2 spread < 0.40": "c2_alarm_lag1"}


def load_oecd(cc: str) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(DATA, "oecd", f"{cc}.csv"), dtype={"ym": str})
    d["ym"] = d["ym"].str.slice(0, 4) + "-" + d["ym"].str.slice(4, 6)
    return d


def _m(name: str) -> pd.DataFrame:
    d = pd.read_csv(os.path.join(DATA, f"{name}.csv"))
    d.columns = ["date", "val"]
    d["val"] = pd.to_numeric(d["val"], errors="coerce")
    d["ym"] = d["date"].str.slice(0, 7)
    return d.dropna().groupby("ym", as_index=False)["val"].mean().rename(columns={"val": name})


def load_us() -> pd.DataFrame:
    m = _m("GS10").merge(_m("TB3MS"), on="ym").merge(_m("CPIAUCSL"), on="ym").merge(_m("BAA10YM"), on="ym").merge(_m("USREC"), on="ym")
    m = m.sort_values("ym").reset_index(drop=True)
    return pd.DataFrame({"ym": m["ym"], "long": m["GS10"], "short": m["TB3MS"],
                         "cpi_yoy": m["CPIAUCSL"].pct_change(12) * 100.0, "rec": m["USREC"], "baa": m["BAA10YM"]})


def main() -> None:
    all_rows, auc_rows = [], []
    for cc, df, tag in [("CA", load_oecd("CA"), "NGOÀI MẪU"), ("GB", load_oecd("GB"), "NGOÀI MẪU"),
                        ("DE", load_oecd("DE"), "NGOÀI MẪU"), ("US", load_us(), "trong mẫu")]:
        out = run_engine(make_features(df))
        out.to_csv(os.path.join(OUT, f"v31_series_{cc}.csv"), index=False)
        rows = evaluate(out, RULES, cc)
        for r in rows:
            r["sample"] = tag
        all_rows += rows
        ev = out[out["y"].notna() & (out["rec"] == 0) & out["v31_risk_lag1"].notna() & out["neg_spread_lag1"].notna()]
        for name, col in [("V3.1 risk", "v31_risk_lag1"), ("−spread", "neg_spread_lag1")]:
            auc, ci = block_bootstrap_auc(ev["y"].values.astype(int), ev[col].values)
            auc_rows.append({"country": cc, "sample": tag, "indicator": name, "AUC": auc, "CI95_lo": ci[0], "CI95_hi": ci[1], "n": len(ev)})

    tab = pd.DataFrame(all_rows)
    tab.to_csv(os.path.join(OUT, "v31_alarm_by_country.csv"), index=False)
    pd.DataFrame(auc_rows).to_csv(os.path.join(OUT, "v31_auc.csv"), index=False)
    show = ["country", "sample", "rule", "detected", "n_recessions", "median_lead_months", "false_alarm_months_per_decade", "leads"]
    print("=== Theo từng nước ===")
    print(tab[show].round(1).to_string(index=False))

    oos = tab[tab["sample"] == "NGOÀI MẪU"].groupby("rule").agg(
        detected=("detected", "sum"), n=("n_recessions", "sum"), fa=("false_alarm_months", "sum"), yrs=("eval_years", "sum"))
    oos["detect_rate"] = oos["detected"] / oos["n"]
    oos["fa_per_decade"] = oos["fa"] / oos["yrs"] * 10.0
    oos.to_csv(os.path.join(OUT, "v31_pooled_oos.csv"))
    print("\n=== GỘP 3 NƯỚC (ngoài mẫu) ===")
    print(oos[["detected", "n", "detect_rate", "fa_per_decade"]].round(3).to_string())
    v, c2 = oos.loc["V3.1"], oos.loc["C2 spread < 0.40"]
    ok = (v["detect_rate"] >= c2["detect_rate"]) and (v["fa_per_decade"] < c2["fa_per_decade"])
    print(f"\nQuy tắc quyết định (tiền đăng ký): V3.1 {'ĐẠT — cải tiến thật' if ok else 'KHÔNG ĐẠT'} so với C2")
    print("\n=== AUC ===")
    print(pd.DataFrame(auc_rows).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
