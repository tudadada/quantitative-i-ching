"""Stage historical US (1953-2026), OECD (CA/GB/DE), Global ETF prices, and real-time ALFRED vintage snapshots."""

import os
import shutil
import requests
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SUITE_DIR = os.path.dirname(HERE)
ROOT_DIR = os.path.dirname(SUITE_DIR)
V5_DATA = os.path.join(ROOT_DIR, "Fuzzy_IChing_V5_Recession_EWS", "data")
GLOBAL_DATA = os.path.join(SUITE_DIR, "global_macro_rotation_v3", "data")

DATA_DIR = os.path.join(HERE, "data")
OECD_DIR = os.path.join(DATA_DIR, "oecd")
ASSET_DIR = os.path.join(DATA_DIR, "assets")
ALFRED_DIR = os.path.join(DATA_DIR, "alfred")
for d in (DATA_DIR, OECD_DIR, ASSET_DIR, ALFRED_DIR):
    os.makedirs(d, exist_ok=True)

US_FILES = ["BAA10YM.csv", "CPIAUCSL.csv", "FEDFUNDS.csv", "GS10.csv", "INDPRO.csv", "T10Y2Y.csv", "TB3MS.csv", "UNRATE.csv", "USREC.csv"]
OECD_FILES = ["CA.csv", "DE.csv", "GB.csv"]
ASSET_FILES = ["SPY.csv", "TLT.csv", "GLD.csv", "DBC.csv", "SHY.csv"]

ALFRED_CHECKPOINTS = ["2001-03-01", "2007-12-01", "2020-02-01", "2022-06-01"]
ALFRED_SERIES = ["CPIAUCSL", "UNRATE", "INDPRO"]
HEADERS = {"User-Agent": "Mozilla/5.0"}


def copy_local_datasets() -> None:
    for f in US_FILES:
        src = os.path.join(V5_DATA, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(DATA_DIR, f))
    for f in OECD_FILES:
        src = os.path.join(V5_DATA, "oecd", f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(OECD_DIR, f))
    for f in ASSET_FILES:
        src = os.path.join(GLOBAL_DATA, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(ASSET_DIR, f))
    print("Staged US (1953-2026), OECD (CA/GB/DE), and Global Asset ETFs locally.", flush=True)


def fetch_alfred_vintages() -> None:
    """Fetch exact ALFRED real-time vintage snapshots at historic turning points."""
    for vdate in ALFRED_CHECKPOINTS:
        for sid in ALFRED_SERIES:
            out_path = os.path.join(ALFRED_DIR, f"{sid}_{vdate}.csv")
            if os.path.exists(out_path) and os.path.getsize(out_path) > 100:
                continue
            url = "https://alfred.stlouisfed.org/graph/alfredgraph.csv"
            params = {"id": sid, "vintage_date": vdate, "cosd": "1998-01-01"}
            try:
                r = requests.get(url, params=params, headers=HEADERS, timeout=15)
                r.raise_for_status()
                with open(out_path, "wb") as fh:
                    fh.write(r.content)
                df = pd.read_csv(out_path)
                print(f"  ALFRED {sid:<8} @ {vdate}: {len(df):4d} rows (last={df.iloc[-1, 0]})", flush=True)
            except Exception as exc:
                print(f"  [warn] ALFRED {sid} @ {vdate} skipped ({exc.__class__.__name__})", flush=True)


if __name__ == "__main__":
    copy_local_datasets()
    fetch_alfred_vintages()
