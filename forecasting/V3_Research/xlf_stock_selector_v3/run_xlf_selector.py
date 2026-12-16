"""Download and evaluate Top-10 XLF constituent stocks using untouched V3.0 + Meta5."""

import os
import time
from typing import Dict, List
import numpy as np
import pandas as pd
import requests
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
from sklearn.preprocessing import StandardScaler

from core_bridge import compute_v3_fuzzy_matrix, perf_metrics

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
ROOT_DIR = os.path.dirname(BASE_DIR)
SR_DATA_DIR = os.path.join(ROOT_DIR, "sector_rotation_v3", "data")
MACRO_DIR = os.path.join(ROOT_DIR, "economic_radar_v3", "data", "macro")
os.makedirs(DATA_DIR, exist_ok=True)

XLF_TOP10: List[str] = ["BRK-B", "JPM", "V", "MA", "BAC", "WFC", "GS", "MS", "AXP", "BLK"]
HEADERS = {"User-Agent": "Mozilla/5.0"}
MACRO_CUBE_COLS = ["vix_lvl", "vix_chg20", "curve_10y_3m", "tnx_chg20", "dxy_ret20", "spy_dd60"]
EXTRA_MACRO_COLS = ["spy_ret20", "spy_ret60", "xlf_spy_rel20", "cpi_yoy_lag1", "baa_lag1"]
STOCK_ML_COLS = [
    "ret_10", "ret_20", "ret_60", "ret_120",
    "rel_20", "rel_60", "rel_120",
    "vol_20", "sharpe_20", "sharpe_60", "sharpe_120",
    "dd_60", "ma_z50", "ma_z200",
]


def fetch_stock(ticker: str, period1: int = 1104537600) -> pd.DataFrame:
    """Download daily adjusted close since 2005-01-01 from Yahoo Finance."""
    out_path = os.path.join(DATA_DIR, f"{ticker}.csv")
    if os.path.exists(out_path):
        return pd.read_csv(out_path)
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"period1": period1, "period2": int(time.time()) + 86400, "interval": "1d", "events": "history"}
    r = requests.get(url, params=params, headers=HEADERS, timeout=20)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    ts = res["timestamp"]
    quote = res["indicators"]["quote"][0]
    adj = res["indicators"].get("adjclose", [{}])[0].get("adjclose")
    close = adj if adj is not None else quote["close"]
    df = pd.DataFrame({"date": pd.to_datetime(ts, unit="s").strftime("%Y-%m-%d"), "close": close})
    df = df.dropna(subset=["close"]).drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)
    df.to_csv(out_path, index=False)
    return df


def _load_macro_lagged() -> pd.DataFrame:
    def _fred(name: str) -> pd.DataFrame:
        d = pd.read_csv(os.path.join(MACRO_DIR, f"{name}.csv"))
        d.columns = ["date", "val"]
        d["val"] = pd.to_numeric(d["val"], errors="coerce")
        d["ym"] = d["date"].str.slice(0, 7)
        return d.dropna(subset=["val"]).groupby("ym", as_index=False)["val"].mean().rename(columns={"val": name})

    m = _fred("CPIAUCSL").merge(_fred("BAA10YM"), on="ym", how="inner")
    m = m.sort_values("ym").reset_index(drop=True)
    m["cpi_yoy_lag1"] = (m["CPIAUCSL"].pct_change(12) * 100.0).shift(1)
    m["baa_lag1"] = m["BAA10YM"].shift(1)
    return m[["ym", "cpi_yoy_lag1", "baa_lag1"]].dropna()


def load_xlf_dataset():
    print("=== STEP 1: FETCHING / LOADING TOP-10 XLF HOLDINGS ===", flush=True)
    df = None
    for sym in ["SPY", "XLF", "VIX", "TNX", "IRX", "DXY"]:
        sub = pd.read_csv(os.path.join(SR_DATA_DIR, f"{sym}.csv"))[["date", "close"]].rename(columns={"close": sym})
        df = sub if df is None else df.merge(sub, on="date", how="inner" if sym in ("SPY", "XLF") else "left")

    for tk in XLF_TOP10:
        d = fetch_stock(tk)
        print(f"  {tk:<6}: {len(d):4d} rows | {d['date'].iloc[0]} -> {d['date'].iloc[-1]} | last={d['close'].iloc[-1]:.2f}", flush=True)
        df = df.merge(d[["date", "close"]].rename(columns={"close": tk}), on="date", how="inner")

    df = df.sort_values("date").ffill().reset_index(drop=True)
    df["ym"] = df["date"].str.slice(0, 7)
    df = df.merge(_load_macro_lagged(), on="ym", how="left").ffill()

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
    macro_f["cpi_yoy_lag1"] = df["cpi_yoy_lag1"]
    macro_f["baa_lag1"] = df["baa_lag1"]

    stock_feats: Dict[str, pd.DataFrame] = {}
    for tk in XLF_TOP10:
        p = df[tk]
        af = pd.DataFrame({"date": df["date"]})
        af["ret_10"] = p.pct_change(10)
        af["ret_20"] = p.pct_change(20)
        af["ret_60"] = p.pct_change(60)
        af["ret_120"] = p.pct_change(120)
        # Relative to XLF itself (pure intra-sector alpha!)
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
    for col in MACRO_CUBE_COLS + EXTRA_MACRO_COLS:
        valid &= macro_f[col].notna()
    for tk in XLF_TOP10:
        valid &= stock_feats[tk]["ma_z200"].notna()
    s_idx = int(np.where(valid)[0][0])
    df = df.iloc[s_idx:].reset_index(drop=True)
    macro_f = macro_f.iloc[s_idx:].reset_index(drop=True)
    for tk in XLF_TOP10:
        stock_feats[tk] = stock_feats[tk].iloc[s_idx:].reset_index(drop=True)
    return df, macro_f, stock_feats


