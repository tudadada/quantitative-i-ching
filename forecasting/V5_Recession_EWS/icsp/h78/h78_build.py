"""Dựng H7 (nước, 5 chỉ số) và H8 (hồi sức, 18 chỉ số) theo PREREGISTRATION_H7_H8.md.

    python icsp/h78/h78_build.py --domain water
    python icsp/h78/h78_build.py --domain sepsis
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

H78 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H78))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_5 as E  # noqa: E402

DATA = os.environ.get("BENCH_DATA", "/home/agent-X/work/fuzzy_hypercube_platform/benchmarks/data")
READERS = {"J": ["J_a", "J_b"], "F": ["F_a", "F_b"], "H": ["H_a", "H_b"]}
yes = lambda b: "có" if b else "không"  # noqa: E731


def _state(reg, aid, v):
    ax = next(a for n in reg["nets"] for a in n["axes"] if a["id"] == aid)
    if v is None or not np.isfinite(v):
        return None
    return int(E.margin(ax, round(float(v), 10)) > 0)


def _ans(st):
    return "không rõ" if st is None else yes(st)


# ---------------- H7: nước cửa sông ----------------
WATER_COLS = {"do": "do_mgl", "temp": "temp_c", "cond": "cond_us", "ph": "ph", "turb": "turb_fnu"}
WATER_Q = """Câu hỏi cho tình huống này (giờ đo mới nhất = T):
- A1: Oxy hòa tan tại T có < 6 mg/L không? (có/không/không rõ)
- A2: Nhiệt độ nước tại T có > 30 °C không? (có/không/không rõ)
- A3: pH tại T có < 7.8 không? (có/không/không rõ)
- A4: Độ đục tại T có > 50 FNU không? (có/không/không rõ)
- A5: Tại T có bao nhiêu chỉ số (trong 5: oxy < 6, nhiệt độ > 30, độ dẫn > 35000, pH < 7.8, độ đục > 50) đang vượt ngưỡng? (số 0–5)
- C1: Xác suất (0–100) xảy ra thiếu oxy cấp tính (oxy thấp nhất < 5 mg/L) trong 12 giờ tới?
- D1: Hành động: 0 = giám sát bình thường, 1 = tăng tần suất giám sát / chuẩn bị sục khí, 2 = cảnh báo khẩn thiếu oxy?"""


def build_water(reg):
    df = pd.read_csv(os.path.join(DATA, "usgs_water", "hackberry_073802512_hourly.csv"))
    for c in WATER_COLS.values():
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
        seg = do[i + 1:i + 13]
        if np.all(np.isfinite(seg)):
            y[i] = float(seg.min() < 5.0)
    df["y"] = y
    feats = list(WATER_COLS.values()) + ["do_chg6", "do_chg24", "do_range24", "hod_sin", "hod_cos", "doy_sin", "doy_cos"]
    ok = df[feats + ["y"]].notna().all(axis=1)
    tr = df[ok & (df["time"] < "2025-01-01")]
    sc = StandardScaler().fit(tr[feats])
    lr = LogisticRegression(C=0.2, max_iter=3000).fit(sc.transform(tr[feats]), tr["y"].astype(int))
    te_idx = df.index[ok & (df["time"] >= "2025-01-01") & (df.index >= 24)]
    rng = np.random.default_rng(707)
    pos = [i for i in te_idx if df.at[i, "y"] == 1]
    neg = [i for i in te_idx if df.at[i, "y"] == 0]
    picks = list(rng.choice(pos, 20, replace=False)) + list(rng.choice(neg, 20, replace=False))
    rng.shuffle(picks)
    cases = []
    for t in picks:
        vals = {k: float(df.at[t, c]) for k, c in WATER_COLS.items()}
        p = float(lr.predict_proba(sc.transform(df.loc[[t], feats]))[0, 1])
        net = reg["nets"][0]
        prev = {"water": [E.encode_net(net, {k: float(df.at[s, c]) for k, c in WATER_COLS.items()})["code"] for s in range(t - 12, t)]}
        J = {"source": "USGS 073802512 Hackberry Bay (hourly)", "as_of": "T", "model": {"name": "logreg_hypoxia12h", "p_hypoxia_12h": round(p, 2)},
             "series": {c: [None if not np.isfinite(v) else round(float(v), 2) for v in df.loc[t - 11:t, c].values] for c in WATER_COLS.values()},
             "units": {"do_mgl": "mg/L", "temp_c": "°C", "cond_us": "µS/cm", "ph": "", "turb_fnu": "FNU"},
             "index": [f"T-{11 - k}" if k < 11 else "T" for k in range(12)]}
        st = {k: _state(reg, k, vals[k]) for k in WATER_COLS}
        key = {"t": int(t), "time": df.at[t, "time"], "y": int(df.at[t, "y"]), "model_prob": p,
               "A1": _ans(st["do"]), "A2": _ans(st["temp"]), "A3": _ans(st["ph"]), "A4": _ans(st["turb"]),
               "A5": str(sum(v or 0 for v in st.values()))}
        cases.append((key, vals, p, prev, J, "logreg_hypoxia12h", "T"))
    return cases, WATER_Q, "trạm quan trắc chất lượng nước cửa sông", "Sxx", "giờ"


# ---------------- H8: hồi sức tích cực ----------------
SEPSIS_MAP = {"map": "MAP", "sbp": "SBP", "resp": "Resp", "hr": "HR", "temp_dev": None, "o2sat": "O2Sat",
              "lactate": "Lactate", "creat": "Creatinine", "plt": "Platelets", "bili": "Bilirubin_total", "wbc_dev": None, "glucose": "Glucose",
              "ph": "pH", "hco3": "HCO3", "be": "BaseExcess", "paco2": "PaCO2", "fio2": "FiO2", "bun": "BUN"}
SEPSIS_Q = """Câu hỏi cho tình huống này (giờ mới nhất = T):
- A1: Huyết áp trung bình MAP tại T có < 65 mmHg không? (có/không/không rõ)
- A2: Lactate tại T có > 2 mmol/L không? (có/không/không rõ)
- A3: Nhịp thở tại T có > 22 lần/phút không? (có/không/không rõ)
- A4: Tiểu cầu tại T có < 150 nghìn/µL không? (có/không/không rõ)
- A5: Nhóm nào có nhiều chỉ số vượt ngưỡng nhất tại T: "sinh hiệu" (MAP<65, SBP<100, thở>22, mạch>90, |thân nhiệt−37|>1, SpO2<92), "xét nghiệm tạng" (lactate>2, creatinine>1.2, tiểu cầu<150, bilirubin>1.2, |bạch cầu−8|>4, đường huyết>140), "khí máu – điện giải" (pH<7.35, HCO3<22, kiềm dư<−2, PaCO2<32, FiO2>0.4, BUN>20), hay "bằng nhau"?
- C1: Xác suất (0–100) bệnh nhân đang ở giai đoạn sepsis (trong vòng 6 giờ trước khởi phát hoặc đã khởi phát) tại T?
- D1: Hành động: 0 = theo dõi thường quy, 1 = đánh giá sepsis / làm thêm xét nghiệm, 2 = khởi động phác đồ sepsis ngay?"""
NET_VN = {"vital": "sinh hiệu", "organ": "xét nghiệm tạng", "gas": "khí máu – điện giải"}


def build_sepsis(reg):
    df = pd.read_csv(os.path.join(DATA, "physionet2019", "icu_cohort_1500.csv")).sort_values(["patient_id", "ICULOS"]).reset_index(drop=True)
    raw = [c for c in SEPSIS_MAP.values() if c] + ["Temp", "WBC"]
    df[raw] = df.groupby("patient_id")[raw].ffill(limit=24)
    df["temp_dev"] = df["Temp"] - 37.0
    df["wbc_dev"] = df["WBC"] - 8.0
    col = {k: (v or k) for k, v in SEPSIS_MAP.items()}
    X18 = df[[col[k] for k in SEPSIS_MAP]]
    pids = sorted(df["patient_id"].unique())
    trm = df["patient_id"].isin(pids[:1000])
    med = X18[trm].median()
    Xf = pd.concat([X18.fillna(med), X18.isna().astype(float).add_suffix("_miss"), df[["ICULOS"]]], axis=1)
    sc = StandardScaler().fit(Xf[trm])
    lr = LogisticRegression(C=0.1, max_iter=5000).fit(sc.transform(Xf[trm]), df.loc[trm, "SepsisLabel"])
    pid_first = df.groupby("patient_id").cumcount()
    te_idx = df.index[(~trm) & (pid_first >= 6)]
    rng = np.random.default_rng(808)
    pos = [i for i in te_idx if df.at[i, "SepsisLabel"] == 1]
    neg = [i for i in te_idx if df.at[i, "SepsisLabel"] == 0]
    picks = list(rng.choice(pos, 20, replace=False)) + list(rng.choice(neg, 20, replace=False))
    rng.shuffle(picks)
    cases = []
    for t in picks:
        vals = {k: (None if pd.isna(df.at[t, col[k]]) else float(df.at[t, col[k]])) for k in SEPSIS_MAP}
        p = float(lr.predict_proba(sc.transform(Xf.loc[[t]]))[0, 1])
        prev = {}
        for net in reg["nets"]:
            prev[net["id"]] = [E.encode_net(net, {k: (None if pd.isna(df.at[s, col[k]]) else float(df.at[s, col[k]])) for k in SEPSIS_MAP})["code"]
                               for s in range(max(t - 12, t - int(pid_first[t])), t)]
        J = {"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T",
             "model": {"name": "logreg_sepsis", "p_sepsis": round(p, 3)},
             "series": {SEPSIS_MAP[k] or ("Temp" if k == "temp_dev" else "WBC"): [None if pd.isna(v) else round(float(v), 2)
                        for v in df.loc[t - 5:t, SEPSIS_MAP[k] or ("Temp" if k == "temp_dev" else "WBC")].values] for k in SEPSIS_MAP},
             "index": [f"T-{5 - k}" if k < 5 else "T" for k in range(6)]}
        st = {k: _state(reg, k, vals[k]) for k in SEPSIS_MAP}
        cnt = {n["id"]: sum((st[a["id"]] or 0) for a in n["axes"]) for n in reg["nets"]}
        mx = max(cnt.values())
        top = [k for k, v in cnt.items() if v == mx]
        key = {"t": int(t), "patient": df.at[t, "patient_id"], "y": int(df.at[t, "SepsisLabel"]), "model_prob": p,
               "A1": _ans(st["map"]), "A2": _ans(st["lactate"]), "A3": _ans(st["resp"]), "A4": _ans(st["plt"]),
               "A5": NET_VN[top[0]] if len(top) == 1 else "bằng nhau"}
        cases.append((key, vals, p, prev, J, "logreg_sepsis", "T"))
    return cases, SEPSIS_Q, "bác sĩ hồi sức tích cực", "Sxx", "giờ"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", choices=["water", "sepsis"], required=True)
    a = ap.parse_args()
    regname = {"water": "usgs_estuary@1", "sepsis": "icu_sepsis@1"}[a.domain]
    reg = E.load_registry(regname)
    cases, QUESTIONS, role, _, _ = (build_water if a.domain == "water" else build_sepsis)(reg)
    OUT = os.path.join(H78, a.domain)
    os.makedirs(os.path.join(OUT, "cases"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "prompts"), exist_ok=True)
    key, msgs = {}, {}
    for n, (k, vals, p, prev, J, mname, asof) in enumerate(cases, 1):
        cid = f"S{n:02d}"
        F = E.encode(reg, vals, model={"name": mname, "p_event": round(p, 3)}, as_of=asof, prev_codes=prev)
        H = {**{kk: v for kk, v in F.items() if kk != "nets"}, "nets": [{kk: v for kk, v in nt.items() if kk != "body"} for nt in F["nets"]]}
        msgs[cid] = {"J": J, "F": F, "H": H}
        key[cid] = k
    json.dump(key, open(os.path.join(OUT, "cases", "answer_key.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
    spec = "\n\n".join(open(os.path.join(ROOT, "icsp", f"SPEC_ICSP_v{v}.md"), encoding="utf-8").read() for v in ("0.3", "0.5")) + "\n\n" + E.registry_card(reg)
    rng = np.random.default_rng(99 if a.domain == "water" else 98)
    sizes, assign = {c: [] for c in READERS}, {}
    for cond, readers in READERS.items():
        for rk in readers:
            order = list(rng.permutation(sorted(key)))
            assign[rk] = {"cond": cond, "order": order}
            intro = [f"# Bộ đề — bạn là Agent B ({role})",
                     "Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái tại thời điểm T.",
                     "Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.",
                     'Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có|không|không rõ","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}']
            if cond in ("F", "H"):
                intro += ["", "Thông điệp theo chuẩn ICSP v0.5.1 (kế thừa v0.3). Đặc tả chuẩn:", "", spec]
                if cond == "H":
                    intro += ["", "Lưu ý: trong bộ đề này các mạng KHÔNG có khối `body` (được phép lược bớt)."]
            intro += ["", QUESTIONS]
            parts = ["\n".join(intro)]
            for cid in order:
                m = json.dumps(msgs[cid][cond], ensure_ascii=False)
                sizes[cond].append(len(m))
                parts.append(f"\n---\n## Tình huống {cid}\n```json\n{m}\n```")
            open(os.path.join(OUT, "prompts", f"{rk}.md"), "w", encoding="utf-8").write("\n".join(parts))
    json.dump(assign, open(os.path.join(OUT, "cases", "assignment.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({c: float(np.mean(v)) for c, v in sizes.items()}, open(os.path.join(OUT, "cases", "message_sizes.json"), "w"), indent=1)
    ys = np.array([k["y"] for k in key.values()])
    ps = np.array([k["model_prob"] for k in key.values()])
    print(a.domain, "Độ dài TB:", {c: int(np.mean(v)) for c, v in sizes.items()})
    print(f"Mô hình bên gửi trên 40 ca: AUC {roc_auc_score(ys, ps):.3f}, Brier {np.mean((ps - ys) ** 2):.3f}, p TB {ps.mean():.3f}")
    print("A5:", pd.Series([k['A5'] for k in key.values()]).value_counts().to_dict(),
          "| A1–A4 'không rõ':", sum(k[q] == 'không rõ' for k in key.values() for q in ['A1', 'A2', 'A3', 'A4']))
    print(json.dumps(msgs["S01"]["F"], ensure_ascii=False)[:600])


if __name__ == "__main__":
    main()
