import os, sys
import numpy as np, pandas as pd
ROOT = os.environ.get("PLATFORM_DIR", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from sklearn.ensemble import HistGradientBoostingClassifier as HGB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, average_precision_score
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from benchmarks.skab_benchmark import SKAB_ORDER
from benchmarks.skab_fetch import DATA_DIR, GROUPS
from benchmarks.ab_skab_v4 import _build_skab_net_v4
from core import MultiScaleFilter36V4, MultiScaleFilterV4

W = 100
runs = []
for grp in ("valve1", "valve2", "other"):
    for fname in GROUPS[grp]:
        df = pd.read_csv(os.path.join(DATA_DIR, grp, fname), sep=";")
        X = df[SKAB_ORDER].values.astype(float); y = (df["anomaly"] > 0.5).astype(int).values
        mu0 = X[:W].mean(0); sd0 = np.maximum(X[:W].std(0), 1e-6)
        Xn = (X - mu0) / sd0
        dXn = np.zeros_like(Xn); dXn[1:] = Xn[1:] - Xn[:-1]
        rs = pd.DataFrame(Xn).rolling(5, min_periods=1).std().fillna(0).values
        xml = np.hstack([Xn, np.abs(dXn), rs])
        # same EMA filter as V4 (alpha_fast=0.45) but NO fuzzy transform
        f1 = MultiScaleFilterV4(0.45, 0.04, 6); f2 = MultiScaleFilterV4(0.45, 0.04, 6)
        xf = np.zeros_like(Xn); dxf = np.zeros_like(Xn)
        for t in range(len(Xn)):
            a = f1.step(Xn[t, :4]); b = f2.step(Xn[t, 4:])
            xf[t, :4] = a["x_fast"][:4]; xf[t, 4:] = b["x_fast"][:4]
            dxf[t, :4] = a["dx_dt"][:4]; dxf[t, 4:] = b["dx_dt"][:4]
        xema = np.hstack([xf, np.abs(dxf), np.abs(xf)])
        # V4 full features
        net = _build_skab_net_v4(X[:W]); flt = MultiScaleFilter36V4(0.45, 0.04, 2)
        v4 = np.zeros((len(X), 84))
        for t in range(len(X)):
            xs, dxs, st = flt.step_flat(X[t], net.split_sizes)
            sr, mr = net.infer_network(xs, dxs, stales=st, top_k=1)
            v4[t] = net.extract_features(sr, mr, mode="full")
        sl = slice(W, None)
        runs.append(dict(id=f"{grp}/{fname}", y=y[sl], xml=xml[sl], xema=xema[sl], v4=v4[sl]))

y = np.concatenate([r["y"] for r in runs]); g = np.concatenate([np.full(len(r["y"]), i) for i, r in enumerate(runs)])
F = {k: np.vstack([r[k] for r in runs]) for k in ("xml", "xema", "v4")}
F["xml+xema"] = np.hstack([F["xml"], F["xema"]])

def lr(C=0.05): return lambda: ("lr", C)
models = {
 "LogReg  raw(xml)":        ("xml", "lr"),
 "LogReg  EMA raw (no fuzzy)": ("xema", "lr"),
 "LogReg  V4 Full 84d":     ("v4", "lr"),
 "HGB weak (author cfg) xml": ("xml", "hgb_weak"),
 "HGB default xml":         ("xml", "hgb_def"),
 "HGB default EMA raw":     ("xema", "hgb_def"),
 "HGB default xml+EMA":     ("xml+xema", "hgb_def"),
 "HGB default V4 Full":     ("v4", "hgb_def"),
}
def fit_pred(kind, Xtr, ytr, Xte):
    if kind == "lr":
        s = StandardScaler(); m = LogisticRegression(C=0.05, max_iter=600).fit(s.fit_transform(Xtr), ytr)
        return m.predict_proba(s.transform(Xte))[:, 1]
    if kind == "hgb_weak":
        m = HGB(max_depth=3, max_iter=60, learning_rate=0.05, l2_regularization=10.0, random_state=42)
    else:
        m = HGB(max_iter=200, learning_rate=0.05, random_state=42)
    return m.fit(Xtr, ytr).predict_proba(Xte)[:, 1]

few = [i for i, r in enumerate(runs) if r["id"] in ("valve1/0.csv", "valve2/0.csv", "other/5.csv")]
trf = np.isin(g, few)
print(f"{'Model':<30} | 5-fold AUC  PR    | Few-shot AUC  PR  | per-run AUC mean")
for nm, (fk, kind) in models.items():
    X = F[fk]; p = np.zeros(len(y))
    for tr, te in GroupKFold(5).split(X, y, g):
        p[te] = fit_pred(kind, X[tr], y[tr], X[te])
    pf = fit_pred(kind, X[trf], y[trf], X[~trf])
    pr_auc = [roc_auc_score(y[g == i], p[g == i]) for i in range(len(runs)) if 0 < y[g == i].mean() < 1]
    print(f"{nm:<30} | {roc_auc_score(y,p):.4f} {average_precision_score(y,p):.4f} | {roc_auc_score(y[~trf],pf):.4f} {average_precision_score(y[~trf],pf):.4f} | {np.mean(pr_auc):.4f}")