def _z_row(v: np.ndarray) -> np.ndarray:
    return (v - v.mean()) / max(float(v.std()), 1e-6)


def run_xlf_selector(horizon: int = 20, top_k: int = 3, cost_bps: float = 10.0) -> None:
    df, macro_f, stock_feats = load_xlf_dataset()
    fuzzy45 = compute_v3_fuzzy_matrix(macro_f, warmup=252, refit=252)

    n = len(df)
    prices = df[XLF_TOP10].values.astype(float)
    daily_rets = np.zeros_like(prices)
    daily_rets[1:] = prices[1:] / prices[:-1] - 1.0
    xlf_rets = df["XLF"].pct_change().fillna(0.0).values.astype(float)

    fwd_h = np.full((n, len(XLF_TOP10)), np.nan)
    for t in range(n - horizon):
        fwd_h[t] = prices[t + horizon] / prices[t] - 1.0
    ew_fwd_h = np.zeros((n, 1))
    ew_fwd_h[: n - horizon, 0] = np.mean(fwd_h[: n - horizon], axis=1)
    y_excess = fwd_h - ew_fwd_h
    y_win = (y_excess > 0.0).astype(int)

    X_macro_raw = macro_f[MACRO_CUBE_COLS + EXTRA_MACRO_COLS].values.astype(float)
    X_stk = np.stack([stock_feats[tk][STOCK_ML_COLS].values.astype(float) for tk in XLF_TOP10], axis=1)
    vol20_mat = np.stack([stock_feats[tk]["vol_20"].values.astype(float) for tk in XLF_TOP10], axis=1)
    v3_idx = list(range(0, 18)) + [42, 43, 44]

    def fit_heads(t_end: int):
        tr_ts = np.arange(252, t_end - horizon + 1, 5)
        tr_ts = tr_ts[np.isfinite(fwd_h[tr_ts]).all(axis=1)]
        if len(tr_ts) > 300:
            tr_ts = tr_ts[-300:]
        X_v3_tr = fuzzy45[tr_ts][:, v3_idx]
        v3_c, rd_m = [], []
        for j in range(len(XLF_TOP10)):
            sc_v3 = StandardScaler()
            clf_j = LogisticRegression(C=0.2, max_iter=300).fit(sc_v3.fit_transform(X_v3_tr), y_win[tr_ts, j])
            v3_c.append((sc_v3, clf_j))
            Xj = np.hstack([X_macro_raw[tr_ts], X_stk[tr_ts, j]])
            sc_r = StandardScaler()
            rd = Ridge(alpha=150.0).fit(sc_r.fit_transform(Xj), y_excess[tr_ts, j])
            rd_m.append((sc_r, rd))
        return v3_c, rd_m

    def score_day(t: int, v3_c, rd_m):
        sh_blend = 0.25 * X_stk[t, :, 8] + 0.45 * X_stk[t, :, 9] + 0.30 * X_stk[t, :, 10]
        p_v3 = np.zeros(len(XLF_TOP10))
        r_rd = np.zeros(len(XLF_TOP10))
        for j in range(len(XLF_TOP10)):
            sc_v3, clf_j = v3_c[j]
            p_v3[j] = float(clf_j.predict_proba(sc_v3.transform(fuzzy45[t : t + 1, v3_idx]))[0, 1])
            sc_r, rd = rd_m[j]
            Xj_t = sc_r.transform(np.hstack([X_macro_raw[t], X_stk[t, j]]).reshape(1, -1))
            r_rd[j] = float(rd.predict(Xj_t)[0])
        meta = 0.40 * _z_row(p_v3) + 0.35 * _z_row(r_rd) + 0.25 * _z_row(sh_blend)
        return meta, p_v3, r_rd, sh_blend

    START_T = 504
    rebal_ts = list(range(START_T, n - horizon, horizon))
    algos = ["SharpeMom_Top3", "V3_Fuzzy45_Top3", "Ridge_Top3", "Meta5_XLF_Top3"]
    scores_all = {a: np.zeros((len(rebal_ts), len(XLF_TOP10))) for a in algos}
    port_rets = {a: [] for a in algos}
    prev_w = {a: np.zeros(len(XLF_TOP10)) for a in algos}

    v3_c, rd_m = None, None
    last_fit = -999
    for r_idx, t in enumerate(rebal_ts):
        if v3_c is None or (r_idx - last_fit) >= 12:
            last_fit = r_idx
            v3_c, rd_m = fit_heads(t)
        meta, p_v3, r_rd, sh_b = score_day(t, v3_c, rd_m)
        scores_all["SharpeMom_Top3"][r_idx] = sh_b
        scores_all["V3_Fuzzy45_Top3"][r_idx] = p_v3
        scores_all["Ridge_Top3"][r_idx] = r_rd
        scores_all["Meta5_XLF_Top3"][r_idx] = meta

        for a in algos:
            sc = scores_all[a][r_idx]
            picks = np.argsort(sc)[-top_k:]
            w = np.zeros(len(XLF_TOP10))
            if a == "Meta5_XLF_Top3":
                iv = 1.0 / vol20_mat[t, picks]
                w[picks] = iv / iv.sum()
            else:
                w[picks] = 1.0 / top_k
            tc = float(np.abs(w - prev_w[a]).sum()) * (cost_bps / 10000.0)
            seg = daily_rets[t + 1 : t + horizon + 1] @ w
            seg[0] -= tc
            port_rets[a].append(seg)
            prev_w[a] = w

    es, ee = rebal_ts[0], rebal_ts[-1] + horizon
    xlf_eval = xlf_rets[es:ee]
    ew_eval = daily_rets[es:ee].mean(axis=1)
    print(f"\n=== INTRA-XLF STOCK SELECTION BACKTEST ({df['date'].iloc[es]} -> {df['date'].iloc[ee-1]}, N={len(rebal_ts)} x 20d, cost=10bps) ===")
    m_xlf = perf_metrics(xlf_eval)
    m_ew = perf_metrics(ew_eval)
    print(f"{'Buy & Hold XLF':<22} | Total={m_xlf['tot']:+7.1f}% | CAGR={m_xlf['cagr']:5.2f}% | Sharpe={m_xlf['sharpe']:.2f} | MaxDD={m_xlf['mdd']:+5.1f}% | Calmar={m_xlf['calmar']:.2f}")
    print(f"{'Equal-Weight Top-10':<22} | Total={m_ew['tot']:+7.1f}% | CAGR={m_ew['cagr']:5.2f}% | Sharpe={m_ew['sharpe']:.2f} | MaxDD={m_ew['mdd']:+5.1f}% | Calmar={m_ew['calmar']:.2f}")
    for a in algos:
        ma = perf_metrics(np.concatenate(port_rets[a]))
        auc = float(roc_auc_score(y_win[rebal_ts].reshape(-1), scores_all[a].reshape(-1)))
        top1_idx = np.argmax(scores_all[a], axis=1)
        top1_win = float(np.mean([fwd_h[rebal_ts[i], top1_idx[i]] > 0 for i in range(len(rebal_ts))]) * 100.0)
        print(f"{a:<22} | Total={ma['tot']:+7.1f}% | CAGR={ma['cagr']:5.2f}% | Sharpe={ma['sharpe']:.2f} | MaxDD={ma['mdd']:+5.1f}% | Calmar={ma['calmar']:.2f} | AUC={auc:.4f} | Top1Win={top1_win:5.1f}%")

    # Live ranking as of latest date
    v3_live, rd_live = fit_heads(n - 1)
    meta_l, pv3_l, rrd_l, sh_l = score_day(n - 1, v3_live, rd_live)
    picks_l = np.argsort(meta_l)[-top_k:]
    w_l = np.zeros(len(XLF_TOP10))
    iv_l = 1.0 / vol20_mat[n - 1, picks_l]
    w_l[picks_l] = iv_l / iv_l.sum()

    print(f"\n=== LIVE TOP-10 XLF STOCK RANKING AS OF {df['date'].iloc[-1]} (Meta5 Top-3 InvVol) ===")
    for rk, j in enumerate(np.argsort(meta_l)[::-1], 1):
        wt = f"{w_l[j]*100:5.1f}%" if w_l[j] > 0 else "  0.0%"
        print(f"  #{rk:2d} {XLF_TOP10[j]:<5} (Price={prices[n-1,j]:7.2f}) | Weight={wt} | Meta={meta_l[j]:+5.2f} | V3_P={pv3_l[j]*100:5.1f}% | RidgeExp={rrd_l[j]*100:+6.2f}% | Sharpe={sh_l[j]:+5.2f} | 60dRet={X_stk[n-1,j,2]*100:+6.2f}% | Vol20={vol20_mat[n-1,j]*100:5.1f}%")


if __name__ == "__main__":
    run_xlf_selector()
