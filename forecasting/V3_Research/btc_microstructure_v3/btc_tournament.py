"""Pure Trading-Data (Zero Macro) Quantitative Tournament on BTCUSDT Perpetual Futures.

Uses ONLY OHLC candle structure, Volume, Trades, Taker Buy/Sell Volume, Funding Rate, and Open Interest.
"""

import os
from typing import Dict, List
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import AxisBounds, CouplingMode, FuzzyHypercubeEngine, MultiScaleFilter6, PolarityMode

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _extract_v3_matrix(X: np.ndarray, pols: List[PolarityMode], names: List[str], warmup: int, refit: int) -> np.ndarray:
    dX = np.zeros_like(X)
    dX[1:] = X[1:] - X[:-1]
    flt = MultiScaleFilter6(0.35, 0.04)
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


def _perf(rets: np.ndarray, ppy: float) -> Dict[str, float]:
    eq = np.cumprod(1.0 + rets)
    tot = (eq[-1] - 1.0) * 100.0
    cagr = (eq[-1] ** (ppy / max(len(rets), 1)) - 1.0) * 100.0
    vol = np.std(rets) * np.sqrt(ppy)
    sh = (np.mean(rets) * ppy) / max(vol, 1e-9)
    pk = np.maximum.accumulate(eq)
    mdd = float(((eq / pk) - 1.0).min() * 100.0)
    return {"tot": tot, "cagr": cagr, "sharpe": sh, "mdd": mdd}


def build_micro_features(kdf: pd.DataFrame, fr: pd.DataFrame, oi: pd.DataFrame, ts_col_k: str, ts_col_oi: str) -> pd.DataFrame:
    df = kdf.sort_values(ts_col_k).reset_index(drop=True)
    fr_s = fr.sort_values("fundingTime")[["fundingTime", "fundingRate"]]
    oi_s = oi.sort_values(ts_col_oi)[[ts_col_oi, "openInterest"]]
    df = pd.merge_asof(df, fr_s, left_on=ts_col_k, right_on="fundingTime", direction="backward")
    df = pd.merge_asof(df, oi_s, left_on=ts_col_k, right_on=ts_col_oi, direction="backward")
    df = df.dropna(subset=["fundingRate", "openInterest"]).reset_index(drop=True)

    c, o, h, l = df["close"], df["open"], df["high"], df["low"]
    v, qv, trd, tb = df["volume"], df["quote_vol"], df["trades"], df["taker_buy_base"]
    oi_v, fr_v = df["openInterest"], df["fundingRate"]

    rng = np.maximum(h - l, 1e-6)
    f = pd.DataFrame({"dt": df["dt"], "close": c})
    # 1) Pure Candle OHLC features
    f["ret_1"] = c.pct_change(1) * 100.0
    f["ret_3"] = c.pct_change(3) * 100.0
    f["ret_6"] = c.pct_change(6) * 100.0
    f["ret_18"] = c.pct_change(18) * 100.0
    f["body_ratio"] = (c - o) / rng
    f["wick_imb"] = ((np.minimum(o, c) - l) - (h - np.maximum(o, c))) / rng  # + = lower-wick buying rejection
    f["range_pct"] = (rng / c) * 100.0
    f["vol_12"] = c.pct_change().rolling(12).std() * 100.0
    ema12 = c.ewm(span=12, adjust=False).mean()
    ema36 = c.ewm(span=36, adjust=False).mean()
    f["ema_z"] = (c - ema12) / np.maximum(c.pct_change().rolling(12).std() * c, 1e-6)
    f["ema_cross"] = (ema12 / ema36 - 1.0) * 100.0

    # 2) Volume & Order-Flow Imbalance (Taker Buy vs Sell)
    f["taker_imb_1"] = (tb / np.maximum(v, 1e-9)) - 0.5  # >0 = aggressive buyers > sellers
    f["taker_imb_6"] = f["taker_imb_1"].rolling(6).mean()
    f["vol_ratio"] = v / np.maximum(v.rolling(20).mean(), 1e-9)
    f["avg_trade_sz"] = (qv / np.maximum(trd, 1.0)) / np.maximum((qv / np.maximum(trd, 1.0)).rolling(20).mean(), 1e-9)

    # 3) Open Interest (Contracts Opened/Closed) & Funding Leverage
    f["oi_chg_1"] = oi_v.pct_change(1) * 100.0
    f["oi_chg_6"] = oi_v.pct_change(6) * 100.0
    f["oi_chg_18"] = oi_v.pct_change(18) * 100.0
    f["oi_price_flow"] = np.sign(f["ret_1"]) * f["oi_chg_1"]  # + = new positions pushing trend, - = liquidation/squeeze
    f["funding_bps"] = fr_v * 10000.0
    f["funding_ma6"] = f["funding_bps"].rolling(6).mean()

    return f.dropna().reset_index(drop=True)


