"""Dựng H9a (nước cửa sông, seed 907) và H9b (hồi sức tích cực hiệu chỉnh cân bằng, seed 909) theo PREREGISTRATION_H9.md.

    python icsp/h9/h9_build.py --domain water
    python icsp/h9/h9_build.py --domain sepsis
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

H9 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H9))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_6 as E6  # noqa: E402
from icsp.h78 import h78_build as H78B  # noqa: E402
from icsp.router import build_handoff, route_message  # noqa: E402
from icsp.validator import assert_valid  # noqa: E402

READERS = {"J": ["J_a", "J_b"], "F": ["F_a", "F_b"], "H": ["H_a", "H_b"], "T2": ["T2_a", "T2_b"]}


def _data_dir() -> str:
    default_data = os.path.join(os.path.dirname(ROOT), "fuzzy_hypercube_platform", "benchmarks", "data")
    return os.environ.get("BENCH_DATA", default_data)


def build_water_h9(reg: dict, data_dir: str):
    df = pd.read_csv(os.path.join(data_dir, "usgs_water", "hackberry_073802512_hourly.csv"))
    for c in H78B.WATER_COLS.values():
        df[c] = df[c].ffill(limit=6)
    df["do_chg6"] = df["do_mgl"] - df["do_mgl"].shift(6)
    df["do_chg24"] = df["do_mgl"] - df["do_mgl"].shift(24)
    df["do_range24"] = df["do_mgl"].rolling(24).max() - df["do_mgl"].rolling(24).min()
    ts = pd.to_datetime(df["time"])
    for nm, v, per in [("hod", ts.dt.hour, 24.0), ("doy", ts.dt.dayofyear, 365.25)]:
        df[f"{nm}_sin"], df[f"{nm}_cos"] = np.sin(2 * np.pi * v / per), np.cos(2 * np.pi * v / per)
    do = df["do_mgl"].values
    y = np.full(len(df), np.nan)
    for i in range(len(df) - 12):
        seg = do[i + 1 : i + 13]
        if np.all(np.isfinite(seg)):
            y[i] = float(seg.min() < 5.0)
    df["y"] = y
    feats = list(H78B.WATER_COLS.values()) + ["do_chg6", "do_chg24", "do_range24", "hod_sin", "hod_cos", "doy_sin", "doy_cos"]
    ok = df[feats + ["y"]].notna().all(axis=1)
    tr = df[ok & (df["time"] < "2025-01-01")]
    sc = StandardScaler().fit(tr[feats])
    lr = LogisticRegression(C=0.2, max_iter=3000).fit(sc.transform(tr[feats]), tr["y"].astype(int))

    te_idx = df.index[ok & (df["time"] >= "2025-01-01") & (df.index >= 24)]
    rng = np.random.default_rng(907)
    pos = [i for i in te_idx if df.at[i, "y"] == 1]
    neg = [i for i in te_idx if df.at[i, "y"] == 0]
    picks = list(rng.choice(pos, 20, replace=False)) + list(rng.choice(neg, 20, replace=False))
    rng.shuffle(picks)

    cases = []
    for t in picks:
        vals = {k: float(df.at[t, c]) for k, c in H78B.WATER_COLS.items()}
        p = float(lr.predict_proba(sc.transform(df.loc[[t], feats]))[0, 1])
        net = reg["nets"][0]
        prev = {
            "water": [
                E6.encode_net(net, {k: float(df.at[s, c]) for k, c in H78B.WATER_COLS.items()})["code"]
                for s in range(t - 12, t)
            ]
        }
        j_msg = {
            "source": "USGS 073802512 Hackberry Bay (hourly)",
            "as_of": "T",
            "model": {"name": "logreg_hypoxia12h", "p_hypoxia_12h": round(p, 3)},
            "series": {
                c: [None if not np.isfinite(v) else round(float(v), 2) for v in df.loc[t - 11 : t, c].values]
                for c in H78B.WATER_COLS.values()
            },
            "units": {"do_mgl": "mg/L", "temp_c": "°C", "cond_us": "µS/cm", "ph": "", "turb_fnu": "FNU"},
            "index": [f"T-{11 - k}" if k < 11 else "T" for k in range(12)],
        }
        st = {k: H78B._state(reg, k, vals[k]) for k in H78B.WATER_COLS}
        key = {
            "t": int(t),
            "time": str(df.at[t, "time"]),
            "y": int(df.at[t, "y"]),
            "model_prob": p,
            "A1": H78B._ans(st["do"]),
            "A2": H78B._ans(st["temp"]),
            "A3": H78B._ans(st["ph"]),
            "A4": H78B._ans(st["turb"]),
            "A5": str(sum(v or 0 for v in st.values())),
        }
        model_info = {"name": "logreg_hypoxia12h", "p_event": round(p, 3), "calibrated": True}
        cases.append((key, vals, model_info, prev, j_msg, "T"))
    return cases, H78B.WATER_Q, "trạm quan trắc chất lượng nước cửa sông"


def build_sepsis_h9(reg: dict, data_dir: str):
    df = pd.read_csv(os.path.join(data_dir, "physionet2019", "icu_cohort_1500.csv")).sort_values(["patient_id", "ICULOS"]).reset_index(drop=True)
    raw = [c for c in H78B.SEPSIS_MAP.values() if c] + ["Temp", "WBC"]
    df[raw] = df.groupby("patient_id")[raw].ffill(limit=24)
    df["temp_dev"] = df["Temp"] - 37.0
    df["wbc_dev"] = df["WBC"] - 8.0
    col = {k: (v or k) for k, v in H78B.SEPSIS_MAP.items()}
    X18 = df[[col[k] for k in H78B.SEPSIS_MAP]]
    pids = sorted(df["patient_id"].unique())
    trm = df["patient_id"].isin(pids[:1000])
    base_rate = round(float(df.loc[trm, "SepsisLabel"].mean()), 4)
    med = X18[trm].median()
    Xf = pd.concat([X18.fillna(med), X18.isna().astype(float).add_suffix("_miss"), df[["ICULOS"]]], axis=1)
    sc = StandardScaler().fit(Xf[trm])
    lr = LogisticRegression(C=0.1, max_iter=5000, class_weight="balanced").fit(sc.transform(Xf[trm]), df.loc[trm, "SepsisLabel"])

    pid_first = df.groupby("patient_id").cumcount()
    te_idx = df.index[(~trm) & (pid_first >= 6)]
    rng = np.random.default_rng(909)
    pos = [i for i in te_idx if df.at[i, "SepsisLabel"] == 1]
    neg = [i for i in te_idx if df.at[i, "SepsisLabel"] == 0]
    picks = list(rng.choice(pos, 20, replace=False)) + list(rng.choice(neg, 20, replace=False))
    rng.shuffle(picks)

    cases = []
    for t in picks:
        vals = {k: (None if pd.isna(df.at[t, col[k]]) else float(df.at[t, col[k]])) for k in H78B.SEPSIS_MAP}
        p = float(lr.predict_proba(sc.transform(Xf.loc[[t]]))[0, 1])
        prev = {}
        for net in reg["nets"]:
            prev[net["id"]] = [
                E6.encode_net(net, {k: (None if pd.isna(df.at[s, col[k]]) else float(df.at[s, col[k]])) for k in H78B.SEPSIS_MAP})["code"]
                for s in range(max(t - 12, t - int(pid_first[t])), t)
            ]
        j_msg = {
            "source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)",
            "as_of": "T",
            "model": {"name": "logreg_sepsis_bal", "p_sepsis": round(p, 3)},
            "series": {
                H78B.SEPSIS_MAP[k] or ("Temp" if k == "temp_dev" else "WBC"): [
                    None if pd.isna(v) else round(float(v), 2)
                    for v in df.loc[t - 5 : t, H78B.SEPSIS_MAP[k] or ("Temp" if k == "temp_dev" else "WBC")].values
                ]
                for k in H78B.SEPSIS_MAP
            },
            "index": [f"T-{5 - k}" if k < 5 else "T" for k in range(6)],
        }
        st = {k: H78B._state(reg, k, vals[k]) for k in H78B.SEPSIS_MAP}
        cnt = {n["id"]: sum((st[a["id"]] or 0) for a in n["axes"]) for n in reg["nets"]}
        mx = max(cnt.values())
        top = [k for k, v in cnt.items() if v == mx]
        key = {
            "t": int(t),
            "patient": str(df.at[t, "patient_id"]),
            "y": int(df.at[t, "SepsisLabel"]),
            "model_prob": p,
            "A1": H78B._ans(st["map"]),
            "A2": H78B._ans(st["lactate"]),
            "A3": H78B._ans(st["resp"]),
            "A4": H78B._ans(st["plt"]),
            "A5": H78B.NET_VN[top[0]] if len(top) == 1 else "bằng nhau",
        }
        model_info = {"name": "logreg_sepsis_bal", "p_event": round(p, 3), "calibrated": True, "base_rate_train": base_rate}
        cases.append((key, vals, model_info, prev, j_msg, "T"))
    return cases, H78B.SEPSIS_Q, "bác sĩ hồi sức tích cực"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["water", "sepsis"], required=True)
    args = ap.parse_args()

    data_dir = _data_dir()
    regname = {"water": "usgs_estuary@2", "sepsis": "icu_sepsis@2"}[args.domain]
    reg = E6.load_registry(regname)
    cases, questions, role = (build_water_h9 if args.domain == "water" else build_sepsis_h9)(reg, data_dir)

    out_dir = os.path.join(H9, args.domain)
    os.makedirs(os.path.join(out_dir, "cases"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "prompts"), exist_ok=True)

    key, msgs = {}, {}
    t2_cids = []
    t1_sizes = []
    for n, (k, vals, model_info, prev, j_msg, asof) in enumerate(cases, 1):
        cid = f"S{n:02d}"
        f_msg = E6.encode(reg, vals, model=model_info, as_of=asof, prev_codes=prev, with_label=False)
        assert_valid(f_msg, reg)
        h_msg = E6.strip_body(f_msg)
        rr = route_message(f_msg, reg)
        handoff = build_handoff(f_msg, rr)
        t1_sizes.append(len(json.dumps(handoff["payload"], ensure_ascii=False)))

        k["tier1_route"] = rr["route"]
        k["tier1_action_band"] = rr["action_band"]
        k["tier1_pull_body"] = rr["pull_body"]
        k["tier1_reasons"] = rr["reasons"]
        if rr["route"] == "LLM_DEEP_INSPECT":
            t2_cids.append(cid)

        msgs[cid] = {"J": j_msg, "F": f_msg, "H": h_msg, "T2": handoff}
        key[cid] = k

    with open(os.path.join(out_dir, "cases", "answer_key.json"), "w", encoding="utf-8") as f:
        json.dump(key, f, ensure_ascii=False, indent=1, default=str)

    spec = (
        "\n\n".join(open(os.path.join(ROOT, "icsp", f"SPEC_ICSP_v{v}.md"), encoding="utf-8").read() for v in ("0.3", "0.5", "0.6"))
        + "\n\n"
        + E6.registry_card(reg)
    )
    rng = np.random.default_rng(1907 if args.domain == "water" else 1909)
    sizes, assign = {c: [] for c in ("J", "F", "H")}, {}

    for cond, readers in READERS.items():
        pool_cids = t2_cids if cond == "T2" else sorted(key)
        for rk in readers:
            order = list(rng.permutation(pool_cids))
            assign[rk] = {"cond": cond, "order": order}
            intro = [
                f"# Bộ đề H9 ({args.domain}) — bạn là Agent B ({role})",
                "Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái tại thời điểm T.",
                "Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.",
                'Trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có|không|không rõ","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}',
                "Lưu ý: C1 bắt buộc dùng thang 0–100 (ví dụ 1% ghi 1, 35% ghi 35).",
            ]
            if cond in ("F", "H", "T2"):
                intro += ["", "Thông điệp theo chuẩn ICSP v0.6 (kế thừa v0.3, v0.5). Đặc tả chuẩn:", "", spec]
                if cond == "H":
                    intro += ["", "Lưu ý: trong bộ đề này các mạng KHÔNG có khối `body` (được phép lược bớt)."]
                elif cond == "T2":
                    intro += ["", "Lưu ý: Đây là các ca vùng xám/xung đột được Router Tầng 1 chuyển lên cho bạn phân tích sâu kèm trường `handoff.reasons`."]
            intro += ["", questions]
            parts = ["\n".join(intro)]
            for cid in order:
                m = json.dumps(msgs[cid][cond], ensure_ascii=False)
                if cond in sizes:
                    sizes[cond].append(len(m))
                parts.append(f"\n---\n## Tình huống {cid}\n```json\n{m}\n```")
            with open(os.path.join(out_dir, "prompts", f"{rk}.md"), "w", encoding="utf-8") as f:
                f.write("\n".join(parts))

    size_summary = {c: float(np.mean(v)) for c, v in sizes.items()}
    size_summary["T1_T2_effective"] = float(np.mean(t1_sizes))
    with open(os.path.join(out_dir, "cases", "assignment.json"), "w", encoding="utf-8") as f:
        json.dump(assign, f, ensure_ascii=False, indent=1)
    with open(os.path.join(out_dir, "cases", "message_sizes.json"), "w", encoding="utf-8") as f:
        json.dump(size_summary, f, indent=1)

    ys = np.array([k["y"] for k in key.values()])
    ps = np.array([k["model_prob"] for k in key.values()])
    route_counts = pd.Series([k["tier1_route"] for k in key.values()]).value_counts().to_dict()
    print(f"H9 ({args.domain}) | Mô hình gửi trên 40 ca: AUC={roc_auc_score(ys, ps):.3f}, Brier={np.mean((ps - ys) ** 2):.3f}, p_mean={ps.mean():.3f}")
    print("Độ dài TB (ký tự):", {k: round(v, 1) for k, v in size_summary.items()})
    print(f"Phân luồng Tầng 1 trên 40 ca: {route_counts} (T2 đẩy LLM: {len(t2_cids)}/40)")


if __name__ == "__main__":
    main()
