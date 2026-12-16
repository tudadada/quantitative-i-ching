# Dữ liệu bên thứ ba · Third-party data

Repo này **không phát hành lại** dữ liệu của bên thứ ba. Tải về theo bảng dưới.
This repository does **not** redistribute third-party data. Fetch it as listed below.

| Bộ / Dataset | Thư mục mong đợi / Expected path | Nguồn / Source | Giấy phép / Licence |
|---|---|---|---|
| FRED (BAA10YM, CPIAUCSL, FEDFUNDS, GS10, INDPRO, T10Y2Y, TB3MS, UNRATE, USREC) | `forecasting/V5_Recession_EWS/data/` | https://fred.stlouisfed.org | Theo từng chuỗi / per series — kiểm tại nguồn |
| OECD | `forecasting/V5_Recession_EWS/data/oecd/` | https://data.oecd.org | Điều khoản OECD / OECD terms |
| SMD — Server Machine Dataset | `forecasting/V3_Research/aiops_copilot_v3/sample_data/` | https://github.com/NetManAIOps/OmniAnomaly | MIT (kiểm tại repo nguồn) |
| SKAB — Skoltech Anomaly Benchmark | `platform/benchmarks/data/skab/` | https://github.com/waico/SKAB | **Chưa xác minh / not verified** |
| PhysioNet Sepsis Challenge 2019 | `platform/benchmarks/data/physionet2019/` | https://physionet.org/content/challenge-2019/ | Theo điều khoản PhysioNet / per PhysioNet terms |
| USGS Water Services | `platform/benchmarks/data/usgs_water/` | https://waterservices.usgs.gov | Public domain (US Gov) |

---

## Hai cảnh báo · Two warnings

**1. PhysioNet 2019 — dữ liệu lâm sàng của bệnh nhân thật.**
Bản làm việc trước đây có `icu_cohort_1500.csv`, một cohort dẫn xuất gồm 1.500 bệnh nhân ICU.
Nó **đã được giữ ngoài repo một cách có chủ ý**. Hãy đọc điều khoản sử dụng dữ liệu của
PhysioNet trước khi tải, và **không** phát hành lại cohort dẫn xuất qua repo công khai.

*Previously the working copy contained `icu_cohort_1500.csv`, a derived cohort of 1,500 ICU
patients. It is kept out of the repository deliberately. Read PhysioNet's data use terms
before downloading, and do **not** redistribute a derived cohort through a public repository.*

**2. SKAB — giấy phép chưa xác minh.**
Hãy kiểm tra tại repo nguồn trước khi dùng cho mục đích thương mại.
Ghi chú nghiên cứu nội bộ cũng nêu: **SKAB có vấn đề về nhãn đáp án so với policy** — xem
`platform/benchmarks/`. Đừng coi điểm số trên SKAB là kết luận.

*Check the source repository before any commercial use. Internal notes also record that
**SKAB has answer-label issues relative to the policy** — see `platform/benchmarks/`. Do not
treat SKAB scores as conclusive.*

---

## Biến môi trường · Environment variables

Một số script đọc đường dẫn từ biến môi trường / some scripts read paths from the environment:

```
SKAB_DIR       mặc định / default: benchmarks/data/skab
PLATFORM_DIR   mặc định / default: thư mục platform/ suy ra từ vị trí script
BENCH_DATA     dùng bởi các kiểm thử ICSP / used by ICSP tests
```
