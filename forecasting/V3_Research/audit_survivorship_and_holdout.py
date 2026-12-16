"""Final Two Pre-Publication Audits:
1. Survivorship Bias Audit on XLF Stock Selector:
   (1A) Paired Block-Bootstrap of Meta5_Lean12 / C4_Lean14 / V3_21d DIRECTLY vs Equal-Weight Top-10
        (strips out the Top-10 winner basket bias cleanly).
   (1B) Broad 22-Stock Legacy US Financials Pool (adding C, AIG, USB, PNC, BK, STT, MET, PRU, COF, KEY, ZION, RF
        from 2008-03 -> 2026-11) — includes major crisis underperformers to test if timing survives!
        (Note: fully delisted institutions e.g. LEH, SIVB, FRC are unavailable on free Yahoo Finance.)
2. Frozen Sub-Period Holdout (2023-01-01 -> 2026-11) across XLF (Top-10 & Broad-22), US Sector, & Global Macro.
"""

import importlib.util
import os
import sys
import time
from typing import Dict, List
import numpy as np
import pandas as pd
import requests
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

SUITE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(SUITE_DIR, "aiops_copilot_v3"))

from core.engine_v3 import (  # noqa: E402
    AxisBounds,
    CouplingMode,
    FuzzyHypercubeEngine,
    MultiScaleFilter6,
    PolarityMode,
)

BROAD_DIR = os.path.join(SUITE_DIR, "xlf_stock_selector_v3", "data", "broad22")
os.makedirs(BROAD_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}

LEGACY_EXTRA_12 = ["C", "AIG", "USB", "PNC", "BK", "STT", "MET", "PRU", "COF", "KEY", "ZION", "RF"]


def _import_from(folder: str, mod_name: str):
    for k in ("features", "tournament", "core_bridge"):
        sys.modules.pop(k, None)
    pkg_dir = os.path.join(SUITE_DIR, folder)
    if pkg_dir not in sys.path:
        sys.path.insert(0, pkg_dir)
    spec = importlib.util.spec_from_file_location(mod_name, os.path.join(pkg_dir, f"{mod_name}.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _z_row(v: np.ndarray) -> np.ndarray:
    return (v - v.mean()) / max(float(v.std()), 1e-6)


class _ConstProb:
    def __init__(self, p: float):
        self.p = float(p)

    def predict_proba(self, X):
        out = np.empty((len(X), 2), dtype=float)
        out[:, 1] = self.p
        out[:, 0] = 1.0 - self.p
        return out


def perf_stats(daily_rets: np.ndarray) -> Dict[str, float]:
    n = len(daily_rets)
    if n == 0:
        return {"tot": 0.0, "cagr": 0.0, "sharpe": 0.0, "mdd": 0.0}
    eq = np.cumprod(1.0 + daily_rets)
    tot = float((eq[-1] - 1.0) * 100.0)
    cagr = float((eq[-1] ** (252.0 / max(n, 1)) - 1.0) * 100.0)
    vol = float(np.std(daily_rets) * np.sqrt(252.0))
    sharpe = float((np.mean(daily_rets) * 252.0) / max(vol, 1e-9))
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    return {"tot": tot, "cagr": cagr, "sharpe": sharpe, "mdd": mdd}


def fetch_stock_cached(ticker: str, period1: int = 1104537600) -> pd.DataFrame:
    existing = os.path.join(SUITE_DIR, "xlf_stock_selector_v3", "data", f"{ticker}.csv")
    if os.path.exists(existing):
        return pd.read_csv(existing)
    out_path = os.path.join(BROAD_DIR, f"{ticker}.csv")
    if os.path.exists(out_path):
        return pd.read_csv(out_path)
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"period1": period1, "period2": int(time.time()) + 86400, "interval": "1d", "events": "history"}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        r.raise_for_status()
        res = r.json()["chart"]["result"][0]
        if "timestamp" not in res:
            return None
        ts = res["timestamp"]
    except Exception:
        return None
    quote = res["indicators"]["quote"][0]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose")
    close = adj if adj is not None else quote["close"]
    df = pd.DataFrame({"date": pd.to_datetime(ts, unit="s").strftime("%Y-%m-%d"), "close": close})
    df = df.dropna(subset=["close"]).drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)
    df.to_csv(out_path, index=False)
    return df


