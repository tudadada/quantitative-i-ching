"""V9 Phần A — Khối trạng thái trong luân chuyển tài sản (theo PREREGISTRATION_V9.md)."""
import json
import os
import sys
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.preprocessing import StandardScaler
from scipy.stats import chi2

import audit_finance_deep_ablation as A

OUT = os.environ.get("V9_OUT", "results")
os.makedirs(OUT, exist_ok=True)


def pairings(items):
    if not items:
        yield []
        return
    a = items[0]
    for i in range(1, len(items)):
        for p in pairings(items[1:i] + items[i + 1:]):
            yield [(a, items[i])] + p


PAIRS6 = list(pairings(list(range(6))))
C27 = np.array([[x, y, z] for z in (-1, 0, 1) for y in (-1, 0, 1) for x in (-1, 0, 1)])
D27 = np.abs(C27[:, None] - C27[None]).sum(2).astype(float)
D64 = np.array([[bin(a ^ b).count("1") for b in range(64)] for a in range(64)], float)


def choose_pairing(mu_tr):
    C = np.abs(np.corrcoef(mu_tr.T))
    C = np.nan_to_num(C, nan=1.0)
    return min(PAIRS6, key=lambda P: sum(C[a, b] for a, b in P))


def cell27(mu, P):
    s = np.column_stack([(mu[:, a] + mu[:, b]) / 2 for a, b in P])
    t = np.where(s < 0.3, -1, np.where(s > 0.7, 1, 0))
    return (t[:, 0] + 1) + 3 * (t[:, 1] + 1) + 9 * (t[:, 2] + 1)


def cell64(mu):
    return ((mu > 0.5).astype(int) * (1 << np.arange(6))).sum(1)


def rate_table(cells, Y, D, a=5.0):
    """Tỷ lệ thắng làm mượt theo khối: (ncell × nasset)."""
    nc = D.shape[0]
    n = np.bincount(cells, minlength=nc).astype(float)
    K = np.exp(-D)
    pbar = Y.mean(0)
    pos = np.stack([np.bincount(cells, weights=Y[:, j], minlength=nc) for j in range(Y.shape[1])], 1)
    return (K @ pos + a * pbar) / ((K @ n)[:, None] + a)


