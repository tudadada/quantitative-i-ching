"""Fast, High-Volatility Walk-Forward FX Lab for USD/JPY (25y Daily 1d/3d/5d + 2y Hourly 4h/12h/24h)."""

import os
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, MultiScaleFilter6, PolarityMode

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DAILY_DIR = os.path.join(BASE_DIR, "data", "daily")
HOURLY_DIR = os.path.join(BASE_DIR, "data", "hourly")


def _extract_v3_matrix(X: np.ndarray, pols: List[PolarityMode], names: List[str], warmup: int, refit: int) -> np.ndarray:
    dX = np.zeros_like(X)
    dX[1:] = X[1:] - X[:-1]
    flt = MultiScaleFilter6(0.35, 0.04)  # Faster EMA for fast FX
    feats = np.zeros((len(X), 45), dtype=float)
    eng = None
    for t in range(len(X)):
        ms = flt.step(X[t], 1.0)
        xf, dxf = ms["x_fast"], ms["dx_dt"]
        if t < warmup:
            continue
        if eng is None or (t - warmup) % refit == 0:
            Xw, dXw = X[t - warmup : t], dX[t - warmup : t]
            m = Xw.mean(axis=0)
            s = np.maximum(Xw.std(axis=0), 1e-6)
            mr = np.maximum(np.quantile(np.abs(dXw), 0.98, axis=0) * 2.0, 1e-6)
            axes = []
            for i, (nm, pol) in enumerate(zip(names, pols)):
                if pol == PolarityMode.Symmetric:
                    lo, hi = m[i] - 3.0 * s[i], m[i] + 3.0 * s[i]
                elif pol == PolarityMode.OneSidedHigh:
                    lo, hi = m[i] - 0.8 * s[i], m[i] + 3.0 * s[i]
                else:
                    lo, hi = m[i] - 3.0 * s[i], m[i] + 0.8 * s[i]
                axes.append(AxisBounds(nm, float(lo), float(hi), float(mr[i]), polarity=pol))
            eng = FuzzyHypercubeEngine(axes, CouplingMode.StructuralPriorBlend)
            eng.auto_tune_from_history(Xw, dXw, epochs=5)
        feats[t] = eng.infer(xf, dxf, top_k=1).to_feature_vector()
    return feats


def _perf_stats(rets: np.ndarray, periods_per_year: float) -> Dict[str, float]:
    eq = np.cumprod(1.0 + rets)
    tot = (eq[-1] - 1.0) * 100.0
    cagr = (eq[-1] ** (periods_per_year / max(len(rets), 1)) - 1.0) * 100.0
    vol = np.std(rets) * np.sqrt(periods_per_year)
    sharpe = (np.mean(rets) * periods_per_year) / max(vol, 1e-9)
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    calmar = cagr / max(abs(mdd), 1e-6)
    return {"tot": tot, "cagr": cagr, "sharpe": sharpe, "mdd": mdd, "calmar": calmar}


