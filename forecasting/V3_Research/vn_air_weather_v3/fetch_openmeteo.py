"""Fetch historical + live hourly Air Quality & Weather data from Open-Meteo for Hanoi and HCMC."""

import os
import time
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

CITIES = {
    "hanoi": {"name": "Hà Nội", "lat": 21.0285, "lon": 105.8542},
    "hcmc": {"name": "TP.HCM", "lat": 10.8231, "lon": 106.6297},
}

AQ_VARS = ["pm2_5", "pm10", "carbon_monoxide", "nitrogen_dioxide", "sulphur_dioxide", "ozone", "dust", "us_aqi"]
WX_VARS = [
    "temperature_2m",
    "relative_humidity_2m",
    "dew_point_2m",
    "surface_pressure",
    "precipitation",
    "cloud_cover",
    "wind_speed_10m",
    "wind_speed_100m",
    "wind_direction_10m",
    "wind_gusts_10m",
    "vapour_pressure_deficit",
    "shortwave_radiation",
]


def fetch_range(url: str, lat: float, lon: float, start_date: str, end_date: str, hourly_vars: list) -> pd.DataFrame:
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": ",".join(hourly_vars),
        "timezone": "Asia/Bangkok",
    }
    r = requests.get(url, params=params, timeout=45)
    r.raise_for_status()
    data = r.json()["hourly"]
    df = pd.DataFrame(data)
    return df


def fetch_city_history(city_key: str, lat: float, lon: float) -> pd.DataFrame:
    # Open-Meteo CAMS Air Quality history starts ~2022-08-01; ERA5 archive lags ~5 days, so combine archive + recent forecast/aq!
    # Wait: let's pull 2022-09-01 -> 2026-11-20 in yearly chunks from AQ + Archive, plus forecast endpoint for latest days!
    ranges = [
        ("2022-09-01", "2023-12-31"),
        ("2024-01-01", "2025-12-31"),
        ("2026-01-01", "2026-11-20"),
    ]
    aq_parts, wx_parts = [], []
    for s, e in ranges:
        aq = fetch_range("https://air-quality-api.open-meteo.com/v1/air-quality", lat, lon, s, e, AQ_VARS)
        wx = fetch_range("https://archive-api.open-meteo.com/v1/archive", lat, lon, s, e, WX_VARS)
        aq_parts.append(aq)
        wx_parts.append(wx)
        time.sleep(0.3)

    # Also pull live recent + 72h forecast window (past_days=7, forecast_days=3) so live script can verify!
    aq_live = requests.get(
        "https://air-quality-api.open-meteo.com/v1/air-quality",
        params={"latitude": lat, "longitude": lon, "past_days": 7, "forecast_days": 3, "hourly": ",".join(AQ_VARS), "timezone": "Asia/Bangkok"},
        timeout=30,
    ).json()["hourly"]
    wx_live = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "past_days": 7, "forecast_days": 3, "hourly": ",".join(WX_VARS), "timezone": "Asia/Bangkok"},
        timeout=30,
    ).json()["hourly"]

    df_aq = pd.concat(aq_parts + [pd.DataFrame(aq_live)], ignore_index=True).drop_duplicates(subset=["time"], keep="last")
    df_wx = pd.concat(wx_parts + [pd.DataFrame(wx_live)], ignore_index=True).drop_duplicates(subset=["time"], keep="last")
    df = df_aq.merge(df_wx, on="time", how="inner").sort_values("time").reset_index(drop=True)
    # Keep only past & present observations up to 2026-11-26 18:00 for clean historical table, save full w/ forecast separately
    out_full = os.path.join(DATA_DIR, f"{city_key}_hourly_full.csv")
    df.to_csv(out_full, index=False)
    df_hist = df.dropna(subset=["pm2_5", "temperature_2m", "wind_speed_10m"]).reset_index(drop=True)
    return df_hist


def main() -> None:
    print("=== FETCHING OPEN-METEO HOURLY AIR QUALITY & WEATHER (2022-2026) ===", flush=True)
    for key, info in CITIES.items():
        df = fetch_city_history(key, info["lat"], info["lon"])
        df_obs = df[df["time"] <= "2026-11-26T18:00"].reset_index(drop=True)
        print(
            f"  {info['name']:<7}: {len(df_obs):5d} obs hours | {df_obs['time'].iloc[0]} -> {df_obs['time'].iloc[-1]} | "
            f"PM2.5 mean={df_obs['pm2_5'].mean():.1f}, p85={df_obs['pm2_5'].quantile(0.85):.1f}, max={df_obs['pm2_5'].max():.1f}, latest={df_obs['pm2_5'].iloc[-1]:.1f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