def paired_boot_segs(seg_a: List[np.ndarray], seg_b: List[np.ndarray], block: int = 12, n_boot: int = 1000, seed: int = 42) -> Dict:
    ra, rb = np.concatenate(seg_a), np.concatenate(seg_b)
    sa, sb = perf_stats(ra), perf_stats(rb)
    dc, ds = sa["cagr"] - sb["cagr"], sa["sharpe"] - sb["sharpe"]
    rng = np.random.default_rng(seed)
    m = len(seg_a)
    n_blk = max(1, int(np.ceil(m / block)))
    bc, bs = [], []
    for _ in range(n_boot):
        starts = rng.integers(0, max(1, m - block + 1), size=n_blk)
        idx = np.concatenate([np.arange(st, st + block) for st in starts])[:m]
        xa = perf_stats(np.concatenate([seg_a[i] for i in idx]))
        xb = perf_stats(np.concatenate([seg_b[i] for i in idx]))
        bc.append(xa["cagr"] - xb["cagr"])
        bs.append(xa["sharpe"] - xb["sharpe"])
    return {
        "dcagr": dc,
        "dcagr_ci": (float(np.quantile(bc, 0.025)), float(np.quantile(bc, 0.975))),
        "p_cagr": float(np.mean(np.array(bc) <= 0.0)),
        "dsh": ds,
        "dsh_ci": (float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))),
        "p_sh": float(np.mean(np.array(bs) <= 0.0)),
    }


def extract_lean_and_v3(macro_df: pd.DataFrame, cube_cols: List[str], pols: List[PolarityMode], warmup: int) -> Dict[str, np.ndarray]:
    X = macro_df[cube_cols].values.astype(float)
    dX = np.zeros_like(X)
    dX[1:] = X[1:] - X[:-1]
    n = len(X)
    flt = MultiScaleFilter6(0.30, 0.03)
    lean12 = np.zeros((n, 12), dtype=float)
    fuzzy45 = np.zeros((n, 45), dtype=float)
    eng, ab = None, None
    for t in range(n):
        ms = flt.step(X[t], 1.0)
        xf, dxf = ms["x_fast"], ms["dx_dt"]
        if t < warmup:
            continue
        if eng is None or (t - warmup) % warmup == 0:
            Xw, dXw = X[t - warmup : t], dX[t - warmup : t]
            m = Xw.mean(axis=0)
            s = np.maximum(Xw.std(axis=0), 1e-6)
            mr = np.maximum(np.quantile(np.abs(dXw), 0.98, axis=0) * 2.0, 1e-6)
            axes = []
            for i, (nm, pol) in enumerate(zip(cube_cols, pols)):
                if pol == PolarityMode.Symmetric:
                    lo, hi = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
                elif pol == PolarityMode.OneSidedHigh:
                    lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
                else:
                    lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
                axes.append(AxisBounds(nm, float(lo), float(hi), float(mr[i]), polarity=pol))
            ab = [(a.min_val, a.max_val, a.steepness, a.max_rate) for a in axes]
            eng = FuzzyHypercubeEngine(axes, CouplingMode.StructuralPriorBlend)
            eng.auto_tune_from_history(Xw, dXw, epochs=5)
        mu_a, vel_a = np.zeros(6), np.zeros(6)
        for i in range(6):
            lo, hi, stp, mr_i = ab[i]
            mu_a[i] = 1.0 / (1.0 + np.exp(-np.clip(stp * ((xf[i] - lo) / max(hi - lo, 1e-9) - 0.5), -30.0, 30.0)))
            vel_a[i] = float(np.clip(dxf[i] / max(mr_i, 1e-9), -1.0, 1.0))
        lean12[t] = np.concatenate([mu_a, vel_a])
        fuzzy45[t] = eng.infer(xf, dxf, top_k=1).to_feature_vector()
    return {
        "Lean12": lean12,
        "Lean14_Tension": np.hstack([lean12, fuzzy45[:, [42, 44]]]),
        "V3_21d": fuzzy45[:, list(range(0, 18)) + [42, 43, 44]],
    }


