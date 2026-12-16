# Dữ liệu bên thứ ba · Third-party data

Repo này **không phát hành lại** dữ liệu của bên thứ ba. Tải về theo bảng dưới.
This repository does **not** redistribute third-party data. Fetch it as listed below.

Giấy phép dưới đây đã được **xác minh tại nguồn ngày 16/12/2026**.
The licences below were **verified at source on 16 December 2026**.

| Bộ / Dataset | Thư mục mong đợi / Expected path | Nguồn / Source | Giấy phép / Licence |
|---|---|---|---|
| FRED (BAA10YM, CPIAUCSL, FEDFUNDS, GS10, INDPRO, T10Y2Y, TB3MS, UNRATE, USREC) | `forecasting/V5_Recession_EWS/data/` | https://fred.stlouisfed.org | Theo từng chuỗi / per series — kiểm tại nguồn |
| OECD | `forecasting/V5_Recession_EWS/data/oecd/` | https://data.oecd.org | Điều khoản OECD / OECD terms |
| SMD — Server Machine Dataset | `forecasting/V3_Research/aiops_copilot_v3/sample_data/` | https://github.com/NetManAIOps/OmniAnomaly | **MIT** ✓ |
| SKAB — Skoltech Anomaly Benchmark | `platform/benchmarks/data/skab/` | https://github.com/waico/SKAB | **GPL-3.0** (kho) ✓ — xem cảnh báo 2 |
| PhysioNet Sepsis Challenge 2019 | `platform/benchmarks/data/physionet2019/` | https://physionet.org/content/challenge-2019/ | **CC BY 4.0** ✓ — xem cảnh báo 1 |
| USGS Water Services | `platform/benchmarks/data/usgs_water/` | https://waterservices.usgs.gov | Public domain (US Gov) |

---

## Ba cảnh báo · Three warnings

**1. PhysioNet 2019 — giấy phép mở, nhưng là dữ liệu lâm sàng của bệnh nhân thật.**

Giấy phép là CC BY 4.0, trang nguồn ghi: *"Anyone can access the files, as long as they conform to the terms of the specified license."* Tức là **được phép** phát hành lại về mặt pháp lý.

Nhưng bản làm việc trước đây có `icu_cohort_1500.csv`, một cohort dẫn xuất gồm 1.500 bệnh nhân ICU, và nó **vẫn được giữ ngoài repo một cách có chủ ý**. Giấy phép cho phép không có nghĩa là nên làm. Dữ liệu lâm sàng đã khử danh tính vẫn có thể bị tái định danh khi ghép với nguồn khác.

*The licence is CC BY 4.0 and redistribution is legally permitted. The derived 1,500-patient ICU cohort is nonetheless kept out of this repository on purpose. Permitted is not the same as advisable: de-identified clinical data can still be re-identified when joined with other sources.*

**2. SKAB — GPL-3.0, và điều đó quan trọng với người dùng lại mã.**

Kho SKAB phát hành dưới **GNU General Public License v3.0**. Trang dữ liệu không nêu giấy phép riêng cho phần dữ liệu, nên giấy phép hiển thị áp cho cả kho.

Hệ quả thực tế: **không được đưa mã của SKAB vào dự án Apache-2.0 này.** GPL-3.0 là copyleft — mã Apache-2.0 có thể đi vào công trình GPL-3.0, nhưng chiều ngược lại thì không. Repo này chỉ *đọc* dữ liệu SKAB qua đường dẫn bên ngoài, không nhúng mã của họ, nên không phát sinh xung đột.

*SKAB is released under GPL-3.0, which is copyleft. SKAB code must not be vendored into this Apache-2.0 project. This repository only reads SKAB data from an external path and includes none of their code, so no conflict arises.*

Trích dẫn theo yêu cầu của tác giả / citation requested by the authors:

```bibtex
@misc{skab,
  author = {Katser, Iurii D. and Kozitsin, Vyacheslav O.},
  title = {Skoltech Anomaly Benchmark (SKAB)},
  year = {2020},
  publisher = {Kaggle},
  howpublished = {\url{https://www.kaggle.com/dsv/1693952}},
  DOI = {10.34740/KAGGLE/DSV/1693952}
}
```

**3. SKAB — vấn đề nhãn, độc lập với giấy phép.**

Ghi chú nghiên cứu nội bộ nêu: **SKAB có vấn đề về nhãn đáp án so với policy** — xem `platform/benchmarks/`. Đừng coi điểm số trên SKAB là kết luận.

*Internal notes record that SKAB has answer-label issues relative to the policy. Do not treat SKAB scores as conclusive.*

---

## Biến môi trường · Environment variables

```
SKAB_DIR       mặc định / default: benchmarks/data/skab
PLATFORM_DIR   mặc định / default: thư mục platform/ suy ra từ vị trí script
BENCH_DATA     dùng bởi các kiểm thử ICSP / used by ICSP tests
```
