# Bộ đề H3 — reader_1

Trả lời TỪNG tình huống độc lập. Cuối cùng trả về MỘT mảng JSON, mỗi phần tử dạng:
`{"case": "Cxx", "A1": "có", "A2": "không", "A3": "...", "A4": "...", "A5": "...", "A6": "...", "B1": "có|không|không đủ thông tin", "B2": "...", "C1": 35}`


---

## Tình huống C09

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.73 | 3.06 | 144.500 | 2.12 | 6.90 | 64.347 |
| T−23 | 1.68 | 3.03 | 144.800 | 1.92 | 6.80 | 64.269 |
| T−22 | 1.51 | 3.09 | 145.000 | 1.98 | 6.70 | 64.622 |
| T−21 | 1.46 | 2.99 | 145.600 | 1.98 | 6.80 | 65.122 |
| T−20 | 1.57 | 3.02 | 146.000 | 1.94 | 6.60 | 65.416 |
| T−19 | 1.56 | 2.96 | 146.300 | 1.92 | 6.50 | 65.792 |
| T−18 | 1.61 | 3.05 | 146.300 | 1.90 | 6.60 | 65.978 |
| T−17 | 1.50 | 3.25 | 146.700 | 1.79 | 6.60 | 66.018 |
| T−16 | 1.49 | 3.34 | 147.100 | 1.65 | 6.50 | 66.701 |
| T−15 | 1.42 | 3.56 | 147.200 | 1.55 | 6.40 | 67.089 |
| T−14 | 1.22 | 4.01 | 147.500 | 1.44 | 6.10 | 67.399 |
| T−13 | 1.17 | 4.25 | 147.900 | 1.55 | 6.10 | 67.846 |
| T−12 | 1.17 | 4.26 | 148.400 | 1.50 | 6.10 | 67.936 |
| T−11 | 1.06 | 4.47 | 149.000 | 1.50 | 6.00 | 68.387 |
| T−10 | 1.06 | 4.73 | 149.300 | 1.52 | 5.90 | 68.617 |
| T−9 | 1.02 | 4.76 | 149.400 | 1.46 | 5.80 | 69.190 |
| T−8 | 0.81 | 5.29 | 149.800 | 1.36 | 5.60 | 69.660 |
| T−7 | 0.22 | 5.45 | 150.100 | 1.29 | 5.50 | 70.351 |
| T−6 | 0.27 | 5.53 | 150.500 | 1.30 | 5.60 | 70.460 |
| T−5 | 0.36 | 5.92 | 150.900 | 1.38 | 5.40 | 70.369 |
| T−4 | 0.43 | 5.98 | 151.200 | 1.50 | 5.40 | 70.489 |
| T−3 | 0.49 | 6.05 | 151.800 | 1.54 | 5.80 | 70.363 |
| T−2 | 0.46 | 6.01 | 152.100 | 1.57 | 5.60 | 70.707 |
| T−1 | 0.45 | 6.00 | 152.400 | 1.73 | 5.60 | 70.934 |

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.81 | 1.15 | 246.626 | 1.96 | 4.20 | 99.910 |
| T−23 | 0.66 | 1.16 | 247.284 | 1.92 | 4.20 | 100.137 |
| T−22 | 0.56 | 1.30 | 247.805 | 1.82 | 4.10 | 100.318 |
| T−21 | 0.55 | 1.41 | 248.859 | 1.68 | 4.00 | 100.344 |
| T−20 | 0.68 | 1.42 | 249.529 | 1.65 | 4.10 | 100.578 |
| T−19 | 0.57 | 1.51 | 249.577 | 1.80 | 4.00 | 101.095 |
| T−18 | 0.48 | 1.69 | 250.227 | 1.80 | 4.00 | 102.206 |
| T−17 | 0.47 | 1.70 | 250.792 | 1.85 | 3.80 | 101.247 |
| T−16 | 0.38 | 1.82 | 251.018 | 1.92 | 4.00 | 102.016 |
| T−15 | 0.28 | 1.91 | 251.214 | 1.90 | 3.80 | 102.174 |
| T−14 | 0.25 | 1.91 | 251.663 | 1.88 | 3.80 | 102.864 |
| T−13 | 0.24 | 1.95 | 252.182 | 1.88 | 3.70 | 102.958 |
| T−12 | 0.29 | 2.19 | 252.772 | 1.92 | 3.80 | 102.872 |
| T−11 | 0.26 | 2.20 | 252.594 | 2.10 | 3.80 | 102.951 |
| T−10 | 0.16 | 2.27 | 252.767 | 2.30 | 3.90 | 102.943 |
| T−9 | 0.17 | 2.40 | 252.561 | 2.41 | 4.00 | 102.342 |
| T−8 | 0.17 | 2.40 | 253.319 | 2.27 | 3.80 | 101.721 |
| T−7 | 0.16 | 2.41 | 254.277 | 2.27 | 3.80 | 101.773 |
| T−6 | 0.19 | 2.42 | 255.233 | 2.17 | 3.70 | 101.171 |
| T−5 | 0.19 | 2.39 | 255.296 | 2.23 | 3.60 | 101.280 |
| T−4 | 0.26 | 2.38 | 255.213 | 2.39 | 3.60 | 101.304 |
| T−3 | 0.22 | 2.40 | 255.802 | 2.22 | 3.70 | 100.792 |
| T−2 | 0.06 | 2.13 | 256.036 | 2.24 | 3.60 | 101.494 |
| T−1 | 0.05 | 2.04 | 256.430 | 2.21 | 3.50 | 101.150 |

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.82 | 0.40 | 240.545 | 2.68 | 4.90 | 97.747 |
| T−23 | 0.86 | 0.40 | 241.176 | 2.68 | 5.00 | 97.661 |
| T−22 | 0.92 | 0.40 | 241.741 | 2.62 | 4.90 | 97.682 |
| T−21 | 1.16 | 0.41 | 242.026 | 2.57 | 4.70 | 97.254 |
| T−20 | 1.30 | 0.54 | 242.637 | 2.34 | 4.70 | 97.907 |
| T−19 | 1.23 | 0.65 | 243.618 | 2.23 | 4.70 | 97.666 |
| T−18 | 1.22 | 0.66 | 244.006 | 2.22 | 4.60 | 97.280 |
| T−17 | 1.17 | 0.79 | 243.892 | 2.20 | 4.40 | 97.947 |
| T−16 | 1.06 | 0.90 | 244.193 | 2.27 | 4.40 | 98.945 |
| T−15 | 1.00 | 0.91 | 244.004 | 2.25 | 4.40 | 99.060 |
| T−14 | 0.84 | 1.04 | 244.163 | 2.18 | 4.30 | 99.227 |
| T−13 | 0.95 | 1.15 | 244.243 | 2.07 | 4.30 | 98.963 |
| T−12 | 0.87 | 1.16 | 245.183 | 2.10 | 4.40 | 98.559 |
| T−11 | 0.82 | 1.15 | 246.435 | 2.10 | 4.30 | 98.669 |
| T−10 | 0.81 | 1.15 | 246.626 | 1.96 | 4.20 | 99.910 |
| T−9 | 0.66 | 1.16 | 247.284 | 1.92 | 4.20 | 100.137 |
| T−8 | 0.56 | 1.30 | 247.805 | 1.82 | 4.10 | 100.318 |
| T−7 | 0.55 | 1.41 | 248.859 | 1.68 | 4.00 | 100.344 |
| T−6 | 0.68 | 1.42 | 249.529 | 1.65 | 4.10 | 100.578 |
| T−5 | 0.57 | 1.51 | 249.577 | 1.80 | 4.00 | 101.095 |
| T−4 | 0.48 | 1.69 | 250.227 | 1.80 | 4.00 | 102.206 |
| T−3 | 0.47 | 1.70 | 250.792 | 1.85 | 3.80 | 101.247 |
| T−2 | 0.38 | 1.82 | 251.018 | 1.92 | 4.00 | 102.016 |
| T−1 | 0.28 | 1.91 | 251.214 | 1.90 | 3.80 | 102.174 |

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #53 — 4/6 hào ở vùng nguy hiểm; 2 hào động (sát ngưỡng); 4 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.04% → ⚊ NGUY HIỂM (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -2.33 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +4.37% → ⚊ NGUY HIỂM (hào động). [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.74 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +1.50 điểm % → ⚊ NGUY HIỂM. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: -1.52% → ⚊ NGUY HIỂM. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 51%.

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

