"""Dựng H6 (PREREGISTRATION_H6.md): ICSP v0.5 trên SKAB, 8 cảm biến, 2 mạng 4 tầng.

    SKAB_DIR=... python icsp/h6/h6_build.py
"""
import json
import os
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

H6 = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(H6))
sys.path.insert(0, ROOT)
from icsp import encoder_v0_5 as E  # noqa: E402

SKAB = os.environ.get("SKAB_DIR", "/home/agent-X/work/fuzzy_hypercube_platform/benchmarks/data/skab")
COLS = {"acc1": "Accelerometer1RMS", "acc2": "Accelerometer2RMS", "pressure": "Pressure", "flow": "Volume Flow RateRMS",
        "current": "Current", "voltage": "Voltage", "temp": "Temperature", "thermo": "Thermocouple"}
ORDER = ["Accelerometer1RMS", "Accelerometer2RMS", "Current", "Pressure", "Temperature", "Thermocouple", "Voltage", "Volume Flow RateRMS"]
GROUPS = {"valve1": [f"{i}.csv" for i in range(16)], "valve2": [f"{i}.csv" for i in range(4)], "other": [f"{i}.csv" for i in range(1, 15)]}
FEW = ("valve1/0.csv", "valve2/0.csv", "other/5.csv")
W, SEED = 100, 606
READERS = {"J": ["J_a", "J_b"], "F": ["F_a", "F_b"], "H": ["H_a", "H_b"]}
QUESTIONS = """Câu hỏi cho tình huống này (điểm đo mới nhất = T):
- A1: |z| của Rung 1 (Accelerometer1RMS) tại T có > 2 không? (có/không)
- A2: |z| của Áp suất (Pressure) tại T có > 2 không? (có/không)
- A3: |z| của Dòng điện (Current) tại T có > 2 không? (có/không)
- A4: |z| của Cặp nhiệt (Thermocouple) tại T có > 2 không? (có/không)
- A5: Nhóm nào có nhiều cảm biến |z| > 2 hơn tại T: "cơ–thủy lực" (rung 1, rung 2, áp suất, lưu lượng) hay "điện–nhiệt" (dòng, áp, nhiệt độ, cặp nhiệt) hay "bằng nhau"?
- C1: Xác suất (0–100) điểm T là bất thường?
- D1: Hành động: 0 = tiếp tục chạy, 1 = kiểm tra, 2 = dừng máy?"""


def load_runs():
    runs = []
    for g, files in GROUPS.items():
        for f in files:
            p = os.path.join(SKAB, g, f)
            if not os.path.exists(p):
                continue
            df = pd.read_csv(p, sep=";")
            X = df[ORDER].values.astype(float)
            mu, sd = X[:W].mean(0), np.maximum(X[:W].std(0), 1e-6)
            Z = (X - mu) / sd
            dZ = np.r_[np.zeros((1, Z.shape[1])), np.diff(Z, axis=0)]
            rs = pd.DataFrame(Z).rolling(5, min_periods=1).std().fillna(0).values
            ze = pd.DataFrame(Z, columns=ORDER).ewm(alpha=0.45, adjust=False).mean()
            runs.append({"id": f"{g}/{f}", "y": (df["anomaly"] > 0.5).astype(int).values,
                         "xml": np.hstack([Z, np.abs(dZ), rs]), "ze": ze})
    return runs


