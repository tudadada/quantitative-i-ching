"""Ablation test adding explicit Velocity & Acceleration features on BTC 4h and 1h data."""

import os
import time
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from btc_tournament import DATA_DIR, _extract_v3_matrix, _perf, build_micro_features
from core_bridge import PolarityMode
from fetch_btc_data import fetch_binance_klines, fetch_bybit_oi


def add_velocity_acceleration(f: pd.DataFrame, kdf: pd.DataFrame, oi: pd.DataFrame, ts_col_k: str, ts_col_oi: str) -> pd.DataFrame:
    """Align raw `trades`, `volume`, `openInterest`, `fundingRate` and add velocity + acceleration axes."""
    df = kdf.sort_values(ts_col_k).reset_index(drop=True)
    oi_s = oi.sort_values(ts_col_oi)[[ts_col_oi, "openInterest"]]
    df = pd.merge_asof(df, oi_s, left_on=ts_col_k, right_on=ts_col_oi, direction="backward")
    df = df.dropna(subset=["openInterest"]).reset_index(drop=True)

    # Align by `dt` to f
    vel = pd.DataFrame({"dt": df["dt"]})
    trd = df["trades"].astype(float)
    vel["trade_rate"] = trd / np.maximum(trd.rolling(20).mean(), 1.0)
    vel["trade_rate_vel"] = vel["trade_rate"].diff(1)
    vel["trade_rate_accel"] = vel["trade_rate_vel"].diff(1)

    out = f.merge(vel, on="dt", how="inner").copy()
    out["price_accel"] = out["ret_1"].diff(1)
    out["vol_vel"] = out["vol_ratio"].diff(1)
    out["vol_accel"] = out["vol_vel"].diff(1)
    out["oi_accel"] = out["oi_chg_1"].diff(1)
    out["taker_vel"] = out["taker_imb_1"].diff(1)
    out["taker_accel"] = out["taker_vel"].diff(1)
    out["funding_vel"] = out["funding_bps"].diff(1)
    return out.dropna().reset_index(drop=True)


