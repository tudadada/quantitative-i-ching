"""Fetch 12 years (2015-2026) of NASA OMNI2 hourly Space Weather data + live NOAA SWPC feeds."""

from concurrent.futures import ThreadPoolExecutor, as_completed
import io
import os
import numpy as np
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
HEADERS = {"User-Agent": "Mozilla/5.0"}


def _parse_omni_year(year: int) -> pd.DataFrame:
    url = f"https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_{year}.dat"
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    # Extract needed 0-based word indices per NASA omni2.text spec
    # 0:Year, 1:DOY, 2:Hour, 8:|B|, 16:Bz_GSM, 17:sigma|B|, 23:ProtonDens, 24:Speed,
    # 28:FlowPress, 35:E_field, 38:Kp(x10), 39:Sunspot, 40:Dst, 45:Proton>10MeV, 50:F10.7
    idx_map = {
        0: "year", 1: "doy", 2: "hour", 8: "b_mag", 16: "bz_gsm", 17: "sigma_b",
        23: "proton_dens", 24: "sw_speed", 28: "flow_press", 35: "electric_e",
        38: "kp_x10", 39: "sunspot", 40: "dst", 45: "proton_10mev", 50: "f107",
    }
    usecols = sorted(idx_map.keys())
    df = pd.read_csv(io.BytesIO(r.content), sep=r"\s+", header=None, usecols=usecols)
    df.columns = [idx_map[c] for c in usecols]

    # Replace official NASA OMNI2 fill values with NaN
    fills = {
        "b_mag": 999.0, "bz_gsm": 999.0, "sigma_b": 999.0,
        "proton_dens": 999.0, "sw_speed": 9990.0, "flow_press": 99.0,
        "electric_e": 999.0, "kp_x10": 99, "sunspot": 999,
        "dst": 99999, "proton_10mev": 99999.0, "f107": 999.0,
    }
    for col, fv in fills.items():
        if col in ("kp_x10", "sunspot", "dst"):
            df[col] = df[col].where(df[col] < fv, np.nan)
        else:
            df[col] = df[col].where(df[col] < fv, np.nan)

    base_dt = pd.to_datetime(df["year"].astype(int).astype(str) + "-01-01", utc=True)
    df["dt"] = base_dt + pd.to_timedelta(df["doy"] - 1, unit="D") + pd.to_timedelta(df["hour"], unit="h")
    df["time"] = df["dt"].dt.strftime("%Y-%m-%d %H:%M:%S")
    return df


def fetch_all_omni(start_year: int = 2015, end_year: int = 2026) -> pd.DataFrame:
    frames = []
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(_parse_omni_year, y): y for y in range(start_year, end_year + 1)}
        for fut in as_completed(futs):
            frames.append(fut.result())
    df = pd.concat(frames, ignore_index=True).sort_values("dt").reset_index(drop=True)
    # Keep up to latest valid observation in 2026
    valid = df.dropna(subset=["kp_x10", "b_mag", "sw_speed"], how="all").reset_index(drop=True)
    valid.to_csv(os.path.join(DATA_DIR, "omni_hourly.csv"), index=False)
    return valid


def fetch_noaa_live() -> dict:
    mag = requests.get("https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json", headers=HEADERS, timeout=15).json()
    wind = requests.get("https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json", headers=HEADERS, timeout=15).json()
    kp = requests.get("https://services.swpc.noaa.gov/json/planetary_k_index_1m.json", headers=HEADERS, timeout=15).json()
    pd.DataFrame(mag).to_csv(os.path.join(DATA_DIR, "noaa_live_mag.csv"), index=False)
    pd.DataFrame(wind).to_csv(os.path.join(DATA_DIR, "noaa_live_wind.csv"), index=False)
    pd.DataFrame(kp).to_csv(os.path.join(DATA_DIR, "noaa_live_kp.csv"), index=False)
    return {"mag_rows": len(mag), "wind_rows": len(wind), "kp_rows": len(kp), "latest_kp_time": kp[-1]["time_tag"], "latest_kp": kp[-1]["kp_index"]}


def main() -> None:
    print("=== FETCHING NASA OMNI2 (2015-2026) & NOAA SWPC LIVE TELEMETRY ===", flush=True)
    df = fetch_all_omni(2015, 2026)
    storm_47 = (df["kp_x10"] >= 47).sum()
    storm_50 = (df["kp_x10"] >= 50).sum()
    print(f"  NASA OMNI2 hourly: {len(df):6d} hours ({df['time'].iloc[0]} -> {df['time'].iloc[-1]})", flush=True)
    print(f"  Valid Solar Wind : speed={df['sw_speed'].notna().sum()}, bz={df['bz_gsm'].notna().sum()}, dst={df['dst'].notna().sum()}, kp={df['kp_x10'].notna().sum()}", flush=True)
    print(f"  Geomagnetic storms: Kp>=5- (47): {storm_47} hours ({storm_47/max(df['kp_x10'].notna().sum(),1)*100:.2f}%) | G1+ Kp>=5 (50): {storm_50} hours", flush=True)

    live = fetch_noaa_live()
    print(f"  NOAA SWPC live   : mag={live['mag_rows']}, wind={live['wind_rows']}, kp={live['kp_rows']} (latest={live['latest_kp_time']} Kp={live['latest_kp']})", flush=True)


if __name__ == "__main__":
    main()
