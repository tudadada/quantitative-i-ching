"""Probe free multi-year & live Space Weather data from GFZ Potsdam, NASA OMNI, and NOAA SWPC."""

import requests

HEADERS = {"User-Agent": "Mozilla/5.0"}

URLS = [
    ("GFZ Kp/SN/F107 since 1932", "https://kp.gfz.de/app/files/Kp_ap_Ap_SN_F107_since_1932.txt"),
    ("NASA OMNI2 daily", "https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_daily.dat"),
    ("NASA OMNI2 2025 hourly", "https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_2025.dat"),
    ("NASA OMNI2 2026 hourly", "https://spdf.gsfc.nasa.gov/pub/data/omni/low_res_omni/omni2_2026.dat"),
    ("NOAA SWPC live Kp 1m", "https://services.swpc.noaa.gov/json/planetary_k_index_1m.json"),
    ("NOAA SWPC live Wind Plasma 7d", "https://services.swpc.noaa.gov/products/solar-wind/plasma-7-day.json"),
    ("NOAA SWPC live Wind Mag 7d", "https://services.swpc.noaa.gov/products/solar-wind/mag-7-day.json"),
]

for lbl, url in URLS:
    try:
        r = requests.get(url, headers=HEADERS, timeout=12)
        print(f"  {lbl:<32} -> status={r.status_code}, bytes={len(r.content)}", flush=True)
        if r.status_code == 200:
            lines = r.text.strip().splitlines()
            print(f"     lines={len(lines)} | tail={lines[-1][:95] if lines else ''}", flush=True)
    except Exception as e:
        print(f"  {lbl:<32} -> err: {type(e).__name__}: {e}", flush=True)