def run_domain(name, df, macro_f, asset_feats, assets, bench_col, cube_cols, pols, extra_cols, asset_ml_cols, warmup, start_t,
               horizon=20, cost_bps=10.0):
    comps = A.extract_components(macro_f, cube_cols, pols, warmup=warmup, refit=warmup)
    C3 = comps["C3_EMA_AsymSigmoid12"]
    MU = C3[:, :6]
    n = len(df)
    prices = df[assets].values.astype(float)
    dret = np.zeros_like(prices)
    dret[1:] = prices[1:] / prices[:-1] - 1.0
    bench = df[bench_col].pct_change().fillna(0.0).values
    X_mac = macro_f[cube_cols + extra_cols].values.astype(float)
    X_ast = np.stack([asset_feats[s][asset_ml_cols].values.astype(float) for s in assets], 1)
    vol20 = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in assets], 1)
    fwd = np.full((n, len(assets)), np.nan)
    for t in range(n - horizon):
        fwd[t] = prices[t + horizon] / prices[t] - 1.0
    ew = np.nanmean(fwd, 1, keepdims=True)
    y_exc = fwd - ew
    y_win = (y_exc > 0).astype(int)
    rebal = list(range(start_t, n - horizon, horizon))
    names = ["C3", "Cube27", "Hex64", "Meta5_C3", "Meta5_Cube27", "Meta5_Hex64", "Meta_NoState"]
    segs = {k: [] for k in names}
    prevw = {k: np.zeros(len(assets)) for k in names}
    last_fit = -999
    pair_log = []
    for r, t in enumerate(rebal):
        if r == 0 or (r - last_fit) >= max(4, 240 // horizon):
            last_fit = r
            tr = np.arange(warmup, t - horizon + 1, 5)
            tr = tr[np.isfinite(fwd[tr]).all(1)]
            if len(tr) > 300:
                tr = tr[-300:]
            sc = StandardScaler().fit(C3[tr])
            Xs = sc.transform(C3[tr])
            clfs, rds = [], []
            for j in range(len(assets)):
                yj = y_win[tr, j]
                clfs.append(LogisticRegression(C=0.2, max_iter=300).fit(Xs, yj) if len(np.unique(yj)) > 1 else A._ConstProb(yj.mean()))
                Xj = np.hstack([X_mac[tr], X_ast[tr, j]])
                s2 = StandardScaler().fit(Xj)
                rds.append((s2, Ridge(alpha=150.0).fit(s2.transform(Xj), y_exc[tr, j])))
            P = choose_pairing(MU[tr])
            pair_log.append(str(P))
            T27 = rate_table(cell27(MU[tr], P), y_win[tr], D27)
            T64 = rate_table(cell64(MU[tr]), y_win[tr], D64)
        xs = sc.transform(C3[t:t + 1])
        s_c3 = np.array([float(c.predict_proba(xs)[0, 1]) for c in clfs])
        s_27 = T27[cell27(MU[t:t + 1], P)[0]]
        s_64 = T64[cell64(MU[t:t + 1])[0]]
        rr = np.array([float(rd.predict(s2.transform(np.hstack([X_mac[t], X_ast[t, j]]).reshape(1, -1)))[0]) for j, (s2, rd) in enumerate(rds)])
        sh = 0.25 * X_ast[t, :, 8] + 0.45 * X_ast[t, :, 9] + 0.30 * X_ast[t, :, 10]
        z = A._z_row
        sc_map = {"C3": s_c3, "Cube27": s_27, "Hex64": s_64,
                  "Meta5_C3": 0.40 * z(s_c3) + 0.35 * z(rr) + 0.25 * z(sh),
                  "Meta5_Cube27": 0.40 * z(s_27) + 0.35 * z(rr) + 0.25 * z(sh),
                  "Meta5_Hex64": 0.40 * z(s_64) + 0.35 * z(rr) + 0.25 * z(sh),
                  "Meta_NoState": 0.583 * z(rr) + 0.417 * z(sh)}
        rng = np.random.default_rng(t)
        for k in names:
            v = sc_map[k] + rng.normal(0, 1e-9, len(assets))  # phá hòa điểm (ô giống nhau)
            picks = np.argsort(v)[-3:]
            w = np.zeros(len(assets))
            if k.startswith("Meta"):
                iv = 1.0 / vol20[t, picks]
                w[picks] = iv / iv.sum()
            else:
                w[picks] = 1 / 3
            seg = (dret[t + 1:t + horizon + 1] @ w).copy()
            segs[k].append((t, seg, float(np.abs(w - prevw[k]).sum())))
            prevw[k] = w
    dates = df.iloc[:, 0].values

    def series(k, cost):
        out, idx = [], []
        for t, seg, turn in segs[k]:
            s = seg.copy()
            s[0] -= turn * cost / 1e4
            out.append(s)
            idx.extend(range(t + 1, t + 1 + len(s)))
        return np.concatenate(out), np.array(idx)

    R = {}
    for cost in (10.0, 20.0):
        for k in names:
            R[(k, cost)], idx = series(k, cost)
    b = np.concatenate([bench[t + 1:t + horizon + 1] for t in rebal])
    return R, b, idx, dates, pair_log


def sharpe(x):
    return float(np.mean(x) / max(np.std(x), 1e-12) * np.sqrt(252))


def stats(x):
    eq = np.cumprod(1 + x)
    dd = eq / np.maximum.accumulate(eq) - 1
    return {"CAGR%": (eq[-1] ** (252 / len(x)) - 1) * 100, "Sharpe": sharpe(x), "MaxDD%": dd.min() * 100}


def boot_dsharpe(a, b, block=250, n=2000, seed=7):
    rng = np.random.default_rng(seed)
    L = len(a)
    nb = int(np.ceil(L / block))
    obs = sharpe(a) - sharpe(b)
    d = []
    for _ in range(n):
        idx = np.concatenate([np.arange(s, s + block) % L for s in rng.integers(0, L, nb)])[:L]
        d.append(sharpe(a[idx]) - sharpe(b[idx]))
    d = np.array(d)
    return obs, float(np.mean(d <= 0)), (float(np.quantile(d, .025)), float(np.quantile(d, .975)))


def main():
    domains = {}
    sr_feat = A._import_from("sector_rotation_v3", "features")
    sr_tour = A._import_from("sector_rotation_v3", "tournament")
    df_s, mac_s, ast_s = sr_feat.load_sector_dataset()
    domains["Sector"] = run_domain("Sector", df_s, mac_s, ast_s, sr_feat.ASSETS, "SPY", sr_tour.MACRO_CUBE_COLS, sr_tour.MACRO_POLS,
                                   ["spy_ret20", "spy_ret60", "gld_tlt_rel20"], sr_tour.ASSET_ML_COLS, 252, 504)
    gl_feat = A._import_from("global_macro_rotation_v3", "features")
    gl_tour = A._import_from("global_macro_rotation_v3", "tournament")
    df_g, mac_g, ast_g = gl_feat.load_global_dataset()
    domains["Global"] = run_domain("Global", df_g, mac_g, ast_g, gl_feat.ASSETS, "SPY", gl_tour.MACRO_CUBE_COLS, gl_tour.MACRO_POLS,
                                   ["spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m", "gld_tlt_rel20", "dbc_ret20"],
                                   gl_tour.ASSET_ML_COLS, 126, 252)
    rows, tests = [], {}
    for dn, (R, b, idx, dates, plog) in domains.items():
        rows.append({"domain": dn, "model": "Benchmark SPY", **stats(b)})
        for (k, cost), x in R.items():
            rows.append({"domain": dn, "model": k, "cost_bps": cost, **stats(x)})
        hold = np.array([str(dates[i]) >= "2023-01-01" for i in idx])
        for (k, cost), x in R.items():
            if cost == 10.0:
                rows.append({"domain": dn, "model": k + " [2023+]", "cost_bps": cost, **stats(x[hold])})
        for h, (a1, b1) in {"HR1": ("Meta5_Cube27", "Meta5_C3"), "HR2": ("Cube27", "C3"), "HR3": ("Cube27", "Hex64")}.items():
            tests.setdefault(h, {})[dn] = dict(zip(["dSharpe", "p", "CI95"], boot_dsharpe(R[(a1, 10.0)], R[(b1, 10.0)])))
        pd.Series(plog).value_counts().to_csv(os.path.join(OUT, f"pairing_{dn}.csv"))
    tab = pd.DataFrame(rows)
    tab.to_csv(os.path.join(OUT, "v9A_scores.csv"), index=False)
    pd.set_option("display.width", 200)
    print(tab.round(3).to_string(index=False))
    for h in tests:
        ps = [tests[h][d]["p"] for d in tests[h]]
        tests[h]["fisher_p"] = float(chi2.sf(-2 * np.sum(np.log(np.maximum(ps, 1e-4))), 2 * len(ps)))
    order = sorted(tests, key=lambda h: tests[h]["fisher_p"])
    stop, verdict = False, {}
    for j, h in enumerate(order):
        both = all(tests[h][d]["dSharpe"] > 0 for d in ("Sector", "Global"))
        ok = (not stop) and tests[h]["fisher_p"] < 0.05 / (3 - j)
        stop = stop or not ok
        verdict[h] = {"both_positive": both, "holm_ok": ok, "DAT": bool(both and ok)}
    print(json.dumps(tests, indent=1, default=float))
    print("KẾT LUẬN:", json.dumps(verdict, ensure_ascii=False))
    json.dump({"tests": tests, "verdict": verdict}, open(os.path.join(OUT, "v9A_verdict.json"), "w"), indent=1, default=float, ensure_ascii=False)


if __name__ == "__main__":
    main()
