# Vietnam River Flood & Drought Radar v3.0 (Sông Hồng & Sông Mê Kông)

Radar dự báo thủy văn & sóng lũ/cạn kiệt hàng ngày dùng dữ liệu mở **Open-Meteo GloFAS Flood + ERA5 Weather (`2018–2026`)**, tái sử dụng nguyên bản thuật toán gốc [engine_v3.py](../aiops_copilot_v3/core/engine_v3.py).

## Cách chạy
```powershell
python find_river_cells.py
python fetch_hydrology.py
python backtest_hydrology.py
python run_daily_hydrology.py
python tests/test_hydrology.py
```
