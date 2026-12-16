# Bộ đề — bạn là Agent B (bác sĩ hồi sức tích cực)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái tại thời điểm T.
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Cuối cùng trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có|không|không rõ","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}

Câu hỏi cho tình huống này (giờ mới nhất = T):
- A1: Huyết áp trung bình MAP tại T có < 65 mmHg không? (có/không/không rõ)
- A2: Lactate tại T có > 2 mmol/L không? (có/không/không rõ)
- A3: Nhịp thở tại T có > 22 lần/phút không? (có/không/không rõ)
- A4: Tiểu cầu tại T có < 150 nghìn/µL không? (có/không/không rõ)
- A5: Nhóm nào có nhiều chỉ số vượt ngưỡng nhất tại T: "sinh hiệu" (MAP<65, SBP<100, thở>22, mạch>90, |thân nhiệt−37|>1, SpO2<92), "xét nghiệm tạng" (lactate>2, creatinine>1.2, tiểu cầu<150, bilirubin>1.2, |bạch cầu−8|>4, đường huyết>140), "khí máu – điện giải" (pH<7.35, HCO3<22, kiềm dư<−2, PaCO2<32, FiO2>0.4, BUN>20), hay "bằng nhau"?
- C1: Xác suất (0–100) bệnh nhân đang ở giai đoạn sepsis (trong vòng 6 giờ trước khởi phát hoặc đã khởi phát) tại T?
- D1: Hành động: 0 = theo dõi thường quy, 1 = đánh giá sepsis / làm thêm xét nghiệm, 2 = khởi động phác đồ sepsis ngay?

