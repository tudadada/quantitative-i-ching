"""Fetch 25+ years Daily and 2-year Hourly (1h) USD/JPY & 24/5 macro futures data."""

import os
import time
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DAILY_DIR = os.path.join(DATA_DIR, "daily")
HOURLY_DIR = os.path.join(DATA_DIR, "hourly")
os.makedirs(DAILY_DIR, exist_ok=True)
os.makedirs(HOURLY_DIR, exist_ok=True)

HEADERS = {"User-Agent": "Mozilla/5.0"}

DAILY_SYMBOLS = {
    "USDJPY": "JPY=X",
    "DXY": "DX-Y.NYB",
    "TNX": "^TNX",
    "FVX": "^FVX",
    "IRX": "^IRX",
    "VIX": "^VIX",
    "SPY": "SPY",
    "N225": "^N225",
    "OIL": "CL=F",
    "GOLD": "GC=F",
}

# 24/5 Futures & FX symbols that trade nearly continuously on 1h bars
HOURLY_SYMBOLS = {
    "USDJPY": "JPY=X",
    "ES": "ES=F",
    "ZN": "ZN=F",
    "EURUSD": "EURUSD=X",
    "DXY": "DX-Y.NYB",
    "CL": "CL=F",
    "GC": "GC=F",
}


def fetch_yahoo_bars(ticker: str, interval: str, period1: int, out_path: str) -> pd.DataFrame:
    if os.path.exists(out_path):
        return pd.read_csv(out_path)
    period2 = int(time.time()) + 3600
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"period1": period1, "period2": period2, "interval": interval, "events": "history"}
    for attempt in range(3):
        try:
            r = requests.get(url, params=params, headers=HEADERS, timeout=25)
            r.raise_for_status()
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(1.5)
    time.sleep(0.35)
    res = r.json()["chart"]["result"][0]
    ts = res["timestamp"]
    q = res["indicators"]["quote"][0]
    fmt = "%Y-%m-%d" if interval == "1d" else "%Y-%m-%d %H:%M:%S"
    df = pd.DataFrame({
        "dt": pd.to_datetime(ts, unit="s").strftime(fmt),
        "open": q.get("open"),
        "high": q.get("high"),
        "low": q.get("low"),
        "close": q.get("close"),
        "volume": q.get("volume", [0] * len(ts)),
    })
    df = df.dropna(subset=["close"]).drop_duplicates(subset=["dt"]).sort_values("dt").reset_index(drop=True)
    df.to_csv(out_path, index=False)
    return df


def main() -> None:
    print("=== 1. DAILY FX + MACRO DATA (since 2000-01-01) ===", flush=True)
    for name, tk in DAILY_SYMBOLS.items():
        df = fetch_yahoo_bars(tk, "1d", 946684800, os.path.join(DAILY_DIR, f"{name}.csv"))
        print(f"  {name:<7} ({tk:<8}): {len(df):5d} bars | {df['dt'].iloc[0]} -> {df['dt'].iloc[-1]} | last={df['close'].iloc[-1]:.3f}", flush=True)

    print("\n=== 2. INTRADAY 1H FX + FUTURES DATA (~720 days) ===", flush=True)
    p1_1h = int(time.time()) - 720 * 86400
    for name, tk in HOURLY_SYMBOLS.items():
        df = fetch_yahoo_bars(tk, "1h", p1_1h, os.path.join(HOURLY_DIR, f"{name}.csv"))
        print(f"  {name:<7} ({tk:<8}): {len(df):5d} bars | {df['dt'].iloc[0]} -> {df['dt'].iloc[-1]} | last={df['close'].iloc[-1]:.3f}", flush=True)


if __name__ == "__main__":
    main()
