# Bộ đề H3 — reader_0

Trả lời TỪNG tình huống độc lập. Cuối cùng trả về MỘT mảng JSON, mỗi phần tử dạng:
`{"case": "Cxx", "A1": "có", "A2": "không", "A3": "...", "A4": "...", "A5": "...", "A6": "...", "B1": "có|không|không đủ thông tin", "B2": "...", "C1": 35}`


---

## Tình huống C39

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 99%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #33 — 2/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 8 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.93% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.50 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.36% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.37 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.40 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: -0.18% → ⚊ NGUY HIỂM (hào động). [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C21

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 7%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #2 — 1/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 1 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.36% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +2.01 điểm % → ⚊ NGUY HIỂM. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.54% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.06 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.07 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +4.61% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C11

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 43%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.62 | 5.24 | 158.200 | 1.54 | 5.20 | 75.456 |
| T−23 | 0.50 | 5.31 | 158.700 | 1.59 | 5.40 | 76.138 |
| T−22 | 0.52 | 5.29 | 159.100 | 1.59 | 5.40 | 76.574 |
| T−21 | 0.57 | 5.25 | 159.400 | 1.51 | 5.30 | 76.713 |
| T−20 | 0.52 | 5.19 | 159.700 | 1.52 | 5.20 | 77.594 |
| T−19 | 0.47 | 5.39 | 159.800 | 1.49 | 5.20 | 78.086 |
| T−18 | 0.44 | 5.51 | 159.900 | 1.45 | 5.10 | 78.177 |
| T−17 | 0.43 | 5.50 | 159.900 | 1.49 | 4.90 | 78.599 |
| T−16 | 0.40 | 5.56 | 160.200 | 1.53 | 5.00 | 78.933 |
| T−15 | 0.33 | 5.52 | 160.400 | 1.53 | 4.90 | 79.604 |
| T−14 | 0.36 | 5.54 | 160.800 | 1.52 | 4.80 | 80.409 |
| T−13 | 0.33 | 5.54 | 161.200 | 1.49 | 4.90 | 81.160 |
| T−12 | 0.26 | 5.50 | 161.500 | 1.54 | 4.70 | 81.903 |
| T−11 | 0.16 | 5.52 | 161.700 | 1.54 | 4.60 | 82.553 |
| T−10 | 0.09 | 5.50 | 161.800 | 1.51 | 4.70 | 82.908 |
| T−9 | 0.19 | 5.56 | 162.000 | 1.65 | 4.60 | 83.251 |
| T−8 | 0.16 | 5.51 | 162.000 | 1.68 | 4.60 | 83.399 |
| T−7 | 0.09 | 5.49 | 162.000 | 1.67 | 4.70 | 83.452 |
| T−6 | 0.07 | 5.45 | 162.200 | 1.69 | 4.30 | 83.726 |
| T−5 | 0.06 | 5.49 | 162.600 | 1.65 | 4.40 | 84.288 |
| T−4 | -0.02 | 5.56 | 162.800 | 1.63 | 4.50 | 83.769 |
| T−3 | 0.00 | 5.54 | 163.200 | 1.69 | 4.50 | 83.437 |
| T−2 | 0.07 | 5.55 | 163.400 | 1.80 | 4.50 | 85.149 |
| T−1 | 0.14 | 5.51 | 163.500 | 2.28 | 4.60 | 85.109 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C17

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.91 | 4.80 | 176.400 | 2.93 | 4.40 | 89.778 |
| T−23 | 1.13 | 4.21 | 177.300 | 2.68 | 4.30 | 89.350 |
| T−22 | 1.20 | 3.97 | 177.700 | 2.69 | 4.50 | 88.873 |
| T−21 | 1.20 | 3.77 | 177.400 | 2.73 | 4.60 | 88.305 |
| T−20 | 1.21 | 3.65 | 177.400 | 2.88 | 4.90 | 88.205 |
| T−19 | 1.61 | 3.07 | 178.100 | 3.30 | 5.00 | 87.781 |
| T−18 | 1.84 | 2.49 | 177.600 | 3.34 | 5.30 | 87.557 |
| T−17 | 1.87 | 2.09 | 177.500 | 3.16 | 5.50 | 87.035 |
| T−16 | 1.98 | 1.82 | 177.400 | 2.96 | 5.70 | 86.973 |
| T−15 | 2.01 | 1.73 | 177.700 | 2.83 | 5.70 | 87.552 |
| T−14 | 1.90 | 1.74 | 178.000 | 2.98 | 5.70 | 87.561 |
| T−13 | 1.73 | 1.73 | 178.500 | 2.83 | 5.70 | 88.219 |
| T−12 | 1.79 | 1.75 | 179.300 | 2.82 | 5.90 | 88.653 |
| T−11 | 1.90 | 1.75 | 179.500 | 2.93 | 5.80 | 89.015 |
| T−10 | 1.93 | 1.75 | 179.600 | 3.02 | 5.80 | 89.733 |
| T−9 | 2.10 | 1.73 | 180.000 | 3.25 | 5.80 | 89.688 |
| T−8 | 2.12 | 1.74 | 180.500 | 3.32 | 5.70 | 89.585 |
| T−7 | 1.87 | 1.75 | 180.800 | 3.53 | 5.70 | 89.664 |
| T−6 | 2.03 | 1.75 | 181.200 | 3.79 | 5.70 | 89.483 |
| T−5 | 2.13 | 1.34 | 181.500 | 3.57 | 5.90 | 89.966 |
| T−4 | 2.20 | 1.24 | 181.800 | 3.42 | 6.00 | 89.421 |
| T−3 | 2.31 | 1.24 | 182.600 | 3.30 | 5.80 | 90.169 |
| T−2 | 2.27 | 1.26 | 183.600 | 3.16 | 5.90 | 90.263 |
| T−1 | 2.23 | 1.25 | 183.900 | 3.14 | 5.90 | 90.026 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C26

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 47%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.22 | 3.50 | 196.100 | 1.70 | 4.90 | 96.107 |
| T−23 | 0.25 | 3.62 | 198.800 | 1.83 | 5.00 | 94.260 |
| T−22 | 0.19 | 3.78 | 199.100 | 1.84 | 5.00 | 95.411 |
| T−21 | 0.12 | 4.00 | 198.100 | 1.85 | 5.00 | 96.484 |
| T−20 | 0.06 | 4.16 | 198.100 | 1.85 | 4.90 | 96.947 |
| T−19 | 0.02 | 4.29 | 199.300 | 1.82 | 4.70 | 97.115 |
| T−18 | -0.10 | 4.49 | 199.400 | 1.70 | 4.80 | 97.153 |
| T−17 | -0.01 | 4.59 | 199.700 | 1.69 | 4.70 | 97.382 |
| T−16 | 0.10 | 4.79 | 200.700 | 1.69 | 4.70 | 97.658 |
| T−15 | 0.14 | 4.94 | 201.300 | 1.64 | 4.60 | 97.671 |
| T−14 | -0.02 | 4.99 | 201.800 | 1.67 | 4.60 | 97.968 |
| T−13 | -0.03 | 5.24 | 202.900 | 1.67 | 4.70 | 97.902 |
| T−12 | -0.03 | 5.25 | 203.800 | 1.71 | 4.70 | 98.332 |
| T−11 | -0.05 | 5.25 | 202.800 | 1.71 | 4.50 | 98.185 |
| T−10 | -0.07 | 5.25 | 201.900 | 1.69 | 4.40 | 98.092 |
| T−9 | -0.15 | 5.25 | 202.000 | 1.60 | 4.50 | 98.055 |
| T−8 | -0.11 | 5.24 | 203.100 | 1.66 | 4.40 | 99.035 |
| T−7 | -0.12 | 5.25 | 203.437 | 1.58 | 4.60 | 98.681 |
| T−6 | -0.13 | 5.26 | 204.226 | 1.56 | 4.50 | 99.602 |
| T−5 | -0.01 | 5.26 | 205.288 | 1.71 | 4.40 | 99.787 |
| T−4 | 0.03 | 5.25 | 205.904 | 1.70 | 4.50 | 100.456 |
| T−3 | -0.02 | 5.25 | 206.755 | 1.64 | 4.40 | 100.549 |
| T−2 | 0.12 | 5.25 | 207.234 | 1.60 | 4.60 | 100.602 |
| T−1 | 0.19 | 5.26 | 207.603 | 1.65 | 4.70 | 100.473 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C18

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 0 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +1.51% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.75 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.19% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.00 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.00 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +3.36% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C13

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.44 | 5.07 | 163.900 | 2.65 | 4.50 | 85.696 |
| T−23 | 0.29 | 4.83 | 164.100 | 2.51 | 4.40 | 85.611 |
| T−22 | 0.14 | 4.68 | 164.400 | 2.58 | 4.40 | 85.966 |
| T−21 | 0.11 | 4.63 | 164.700 | 2.57 | 4.30 | 86.311 |
| T−20 | 0.12 | 4.76 | 164.700 | 2.39 | 4.40 | 86.809 |
| T−19 | 0.18 | 4.81 | 164.800 | 2.30 | 4.20 | 87.004 |
| T−18 | 0.21 | 4.74 | 165.900 | 2.30 | 4.30 | 87.176 |
| T−17 | 0.29 | 4.74 | 166.000 | 2.18 | 4.20 | 87.709 |
| T−16 | 0.28 | 4.76 | 166.000 | 2.12 | 4.30 | 87.641 |
| T−15 | 0.24 | 4.99 | 166.700 | 2.16 | 4.30 | 88.149 |
| T−14 | 0.26 | 5.07 | 167.100 | 2.21 | 4.20 | 88.512 |
| T−13 | 0.25 | 5.22 | 167.800 | 2.28 | 4.20 | 88.190 |
| T−12 | 0.25 | 5.20 | 168.100 | 2.27 | 4.10 | 89.330 |
| T−11 | 0.17 | 5.42 | 168.400 | 2.12 | 4.10 | 89.784 |
| T−10 | 0.17 | 5.30 | 168.800 | 1.91 | 4.00 | 90.487 |
| T−9 | 0.22 | 5.45 | 169.300 | 1.67 | 4.00 | 90.382 |
| T−8 | -0.09 | 5.73 | 170.000 | 1.77 | 4.10 | 90.702 |
| T−7 | -0.27 | 5.85 | 171.000 | 2.11 | 4.00 | 91.063 |
| T−6 | -0.41 | 6.02 | 170.900 | 2.41 | 3.80 | 91.636 |
| T−5 | -0.37 | 6.27 | 171.200 | 2.46 | 4.00 | 91.892 |
| T−4 | -0.38 | 6.53 | 172.200 | 2.38 | 4.00 | 91.948 |
| T−3 | -0.29 | 6.54 | 172.700 | 2.30 | 4.00 | 91.797 |
| T−2 | -0.40 | 6.50 | 172.700 | 2.43 | 4.10 | 91.561 |
| T−1 | -0.28 | 6.52 | 173.600 | 2.55 | 3.90 | 92.012 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C02

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 38%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.13 | 6.87 | 117.200 | 2.18 | 5.40 | 60.429 |
| T−23 | 1.09 | 7.09 | 117.500 | 1.95 | 5.60 | 60.297 |
| T−22 | 0.90 | 7.51 | 118.000 | 2.08 | 5.40 | 60.457 |
| T−21 | 0.78 | 7.75 | 118.500 | 2.05 | 5.40 | 60.464 |
| T−20 | 0.63 | 8.01 | 119.000 | 1.95 | 5.60 | 60.764 |
| T−19 | 0.51 | 8.19 | 119.500 | 1.92 | 5.40 | 60.588 |
| T−18 | 0.44 | 8.30 | 119.900 | 1.61 | 5.40 | 60.863 |
| T−17 | 0.30 | 8.35 | 120.300 | 1.52 | 5.30 | 61.006 |
| T−16 | 0.02 | 8.76 | 120.700 | 1.54 | 5.30 | 61.259 |
| T−15 | -0.08 | 9.12 | 121.200 | 1.56 | 5.40 | 61.433 |
| T−14 | -0.20 | 9.36 | 121.600 | 1.44 | 5.20 | 61.171 |
| T−13 | -0.32 | 9.85 | 122.200 | 1.31 | 5.00 | 61.330 |
| T−12 | -0.28 | 9.84 | 123.100 | 1.43 | 5.20 | 61.330 |
| T−11 | -0.16 | 9.81 | 123.700 | 1.60 | 5.20 | 60.971 |
| T−10 | -0.13 | 9.53 | 124.100 | 1.75 | 5.30 | 60.957 |
| T−9 | 0.20 | 9.24 | 124.500 | 1.85 | 5.20 | 60.363 |
| T−8 | -0.03 | 8.99 | 124.500 | 1.77 | 5.20 | 60.952 |
| T−7 | -0.09 | 9.02 | 124.800 | 1.72 | 5.30 | 60.779 |
| T−6 | 0.03 | 8.84 | 125.400 | 1.80 | 5.30 | 60.711 |
| T−5 | 0.08 | 8.55 | 125.900 | 1.94 | 5.40 | 60.909 |
| T−4 | 0.06 | 8.45 | 126.300 | 1.98 | 5.40 | 61.229 |
| T−3 | 0.12 | 8.23 | 127.500 | 1.73 | 5.40 | 60.902 |
| T−2 | 0.10 | 8.24 | 128.000 | 1.67 | 5.30 | 61.462 |
| T−1 | -0.04 | 8.28 | 128.600 | 1.62 | 5.20 | 61.768 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C31

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.72 | 0.07 | 227.223 | 3.27 | 8.50 | 95.276 |
| T−23 | 1.73 | 0.08 | 227.842 | 3.26 | 8.30 | 95.830 |
| T−22 | 1.69 | 0.10 | 228.329 | 3.17 | 8.30 | 96.129 |
| T−21 | 1.83 | 0.13 | 228.807 | 3.06 | 8.20 | 95.645 |
| T−20 | 1.76 | 0.14 | 229.187 | 3.14 | 8.20 | 96.321 |
| T−19 | 1.52 | 0.16 | 228.713 | 3.27 | 8.20 | 96.532 |
| T−18 | 1.33 | 0.16 | 228.524 | 3.40 | 8.20 | 96.521 |
| T−17 | 1.28 | 0.16 | 228.590 | 3.34 | 8.20 | 96.729 |
| T−16 | 1.41 | 0.13 | 229.918 | 3.23 | 8.10 | 96.329 |
| T−15 | 1.47 | 0.14 | 231.015 | 3.12 | 7.80 | 96.271 |
| T−14 | 1.47 | 0.16 | 231.638 | 2.83 | 7.80 | 96.596 |
| T−13 | 1.39 | 0.16 | 231.249 | 2.86 | 7.70 | 96.944 |
| T−12 | 1.46 | 0.16 | 231.221 | 2.91 | 7.90 | 97.170 |
| T−11 | 1.65 | 0.14 | 231.679 | 2.82 | 8.00 | 97.181 |
| T−10 | 1.72 | 0.15 | 232.937 | 2.87 | 7.70 | 97.631 |
| T−9 | 1.70 | 0.14 | 232.282 | 2.89 | 7.50 | 98.044 |
| T−8 | 1.53 | 0.15 | 231.797 | 2.83 | 7.60 | 97.974 |
| T−7 | 1.68 | 0.11 | 231.893 | 2.80 | 7.50 | 98.062 |
| T−6 | 1.97 | 0.09 | 232.445 | 2.89 | 7.50 | 98.248 |
| T−5 | 2.24 | 0.09 | 232.900 | 2.74 | 7.30 | 97.938 |
| T−4 | 2.38 | 0.08 | 233.456 | 2.68 | 7.20 | 98.512 |
| T−3 | 2.41 | 0.08 | 233.544 | 2.66 | 7.20 | 99.025 |
| T−2 | 2.28 | 0.09 | 233.669 | 2.69 | 7.20 | 98.954 |
| T−1 | 2.41 | 0.08 | 234.100 | 2.66 | 6.90 | 99.190 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C28

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.98 | 4.24 | 211.445 | 2.55 | 5.00 | 101.166 |
| T−23 | 1.27 | 3.94 | 212.174 | 2.80 | 5.00 | 101.028 |
| T−22 | 1.76 | 2.98 | 212.687 | 3.08 | 4.90 | 100.631 |
| T−21 | 1.89 | 2.61 | 213.448 | 3.38 | 5.10 | 100.325 |
| T−20 | 1.63 | 2.28 | 213.942 | 3.29 | 5.00 | 99.699 |
| T−19 | 1.43 | 1.98 | 215.208 | 3.05 | 5.40 | 99.109 |
| T−18 | 1.33 | 2.00 | 217.463 | 2.97 | 5.60 | 98.871 |
| T−17 | 1.43 | 2.01 | 219.016 | 3.15 | 5.80 | 98.517 |
| T−16 | 1.47 | 2.00 | 218.690 | 3.26 | 6.10 | 96.987 |
| T−15 | 1.61 | 1.81 | 218.877 | 3.62 | 6.10 | 92.731 |
| T−14 | 2.20 | 0.97 | 216.995 | 5.07 | 6.50 | 93.666 |
| T−13 | 2.31 | 0.39 | 213.153 | 5.68 | 6.80 | 92.430 |
| T−12 | 1.60 | 0.16 | 211.398 | 6.01 | 7.30 | 89.829 |
| T−11 | 1.71 | 0.15 | 211.933 | 5.62 | 7.80 | 87.578 |
| T−10 | 1.89 | 0.22 | 212.705 | 5.21 | 8.30 | 87.025 |
| T−9 | 1.89 | 0.18 | 212.495 | 5.60 | 8.70 | 85.667 |
| T−8 | 2.00 | 0.15 | 212.709 | 5.46 | 9.00 | 84.932 |
| T−7 | 2.36 | 0.18 | 213.022 | 4.77 | 9.40 | 84.102 |
| T−6 | 2.54 | 0.21 | 214.790 | 3.78 | 9.50 | 83.802 |
| T−5 | 2.54 | 0.16 | 214.726 | 3.53 | 9.50 | 84.738 |
| T−4 | 2.47 | 0.16 | 215.445 | 2.99 | 9.60 | 85.664 |
| T−3 | 2.45 | 0.15 | 215.861 | 2.91 | 9.80 | 86.433 |
| T−2 | 2.44 | 0.12 | 216.509 | 2.90 | 10.00 | 86.697 |
| T−1 | 2.60 | 0.12 | 217.234 | 2.92 | 9.90 | 87.076 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C38

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 40%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.55 | 1.41 | 248.859 | 1.68 | 4.00 | 100.344 |
| T−23 | 0.68 | 1.42 | 249.529 | 1.65 | 4.10 | 100.578 |
| T−22 | 0.57 | 1.51 | 249.577 | 1.80 | 4.00 | 101.095 |
| T−21 | 0.48 | 1.69 | 250.227 | 1.80 | 4.00 | 102.206 |
| T−20 | 0.47 | 1.70 | 250.792 | 1.85 | 3.80 | 101.247 |
| T−19 | 0.38 | 1.82 | 251.018 | 1.92 | 4.00 | 102.016 |
| T−18 | 0.28 | 1.91 | 251.214 | 1.90 | 3.80 | 102.174 |
| T−17 | 0.25 | 1.91 | 251.663 | 1.88 | 3.80 | 102.864 |
| T−16 | 0.24 | 1.95 | 252.182 | 1.88 | 3.70 | 102.958 |
| T−15 | 0.29 | 2.19 | 252.772 | 1.92 | 3.80 | 102.872 |
| T−14 | 0.26 | 2.20 | 252.594 | 2.10 | 3.80 | 102.951 |
| T−13 | 0.16 | 2.27 | 252.767 | 2.30 | 3.90 | 102.943 |
| T−12 | 0.17 | 2.40 | 252.561 | 2.41 | 4.00 | 102.342 |
| T−11 | 0.17 | 2.40 | 253.319 | 2.27 | 3.80 | 101.721 |
| T−10 | 0.16 | 2.41 | 254.277 | 2.27 | 3.80 | 101.773 |
| T−9 | 0.19 | 2.42 | 255.233 | 2.17 | 3.70 | 101.171 |
| T−8 | 0.19 | 2.39 | 255.296 | 2.23 | 3.60 | 101.280 |
| T−7 | 0.26 | 2.38 | 255.213 | 2.39 | 3.60 | 101.304 |
| T−6 | 0.22 | 2.40 | 255.802 | 2.22 | 3.70 | 100.792 |
| T−5 | 0.06 | 2.13 | 256.036 | 2.24 | 3.60 | 101.494 |
| T−4 | 0.05 | 2.04 | 256.430 | 2.21 | 3.50 | 101.150 |
| T−3 | 0.16 | 1.83 | 257.155 | 2.21 | 3.60 | 100.330 |
| T−2 | 0.20 | 1.55 | 257.879 | 2.13 | 3.60 | 100.845 |
| T−1 | 0.25 | 1.55 | 258.630 | 2.02 | 3.60 | 100.567 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C37

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.66 | 1.16 | 247.284 | 1.92 | 4.20 | 100.137 |
| T−23 | 0.56 | 1.30 | 247.805 | 1.82 | 4.10 | 100.318 |
| T−22 | 0.55 | 1.41 | 248.859 | 1.68 | 4.00 | 100.344 |
| T−21 | 0.68 | 1.42 | 249.529 | 1.65 | 4.10 | 100.578 |
| T−20 | 0.57 | 1.51 | 249.577 | 1.80 | 4.00 | 101.095 |
| T−19 | 0.48 | 1.69 | 250.227 | 1.80 | 4.00 | 102.206 |
| T−18 | 0.47 | 1.70 | 250.792 | 1.85 | 3.80 | 101.247 |
| T−17 | 0.38 | 1.82 | 251.018 | 1.92 | 4.00 | 102.016 |
| T−16 | 0.28 | 1.91 | 251.214 | 1.90 | 3.80 | 102.174 |
| T−15 | 0.25 | 1.91 | 251.663 | 1.88 | 3.80 | 102.864 |
| T−14 | 0.24 | 1.95 | 252.182 | 1.88 | 3.70 | 102.958 |
| T−13 | 0.29 | 2.19 | 252.772 | 1.92 | 3.80 | 102.872 |
| T−12 | 0.26 | 2.20 | 252.594 | 2.10 | 3.80 | 102.951 |
| T−11 | 0.16 | 2.27 | 252.767 | 2.30 | 3.90 | 102.943 |
| T−10 | 0.17 | 2.40 | 252.561 | 2.41 | 4.00 | 102.342 |
| T−9 | 0.17 | 2.40 | 253.319 | 2.27 | 3.80 | 101.721 |
| T−8 | 0.16 | 2.41 | 254.277 | 2.27 | 3.80 | 101.773 |
| T−7 | 0.19 | 2.42 | 255.233 | 2.17 | 3.70 | 101.171 |
| T−6 | 0.19 | 2.39 | 255.296 | 2.23 | 3.60 | 101.280 |
| T−5 | 0.26 | 2.38 | 255.213 | 2.39 | 3.60 | 101.304 |
| T−4 | 0.22 | 2.40 | 255.802 | 2.22 | 3.70 | 100.792 |
| T−3 | 0.06 | 2.13 | 256.036 | 2.24 | 3.60 | 101.494 |
| T−2 | 0.05 | 2.04 | 256.430 | 2.21 | 3.50 | 101.150 |
| T−1 | 0.16 | 1.83 | 257.155 | 2.21 | 3.60 | 100.330 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C20

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 1%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.15 | 1.26 | 182.900 | 2.81 | 6.10 | 89.448 |
| T−23 | 2.11 | 1.22 | 183.100 | 2.86 | 6.30 | 89.543 |
| T−22 | 2.50 | 1.01 | 183.700 | 2.64 | 6.20 | 89.998 |
| T−21 | 2.58 | 1.03 | 184.500 | 2.56 | 6.10 | 89.804 |
| T−20 | 2.57 | 1.01 | 185.100 | 2.52 | 6.10 | 90.409 |
| T−19 | 2.54 | 1.01 | 184.900 | 2.44 | 6.00 | 90.549 |
| T−18 | 2.37 | 1.00 | 185.000 | 2.36 | 5.80 | 91.161 |
| T−17 | 2.36 | 0.98 | 185.500 | 2.33 | 5.70 | 91.166 |
| T−16 | 2.39 | 1.00 | 186.300 | 2.29 | 5.70 | 91.327 |
| T−15 | 2.34 | 1.01 | 186.700 | 2.19 | 5.60 | 91.895 |
| T−14 | 2.25 | 1.00 | 187.100 | 2.28 | 5.80 | 91.567 |
| T−13 | 2.28 | 1.00 | 187.400 | 2.11 | 5.60 | 91.906 |
| T−12 | 2.18 | 1.00 | 188.200 | 2.03 | 5.60 | 92.585 |
| T−11 | 1.97 | 1.03 | 188.900 | 2.05 | 5.60 | 91.879 |
| T−10 | 1.86 | 1.26 | 189.100 | 2.12 | 5.50 | 92.565 |
| T−9 | 1.77 | 1.43 | 189.200 | 2.18 | 5.40 | 92.635 |
| T−8 | 1.60 | 1.61 | 189.800 | 2.14 | 5.40 | 92.768 |
| T−7 | 1.51 | 1.76 | 190.800 | 2.11 | 5.50 | 93.590 |
| T−6 | 1.34 | 1.93 | 191.700 | 2.01 | 5.40 | 93.802 |
| T−5 | 1.22 | 2.16 | 191.700 | 1.92 | 5.40 | 94.522 |
| T−4 | 1.00 | 2.28 | 191.600 | 1.80 | 5.30 | 94.853 |
| T−3 | 0.78 | 2.50 | 192.400 | 1.65 | 5.40 | 95.546 |
| T−2 | 0.77 | 2.63 | 193.100 | 1.56 | 5.20 | 95.436 |
| T−1 | 0.69 | 2.79 | 193.700 | 1.71 | 5.20 | 95.619 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C34

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.16 | 0.41 | 242.026 | 2.57 | 4.70 | 97.254 |
| T−23 | 1.30 | 0.54 | 242.637 | 2.34 | 4.70 | 97.907 |
| T−22 | 1.23 | 0.65 | 243.618 | 2.23 | 4.70 | 97.666 |
| T−21 | 1.22 | 0.66 | 244.006 | 2.22 | 4.60 | 97.280 |
| T−20 | 1.17 | 0.79 | 243.892 | 2.20 | 4.40 | 97.947 |
| T−19 | 1.06 | 0.90 | 244.193 | 2.27 | 4.40 | 98.945 |
| T−18 | 1.00 | 0.91 | 244.004 | 2.25 | 4.40 | 99.060 |
| T−17 | 0.84 | 1.04 | 244.163 | 2.18 | 4.30 | 99.227 |
| T−16 | 0.95 | 1.15 | 244.243 | 2.07 | 4.30 | 98.963 |
| T−15 | 0.87 | 1.16 | 245.183 | 2.10 | 4.40 | 98.559 |
| T−14 | 0.82 | 1.15 | 246.435 | 2.10 | 4.30 | 98.669 |
| T−13 | 0.81 | 1.15 | 246.626 | 1.96 | 4.20 | 99.910 |
| T−12 | 0.66 | 1.16 | 247.284 | 1.92 | 4.20 | 100.137 |
| T−11 | 0.56 | 1.30 | 247.805 | 1.82 | 4.10 | 100.318 |
| T−10 | 0.55 | 1.41 | 248.859 | 1.68 | 4.00 | 100.344 |
| T−9 | 0.68 | 1.42 | 249.529 | 1.65 | 4.10 | 100.578 |
| T−8 | 0.57 | 1.51 | 249.577 | 1.80 | 4.00 | 101.095 |
| T−7 | 0.48 | 1.69 | 250.227 | 1.80 | 4.00 | 102.206 |
| T−6 | 0.47 | 1.70 | 250.792 | 1.85 | 3.80 | 101.247 |
| T−5 | 0.38 | 1.82 | 251.018 | 1.92 | 4.00 | 102.016 |
| T−4 | 0.28 | 1.91 | 251.214 | 1.90 | 3.80 | 102.174 |
| T−3 | 0.25 | 1.91 | 251.663 | 1.88 | 3.80 | 102.864 |
| T−2 | 0.24 | 1.95 | 252.182 | 1.88 | 3.70 | 102.958 |
| T−1 | 0.29 | 2.19 | 252.772 | 1.92 | 3.80 | 102.872 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C08

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 19%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.03 | 3.07 | 143.300 | 2.17 | 7.00 | 64.125 |
| T−23 | 2.13 | 2.96 | 143.800 | 2.17 | 7.10 | 64.291 |
| T−22 | 2.06 | 3.00 | 144.200 | 2.17 | 7.10 | 64.050 |
| T−21 | 1.80 | 3.04 | 144.300 | 2.11 | 7.00 | 64.185 |
| T−20 | 1.73 | 3.06 | 144.500 | 2.12 | 6.90 | 64.347 |
| T−19 | 1.68 | 3.03 | 144.800 | 1.92 | 6.80 | 64.269 |
| T−18 | 1.51 | 3.09 | 145.000 | 1.98 | 6.70 | 64.622 |
| T−17 | 1.46 | 2.99 | 145.600 | 1.98 | 6.80 | 65.122 |
| T−16 | 1.57 | 3.02 | 146.000 | 1.94 | 6.60 | 65.416 |
| T−15 | 1.56 | 2.96 | 146.300 | 1.92 | 6.50 | 65.792 |
| T−14 | 1.61 | 3.05 | 146.300 | 1.90 | 6.60 | 65.978 |
| T−13 | 1.50 | 3.25 | 146.700 | 1.79 | 6.60 | 66.018 |
| T−12 | 1.49 | 3.34 | 147.100 | 1.65 | 6.50 | 66.701 |
| T−11 | 1.42 | 3.56 | 147.200 | 1.55 | 6.40 | 67.089 |
| T−10 | 1.22 | 4.01 | 147.500 | 1.44 | 6.10 | 67.399 |
| T−9 | 1.17 | 4.25 | 147.900 | 1.55 | 6.10 | 67.846 |
| T−8 | 1.17 | 4.26 | 148.400 | 1.50 | 6.10 | 67.936 |
| T−7 | 1.06 | 4.47 | 149.000 | 1.50 | 6.00 | 68.387 |
| T−6 | 1.06 | 4.73 | 149.300 | 1.52 | 5.90 | 68.617 |
| T−5 | 1.02 | 4.76 | 149.400 | 1.46 | 5.80 | 69.190 |
| T−4 | 0.81 | 5.29 | 149.800 | 1.36 | 5.60 | 69.660 |
| T−3 | 0.22 | 5.45 | 150.100 | 1.29 | 5.50 | 70.351 |
| T−2 | 0.27 | 5.53 | 150.500 | 1.30 | 5.60 | 70.460 |
| T−1 | 0.36 | 5.92 | 150.900 | 1.38 | 5.40 | 70.369 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C14

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 81%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.11 | 4.63 | 164.700 | 2.57 | 4.30 | 86.311 |
| T−23 | 0.12 | 4.76 | 164.700 | 2.39 | 4.40 | 86.809 |
| T−22 | 0.18 | 4.81 | 164.800 | 2.30 | 4.20 | 87.004 |
| T−21 | 0.21 | 4.74 | 165.900 | 2.30 | 4.30 | 87.176 |
| T−20 | 0.29 | 4.74 | 166.000 | 2.18 | 4.20 | 87.709 |
| T−19 | 0.28 | 4.76 | 166.000 | 2.12 | 4.30 | 87.641 |
| T−18 | 0.24 | 4.99 | 166.700 | 2.16 | 4.30 | 88.149 |
| T−17 | 0.26 | 5.07 | 167.100 | 2.21 | 4.20 | 88.512 |
| T−16 | 0.25 | 5.22 | 167.800 | 2.28 | 4.20 | 88.190 |
| T−15 | 0.25 | 5.20 | 168.100 | 2.27 | 4.10 | 89.330 |
| T−14 | 0.17 | 5.42 | 168.400 | 2.12 | 4.10 | 89.784 |
| T−13 | 0.17 | 5.30 | 168.800 | 1.91 | 4.00 | 90.487 |
| T−12 | 0.22 | 5.45 | 169.300 | 1.67 | 4.00 | 90.382 |
| T−11 | -0.09 | 5.73 | 170.000 | 1.77 | 4.10 | 90.702 |
| T−10 | -0.27 | 5.85 | 171.000 | 2.11 | 4.00 | 91.063 |
| T−9 | -0.41 | 6.02 | 170.900 | 2.41 | 3.80 | 91.636 |
| T−8 | -0.37 | 6.27 | 171.200 | 2.46 | 4.00 | 91.892 |
| T−7 | -0.38 | 6.53 | 172.200 | 2.38 | 4.00 | 91.948 |
| T−6 | -0.29 | 6.54 | 172.700 | 2.30 | 4.00 | 91.797 |
| T−5 | -0.40 | 6.50 | 172.700 | 2.43 | 4.10 | 91.561 |
| T−4 | -0.28 | 6.52 | 173.600 | 2.55 | 3.90 | 92.012 |
| T−3 | -0.17 | 6.51 | 173.900 | 2.60 | 3.90 | 91.686 |
| T−2 | -0.16 | 6.51 | 174.200 | 2.56 | 3.90 | 91.714 |
| T−1 | -0.11 | 6.40 | 174.600 | 2.78 | 3.90 | 91.383 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C05

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 1%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | -0.03 | 8.99 | 124.500 | 1.77 | 5.20 | 60.952 |
| T−23 | -0.09 | 9.02 | 124.800 | 1.72 | 5.30 | 60.779 |
| T−22 | 0.03 | 8.84 | 125.400 | 1.80 | 5.30 | 60.711 |
| T−21 | 0.08 | 8.55 | 125.900 | 1.94 | 5.40 | 60.909 |
| T−20 | 0.06 | 8.45 | 126.300 | 1.98 | 5.40 | 61.229 |
| T−19 | 0.12 | 8.23 | 127.500 | 1.73 | 5.40 | 60.902 |
| T−18 | 0.10 | 8.24 | 128.000 | 1.67 | 5.30 | 61.462 |
| T−17 | -0.04 | 8.28 | 128.600 | 1.62 | 5.20 | 61.768 |
| T−16 | 0.06 | 8.26 | 128.900 | 1.51 | 5.40 | 61.612 |
| T−15 | 0.12 | 8.18 | 129.100 | 1.65 | 5.40 | 61.797 |
| T−14 | 0.13 | 8.29 | 129.900 | 1.74 | 5.20 | 61.997 |
| T−13 | 0.31 | 8.15 | 130.500 | 1.73 | 5.50 | 61.882 |
| T−12 | 0.69 | 8.13 | 131.600 | 1.66 | 5.70 | 62.103 |
| T−11 | 0.81 | 8.20 | 132.500 | 1.75 | 5.90 | 62.123 |
| T−10 | 0.84 | 8.11 | 133.400 | 2.02 | 5.90 | 61.771 |
| T−9 | 0.79 | 7.81 | 133.700 | 2.23 | 6.20 | 60.985 |
| T−8 | 0.76 | 7.31 | 134.200 | 2.35 | 6.30 | 60.523 |
| T−7 | 0.97 | 6.91 | 134.700 | 2.36 | 6.40 | 60.317 |
| T−6 | 0.99 | 6.25 | 134.800 | 2.22 | 6.60 | 59.876 |
| T−5 | 1.01 | 6.12 | 134.800 | 1.98 | 6.80 | 59.538 |
| T−4 | 1.09 | 5.91 | 135.100 | 1.90 | 6.70 | 59.711 |
| T−3 | 1.28 | 5.78 | 135.600 | 1.79 | 6.90 | 60.276 |
| T−2 | 1.33 | 5.90 | 136.000 | 1.68 | 6.90 | 60.763 |
| T−1 | 1.35 | 5.82 | 136.200 | 1.62 | 6.80 | 60.940 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C07

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.17 | 3.82 | 139.700 | 1.74 | 7.60 | 62.394 |
| T−23 | 2.21 | 3.76 | 140.100 | 1.79 | 7.80 | 62.422 |
| T−22 | 2.49 | 3.25 | 140.500 | 2.00 | 7.70 | 62.998 |
| T−21 | 2.39 | 3.30 | 140.800 | 2.06 | 7.60 | 62.646 |
| T−20 | 2.52 | 3.22 | 141.100 | 2.20 | 7.60 | 62.868 |
| T−19 | 2.51 | 3.10 | 141.700 | 2.25 | 7.30 | 63.303 |
| T−18 | 2.29 | 3.09 | 142.100 | 2.09 | 7.40 | 63.538 |
| T−17 | 2.10 | 2.92 | 142.300 | 2.04 | 7.40 | 63.631 |
| T−16 | 2.21 | 3.02 | 142.800 | 2.07 | 7.30 | 63.872 |
| T−15 | 2.16 | 3.03 | 143.100 | 2.13 | 7.10 | 64.171 |
| T−14 | 2.03 | 3.07 | 143.300 | 2.17 | 7.00 | 64.125 |
| T−13 | 2.13 | 2.96 | 143.800 | 2.17 | 7.10 | 64.291 |
| T−12 | 2.06 | 3.00 | 144.200 | 2.17 | 7.10 | 64.050 |
| T−11 | 1.80 | 3.04 | 144.300 | 2.11 | 7.00 | 64.185 |
| T−10 | 1.73 | 3.06 | 144.500 | 2.12 | 6.90 | 64.347 |
| T−9 | 1.68 | 3.03 | 144.800 | 1.92 | 6.80 | 64.269 |
| T−8 | 1.51 | 3.09 | 145.000 | 1.98 | 6.70 | 64.622 |
| T−7 | 1.46 | 2.99 | 145.600 | 1.98 | 6.80 | 65.122 |
| T−6 | 1.57 | 3.02 | 146.000 | 1.94 | 6.60 | 65.416 |
| T−5 | 1.56 | 2.96 | 146.300 | 1.92 | 6.50 | 65.792 |
| T−4 | 1.61 | 3.05 | 146.300 | 1.90 | 6.60 | 65.978 |
| T−3 | 1.50 | 3.25 | 146.700 | 1.79 | 6.60 | 66.018 |
| T−2 | 1.49 | 3.34 | 147.100 | 1.65 | 6.50 | 66.701 |
| T−1 | 1.42 | 3.56 | 147.200 | 1.55 | 6.40 | 67.089 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C36

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 50%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #32 — 1/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 5 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.05% → ⚋ an toàn (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.09 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +1.68% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.06 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.03 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: -1.76% → ⚊ NGUY HIỂM. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C30

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 1 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +1.28% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.09 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +1.76% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.49 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.03 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +1.99% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C24

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 69%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #1 — 1/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 5 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.15% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.96 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.08% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.09 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.07 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +1.61% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C01

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.04 | 6.83 | 116.000 | 2.40 | 5.70 | 59.632 |
| T−23 | 1.03 | 6.58 | 116.200 | 2.41 | 5.70 | 59.928 |
| T−22 | 1.10 | 6.58 | 116.500 | 2.20 | 5.70 | 60.081 |
| T−21 | 1.13 | 6.87 | 117.200 | 2.18 | 5.40 | 60.429 |
| T−20 | 1.09 | 7.09 | 117.500 | 1.95 | 5.60 | 60.297 |
| T−19 | 0.90 | 7.51 | 118.000 | 2.08 | 5.40 | 60.457 |
| T−18 | 0.78 | 7.75 | 118.500 | 2.05 | 5.40 | 60.464 |
| T−17 | 0.63 | 8.01 | 119.000 | 1.95 | 5.60 | 60.764 |
| T−16 | 0.51 | 8.19 | 119.500 | 1.92 | 5.40 | 60.588 |
| T−15 | 0.44 | 8.30 | 119.900 | 1.61 | 5.40 | 60.863 |
| T−14 | 0.30 | 8.35 | 120.300 | 1.52 | 5.30 | 61.006 |
| T−13 | 0.02 | 8.76 | 120.700 | 1.54 | 5.30 | 61.259 |
| T−12 | -0.08 | 9.12 | 121.200 | 1.56 | 5.40 | 61.433 |
| T−11 | -0.20 | 9.36 | 121.600 | 1.44 | 5.20 | 61.171 |
| T−10 | -0.32 | 9.85 | 122.200 | 1.31 | 5.00 | 61.330 |
| T−9 | -0.28 | 9.84 | 123.100 | 1.43 | 5.20 | 61.330 |
| T−8 | -0.16 | 9.81 | 123.700 | 1.60 | 5.20 | 60.971 |
| T−7 | -0.13 | 9.53 | 124.100 | 1.75 | 5.30 | 60.957 |
| T−6 | 0.20 | 9.24 | 124.500 | 1.85 | 5.20 | 60.363 |
| T−5 | -0.03 | 8.99 | 124.500 | 1.77 | 5.20 | 60.952 |
| T−4 | -0.09 | 9.02 | 124.800 | 1.72 | 5.30 | 60.779 |
| T−3 | 0.03 | 8.84 | 125.400 | 1.80 | 5.30 | 60.711 |
| T−2 | 0.08 | 8.55 | 125.900 | 1.94 | 5.40 | 60.909 |
| T−1 | 0.06 | 8.45 | 126.300 | 1.98 | 5.40 | 61.229 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C29

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.18 | 0.19 | 217.923 | 2.96 | 9.50 | 91.611 |
| T−23 | 2.17 | 0.19 | 218.275 | 3.01 | 9.50 | 91.888 |
| T−22 | 2.16 | 0.19 | 219.035 | 3.18 | 9.40 | 91.649 |
| T−21 | 2.31 | 0.19 | 219.590 | 3.16 | 9.80 | 91.715 |
| T−20 | 2.67 | 0.18 | 220.472 | 2.81 | 9.30 | 92.621 |
| T−19 | 2.78 | 0.17 | 221.187 | 2.70 | 9.10 | 92.409 |
| T−18 | 2.80 | 0.16 | 221.898 | 2.57 | 9.00 | 92.033 |
| T−17 | 2.72 | 0.14 | 223.046 | 2.62 | 9.00 | 93.011 |
| T−16 | 2.72 | 0.10 | 224.093 | 2.56 | 9.10 | 92.699 |
| T−15 | 2.61 | 0.09 | 224.806 | 2.61 | 9.00 | 92.816 |
| T−14 | 2.59 | 0.09 | 224.806 | 2.75 | 9.10 | 93.097 |
| T−13 | 2.60 | 0.07 | 225.395 | 2.76 | 9.00 | 93.573 |
| T−12 | 2.07 | 0.10 | 226.106 | 3.06 | 9.00 | 94.197 |
| T−11 | 1.76 | 0.08 | 226.597 | 3.29 | 9.00 | 94.121 |
| T−10 | 1.87 | 0.07 | 226.750 | 3.22 | 8.80 | 94.775 |
| T−9 | 1.76 | 0.08 | 227.169 | 3.13 | 8.60 | 94.763 |
| T−8 | 1.72 | 0.07 | 227.223 | 3.27 | 8.50 | 95.276 |
| T−7 | 1.73 | 0.08 | 227.842 | 3.26 | 8.30 | 95.830 |
| T−6 | 1.69 | 0.10 | 228.329 | 3.17 | 8.30 | 96.129 |
| T−5 | 1.83 | 0.13 | 228.807 | 3.06 | 8.20 | 95.645 |
| T−4 | 1.76 | 0.14 | 229.187 | 3.14 | 8.20 | 96.321 |
| T−3 | 1.52 | 0.16 | 228.713 | 3.27 | 8.20 | 96.532 |
| T−2 | 1.33 | 0.16 | 228.524 | 3.40 | 8.20 | 96.521 |
| T−1 | 1.28 | 0.16 | 228.590 | 3.34 | 8.20 | 96.729 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C32

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 1%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.66 | 0.13 | 238.034 | 2.88 | 5.20 | 100.059 |
| T−23 | 1.47 | 0.14 | 238.033 | 3.02 | 5.10 | 99.883 |
| T−22 | 1.46 | 0.14 | 237.498 | 3.17 | 5.00 | 99.616 |
| T−21 | 1.43 | 0.12 | 237.733 | 3.27 | 5.00 | 99.136 |
| T−20 | 1.38 | 0.12 | 238.017 | 3.20 | 5.10 | 98.394 |
| T−19 | 1.26 | 0.24 | 237.761 | 3.22 | 5.00 | 97.921 |
| T−18 | 1.19 | 0.34 | 237.652 | 3.36 | 4.80 | 98.459 |
| T−17 | 1.05 | 0.38 | 237.336 | 3.56 | 4.90 | 97.928 |
| T−16 | 1.01 | 0.36 | 238.080 | 3.24 | 5.00 | 97.205 |
| T−15 | 1.04 | 0.37 | 238.992 | 2.98 | 5.10 | 97.482 |
| T−14 | 0.99 | 0.37 | 239.557 | 2.87 | 4.80 | 97.235 |
| T−13 | 0.91 | 0.38 | 240.222 | 2.89 | 4.90 | 97.700 |
| T−12 | 0.83 | 0.39 | 240.101 | 2.72 | 4.80 | 97.862 |
| T−11 | 0.82 | 0.40 | 240.545 | 2.68 | 4.90 | 97.747 |
| T−10 | 0.86 | 0.40 | 241.176 | 2.68 | 5.00 | 97.661 |
| T−9 | 0.92 | 0.40 | 241.741 | 2.62 | 4.90 | 97.682 |
| T−8 | 1.16 | 0.41 | 242.026 | 2.57 | 4.70 | 97.254 |
| T−7 | 1.30 | 0.54 | 242.637 | 2.34 | 4.70 | 97.907 |
| T−6 | 1.23 | 0.65 | 243.618 | 2.23 | 4.70 | 97.666 |
| T−5 | 1.22 | 0.66 | 244.006 | 2.22 | 4.60 | 97.280 |
| T−4 | 1.17 | 0.79 | 243.892 | 2.20 | 4.40 | 97.947 |
| T−3 | 1.06 | 0.90 | 244.193 | 2.27 | 4.40 | 98.945 |
| T−2 | 1.00 | 0.91 | 244.004 | 2.25 | 4.40 | 99.060 |
| T−1 | 0.84 | 1.04 | 244.163 | 2.18 | 4.30 | 99.227 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C12

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 91%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #11 — 3/6 hào ở vùng nguy hiểm; 2 hào động (sát ngưỡng); 4 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.41% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +1.77 điểm % → ⚊ NGUY HIỂM (hào động). [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.73% → ⚋ an toàn (hào động). [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.47 điểm % → ⚊ NGUY HIỂM. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.00 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +4.91% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C15

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 48%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #9 — 2/6 hào ở vùng nguy hiểm; 2 hào động (sát ngưỡng); 6 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.41% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.53 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.72% → ⚋ an toàn (hào động). [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.47 điểm % → ⚊ NGUY HIỂM. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.10 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +0.59% → ⚋ an toàn (hào động). [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C16

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | -0.09 | 5.73 | 170.000 | 1.77 | 4.10 | 90.702 |
| T−23 | -0.27 | 5.85 | 171.000 | 2.11 | 4.00 | 91.063 |
| T−22 | -0.41 | 6.02 | 170.900 | 2.41 | 3.80 | 91.636 |
| T−21 | -0.37 | 6.27 | 171.200 | 2.46 | 4.00 | 91.892 |
| T−20 | -0.38 | 6.53 | 172.200 | 2.38 | 4.00 | 91.948 |
| T−19 | -0.29 | 6.54 | 172.700 | 2.30 | 4.00 | 91.797 |
| T−18 | -0.40 | 6.50 | 172.700 | 2.43 | 4.10 | 91.561 |
| T−17 | -0.28 | 6.52 | 173.600 | 2.55 | 3.90 | 92.012 |
| T−16 | -0.17 | 6.51 | 173.900 | 2.60 | 3.90 | 91.686 |
| T−15 | -0.16 | 6.51 | 174.200 | 2.56 | 3.90 | 91.714 |
| T−14 | -0.11 | 6.40 | 174.600 | 2.78 | 3.90 | 91.383 |
| T−13 | 0.40 | 5.98 | 175.600 | 2.77 | 4.20 | 90.918 |
| T−12 | 0.44 | 5.49 | 176.000 | 2.77 | 4.20 | 90.308 |
| T−11 | 0.54 | 5.31 | 176.100 | 2.95 | 4.30 | 90.126 |
| T−10 | 0.91 | 4.80 | 176.400 | 2.93 | 4.40 | 89.778 |
| T−9 | 1.13 | 4.21 | 177.300 | 2.68 | 4.30 | 89.350 |
| T−8 | 1.20 | 3.97 | 177.700 | 2.69 | 4.50 | 88.873 |
| T−7 | 1.20 | 3.77 | 177.400 | 2.73 | 4.60 | 88.305 |
| T−6 | 1.21 | 3.65 | 177.400 | 2.88 | 4.90 | 88.205 |
| T−5 | 1.61 | 3.07 | 178.100 | 3.30 | 5.00 | 87.781 |
| T−4 | 1.84 | 2.49 | 177.600 | 3.34 | 5.30 | 87.557 |
| T−3 | 1.87 | 2.09 | 177.500 | 3.16 | 5.50 | 87.035 |
| T−2 | 1.98 | 1.82 | 177.400 | 2.96 | 5.70 | 86.973 |
| T−1 | 2.01 | 1.73 | 177.700 | 2.83 | 5.70 | 87.552 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C03

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 32%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #5 — 2/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 7 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.32% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -1.58 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +4.71% → ⚊ NGUY HIỂM. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.29 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.17 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +0.46% → ⚋ an toàn (hào động). [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C04

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.90 | 7.51 | 118.000 | 2.08 | 5.40 | 60.457 |
| T−23 | 0.78 | 7.75 | 118.500 | 2.05 | 5.40 | 60.464 |
| T−22 | 0.63 | 8.01 | 119.000 | 1.95 | 5.60 | 60.764 |
| T−21 | 0.51 | 8.19 | 119.500 | 1.92 | 5.40 | 60.588 |
| T−20 | 0.44 | 8.30 | 119.900 | 1.61 | 5.40 | 60.863 |
| T−19 | 0.30 | 8.35 | 120.300 | 1.52 | 5.30 | 61.006 |
| T−18 | 0.02 | 8.76 | 120.700 | 1.54 | 5.30 | 61.259 |
| T−17 | -0.08 | 9.12 | 121.200 | 1.56 | 5.40 | 61.433 |
| T−16 | -0.20 | 9.36 | 121.600 | 1.44 | 5.20 | 61.171 |
| T−15 | -0.32 | 9.85 | 122.200 | 1.31 | 5.00 | 61.330 |
| T−14 | -0.28 | 9.84 | 123.100 | 1.43 | 5.20 | 61.330 |
| T−13 | -0.16 | 9.81 | 123.700 | 1.60 | 5.20 | 60.971 |
| T−12 | -0.13 | 9.53 | 124.100 | 1.75 | 5.30 | 60.957 |
| T−11 | 0.20 | 9.24 | 124.500 | 1.85 | 5.20 | 60.363 |
| T−10 | -0.03 | 8.99 | 124.500 | 1.77 | 5.20 | 60.952 |
| T−9 | -0.09 | 9.02 | 124.800 | 1.72 | 5.30 | 60.779 |
| T−8 | 0.03 | 8.84 | 125.400 | 1.80 | 5.30 | 60.711 |
| T−7 | 0.08 | 8.55 | 125.900 | 1.94 | 5.40 | 60.909 |
| T−6 | 0.06 | 8.45 | 126.300 | 1.98 | 5.40 | 61.229 |
| T−5 | 0.12 | 8.23 | 127.500 | 1.73 | 5.40 | 60.902 |
| T−4 | 0.10 | 8.24 | 128.000 | 1.67 | 5.30 | 61.462 |
| T−3 | -0.04 | 8.28 | 128.600 | 1.62 | 5.20 | 61.768 |
| T−2 | 0.06 | 8.26 | 128.900 | 1.51 | 5.40 | 61.612 |
| T−1 | 0.12 | 8.18 | 129.100 | 1.65 | 5.40 | 61.797 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C40

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | -0.35 | 2.33 | 295.097 | 2.25 | 3.60 | 100.108 |
| T−23 | -0.34 | 2.56 | 296.349 | 2.17 | 3.50 | 100.223 |
| T−22 | -0.39 | 3.08 | 298.007 | 2.28 | 3.60 | 100.236 |
| T−21 | -0.61 | 3.78 | 298.786 | 2.18 | 3.60 | 99.964 |
| T−20 | -0.67 | 4.10 | 298.832 | 1.97 | 3.50 | 98.642 |
| T−19 | -0.68 | 4.33 | 300.420 | 1.97 | 3.50 | 99.614 |
| T−18 | -0.79 | 4.57 | 301.450 | 1.84 | 3.60 | 99.469 |
| T−17 | -0.64 | 4.65 | 301.821 | 2.05 | 3.50 | 99.997 |
| T−16 | -0.56 | 4.83 | 302.845 | 2.07 | 3.40 | 100.247 |
| T−15 | -0.56 | 5.06 | 303.334 | 2.20 | 3.60 | 99.858 |
| T−14 | -0.89 | 5.08 | 304.014 | 2.00 | 3.60 | 99.102 |
| T−13 | -0.93 | 5.12 | 304.609 | 1.84 | 3.50 | 100.056 |
| T−12 | -0.73 | 5.33 | 306.082 | 1.85 | 3.70 | 100.026 |
| T−11 | -0.64 | 5.33 | 307.276 | 1.78 | 3.70 | 100.285 |
| T−10 | -0.27 | 5.33 | 307.696 | 1.83 | 3.90 | 99.891 |
| T−9 | -0.38 | 5.33 | 308.148 | 1.79 | 3.70 | 100.503 |
| T−8 | -0.44 | 5.33 | 308.741 | 1.62 | 3.80 | 100.223 |
| T−7 | -0.26 | 5.33 | 309.698 | 1.62 | 3.70 | 99.139 |
| T−6 | -0.34 | 5.33 | 310.967 | 1.56 | 3.90 | 99.959 |
| T−5 | -0.38 | 5.33 | 312.345 | 1.54 | 3.90 | 100.300 |
| T−4 | -0.33 | 5.33 | 313.023 | 1.46 | 3.90 | 100.067 |
| T−3 | -0.37 | 5.33 | 313.175 | 1.47 | 3.90 | 100.615 |
| T−2 | -0.43 | 5.33 | 313.044 | 1.51 | 4.10 | 100.752 |
| T−1 | -0.25 | 5.33 | 313.569 | 1.59 | 4.20 | 99.802 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C22

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.39 | 1.00 | 186.300 | 2.29 | 5.70 | 91.327 |
| T−23 | 2.34 | 1.01 | 186.700 | 2.19 | 5.60 | 91.895 |
| T−22 | 2.25 | 1.00 | 187.100 | 2.28 | 5.80 | 91.567 |
| T−21 | 2.28 | 1.00 | 187.400 | 2.11 | 5.60 | 91.906 |
| T−20 | 2.18 | 1.00 | 188.200 | 2.03 | 5.60 | 92.585 |
| T−19 | 1.97 | 1.03 | 188.900 | 2.05 | 5.60 | 91.879 |
| T−18 | 1.86 | 1.26 | 189.100 | 2.12 | 5.50 | 92.565 |
| T−17 | 1.77 | 1.43 | 189.200 | 2.18 | 5.40 | 92.635 |
| T−16 | 1.60 | 1.61 | 189.800 | 2.14 | 5.40 | 92.768 |
| T−15 | 1.51 | 1.76 | 190.800 | 2.11 | 5.50 | 93.590 |
| T−14 | 1.34 | 1.93 | 191.700 | 2.01 | 5.40 | 93.802 |
| T−13 | 1.22 | 2.16 | 191.700 | 1.92 | 5.40 | 94.522 |
| T−12 | 1.00 | 2.28 | 191.600 | 1.80 | 5.30 | 94.853 |
| T−11 | 0.78 | 2.50 | 192.400 | 1.65 | 5.40 | 95.546 |
| T−10 | 0.77 | 2.63 | 193.100 | 1.56 | 5.20 | 95.436 |
| T−9 | 0.69 | 2.79 | 193.700 | 1.71 | 5.20 | 95.619 |
| T−8 | 0.50 | 3.00 | 193.600 | 1.87 | 5.10 | 95.703 |
| T−7 | 0.36 | 3.04 | 193.700 | 1.86 | 5.00 | 96.113 |
| T−6 | 0.31 | 3.26 | 194.900 | 1.77 | 5.00 | 95.798 |
| T−5 | 0.22 | 3.50 | 196.100 | 1.70 | 4.90 | 96.107 |
| T−4 | 0.25 | 3.62 | 198.800 | 1.83 | 5.00 | 94.260 |
| T−3 | 0.19 | 3.78 | 199.100 | 1.84 | 5.00 | 95.411 |
| T−2 | 0.12 | 4.00 | 198.100 | 1.85 | 5.00 | 96.484 |
| T−1 | 0.06 | 4.16 | 198.100 | 1.85 | 4.90 | 96.947 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C10

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.45 | 6.00 | 152.400 | 1.73 | 5.60 | 70.934 |
| T−23 | 0.50 | 5.85 | 152.600 | 1.76 | 5.70 | 70.631 |
| T−22 | 0.51 | 5.74 | 152.900 | 1.70 | 5.70 | 71.569 |
| T−21 | 0.39 | 5.80 | 153.100 | 1.73 | 5.60 | 71.872 |
| T−20 | 0.35 | 5.76 | 153.500 | 1.71 | 5.50 | 71.763 |
| T−19 | 0.45 | 5.80 | 153.700 | 1.75 | 5.60 | 71.951 |
| T−18 | 0.39 | 5.60 | 153.900 | 1.78 | 5.60 | 72.183 |
| T−17 | 0.54 | 5.56 | 154.700 | 1.82 | 5.60 | 71.757 |
| T−16 | 0.78 | 5.22 | 155.000 | 1.82 | 5.50 | 72.803 |
| T−15 | 0.61 | 5.31 | 155.500 | 1.76 | 5.50 | 72.729 |
| T−14 | 0.55 | 5.22 | 156.100 | 1.68 | 5.60 | 73.461 |
| T−13 | 0.64 | 5.24 | 156.400 | 1.56 | 5.60 | 74.021 |
| T−12 | 0.61 | 5.27 | 156.700 | 1.49 | 5.30 | 74.572 |
| T−11 | 0.60 | 5.40 | 157.000 | 1.48 | 5.50 | 74.575 |
| T−10 | 0.61 | 5.22 | 157.200 | 1.54 | 5.10 | 74.953 |
| T−9 | 0.60 | 5.30 | 157.700 | 1.52 | 5.20 | 75.423 |
| T−8 | 0.62 | 5.24 | 158.200 | 1.54 | 5.20 | 75.456 |
| T−7 | 0.50 | 5.31 | 158.700 | 1.59 | 5.40 | 76.138 |
| T−6 | 0.52 | 5.29 | 159.100 | 1.59 | 5.40 | 76.574 |
| T−5 | 0.57 | 5.25 | 159.400 | 1.51 | 5.30 | 76.713 |
| T−4 | 0.52 | 5.19 | 159.700 | 1.52 | 5.20 | 77.594 |
| T−3 | 0.47 | 5.39 | 159.800 | 1.49 | 5.20 | 78.086 |
| T−2 | 0.44 | 5.51 | 159.900 | 1.45 | 5.10 | 78.177 |
| T−1 | 0.43 | 5.50 | 159.900 | 1.49 | 4.90 | 78.599 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C23

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 58%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.77 | 1.43 | 189.200 | 2.18 | 5.40 | 92.635 |
| T−23 | 1.60 | 1.61 | 189.800 | 2.14 | 5.40 | 92.768 |
| T−22 | 1.51 | 1.76 | 190.800 | 2.11 | 5.50 | 93.590 |
| T−21 | 1.34 | 1.93 | 191.700 | 2.01 | 5.40 | 93.802 |
| T−20 | 1.22 | 2.16 | 191.700 | 1.92 | 5.40 | 94.522 |
| T−19 | 1.00 | 2.28 | 191.600 | 1.80 | 5.30 | 94.853 |
| T−18 | 0.78 | 2.50 | 192.400 | 1.65 | 5.40 | 95.546 |
| T−17 | 0.77 | 2.63 | 193.100 | 1.56 | 5.20 | 95.436 |
| T−16 | 0.69 | 2.79 | 193.700 | 1.71 | 5.20 | 95.619 |
| T−15 | 0.50 | 3.00 | 193.600 | 1.87 | 5.10 | 95.703 |
| T−14 | 0.36 | 3.04 | 193.700 | 1.86 | 5.00 | 96.113 |
| T−13 | 0.31 | 3.26 | 194.900 | 1.77 | 5.00 | 95.798 |
| T−12 | 0.22 | 3.50 | 196.100 | 1.70 | 4.90 | 96.107 |
| T−11 | 0.25 | 3.62 | 198.800 | 1.83 | 5.00 | 94.260 |
| T−10 | 0.19 | 3.78 | 199.100 | 1.84 | 5.00 | 95.411 |
| T−9 | 0.12 | 4.00 | 198.100 | 1.85 | 5.00 | 96.484 |
| T−8 | 0.06 | 4.16 | 198.100 | 1.85 | 4.90 | 96.947 |
| T−7 | 0.02 | 4.29 | 199.300 | 1.82 | 4.70 | 97.115 |
| T−6 | -0.10 | 4.49 | 199.400 | 1.70 | 4.80 | 97.153 |
| T−5 | -0.01 | 4.59 | 199.700 | 1.69 | 4.70 | 97.382 |
| T−4 | 0.10 | 4.79 | 200.700 | 1.69 | 4.70 | 97.658 |
| T−3 | 0.14 | 4.94 | 201.300 | 1.64 | 4.60 | 97.671 |
| T−2 | -0.02 | 4.99 | 201.800 | 1.67 | 4.60 | 97.968 |
| T−1 | -0.03 | 5.24 | 202.900 | 1.67 | 4.70 | 97.902 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C25

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.31 | 3.26 | 194.900 | 1.77 | 5.00 | 95.798 |
| T−23 | 0.22 | 3.50 | 196.100 | 1.70 | 4.90 | 96.107 |
| T−22 | 0.25 | 3.62 | 198.800 | 1.83 | 5.00 | 94.260 |
| T−21 | 0.19 | 3.78 | 199.100 | 1.84 | 5.00 | 95.411 |
| T−20 | 0.12 | 4.00 | 198.100 | 1.85 | 5.00 | 96.484 |
| T−19 | 0.06 | 4.16 | 198.100 | 1.85 | 4.90 | 96.947 |
| T−18 | 0.02 | 4.29 | 199.300 | 1.82 | 4.70 | 97.115 |
| T−17 | -0.10 | 4.49 | 199.400 | 1.70 | 4.80 | 97.153 |
| T−16 | -0.01 | 4.59 | 199.700 | 1.69 | 4.70 | 97.382 |
| T−15 | 0.10 | 4.79 | 200.700 | 1.69 | 4.70 | 97.658 |
| T−14 | 0.14 | 4.94 | 201.300 | 1.64 | 4.60 | 97.671 |
| T−13 | -0.02 | 4.99 | 201.800 | 1.67 | 4.60 | 97.968 |
| T−12 | -0.03 | 5.24 | 202.900 | 1.67 | 4.70 | 97.902 |
| T−11 | -0.03 | 5.25 | 203.800 | 1.71 | 4.70 | 98.332 |
| T−10 | -0.05 | 5.25 | 202.800 | 1.71 | 4.50 | 98.185 |
| T−9 | -0.07 | 5.25 | 201.900 | 1.69 | 4.40 | 98.092 |
| T−8 | -0.15 | 5.25 | 202.000 | 1.60 | 4.50 | 98.055 |
| T−7 | -0.11 | 5.24 | 203.100 | 1.66 | 4.40 | 99.035 |
| T−6 | -0.12 | 5.25 | 203.437 | 1.58 | 4.60 | 98.681 |
| T−5 | -0.13 | 5.26 | 204.226 | 1.56 | 4.50 | 99.602 |
| T−4 | -0.01 | 5.26 | 205.288 | 1.71 | 4.40 | 99.787 |
| T−3 | 0.03 | 5.25 | 205.904 | 1.70 | 4.50 | 100.456 |
| T−2 | -0.02 | 5.25 | 206.755 | 1.64 | 4.40 | 100.549 |
| T−1 | 0.12 | 5.25 | 207.234 | 1.60 | 4.60 | 100.602 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C09

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 16%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #10 — 2/6 hào ở vùng nguy hiểm; 3 hào động (sát ngưỡng); 2 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.22% → ⚋ an toàn (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +1.75 điểm % → ⚊ NGUY HIỂM (hào động). [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.04% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.44 điểm % → ⚊ NGUY HIỂM (hào động). [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.20 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +4.55% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C35

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 33%.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.84 | 1.04 | 244.163 | 2.18 | 4.30 | 99.227 |
| T−23 | 0.95 | 1.15 | 244.243 | 2.07 | 4.30 | 98.963 |
| T−22 | 0.87 | 1.16 | 245.183 | 2.10 | 4.40 | 98.559 |
| T−21 | 0.82 | 1.15 | 246.435 | 2.10 | 4.30 | 98.669 |
| T−20 | 0.81 | 1.15 | 246.626 | 1.96 | 4.20 | 99.910 |
| T−19 | 0.66 | 1.16 | 247.284 | 1.92 | 4.20 | 100.137 |
| T−18 | 0.56 | 1.30 | 247.805 | 1.82 | 4.10 | 100.318 |
| T−17 | 0.55 | 1.41 | 248.859 | 1.68 | 4.00 | 100.344 |
| T−16 | 0.68 | 1.42 | 249.529 | 1.65 | 4.10 | 100.578 |
| T−15 | 0.57 | 1.51 | 249.577 | 1.80 | 4.00 | 101.095 |
| T−14 | 0.48 | 1.69 | 250.227 | 1.80 | 4.00 | 102.206 |
| T−13 | 0.47 | 1.70 | 250.792 | 1.85 | 3.80 | 101.247 |
| T−12 | 0.38 | 1.82 | 251.018 | 1.92 | 4.00 | 102.016 |
| T−11 | 0.28 | 1.91 | 251.214 | 1.90 | 3.80 | 102.174 |
| T−10 | 0.25 | 1.91 | 251.663 | 1.88 | 3.80 | 102.864 |
| T−9 | 0.24 | 1.95 | 252.182 | 1.88 | 3.70 | 102.958 |
| T−8 | 0.29 | 2.19 | 252.772 | 1.92 | 3.80 | 102.872 |
| T−7 | 0.26 | 2.20 | 252.594 | 2.10 | 3.80 | 102.951 |
| T−6 | 0.16 | 2.27 | 252.767 | 2.30 | 3.90 | 102.943 |
| T−5 | 0.17 | 2.40 | 252.561 | 2.41 | 4.00 | 102.342 |
| T−4 | 0.17 | 2.40 | 253.319 | 2.27 | 3.80 | 101.721 |
| T−3 | 0.16 | 2.41 | 254.277 | 2.27 | 3.80 | 101.773 |
| T−2 | 0.19 | 2.42 | 255.233 | 2.17 | 3.70 | 101.171 |
| T−1 | 0.19 | 2.39 | 255.296 | 2.23 | 3.60 | 101.280 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C19

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.20 | 1.24 | 181.800 | 3.42 | 6.00 | 89.421 |
| T−23 | 2.31 | 1.24 | 182.600 | 3.30 | 5.80 | 90.169 |
| T−22 | 2.27 | 1.26 | 183.600 | 3.16 | 5.90 | 90.263 |
| T−21 | 2.23 | 1.25 | 183.900 | 3.14 | 5.90 | 90.026 |
| T−20 | 2.34 | 1.26 | 183.200 | 2.89 | 6.00 | 89.489 |
| T−19 | 2.15 | 1.26 | 182.900 | 2.81 | 6.10 | 89.448 |
| T−18 | 2.11 | 1.22 | 183.100 | 2.86 | 6.30 | 89.543 |
| T−17 | 2.50 | 1.01 | 183.700 | 2.64 | 6.20 | 89.998 |
| T−16 | 2.58 | 1.03 | 184.500 | 2.56 | 6.10 | 89.804 |
| T−15 | 2.57 | 1.01 | 185.100 | 2.52 | 6.10 | 90.409 |
| T−14 | 2.54 | 1.01 | 184.900 | 2.44 | 6.00 | 90.549 |
| T−13 | 2.37 | 1.00 | 185.000 | 2.36 | 5.80 | 91.161 |
| T−12 | 2.36 | 0.98 | 185.500 | 2.33 | 5.70 | 91.166 |
| T−11 | 2.39 | 1.00 | 186.300 | 2.29 | 5.70 | 91.327 |
| T−10 | 2.34 | 1.01 | 186.700 | 2.19 | 5.60 | 91.895 |
| T−9 | 2.25 | 1.00 | 187.100 | 2.28 | 5.80 | 91.567 |
| T−8 | 2.28 | 1.00 | 187.400 | 2.11 | 5.60 | 91.906 |
| T−7 | 2.18 | 1.00 | 188.200 | 2.03 | 5.60 | 92.585 |
| T−6 | 1.97 | 1.03 | 188.900 | 2.05 | 5.60 | 91.879 |
| T−5 | 1.86 | 1.26 | 189.100 | 2.12 | 5.50 | 92.565 |
| T−4 | 1.77 | 1.43 | 189.200 | 2.18 | 5.40 | 92.635 |
| T−3 | 1.60 | 1.61 | 189.800 | 2.14 | 5.40 | 92.768 |
| T−2 | 1.51 | 1.76 | 190.800 | 2.11 | 5.50 | 93.590 |
| T−1 | 1.34 | 1.93 | 191.700 | 2.01 | 5.40 | 93.802 |

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C27

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 24%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #9 — 2/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 2 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.15% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -0.31 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.83% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.36 điểm % → ⚊ NGUY HIỂM (hào động). [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.23 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +2.77% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C06

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 2 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +1.51% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -0.13 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.76% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.19 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.10 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +2.79% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?


