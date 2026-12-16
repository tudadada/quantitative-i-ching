# Fuzzy Hypercube Platform (V3.0 & V4.0 Multi-Domain Edition)

Nền tảng độc lập phát triển từ kiến trúc **Hierarchical Fuzzy Hypercube** cho các bài toán chuỗi thời gian đa biến (IoT công nghiệp, Môi trường nước/Thủy sản, Kinh tế vĩ mô, Quản trị rủi ro & Làm tầng "tiểu não định lượng" cho ML/LLM).

> Thư mục nghiên cứu gốc `Fuzzy_IChing_V3_Research/` được giữ nguyên vẹn 100% và không bị sửa đổi hay phụ thuộc lúc chạy.

## Cấu trúc dự án

- `core/`
  - `engine_v4.py`: **Lõi nâng cấp V4.0** (`AxisConfigV4`, `CalibrationMode`, `MultiScaleFilter36V4`, `FuzzyHypercubeV4`, `HierarchicalNetworkV4`, `IncidentManagerV4`) — hỗ trợ định tâm ngưỡng thực tế `center`, tách `FixedPhysical` vs `AdaptiveBaseline`, hiệu chuẩn `Median/MAD`, bất biến thứ tự trục, theo dõi độ tươi dữ liệu thưa (`recency`), và 2 chế độ đặc trưng (`dense` 16d / `full` 28d).
  - `engine_v3.py`: Lõi V3.0 gốc để đối chứng A/B và sử dụng cho kịch bản Few-Shot siêu ít mẫu.
  - `domain_adapter.py`: Lớp khai báo đa lĩnh vực (`AxisSpec`, `ClusterSpec`, `DomainProfile`, `build_network_from_profile`, `build_v4_network_from_profile`).
  - `lexicon.py` & `incident_manager.py`: Hệ từ vựng ngữ nghĩa và bộ lọc chống bão cảnh báo V3.0.
- `domains/`
  - `presets.py`: 4 cấu hình mẫu (`industrial_iot`, `clinical_icu`, `aquaculture_env`, `supply_chain_risk`).
- `pipelines/`
  - `streaming_monitor.py`: `UniversalMonitor` và `run_walkforward_batch` hỗ trợ cả `engine_version="v4"` và `"v3"`.
- `benchmarks/`
  - `skab_fetch.py`, `skab_benchmark.py`, `ab_skab_v4.py`: Benchmark công nghiệp SKAB (34 runs, 37,401 ticks).
  - `sepsis_fetch.py`, `sepsis_benchmark.py`: Benchmark ICU PhysioNet 2019 (1,500 bệnh nhân, 58,275 giờ).
  - `water_fetch.py`, `water_benchmark.py`: Benchmark chất lượng nước USGS Hackberry Bay (25,440 giờ).
  - `ab_sepsis_and_water_v4.py`: Đối chứng A/B `V3.0 vs V4.0` trên PhysioNet & USGS Water.
  - `ab_finance_v4.py`, `live_signal_v4.py`: Đối chứng A/B và tín hiệu live trên US Sector Rotation (20 năm), Global Macro (19 năm), và Top-10 XLF.
- `tests/`
  - `test_platform.py`: Kiểm thử tự động đầy đủ cho cả V3.0 và V4.0.
- Tài liệu chi tiết: Xem [V4_SCOPE_AND_CONDITIONS.md](V4_SCOPE_AND_CONDITIONS.md) để nắm rõ **phạm vi, điều kiện áp dụng, và bảng kết quả thực nghiệm**.

## Cách chạy nhanh

```powershell
python tests/test_platform.py
python quickstart_demo.py
```

## Sử dụng nhanh với V4.0

```python
from core import AxisSpec, CalibrationMode, ClusterSpec, DomainProfile, PolarityMode
from pipelines import UniversalMonitor

profile = DomainProfile(
    domain_id="aquaculture_pond",
    title="Aquaculture Water Radar",
    calibration_mode=CalibrationMode.FixedPhysical,
    feature_mode="dense",
    clusters=[
        ClusterSpec(
            name="Water_Chemistry",
            axes=[
                AxisSpec("Dissolved Oxygen", "do_mgl", PolarityMode.OneSidedLow, min_val=4.0, max_val=7.5, center=5.3, max_rate=1.2),
                AxisSpec("pH", "ph", PolarityMode.Symmetric, min_val=6.8, max_val=8.8, center=7.8, max_rate=0.4),
            ],
        )
    ],
)

monitor = UniversalMonitor(profile, engine_version="v4")
result = monitor.step([4.9, 8.1])
```