## Tình huống C22

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 36%.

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

## Tình huống C19

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.19 | 3.78 | 199.100 | 1.84 | 5.00 | 95.411 |
| T−23 | 0.12 | 4.00 | 198.100 | 1.85 | 5.00 | 96.484 |
| T−22 | 0.06 | 4.16 | 198.100 | 1.85 | 4.90 | 96.947 |
| T−21 | 0.02 | 4.29 | 199.300 | 1.82 | 4.70 | 97.115 |
| T−20 | -0.10 | 4.49 | 199.400 | 1.70 | 4.80 | 97.153 |
| T−19 | -0.01 | 4.59 | 199.700 | 1.69 | 4.70 | 97.382 |
| T−18 | 0.10 | 4.79 | 200.700 | 1.69 | 4.70 | 97.658 |
| T−17 | 0.14 | 4.94 | 201.300 | 1.64 | 4.60 | 97.671 |
| T−16 | -0.02 | 4.99 | 201.800 | 1.67 | 4.60 | 97.968 |
| T−15 | -0.03 | 5.24 | 202.900 | 1.67 | 4.70 | 97.902 |
| T−14 | -0.03 | 5.25 | 203.800 | 1.71 | 4.70 | 98.332 |
| T−13 | -0.05 | 5.25 | 202.800 | 1.71 | 4.50 | 98.185 |
| T−12 | -0.07 | 5.25 | 201.900 | 1.69 | 4.40 | 98.092 |
| T−11 | -0.15 | 5.25 | 202.000 | 1.60 | 4.50 | 98.055 |
| T−10 | -0.11 | 5.24 | 203.100 | 1.66 | 4.40 | 99.035 |
| T−9 | -0.12 | 5.25 | 203.437 | 1.58 | 4.60 | 98.681 |
| T−8 | -0.13 | 5.26 | 204.226 | 1.56 | 4.50 | 99.602 |
| T−7 | -0.01 | 5.26 | 205.288 | 1.71 | 4.40 | 99.787 |
| T−6 | 0.03 | 5.25 | 205.904 | 1.70 | 4.50 | 100.456 |
| T−5 | -0.02 | 5.25 | 206.755 | 1.64 | 4.40 | 100.549 |
| T−4 | 0.12 | 5.25 | 207.234 | 1.60 | 4.60 | 100.602 |
| T−3 | 0.19 | 5.26 | 207.603 | 1.65 | 4.70 | 100.473 |
| T−2 | 0.36 | 5.02 | 207.667 | 1.98 | 4.60 | 100.677 |
| T−1 | 0.51 | 4.94 | 208.547 | 2.07 | 4.70 | 100.909 |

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.00 | 5.54 | 163.200 | 1.69 | 4.50 | 83.437 |
| T−23 | 0.07 | 5.55 | 163.400 | 1.80 | 4.50 | 85.149 |
| T−22 | 0.14 | 5.51 | 163.500 | 2.28 | 4.60 | 85.109 |
| T−21 | 0.44 | 5.07 | 163.900 | 2.65 | 4.50 | 85.696 |
| T−20 | 0.29 | 4.83 | 164.100 | 2.51 | 4.40 | 85.611 |
| T−19 | 0.14 | 4.68 | 164.400 | 2.58 | 4.40 | 85.966 |
| T−18 | 0.11 | 4.63 | 164.700 | 2.57 | 4.30 | 86.311 |
| T−17 | 0.12 | 4.76 | 164.700 | 2.39 | 4.40 | 86.809 |
| T−16 | 0.18 | 4.81 | 164.800 | 2.30 | 4.20 | 87.004 |
| T−15 | 0.21 | 4.74 | 165.900 | 2.30 | 4.30 | 87.176 |
| T−14 | 0.29 | 4.74 | 166.000 | 2.18 | 4.20 | 87.709 |
| T−13 | 0.28 | 4.76 | 166.000 | 2.12 | 4.30 | 87.641 |
| T−12 | 0.24 | 4.99 | 166.700 | 2.16 | 4.30 | 88.149 |
| T−11 | 0.26 | 5.07 | 167.100 | 2.21 | 4.20 | 88.512 |
| T−10 | 0.25 | 5.22 | 167.800 | 2.28 | 4.20 | 88.190 |
| T−9 | 0.25 | 5.20 | 168.100 | 2.27 | 4.10 | 89.330 |
| T−8 | 0.17 | 5.42 | 168.400 | 2.12 | 4.10 | 89.784 |
| T−7 | 0.17 | 5.30 | 168.800 | 1.91 | 4.00 | 90.487 |
| T−6 | 0.22 | 5.45 | 169.300 | 1.67 | 4.00 | 90.382 |
| T−5 | -0.09 | 5.73 | 170.000 | 1.77 | 4.10 | 90.702 |
| T−4 | -0.27 | 5.85 | 171.000 | 2.11 | 4.00 | 91.063 |
| T−3 | -0.41 | 6.02 | 170.900 | 2.41 | 3.80 | 91.636 |
| T−2 | -0.37 | 6.27 | 171.200 | 2.46 | 4.00 | 91.892 |
| T−1 | -0.38 | 6.53 | 172.200 | 2.38 | 4.00 | 91.948 |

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #9 — 2/6 hào ở vùng nguy hiểm; 3 hào động (sát ngưỡng); 6 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.41% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +1.10 điểm % → ⚋ an toàn (hào động). [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.44% → ⚋ an toàn (hào động). [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.40 điểm % → ⚊ NGUY HIỂM (hào động). [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.00 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +0.99% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #9 — 2/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 2 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.02% → ⚊ NGUY HIỂM (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -0.03 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +1.43% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.61 điểm % → ⚊ NGUY HIỂM. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.13 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +4.87% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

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

