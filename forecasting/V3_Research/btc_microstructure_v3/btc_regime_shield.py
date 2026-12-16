"""Test pure-trading (OI/Funding/Taker/Volume) V3.0 as a Low-Turnover Crash Shield & Trend Filter on BTC."""

import os
import numpy as np
import pandas as pd

from btc_tournament import DATA_DIR, _extract_v3_matrix, _perf, build_micro_features
from core_bridge import PolarityMode


def test_shield(label: str, f: pd.DataFrame, ppy: float, warmup: int, refit: int, rt_cost_bps: float = 8.0) -> None:
    cube_cols = ["vol_ratio", "taker_imb_6", "oi_chg_6", "funding_bps", "ema_z", "range_pct"]
    cube_pols = [
        PolarityMode.OneSidedHigh,
        PolarityMode.Symmetric,
        PolarityMode.Symmetric,
        PolarityMode.OneSidedHigh,  # High positive funding = crowded long leverage risk
        PolarityMode.OneSidedHigh,  # Overheated stretched price above EMA
        PolarityMode.OneSidedHigh,
    ]
    fuzzy45 = _extract_v3_matrix(f[cube_cols].values.astype(float), cube_pols, cube_cols, warmup=warmup, refit=refit)
    risk = fuzzy45[:, 44]
    tens = fuzzy45[:, 42]
    ema_cross = f["ema_cross"].values
    px = f["close"].values
    dret = f["close"].pct_change().fillna(0.0).values
    vol_arr = np.maximum(f["vol_12"].values / 100.0 * np.sqrt(ppy), 0.15)

    start_i = warmup + 100
    r_next = dret[start_i + 1 :]

    def run_pos(name: str, raw_pos: np.ndarray) -> None:
        pos = raw_pos[start_i:-1]
        sized = pos * np.clip(0.35 / vol_arr[start_i:-1], 0.3, 1.0)
        prev = np.roll(sized, 1)
        prev[0] = 0.0
        tc = np.abs(sized - prev) * (rt_cost_bps / 2.0 / 10000.0)
        net = sized * r_next - tc
        sw = int(np.sum(np.abs(np.diff(pos)) > 0))
        st = _perf(net, ppy)
        cal = st["cagr"] / max(abs(st["mdd"]), 1e-6)
        print(f"  {name:<34} | Sw={sw:4d} | Tot={st['tot']:+6.1f}% | CAGR={st['cagr']:+5.1f}% | Sh={st['sharpe']:+.2f} | DD={st['mdd']:+5.1f}% | Cal={cal:.2f}", flush=True)

    print(f"\n=== {label} ({f['dt'].iloc[start_i]} -> {f['dt'].iloc[-1]}, RT_cost={rt_cost_bps:.1f}bps) ===", flush=True)
    run_pos("Buy & Hold (Vol-Targeted)", np.ones(len(f)))
    run_pos("EMA 12/36 (Long/Flat)", np.where(ema_cross > 0, 1.0, 0.0))
    run_pos("EMA 12/36 (Long/Short)", np.where(ema_cross > 0, 1.0, -1.0))

    # V3 Microstructure Crash Shield (exit Long when combo = 0.6*risk + 0.4*tens >= 0.55)
    sig = 0.60 * risk + 0.40 * tens
    v3_lf = np.ones(len(f))
    storm = False
    for t in range(1, len(f)):
        if not storm and sig[t] >= 0.55 and sig[t - 1] >= 0.55:
            storm = True
        elif storm and sig[t] <= 0.36:
            storm = False
        if storm:
            v3_lf[t] = 0.0
    run_pos("V3 Micro Shield (Long/Flat)", v3_lf)
    run_pos("EMA 12/36 + V3 Shield (Long/Flat)", np.where((ema_cross > 0) & (v3_lf > 0), 1.0, 0.0))
    # Also test contrarian buy when taker_imb_6 < -0.05 & ema_z < -1.5 & oi_chg_6 < -3% (liquidation flush!)
    liq_flush = (f["taker_imb_6"].values < -0.03) & (f["ema_z"].values < -1.2) & (f["oi_chg_6"].values < -2.0)
    run_pos("EMA L/F + Liquidation Flush Boost", np.where((ema_cross > 0) | liq_flush, 1.0, 0.0))


if __name__ == "__main__":
    fr = pd.read_csv(os.path.join(DATA_DIR, "btc_funding.csv"))
    k1d = pd.read_csv(os.path.join(DATA_DIR, "btc_1d.csv"))
    oi1d = pd.read_csv(os.path.join(DATA_DIR, "btc_oi_1d_bybit.csv"))
    f1d = build_micro_features(k1d, fr, oi1d, "open_time", "ts")
    test_shield("BTC 1D PURE MICROSTRUCTURE SHIELD", f1d, ppy=365.0, warmup=180, refit=180, rt_cost_bps=8.0)

    k4h = pd.read_csv(os.path.join(DATA_DIR, "btc_4h.csv"))
    oi4h = pd.read_csv(os.path.join(DATA_DIR, "btc_oi_4h_bybit.csv"))
    f4h = build_micro_features(k4h, fr, oi4h, "open_time", "ts")
    test_shield("BTC 4H PURE MICROSTRUCTURE SHIELD", f4h, ppy=365.0 * 6.0, warmup=360, refit=540, rt_cost_bps=8.0)
