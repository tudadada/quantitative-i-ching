# Space Weather & Geomagnetic Storm Radar v3.0

Radar dự báo Bão Địa từ (`NOAA G1+ Kp >= 5` và `G2+ Kp >= 6`) trên **12 năm dữ liệu vật lý vũ trụ (`2015–2026`, `104,304` giờ)** từ **NASA OMNI2** + vệ tinh trực tiếp **NOAA SWPC**, tái sử dụng nguyên bản [engine_v3.py](../aiops_copilot_v3/core/engine_v3.py).

## Cách chạy
```powershell
python fetch_space_weather.py
python backtest_space_weather.py
python run_daily_space_weather.py
python tests/test_space_weather.py
```
