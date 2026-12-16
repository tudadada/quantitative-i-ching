"""Find exact GloFAS 0.05deg main-channel coordinates (thousands of m3/s) for Red River & Mekong."""

import numpy as np
import requests


def scan_grid(label: str, lat0: float, lon0: float, step: float = 0.04, rad: int = 3) -> tuple:
    lats, lons = [], []
    for i in range(-rad, rad + 1):
        for j in range(-rad, rad + 1):
            lats.append(round(lat0 + i * step, 4))
            lons.append(round(lon0 + j * step, 4))
    r = requests.get(
        "https://flood-api.open-meteo.com/v1/flood",
        params={
            "latitude": ",".join(map(str, lats)),
            "longitude": ",".join(map(str, lons)),
            "start_date": "2024-08-01",
            "end_date": "2024-09-30",  # flood season to see true mainstem discharge clearly!
            "daily": "river_discharge",
        },
        timeout=30,
    )
    r.raise_for_status()
    res = r.json()
    best = (0.0, lat0, lon0)
    for item in res:
        arr = [x for x in item["daily"]["river_discharge"] if x is not None]
        mx = float(np.max(arr)) if arr else 0.0
        mn = float(np.mean(arr)) if arr else 0.0
        if mx > best[0]:
            best = (mx, item["latitude"], item["longitude"], mn)
    print(f"  {label:<22}: max={best[0]:9.1f} m3/s, mean={best[3]:8.1f} m3/s at ({best[1]:.4f}, {best[2]:.4f})")
    return best[1], best[2]


if __name__ == "__main__":
    print("=== SNAPPING TO MAIN GLOFAS RIVER CHANNELS (Aug-Sep 2024) ===")
    scan_grid("Red River - Hanoi", 21.03, 105.87, step=0.04, rad=3)
    scan_grid("Red River - Lao Cai", 22.49, 103.97, step=0.04, rad=3)
    scan_grid("Red River - Viet Tri", 21.30, 105.41, step=0.04, rad=3)
    scan_grid("Mekong - Tan Chau", 10.80, 105.23, step=0.04, rad=3)
    scan_grid("Mekong - Can Tho", 10.04, 105.78, step=0.04, rad=3)
    scan_grid("Mekong - Kratie", 12.49, 106.02, step=0.04, rad=3)