def run_velocity_ablation(label: str, f: pd.DataFrame, base_cols: list, vel_cols: list, horizons: tuple, ppy: float, warmup: int, refit_cube: int, rt_cost_bps: float = 4.0) -> None:
    cube_base_cols = ["vol_ratio", "taker_imb_6", "oi_chg_6", "funding_bps", "ema_z", "range_pct"]
    cube_base_pols = [PolarityMode.OneSidedHigh, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.OneSidedHigh]

    cube_vel_cols = ["trade_rate", "price_accel", "vol_vel", "oi_accel", "taker_vel", "funding_vel"]
    cube_vel_pols = [PolarityMode.OneSidedHigh, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric]

    v3_base = _extract_v3_matrix(f[cube_base_cols].values.astype(float), cube_base_pols, cube_base_cols, warmup=warmup, refit=refit_cube)
    v3_vel = _extract_v3_matrix(f[cube_vel_cols].values.astype(float), cube_vel_pols, cube_vel_cols, warmup=warmup, refit=refit_cube)
    v3_idx = list(range(0, 18)) + [42, 43, 44]

    X_base = f[base_cols].values.astype(float)
    X_plus = f[base_cols + vel_cols].values.astype(float)
    Xv3_b = v3_base[:, v3_idx]
    Xv3_v = v3_vel[:, v3_idx]
    px = f["close"].values.astype(float)
    vol_arr = np.maximum(f["vol_12"].values.astype(float) / 100.0 * np.sqrt(ppy), 0.15)

    start_i = warmup + max(250, warmup // 2)
    print(f"\n=== {label} ({f['dt'].iloc[start_i]} -> {f['dt'].iloc[-1]}, N={len(f)-start_i}, RT_cost={rt_cost_bps:.1f}bps) ===", flush=True)

    for h in horizons:
        fwd_h = np.full(len(f), np.nan)
        fwd_h[:-h] = px[h:] / px[:-h] - 1.0
        y_up = (fwd_h > 0.0).astype(int)
        rebal_ts = list(range(start_i, len(f) - h, h))

        p_base_l = np.full(len(rebal_ts), 0.5)
        p_plus_l = np.full(len(rebal_ts), 0.5)
        p_v3_vel = np.full(len(rebal_ts), 0.5)
        p_combo = np.full(len(rebal_ts), 0.5)

        sc_b = clf_b = sc_p = clf_p = sc_vv = clf_vv = None
        last_fit = -999
        step_tr = max(1, min(h, 2))
        for idx, t in enumerate(rebal_ts):
            if clf_b is None or (idx - last_fit) * h >= max(120, warmup // 3):
                last_fit = idx
                tr = np.arange(warmup, t - h + 1, step_tr)
                tr = tr[np.isfinite(fwd_h[tr])]
                if len(tr) > 900:
                    tr = tr[-900:]
                sc_b = StandardScaler()
                clf_b = LogisticRegression(C=0.05, max_iter=200).fit(sc_b.fit_transform(X_base[tr]), y_up[tr])
                sc_p = StandardScaler()
                clf_p = LogisticRegression(C=0.05, max_iter=200).fit(sc_p.fit_transform(X_plus[tr]), y_up[tr])
                sc_vv = StandardScaler()
                clf_vv = LogisticRegression(C=0.1, max_iter=200).fit(sc_vv.fit_transform(Xv3_v[tr]), y_up[tr])

            p_base_l[idx] = float(clf_b.predict_proba(sc_b.transform(X_base[t : t + 1]))[0, 1])
            p_plus_l[idx] = float(clf_p.predict_proba(sc_p.transform(X_plus[t : t + 1]))[0, 1])
            p_v3_vel[idx] = float(clf_vv.predict_proba(sc_vv.transform(Xv3_v[t : t + 1]))[0, 1])
            p_combo[idx] = 0.40 * p_v3_vel[idx] + 0.60 * p_plus_l[idx]

        y_ev = y_up[rebal_ts]
        ret_ev = fwd_h[rebal_ts]
        print(f"\n--- Horizon = {h} bar(s) (N={len(rebal_ts)} trades) ---", flush=True)
        print(
            f"  AUC: Logit_Base={roc_auc_score(y_ev, p_base_l):.4f} | Logit+VelAccel={roc_auc_score(y_ev, p_plus_l):.4f} | "
            f"V3_VelCube={roc_auc_score(y_ev, p_v3_vel):.4f} | Combo={roc_auc_score(y_ev, p_combo):.4f}",
            flush=True,
        )

        def sim(name: str, pos: np.ndarray, lbl: str) -> None:
            sized = pos * np.clip(0.35 / vol_arr[rebal_ts], 0.3, 1.0)
            prev = np.roll(sized, 1)
            prev[0] = 0.0
            tc = np.abs(sized - prev) * (rt_cost_bps / 2.0 / 10000.0)
            net = sized * ret_ev - tc
            act = np.abs(pos) > 0
            if act.sum() < 15:
                print(f"  {name:<22} ({lbl:<11}): too few ({act.sum()})", flush=True)
                return
            win = float((np.sign(pos[act]) == np.where(ret_ev[act] > 0, 1, -1)).mean() * 100.0)
            pf = net[act & (net > 0)].sum() / max(abs(net[act & (net < 0)].sum()), 1e-9)
            st = _perf(net, ppy / h)
            print(f"  {name:<22} ({lbl:<11}): N={act.sum():4d} | Win={win:5.1f}% | PF={pf:.2f} | Tot={st['tot']:+6.1f}% | Sh={st['sharpe']:+.2f} | DD={st['mdd']:+5.1f}%", flush=True)

        sim("Buy & Hold", np.ones(len(rebal_ts)), "Always-In")
        sim("Logit_Base", np.where(p_base_l >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Logit+VelAccel", np.where(p_plus_l >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("V3_VelCube", np.where(p_v3_vel >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Combo (V3Vel+Logit)", np.where(p_combo >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Combo HiConf", np.where(p_combo >= 0.56, 1.0, np.where(p_combo <= 0.44, -1.0, 0.0)), "|p-.5|>=.06")
        sim("Combo Long/Flat", np.where(p_combo >= 0.50, 1.0, 0.0), "Long>=0.50")


def main() -> None:
    fr = pd.read_csv(os.path.join(DATA_DIR, "btc_funding.csv"))

    # 1. Apples-to-apples 4h ablation
    k4h = pd.read_csv(os.path.join(DATA_DIR, "btc_4h.csv"))
    oi4h = pd.read_csv(os.path.join(DATA_DIR, "btc_oi_4h_bybit.csv"))
    f4h_base = build_micro_features(k4h, fr, oi4h, "open_time", "ts")
    base_cols = [c for c in f4h_base.columns if c not in ("dt", "close")]
    f4h = add_velocity_acceleration(f4h_base, k4h, oi4h, "open_time", "ts")
    vel_cols = [c for c in f4h.columns if c not in ("dt", "close") and c not in base_cols]
    print("Velocity & Acceleration cols added:", vel_cols, flush=True)
    run_velocity_ablation("BTC 4H VELOCITY/ACCEL ABLATION", f4h, base_cols, vel_cols, horizons=(1, 3), ppy=365.0 * 6.0, warmup=360, refit_cube=540, rt_cost_bps=4.0)

    # 2. Finer 1h bars (~1.5 - 2 years)
    k1h_path = os.path.join(DATA_DIR, "btc_1h.csv")
    oi1h_path = os.path.join(DATA_DIR, "btc_oi_1h_bybit.csv")
    if not os.path.exists(k1h_path):
        print("\nDownloading Binance 1h klines (since 2025-01-01)...", flush=True)
        k1h = fetch_binance_klines("1h", "2025-01-01")
        k1h.to_csv(k1h_path, index=False)
    else:
        k1h = pd.read_csv(k1h_path)
    if not os.path.exists(oi1h_path):
        print("Downloading Bybit 1h OI (limit_pages=40 -> ~8,000h)...", flush=True)
        oi1h = fetch_bybit_oi("1h", limit_pages=40)
        oi1h.to_csv(oi1h_path, index=False)
    else:
        oi1h = pd.read_csv(oi1h_path)
    print(f"1h data: klines={len(k1h)} ({k1h['dt'].iloc[0]} -> {k1h['dt'].iloc[-1]}), oi={len(oi1h)} ({oi1h['dt'].iloc[0]} -> {oi1h['dt'].iloc[-1]})", flush=True)

    f1h_base = build_micro_features(k1h, fr, oi1h, "open_time", "ts")
    f1h = add_velocity_acceleration(f1h_base, k1h, oi1h, "open_time", "ts")
    run_velocity_ablation("BTC 1H FAST VELOCITY/ACCEL ABLATION", f1h, base_cols, vel_cols, horizons=(1, 4), ppy=365.0 * 24.0, warmup=500, refit_cube=720, rt_cost_bps=4.0)


if __name__ == "__main__":
    main()
