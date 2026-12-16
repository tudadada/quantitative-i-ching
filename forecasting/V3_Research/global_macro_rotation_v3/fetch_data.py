"""Download ~20 years of daily Global Multi-Asset ETFs & FRED Macro series (2004-2026)."""

import os
import time
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
FRED_DIR = os.path.join(DATA_DIR, "fred")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(FRED_DIR, exist_ok=True)

YAHOO_SYMBOLS = {
    "SPY": "SPY",         # US Equities
    "VGK": "VGK",         # Europe Equities
    "EWJ": "EWJ",         # Japan Equities
    "EEM": "EEM",         # Emerging Markets / Asia Equities
    "GLD": "GLD",         # Gold
    "DBC": "DBC",         # Broad Commodities (Energy, Metals, Ags)
    "TIP": "TIP",         # US TIPS Inflation-Protected Real Bonds
    "TLT": "TLT",         # US 20+ Year Nominal Treasury Bonds
    "IEF": "IEF",         # US 7-10 Year Treasury Bonds
    "SHY": "SHY",         # US 1-3 Year Treasury (Cash / Defensive Anchor)
    "HYG": "HYG",         # High Yield Corporate Credit
    "LQD": "LQD",         # Investment Grade Corporate Credit
    "UUP": "UUP",         # US Dollar Index ETF (backup macro proxy)
    "VIX": "^VIX",        # Cboe Volatility Index
    "TNX": "^TNX",        # US 10Y Treasury Yield
    "IRX": "^IRX",        # US 3M T-Bill Yield
    "DXY": "DX-Y.NYB",    # US Dollar Index
}

FRED_SERIES = [
    "CPIAUCSL",       # Monthly US CPI (shifted 1 month for publication lag)
    "BAA10YM",        # Moody's BAA Corporate Bond Spread over 10Y
    "BAMLH0A0HYM2",   # Daily ICE BofA US High Yield Option-Adjusted Spread
    "T10YIE",         # Daily 10-Year Breakeven Inflation Rate
    "T10Y2Y",         # Daily 10Y - 2Y Treasury Spread
]

LOCAL_FRED_FALLBACK = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "economic_radar_v3", "data", "macro"
)

HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_yahoo(name: str, ticker: str, period1: int = 1072915200) -> pd.DataFrame:
    """Fetch adjusted close (fallback to close) from Yahoo Finance v8 chart API (since 2004-01-01)."""
    period2 = int(time.time()) + 86400
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"period1": period1, "period2": period2, "interval": "1d", "events": "history"}
    resp = requests.get(url, params=params, headers=HEADERS, timeout=25)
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


def fetch_fred(series_id: str) -> pd.DataFrame:
    """Fetch public FRED CSV (from 2000-01-01) with local cache fallback."""
    out_path = os.path.join(FRED_DIR, f"{series_id}.csv")
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
    try:
        resp = requests.get(url, params={"id": series_id, "cosd": "2000-01-01"}, headers=HEADERS, timeout=45)
        resp.raise_for_status()
        with open(out_path, "wb") as f:
            f.write(resp.content)
    except Exception as exc:
        fb = os.path.join(LOCAL_FRED_FALLBACK, f"{series_id}.csv")
        if os.path.exists(fb):
            with open(fb, "rb") as src, open(out_path, "wb") as dst:
                dst.write(src.read())
            print(f"  [fallback] {series_id} loaded from local economic_radar_v3 cache ({exc.__class__.__name__})", flush=True)
        else:
            print(f"  [warn] {series_id} fetch skipped ({exc.__class__.__name__})", flush=True)
            return pd.DataFrame(columns=["date", "val"])
    df = pd.read_csv(out_path)
    df.columns = ["date", "val"]
    df["val"] = pd.to_numeric(df["val"], errors="coerce")
    df = df.dropna(subset=["val"]).reset_index(drop=True)
    return df


def main() -> None:
    print("=== FETCHING GLOBAL MULTI-ASSET ETFs (YAHOO FINANCE) ===", flush=True)
    for name, ticker in YAHOO_SYMBOLS.items():
        df = fetch_yahoo(name, ticker)
        df.to_csv(os.path.join(DATA_DIR, f"{name}.csv"), index=False)
        print(
            f"  {name:<5} ({ticker:<8}): {len(df):5d} rows | {df['date'].iloc[0]} -> {df['date'].iloc[-1]} | last={df['close'].iloc[-1]:.2f}",
            flush=True,
        )

    print("\n=== FETCHING FRED MACRO SERIES ===", flush=True)
    for sid in FRED_SERIES:
        df = fetch_fred(sid)
        if len(df) > 0:
            print(
                f"  {sid:<14}: {len(df):5d} rows | {df['date'].iloc[0]} -> {df['date'].iloc[-1]} | last={df['val'].iloc[-1]:.2f}",
                flush=True,
            )


if __name__ == "__main__":
    main()