def run_btc_track(label: str, f: pd.DataFrame, horizons: tuple, ppy: float, warmup: int, refit_cube: int, rt_cost_bps: float = 4.0) -> None:
    cube_cols = ["vol_ratio", "taker_imb_6", "oi_chg_6", "funding_bps", "ema_z", "range_pct"]
    cube_pols = [
        PolarityMode.OneSidedHigh,
        PolarityMode.Symmetric,
        PolarityMode.Symmetric,
        PolarityMode.Symmetric,
        PolarityMode.Symmetric,
        PolarityMode.OneSidedHigh,
    ]
    fuzzy45 = _extract_v3_matrix(f[cube_cols].values.astype(float), cube_pols, cube_cols, warmup=warmup, refit=refit_cube)
    v3_idx = list(range(0, 18)) + [42, 43, 44]
    ml_cols = [c for c in f.columns if c not in ("dt", "close")]
    X_ml, X_v3 = f[ml_cols].values.astype(float), fuzzy45[:, v3_idx]
    px = f["close"].values.astype(float)
    vol_arr = np.maximum(f["vol_12"].values.astype(float) / 100.0 * np.sqrt(ppy), 0.15)

    start_i = warmup + max(250, warmup // 2)
    print(f"\n=== {label} ({f['dt'].iloc[start_i]} -> {f['dt'].iloc[-1]}, N={len(f)-start_i} bars, RT_cost={rt_cost_bps:.1f}bps) ===", flush=True)

    for h in horizons:
        fwd_h = np.full(len(f), np.nan)
        fwd_h[:-h] = px[h:] / px[:-h] - 1.0
        y_up = (fwd_h > 0.0).astype(int)
        rebal_ts = list(range(start_i, len(f) - h, h))

        p_v3 = np.full(len(rebal_ts), 0.5)
        p_rd = np.full(len(rebal_ts), 0.5)
        p_gb = np.full(len(rebal_ts), 0.5)
        p_hy = np.full(len(rebal_ts), 0.5)

        sc_v3 = clf_v3 = sc_r = clf_r = gb = None
        last_fit = -999
        step_tr = max(1, min(h, 2))
        for idx, t in enumerate(rebal_ts):
            if clf_v3 is None or (idx - last_fit) * h >= max(60, warmup // 4):
                last_fit = idx
                tr = np.arange(warmup, t - h + 1, step_tr)
                tr = tr[np.isfinite(fwd_h[tr])]
                if len(tr) > 900:
                    tr = tr[-900:]
                sc_v3 = StandardScaler()
                clf_v3 = LogisticRegression(C=0.1, max_iter=300).fit(sc_v3.fit_transform(X_v3[tr]), y_up[tr])
                sc_r = StandardScaler()
                X_tr_s = sc_r.fit_transform(X_ml[tr])
                clf_r = LogisticRegression(C=0.05, max_iter=300).fit(X_tr_s, y_up[tr])
                gb = HistGradientBoostingClassifier(max_depth=3, max_iter=40, learning_rate=0.05, l2_regularization=10.0, random_state=42)
                gb.fit(np.hstack([X_v3[tr], X_ml[tr]]), y_up[tr])

            p_v3[idx] = float(clf_v3.predict_proba(sc_v3.transform(X_v3[t : t + 1]))[0, 1])
            p_rd[idx] = float(clf_r.predict_proba(sc_r.transform(X_ml[t : t + 1]))[0, 1])
            p_gb[idx] = float(gb.predict_proba(np.hstack([X_v3[t : t + 1], X_ml[t : t + 1]]))[0, 1])
            p_hy[idx] = 0.45 * p_v3[idx] + 0.55 * p_rd[idx]

        y_ev = y_up[rebal_ts]
        ret_ev = fwd_h[rebal_ts]
        print(f"\n--- Horizon = {h} bar(s) (N={len(rebal_ts)} trades) ---", flush=True)
        print(
            f"  AUC: V3={roc_auc_score(y_ev, p_v3):.4f} | Logit={roc_auc_score(y_ev, p_rd):.4f} | "
            f"HistGB={roc_auc_score(y_ev, p_gb):.4f} | Hybrid={roc_auc_score(y_ev, p_hy):.4f} (BaseUp={y_ev.mean()*100:.1f}%)",
            flush=True,
        )

        def sim(name: str, pos: np.ndarray, lbl: str) -> None:
            sized = pos * np.clip(0.35 / vol_arr[rebal_ts], 0.3, 1.0)  # 35% target crypto vol, max 1x leverage
            prev = np.roll(sized, 1)
            prev[0] = 0.0
            tc = np.abs(sized - prev) * (rt_cost_bps / 2.0 / 10000.0)
            net = sized * ret_ev - tc
            act = np.abs(pos) > 0
            if act.sum() < 15:
                print(f"  {name:<22} ({lbl:<12}): too few ({act.sum()})", flush=True)
                return
            win = float((np.sign(pos[act]) == np.where(ret_ev[act] > 0, 1, -1)).mean() * 100.0)
            pf = net[act & (net > 0)].sum() / max(abs(net[act & (net < 0)].sum()), 1e-9)
            st = _perf(net, ppy / h)
            print(f"  {name:<22} ({lbl:<12}): N={act.sum():4d} ({act.mean()*100:4.1f}%) | Win={win:5.1f}% | PF={pf:.2f} | Tot={st['tot']:+6.1f}% | CAGR={st['cagr']:+5.1f}% | Sh={st['sharpe']:+.2f} | DD={st['mdd']:+5.1f}%", flush=True)

        sim("Buy & Hold", np.ones(len(rebal_ts)), "Always-In")
        sim("EMA 12/36 Cross", np.where(f["ema_cross"].values[rebal_ts] > 0, 1.0, -1.0), "Always-In")
        sim("Pure V3.0 Micro", np.where(p_v3 >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Pure V3.0 HiConf", np.where(p_v3 >= 0.56, 1.0, np.where(p_v3 <= 0.44, -1.0, 0.0)), "|p-.5|>=.06")
        sim("Logit Micro", np.where(p_rd >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("HistGB Micro", np.where(p_gb >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Hybrid V3+Logit", np.where(p_hy >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Hybrid HiConf", np.where(p_hy >= 0.56, 1.0, np.where(p_hy <= 0.44, -1.0, 0.0)), "|p-.5|>=.06")
        # Also test Long/Flat only (avoid shorting secular BTC drift!)
        sim("Hybrid Long/Flat", np.where(p_hy >= 0.50, 1.0, 0.0), "Long>=0.50")


def main() -> None:
    fr = pd.read_csv(os.path.join(DATA_DIR, "btc_funding.csv"))
    k1d = pd.read_csv(os.path.join(DATA_DIR, "btc_1d.csv"))
    oi1d = pd.read_csv(os.path.join(DATA_DIR, "btc_oi_1d_bybit.csv"))
    f1d = build_micro_features(k1d, fr, oi1d, "open_time", "ts")
    run_btc_track("TRACK 1: BTC DAILY PURE MICROSTRUCTURE (2020-08 -> 2026-11)", f1d, horizons=(1, 3, 5), ppy=365.0, warmup=180, refit_cube=180, rt_cost_bps=4.0)

    k4h = pd.read_csv(os.path.join(DATA_DIR, "btc_4h.csv"))
    oi4h = pd.read_csv(os.path.join(DATA_DIR, "btc_oi_4h_bybit.csv"))
    f4h = build_micro_features(k4h, fr, oi4h, "open_time", "ts")
    run_btc_track("TRACK 2: BTC 4H FAST PURE MICROSTRUCTURE", f4h, horizons=(1, 3, 6), ppy=365.0 * 6.0, warmup=360, refit_cube=540, rt_cost_bps=4.0)


if __name__ == "__main__":
    main()