def eval_suite(
    name: str,
    df: pd.DataFrame,
    macro_f: pd.DataFrame,
    asset_feats: Dict[str, pd.DataFrame],
    assets: List[str],
    bench_col: str,
    cube_cols: List[str],
    pols: List[PolarityMode],
    extra_mkt: List[str],
    asset_ml_cols: List[str],
    warmup: int,
    start_t: int,
    top_k: int = 3,
    invvol_standalone: bool = False,
) -> None:
    print(f"\n==========================================================================================")
    print(f"{name} (N_assets={len(assets)}, Top-{top_k}, Market-Only No-CPI)")
    print(f"==========================================================================================")
    feats = extract_lean_and_v3(macro_f, cube_cols, pols, warmup=warmup)
    n = len(df)
    horizon = 20
    cost_bps = 10.0
    prices = df[assets].values.astype(float)
    daily_rets = np.zeros_like(prices)
    daily_rets[1:] = prices[1:] / prices[:-1] - 1.0
    bench_rets = df[bench_col].pct_change().fillna(0.0).values.astype(float)

    fwd_h = np.full((n, len(assets)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_h = np.full((n, 1), np.nan)
    ew_h[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
    y_exc = fwd_h - ew_h
    y_win = (y_exc > 0.0).astype(int)

    X_mac = macro_f[cube_cols + extra_mkt].values.astype(float)
    X_ast = np.stack([asset_feats[s][asset_ml_cols].values.astype(float) for s in assets], axis=1)
    vol20_mat = np.stack([asset_feats[s]["vol_20"].values.astype(float) for s in assets], axis=1)
    rebal_ts = list(range(start_t, n - horizon, horizon))

    models = ["SharpeMom", "Lean12_Only", "Lean14_Tension", "V3_21d_Only", "Meta5_Lean12", "Meta5_V3_21d"]
    segs = {m: [] for m in models}
    prev_w = {m: np.zeros(len(assets)) for m in models}
    fkeys = ["Lean12", "Lean14_Tension", "V3_21d"]
    clfs, rd_m, last_fit = {}, [], -999

    for r_idx, t in enumerate(rebal_ts):
        if r_idx == 0 or (r_idx - last_fit) >= 12:
            last_fit = r_idx
            tr_ts = np.arange(warmup, t - horizon + 1, 5)
            tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
            if len(tr_ts) > 300:
                tr_ts = tr_ts[-300:]
            clfs = {k: [] for k in fkeys}
            s_tr, sc_k = {}, {}
            for k in fkeys:
                sc = StandardScaler()
                s_tr[k] = sc.fit_transform(feats[k][tr_ts])
                sc_k[k] = sc
            rd_m = []
            for j in range(len(assets)):
                yj = y_win[tr_ts, j]
                two = len(np.unique(yj)) >= 2
                for k in fkeys:
                    clf = LogisticRegression(C=0.2, max_iter=300).fit(s_tr[k], yj) if two else _ConstProb(float(yj.mean()))
                    clfs[k].append((sc_k[k], clf))
                Xj = np.hstack([X_mac[tr_ts], X_ast[tr_ts, j]])
                scr = StandardScaler()
                rd = Ridge(alpha=150.0).fit(scr.fit_transform(Xj), y_exc[tr_ts, j])
                rd_m.append((scr, rd))

        pmap = {}
        for k in fkeys:
            xt = clfs[k][0][0].transform(feats[k][t : t + 1])
            pmap[k] = np.array([float(clfs[k][j][1].predict_proba(xt)[0, 1]) for j in range(len(assets))])
        rrd = np.array([float(rd_m[j][1].predict(rd_m[j][0].transform(np.hstack([X_mac[t], X_ast[t, j]]).reshape(1, -1)))[0]) for j in range(len(assets))])
        sh = 0.25 * X_ast[t, :, 8] + 0.45 * X_ast[t, :, 9] + 0.30 * X_ast[t, :, 10]

        smap = {
            "SharpeMom": sh,
            "Lean12_Only": pmap["Lean12"],
            "Lean14_Tension": pmap["Lean14_Tension"],
            "V3_21d_Only": pmap["V3_21d"],
            "Meta5_Lean12": 0.40 * _z_row(pmap["Lean12"]) + 0.35 * _z_row(rrd) + 0.25 * _z_row(sh),
            "Meta5_V3_21d": 0.40 * _z_row(pmap["V3_21d"]) + 0.35 * _z_row(rrd) + 0.25 * _z_row(sh),
        }
        for mname in models:
            picks = np.argsort(smap[mname])[-top_k:]
            w = np.zeros(len(assets))
            if mname.startswith("Meta5") or (invvol_standalone and mname in ("Lean12_Only", "Lean14_Tension", "V3_21d_Only")):
                iv = 1.0 / vol20_mat[t, picks]
                w[picks] = iv / iv.sum()
            else:
                w[picks] = 1.0 / top_k
            turn = float(np.abs(w - prev_w[mname]).sum())
            seg = (daily_rets[t + 1 : t + horizon + 1] @ w).copy()
            seg[0] -= turn * (cost_bps / 10000.0)
            segs[mname].append(seg)
            prev_w[mname] = w

    bench_segs = [bench_rets[t + 1 : t + horizon + 1] for t in rebal_ts]
    ew_segs = [daily_rets[t + 1 : t + horizon + 1].mean(axis=1) for t in rebal_ts]
    rebal_dates = [str(df["date"].iloc[t]) for t in rebal_ts]
    split_2023 = int(np.searchsorted(rebal_dates, "2023-01-01"))

    def print_window(label: str, sl: slice, do_boot: bool) -> None:
        print(f"\n--- {label} ({rebal_dates[sl.start]} -> {df['date'].iloc[rebal_ts[sl.stop - 1] + horizon]}, N={sl.stop - sl.start} periods) ---")
        print(f"  {'Model':<22} | {'Total%':>8} | {'CAGR%':>6} | {'Sharpe':>6} | {'MaxDD%':>7}")
        print("  " + "-" * 58)
        for bn, bs in [(f"Benchmark ({bench_col})", bench_segs[sl]), (f"Equal-Weight ({len(assets)})", ew_segs[sl])]:
            st = perf_stats(np.concatenate(bs))
            print(f"  {bn:<22} | {st['tot']:+7.1f}% | {st['cagr']:5.2f}% | {st['sharpe']:6.2f} | {st['mdd']:+6.1f}%")
        for mname in models:
            st = perf_stats(np.concatenate(segs[mname][sl]))
            print(f"  {mname:<22} | {st['tot']:+7.1f}% | {st['cagr']:5.2f}% | {st['sharpe']:6.2f} | {st['mdd']:+6.1f}%")
        if do_boot:
            print("  -- Paired Block-Bootstrap vs Equal-Weight & vs Benchmark --")
            for mname in ["Lean14_Tension", "V3_21d_Only", "Meta5_Lean12", "Meta5_V3_21d"]:
                b_ew = paired_boot_segs(segs[mname][sl], ew_segs[sl], block=min(12, max(4, (sl.stop - sl.start)//4)))
                b_bm = paired_boot_segs(segs[mname][sl], bench_segs[sl], block=min(12, max(4, (sl.stop - sl.start)//4)))
                print(
                    f"    {mname:<16} vs EW   : ΔCAGR={b_ew['dcagr']:+5.2f}% [{b_ew['dcagr_ci'][0]:+5.2f}..{b_ew['dcagr_ci'][1]:+5.2f}] p={b_ew['p_cagr']:.3f} | "
                    f"ΔSh={b_ew['dsh']:+.2f} p={b_ew['p_sh']:.3f} || vs {bench_col}: ΔCAGR={b_bm['dcagr']:+5.2f}% p={b_bm['p_cagr']:.3f}"
                )

    print_window("FULL PERIOD", slice(0, len(rebal_ts)), do_boot=True)
    print_window("FROZEN RECENT SLICE (2023-2026)", slice(split_2023, len(rebal_ts)), do_boot=True)


def build_broad22_xlf_dataset(xlf_mod):
    sr_dir = os.path.join(SUITE_DIR, "sector_rotation_v3", "data")
    df = None
    for sym in ["SPY", "XLF", "VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(sr_dir, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df = sub if df is None else df.merge(sub, on="date", how="inner" if sym in ("SPY", "XLF") else "left")

    all_22 = []
    print("Fetching/loading legacy & crisis-hit US Financial stocks...")
    for tk in list(xlf_mod.XLF_TOP10) + LEGACY_EXTRA_12:
        d = fetch_stock_cached(tk)
        if d is None or len(d) < 4000:
            print(f"  [skip] {tk:<6}: unavailable/short on Yahoo")
            continue
        all_22.append(tk)
        print(f"  {tk:<6}: {len(d):4d} rows | {d['date'].iloc[0]} -> {d['date'].iloc[-1]} | last={d['close'].iloc[-1]:.2f}")
        df = df.merge(d[["date", "close"]].rename(columns={"close": tk}), on="date", how="inner")

    df = df.sort_values("date").ffill().reset_index(drop=True)
    macro_f = pd.DataFrame({"date": df["date"]})
    macro_f["vix_lvl"] = df["VIX"]
    macro_f["vix_chg20"] = df["VIX"].diff(20)
    macro_f["curve_10y_3m"] = df["TNX"] - df["IRX"]
    macro_f["tnx_chg20"] = df["TNX"].diff(20)
    macro_f["dxy_ret20"] = df["DXY"].pct_change(20) * 100.0
    pk60 = df["SPY"].rolling(60, min_periods=1).max()
    macro_f["spy_dd60"] = (pk60 - df["SPY"]) / np.maximum(pk60, 1e-9) * 100.0
    macro_f["spy_ret20"] = df["SPY"].pct_change(20) * 100.0
    macro_f["spy_ret60"] = df["SPY"].pct_change(60) * 100.0
    macro_f["xlf_spy_rel20"] = (df["XLF"] / df["SPY"]).pct_change(20) * 100.0

    stock_feats = {}
    for tk in all_22:
        p = df[tk]
        af = pd.DataFrame({"date": df["date"]})
        af["ret_10"] = p.pct_change(10)
        af["ret_20"] = p.pct_change(20)
        af["ret_60"] = p.pct_change(60)
        af["ret_120"] = p.pct_change(120)
        af["rel_20"] = af["ret_20"] - df["XLF"].pct_change(20)
        af["rel_60"] = af["ret_60"] - df["XLF"].pct_change(60)
        af["rel_120"] = af["ret_120"] - df["XLF"].pct_change(120)
        vol20 = np.maximum(p.pct_change().rolling(20).std() * np.sqrt(252.0), 0.05)
        vol60 = np.maximum(p.pct_change().rolling(60).std() * np.sqrt(252.0), 0.05)
        af["vol_20"] = vol20
        af["sharpe_20"] = af["ret_20"] / (vol20 * np.sqrt(20.0 / 252.0))
        af["sharpe_60"] = af["ret_60"] / (vol60 * np.sqrt(60.0 / 252.0))
        af["sharpe_120"] = af["ret_120"] / (vol60 * np.sqrt(120.0 / 252.0))
        pk = p.rolling(60, min_periods=1).max()
        af["dd_60"] = (pk - p) / np.maximum(pk, 1e-9)
        ma50, ma200 = p.rolling(50).mean(), p.rolling(200).mean()
        af["ma_z50"] = (p - ma50) / (ma50 * vol20 * np.sqrt(50.0 / 252.0))
        af["ma_z200"] = (p - ma200) / (ma200 * vol60 * np.sqrt(200.0 / 252.0))
        stock_feats[tk] = af

    valid = pd.Series(True, index=df.index)
    for c in ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60", "xlf_spy_rel20"]:
        valid &= macro_f[c].notna()
    for tk in all_22:
        valid &= stock_feats[tk]["ma_z200"].notna()
    s_idx = int(np.where(valid)[0][0])
    df = df.iloc[s_idx:].reset_index(drop=True)
    macro_f = macro_f.iloc[s_idx:].reset_index(drop=True)
    for tk in all_22:
        stock_feats[tk] = stock_feats[tk].iloc[s_idx:].reset_index(drop=True)
    return df, macro_f, stock_feats, all_22


def main() -> None:
    xlf = _import_from("xlf_stock_selector_v3", "run_xlf_selector")
    xlf_cube = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
    xlf_pols = [PolarityMode.OneSidedHigh, PolarityMode.OneSidedHigh, PolarityMode.OneSidedLow, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]

    # 1A. Original Top-10 XLF vs Equal-Weight Top-10 & 2023-2026
    df_x, mac_x, stk_x = xlf.load_xlf_dataset()
    eval_suite(
        "1A. XLF TOP-10 SELECTOR (Debiased Check Directly vs EW-10)",
        df_x, mac_x, stk_x, xlf.XLF_TOP10, "XLF", xlf_cube, xlf_pols,
        ["spy_ret20", "spy_ret60", "xlf_spy_rel20"], xlf.STOCK_ML_COLS, warmup=252, start_t=504, top_k=3, invvol_standalone=True,
    )

    # 1B. Broad 22-Stock Legacy US Financials Pool (Survivorship Stress Test)
    df_b, mac_b, stk_b, all_22 = build_broad22_xlf_dataset(xlf)
    eval_suite(
        "1B. BROAD 22-STOCK US FINANCIALS (Incl. C, AIG, KEY, ZION, RF, MET, PRU...)",
        df_b, mac_b, stk_b, all_22, "XLF", xlf_cube, xlf_pols,
        ["spy_ret20", "spy_ret60", "xlf_spy_rel20"], xlf.STOCK_ML_COLS, warmup=252, start_t=504, top_k=5, invvol_standalone=True,
    )

    # 2. US Sector Rotation (Full + 2023-2026)
    sr_feat = _import_from("sector_rotation_v3", "features")
    sr_tour = _import_from("sector_rotation_v3", "tournament")
    df_s, mac_s, ast_s = sr_feat.load_sector_dataset()
    eval_suite(
        "2. US SECTOR ROTATION",
        df_s, mac_s, ast_s, sr_feat.ASSETS, "SPY", sr_tour.MACRO_CUBE_COLS, sr_tour.MACRO_POLS,
        ["spy_ret20", "spy_ret60", "gld_tlt_rel20"], sr_tour.ASSET_ML_COLS, warmup=252, start_t=504, top_k=3, invvol_standalone=False,
    )

    # 3. Global Multi-Asset Rotation (Full + 2023-2026)
    gl_feat = _import_from("global_macro_rotation_v3", "features")
    gl_tour = _import_from("global_macro_rotation_v3", "tournament")
    df_g, mac_g, ast_g = gl_feat.load_global_dataset()
    eval_suite(
        "3. GLOBAL MULTI-ASSET MACRO ROTATION",
        df_g, mac_g, ast_g, gl_feat.ASSETS, "SPY", gl_tour.MACRO_CUBE_COLS, gl_tour.MACRO_POLS,
        ["spy_dd60", "lqd_ief_rel20", "tnx_chg20", "curve_10y3m", "gld_tlt_rel20", "dbc_ret20"],
        gl_tour.ASSET_ML_COLS, warmup=126, start_t=252, top_k=3, invvol_standalone=False,
    )


if __name__ == "__main__":
    main()