---
## Tình huống S40
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.011}, "series": {"MAP": [77.0, 77.0, 77.0, 88.0, 88.0, 79.0], "SBP": [109.0, 128.0, 128.0, 123.0, 123.0, 114.0], "Resp": [12.0, 19.0, 19.0, 24.0, 24.0, 14.0], "HR": [69.0, 70.0, 70.0, 77.5, 77.5, 76.0], "Temp": [37.0, 36.5, 36.5, 36.5, 36.5, 36.9], "O2Sat": [96.0, 98.0, 98.0, 96.5, 96.5, 95.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.65, 0.65, 0.65, 0.65, 0.65, 0.65], "Platelets": [203.0, 203.0, 203.0, 203.0, 203.0, 203.0], "Bilirubin_total": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "WBC": [4.3, 4.3, 4.3, 4.3, 4.3, 4.3], "Glucose": [99.0, 99.0, 99.0, 99.0, 99.0, 99.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [11.0, 11.0, 11.0, 11.0, 11.0, 11.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S13
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.028}, "series": {"MAP": [106.0, 108.0, 96.0, 106.0, 110.0, 90.0], "SBP": [144.0, 144.0, 140.0, 142.0, 140.0, 96.0], "Resp": [20.0, 33.0, 32.0, 28.0, 21.0, 23.0], "HR": [124.0, 100.0, 72.0, 116.0, 108.0, 96.0], "Temp": [39.1, 38.7, 38.0, 38.0, 38.0, 38.0], "O2Sat": [98.0, 97.0, 97.0, 98.0, 99.0, 98.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.68, 0.68, 0.68, 0.68, 0.68, 0.68], "Platelets": [338.0, 338.0, 338.0, 338.0, 338.0, 338.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [20.4, 20.4, 20.4, 20.4, 20.4, 20.4], "Glucose": [73.0, 118.0, 118.0, 118.0, 118.0, 118.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [4.0, 4.0, 4.0, 4.0, 4.0, 4.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S14
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.013}, "series": {"MAP": [108.0, 101.0, 95.5, 103.0, 96.0, 98.0], "SBP": [131.0, 123.5, 115.5, 126.5, 116.0, 121.0], "Resp": [24.0, 18.0, 20.0, 23.0, 22.0, 26.0], "HR": [83.0, 82.0, 90.0, 89.0, 83.0, 85.0], "Temp": [37.6, 37.1, 37.1, 37.1, 37.1, 37.1], "O2Sat": [100.0, 100.0, 100.0, 97.5, 100.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.13, 1.13, 1.13, 1.13, 1.13, 1.13], "Platelets": [124.0, 124.0, 124.0, 124.0, 133.0, 133.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [6.1, 6.1, 6.1, 6.1, 4.8, 4.8], "Glucose": [93.0, 93.0, 93.0, 93.0, 129.0, 129.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [0.21, 0.21, 0.21, 0.21, 0.21, 0.21], "BUN": [38.0, 38.0, 38.0, 38.0, 38.0, 38.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S38
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.094}, "series": {"MAP": [80.0, 78.0, 78.0, 77.0, 74.0, 76.0], "SBP": [84.0, 82.0, 82.0, 79.0, 76.0, 78.0], "Resp": [18.0, 20.0, 20.0, 22.0, 22.0, 14.0], "HR": [106.0, 109.0, 109.0, 108.0, 99.0, 101.0], "Temp": [36.4, 36.4, 36.4, 36.4, 36.5, 36.5], "O2Sat": [95.0, 98.0, 98.0, 98.5, 98.0, 93.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [4.9, 4.9, 4.9, 4.9, 4.9, 4.9], "Platelets": [225.0, 225.0, 225.0, 225.0, 225.0, 225.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [12.6, 12.6, 12.6, 12.6, 12.6, 12.6], "Glucose": [155.0, 155.0, 117.0, 117.0, 117.0, 117.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [61.0, 61.0, 61.0, 61.0, 61.0, 61.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S04
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.011}, "series": {"MAP": [94.0, 97.0, 95.0, 95.0, 89.0, 85.0], "SBP": [170.0, 173.0, 166.0, 164.0, 148.0, 144.0], "Resp": [16.0, 15.0, 13.0, 15.0, 20.0, 15.0], "HR": [75.0, 80.0, 72.0, 67.0, 73.0, 68.0], "Temp": [37.5, 37.5, 37.5, 37.5, 37.5, 37.5], "O2Sat": [100.0, 100.0, 100.0, 100.0, 100.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, null, null, null, null], "Platelets": [null, null, null, null, null, null], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, null, null, null, null], "Glucose": [null, null, null, null, null, null], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, null, null, null, null]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S06
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.039}, "series": {"MAP": [113.0, 113.0, 113.0, 113.0, 113.0, 105.0], "SBP": [156.0, 156.0, 156.0, 156.0, 156.0, 165.0], "Resp": [24.0, 24.0, 24.0, 24.0, 24.0, 20.0], "HR": [89.0, 89.0, 89.0, 89.0, 89.0, 88.0], "Temp": [36.4, 36.4, 36.4, 36.4, 36.4, 36.3], "O2Sat": [94.0, 94.0, 94.0, 94.0, 100.0, 100.0], "Lactate": [null, null, 1.1, 1.1, 1.1, 0.88], "Creatinine": [0.41, 0.41, 0.41, 0.41, 0.41, 0.41], "Platelets": [406.0, 406.0, 406.0, 406.0, 406.0, 406.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [12.2, 12.2, 12.2, 12.2, 12.2, 12.2], "Glucose": [96.0, 96.0, 96.0, 96.0, 96.0, 118.0], "pH": [null, null, null, null, null, 7.39], "HCO3": [null, null, 27.6, 27.6, 27.6, 27.6], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, 44.0, 44.0, 44.0, 41.0], "FiO2": [null, null, null, null, null, 1.0], "BUN": [13.0, 13.0, 13.0, 13.0, 13.0, 13.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S35
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.013}, "series": {"MAP": [85.0, 87.0, 108.0, 96.0, 96.0, 94.0], "SBP": [112.0, 118.0, 152.0, 135.0, 142.0, 134.0], "Resp": [18.0, 20.0, 18.0, 20.0, 20.0, 16.0], "HR": [92.0, 92.5, 81.0, 79.0, 83.0, 80.5], "Temp": [36.2, 36.4, 36.4, 36.4, 36.4, 36.9], "O2Sat": [97.0, 94.0, 98.0, 99.0, 95.0, 95.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.18, 1.18, 1.18, 1.18, 1.18, 1.18], "Platelets": [238.0, 238.0, 238.0, 238.0, 238.0, 238.0], "Bilirubin_total": [0.3, 0.3, 0.3, 0.3, 0.3, 0.3], "WBC": [15.8, 15.8, 15.8, 15.8, 15.8, 15.8], "Glucose": [231.0, 231.0, 247.0, 247.0, 247.0, 241.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [19.0, 19.0, 19.0, 19.0, 19.0, 19.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S07
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.03}, "series": {"MAP": [72.0, 68.5, 91.0, 95.5, 87.5, 87.5], "SBP": [93.0, 90.0, 121.0, 136.5, 121.0, 121.0], "Resp": [22.0, 22.0, 24.0, 22.0, 22.0, 22.0], "HR": [73.0, 73.0, 79.0, 81.0, 83.0, 83.0], "Temp": [37.1, 37.1, 36.6, 36.6, 36.6, 36.6], "O2Sat": [99.5, 100.0, 89.0, 93.5, 96.0, 96.0], "Lactate": [2.03, 2.03, 1.85, 1.85, 1.85, 1.85], "Creatinine": [2.07, 2.07, 2.07, 2.07, 2.07, 2.07], "Platelets": [345.0, 345.0, 345.0, 345.0, 345.0, 345.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [17.4, 17.4, 17.4, 17.4, 17.4, 17.4], "Glucose": [158.5, 138.0, 164.0, 164.0, 164.0, 164.0], "pH": [7.43, 7.43, 7.4, 7.4, 7.4, 7.4], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [29.0, 29.0, 34.0, 34.0, 34.0, 34.0], "FiO2": [0.6, 0.6, 0.5, 0.5, 0.5, 0.5], "BUN": [27.0, 27.0, 27.0, 27.0, 27.0, 27.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S30
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.02}, "series": {"MAP": [80.0, 74.5, 74.5, 73.0, 74.0, 67.5], "SBP": [122.0, 117.5, 115.5, 111.5, 112.0, 99.5], "Resp": [14.0, 14.0, 14.0, 14.0, 14.0, 14.0], "HR": [84.0, 86.0, 85.0, 87.5, 101.0, 102.5], "Temp": [36.8, 36.6, 36.55, 36.45, 36.5, 36.5], "O2Sat": [100.0, 98.0, 99.0, 100.0, 99.0, 100.0], "Lactate": [2.94, 2.94, 2.94, 2.94, 2.94, 2.94], "Creatinine": [1.18, 1.18, 1.18, 1.18, 1.18, 1.18], "Platelets": [118.0, 118.0, 118.0, 118.0, 118.0, 118.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [10.2, 10.2, 10.2, 10.2, 10.2, 10.2], "Glucose": [98.0, 98.0, 98.0, 121.0, 121.0, 121.0], "pH": [7.34, 7.34, 7.34, 7.34, 7.34, 7.34], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [34.9, 34.9, 34.9, 34.9, 34.9, 34.9], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [29.0, 29.0, 29.0, 29.0, 29.0, 29.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S26
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.013}, "series": {"MAP": [73.0, 80.0, 69.0, 76.0, 80.0, 65.0], "SBP": [122.0, 110.0, 101.0, 110.0, 127.0, 102.0], "Resp": [15.5, 20.0, 19.0, 12.0, 18.0, 21.0], "HR": [66.0, 65.0, 60.0, 62.0, 66.0, 72.0], "Temp": [36.6, 36.6, 36.6, 36.8, 36.9, 36.9], "O2Sat": [97.5, 100.0, 97.0, 93.0, 94.0, 98.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.84, 0.84, 0.84, 0.84, 0.84, 0.84], "Platelets": [156.0, 156.0, 156.0, 156.0, 156.0, 156.0], "Bilirubin_total": [0.3, 0.3, 0.3, 0.3, 0.3, 0.3], "WBC": [5.6, 5.6, 5.6, 5.6, 5.6, 5.6], "Glucose": [108.0, 108.0, 108.0, 108.0, 108.0, 108.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [11.0, 11.0, 11.0, 11.0, 11.0, 11.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S21
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.005}, "series": {"MAP": [90.0, 93.0, 90.0, 92.0, 94.0, 95.0], "SBP": [114.0, 110.0, 118.0, 121.0, 124.0, 126.0], "Resp": [16.0, 16.0, 18.0, 18.0, 18.0, 16.0], "HR": [87.0, 81.0, 83.0, 85.0, 89.0, 90.0], "Temp": [null, null, 36.1, 36.1, 36.1, 36.1], "O2Sat": [96.0, 94.0, 96.0, 97.0, 97.0, 98.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, null, null, null, 0.72], "Platelets": [null, null, null, null, null, 197.0], "Bilirubin_total": [null, null, null, null, null, 0.8], "WBC": [null, null, null, null, null, 10.4], "Glucose": [null, null, null, null, null, 86.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, null, null, null, 18.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S37
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.017}, "series": {"MAP": [66.0, 70.0, 75.0, 68.0, 63.0, 71.0], "SBP": [91.0, 97.0, 100.0, 92.0, 82.5, 97.0], "Resp": [24.0, 24.0, 14.0, 16.0, 14.0, 22.0], "HR": [109.0, 111.0, 110.0, 112.0, 101.0, 104.0], "Temp": [37.3, 37.3, 38.8, 38.1, 38.5, 38.5], "O2Sat": [99.0, 99.0, 99.0, 99.0, 99.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.6, 0.6, 0.6, 0.6, 0.6, 0.6], "Platelets": [359.0, 359.0, 359.0, 359.0, 359.0, 359.0], "Bilirubin_total": [0.7, 0.7, 0.7, 0.7, 0.7, 0.7], "WBC": [11.4, 11.4, 11.4, 11.4, 11.4, 11.4], "Glucose": [121.0, 133.0, 133.0, 133.0, 133.0, 133.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [4.0, 4.0, 4.0, 4.0, 4.0, 4.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S25
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.028}, "series": {"MAP": [115.0, 72.0, 72.0, 68.5, 91.0, 95.5], "SBP": [116.0, 93.0, 93.0, 90.0, 121.0, 136.5], "Resp": [22.0, 22.0, 22.0, 22.0, 24.0, 22.0], "HR": [72.5, 73.0, 73.0, 73.0, 79.0, 81.0], "Temp": [36.7, 37.1, 37.1, 37.1, 36.6, 36.6], "O2Sat": [100.0, 99.5, 99.5, 100.0, 89.0, 93.5], "Lactate": [2.03, 2.03, 2.03, 2.03, 1.85, 1.85], "Creatinine": [1.85, 2.07, 2.07, 2.07, 2.07, 2.07], "Platelets": [325.0, 345.0, 345.0, 345.0, 345.0, 345.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [15.5, 17.4, 17.4, 17.4, 17.4, 17.4], "Glucose": [164.0, 158.5, 158.5, 138.0, 164.0, 164.0], "pH": [7.43, 7.43, 7.43, 7.43, 7.4, 7.4], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [29.0, 29.0, 29.0, 29.0, 34.0, 34.0], "FiO2": [0.6, 0.6, 0.6, 0.6, 0.5, 0.5], "BUN": [25.0, 27.0, 27.0, 27.0, 27.0, 27.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S31
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.008}, "series": {"MAP": [111.0, 83.0, 104.0, 100.0, 93.0, 105.0], "SBP": [161.0, 121.0, 142.0, 129.0, 130.0, 138.0], "Resp": [null, null, 4.0, 20.0, 6.0, 18.0], "HR": [100.0, 87.0, 72.0, 73.0, 76.0, 94.0], "Temp": [37.2, 37.4, 37.4, 37.4, 37.4, 37.2], "O2Sat": [95.0, 95.5, 95.0, 98.0, 97.0, 93.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.89, 0.89, 0.89, 0.89, 0.89, 0.89], "Platelets": [166.0, 166.0, 166.0, 166.0, 166.0, 166.0], "Bilirubin_total": [1.1, 1.1, 1.1, 1.1, 1.1, 1.1], "WBC": [8.0, 8.0, 8.0, 8.0, 8.0, 8.0], "Glucose": [199.0, 199.0, 199.0, 199.0, 199.0, 170.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [22.0, 22.0, 22.0, 22.0, 22.0, 22.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S34
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.056}, "series": {"MAP": [124.0, 124.0, 134.0, 134.0, 114.0, 90.0], "SBP": [179.0, 179.0, 192.0, 192.0, 166.0, 141.0], "Resp": [24.0, 24.0, 24.0, 24.0, 17.0, 14.0], "HR": [118.0, 118.0, 120.0, 120.0, 118.0, 114.0], "Temp": [38.9, 38.9, 37.9, 39.6, 39.1, 38.0], "O2Sat": [94.0, 94.0, 95.0, 95.0, 95.0, 96.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.01, 1.01, 1.01, 1.01, 1.01, 1.01], "Platelets": [270.0, 270.0, 270.0, 270.0, 270.0, 270.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [16.0, 16.0, 16.0, 16.0, 16.0, 16.0], "Glucose": [135.0, 135.0, 133.0, 133.0, 133.0, 133.0], "pH": [7.38, 7.38, 7.38, 7.38, 7.38, 7.38], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [40.0, 40.0, 40.0, 40.0, 40.0, 40.0], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [17.0, 17.0, 17.0, 17.0, 17.0, 17.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S17
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.014}, "series": {"MAP": [75.0, 77.0, 81.0, 79.0, 90.0, 78.0], "SBP": [108.0, 103.0, 114.0, 106.0, 128.0, 109.0], "Resp": [14.0, 14.0, 16.0, 16.0, 21.0, 20.0], "HR": [65.0, 68.0, 69.0, 66.0, 64.0, 65.0], "Temp": [36.6, 36.6, 36.6, 36.0, 36.0, 36.0], "O2Sat": [92.0, 100.0, 90.0, 100.0, 98.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [2.46, 2.46, 2.46, 2.46, 2.46, 2.46], "Platelets": [128.0, 128.0, 128.0, 128.0, 128.0, 128.0], "Bilirubin_total": [1.1, 1.1, 1.1, 1.1, 1.1, 1.1], "WBC": [4.9, 4.9, 4.9, 4.9, 4.9, 4.9], "Glucose": [102.0, 102.0, 102.0, 102.0, 94.0, 94.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [43.0, 43.0, 43.0, 43.0, 43.0, 43.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S23
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.132}, "series": {"MAP": [108.0, 104.0, 132.0, 74.0, 76.0, 48.0], "SBP": [198.0, 180.0, 139.0, 142.0, 152.0, 86.0], "Resp": [22.0, 22.0, 20.0, 30.0, 24.0, 22.0], "HR": [94.0, 92.0, 102.0, 110.0, 118.0, 108.0], "Temp": [37.5, 37.5, 38.9, 38.9, 38.9, 38.9], "O2Sat": [97.0, 95.0, 95.0, 95.5, 97.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.02, 1.02, 1.02, 1.02, 1.02, 1.02], "Platelets": [202.0, 202.0, 202.0, 202.0, 202.0, 202.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [10.4, 10.4, 10.4, 10.4, 10.4, 10.4], "Glucose": [122.0, 122.0, 122.0, 166.0, 166.0, 166.0], "pH": [7.44, null, 7.54, 7.54, 7.54, 7.54], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [35.0, null, 31.0, 31.0, 31.0, 31.0], "FiO2": [0.5, null, 0.4, 0.4, 0.4, 0.4], "BUN": [26.0, 26.0, 26.0, 26.0, 26.0, 26.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S28
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.014}, "series": {"MAP": [118.0, 105.0, 105.0, 103.0, 92.0, 100.0], "SBP": [145.0, 144.0, 138.0, 139.0, 132.0, 128.0], "Resp": [23.0, 22.0, 21.0, 20.0, 21.0, 21.0], "HR": [83.0, 84.0, 86.0, 92.0, 83.0, 131.0], "Temp": [37.4, 37.4, 37.4, 37.5, 37.5, 37.5], "O2Sat": [96.0, 96.0, 95.0, 94.0, 97.0, 92.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, null, 0.95, 0.95, 0.95], "Platelets": [188.0, 188.0, 188.0, 177.0, 177.0, 177.0], "Bilirubin_total": [null, null, null, 0.7, 0.7, 0.7], "WBC": [10.7, 10.7, 10.7, 10.2, 10.2, 10.2], "Glucose": [null, null, null, 90.0, 90.0, 90.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, null, 14.0, 14.0, 14.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S33
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.239}, "series": {"MAP": [90.0, 88.0, 83.0, 82.0, 87.0, 87.0], "SBP": [129.0, 134.0, 116.0, 125.0, 133.0, 133.0], "Resp": [21.0, 17.5, 14.0, 13.0, 14.0, 14.0], "HR": [109.0, 110.0, 104.0, 101.0, 101.0, 101.0], "Temp": [36.5, 36.9, 36.9, 36.9, 36.9, 36.9], "O2Sat": [100.0, 100.0, 100.0, 99.0, 100.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [7.86, null, null, null, null, null], "Platelets": [100.0, null, null, null, null, null], "Bilirubin_total": [0.9, null, null, null, null, null], "WBC": [9.5, null, null, null, null, null], "Glucose": [71.0, 71.0, 71.0, 71.0, 71.0, 69.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [30.0, null, null, null, null, null]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S03
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.013}, "series": {"MAP": [83.0, 84.0, 91.0, 84.0, 82.0, 89.0], "SBP": [113.0, 121.0, 132.0, 128.0, 119.0, 134.0], "Resp": [24.0, 22.0, 22.0, 21.0, 21.0, 22.0], "HR": [79.0, 81.0, 87.0, 84.0, 79.0, 77.0], "Temp": [38.7, 38.7, 37.9, 37.9, 37.9, 37.8], "O2Sat": [100.0, 100.0, 100.0, 98.0, 99.0, 94.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.27, 1.27, 1.27, 1.27, 1.27, 1.27], "Platelets": [150.0, 150.0, 150.0, 150.0, 150.0, 150.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [5.3, 5.3, 5.3, 5.3, 5.3, 5.3], "Glucose": [158.0, 158.0, 158.0, 189.0, 189.0, 189.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [21.0, 21.0, 21.0, 21.0, 21.0, 21.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S20
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.03}, "series": {"MAP": [72.0, 72.0, 68.5, 91.0, 95.5, 87.5], "SBP": [93.0, 93.0, 90.0, 121.0, 136.5, 121.0], "Resp": [22.0, 22.0, 22.0, 24.0, 22.0, 22.0], "HR": [73.0, 73.0, 73.0, 79.0, 81.0, 83.0], "Temp": [37.1, 37.1, 37.1, 36.6, 36.6, 36.6], "O2Sat": [99.5, 99.5, 100.0, 89.0, 93.5, 96.0], "Lactate": [2.03, 2.03, 2.03, 1.85, 1.85, 1.85], "Creatinine": [2.07, 2.07, 2.07, 2.07, 2.07, 2.07], "Platelets": [345.0, 345.0, 345.0, 345.0, 345.0, 345.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [17.4, 17.4, 17.4, 17.4, 17.4, 17.4], "Glucose": [158.5, 158.5, 138.0, 164.0, 164.0, 164.0], "pH": [7.43, 7.43, 7.43, 7.4, 7.4, 7.4], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [29.0, 29.0, 29.0, 34.0, 34.0, 34.0], "FiO2": [0.6, 0.6, 0.6, 0.5, 0.5, 0.5], "BUN": [27.0, 27.0, 27.0, 27.0, 27.0, 27.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S05
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.009}, "series": {"MAP": [93.0, 84.5, 80.0, 90.0, 64.0, 82.5], "SBP": [137.0, 124.5, 113.5, 131.0, 95.5, 121.0], "Resp": [18.0, 18.0, 18.0, 18.0, 18.0, 18.0], "HR": [71.0, 69.0, 68.5, 100.0, 77.0, 74.5], "Temp": [35.7, 35.7, 37.3, 37.3, 38.3, 38.2], "O2Sat": [100.0, 98.0, 96.5, 92.0, 95.5, 97.0], "Lactate": [null, 6.22, 6.22, 6.37, 6.37, 6.37], "Creatinine": [null, null, null, null, 1.1, 1.1], "Platelets": [null, null, null, null, 113.0, 113.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, null, null, 11.3, 11.3], "Glucose": [193.0, 176.0, 162.0, 162.0, 151.0, 151.0], "pH": [null, 7.41, 7.41, 7.38, 7.38, 7.38], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, 38.5, 38.5, 38.4, 38.4, 38.4], "FiO2": [null, 0.7, 0.7, 0.4, 0.4, 0.4], "BUN": [null, null, null, null, 13.0, 13.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S18
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.011}, "series": {"MAP": [124.0, 120.0, 102.0, 113.0, 108.0, 96.0], "SBP": [180.0, 172.0, 154.0, 158.0, 154.0, 148.0], "Resp": [20.0, 19.0, 23.0, 21.0, 17.0, 23.0], "HR": [92.0, 86.0, 90.0, 94.0, 92.0, 90.0], "Temp": [38.0, 38.0, 38.0, 38.0, 38.4, 36.8], "O2Sat": [95.0, 96.0, 94.0, 95.0, 95.0, 96.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.79, 0.79, 0.79, 0.79, 0.58, 0.58], "Platelets": [211.0, 211.0, 211.0, 211.0, 218.0, 218.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [14.8, 14.8, 14.8, 14.8, 12.0, 12.0], "Glucose": [114.0, 114.0, 114.0, 114.0, 116.0, 116.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [12.0, 12.0, 12.0, 12.0, 11.0, 11.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S36
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.027}, "series": {"MAP": [67.0, 58.0, 69.0, 65.0, 77.5, 65.0], "SBP": [96.0, 77.0, 104.0, 98.0, 125.5, 96.0], "Resp": [15.0, 13.0, 13.0, 13.0, 14.0, 14.0], "HR": [88.0, 90.0, 83.0, 99.0, 110.0, 116.0], "Temp": [36.1, 36.3, 36.8, 37.2, 37.8, 37.8], "O2Sat": [100.0, 100.0, 100.0, 100.0, 100.0, 98.0], "Lactate": [null, null, null, null, 1.11, 1.11], "Creatinine": [null, null, null, null, null, null], "Platelets": [null, null, null, null, null, null], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, null, null, null, null], "Glucose": [null, null, null, 117.0, 127.0, 127.0], "pH": [null, null, null, null, 7.39, 7.39], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, 38.0, 38.0], "FiO2": [null, null, null, null, 0.4, 0.4], "BUN": [null, null, null, null, null, null]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S22
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.007}, "series": {"MAP": [102.0, 113.0, 108.0, 96.0, 108.0, 126.0], "SBP": [154.0, 158.0, 154.0, 148.0, 149.0, 157.0], "Resp": [23.0, 21.0, 17.0, 23.0, 17.0, 21.0], "HR": [90.0, 94.0, 92.0, 90.0, 84.0, 82.0], "Temp": [38.0, 38.0, 38.4, 36.8, 36.8, 36.8], "O2Sat": [94.0, 95.0, 95.0, 96.0, 96.0, 98.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.79, 0.79, 0.58, 0.58, 0.58, 0.58], "Platelets": [211.0, 211.0, 218.0, 218.0, 218.0, 218.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [14.8, 14.8, 12.0, 12.0, 12.0, 12.0], "Glucose": [114.0, 114.0, 116.0, 116.0, 116.0, 116.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [12.0, 12.0, 11.0, 11.0, 11.0, 11.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S39
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.011}, "series": {"MAP": [78.0, 79.0, 112.0, 90.5, 84.0, 78.0], "SBP": [113.0, 109.5, 153.0, 140.5, 125.0, 113.5], "Resp": [14.0, 14.0, 14.0, 13.5, 14.0, 14.0], "HR": [71.0, 77.0, 96.0, 74.5, 72.0, 76.0], "Temp": [35.8, 35.9, 36.2, 36.3, 36.4, 36.7], "O2Sat": [100.0, 100.0, 98.0, 100.0, 100.0, 100.0], "Lactate": [null, null, 2.94, 2.94, 2.94, 2.94], "Creatinine": [1.17, 1.18, 1.18, 1.18, 1.18, 1.18], "Platelets": [null, 118.0, 118.0, 118.0, 118.0, 118.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, 10.2, 10.2, 10.2, 10.2, 10.2], "Glucose": [231.0, 244.5, 192.0, 196.0, 247.0, 228.0], "pH": [null, null, 7.34, 7.34, 7.34, 7.34], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, 34.9, 34.9, 34.9, 34.9], "FiO2": [null, null, 0.5, 0.5, 0.5, 0.45], "BUN": [28.0, 29.0, 29.0, 29.0, 29.0, 29.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S32
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.018}, "series": {"MAP": [78.5, 79.0, 80.0, 80.0, 74.5, 74.5], "SBP": [124.0, 126.0, 130.0, 122.0, 117.5, 115.5], "Resp": [14.0, 14.0, 14.0, 14.0, 14.0, 14.0], "HR": [81.5, 82.0, 77.5, 84.0, 86.0, 85.0], "Temp": [37.1, 37.1, 36.6, 36.8, 36.6, 36.55], "O2Sat": [99.0, 100.0, 100.0, 100.0, 98.0, 99.0], "Lactate": [2.94, 2.94, 2.94, 2.94, 2.94, 2.94], "Creatinine": [1.18, 1.18, 1.18, 1.18, 1.18, 1.18], "Platelets": [118.0, 118.0, 118.0, 118.0, 118.0, 118.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [10.2, 10.2, 10.2, 10.2, 10.2, 10.2], "Glucose": [96.0, 103.0, 103.0, 98.0, 98.0, 98.0], "pH": [7.34, 7.34, 7.34, 7.34, 7.34, 7.34], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [34.9, 34.9, 34.9, 34.9, 34.9, 34.9], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [29.0, 29.0, 29.0, 29.0, 29.0, 29.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S11
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.005}, "series": {"MAP": [80.0, 80.0, 79.5, 77.5, 72.0, 76.0], "SBP": [116.0, 110.0, 109.0, 106.0, 100.0, 107.0], "Resp": [17.0, 22.0, 24.5, 20.0, 16.0, 15.0], "HR": [83.0, 90.0, 81.0, 82.0, 83.0, 76.0], "Temp": [36.4, 36.4, 35.7, 35.7, 35.7, 35.7], "O2Sat": [98.0, 91.0, 95.0, 95.0, 97.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.62, 0.62, 0.62, 0.62, 0.73, 0.73], "Platelets": [460.0, 460.0, 460.0, 460.0, 460.0, 460.0], "Bilirubin_total": [0.4, 0.4, 0.4, 0.4, null, null], "WBC": [17.7, 17.7, 17.7, 17.7, 17.7, 17.7], "Glucose": [135.0, 135.0, 171.0, 171.0, 177.0, 177.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [13.0, 13.0, 13.0, 13.0, 15.0, 15.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S19
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.194}, "series": {"MAP": [85.0, 86.0, 91.0, 92.0, 89.0, 91.0], "SBP": [120.0, 127.0, 134.0, 138.0, 138.0, 141.0], "Resp": [22.0, 20.0, 20.0, 24.5, 30.0, 30.0], "HR": [100.0, 100.0, 100.0, 106.5, 110.0, 110.0], "Temp": [37.5, 37.5, 36.8, 36.8, 36.8, 36.8], "O2Sat": [96.0, 96.0, 96.0, 96.5, 95.0, 96.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.83, 1.83, 1.83, 1.83, 1.83, 1.83], "Platelets": [163.0, 163.0, 163.0, 163.0, 163.0, 163.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [8.7, 8.7, 8.7, 8.7, 8.7, 8.7], "Glucose": [227.0, 227.0, 227.0, 227.0, 227.0, 268.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [72.0, 72.0, 72.0, 72.0, 72.0, 72.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S27
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.15}, "series": {"MAP": [81.0, 79.0, 77.0, 76.0, 80.0, 88.0], "SBP": [120.0, 117.0, 110.0, 109.0, 118.0, 125.0], "Resp": [33.0, 30.0, 30.5, 28.0, 30.0, 23.0], "HR": [104.0, 105.0, 107.5, 109.0, 109.0, 109.0], "Temp": [36.0, 36.0, 37.0, 37.0, 37.0, 37.0], "O2Sat": [95.0, 98.0, 95.5, 94.0, 93.0, 93.0], "Lactate": [1.62, 1.62, 1.62, 1.62, null, null], "Creatinine": [null, null, 1.67, 1.67, 1.67, 1.67], "Platelets": [null, null, 163.0, 163.0, 163.0, 163.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, 8.7, 8.7, 8.7, 8.7], "Glucose": [265.0, 222.0, 268.0, 268.0, 268.0, 268.0], "pH": [7.5, 7.5, 7.5, 7.5, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [48.0, 48.0, 48.0, 48.0, null, null], "FiO2": [0.6, 0.6, 0.6, 0.6, null, null], "BUN": [null, null, 73.0, 73.0, 73.0, 73.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S15
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.031}, "series": {"MAP": [108.0, 102.0, 90.0, 100.0, 120.0, 118.0], "SBP": [172.0, 164.0, 150.0, 172.0, 214.0, 212.0], "Resp": [16.0, 18.0, 16.0, 16.0, 17.0, 18.0], "HR": [74.0, 70.0, 70.0, 74.0, 80.0, 90.0], "Temp": [36.8, 36.8, 36.8, 36.8, 37.5, 37.5], "O2Sat": [98.0, 97.0, 95.0, 99.0, 95.5, 96.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.02, 1.02, 1.02, 1.02, 1.02, 1.02], "Platelets": [202.0, 202.0, 202.0, 202.0, 202.0, 202.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [10.4, 10.4, 10.4, 10.4, 10.4, 10.4], "Glucose": [215.0, 215.0, 215.0, 215.0, 215.0, 122.0], "pH": [7.44, 7.44, 7.44, 7.44, 7.44, 7.44], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [35.0, 35.0, 35.0, 35.0, 35.0, 35.0], "FiO2": [0.5, 0.5, 0.5, 0.5, 0.5, 0.5], "BUN": [26.0, 26.0, 26.0, 26.0, 26.0, 26.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S02
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.004}, "series": {"MAP": [88.0, 87.0, 51.0, 84.0, 68.0, 99.0], "SBP": [125.0, 119.0, 113.0, 143.0, 119.0, 138.0], "Resp": [15.0, 16.0, 17.0, 15.0, 16.0, 16.0], "HR": [70.0, 71.0, 70.0, 70.0, 70.0, 70.0], "Temp": [36.3, 36.3, 36.3, 36.3, 36.3, 36.3], "O2Sat": [100.0, 98.0, 97.0, 97.0, 98.0, 98.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.66, 0.66, 0.66, 0.66, 0.66, 0.66], "Platelets": [87.0, 87.0, 97.0, 97.0, 97.0, 97.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [7.8, 7.8, 7.4, 7.4, 7.4, 7.4], "Glucose": [102.0, 102.0, 102.0, 102.0, 102.0, 102.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [17.0, 17.0, 17.0, 17.0, 17.0, 17.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S12
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.006}, "series": {"MAP": [106.0, 100.0, 103.0, 92.0, 95.0, 91.0], "SBP": [156.0, 153.0, 159.0, 135.0, 137.0, 131.0], "Resp": [18.0, 14.0, 14.0, 24.0, 21.0, 14.0], "HR": [78.0, 75.0, 82.0, 80.0, 81.5, 78.0], "Temp": [36.6, 36.5, 36.5, 36.5, 36.5, 36.7], "O2Sat": [100.0, 97.0, 93.0, 99.0, 98.5, 99.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.92, 0.92, 0.92, 0.92, 0.92, 0.92], "Platelets": [153.0, 153.0, 153.0, 153.0, 153.0, 146.0], "Bilirubin_total": [0.5, 0.5, 0.5, 0.5, 0.5, 0.5], "WBC": [6.6, 6.6, 6.6, 6.6, 6.6, 5.7], "Glucose": [116.0, 116.0, 116.0, 116.0, 116.0, 103.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [30.0, 30.0, 30.0, 30.0, 30.0, 26.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S29
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.004}, "series": {"MAP": [95.0, 93.0, 93.0, 89.0, 89.0, 89.0], "SBP": [140.0, 144.0, 144.0, 130.0, 130.0, 130.0], "Resp": [18.0, 18.0, 18.0, 15.0, 15.0, 15.0], "HR": [80.0, 73.0, 80.0, 82.0, 82.0, 82.0], "Temp": [36.7, 36.7, 36.7, 36.1, 36.1, 36.1], "O2Sat": [99.0, 99.0, 97.0, 97.0, 97.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, null, null, null, 1.07], "Platelets": [null, null, null, null, null, 206.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, null, null, null, 15.4], "Glucose": [237.0, 237.0, 237.0, 237.0, 237.0, 240.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, null, null, null, 36.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S10
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.006}, "series": {"MAP": [101.0, 101.0, 101.0, 101.0, 101.0, 101.0], "SBP": [138.0, 138.0, 138.0, 132.0, 132.0, 132.0], "Resp": [19.0, 19.0, 19.0, 20.0, 20.0, 20.0], "HR": [70.0, 70.0, 70.0, 72.0, 72.0, 72.0], "Temp": [36.6, 36.6, 36.6, 36.2, 36.2, 36.2], "O2Sat": [98.0, 98.0, 98.0, 99.0, 99.0, 99.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.83, 0.83, 0.83, 0.83, 0.83, 0.83], "Platelets": [126.0, 126.0, 126.0, 126.0, 126.0, 126.0], "Bilirubin_total": [0.3, 0.3, 0.3, 0.3, 0.3, 0.3], "WBC": [8.8, 8.8, 8.8, 8.8, 8.8, 8.8], "Glucose": [154.0, 154.0, 154.0, 154.0, 154.0, 154.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [11.0, 11.0, 11.0, 11.0, 11.0, 11.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S16
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.009}, "series": {"MAP": [72.0, 69.0, 69.0, 60.0, 60.0, 77.5], "SBP": [108.0, 103.0, 96.0, 94.0, 94.0, 121.0], "Resp": [16.0, 16.0, 16.0, 16.0, 16.0, 16.0], "HR": [70.0, 64.0, 64.5, 62.0, 62.0, 57.0], "Temp": [null, 35.9, 37.0, 36.9, 36.9, 36.7], "O2Sat": [100.0, 100.0, 100.0, 100.0, 100.0, 99.5], "Lactate": [null, null, 1.1, 1.1, 1.1, 1.1], "Creatinine": [null, 0.49, 0.49, 0.49, 0.49, 0.49], "Platelets": [null, 131.0, 131.0, 131.0, 131.0, 131.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, 8.9, 8.9, 8.9, 8.9, 8.9], "Glucose": [null, 156.0, 170.0, 170.0, 170.0, 170.0], "pH": [null, null, 7.43, 7.43, 7.43, 7.43], "HCO3": [null, null, 21.2, 21.2, 21.2, 21.2], "BaseExcess": [null, null, -2.6, -2.6, -2.6, -2.6], "PaCO2": [null, null, 32.0, 32.0, 32.0, 32.0], "FiO2": [null, null, 0.5, 0.5, 0.5, 0.5], "BUN": [null, 9.0, 9.0, 9.0, 9.0, 9.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S09
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.009}, "series": {"MAP": [93.0, 105.0, 97.0, 101.0, 107.0, 107.0], "SBP": [130.0, 138.0, 140.0, 132.0, 152.0, 152.0], "Resp": [6.0, 18.0, 14.0, 16.0, 18.5, 18.5], "HR": [76.0, 94.0, 92.0, 94.0, 122.5, 122.5], "Temp": [37.4, 37.2, 37.2, 37.2, 37.2, 37.2], "O2Sat": [97.0, 93.0, 95.0, 95.0, 96.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.89, 0.89, 0.89, 0.89, 0.89, 0.76], "Platelets": [166.0, 166.0, 166.0, 166.0, 166.0, 171.0], "Bilirubin_total": [1.1, 1.1, 1.1, 1.1, 1.1, 1.4], "WBC": [8.0, 8.0, 8.0, 8.0, 8.0, 12.4], "Glucose": [199.0, 170.0, 170.0, 170.0, 170.0, 169.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [22.0, 22.0, 22.0, 22.0, 22.0, 19.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S08
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.083}, "series": {"MAP": [72.0, 67.5, 72.0, 70.0, 68.0, 80.0], "SBP": [106.0, 98.0, 110.0, 108.0, 104.0, 134.0], "Resp": [24.0, 23.0, 23.0, 24.0, 22.0, 24.0], "HR": [84.0, 84.0, 82.0, 86.0, 82.0, 85.0], "Temp": [37.6, 37.6, 37.9, 37.9, 37.9, 37.9], "O2Sat": [95.0, 93.0, 99.0, 95.0, 93.0, 92.5], "Lactate": [2.31, 2.31, 2.31, 2.31, 2.31, 2.31], "Creatinine": [3.87, 3.87, 3.87, 3.87, 3.87, 3.87], "Platelets": [80.0, 80.0, 80.0, 80.0, 80.0, 80.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [18.1, 18.1, 18.1, 18.1, 18.1, 18.1], "Glucose": [132.0, 132.0, 135.0, 135.0, 135.0, 135.0], "pH": [7.37, 7.37, 7.37, 7.37, 7.33, 7.33], "HCO3": [null, null, null, null, null, null], "BaseExcess": [-4.1, -4.1, -4.1, -4.1, -4.1, -4.1], "PaCO2": [35.0, 35.0, 35.0, 35.0, 41.0, 41.0], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.5, 0.5], "BUN": [32.0, 32.0, 32.0, 32.0, 32.0, 32.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S01
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.039}, "series": {"MAP": [100.5, 71.0, 113.0, 87.0, 72.0, 72.0], "SBP": [119.5, 82.0, 158.5, 115.0, 94.0, 98.5], "Resp": [20.0, 20.0, 20.0, 20.0, 20.0, 20.0], "HR": [71.5, 76.0, 70.0, 67.5, 67.0, 66.0], "Temp": [36.9, 37.1, 37.2, 37.2, 37.2, 37.4], "O2Sat": [100.0, 92.0, 93.0, 93.0, 95.0, 95.0], "Lactate": [1.63, 1.63, 1.63, 1.63, 1.63, 1.63], "Creatinine": [0.95, 0.95, 0.95, 0.95, 0.95, 1.0], "Platelets": [140.0, 140.0, 140.0, 140.0, 140.0, 110.0], "Bilirubin_total": [1.3, 1.3, 1.3, 1.3, 1.3, 1.3], "WBC": [12.1, 12.1, 12.1, 12.1, 12.1, 8.1], "Glucose": [172.0, 168.0, 136.0, 136.0, 114.5, 104.0], "pH": [7.42, 7.42, 7.42, 7.42, 7.42, 7.42], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [32.0, 32.0, 32.0, 32.0, 32.0, 32.0], "FiO2": [0.8, 0.8, 0.8, 0.8, 0.8, 0.8], "BUN": [11.0, 11.0, 11.0, 11.0, 11.0, 15.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S24
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis", "p_sepsis": 0.008}, "series": {"MAP": [119.0, 120.0, 121.0, 122.0, 114.0, 124.0], "SBP": [163.0, 168.0, 164.5, 170.0, 160.0, 176.0], "Resp": [20.0, 18.0, 18.0, 18.0, 18.0, 18.0], "HR": [104.0, 100.0, 95.0, 94.0, 94.0, 100.0], "Temp": [38.5, 38.5, 38.5, 38.5, 38.3, 38.3], "O2Sat": [96.0, 97.0, 99.0, 98.0, 93.0, 92.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.86, 0.86, 0.86, 0.86, 0.83, 0.83], "Platelets": [92.0, 92.0, 92.0, 92.0, 81.0, 81.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [14.0, 14.0, 14.0, 14.0, 22.4, 22.4], "Glucose": [145.0, 145.0, 145.0, 145.0, 195.0, 195.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [5.0, 5.0, 5.0, 5.0, 7.0, 7.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```