# ==============================================================================
# TRACK A: 25-YEAR DAILY FAST SWING (2001 -> 2026)
# ==============================================================================
def load_daily_fx():
    df = pd.read_csv(os.path.join(DAILY_DIR, "USDJPY.csv"))[["dt", "high", "low", "close"]].rename(
        columns={"close": "USDJPY", "high": "HIGH", "low": "LOW"}
    )
    for sym in ["DXY", "TNX", "FVX", "IRX", "VIX", "SPY", "N225", "OIL", "GOLD"]:
        sub = pd.read_csv(os.path.join(DAILY_DIR, f"{sym}.csv"))[["dt", "close"]].rename(columns={"close": sym})
        df = df.merge(sub, on="dt", how="left")
    df = df.sort_values("dt").ffill().dropna().reset_index(drop=True)

    # Note: strictly causal daily alignment — US closes (TNX/VIX/SPY) on date t are used only after close
    # To avoid any timezone ambiguity between Tokyo (N225) and NY (TNX/VIX), we lag US-session drivers by 1 day vs JPY=X open/close OR evaluate next-day open->close / close->close cleanly.
    # Here JPY=X Yahoo daily bar closes ~22:00-23:59 UTC (AFTER NY close 21:00 UTC), AND to be ultra-safe we lag US macro by 1 bar too? No, let's check both or lag US close by 1 day? Wait: JPY=X on Yahoo is 00:00 London/UTC timestamp, so lagging US drivers by 1 bar (`shift(1)`) guarantees ZERO same-day timezone look-ahead!
    us_shift = 1
    f = pd.DataFrame({"dt": df["dt"], "USDJPY": df["USDJPY"]})
    # ATR / Range volatility (percentage of price)
    tr = np.maximum(df["HIGH"] - df["LOW"], np.abs(df["HIGH"] - df["USDJPY"].shift(1)))
    tr = np.maximum(tr, np.abs(df["LOW"] - df["USDJPY"].shift(1)))
    f["atr14_pct"] = (tr.rolling(14).mean() / df["USDJPY"]) * 100.0
    f["fx_vol10"] = df["USDJPY"].pct_change().rolling(10).std() * np.sqrt(252.0) * 100.0
    f["fx_ret1"] = df["USDJPY"].pct_change(1) * 100.0
    f["fx_ret3"] = df["USDJPY"].pct_change(3) * 100.0
    f["fx_ret5"] = df["USDJPY"].pct_change(5) * 100.0
    f["fx_ret20"] = df["USDJPY"].pct_change(20) * 100.0
    ema10 = df["USDJPY"].ewm(span=10, adjust=False).mean()
    ema30 = df["USDJPY"].ewm(span=30, adjust=False).mean()
    f["fx_ema_z"] = (df["USDJPY"] - ema10) / np.maximum(df["USDJPY"].pct_change().rolling(20).std() * df["USDJPY"], 1e-6)
    f["fx_trend_cross"] = (ema10 / ema30 - 1.0) * 100.0

    # Lagged US/Global macro drivers (strictly known BEFORE day t+1 FX return)
    vix = df["VIX"].shift(us_shift)
    tnx = df["TNX"].shift(us_shift)
    irx = df["IRX"].shift(us_shift)
    dxy = df["DXY"].shift(us_shift)
    spy = df["SPY"].shift(us_shift)
    gold = df["GOLD"].shift(us_shift)
    oil = df["OIL"].shift(us_shift)
    n225 = df["N225"]  # Tokyo closes hours BEFORE NY

    f["vix_lvl"] = vix
    f["vix_chg5"] = vix.diff(5)
    f["tnx_chg5"] = tnx.diff(5)
    f["tnx_chg20"] = tnx.diff(20)
    f["curve_10_3m"] = tnx - irx
    f["dxy_ret5"] = dxy.pct_change(5) * 100.0
    f["spy_ret5"] = spy.pct_change(5) * 100.0
    f["n225_ret5"] = n225.pct_change(5) * 100.0
    f["gold_ret5"] = gold.pct_change(5) * 100.0
    f["oil_ret5"] = oil.pct_change(5) * 100.0

    f = f.dropna().reset_index(drop=True)
    return f


