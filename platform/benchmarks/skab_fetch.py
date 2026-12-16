"""Download and cache all 35 real experimental CSVs from waico/SKAB."""

import os
from typing import Dict, List, Tuple
import pandas as pd
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data", "skab")
RAW_BASE = "https://raw.githubusercontent.com/waico/SKAB/master/data"

GROUPS: Dict[str, List[str]] = {
    "anomaly-free": ["anomaly-free.csv"],
    "valve1": [f"{i}.csv" for i in range(16)],
    "valve2": [f"{i}.csv" for i in range(4)],
    "other": [f"{i}.csv" for i in range(1, 15)],
}

SENSOR_COLS: List[str] = [
    "Accelerometer1RMS",
    "Accelerometer2RMS",
    "Current",
    "Pressure",
    "Temperature",
    "Thermocouple",
    "Voltage",
    "Volume Flow RateRMS",
]


def fetch_all_skab() -> List[Tuple[str, str, str]]:
    """Downloads missing SKAB CSV files and returns (group, filename, local_path) tuples."""
    downloaded = 0
    files: List[Tuple[str, str, str]] = []
    for grp, names in GROUPS.items():
        grp_dir = os.path.join(DATA_DIR, grp)
        os.makedirs(grp_dir, exist_ok=True)
        for fname in names:
            out_path = os.path.join(grp_dir, fname)
            if not os.path.exists(out_path):
                url = f"{RAW_BASE}/{grp}/{fname}"
                r = requests.get(url, timeout=20)
                r.raise_for_status()
                with open(out_path, "wb") as f:
                    f.write(r.content)
                downloaded += 1
            files.append((grp, fname, out_path))
    print(f"SKAB cache ready: {len(files)} files ({downloaded} newly downloaded) in {DATA_DIR}", flush=True)
    return files


def inspect_skab_runs() -> None:
    files = fetch_all_skab()
    total_rows = 0
    total_anom = 0
    for grp in ("valve1", "valve2", "other"):
        grp_files = [(g, fn, p) for g, fn, p in files if g == grp]
        n_rows = 0
        n_anom = 0
        first_anom_idxs = []
        for _, _, p in grp_files:
            df = pd.read_csv(p, sep=";")
            n_rows += len(df)
            anom = (df["anomaly"] > 0.5).values
            n_anom += int(anom.sum())
            if anom.any():
                first_anom_idxs.append(int(anom.argmax()))
        total_rows += n_rows
        total_anom += n_anom
        print(
            f"  {grp:<8}: {len(grp_files):2d} runs | rows={n_rows:6d} | anomaly={n_anom:5d} ({n_anom/max(n_rows,1)*100:4.1f}%) | "
            f"min/med first-anomaly idx={min(first_anom_idxs) if first_anom_idxs else -1}/{sorted(first_anom_idxs)[len(first_anom_idxs)//2] if first_anom_idxs else -1}",
            flush=True,
        )
    print(f"  TOTAL LABELED: 34 runs | rows={total_rows} | anomaly={total_anom} ({total_anom/max(total_rows,1)*100:.1f}%)", flush=True)


if __name__ == "__main__":
    inspect_skab_runs()