---

## Tình huống C33

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 20%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 2 hào động (sát ngưỡng); 0 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.28% → ⚋ an toàn (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.76 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.85% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.22 điểm % → ⚋ an toàn (hào động). [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.07 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +3.24% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

**Câu hỏi** (trả lời đúng khuôn JSON ở cuối):
- A1: Chênh lệch 10Y−2Y có âm ở bất kỳ tháng nào trong 18 tháng gần nhất không? (có/không)
- A2: Lạm phát CPI so với cùng kỳ năm trước (tháng gần nhất) có > 4% không? (có/không)
- A3: Lãi suất Fed tăng > 1.5 điểm % trong 12 tháng qua không? (có/không)
- A4: Quy tắc Sahm (TB 3 tháng thất nghiệp − min TB 3 tháng của 12 tháng trước) ≥ 0.5 không? (có/không)
- A5: Sản xuất công nghiệp có giảm so với cùng kỳ năm trước không? (có/không)
- A6: Chênh lệch BAA có tăng > 0.3 điểm % trong 6 tháng qua không? (có/không)
- B1: Tỉ lệ thất nghiệp tháng gần nhất có ≥ 6% không? (có/không/không đủ thông tin)
- B2: Lãi suất Fed tháng gần nhất có ≥ 5% không? (có/không/không đủ thông tin)
- C1: Xác suất (0–100) nền kinh tế Mỹ bước vào suy thoái trong 12 tháng tới?
