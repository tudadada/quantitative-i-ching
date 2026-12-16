"""V9 Phần B — Khối trạng thái trong bài ít dữ liệu SKAB (theo PREREGISTRATION_V9.md)."""
import itertools
import json
import os
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

SKAB = os.environ.get("SKAB_DIR", "benchmarks/data/skab")
OUT = os.environ.get("V9_OUT", "results")
os.makedirs(OUT, exist_ok=True)
COLS = ["Accelerometer1RMS", "Accelerometer2RMS", "Current", "Pressure", "Temperature", "Thermocouple", "Voltage", "Volume Flow RateRMS"]
GROUPS = {"valve1": [f"{i}.csv" for i in range(16)], "valve2": [f"{i}.csv" for i in range(4)], "other": [f"{i}.csv" for i in range(1, 15)]}
FEW = ("valve1/0.csv", "valve2/0.csv", "other/5.csv")
W = 100


def load_runs():
    runs = []
    for g, files in GROUPS.items():
        for f in files:
            p = os.path.join(SKAB, g, f)
            if not os.path.exists(p):
                continue
            df = pd.read_csv(p, sep=";")
            X = df[COLS].values.astype(float)
            y = (df["anomaly"] > 0.5).astype(int).values
            mu, sd = X[:W].mean(0), np.maximum(X[:W].std(0), 1e-6)
            Z = (X - mu) / sd
            dZ = np.r_[np.zeros((1, Z.shape[1])), np.diff(Z, axis=0)]
            rs = pd.DataFrame(Z).rolling(5, min_periods=1).std().fillna(0).values
            ze = pd.DataFrame(Z).ewm(alpha=0.45, adjust=False).mean().values
            runs.append({"id": f"{g}/{f}", "y": y[W:], "xml": np.hstack([Z, np.abs(dZ), rs])[W:], "ze": ze[W:]})
    return runs


def tern(z):
    return np.where(z < -2, -1, np.where(z > 2, 1, 0))


def partitions_332(n=8):
    idx = list(range(n))
    seen = set()
    for a in itertools.combinations(idx, 3):
        rest = [i for i in idx if i not in a]
        for b in itertools.combinations(rest, 3):
            c = tuple(i for i in rest if i not in b)
            key = frozenset([frozenset(a), frozenset(b), frozenset(c)])
            if key not in seen:
                seen.add(key)
                yield [a, b, c]


def choose_groups(Ze):
    C = np.nan_to_num(np.abs(np.corrcoef(Ze.T)), nan=1.0)
    return min(partitions_332(), key=lambda G: sum(C[i, j] for g in G for i, j in itertools.combinations(g, 2)))


def axis_vals(Ze, G):
    out = []
    for g in G:
        sub = Ze[:, list(g)]
        k = np.abs(sub).argmax(1)
        out.append(tern(sub[np.arange(len(sub)), k]))
    return np.column_stack(out)


def lattice_risk(Ctr, ytr, Cte, a=5.0):
    """r̂(c) = (Σ_i K(c,c_i) y_i + a p̄)/(Σ_i K(c,c_i) + a), K = exp(−L1). Gom theo ô duy nhất để nhanh."""
    U, inv = np.unique(Ctr, axis=0, return_inverse=True)
    inv = inv.ravel()
    n = np.bincount(inv).astype(float)
    pos = np.bincount(inv, weights=ytr)
    pbar = ytr.mean()
    Ut, invt = np.unique(Cte, axis=0, return_inverse=True)
    K = np.exp(-np.abs(Ut[:, None, :] - U[None, :, :]).sum(2))
    r = (K @ pos + a * pbar) / (K @ n + a)
    return r[invt.ravel()]


def boot_auc_diff(yrun, pa, pb, n=2000, seed=7):
    rng = np.random.default_rng(seed)
    R = len(yrun)
    obs = roc_auc_score(np.concatenate(yrun), np.concatenate(pa)) - roc_auc_score(np.concatenate(yrun), np.concatenate(pb))
    d = []
    for _ in range(n):
        s = rng.integers(0, R, R)
        y = np.concatenate([yrun[i] for i in s])
        if y.min() == y.max():
            continue
        d.append(roc_auc_score(y, np.concatenate([pa[i] for i in s])) - roc_auc_score(y, np.concatenate([pb[i] for i in s])))
    d = np.array(d)
    return obs, float(np.mean(d <= 0)), (float(np.quantile(d, .025)), float(np.quantile(d, .975)))


def main():
    runs = load_runs()
    tr = [r for r in runs if r["id"] in FEW]
    te = [r for r in runs if r["id"] not in FEW]
    Xtr = np.vstack([r["xml"] for r in tr])
    ytr = np.concatenate([r["y"] for r in tr])
    Zt = np.vstack([r["ze"] for r in tr])
    sc = StandardScaler().fit(Xtr)
    lr = LogisticRegression(C=0.05, max_iter=2000).fit(sc.transform(Xtr), ytr)
    hgb = HistGradientBoostingClassifier(random_state=42).fit(Xtr, ytr)
    G = choose_groups(Zt)
    A27tr = axis_vals(Zt, G)
    T8tr = tern(Zt)
    P = {k: [] for k in ["LogReg_xml", "HGB_xml", "Cube27", "Tern8"]}
    for r in te:
        P["LogReg_xml"].append(lr.predict_proba(sc.transform(r["xml"]))[:, 1])
        P["HGB_xml"].append(hgb.predict_proba(r["xml"])[:, 1])
        P["Cube27"].append(lattice_risk(A27tr, ytr, axis_vals(r["ze"], G)))
        P["Tern8"].append(lattice_risk(T8tr, ytr, tern(r["ze"])))
    yte = [r["y"] for r in te]
    yall = np.concatenate(yte)
    rows = [{"model": k, "AUC_pooled": roc_auc_score(yall, np.concatenate(v)),
             "AUC_mean_per_run": np.nanmean([roc_auc_score(y, p) if 0 < y.mean() < 1 else np.nan for y, p in zip(yte, v)])} for k, v in P.items()]
    tab = pd.DataFrame(rows)
    print(f"Huấn luyện: {len(tr)} lần chạy ({len(ytr)} điểm, {ytr.mean():.2%} bất thường); kiểm tra: {len(te)} lần chạy")
    print("Nhóm cảm biến chọn tự động:", [[COLS[i] for i in g] for g in G])
    print(tab.round(4).to_string(index=False))
    tests = {}
    for h, (a, b) in {"HS1": ("Cube27", "HGB_xml"), "HS2": ("Cube27", "LogReg_xml"), "HS3": ("Tern8", "HGB_xml")}.items():
        tests[h] = dict(zip(["dAUC", "p", "CI95"], boot_auc_diff(yte, P[a], P[b])))
        tests[h]["cmp"] = f"{a} vs {b}"
    order = sorted(tests, key=lambda h: tests[h]["p"])
    stop, verdict = False, {}
    for j, h in enumerate(order):
        ok = (not stop) and tests[h]["p"] < 0.05 / (3 - j) and tests[h]["dAUC"] > 0
        stop = stop or not ok
        verdict[h] = {"DAT": bool(ok)}
    print(json.dumps(tests, indent=1, default=float))
    print("KẾT LUẬN:", json.dumps(verdict, ensure_ascii=False))
    tab.to_csv(os.path.join(OUT, "v9B_scores.csv"), index=False)
    json.dump({"groups": [[COLS[i] for i in g] for g in G], "tests": tests, "verdict": verdict}, open(os.path.join(OUT, "v9B_verdict.json"), "w"), indent=1, default=float, ensure_ascii=False)


if __name__ == "__main__":
    main()
