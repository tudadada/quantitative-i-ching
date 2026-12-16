"""Discover whether low-turnover Sniper / Regime-Shield FX strategies beat spread on USD/JPY."""

import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import PolarityMode
from fx_tournament import _extract_v3_matrix, _perf_stats, load_daily_fx

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HOURLY_DIR = os.path.join(BASE_DIR, "data", "hourly")


def test_daily_regime_shield_and_swing(cost_bps_rt: float = 3.0) -> None:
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
    dret = f["USDJPY"].pct_change().fillna(0.0).values.astype(float)
    vol10 = np.maximum(f["fx_vol10"].values.astype(float) / 100.0, 0.04)

    # 1) Daily Regime Shield (Hold Long Carry unless V3 Risk/Tension warns of Yen-Safe-Haven Shock!)
    # Check both Long/Flat and Long/Short with hysteresis (reduces turnover to ~10-20 switches/year!)
    risk = fuzzy45[:, 44]
    tens = fuzzy45[:, 42]
    vix = f["vix_lvl"].values
    tnx20 = f["tnx_chg20"].values

    def sim_daily_positions(name: str, raw_pos: np.ndarray, start_i: int = 504) -> None:
        pos = raw_pos[start_i:-1]
        r_next = dret[start_i + 1 :]
        sized = pos * np.clip(0.10 / vol10[start_i:-1], 0.3, 1.5)
        prev = np.roll(sized, 1)
        prev[0] = 0.0
        turn = np.abs(sized - prev)
        tc = turn * (cost_bps_rt / 2.0 / 10000.0)
        net_r = sized * r_next - tc
        switches = int(np.sum(np.abs(np.diff(pos)) > 0))
        st = _perf_stats(net_r, 252.0)
        print(f"  {name:<34} | Switches={switches:4d} ({switches/24.0:4.1f}/yr) | CAGR={st['cagr']:+5.2f}% | Sharpe={st['sharpe']:+.2f} | MaxDD={st['mdd']:+5.1f}% | Calmar={st['calmar']:+.2f}", flush=True)

    print(f"=== 1. 25-YEAR REGIME-SHIELD & LOW-TURNOVER SWING ({f['dt'].iloc[504]} -> {f['dt'].iloc[-1]}, RT_cost={cost_bps_rt:.1f}bps) ===", flush=True)
    sim_daily_positions("Buy & Hold Vol-Targeted Long", np.ones(len(f)))

    # Pure V3 Hysteresis Carry Shield: exit Long when V3 risk >= 0.55 for 2d; re-enter when <= 0.38
    shield_lf = np.ones(len(f))
    shield_ls = np.ones(len(f))
    in_storm = False
    for t in range(1, len(f)):
        if not in_storm and risk[t] >= 0.55 and risk[t - 1] >= 0.55:
            in_storm = True
        elif in_storm and risk[t] <= 0.38:
            in_storm = False
        if in_storm:
            shield_lf[t] = 0.0
            shield_ls[t] = -1.0 if tnx20[t] < 0 else 0.0
    sim_daily_positions("V3 Hysteresis Shield (Long/Flat)", shield_lf)
    sim_daily_positions("V3 Hysteresis Shield (L/F/Short)", shield_ls)

    # Trend + V3 Shield
    trend_lf = np.where(f["fx_trend_cross"].values > 0, 1.0, 0.0)
    trend_ls = np.where(f["fx_trend_cross"].values > 0, 1.0, -1.0)
    sim_daily_positions("EMA 10/30 (Long/Flat)", trend_lf)
    sim_daily_positions("EMA 10/30 (Long/Short)", trend_ls)

    # 2) Walk-Forward 10d and 20d Swing with Top-15% Ultra-Confidence Sniper Filter
    for h in (10, 20):
        fwd_h = np.full(len(f), np.nan)
        fwd_h[:-h] = px[h:] / px[:-h] - 1.0
        y_up = (fwd_h > 0.0).astype(int)
        rebal_ts = list(range(504, len(f) - h, h))
        p_v3, p_rd, p_hyb = np.zeros(len(rebal_ts)), np.zeros(len(rebal_ts)), np.zeros(len(rebal_ts))
        sc_v3 = clf_v3 = sc_r = clf_r = None
        last_fit = -999
        for i, t in enumerate(rebal_ts):
            if clf_v3 is None or (i - last_fit) * h >= 120:
                last_fit = i
                tr = np.arange(252, t - h + 1, 3)
                tr = tr[np.isfinite(fwd_h[tr])]
                if len(tr) > 500:
                    tr = tr[-500:]
                sc_v3 = StandardScaler()
                clf_v3 = LogisticRegression(C=0.1, max_iter=300).fit(sc_v3.fit_transform(X_v3[tr]), y_up[tr])
                sc_r = StandardScaler()
                clf_r = LogisticRegression(C=0.05, max_iter=300).fit(sc_r.fit_transform(X_ml[tr]), y_up[tr])
            p_v3[i] = float(clf_v3.predict_proba(sc_v3.transform(X_v3[t : t + 1]))[0, 1])
            p_rd[i] = float(clf_r.predict_proba(sc_r.transform(X_ml[t : t + 1]))[0, 1])
            p_hyb[i] = 0.5 * p_v3[i] + 0.5 * p_rd[i]
        auc_v3 = roc_auc_score(y_up[rebal_ts], p_v3)
        auc_rd = roc_auc_score(y_up[rebal_ts], p_rd)
        auc_hy = roc_auc_score(y_up[rebal_ts], p_hyb)
        print(f"\n  Swing Horizon={h}d (N={len(rebal_ts)}): AUC V3={auc_v3:.4f} | Ridge={auc_rd:.4f} | Hybrid={auc_hy:.4f}", flush=True)
        ret_eval = fwd_h[rebal_ts]
        for nm, probs in [("Pure V3", p_v3), ("Ridge", p_rd), ("Hybrid", p_hyb)]:
            pos = np.where(probs >= 0.56, 1.0, np.where(probs <= 0.44, -1.0, 0.0))
            act = np.abs(pos) > 0
            if act.sum() >= 10:
                win = float((np.sign(pos[act]) == np.where(ret_eval[act] > 0, 1, -1)).mean() * 100.0)
                sized = pos * np.clip(0.10 / vol10[rebal_ts], 0.3, 1.5)
                net = sized * ret_eval - np.abs(sized) * (cost_bps_rt / 10000.0)
                pf = net[act & (net > 0)].sum() / max(abs(net[act & (net < 0)].sum()), 1e-9)
                st = _perf_stats(net, 252.0 / h)
                print(f"    {nm:<10} HiConf (N={act.sum():3d}): Win={win:5.1f}% | PF={pf:.2f} | CAGR={st['cagr']:+5.2f}% | Sharpe={st['sharpe']:+.2f} | MaxDD={st['mdd']:+5.1f}%", flush=True)