def run_daily_fx_tournament(horizons=(1, 3, 5), cost_bps_roundtrip: float = 3.0) -> None:
    f = load_daily_fx()
    cube_cols = ["vix_lvl", "vix_chg5", "tnx_chg5", "curve_10_3m", "dxy_ret5", "fx_vol10"]
    cube_pols = [
        PolarityMode.OneSidedHigh,
        PolarityMode.OneSidedHigh,
        PolarityMode.Symmetric,
        PolarityMode.OneSidedLow,
        PolarityMode.Symmetric,
        PolarityMode.OneSidedHigh,
    ]
    fuzzy45 = _extract_v3_matrix(f[cube_cols].values.astype(float), cube_pols, cube_cols, warmup=252, refit=252)
    v3_idx = list(range(0, 18)) + [42, 43, 44]

    ml_cols = [
        "fx_ret1", "fx_ret3", "fx_ret5", "fx_ret20", "fx_ema_z", "fx_trend_cross",
        "atr14_pct", "fx_vol10", "vix_lvl", "vix_chg5", "tnx_chg5", "tnx_chg20",
        "curve_10_3m", "dxy_ret5", "spy_ret5", "n225_ret5", "gold_ret5", "oil_ret5",
    ]
    X_ml = f[ml_cols].values.astype(float)
    X_v3 = fuzzy45[:, v3_idx]
    px = f["USDJPY"].values.astype(float)
    daily_ret = f["USDJPY"].pct_change().fillna(0.0).values.astype(float)
    vol10 = np.maximum(f["fx_vol10"].values.astype(float) / 100.0, 0.04)

    print(f"=== TRACK A: 25-YEAR DAILY FAST USD/JPY ({f['dt'].iloc[504]} -> {f['dt'].iloc[-1]}, N={len(f)-504} days, RT_cost={cost_bps_roundtrip:.1f}bps) ===", flush=True)

    for h in horizons:
        fwd_h = np.full(len(f), np.nan)
        fwd_h[:-h] = px[h:] / px[:-h] - 1.0
        y_up = (fwd_h > 0.0).astype(int)

        rebal_ts = list(range(504, len(f) - h, h))
        probs_v3 = np.full(len(rebal_ts), 0.5)
        probs_rd = np.full(len(rebal_ts), 0.5)
        pred_rd = np.zeros(len(rebal_ts))
        probs_hyb = np.full(len(rebal_ts), 0.5)

        sc_v3 = clf_v3 = sc_r = clf_r = rd = None
        last_fit = -999
        for idx, t in enumerate(rebal_ts):
            if clf_v3 is None or (idx - last_fit) * h >= 63:
                last_fit = idx
                tr = np.arange(252, t - h + 1, max(1, min(h, 3)))
                tr = tr[np.isfinite(fwd_h[tr])]
                if len(tr) > 600:
                    tr = tr[-600:]
                sc_v3 = StandardScaler()
                clf_v3 = LogisticRegression(C=0.15, max_iter=300).fit(sc_v3.fit_transform(X_v3[tr]), y_up[tr])
                sc_r = StandardScaler()
                Xtr_s = sc_r.fit_transform(X_ml[tr])
                clf_r = LogisticRegression(C=0.05, max_iter=300).fit(Xtr_s, y_up[tr])
                rd = Ridge(alpha=300.0).fit(Xtr_s, fwd_h[tr])

            probs_v3[idx] = float(clf_v3.predict_proba(sc_v3.transform(X_v3[t : t + 1]))[0, 1])
            X_t = sc_r.transform(X_ml[t : t + 1])
            probs_rd[idx] = float(clf_r.predict_proba(X_t)[0, 1])
            pred_rd[idx] = float(rd.predict(X_t)[0])
            probs_hyb[idx] = 0.45 * probs_v3[idx] + 0.55 * probs_rd[idx]

        y_eval = y_up[rebal_ts]
        ret_eval = fwd_h[rebal_ts]
        # Baselines: Buy&Hold, Trend(5/20 EMA), Carry/VIX rule
        trend_sig = np.where(f["fx_trend_cross"].values[rebal_ts] > 0, 1.0, -1.0)
        carry_sig = np.where((f["vix_lvl"].values[rebal_ts] < 24.0) & (f["tnx_chg5"].values[rebal_ts] >= -0.05), 1.0, -1.0)

        print(f"\n--- Horizon = {h} day(s) ({len(rebal_ts)} non-overlapping trades) ---", flush=True)
        auc_v3 = roc_auc_score(y_eval, probs_v3)
        auc_rd = roc_auc_score(y_eval, probs_rd)
        auc_hyb = roc_auc_score(y_eval, probs_hyb)
        print(f"  Signal Quality (All days): AUC V3={auc_v3:.4f} | Ridge={auc_rd:.4f} | Hybrid={auc_hyb:.4f} (Base Up-rate={y_eval.mean()*100:.1f}%)", flush=True)

        def sim_pos(name: str, pos_arr: np.ndarray, thr_label: str = "Always-In") -> None:
            # Target 10% annualized vol sizing per active signal, capped at 1.5x leverage
            sized = pos_arr * np.clip(0.10 / vol10[rebal_ts], 0.3, 1.5)
            prev_p = np.roll(sized, 1)
            prev_p[0] = 0.0
            turn = np.abs(sized - prev_p)
            tc = turn * (cost_bps_roundtrip / 2.0 / 10000.0)  # cost per unit turnover
            trade_rets = sized * ret_eval - tc
            active = np.abs(pos_arr) > 0
            if active.sum() < 10:
                print(f"  {name:<26} ({thr_label:<12}): too few trades ({active.sum()})", flush=True)
                return
            win_rate = float((np.sign(pos_arr[active]) == np.where(ret_eval[active] > 0, 1, -1)).mean() * 100.0)
            gains = trade_rets[active & (trade_rets > 0)].sum()
            losses = abs(trade_rets[active & (trade_rets < 0)].sum())
            pf = gains / max(losses, 1e-9)
            st = _perf_stats(trade_rets, 252.0 / h)
            print(f"  {name:<26} ({thr_label:<12}): N={active.sum():4d} ({active.mean()*100:4.1f}%) | Win={win_rate:5.1f}% | PF={pf:.2f} | CAGR={st['cagr']:+5.2f}% | Sharpe={st['sharpe']:+.2f} | MaxDD={st['mdd']:+5.1f}%", flush=True)

        sim_pos("Buy & Hold Long", np.ones(len(rebal_ts)), "Always-In")
        sim_pos("EMA Trend 10/30", trend_sig, "Always-In")
        sim_pos("VIX+Yield Carry Rule", carry_sig, "Always-In")
        sim_pos("Pure V3.0 FX Clf", np.where(probs_v3 >= 0.50, 1.0, -1.0), "p>=0.50")
        sim_pos("Pure V3.0 HighConf", np.where(probs_v3 >= 0.56, 1.0, np.where(probs_v3 <= 0.44, -1.0, 0.0)), "|p-0.5|>=.06")
        sim_pos("ML Ridge Fast", np.where(probs_rd >= 0.50, 1.0, -1.0), "p>=0.50")
        sim_pos("Hybrid V3+Ridge", np.where(probs_hyb >= 0.50, 1.0, -1.0), "p>=0.50")
        sim_pos("Hybrid V3+Ridge HiConf", np.where(probs_hyb >= 0.55, 1.0, np.where(probs_hyb <= 0.45, -1.0, 0.0)), "|p-0.5|>=.05")
        sim_pos("Hybrid V3+Ridge UltraConf", np.where(probs_hyb >= 0.58, 1.0, np.where(probs_hyb <= 0.42, -1.0, 0.0)), "|p-0.5|>=.08")

        if h == 1:
            # Print live 1d/5d signal later
            pass


