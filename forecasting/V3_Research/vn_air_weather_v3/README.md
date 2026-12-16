# Vietnam Air Quality (PM2.5) & Weather Anomaly Radar v3.0

Radar dự báo sớm **bụi mịn `PM2.5` & thời tiết bất thường 24–72h** cho **Hà Nội** và **TP.HCM**, dùng dữ liệu miễn phí hàng giờ từ **Open-Meteo** (`air-quality-api.open-meteo.com` & `archive-api.open-meteo.com`, `2022–2026`, `37,147` giờ quan trắc mỗi thành phố) và giữ nguyên vẹn lõi [engine_v3.py](../aiops_copilot_v3/core/engine_v3.py).

## Cách chạy
```powershell
python fetch_openmeteo.py
python backtest_air_weather.py
python run_daily_radar.py
python tests/test_air_weather.py
```
