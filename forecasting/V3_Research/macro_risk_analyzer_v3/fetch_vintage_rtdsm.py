"""Download & parse Philadelphia Fed Real-Time Data Set for Macroeconomists (RTDSM) Point-in-Time Vintages."""

import os
import re
import numpy as np
import pandas as pd
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
VINTAGE_DIR = os.path.join(HERE, "data", "vintage")
os.makedirs(VINTAGE_DIR, exist_ok=True)

FILES = {
    "cpiQvMd.xlsx": "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/cpiQvMd.xlsx",
    "rucQvMd.xlsx": "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/rucQvMd.xlsx",
    "iptMvMd.xlsx": "https://www.philadelphiafed.org/-/media/FRBP/Assets/Surveys-And-Data/real-time-data/data-files/xlsx/iptMvMd.xlsx",
}
HEADERS = {"User-Agent": "Mozilla/5.0"}


def download_rtdsm() -> None:
    for fn, url in FILES.items():
        out = os.path.join(VINTAGE_DIR, fn)
        if os.path.exists(out) and os.path.getsize(out) > 10000:
            print(f"Cached: {fn} ({os.path.getsize(out)//1024} KB)")
            continue
        r = requests.get(url, headers=HEADERS, timeout=45)
        r.raise_for_status()
        with open(out, "wb") as fh:
            fh.write(r.content)
        print(f"Downloaded: {fn} ({os.path.getsize(out)//1024} KB)")


def _parse_obs_ym(val) -> str:
    s = str(val).strip()
    m = re.match(r"^(\d{4}):(\d{1,2})$", s)
    if m:
        return f"{int(m.group(1)):04d}-{int(m.group(2)):02d}"
    return s


def _parse_vintage_ym(col_name: str) -> str:
    """Convert RTDSM vintage column header like CPI94Q3 or IPT62M11 to YYYY-MM vintage release month."""
    s = str(col_name).strip().upper()
    m = re.search(r"(\d{2})M(\d{1,2})$", s)
    if m:
        yy, mm = int(m.group(1)), int(m.group(2))
        yyyy = 1900 + yy if yy >= 50 else 2000 + yy
        return f"{yyyy:04d}-{mm:02d}"
    m = re.search(r"(\d{2})Q([1-4])$", s)
    if m:
        yy, qq = int(m.group(1)), int(m.group(2))
        yyyy = 1900 + yy if yy >= 50 else 2000 + yy
        # RTDSM quarterly vintages are released mid-quarter: Q1->Feb, Q2->May, Q3->Aug, Q4->Nov
        mm = {1: 2, 2: 5, 3: 8, 4: 11}[qq]
        return f"{yyyy:04d}-{mm:02d}"
    return ""


def build_point_in_time_series(xlsx_name: str, val_name: str) -> pd.DataFrame:
    """For every month t, reconstruct YoY / level as actually known at month t from the latest vintage <= t."""
    df = pd.read_excel(os.path.join(VINTAGE_DIR, xlsx_name))
    date_col = df.columns[0]
    df["obs_ym"] = df[date_col].apply(_parse_obs_ym)
    df = df[df["obs_ym"].str.match(r"^\d{4}-\d{2}$")].reset_index(drop=True)
    obs_yms = df["obs_ym"].tolist()
    ym_to_idx = {ym: idx for idx, ym in enumerate(obs_yms)}

    vcols = []
    for c in df.columns[1:]:
        vym = _parse_vintage_ym(c)
        if vym:
            vcols.append((vym, c))
    vcols.sort(key=lambda x: x[0])
    v_yms = [x[0] for x in vcols]

    # Convert vintage matrix cleanly
    mat = df[[x[1] for x in vcols]].apply(pd.to_numeric, errors="coerce").values

    rows = []
    for t_idx, curr_ym in enumerate(obs_yms):
        # Pick latest vintage column strictly <= curr_ym
        eligible = [vi for vi, vym in enumerate(v_yms) if vym <= curr_ym]
        if not eligible:
            continue
        vi = eligible[-1]
        col_vals = mat[:, vi]
        # Latest released observation inside that vintage (typically curr_ym - 1 or - 2)
        valid_obs = np.where(np.isfinite(col_vals[: t_idx + 1]))[0]
        if len(valid_obs) == 0:
            continue
        last_i = int(valid_obs[-1])
        obs_val = float(col_vals[last_i])
        yoy = np.nan
        if last_i >= 12 and np.isfinite(col_vals[last_i - 12]) and col_vals[last_i - 12] > 0:
            yoy = (obs_val / float(col_vals[last_i - 12]) - 1.0) * 100.0
        # Real-time 12m minimum for Sahm-style calculation inside that same vintage
        min12 = np.nan
        if last_i >= 12 and np.isfinite(col_vals[last_i - 12 : last_i]).all():
            min12 = float(np.min(col_vals[last_i - 12 : last_i]))
        rows.append({
            "ym": curr_ym,
            f"{val_name}_pit_vintage": v_yms[vi],
            f"{val_name}_pit_obs_ym": obs_yms[last_i],
            f"{val_name}_pit_val": obs_val,
            f"{val_name}_pit_yoy": yoy,
            f"{val_name}_pit_diff_min12": obs_val - min12 if np.isfinite(min12) else np.nan,
        })
    return pd.DataFrame(rows)


def main() -> None:
    download_rtdsm()
    cpi = build_point_in_time_series("cpiQvMd.xlsx", "cpi")
    ruc = build_point_in_time_series("rucQvMd.xlsx", "unrate")
    ipt = build_point_in_time_series("iptMvMd.xlsx", "indpro")
    print(f"PIT CPI   : {len(cpi)} months ({cpi['ym'].iloc[0]} -> {cpi['ym'].iloc[-1]}) | valid YoY={cpi['cpi_pit_yoy'].notna().sum()}")
    print(f"PIT UNRATE: {len(ruc)} months ({ruc['ym'].iloc[0]} -> {ruc['ym'].iloc[-1]}) | valid diff12={ruc['unrate_pit_diff_min12'].notna().sum()}")
    print(f"PIT INDPRO: {len(ipt)} months ({ipt['ym'].iloc[0]} -> {ipt['ym'].iloc[-1]}) | valid YoY={ipt['indpro_pit_yoy'].notna().sum()}")
    cpi.to_csv(os.path.join(VINTAGE_DIR, "pit_cpi.csv"), index=False)
    ruc.to_csv(os.path.join(VINTAGE_DIR, "pit_unrate.csv"), index=False)
    ipt.to_csv(os.path.join(VINTAGE_DIR, "pit_indpro.csv"), index=False)


if __name__ == "__main__":
    main()