## Tình huống C03

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.09 | 7.09 | 117.500 | 1.95 | 5.60 | 60.297 |
| T−23 | 0.90 | 7.51 | 118.000 | 2.08 | 5.40 | 60.457 |
| T−22 | 0.78 | 7.75 | 118.500 | 2.05 | 5.40 | 60.464 |
| T−21 | 0.63 | 8.01 | 119.000 | 1.95 | 5.60 | 60.764 |
| T−20 | 0.51 | 8.19 | 119.500 | 1.92 | 5.40 | 60.588 |
| T−19 | 0.44 | 8.30 | 119.900 | 1.61 | 5.40 | 60.863 |
| T−18 | 0.30 | 8.35 | 120.300 | 1.52 | 5.30 | 61.006 |
| T−17 | 0.02 | 8.76 | 120.700 | 1.54 | 5.30 | 61.259 |
| T−16 | -0.08 | 9.12 | 121.200 | 1.56 | 5.40 | 61.433 |
| T−15 | -0.20 | 9.36 | 121.600 | 1.44 | 5.20 | 61.171 |
| T−14 | -0.32 | 9.85 | 122.200 | 1.31 | 5.00 | 61.330 |
| T−13 | -0.28 | 9.84 | 123.100 | 1.43 | 5.20 | 61.330 |
| T−12 | -0.16 | 9.81 | 123.700 | 1.60 | 5.20 | 60.971 |
| T−11 | -0.13 | 9.53 | 124.100 | 1.75 | 5.30 | 60.957 |
| T−10 | 0.20 | 9.24 | 124.500 | 1.85 | 5.20 | 60.363 |
| T−9 | -0.03 | 8.99 | 124.500 | 1.77 | 5.20 | 60.952 |
| T−8 | -0.09 | 9.02 | 124.800 | 1.72 | 5.30 | 60.779 |
| T−7 | 0.03 | 8.84 | 125.400 | 1.80 | 5.30 | 60.711 |
| T−6 | 0.08 | 8.55 | 125.900 | 1.94 | 5.40 | 60.909 |
| T−5 | 0.06 | 8.45 | 126.300 | 1.98 | 5.40 | 61.229 |
| T−4 | 0.12 | 8.23 | 127.500 | 1.73 | 5.40 | 60.902 |
| T−3 | 0.10 | 8.24 | 128.000 | 1.67 | 5.30 | 61.462 |
| T−2 | -0.04 | 8.28 | 128.600 | 1.62 | 5.20 | 61.768 |
| T−1 | 0.06 | 8.26 | 128.900 | 1.51 | 5.40 | 61.612 |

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #7 — 3/6 hào ở vùng nguy hiểm; 2 hào động (sát ngưỡng); 6 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.10% → ⚊ NGUY HIỂM (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +1.98 điểm % → ⚊ NGUY HIỂM. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +4.10% → ⚊ NGUY HIỂM (hào động). [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.15 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.00 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +2.20% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.50 | 1.01 | 183.700 | 2.64 | 6.20 | 89.998 |
| T−23 | 2.58 | 1.03 | 184.500 | 2.56 | 6.10 | 89.804 |
| T−22 | 2.57 | 1.01 | 185.100 | 2.52 | 6.10 | 90.409 |
| T−21 | 2.54 | 1.01 | 184.900 | 2.44 | 6.00 | 90.549 |
| T−20 | 2.37 | 1.00 | 185.000 | 2.36 | 5.80 | 91.161 |
| T−19 | 2.36 | 0.98 | 185.500 | 2.33 | 5.70 | 91.166 |
| T−18 | 2.39 | 1.00 | 186.300 | 2.29 | 5.70 | 91.327 |
| T−17 | 2.34 | 1.01 | 186.700 | 2.19 | 5.60 | 91.895 |
| T−16 | 2.25 | 1.00 | 187.100 | 2.28 | 5.80 | 91.567 |
| T−15 | 2.28 | 1.00 | 187.400 | 2.11 | 5.60 | 91.906 |
| T−14 | 2.18 | 1.00 | 188.200 | 2.03 | 5.60 | 92.585 |
| T−13 | 1.97 | 1.03 | 188.900 | 2.05 | 5.60 | 91.879 |
| T−12 | 1.86 | 1.26 | 189.100 | 2.12 | 5.50 | 92.565 |
| T−11 | 1.77 | 1.43 | 189.200 | 2.18 | 5.40 | 92.635 |
| T−10 | 1.60 | 1.61 | 189.800 | 2.14 | 5.40 | 92.768 |
| T−9 | 1.51 | 1.76 | 190.800 | 2.11 | 5.50 | 93.590 |
| T−8 | 1.34 | 1.93 | 191.700 | 2.01 | 5.40 | 93.802 |
| T−7 | 1.22 | 2.16 | 191.700 | 1.92 | 5.40 | 94.522 |
| T−6 | 1.00 | 2.28 | 191.600 | 1.80 | 5.30 | 94.853 |
| T−5 | 0.78 | 2.50 | 192.400 | 1.65 | 5.40 | 95.546 |
| T−4 | 0.77 | 2.63 | 193.100 | 1.56 | 5.20 | 95.436 |
| T−3 | 0.69 | 2.79 | 193.700 | 1.71 | 5.20 | 95.619 |
| T−2 | 0.50 | 3.00 | 193.600 | 1.87 | 5.10 | 95.703 |
| T−1 | 0.36 | 3.04 | 193.700 | 1.86 | 5.00 | 96.113 |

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #1 — 1/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 2 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.15% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.02 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.32% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.07 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.13 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +2.63% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.78 | 0.17 | 221.187 | 2.70 | 9.10 | 92.409 |
| T−23 | 2.80 | 0.16 | 221.898 | 2.57 | 9.00 | 92.033 |
| T−22 | 2.72 | 0.14 | 223.046 | 2.62 | 9.00 | 93.011 |
| T−21 | 2.72 | 0.10 | 224.093 | 2.56 | 9.10 | 92.699 |
| T−20 | 2.61 | 0.09 | 224.806 | 2.61 | 9.00 | 92.816 |
| T−19 | 2.59 | 0.09 | 224.806 | 2.75 | 9.10 | 93.097 |
| T−18 | 2.60 | 0.07 | 225.395 | 2.76 | 9.00 | 93.573 |
| T−17 | 2.07 | 0.10 | 226.106 | 3.06 | 9.00 | 94.197 |
| T−16 | 1.76 | 0.08 | 226.597 | 3.29 | 9.00 | 94.121 |
| T−15 | 1.87 | 0.07 | 226.750 | 3.22 | 8.80 | 94.775 |
| T−14 | 1.76 | 0.08 | 227.169 | 3.13 | 8.60 | 94.763 |
| T−13 | 1.72 | 0.07 | 227.223 | 3.27 | 8.50 | 95.276 |
| T−12 | 1.73 | 0.08 | 227.842 | 3.26 | 8.30 | 95.830 |
| T−11 | 1.69 | 0.10 | 228.329 | 3.17 | 8.30 | 96.129 |
| T−10 | 1.83 | 0.13 | 228.807 | 3.06 | 8.20 | 95.645 |
| T−9 | 1.76 | 0.14 | 229.187 | 3.14 | 8.20 | 96.321 |
| T−8 | 1.52 | 0.16 | 228.713 | 3.27 | 8.20 | 96.532 |
| T−7 | 1.33 | 0.16 | 228.524 | 3.40 | 8.20 | 96.521 |
| T−6 | 1.28 | 0.16 | 228.590 | 3.34 | 8.20 | 96.729 |
| T−5 | 1.41 | 0.13 | 229.918 | 3.23 | 8.10 | 96.329 |
| T−4 | 1.47 | 0.14 | 231.015 | 3.12 | 7.80 | 96.271 |
| T−3 | 1.47 | 0.16 | 231.638 | 2.83 | 7.80 | 96.596 |
| T−2 | 1.39 | 0.16 | 231.249 | 2.86 | 7.70 | 96.944 |
| T−1 | 1.46 | 0.16 | 231.221 | 2.91 | 7.90 | 97.170 |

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

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 45%.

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

