"""Fetch pure BTCUSDT perpetual futures trading data: OHLCV, Taker Buy Vol, Funding Rate, and Open Interest."""

import os
import time
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_binance_klines(interval: str = "4h", start_str: str = "2020-01-01") -> pd.DataFrame:
    """Fetch BTCUSDT perpetual klines (OHLC + Volume + Trades + TakerBuyVol) via fapi.binance.com."""
    url = "https://fapi.binance.com/fapi/v1/klines"
    start_ms = int(pd.Timestamp(start_str, tz="UTC").timestamp() * 1000)
    end_ms = int(time.time() * 1000)
    rows = []
    cur = start_ms
    while cur < end_ms:
        r = requests.get(url, params={"symbol": "BTCUSDT", "interval": interval, "startTime": cur, "limit": 1500}, headers=HEADERS, timeout=20)
        r.raise_for_status()
        data = r.json()
        if not data:
            break
        rows.extend(data)
        nxt = int(data[-1][0]) + 1
        if nxt <= cur:
            break
        cur = nxt
        if len(data) < 1500:
            break
        time.sleep(0.1)

    cols = [
        "open_time", "open", "high", "low", "close", "volume",
        "close_time", "quote_vol", "trades", "taker_buy_base", "taker_buy_quote", "ignore",
    ]
    df = pd.DataFrame(rows, columns=cols)
    for c in ["open", "high", "low", "close", "volume", "quote_vol", "trades", "taker_buy_base", "taker_buy_quote"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["dt"] = pd.to_datetime(df["open_time"], unit="ms", utc=True).dt.strftime("%Y-%m-%d %H:%M:%S")
    df = df.drop_duplicates(subset=["open_time"]).sort_values("open_time").reset_index(drop=True)
    return df[["open_time", "dt", "open", "high", "low", "close", "volume", "quote_vol", "trades", "taker_buy_base", "taker_buy_quote"]]


def fetch_binance_funding(start_str: str = "2020-01-01") -> pd.DataFrame:
    url = "https://fapi.binance.com/fapi/v1/fundingRate"
    start_ms = int(pd.Timestamp(start_str, tz="UTC").timestamp() * 1000)
    end_ms = int(time.time() * 1000)
    rows = []
    cur = start_ms
    while cur < end_ms:
        r = requests.get(url, params={"symbol": "BTCUSDT", "startTime": cur, "limit": 1000}, headers=HEADERS, timeout=20)
        r.raise_for_status()
        data = r.json()
        if not data:
            break
        rows.extend(data)
        nxt = int(data[-1]["fundingTime"]) + 1
        if nxt <= cur or len(data) < 1000:
            break
        cur = nxt
        time.sleep(0.1)
    df = pd.DataFrame(rows)
    df["fundingTime"] = pd.to_numeric(df["fundingTime"])
    df["fundingRate"] = pd.to_numeric(df["fundingRate"])
    df["dt"] = pd.to_datetime(df["fundingTime"], unit="ms", utc=True).dt.strftime("%Y-%m-%d %H:%M:%S")
    return df[["fundingTime", "dt", "fundingRate"]].drop_duplicates(subset=["fundingTime"]).sort_values("fundingTime").reset_index(drop=True)


def fetch_bybit_oi(interval: str = "4h", limit_pages: int = 25) -> pd.DataFrame:
    """Fetch multi-year Open Interest history for BTCUSDT perpetual from Bybit v5 public API."""
    url = "https://api.bybit.com/v5/market/open-interest"
    cursor = ""
    rows = []
    for _ in range(limit_pages):
        params = {"category": "linear", "symbol": "BTCUSDT", "intervalTime": interval, "limit": 200}
        if cursor:
            params["cursor"] = cursor
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        r.raise_for_status()
        j = r.json()
        lst = j.get("result", {}).get("list", [])
        if not lst:
            break
        rows.extend(lst)
        cursor = j.get("result", {}).get("nextPageCursor", "")
        if not cursor:
            break
        time.sleep(0.1)
    if not rows:
        return pd.DataFrame(columns=["ts", "dt", "openInterest"])
    df = pd.DataFrame(rows)
    df["ts"] = pd.to_numeric(df["timestamp"])
    df["openInterest"] = pd.to_numeric(df["openInterest"])
    df["dt"] = pd.to_datetime(df["ts"], unit="ms", utc=True).dt.strftime("%Y-%m-%d %H:%M:%S")
    return df[["ts", "dt", "openInterest"]].drop_duplicates(subset=["ts"]).sort_values("ts").reset_index(drop=True)


def fetch_binance_oi_recent(period: str = "4h") -> pd.DataFrame:
    url = "https://fapi.binance.com/futures/data/openInterestHist"
    r = requests.get(url, params={"symbol": "BTCUSDT", "period": period, "limit": 500}, headers=HEADERS, timeout=20)
    r.raise_for_status()
    df = pd.DataFrame(r.json())
    df["ts"] = pd.to_numeric(df["timestamp"])
    df["sumOpenInterest"] = pd.to_numeric(df["sumOpenInterest"])
    df["sumOpenInterestValue"] = pd.to_numeric(df["sumOpenInterestValue"])
    df["dt"] = pd.to_datetime(df["ts"], unit="ms", utc=True).dt.strftime("%Y-%m-%d %H:%M:%S")
    return df[["ts", "dt", "sumOpenInterest", "sumOpenInterestValue"]].sort_values("ts").reset_index(drop=True)


def main() -> None:
    print("=== FETCHING BTCUSDT PURE TRADING DATA ===", flush=True)
    k4h = fetch_binance_klines("4h", "2020-01-01")
    k4h.to_csv(os.path.join(DATA_DIR, "btc_4h.csv"), index=False)
    print(f"  Binance 4h klines : {len(k4h):5d} bars | {k4h['dt'].iloc[0]} -> {k4h['dt'].iloc[-1]} | last={k4h['close'].iloc[-1]:.2f}", flush=True)

    k1d = fetch_binance_klines("1d", "2020-01-01")
    k1d.to_csv(os.path.join(DATA_DIR, "btc_1d.csv"), index=False)
    print(f"  Binance 1d klines : {len(k1d):5d} bars | {k1d['dt'].iloc[0]} -> {k1d['dt'].iloc[-1]} | last={k1d['close'].iloc[-1]:.2f}", flush=True)

    fr = fetch_binance_funding("2020-01-01")
    fr.to_csv(os.path.join(DATA_DIR, "btc_funding.csv"), index=False)
    print(f"  Binance funding   : {len(fr):5d} rows | {fr['dt'].iloc[0]} -> {fr['dt'].iloc[-1]} | last={fr['fundingRate'].iloc[-1]*10000:.2f}bps", flush=True)

    try:
        oi_bybit_1d = fetch_bybit_oi("1d", limit_pages=15)
        oi_bybit_1d.to_csv(os.path.join(DATA_DIR, "btc_oi_1d_bybit.csv"), index=False)
        print(f"  Bybit OI (1d)     : {len(oi_bybit_1d):5d} rows | {oi_bybit_1d['dt'].iloc[0]} -> {oi_bybit_1d['dt'].iloc[-1]}", flush=True)
    except Exception as exc:
        print(f"  Bybit OI (1d) skipped: {exc}", flush=True)

    try:
        oi_bybit_4h = fetch_bybit_oi("4h", limit_pages=40)
        oi_bybit_4h.to_csv(os.path.join(DATA_DIR, "btc_oi_4h_bybit.csv"), index=False)
        print(f"  Bybit OI (4h)     : {len(oi_bybit_4h):5d} rows | {oi_bybit_4h['dt'].iloc[0]} -> {oi_bybit_4h['dt'].iloc[-1]}", flush=True)
    except Exception as exc:
        print(f"  Bybit OI (4h) skipped: {exc}", flush=True)

    try:
        oi_bin = fetch_binance_oi_recent("4h")
        oi_bin.to_csv(os.path.join(DATA_DIR, "btc_oi_4h_binance_recent.csv"), index=False)
        print(f"  Binance OI recent : {len(oi_bin):5d} rows | {oi_bin['dt'].iloc[0]} -> {oi_bin['dt'].iloc[-1]}", flush=True)
    except Exception as exc:
        print(f"  Binance OI recent skipped: {exc}", flush=True)


if __name__ == "__main__":
    main()