# ==============================================================================
# TRACK B: INTRADAY 1H -> 4H / 12H FAST TRADING (2024-12 -> 2026-11)
# ==============================================================================
def run_hourly_fx_tournament(horizons=(4, 12, 24), cost_bps_roundtrip: float = 3.0) -> None:
    df = pd.read_csv(os.path.join(HOURLY_DIR, "USDJPY.csv"))[["dt", "high", "low", "close"]].rename(
        columns={"close": "USDJPY", "high": "HIGH", "low": "LOW"}
    )
    df["dt_ts"] = pd.to_datetime(df["dt"])
    df = df.sort_values("dt_ts").reset_index(drop=True)

    for sym in ["ES", "ZN", "EURUSD", "DXY", "CL", "GC"]:
        sub = pd.read_csv(os.path.join(HOURLY_DIR, f"{sym}.csv"))[["dt", "close"]].rename(columns={"close": sym})
        sub["dt_ts"] = pd.to_datetime(sub["dt"]).sort_values()
        sub = sub.sort_values("dt_ts")
        # Strictly causal backward merge_asof (only most recent CLOSED bar at or before USDJPY timestamp!)
        df = pd.merge_asof(df, sub[["dt_ts", sym]], on="dt_ts", direction="backward")

    df = df.ffill().dropna().reset_index(drop=True)
    f = pd.DataFrame({"dt": df["dt"], "USDJPY": df["USDJPY"]})
    f["ret_1h"] = df["USDJPY"].pct_change(1) * 100.0
    f["ret_4h"] = df["USDJPY"].pct_change(4) * 100.0
    f["ret_12h"] = df["USDJPY"].pct_change(12) * 100.0
    f["ret_24h"] = df["USDJPY"].pct_change(24) * 100.0
    f["vol_24h"] = df["USDJPY"].pct_change().rolling(24).std() * np.sqrt(24.0 * 252.0) * 100.0
    ema12 = df["USDJPY"].ewm(span=12, adjust=False).mean()
    ema48 = df["USDJPY"].ewm(span=48, adjust=False).mean()
    f["ema_z24"] = (df["USDJPY"] - ema12) / np.maximum(df["USDJPY"].pct_change().rolling(24).std() * df["USDJPY"], 1e-6)
    f["trend_12_48"] = (ema12 / ema48 - 1.0) * 100.0
    f["zn_ret_12h"] = df["ZN"].pct_change(12) * 100.0
    f["es_ret_6h"] = df["ES"].pct_change(6) * 100.0
    f["dxy_ret_6h"] = df["DXY"].pct_change(6) * 100.0
    f["eur_ret_6h"] = df["EURUSD"].pct_change(6) * 100.0
    f["gc_ret_12h"] = df["GC"].pct_change(12) * 100.0
    f["cl_ret_12h"] = df["CL"].pct_change(12) * 100.0
    f = f.dropna().reset_index(drop=True)

    cube_cols = ["zn_ret_12h", "dxy_ret_6h", "es_ret_6h", "vol_24h", "ema_z24", "gc_ret_12h"]
    cube_pols = [
        PolarityMode.Symmetric,
        PolarityMode.Symmetric,
        PolarityMode.Symmetric,
        PolarityMode.OneSidedHigh,
        PolarityMode.Symmetric,
        PolarityMode.Symmetric,
    ]
    fuzzy45 = _extract_v3_matrix(f[cube_cols].values.astype(float), cube_pols, cube_cols, warmup=500, refit=720)
    v3_idx = list(range(0, 18)) + [42, 43, 44]
    ml_cols = ["ret_1h", "ret_4h", "ret_12h", "ret_24h", "vol_24h", "ema_z24", "trend_12_48", "zn_ret_12h", "es_ret_6h", "dxy_ret_6h", "eur_ret_6h", "gc_ret_12h", "cl_ret_12h"]
    X_ml = f[ml_cols].values.astype(float)
    X_v3 = fuzzy45[:, v3_idx]
    px = f["USDJPY"].values.astype(float)
    vol24 = np.maximum(f["vol_24h"].values.astype(float) / 100.0, 0.04)

    print(f"\n\n=== TRACK B: INTRADAY FAST 1H USD/JPY ({f['dt'].iloc[1500]} -> {f['dt'].iloc[-1]}, N={len(f)-1500} 1h bars, RT_cost={cost_bps_roundtrip:.1f}bps) ===", flush=True)
    for h in horizons:
        fwd_h = np.full(len(f), np.nan)
        fwd_h[:-h] = px[h:] / px[:-h] - 1.0
        y_up = (fwd_h > 0.0).astype(int)
        rebal_ts = list(range(1500, len(f) - h, h))
        probs_v3 = np.full(len(rebal_ts), 0.5)
        probs_rd = np.full(len(rebal_ts), 0.5)
        probs_hyb = np.full(len(rebal_ts), 0.5)
        sc_v3 = clf_v3 = sc_r = clf_r = None
        last_fit = -999
        for idx, t in enumerate(rebal_ts):
            if clf_v3 is None or (idx - last_fit) * h >= 240:  # refit ~every 10 days
                last_fit = idx
                tr = np.arange(500, t - h + 1, max(2, h // 2))
                tr = tr[np.isfinite(fwd_h[tr])]
                if len(tr) > 1200:
                    tr = tr[-1200:]
                sc_v3 = StandardScaler()
                clf_v3 = LogisticRegression(C=0.15, max_iter=300).fit(sc_v3.fit_transform(X_v3[tr]), y_up[tr])
                sc_r = StandardScaler()
                clf_r = LogisticRegression(C=0.05, max_iter=300).fit(sc_r.fit_transform(X_ml[tr]), y_up[tr])
            probs_v3[idx] = float(clf_v3.predict_proba(sc_v3.transform(X_v3[t : t + 1]))[0, 1])
            probs_rd[idx] = float(clf_r.predict_proba(sc_r.transform(X_ml[t : t + 1]))[0, 1])
            probs_hyb[idx] = 0.45 * probs_v3[idx] + 0.55 * probs_rd[idx]

        y_eval = y_up[rebal_ts]
        ret_eval = fwd_h[rebal_ts]
        print(f"\n--- Intraday Horizon = {h}h ({len(rebal_ts)} non-overlapping trades) ---", flush=True)
        print(f"  AUC: V3={roc_auc_score(y_eval, probs_v3):.4f} | Ridge={roc_auc_score(y_eval, probs_rd):.4f} | Hybrid={roc_auc_score(y_eval, probs_hyb):.4f} (Base Up={y_eval.mean()*100:.1f}%)", flush=True)

        def sim_h(name: str, pos_arr: np.ndarray, thr_label: str) -> None:
            sized = pos_arr * np.clip(0.10 / vol24[rebal_ts], 0.3, 1.5)
            prev_p = np.roll(sized, 1)
            prev_p[0] = 0.0
            tc = np.abs(sized - prev_p) * (cost_bps_roundtrip / 2.0 / 10000.0)
            trade_rets = sized * ret_eval - tc
            active = np.abs(pos_arr) > 0
            if active.sum() < 15:
                print(f"  {name:<24} ({thr_label:<12}): too few ({active.sum()})", flush=True)
                return
            win = float((np.sign(pos_arr[active]) == np.where(ret_eval[active] > 0, 1, -1)).mean() * 100.0)
            pf = trade_rets[active & (trade_rets > 0)].sum() / max(abs(trade_rets[active & (trade_rets < 0)].sum()), 1e-9)
            st = _perf_stats(trade_rets, (24.0 * 252.0) / h)
            print(f"  {name:<24} ({thr_label:<12}): N={active.sum():4d} ({active.mean()*100:4.1f}%) | Win={win:5.1f}% | PF={pf:.2f} | Total={st['tot']:+5.1f}% | Sharpe={st['sharpe']:+.2f} | MaxDD={st['mdd']:+5.1f}%", flush=True)

        sim_h("Buy & Hold", np.ones(len(rebal_ts)), "Always-In")
        sim_h("EMA 12h/48h", np.where(f["trend_12_48"].values[rebal_ts] > 0, 1.0, -1.0), "Always-In")
        sim_h("Pure V3.0", np.where(probs_v3 >= 0.50, 1.0, -1.0), "p>=0.50")
        sim_h("Pure V3.0 HiConf", np.where(probs_v3 >= 0.55, 1.0, np.where(probs_v3 <= 0.45, -1.0, 0.0)), "|p-0.5|>=.05")
        sim_h("Hybrid V3+Logit", np.where(probs_hyb >= 0.50, 1.0, -1.0), "p>=0.50")
        sim_h("Hybrid HiConf", np.where(probs_hyb >= 0.55, 1.0, np.where(probs_hyb <= 0.45, -1.0, 0.0)), "|p-0.5|>=.05")

    # Latest intraday live snapshot
    t_last = len(f) - 1
    p_v3_l = float(clf_v3.predict_proba(sc_v3.transform(X_v3[t_last : t_last + 1]))[0, 1])
    p_r_l = float(clf_r.predict_proba(sc_r.transform(X_ml[t_last : t_last + 1]))[0, 1])
    print(f"\n--- LIVE SNAPSHOT USD/JPY ({f['dt'].iloc[-1]}, Price={px[-1]:.3f}) ---", flush=True)
    print(f"  1h/24h Vol={f['vol_24h'].iloc[-1]:.1f}% | V3 Cube Risk={fuzzy45[-1, 44]*100:.1f}% | Tension={fuzzy45[-1, 42]*100:.1f}%", flush=True)
    print(f"  Latest 24h Model Prob(USD/JPY UP): V3={p_v3_l*100:.1f}% | Logit={p_r_l*100:.1f}% | Hybrid={(0.45*p_v3_l+0.55*p_r_l)*100:.1f}%", flush=True)


if __name__ == "__main__":
    run_daily_fx_tournament()
    run_hourly_fx_tournament()