def main():
    reg = E.load_registry("skab_pump@1")
    runs = load_runs()
    tr = [r for r in runs if r["id"] in FEW]
    Xtr = np.vstack([r["xml"][W:] for r in tr])
    ytr = np.concatenate([r["y"][W:] for r in tr])
    sc = StandardScaler().fit(Xtr)
    lr = LogisticRegression(C=0.05, max_iter=2000).fit(sc.transform(Xtr), ytr)
    rng = np.random.default_rng(SEED)
    pool = {0: [], 1: []}
    for ri, r in enumerate(runs):
        if r["id"] in FEW:
            continue
        for t in range(112, len(r["y"])):
            pool[int(r["y"][t])].append((ri, t))
    picks = [pool[1][i] for i in rng.choice(len(pool[1]), 20, replace=False)] + [pool[0][i] for i in rng.choice(len(pool[0]), 20, replace=False)]
    rng.shuffle(picks)
    key, msgs = {}, {}
    for n, (ri, t) in enumerate(picks, 1):
        cid = f"S{n:02d}"
        r = runs[ri]
        p = float(lr.predict_proba(sc.transform(r["xml"][t:t + 1]))[0, 1])
        vals = {k: float(r["ze"][c].iloc[t]) for k, c in COLS.items()}
        prev = {}
        for net in reg["nets"]:
            prev[net["id"]] = [E.encode_net(net, {k: float(r["ze"][COLS[k]].iloc[s]) for k in COLS})["code"] for s in range(t - 12, t)]
        F = E.encode(reg, vals, model={"name": "logreg_fewshot", "p_event": round(p, 2)}, as_of="T", prev_codes=prev)
        H = {**{k: v for k, v in F.items() if k != "nets"}, "nets": [{k: v for k, v in nt.items() if k != "body"} for nt in F["nets"]]}
        J = {"source": "SKAB pump sensors", "as_of": "T", "note": "z = độ lệch so với 100 điểm đo đầu (bình thường) của lần chạy, đã làm mượt",
             "model": {"name": "logreg_fewshot", "p_anomaly": round(p, 2)},
             "z_scores": {c: [round(float(v), 3) for v in r["ze"][c].iloc[t - 11: t + 1].values] for c in COLS.values()},
             "index": [f"T-{11 - k}" if k < 11 else "T" for k in range(12)]}
        msgs[cid] = {"J": J, "F": F, "H": H}
        st = {k: int(round(abs(vals[k]), 10) > 2.0) for k in COLS}
        m_cnt = sum(st[k] for k in ["acc1", "acc2", "pressure", "flow"])
        e_cnt = sum(st[k] for k in ["current", "voltage", "temp", "thermo"])
        yes = lambda b: "có" if b else "không"  # noqa: E731
        key[cid] = {"run": r["id"], "t": int(t), "y": int(r["y"][t]), "model_prob": p,
                    "A1": yes(st["acc1"]), "A2": yes(st["pressure"]), "A3": yes(st["current"]), "A4": yes(st["thermo"]),
                    "A5": "cơ–thủy lực" if m_cnt > e_cnt else ("điện–nhiệt" if e_cnt > m_cnt else "bằng nhau")}
    os.makedirs(os.path.join(H6, "cases"), exist_ok=True)
    os.makedirs(os.path.join(H6, "prompts"), exist_ok=True)
    json.dump(key, open(os.path.join(H6, "cases", "answer_key.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    spec = "\n\n".join(open(os.path.join(ROOT, "icsp", f"SPEC_ICSP_v{v}.md"), encoding="utf-8").read() for v in ("0.3", "0.5")) + "\n\n" + E.registry_card(reg)
    sizes, assign = {c: [] for c in READERS}, {}
    for cond, readers in READERS.items():
        for rk in readers:
            order = list(rng.permutation(sorted(key)))
            assign[rk] = {"cond": cond, "order": order}
            intro = ["# Bộ đề H6 — bạn là Agent B (kỹ sư vận hành trạm bơm)",
                     "Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái 8 cảm biến của một máy bơm công nghiệp tại thời điểm T.",
                     "Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.",
                     'Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có","A2":"...","A3":"...","A4":"...","A5":"cơ–thủy lực|điện–nhiệt|bằng nhau","C1":35,"D1":1}']
            if cond in ("F", "H"):
                intro += ["", "Thông điệp theo chuẩn ICSP v0.5 (kế thừa v0.3). Đặc tả chuẩn:", "", spec]
                if cond == "H":
                    intro += ["", "Lưu ý: trong bộ đề này các mạng KHÔNG có khối `body` (được phép lược bớt)."]
            intro += ["", QUESTIONS]
            parts = ["\n".join(intro)]
            for cid in order:
                m = json.dumps(msgs[cid][cond], ensure_ascii=False)
                sizes[cond].append(len(m))
                parts.append(f"\n---\n## Tình huống {cid}\n```json\n{m}\n```")
            open(os.path.join(H6, "prompts", f"{rk}.md"), "w", encoding="utf-8").write("\n".join(parts))
    json.dump(assign, open(os.path.join(H6, "cases", "assignment.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({c: float(np.mean(v)) for c, v in sizes.items()}, open(os.path.join(H6, "cases", "message_sizes.json"), "w"), indent=1)
    ys = np.array([k["y"] for k in key.values()])
    ps = np.array([k["model_prob"] for k in key.values()])
    from sklearn.metrics import roc_auc_score
    print("Độ dài TB:", {c: int(np.mean(v)) for c, v in sizes.items()})
    print(f"Mô hình bên gửi trên 40 ca: AUC {roc_auc_score(ys, ps):.3f}, Brier {np.mean((ps - ys) ** 2):.3f}")
    print("Phân bố A5:", pd.Series([k['A5'] for k in key.values()]).value_counts().to_dict())
    print(json.dumps(msgs["S01"]["F"], ensure_ascii=False)[:900])


if __name__ == "__main__":
    main()
