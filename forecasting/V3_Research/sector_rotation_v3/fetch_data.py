"""Download clean daily historical prices (1998-2026) for US Sector Rotation Lab."""

import os
import time
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

SYMBOLS = {
    "SPY": "SPY",
    "XLK": "XLK",
    "XLE": "XLE",
    "XLF": "XLF",
    "XLU": "XLU",
    "XLI": "XLI",
    "XLV": "XLV",
    "XLP": "XLP",
    "XLY": "XLY",
    "TLT": "TLT",
    "IEF": "IEF",
    "GLD": "GLD",
    "HYG": "HYG",
    "VIX": "^VIX",
    "TNX": "^TNX",
    "IRX": "^IRX",
    "DXY": "DX-Y.NYB",
}

HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_yahoo(name: str, ticker: str, period1: int = 912470400) -> pd.DataFrame:
    """Fetch adjusted close (fallback to close) from Yahoo Finance v8 chart API."""
    period2 = int(time.time()) + 86400
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"period1": period1, "period2": period2, "interval": "1d", "events": "history"}
    resp = requests.get(url, params=params, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    chart = resp.json()["chart"]["result"][0]
    ts = chart["timestamp"]
    quote = chart["indicators"]["quote"][0]
    adj = chart["indicators"].get("adjclose", [{}])[0].get("adjclose")
    close = adj if adj is not None and name not in ("VIX", "TNX", "IRX", "DXY") else quote["close"]
    df = pd.DataFrame({
        "date": pd.to_datetime(ts, unit="s").strftime("%Y-%m-%d"),
        "close": close,
        "raw_close": quote["close"],
        "volume": quote.get("volume", [0] * len(ts)),
    })
    df = df.dropna(subset=["close"]).drop_duplicates(subset=["date"]).sort_values("date").reset_index(drop=True)
    return df


def main() -> None:
    for name, ticker in SYMBOLS.items():
        out_path = os.path.join(DATA_DIR, f"{name}.csv")
        df = fetch_yahoo(name, ticker)
        df.to_csv(out_path, index=False)
        print(f"  {name:<5} ({ticker:<8}): {len(df):5d} rows | {df['date'].iloc[0]} -> {df['date'].iloc[-1]} | last={df['close'].iloc[-1]:.2f}", flush=True)


if __name__ == "__main__":
    main()