## Tình huống C13

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 89%.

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

## Tình huống C40

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 99%.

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

## Tình huống C18

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 2.13 | 1.34 | 181.500 | 3.57 | 5.90 | 89.966 |
| T−23 | 2.20 | 1.24 | 181.800 | 3.42 | 6.00 | 89.421 |
| T−22 | 2.31 | 1.24 | 182.600 | 3.30 | 5.80 | 90.169 |
| T−21 | 2.27 | 1.26 | 183.600 | 3.16 | 5.90 | 90.263 |
| T−20 | 2.23 | 1.25 | 183.900 | 3.14 | 5.90 | 90.026 |
| T−19 | 2.34 | 1.26 | 183.200 | 2.89 | 6.00 | 89.489 |
| T−18 | 2.15 | 1.26 | 182.900 | 2.81 | 6.10 | 89.448 |
| T−17 | 2.11 | 1.22 | 183.100 | 2.86 | 6.30 | 89.543 |
| T−16 | 2.50 | 1.01 | 183.700 | 2.64 | 6.20 | 89.998 |
| T−15 | 2.58 | 1.03 | 184.500 | 2.56 | 6.10 | 89.804 |
| T−14 | 2.57 | 1.01 | 185.100 | 2.52 | 6.10 | 90.409 |
| T−13 | 2.54 | 1.01 | 184.900 | 2.44 | 6.00 | 90.549 |
| T−12 | 2.37 | 1.00 | 185.000 | 2.36 | 5.80 | 91.161 |
| T−11 | 2.36 | 0.98 | 185.500 | 2.33 | 5.70 | 91.166 |
| T−10 | 2.39 | 1.00 | 186.300 | 2.29 | 5.70 | 91.327 |
| T−9 | 2.34 | 1.01 | 186.700 | 2.19 | 5.60 | 91.895 |
| T−8 | 2.25 | 1.00 | 187.100 | 2.28 | 5.80 | 91.567 |
| T−7 | 2.28 | 1.00 | 187.400 | 2.11 | 5.60 | 91.906 |
| T−6 | 2.18 | 1.00 | 188.200 | 2.03 | 5.60 | 92.585 |
| T−5 | 1.97 | 1.03 | 188.900 | 2.05 | 5.60 | 91.879 |
| T−4 | 1.86 | 1.26 | 189.100 | 2.12 | 5.50 | 92.565 |
| T−3 | 1.77 | 1.43 | 189.200 | 2.18 | 5.40 | 92.635 |
| T−2 | 1.60 | 1.61 | 189.800 | 2.14 | 5.40 | 92.768 |
| T−1 | 1.51 | 1.76 | 190.800 | 2.11 | 5.50 | 93.590 |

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #2 — 1/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 1 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.69% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +1.79 điểm % → ⚊ NGUY HIỂM (hào động). [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.36% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.40 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.03 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +4.04% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #5 — 2/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 7 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): -0.32% → ⚊ NGUY HIỂM. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -1.57 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +5.24% → ⚊ NGUY HIỂM. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.10 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.17 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +0.71% → ⚋ an toàn (hào động). [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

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

