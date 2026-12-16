"""Empirical test of pure trading + velocity/acceleration features on BTCUSDT 5m and 15m bars."""

import os
import time
import numpy as np
import pandas as pd
import requests
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from btc_tournament import DATA_DIR, _extract_v3_matrix, _perf
from core_bridge import PolarityMode

HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_recent_klines(interval: str, limit_batches: int = 4) -> pd.DataFrame:
    url = "https://fapi.binance.com/fapi/v1/klines"
    end_ms = int(time.time() * 1000)
    chunks = []
    for _ in range(limit_batches):
        r = requests.get(url, params={"symbol": "BTCUSDT", "interval": interval, "endTime": end_ms, "limit": 1500}, headers=HEADERS, timeout=20)
        r.raise_for_status()
        data = r.json()
        if not data:
            break
        chunks.append(data)
        end_ms = int(data[0][0]) - 1
        time.sleep(0.1)
    rows = [row for ch in reversed(chunks) for row in ch]
    cols = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_vol", "trades", "taker_buy_base", "taker_buy_quote", "ignore"]
    df = pd.DataFrame(rows, columns=cols)
    for c in ["open", "high", "low", "close", "volume", "quote_vol", "trades", "taker_buy_base"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["dt"] = pd.to_datetime(df["open_time"], unit="ms", utc=True).dt.strftime("%Y-%m-%d %H:%M:%S")
    return df.drop_duplicates(subset=["open_time"]).sort_values("open_time").reset_index(drop=True)


def build_fast_features(df: pd.DataFrame, fr: pd.DataFrame) -> pd.DataFrame:
    df = pd.merge_asof(df.sort_values("open_time"), fr.sort_values("fundingTime")[["fundingTime", "fundingRate"]], left_on="open_time", right_on="fundingTime", direction="backward")
    df = df.dropna(subset=["fundingRate"]).reset_index(drop=True)
    c, o, h, l = df["close"], df["open"], df["high"], df["low"]
    v, qv, trd, tb = df["volume"], df["quote_vol"], df["trades"], df["taker_buy_base"]
    rng = np.maximum(h - l, 1e-6)

    f = pd.DataFrame({"dt": df["dt"], "close": c})
    f["ret_1"] = c.pct_change(1) * 100.0
    f["ret_3"] = c.pct_change(3) * 100.0
    f["ret_6"] = c.pct_change(6) * 100.0
    f["ret_12"] = c.pct_change(12) * 100.0
    f["price_accel"] = f["ret_1"].diff(1)
    f["body_ratio"] = (c - o) / rng
    f["wick_imb"] = ((np.minimum(o, c) - l) - (h - np.maximum(o, c))) / rng
    f["range_pct"] = (rng / c) * 100.0
    f["vol_12"] = c.pct_change().rolling(12).std() * 100.0
    ema12 = c.ewm(span=12, adjust=False).mean()
    f["ema_z"] = (c - ema12) / np.maximum(c.pct_change().rolling(12).std() * c, 1e-6)

    f["taker_imb_1"] = (tb / np.maximum(v, 1e-9)) - 0.5
    f["taker_imb_6"] = f["taker_imb_1"].rolling(6).mean()
    f["taker_vel"] = f["taker_imb_1"].diff(1)
    f["vol_ratio"] = v / np.maximum(v.rolling(20).mean(), 1e-9)
    f["vol_vel"] = f["vol_ratio"].diff(1)
    f["trade_rate"] = trd / np.maximum(trd.rolling(20).mean(), 1.0)
    f["trade_rate_vel"] = f["trade_rate"].diff(1)
    f["avg_trade_sz"] = (qv / np.maximum(trd, 1.0)) / np.maximum((qv / np.maximum(trd, 1.0)).rolling(20).mean(), 1e-9)
    f["funding_bps"] = df["fundingRate"] * 10000.0
    return f.dropna().reset_index(drop=True)


def run_subhour_eval(label: str, f: pd.DataFrame, horizons: tuple, ppy: float, rt_cost_bps: float = 4.0) -> None:
    cube_cols = ["trade_rate", "price_accel", "vol_vel", "taker_imb_1", "taker_vel", "ema_z"]
    cube_pols = [PolarityMode.OneSidedHigh, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric, PolarityMode.Symmetric]
    warmup = 400
    v3_mat = _extract_v3_matrix(f[cube_cols].values.astype(float), cube_pols, cube_cols, warmup=warmup, refit=600)
    v3_idx = list(range(0, 18)) + [42, 43, 44]
    feat_cols = [c for c in f.columns if c not in ("dt", "close")]
    X_ml, X_v3 = f[feat_cols].values.astype(float), v3_mat[:, v3_idx]
    px = f["close"].values.astype(float)
    vol_arr = np.maximum(f["vol_12"].values.astype(float) / 100.0 * np.sqrt(ppy), 0.15)
    start_i = warmup + 300

    print(f"\n=== {label} ({f['dt'].iloc[start_i]} -> {f['dt'].iloc[-1]}, N={len(f)-start_i} bars, RT_cost={rt_cost_bps:.1f}bps) ===", flush=True)
    for h in horizons:
        fwd_h = np.full(len(f), np.nan)
        fwd_h[:-h] = px[h:] / px[:-h] - 1.0
        y_up = (fwd_h > 0.0).astype(int)
        rebal_ts = list(range(start_i, len(f) - h, h))
        p_v3 = np.full(len(rebal_ts), 0.5)
        p_lg = np.full(len(rebal_ts), 0.5)
        p_cb = np.full(len(rebal_ts), 0.5)

        sc_v = clf_v = sc_l = clf_l = None
        last_fit = -999
        for i, t in enumerate(rebal_ts):
            if clf_l is None or (i - last_fit) * h >= 200:
                last_fit = i
                tr = np.arange(warmup, t - h + 1, max(1, min(h, 2)))
                tr = tr[np.isfinite(fwd_h[tr])]
                if len(tr) > 900:
                    tr = tr[-900:]
                sc_v = StandardScaler()
                clf_v = LogisticRegression(C=0.1, max_iter=200).fit(sc_v.fit_transform(X_v3[tr]), y_up[tr])
                sc_l = StandardScaler()
                clf_l = LogisticRegression(C=0.05, max_iter=200).fit(sc_l.fit_transform(X_ml[tr]), y_up[tr])
            p_v3[i] = float(clf_v.predict_proba(sc_v.transform(X_v3[t : t + 1]))[0, 1])
            p_lg[i] = float(clf_l.predict_proba(sc_l.transform(X_ml[t : t + 1]))[0, 1])
            p_cb[i] = 0.4 * p_v3[i] + 0.6 * p_lg[i]

        y_ev, ret_ev = y_up[rebal_ts], fwd_h[rebal_ts]
        avg_abs_move_bps = float(np.mean(np.abs(ret_ev)) * 10000.0)
        print(f"--- Horizon={h} bar(s) (N={len(rebal_ts)}, AvgAbsMove={avg_abs_move_bps:.1f}bps vs Cost={rt_cost_bps:.1f}bps) ---", flush=True)
        print(f"  AUC: V3_Vel={roc_auc_score(y_ev, p_v3):.4f} | Logit={roc_auc_score(y_ev, p_lg):.4f} | Combo={roc_auc_score(y_ev, p_cb):.4f}", flush=True)

        def sim(nm: str, pos: np.ndarray, lbl: str) -> None:
            sized = pos * np.clip(0.35 / vol_arr[rebal_ts], 0.3, 1.0)
            prev = np.roll(sized, 1)
            prev[0] = 0.0
            tc = np.abs(sized - prev) * (rt_cost_bps / 2.0 / 10000.0)
            net = sized * ret_ev - tc
            act = np.abs(pos) > 0
            if act.sum() < 15:
                print(f"  {nm:<18} ({lbl:<11}): too few ({act.sum()})", flush=True)
                return
            win = float((np.sign(pos[act]) == np.where(ret_ev[act] > 0, 1, -1)).mean() * 100.0)
            pf = net[act & (net > 0)].sum() / max(abs(net[act & (net < 0)].sum()), 1e-9)
            st = _perf(net, ppy / h)
            print(f"  {nm:<18} ({lbl:<11}): N={act.sum():4d} | Win={win:5.1f}% | PF={pf:.2f} | Tot={st['tot']:+6.1f}% | Sh={st['sharpe']:+.2f} | DD={st['mdd']:+5.1f}%", flush=True)

        sim("Buy & Hold", np.ones(len(rebal_ts)), "Always-In")
        sim("V3_Vel", np.where(p_v3 >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Logit_Vel", np.where(p_lg >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Combo_Vel", np.where(p_cb >= 0.50, 1.0, -1.0), "p>=0.50")
        sim("Combo HiConf", np.where(p_cb >= 0.56, 1.0, np.where(p_cb <= 0.44, -1.0, 0.0)), "|p-.5|>=.06")


def main() -> None:
    fr = pd.read_csv(os.path.join(DATA_DIR, "btc_funding.csv"))
    for iv, ppy, batches, hs in [
        ("5m", 365.0 * 24.0 * 12.0, 4, (1, 3)),   # 6,000 x 5m bars (~21 days) -> 5m & 15m hold
        ("15m", 365.0 * 24.0 * 4.0, 4, (1, 4)),   # 6,000 x 15m bars (~62 days) -> 15m & 60m hold
    ]:
        p_csv = os.path.join(DATA_DIR, f"btc_{iv}.csv")
        df_k = fetch_recent_klines(iv, limit_batches=batches)
        df_k.to_csv(p_csv, index=False)
        f = build_fast_features(df_k, fr)
        run_subhour_eval(f"BTC {iv.upper()} ULTRA-FAST TEST", f, horizons=hs, ppy=ppy, rt_cost_bps=4.0)


if __name__ == "__main__":
    main()
