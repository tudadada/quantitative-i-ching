"""Download and cache 3 years of hourly coastal water-chemistry telemetry from USGS Water Services."""

import os
from typing import Dict, List
import numpy as np
import pandas as pd
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "usgs_water")

STATIONS: Dict[str, str] = {
    "hackberry": "073802512",    # Hackberry Bay NW of Grand Isle, LA (brackish estuary)
    "vermilion": "07386880",     # Vermilion River at Surrey St. at Lafayette, LA
    "atchafalaya": "07381600",   # Lower Atchafalaya River at Morgan City, LA
}

PARAM_MAP: Dict[str, str] = {
    "00010": "temp_c",
    "00095": "cond_us",
    "00300": "do_mgl",
    "00400": "ph",
    "63680": "turb_fnu",
}


def _fetch_chunk(site_id: str, start_dt: str, end_dt: str) -> pd.DataFrame:
    url = "https://waterservices.usgs.gov/nwis/iv/"
    params = {
        "format": "json",
        "sites": site_id,
        "startDT": start_dt,
        "endDT": end_dt,
        "parameterCd": ",".join(PARAM_MAP.keys()),
    }
    r = requests.get(url, params=params, timeout=45)
    r.raise_for_status()
    payload = r.json()
    series_list = payload.get("value", {}).get("timeSeries", [])
    frames: List[pd.DataFrame] = []
    for ts in series_list:
        pcode = ts["variable"]["variableCode"][0]["value"]
        col = PARAM_MAP.get(pcode)
        if not col:
            continue
        vals = ts.get("values", [{}])[0].get("value", [])
        if not vals:
            continue
        rows = []
        for v in vals:
            try:
                num = float(v["value"])
                if num < -1000:  # USGS sentinel e.g. -999999
                    continue
                rows.append((v["dateTime"], num))
            except Exception:
                continue
        if rows:
            df_v = pd.DataFrame(rows, columns=["ts", col])
            df_v["ts"] = pd.to_datetime(df_v["ts"], utc=True)
            df_v = df_v.set_index("ts").resample("1h").mean()
            frames.append(df_v)
    if not frames:
        return pd.DataFrame()
    out = pd.concat(frames, axis=1)
    return out


def fetch_station(key: str, site_id: str) -> pd.DataFrame:
    os.makedirs(DATA_DIR, exist_ok=True)
    out_csv = os.path.join(DATA_DIR, f"{key}_{site_id}_hourly.csv")
    if os.path.exists(out_csv):
        return pd.read_csv(out_csv)

    windows = [
        ("2024-01-01T00:00Z", "2024-07-01T00:00Z"),
        ("2024-07-01T00:00Z", "2025-01-01T00:00Z"),
        ("2025-01-01T00:00Z", "2025-07-01T00:00Z"),
        ("2025-07-01T00:00Z", "2026-01-01T00:00Z"),
        ("2026-01-01T00:00Z", "2026-06-15T00:00Z"),
        ("2026-06-15T00:00Z", "2026-11-25T23:59Z"),
    ]
    parts = []
    for s, e in windows:
        print(f"  Fetching {key} ({site_id}) {s[:10]} -> {e[:10]}...", flush=True)
        part = _fetch_chunk(site_id, s, e)
        if len(part) > 0:
            parts.append(part)

    if not parts:
        return pd.DataFrame()

    df = pd.concat(parts).sort_index()
    df = df[~df.index.duplicated(keep="last")]
    # Reindex to continuous hourly grid and causally ffill up to 3 hours for brief telemetry glitches
    full_idx = pd.date_range(df.index.min(), df.index.max(), freq="1h", tz="UTC")
    df = df.reindex(full_idx).ffill(limit=3)
    df.index.name = "time"
    df = df.reset_index()
    df["time"] = df["time"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df.to_csv(out_csv, index=False)
    return df


def main() -> None:
    for key, sid in STATIONS.items():
        df = fetch_station(key, sid)
        valid_do = df["do_mgl"].dropna()
        print(
            f"Station {key:<10} ({sid}): rows={len(df):5d} | {df['time'].iloc[0]} -> {df['time'].iloc[-1]} | "
            f"DO valid={len(valid_do):5d}, mean={valid_do.mean():.2f}, <5.0mg/L={(valid_do < 5.0).mean()*100:.1f}%, "
            f"<4.0mg/L={(valid_do < 4.0).mean()*100:.1f}%",
            flush=True,
        )


if __name__ == "__main__":
    main()
