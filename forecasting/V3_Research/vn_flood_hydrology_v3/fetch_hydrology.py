"""Fetch multi-year daily GloFAS River Discharge (snapped to main channels) + Basin Weather."""

import os
import time
import pandas as pd
import requests

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

BASINS = {
    "red_river": {
        "name": "Sông Hồng (Lào Cai -> Hà Nội)",
        "down_lat": 21.0250, "down_lon": 105.8250,   # Red River main stem at Hanoi (max 29,511 m3/s)
        "up_lat": 22.3750, "up_lon": 104.0750,       # Red River main stem at Lao Cai (max 5,175 m3/s)
    },
    "mekong": {
        "name": "Sông Mê Kông (Kratie -> Cần Thơ ĐBSCL)",
        "down_lat": 9.9250, "down_lon": 105.8750,    # Mekong Delta main stem near Can Tho (max 60,952 m3/s)
        "up_lat": 12.3750, "up_lon": 105.9750,       # Mekong main stem at Kratie (max 55,206 m3/s)
    },
}


def fetch_flood_daily(lat: float, lon: float, start_date: str = "2018-01-01", end_date: str = "2026-11-26") -> pd.DataFrame:
    url = "https://flood-api.open-meteo.com/v1/flood"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "daily": "river_discharge,river_discharge_mean,river_discharge_max,river_discharge_min",
    }
    r = requests.get(url, params=params, timeout=45)
    r.raise_for_status()
    return pd.DataFrame(r.json()["daily"])


def fetch_weather_daily(lat: float, lon: float, start_date: str = "2018-01-01", archive_end: str = "2026-11-20") -> pd.DataFrame:
    daily_vars = "precipitation_sum,rain_sum,et0_fao_evapotranspiration,temperature_2m_mean,wind_speed_10m_max,surface_pressure_mean"
    r1 = requests.get(
        "https://archive-api.open-meteo.com/v1/archive",
        params={"latitude": lat, "longitude": lon, "start_date": start_date, "end_date": archive_end, "daily": daily_vars, "timezone": "Asia/Bangkok"},
        timeout=45,
    )
    r1.raise_for_status()
    df1 = pd.DataFrame(r1.json()["daily"])

    r2 = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": lat, "longitude": lon, "past_days": 7, "forecast_days": 3, "daily": daily_vars, "timezone": "Asia/Bangkok"},
        timeout=30,
    )
    r2.raise_for_status()
    df2 = pd.DataFrame(r2.json()["daily"])
    return pd.concat([df1, df2], ignore_index=True).drop_duplicates(subset=["time"], keep="last").sort_values("time").reset_index(drop=True)


def main() -> None:
    print("=== FETCHING MAIN-CHANNEL OPEN-METEO GLOFAS FLOOD & BASIN WEATHER (2018-2026) ===", flush=True)
    for key, info in BASINS.items():
        fl_down = fetch_flood_daily(info["down_lat"], info["down_lon"])
        fl_up = fetch_flood_daily(info["up_lat"], info["up_lon"]).rename(columns={
            "river_discharge": "up_discharge",
            "river_discharge_max": "up_discharge_max",
            "river_discharge_min": "up_discharge_min",
        })
        wx_down = fetch_weather_daily(info["down_lat"], info["down_lon"])
        wx_up = fetch_weather_daily(info["up_lat"], info["up_lon"]).rename(columns={
            "precipitation_sum": "up_precip",
            "rain_sum": "up_rain",
            "et0_fao_evapotranspiration": "up_et0",
            "temperature_2m_mean": "up_temp",
            "wind_speed_10m_max": "up_wind_max",
            "surface_pressure_mean": "up_press",
        })

        df = fl_down.merge(fl_up[["time", "up_discharge", "up_discharge_max", "up_discharge_min"]], on="time", how="inner")
        df = df.merge(wx_down, on="time", how="inner")
        df = df.merge(wx_up[["time", "up_precip", "up_rain", "up_et0", "up_temp", "up_wind_max", "up_press"]], on="time", how="inner")
        df = df.sort_values("time").reset_index(drop=True)
        out_path = os.path.join(DATA_DIR, f"{key}_daily.csv")
        df.to_csv(out_path, index=False)

        obs = df[df["time"] <= "2026-11-26"].dropna(subset=["river_discharge", "up_discharge", "precipitation_sum"]).reset_index(drop=True)
        print(
            f"  {info['name']:<40} | {len(obs):4d} days ({obs['time'].iloc[0]} -> {obs['time'].iloc[-1]}) | "
            f"Q_down: mean={obs['river_discharge'].mean():.1f}, p20={obs['river_discharge'].quantile(0.20):.1f}, p85={obs['river_discharge'].quantile(0.85):.1f}, max={obs['river_discharge'].max():.1f}, latest={obs['river_discharge'].iloc[-1]:.1f} m3/s",
            flush=True,
        )
        time.sleep(0.3)


if __name__ == "__main__":
    main()