def test_intraday_sniper(cost_bps_rt: float = 2.5) -> None:
    df = pd.read_csv(os.path.join(HOURLY_DIR, "USDJPY.csv"))[["dt", "close"]].rename(columns={"close": "USDJPY"})
    df["dt_ts"] = pd.to_datetime(df["dt"])
    df = df.sort_values("dt_ts").reset_index(drop=True)
    for sym in ["ES", "ZN", "EURUSD", "DXY", "GC"]:
        sub = pd.read_csv(os.path.join(HOURLY_DIR, f"{sym}.csv"))[["dt", "close"]].rename(columns={"close": sym})
        sub["dt_ts"] = pd.to_datetime(sub["dt"])
        df = pd.merge_asof(df, sub.sort_values("dt_ts")[["dt_ts", sym]], on="dt_ts", direction="backward")
    df = df.ffill().dropna().reset_index(drop=True)

    f = pd.DataFrame({"dt": df["dt"], "USDJPY": df["USDJPY"]})
    f["ret_1h"] = df["USDJPY"].pct_change(1) * 100.0
    f["ret_4h"] = df["USDJPY"].pct_change(4) * 100.0
    f["ret_12h"] = df["USDJPY"].pct_change(12) * 100.0
    f["vol_24h"] = df["USDJPY"].pct_change().rolling(24).std() * np.sqrt(24.0 * 252.0) * 100.0
    ema12 = df["USDJPY"].ewm(span=12, adjust=False).mean()
    f["ema_z24"] = (df["USDJPY"] - ema12) / np.maximum(df["USDJPY"].pct_change().rolling(24).std() * df["USDJPY"], 1e-6)
    f["zn_ret_12h"] = df["ZN"].pct_change(12) * 100.0
    f["es_ret_6h"] = df["ES"].pct_change(6) * 100.0
    f["dxy_ret_6h"] = df["DXY"].pct_change(6) * 100.0
    f["gc_ret_12h"] = df["GC"].pct_change(12) * 100.0
    f = f.dropna().reset_index(drop=True)

    cube_cols = ["zn_ret_12h", "dxy_ret_6h", "es_ret_6h", "vol_24h", "ema_z24", "gc_ret_12h"]
    cube_pols = [PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh, PolarityMode.Symmetric, PolarityMode.Symmetric]
    fuzzy45 = _extract_v3_matrix(f[cube_cols].values.astype(float), cube_pols, cube_cols, warmup=500, refit=720)
    v3_idx = list(range(0, 18)) + [42, 43, 44]
    ml_cols = ["ret_1h", "ret_4h", "ret_12h", "vol_24h", "ema_z24", "zn_ret_12h", "es_ret_6h", "dxy_ret_6h", "gc_ret_12h"]
    X_ml, X_v3 = f[ml_cols].values.astype(float), fuzzy45[:, v3_idx]
    px = f["USDJPY"].values.astype(float)

    print(f"\n=== 2. INTRADAY 1H -> 4H / 8H EXTREME SNIPER (Top 10% Confidence Only, RT_cost={cost_bps_rt:.1f}bps) ===", flush=True)
    for h in (4, 8):
        fwd_h = np.full(len(f), np.nan)
        fwd_h[:-h] = px[h:] / px[:-h] - 1.0
        y_up = (fwd_h > 0.0).astype(int)
        rebal_ts = list(range(1500, len(f) - h, h))
        p_v3, p_rd, p_hy = np.zeros(len(rebal_ts)), np.zeros(len(rebal_ts)), np.zeros(len(rebal_ts))
        sc_v3 = clf_v3 = sc_r = clf_r = None
        last_fit = -999
        for i, t in enumerate(rebal_ts):
            if clf_v3 is None or (i - last_fit) * h >= 240:
                last_fit = i
                tr = np.arange(500, t - h + 1, 2)
                tr = tr[np.isfinite(fwd_h[tr])]
                if len(tr) > 1200:
                    tr = tr[-1200:]
                sc_v3 = StandardScaler()
                clf_v3 = LogisticRegression(C=0.1, max_iter=300).fit(sc_v3.fit_transform(X_v3[tr]), y_up[tr])
                sc_r = StandardScaler()
                clf_r = LogisticRegression(C=0.05, max_iter=300).fit(sc_r.fit_transform(X_ml[tr]), y_up[tr])
            p_v3[i] = float(clf_v3.predict_proba(sc_v3.transform(X_v3[t : t + 1]))[0, 1])
            p_rd[i] = float(clf_r.predict_proba(sc_r.transform(X_ml[t : t + 1]))[0, 1])
            p_hy[i] = 0.45 * p_v3[i] + 0.55 * p_rd[i]

        ret_eval = fwd_h[rebal_ts]
        print(f"  Horizon={h}h (N={len(rebal_ts)}):", flush=True)
        for nm, probs in [("Pure V3", p_v3), ("Logit", p_rd), ("Hybrid", p_hy)]:
            # Top 10% highest confidence Long vs Short strictly causal percentile (fixed threshold +/-0.09 or +/-0.07)
            for thr in (0.07, 0.10):
                pos = np.where(probs >= 0.5 + thr, 1.0, np.where(probs <= 0.5 - thr, -1.0, 0.0))
                act = np.abs(pos) > 0
                if act.sum() >= 20:
                    win = float((np.sign(pos[act]) == np.where(ret_eval[act] > 0, 1, -1)).mean() * 100.0)
                    net = pos * ret_eval - np.abs(pos) * (cost_bps_rt / 10000.0)
                    pf = net[act & (net > 0)].sum() / max(abs(net[act & (net < 0)].sum()), 1e-9)
                    tot = (np.cumprod(1.0 + net)[-1] - 1.0) * 100.0
                    print(f"    {nm:<8} |p-.5|>={thr:.2f} (N={act.sum():4d}): Win={win:5.1f}% | PF={pf:.2f} | NetTotal={tot:+5.1f}%", flush=True)


if __name__ == "__main__":
    test_daily_regime_shield_and_swing()
    test_intraday_sniper()