## Tình huống C17

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 5 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +1.73% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -0.48 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +3.03% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.39 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.17 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +2.05% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 13%.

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

## Tình huống C16

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 1%.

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

## Tình huống C34

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 23%.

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

## Tình huống C32

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 1%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 1 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.82% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.66 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +1.64% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.16 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.03 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +1.56% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.12 | 4.76 | 164.700 | 2.39 | 4.40 | 86.809 |
| T−23 | 0.18 | 4.81 | 164.800 | 2.30 | 4.20 | 87.004 |
| T−22 | 0.21 | 4.74 | 165.900 | 2.30 | 4.30 | 87.176 |
| T−21 | 0.29 | 4.74 | 166.000 | 2.18 | 4.20 | 87.709 |
| T−20 | 0.28 | 4.76 | 166.000 | 2.12 | 4.30 | 87.641 |
| T−19 | 0.24 | 4.99 | 166.700 | 2.16 | 4.30 | 88.149 |
| T−18 | 0.26 | 5.07 | 167.100 | 2.21 | 4.20 | 88.512 |
| T−17 | 0.25 | 5.22 | 167.800 | 2.28 | 4.20 | 88.190 |
| T−16 | 0.25 | 5.20 | 168.100 | 2.27 | 4.10 | 89.330 |
| T−15 | 0.17 | 5.42 | 168.400 | 2.12 | 4.10 | 89.784 |
| T−14 | 0.17 | 5.30 | 168.800 | 1.91 | 4.00 | 90.487 |
| T−13 | 0.22 | 5.45 | 169.300 | 1.67 | 4.00 | 90.382 |
| T−12 | -0.09 | 5.73 | 170.000 | 1.77 | 4.10 | 90.702 |
| T−11 | -0.27 | 5.85 | 171.000 | 2.11 | 4.00 | 91.063 |
| T−10 | -0.41 | 6.02 | 170.900 | 2.41 | 3.80 | 91.636 |
| T−9 | -0.37 | 6.27 | 171.200 | 2.46 | 4.00 | 91.892 |
| T−8 | -0.38 | 6.53 | 172.200 | 2.38 | 4.00 | 91.948 |
| T−7 | -0.29 | 6.54 | 172.700 | 2.30 | 4.00 | 91.797 |
| T−6 | -0.40 | 6.50 | 172.700 | 2.43 | 4.10 | 91.561 |
| T−5 | -0.28 | 6.52 | 173.600 | 2.55 | 3.90 | 92.012 |
| T−4 | -0.17 | 6.51 | 173.900 | 2.60 | 3.90 | 91.686 |
| T−3 | -0.16 | 6.51 | 174.200 | 2.56 | 3.90 | 91.714 |
| T−2 | -0.11 | 6.40 | 174.600 | 2.78 | 3.90 | 91.383 |
| T−1 | 0.40 | 5.98 | 175.600 | 2.77 | 4.20 | 90.918 |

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.78 | 2.50 | 192.400 | 1.65 | 5.40 | 95.546 |
| T−23 | 0.77 | 2.63 | 193.100 | 1.56 | 5.20 | 95.436 |
| T−22 | 0.69 | 2.79 | 193.700 | 1.71 | 5.20 | 95.619 |
| T−21 | 0.50 | 3.00 | 193.600 | 1.87 | 5.10 | 95.703 |
| T−20 | 0.36 | 3.04 | 193.700 | 1.86 | 5.00 | 96.113 |
| T−19 | 0.31 | 3.26 | 194.900 | 1.77 | 5.00 | 95.798 |
| T−18 | 0.22 | 3.50 | 196.100 | 1.70 | 4.90 | 96.107 |
| T−17 | 0.25 | 3.62 | 198.800 | 1.83 | 5.00 | 94.260 |
| T−16 | 0.19 | 3.78 | 199.100 | 1.84 | 5.00 | 95.411 |
| T−15 | 0.12 | 4.00 | 198.100 | 1.85 | 5.00 | 96.484 |
| T−14 | 0.06 | 4.16 | 198.100 | 1.85 | 4.90 | 96.947 |
| T−13 | 0.02 | 4.29 | 199.300 | 1.82 | 4.70 | 97.115 |
| T−12 | -0.10 | 4.49 | 199.400 | 1.70 | 4.80 | 97.153 |
| T−11 | -0.01 | 4.59 | 199.700 | 1.69 | 4.70 | 97.382 |
| T−10 | 0.10 | 4.79 | 200.700 | 1.69 | 4.70 | 97.658 |
| T−9 | 0.14 | 4.94 | 201.300 | 1.64 | 4.60 | 97.671 |
| T−8 | -0.02 | 4.99 | 201.800 | 1.67 | 4.60 | 97.968 |
| T−7 | -0.03 | 5.24 | 202.900 | 1.67 | 4.70 | 97.902 |
| T−6 | -0.03 | 5.25 | 203.800 | 1.71 | 4.70 | 98.332 |
| T−5 | -0.05 | 5.25 | 202.800 | 1.71 | 4.50 | 98.185 |
| T−4 | -0.07 | 5.25 | 201.900 | 1.69 | 4.40 | 98.092 |
| T−3 | -0.15 | 5.25 | 202.000 | 1.60 | 4.50 | 98.055 |
| T−2 | -0.11 | 5.24 | 203.100 | 1.66 | 4.40 | 99.035 |
| T−1 | -0.12 | 5.25 | 203.437 | 1.58 | 4.60 | 98.681 |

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 2 hào động (sát ngưỡng); 4 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.16% → ⚋ an toàn (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.69 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +1.80% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.13 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.07 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +0.03% → ⚋ an toàn (hào động). [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 1.61 | 5.21 | 137.200 | 1.96 | 7.00 | 61.456 |
| T−23 | 1.86 | 4.81 | 137.800 | 2.03 | 7.00 | 61.363 |
| T−22 | 2.06 | 4.43 | 138.200 | 2.17 | 7.30 | 61.055 |
| T−21 | 2.07 | 4.03 | 138.300 | 2.10 | 7.30 | 60.730 |
| T−20 | 2.13 | 4.06 | 138.600 | 1.89 | 7.40 | 61.165 |
| T−19 | 1.86 | 3.98 | 139.100 | 1.71 | 7.40 | 61.703 |
| T−18 | 2.14 | 3.73 | 139.400 | 1.73 | 7.40 | 62.180 |
| T−17 | 2.17 | 3.82 | 139.700 | 1.74 | 7.60 | 62.394 |
| T−16 | 2.21 | 3.76 | 140.100 | 1.79 | 7.80 | 62.422 |
| T−15 | 2.49 | 3.25 | 140.500 | 2.00 | 7.70 | 62.998 |
| T−14 | 2.39 | 3.30 | 140.800 | 2.06 | 7.60 | 62.646 |
| T−13 | 2.52 | 3.22 | 141.100 | 2.20 | 7.60 | 62.868 |
| T−12 | 2.51 | 3.10 | 141.700 | 2.25 | 7.30 | 63.303 |
| T−11 | 2.29 | 3.09 | 142.100 | 2.09 | 7.40 | 63.538 |
| T−10 | 2.10 | 2.92 | 142.300 | 2.04 | 7.40 | 63.631 |
| T−9 | 2.21 | 3.02 | 142.800 | 2.07 | 7.30 | 63.872 |
| T−8 | 2.16 | 3.03 | 143.100 | 2.13 | 7.10 | 64.171 |
| T−7 | 2.03 | 3.07 | 143.300 | 2.17 | 7.00 | 64.125 |
| T−6 | 2.13 | 2.96 | 143.800 | 2.17 | 7.10 | 64.291 |
| T−5 | 2.06 | 3.00 | 144.200 | 2.17 | 7.10 | 64.050 |
| T−4 | 1.80 | 3.04 | 144.300 | 2.11 | 7.00 | 64.185 |
| T−3 | 1.73 | 3.06 | 144.500 | 2.12 | 6.90 | 64.347 |
| T−2 | 1.68 | 3.03 | 144.800 | 1.92 | 6.80 | 64.269 |
| T−1 | 1.51 | 3.09 | 145.000 | 1.98 | 6.70 | 64.622 |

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

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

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

## Tình huống C29

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 0%.

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #0 — 0/6 hào ở vùng nguy hiểm; 0 hào động (sát ngưỡng); 2 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +1.28% → ⚋ an toàn. [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +0.09 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +1.42% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: +0.08 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.00 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +3.37% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 33%.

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

## Tình huống C04

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Mô hình dự báo (đường cong lợi suất):** xác suất suy thoái trong 12 tháng tới = 30%.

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

## Tình huống C39

Bạn là chuyên viên phân tích kinh tế vĩ mô Mỹ. Ngày tháng thật đã bị che; "T−1" là tháng có số liệu gần nhất. Chỉ dùng thông tin dưới đây, không đoán thời kỳ lịch sử.

**Số liệu thô 24 tháng gần nhất:**
| Tháng | Chênh lệch 10Y−2Y (%) | Lãi suất Fed (%) | Chỉ số giá CPI | Chênh lệch BAA−10Y (%) | Thất nghiệp (%) | Chỉ số sản xuất CN |
|---|---|---|---|---|---|---|
| T−24 | 0.28 | 0.77 | 291.298 | 2.22 | 3.60 | 100.350 |
| T−23 | 0.15 | 1.21 | 294.957 | 2.13 | 3.60 | 100.059 |
| T−22 | -0.14 | 1.68 | 294.913 | 2.31 | 3.50 | 100.288 |
| T−21 | -0.35 | 2.33 | 295.097 | 2.25 | 3.60 | 100.108 |
| T−20 | -0.34 | 2.56 | 296.349 | 2.17 | 3.50 | 100.223 |
| T−19 | -0.39 | 3.08 | 298.007 | 2.28 | 3.60 | 100.236 |
| T−18 | -0.61 | 3.78 | 298.786 | 2.18 | 3.60 | 99.964 |
| T−17 | -0.67 | 4.10 | 298.832 | 1.97 | 3.50 | 98.642 |
| T−16 | -0.68 | 4.33 | 300.420 | 1.97 | 3.50 | 99.614 |
| T−15 | -0.79 | 4.57 | 301.450 | 1.84 | 3.60 | 99.469 |
| T−14 | -0.64 | 4.65 | 301.821 | 2.05 | 3.50 | 99.997 |
| T−13 | -0.56 | 4.83 | 302.845 | 2.07 | 3.40 | 100.247 |
| T−12 | -0.56 | 5.06 | 303.334 | 2.20 | 3.60 | 99.858 |
| T−11 | -0.89 | 5.08 | 304.014 | 2.00 | 3.60 | 99.102 |
| T−10 | -0.93 | 5.12 | 304.609 | 1.84 | 3.50 | 100.056 |
| T−9 | -0.73 | 5.33 | 306.082 | 1.85 | 3.70 | 100.026 |
| T−8 | -0.64 | 5.33 | 307.276 | 1.78 | 3.70 | 100.285 |
| T−7 | -0.27 | 5.33 | 307.696 | 1.83 | 3.90 | 99.891 |
| T−6 | -0.38 | 5.33 | 308.148 | 1.79 | 3.70 | 100.503 |
| T−5 | -0.44 | 5.33 | 308.741 | 1.62 | 3.80 | 100.223 |
| T−4 | -0.26 | 5.33 | 309.698 | 1.62 | 3.70 | 99.139 |
| T−3 | -0.34 | 5.33 | 310.967 | 1.56 | 3.90 | 99.959 |
| T−2 | -0.38 | 5.33 | 312.345 | 1.54 | 3.90 | 100.300 |
| T−1 | -0.33 | 5.33 | 313.023 | 1.46 | 3.90 | 100.067 |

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #32 — 1/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 4 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.05% → ⚋ an toàn (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: -0.72 điểm % → ⚋ an toàn. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.32% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.37 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): +0.03 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: -2.31% → ⚊ NGUY HIỂM. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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

**Bản tóm tắt trạng thái 6 hào (lớp diễn giải V3):**
Quẻ #2 — 1/6 hào ở vùng nguy hiểm; 1 hào động (sát ngưỡng); 1 lần đổi hào trong 12 tháng qua.

- Hào 1 · Đường cong (min 18 tháng): +0.22% → ⚋ an toàn (hào động). [mức thấp nhất 18 tháng của chênh lệch 10Y−2Y; nguy hiểm khi < 0]
- Hào 2 · Thắt chặt Fed 12 tháng: +2.67 điểm % → ⚊ NGUY HIỂM. [thay đổi lãi suất Fed trong 12 tháng; nguy hiểm khi > +1.5]
- Hào 3 · Lạm phát CPI YoY: +2.86% → ⚋ an toàn. [lạm phát CPI so với cùng kỳ; nguy hiểm khi > 4]
- Hào 4 · Tín dụng BAA Δ6 tháng: -0.12 điểm % → ⚋ an toàn. [thay đổi chênh lệch BAA trong 6 tháng; nguy hiểm khi > +0.3]
- Hào 5 · Thất nghiệp (Sahm): -0.07 điểm % → ⚋ an toàn. [chỉ số Sahm thất nghiệp; nguy hiểm khi ≥ 0.5]
- Hào 6 · Sản xuất CN YoY: +6.59% → ⚋ an toàn. [sản xuất công nghiệp so với cùng kỳ; nguy hiểm khi < 0]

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
