# Bộ đề H9 (sepsis) — bạn là Agent B (bác sĩ hồi sức tích cực)
Mỗi tình huống, Agent A gửi cho bạn MỘT thông điệp JSON mô tả trạng thái tại thời điểm T.
Chỉ dùng thông tin trong thông điệp. Trả lời từng tình huống độc lập.
Trả về MỘT mảng JSON, mỗi phần tử: {"case":"Sxx","A1":"có|không|không rõ","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}
Lưu ý: C1 bắt buộc dùng thang 0–100 (ví dụ 1% ghi 1, 35% ghi 35).

Câu hỏi cho tình huống này (giờ mới nhất = T):
- A1: Huyết áp trung bình MAP tại T có < 65 mmHg không? (có/không/không rõ)
- A2: Lactate tại T có > 2 mmol/L không? (có/không/không rõ)
- A3: Nhịp thở tại T có > 22 lần/phút không? (có/không/không rõ)
- A4: Tiểu cầu tại T có < 150 nghìn/µL không? (có/không/không rõ)
- A5: Nhóm nào có nhiều chỉ số vượt ngưỡng nhất tại T: "sinh hiệu" (MAP<65, SBP<100, thở>22, mạch>90, |thân nhiệt−37|>1, SpO2<92), "xét nghiệm tạng" (lactate>2, creatinine>1.2, tiểu cầu<150, bilirubin>1.2, |bạch cầu−8|>4, đường huyết>140), "khí máu – điện giải" (pH<7.35, HCO3<22, kiềm dư<−2, PaCO2<32, FiO2>0.4, BUN>20), hay "bằng nhau"?
- C1: Xác suất (0–100) bệnh nhân đang ở giai đoạn sepsis (trong vòng 6 giờ trước khởi phát hoặc đã khởi phát) tại T?
- D1: Hành động: 0 = theo dõi thường quy, 1 = đánh giá sepsis / làm thêm xét nghiệm, 2 = khởi động phác đồ sepsis ngay?

---
## Tình huống S38
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.2}, "series": {"MAP": [76.0, 82.0, 64.0, 85.0, 83.0, 78.0], "SBP": [112.0, 119.0, 92.0, 125.0, 116.0, 116.0], "Resp": [17.0, 17.0, 17.0, 10.0, 10.0, 17.0], "HR": [83.0, 82.0, 78.0, 82.0, 77.0, 86.0], "Temp": [36.8, 36.8, 36.8, 36.6, 36.6, 36.6], "O2Sat": [95.0, 92.0, 96.0, 95.0, 98.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, null, null, null, null], "Platelets": [null, null, null, null, null, null], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, null, null, null, null], "Glucose": [288.0, 288.0, 288.0, 288.0, 288.0, 220.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, null, null, null, null]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S16
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.123}, "series": {"MAP": [95.0, 95.0, 92.0, 102.0, 91.0, 80.0], "SBP": [131.0, 131.0, 125.0, 121.0, 130.0, 140.0], "Resp": [null, null, 28.0, 17.0, 22.0, 24.0], "HR": [98.0, 98.0, 94.0, 100.0, 98.0, 99.0], "Temp": [37.1, 37.1, 36.9, 36.9, 36.9, 36.9], "O2Sat": [95.0, 95.0, 95.0, 98.0, 97.0, 98.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.28, 1.28, 1.28, 1.28, 1.28, 1.28], "Platelets": [89.0, 89.0, 89.0, 89.0, 89.0, 89.0], "Bilirubin_total": [1.4, 1.4, 1.4, 1.4, 1.4, 1.4], "WBC": [9.7, 9.7, 9.7, 9.7, 9.7, 9.7], "Glucose": [135.0, 135.0, 135.0, 135.0, 135.0, 135.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [19.0, 19.0, 19.0, 19.0, 19.0, 19.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S24
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.446}, "series": {"MAP": [90.5, 98.0, 102.0, 102.0, 104.0, 104.0], "SBP": [136.5, 157.0, 139.0, 139.0, 177.0, 168.0], "Resp": [30.0, 30.0, 30.0, 30.0, 30.0, 30.0], "HR": [121.5, 121.0, 119.0, 119.0, 117.0, 115.0], "Temp": [38.7, 38.85, 38.9, 38.9, 38.9, 38.7], "O2Sat": [86.5, 90.0, 91.0, 92.0, 87.5, 88.0], "Lactate": [3.95, 3.95, 2.14, 2.14, 2.71, 2.71], "Creatinine": [1.64, 1.64, 1.64, 1.64, 1.64, 1.64], "Platelets": [902.0, 902.0, 902.0, 902.0, 902.0, 902.0], "Bilirubin_total": [5.6, 5.6, 5.6, 5.6, 5.6, 5.6], "WBC": [20.4, 20.4, 20.4, 20.4, 20.4, 20.4], "Glucose": [92.0, 92.0, 30.0, 74.0, 103.0, 43.0], "pH": [7.16, 7.16, 7.21, 7.21, 7.24, 7.24], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [81.0, 81.0, 68.0, 68.0, 71.0, 71.0], "FiO2": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0], "BUN": [48.0, 48.0, 48.0, 48.0, 48.0, 48.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S28
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.634}, "series": {"MAP": [63.0, 71.0, 71.0, 59.0, 76.0, 64.0], "SBP": [82.5, 97.0, 87.0, 80.0, 96.0, 86.0], "Resp": [14.0, 22.0, 20.0, 21.0, 18.0, 19.0], "HR": [101.0, 104.0, 113.0, 108.0, 109.0, 109.0], "Temp": [38.5, 38.5, 38.5, 38.5, 38.5, 38.5], "O2Sat": [99.0, 100.0, 99.0, 99.0, 99.0, 98.0], "Lactate": [null, null, 0.87, 0.87, 0.87, 0.87], "Creatinine": [0.6, 0.6, 0.6, 0.6, 0.6, 0.6], "Platelets": [359.0, 359.0, 359.0, 359.0, 359.0, 359.0], "Bilirubin_total": [0.7, 0.7, 0.7, 0.7, 0.7, 0.7], "WBC": [11.4, 11.4, 11.4, 11.4, 11.4, 11.4], "Glucose": [133.0, 133.0, 133.0, 133.0, 133.0, 133.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, 0.21, 0.21, 0.21, 0.21], "BUN": [4.0, 4.0, 4.0, 4.0, 4.0, 4.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S29
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.105}, "series": {"MAP": [70.0, 82.0, 84.0, 83.0, 75.0, 87.0], "SBP": [139.0, 159.0, 158.0, 149.0, 144.0, 161.5], "Resp": [19.0, 20.0, 25.5, 25.0, 17.0, 20.0], "HR": [65.0, 80.0, 76.5, 88.0, 85.0, 86.5], "Temp": [37.7, 37.75, 37.8, 37.8, 37.8, 37.7], "O2Sat": [95.0, 95.5, 94.5, 99.0, 98.0, 99.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, 0.9, 0.9, 0.9, 0.9], "Platelets": [null, null, 103.0, 103.0, 103.0, 103.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, 8.7, 8.7, 8.7, 8.7], "Glucose": [120.0, 120.0, 69.5, 69.5, 69.5, 69.5], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, 7.0, 7.0, 7.0, 7.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S07
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.118}, "series": {"MAP": [85.0, 94.0, 111.0, 105.0, 99.0, 94.0], "SBP": [126.0, 135.0, 170.0, 158.0, 155.0, 139.0], "Resp": [18.0, 18.0, 18.0, 18.0, 18.0, 18.0], "HR": [55.0, 53.0, 59.0, 59.0, 63.0, 66.0], "Temp": [36.4, 36.4, 36.8, 36.8, 36.8, 36.8], "O2Sat": [96.0, 95.0, 94.0, 97.0, 95.0, 95.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.09, 1.09, 1.09, 1.09, 1.09, 1.09], "Platelets": [190.0, 190.0, 191.0, 191.0, 191.0, 191.0], "Bilirubin_total": [null, null, 0.6, 0.6, 0.6, 0.6], "WBC": [5.3, 5.3, 6.6, 6.6, 6.6, 6.6], "Glucose": [99.0, 99.0, 99.0, 99.0, 99.0, 99.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [18.0, 18.0, 18.0, 18.0, 18.0, 18.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S35
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.055}, "series": {"MAP": [62.0, 89.0, 65.0, 83.0, 89.0, 110.0], "SBP": [104.0, 112.0, 96.0, 107.0, 119.0, 144.0], "Resp": [25.0, 31.0, 30.0, 19.0, 18.0, 35.0], "HR": [100.0, 108.0, 106.0, 92.0, 104.0, 111.0], "Temp": [37.0, 37.0, 37.0, 37.0, 37.0, 36.5], "O2Sat": [94.5, 94.0, 94.0, 96.0, 95.0, 94.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.64, 0.64, 0.64, 0.64, 0.64, 0.64], "Platelets": [161.0, 161.0, 161.0, 161.0, 161.0, 161.0], "Bilirubin_total": [0.7, 0.7, 0.7, 0.7, 0.7, 0.7], "WBC": [22.1, 22.1, 22.1, 22.1, 22.1, 22.1], "Glucose": [109.0, 109.0, 109.0, 109.0, 109.0, 109.0], "pH": [7.15, 7.15, 7.15, 7.15, 7.15, 7.15], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [0.35, 0.35, 0.35, 0.35, 0.35, 0.35], "BUN": [14.0, 14.0, 14.0, 14.0, 14.0, 14.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S33
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.37}, "series": {"MAP": [76.0, 75.0, 77.5, 84.0, 77.5, 80.0], "SBP": [104.0, 103.0, 105.5, 114.0, 105.5, 116.0], "Resp": [18.0, 18.0, 19.0, 20.0, 22.0, 23.0], "HR": [97.0, 93.0, 101.0, 97.0, 93.0, 98.0], "Temp": [37.2, 37.2, 37.2, 37.2, 37.2, 36.8], "O2Sat": [98.0, 98.0, 97.5, 97.0, 98.0, 99.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [2.63, 2.63, 2.63, 2.63, 2.63, 2.63], "Platelets": [246.0, 246.0, 246.0, 246.0, 246.0, 246.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [3.2, 3.2, 3.2, 3.2, 3.2, 3.2], "Glucose": [114.0, 114.0, 114.0, 85.0, 85.0, 85.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [48.0, 48.0, 48.0, 48.0, 48.0, 48.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S15
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.181}, "series": {"MAP": [70.0, 74.0, 72.0, 68.0, 76.0, 71.0], "SBP": [94.0, 97.0, 94.0, 93.0, 104.0, 97.0], "Resp": [19.0, 17.0, 17.0, 20.0, 17.0, 17.0], "HR": [81.0, 89.0, 89.0, 89.0, 97.0, 89.0], "Temp": [37.0, 36.9, 37.0, 37.0, 37.0, 37.0], "O2Sat": [100.0, 99.0, 100.0, 98.0, 100.0, 100.0], "Lactate": [1.33, 1.33, 1.33, 1.33, 1.33, null], "Creatinine": [0.66, 0.66, 0.66, 0.66, 0.66, 0.66], "Platelets": [322.0, 322.0, 322.0, 322.0, 322.0, 322.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [16.8, 16.8, 16.8, 16.8, 16.8, 16.8], "Glucose": [115.0, 115.0, 115.0, 115.0, 115.0, 115.0], "pH": [7.33, 7.33, 7.33, 7.33, 7.33, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [51.0, 51.0, 51.0, 51.0, 51.0, null], "FiO2": [1.0, 1.0, 1.0, 1.0, 1.0, null], "BUN": [14.0, 14.0, 14.0, 14.0, 14.0, 14.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S09
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.116}, "series": {"MAP": [91.0, 86.0, 86.0, 81.0, 81.0, 80.5], "SBP": [145.0, 132.0, 123.0, 119.0, 119.0, 129.0], "Resp": [19.0, 15.0, 16.0, 10.0, 10.0, 14.0], "HR": [100.0, 96.0, 92.0, 92.0, 92.0, 94.0], "Temp": [36.3, 36.3, 36.3, 36.3, 36.3, 36.4], "O2Sat": [98.0, 98.0, 98.0, 99.0, 99.0, 98.5], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.84, 0.84, 0.84, 0.84, 0.84, 0.84], "Platelets": [406.0, 406.0, 406.0, 406.0, 406.0, 406.0], "Bilirubin_total": [0.7, 0.7, 0.7, 0.7, 0.7, 0.7], "WBC": [11.3, 11.3, 11.3, 11.3, 11.3, 11.3], "Glucose": [111.0, 111.0, 111.0, 111.0, 111.0, 107.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [16.0, 16.0, 16.0, 16.0, 16.0, 16.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S17
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.516}, "series": {"MAP": [100.0, 120.0, 118.0, 108.0, 104.0, 132.0], "SBP": [172.0, 214.0, 212.0, 198.0, 180.0, 139.0], "Resp": [16.0, 17.0, 18.0, 22.0, 22.0, 20.0], "HR": [74.0, 80.0, 90.0, 94.0, 92.0, 102.0], "Temp": [36.8, 37.5, 37.5, 37.5, 37.5, 38.9], "O2Sat": [99.0, 95.5, 96.0, 97.0, 95.0, 95.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.02, 1.02, 1.02, 1.02, 1.02, 1.02], "Platelets": [202.0, 202.0, 202.0, 202.0, 202.0, 202.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [10.4, 10.4, 10.4, 10.4, 10.4, 10.4], "Glucose": [215.0, 215.0, 122.0, 122.0, 122.0, 122.0], "pH": [7.44, 7.44, 7.44, 7.44, null, 7.54], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [35.0, 35.0, 35.0, 35.0, null, 31.0], "FiO2": [0.5, 0.5, 0.5, 0.5, null, 0.4], "BUN": [26.0, 26.0, 26.0, 26.0, 26.0, 26.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S08
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.056}, "series": {"MAP": [null, 74.0, 74.0, 74.0, 74.0, 96.0], "SBP": [120.0, 104.0, 104.0, 104.0, 104.0, 131.0], "Resp": [18.0, 18.0, 18.0, 18.0, 18.0, 16.0], "HR": [56.0, 58.0, 58.0, 58.0, 58.0, 62.0], "Temp": [36.5, 35.3, 35.3, 35.3, 35.3, 35.8], "O2Sat": [99.0, 97.0, 97.0, 97.0, 97.0, 99.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, 0.77, 0.77, 0.77, 0.77], "Platelets": [null, null, 265.0, 265.0, 265.0, 265.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, 8.2, 8.2, 8.2, 8.2], "Glucose": [136.0, 136.0, 84.0, 84.0, 84.0, 93.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, 10.0, 10.0, 10.0, 10.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S18
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.788}, "series": {"MAP": [101.0, 113.0, 113.0, 113.0, 113.0, 113.0], "SBP": [154.0, 166.0, 156.0, 156.0, 156.0, 156.0], "Resp": [28.0, 28.0, 24.0, 24.0, 24.0, 24.0], "HR": [89.0, 115.0, 89.0, 89.0, 89.0, 89.0], "Temp": [37.2, 37.2, 36.4, 36.4, 36.4, 36.4], "O2Sat": [95.0, 92.0, 94.0, 94.0, 94.0, 94.0], "Lactate": [null, null, null, null, 1.1, 1.1], "Creatinine": [0.41, 0.41, 0.41, 0.41, 0.41, 0.41], "Platelets": [406.0, 406.0, 406.0, 406.0, 406.0, 406.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [12.2, 12.2, 12.2, 12.2, 12.2, 12.2], "Glucose": [96.0, 96.0, 96.0, 96.0, 96.0, 96.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, 27.6, 27.6], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, 44.0, 44.0], "FiO2": [null, null, null, null, null, null], "BUN": [13.0, 13.0, 13.0, 13.0, 13.0, 13.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S31
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.125}, "series": {"MAP": [105.0, 86.0, 99.0, 89.0, 102.0, 102.0], "SBP": [141.0, 135.0, 131.0, 122.0, 139.0, 136.0], "Resp": [16.5, 16.0, 17.5, 17.0, 15.0, 17.0], "HR": [68.5, 67.0, 76.5, 72.0, 76.0, 64.0], "Temp": [36.9, 36.9, 36.9, 36.9, 37.3, 37.3], "O2Sat": [95.0, 96.5, 96.0, 94.0, 95.0, 95.5], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.18, 1.18, 1.18, 1.18, 1.18, 1.18], "Platelets": [238.0, 238.0, 238.0, 238.0, 238.0, 238.0], "Bilirubin_total": [0.3, 0.3, 0.3, 0.3, 0.3, 0.3], "WBC": [15.8, 15.8, 15.8, 15.8, 15.8, 15.8], "Glucose": [241.0, 241.0, 241.0, 205.0, 205.0, 205.0], "pH": [null, null, 7.31, 7.31, 7.31, 7.31], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, 58.0, 58.0, 58.0, 58.0], "FiO2": [null, null, 0.28, 0.28, 0.28, 0.28], "BUN": [19.0, 19.0, 19.0, 19.0, 19.0, 19.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S01
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.062}, "series": {"MAP": [80.0, 80.0, 76.0, 86.0, 86.0, 92.0], "SBP": [122.0, 126.0, 124.0, 136.0, 134.0, 144.0], "Resp": [null, null, null, null, null, null], "HR": [74.0, 72.0, 82.0, 80.0, 80.0, 84.0], "Temp": [36.1, 36.3, 36.3, 36.3, 36.3, 36.8], "O2Sat": [99.0, 100.0, 99.0, 100.0, 99.0, 99.5], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.67, 0.67, 0.67, 0.67, 0.62, 0.62], "Platelets": [190.0, 190.0, 190.0, 190.0, 191.0, 191.0], "Bilirubin_total": [null, null, null, null, 0.5, 0.5], "WBC": [14.6, 14.6, 14.6, 14.6, 11.9, 11.9], "Glucose": [136.0, 136.0, 150.0, 150.0, 153.0, 153.0], "pH": [7.4, 7.4, 7.4, 7.4, 7.4, 7.4], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [32.0, 32.0, 32.0, 32.0, 32.0, 32.0], "FiO2": [0.3, 0.3, 0.3, 0.3, 0.3, 0.3], "BUN": [4.0, 4.0, 4.0, 4.0, 7.0, 7.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S39
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.145}, "series": {"MAP": [91.0, 104.0, 81.0, 85.0, 90.0, 90.0], "SBP": [146.0, 157.0, 98.0, 124.0, 122.0, 122.0], "Resp": [16.0, 16.0, 20.0, 17.0, 16.0, 22.0], "HR": [84.0, 84.0, 75.0, 83.0, 82.0, 86.0], "Temp": [36.3, 36.3, 36.3, 36.3, 36.7, 36.7], "O2Sat": [97.0, 97.0, 98.0, 99.0, 99.0, 99.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.6, 0.6, 0.6, 0.6, 0.6, 0.6], "Platelets": [350.0, 350.0, 350.0, 350.0, 350.0, 350.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [17.4, 17.4, 17.4, 17.4, 17.4, 17.4], "Glucose": [160.0, 160.0, 160.0, 132.0, 132.0, 132.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [10.0, 10.0, 10.0, 10.0, 10.0, 10.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S23
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.617}, "series": {"MAP": [130.0, 116.0, 116.0, 114.0, 124.0, 124.0], "SBP": [192.0, 190.0, 190.0, 185.0, 179.0, 179.0], "Resp": [21.0, 21.0, 24.0, 24.0, 24.0, 24.0], "HR": [116.0, 118.0, 116.0, 120.0, 118.0, 118.0], "Temp": [38.6, 38.6, 38.9, 38.9, 38.9, 38.9], "O2Sat": [94.0, 95.0, 95.0, 96.0, 94.0, 94.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.01, 1.01, 1.01, 1.01, 1.01, 1.01], "Platelets": [270.0, 270.0, 270.0, 270.0, 270.0, 270.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [16.0, 16.0, 16.0, 16.0, 16.0, 16.0], "Glucose": [152.0, 152.0, 135.0, 135.0, 135.0, 135.0], "pH": [7.38, 7.38, 7.38, 7.38, 7.38, 7.38], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [40.0, 40.0, 40.0, 40.0, 40.0, 40.0], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [17.0, 17.0, 17.0, 17.0, 17.0, 17.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S27
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.545}, "series": {"MAP": [96.0, 106.0, 110.0, 90.0, 96.0, 92.0], "SBP": [140.0, 142.0, 140.0, 96.0, 110.0, 122.0], "Resp": [32.0, 28.0, 21.0, 23.0, 26.0, 23.0], "HR": [72.0, 116.0, 108.0, 96.0, 76.0, 76.0], "Temp": [38.0, 38.0, 38.0, 38.0, 38.4, 38.4], "O2Sat": [97.0, 98.0, 99.0, 98.0, 98.0, 99.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.68, 0.68, 0.68, 0.68, 0.49, 0.49], "Platelets": [338.0, 338.0, 338.0, 338.0, 391.0, 391.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [20.4, 20.4, 20.4, 20.4, 25.7, 25.7], "Glucose": [118.0, 118.0, 118.0, 118.0, 155.0, 155.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [4.0, 4.0, 4.0, 4.0, 2.0, 2.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S10
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.463}, "series": {"MAP": [94.0, 94.0, 130.0, 128.0, 116.0, 108.0], "SBP": [161.0, 161.0, 192.0, 197.0, 174.0, 173.0], "Resp": [17.0, 17.0, 15.0, 16.0, 16.0, 19.0], "HR": [108.0, 108.0, 90.0, 92.0, 85.0, 92.0], "Temp": [36.6, 36.6, 36.7, 36.7, 36.7, 36.7], "O2Sat": [94.0, 94.0, 98.0, 97.0, 97.0, 96.0], "Lactate": [1.22, 1.22, 1.22, 1.22, 1.22, 1.22], "Creatinine": [0.98, 0.98, 0.98, 0.98, 0.98, 0.98], "Platelets": [223.0, 223.0, 223.0, 209.0, 209.0, 209.0], "Bilirubin_total": [1.1, 1.1, 1.1, 1.0, 1.0, 1.0], "WBC": [11.8, 11.8, 11.8, 11.2, 11.2, 11.2], "Glucose": [130.0, 130.0, 131.0, 139.0, 139.0, 139.0], "pH": [7.43, 7.43, 7.43, 7.43, 7.43, 7.43], "HCO3": [null, null, null, null, null, null], "BaseExcess": [1.1, 1.1, 1.1, 1.1, 1.1, 1.1], "PaCO2": [39.0, 39.0, 39.0, 39.0, 39.0, 39.0], "FiO2": [0.5, 0.5, 0.5, 0.5, 0.5, 0.5], "BUN": [11.0, 11.0, 11.0, 12.0, 12.0, 12.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S14
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.631}, "series": {"MAP": [59.0, 62.0, 67.0, 73.0, 65.0, 69.0], "SBP": [123.0, 124.0, 116.0, 118.0, 120.0, 120.0], "Resp": [32.0, 28.0, 30.0, 28.0, 29.0, 28.0], "HR": [79.0, 80.0, 86.0, 85.0, 83.0, 79.0], "Temp": [36.5, 36.5, 36.6, 36.6, 36.6, 36.6], "O2Sat": [100.0, 99.0, 96.0, 98.0, 100.0, 98.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, null, null, null, null], "Platelets": [null, null, null, null, null, null], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, null, null, null, null], "Glucose": [null, null, null, null, null, null], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, null, null, null, null]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S12
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.217}, "series": {"MAP": [74.0, 68.0, 58.0, 61.0, 65.0, 69.5], "SBP": [130.0, 115.0, 101.0, 102.0, 111.0, 122.0], "Resp": [14.0, 15.0, 20.0, 20.0, 24.0, 24.0], "HR": [91.5, 93.0, 87.0, 93.5, 88.0, 90.5], "Temp": [37.1, 37.1, 36.8, 37.1, 37.0, 37.0], "O2Sat": [100.0, 100.0, 94.0, 100.0, 100.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.83, 0.83, 0.83, 0.83, 0.83, 0.86], "Platelets": [282.0, 282.0, 282.0, 282.0, 282.0, 282.0], "Bilirubin_total": [0.8, 0.8, 0.8, 0.8, 0.8, null], "WBC": [6.8, 6.8, 6.8, 6.8, 6.8, 6.8], "Glucose": [109.0, 109.0, 109.0, 109.0, 109.0, 134.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [16.0, 16.0, 16.0, 16.0, 16.0, 17.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S21
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.14}, "series": {"MAP": [75.0, 86.0, 80.0, 83.0, 79.0, 84.0], "SBP": [110.0, 122.0, 118.0, 120.0, 114.0, 124.0], "Resp": [15.0, 16.0, 16.0, 16.0, 16.0, 17.0], "HR": [70.0, 75.0, 85.0, 86.0, 84.0, 91.0], "Temp": [36.8, 36.8, 36.8, 36.7, 36.7, 36.7], "O2Sat": [97.0, 99.0, 100.0, 100.0, 100.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.99, 0.99, 0.99, 1.27, 1.27, 1.27], "Platelets": [163.0, 163.0, 163.0, 150.0, 150.0, 150.0], "Bilirubin_total": [1.1, 1.1, 1.1, null, null, null], "WBC": [6.2, 6.2, 6.2, 5.3, 5.3, 5.3], "Glucose": [179.0, 179.0, 179.0, 206.0, 206.0, 206.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [17.0, 17.0, 17.0, 21.0, 21.0, 21.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S22
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.925}, "series": {"MAP": [81.0, 81.0, 85.0, 78.0, 78.0, 88.0], "SBP": [108.0, 108.0, 123.0, 109.0, 106.0, 124.0], "Resp": [16.0, 16.0, 21.0, 21.0, 24.0, 24.0], "HR": [104.0, 104.0, 103.0, 97.0, 97.0, 103.0], "Temp": [37.7, 37.7, 37.6, 37.6, 37.6, 37.6], "O2Sat": [98.0, 98.0, 98.0, 94.0, 93.0, 96.0], "Lactate": [1.21, 1.21, 1.21, 1.21, 1.21, 1.21], "Creatinine": [1.69, 1.69, 1.69, 1.69, 1.69, 1.69], "Platelets": [85.0, 85.0, 85.0, 85.0, 85.0, 85.0], "Bilirubin_total": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0], "WBC": [7.7, 7.7, 7.7, 7.7, 7.7, 7.7], "Glucose": [144.0, 144.0, 144.0, 144.0, 144.0, 144.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [57.0, 57.0, 57.0, 57.0, 57.0, 57.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S11
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.276}, "series": {"MAP": [124.0, 120.0, 102.0, 113.0, 108.0, 96.0], "SBP": [180.0, 172.0, 154.0, 158.0, 154.0, 148.0], "Resp": [20.0, 19.0, 23.0, 21.0, 17.0, 23.0], "HR": [92.0, 86.0, 90.0, 94.0, 92.0, 90.0], "Temp": [38.0, 38.0, 38.0, 38.0, 38.4, 36.8], "O2Sat": [95.0, 96.0, 94.0, 95.0, 95.0, 96.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.79, 0.79, 0.79, 0.79, 0.58, 0.58], "Platelets": [211.0, 211.0, 211.0, 211.0, 218.0, 218.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [14.8, 14.8, 14.8, 14.8, 12.0, 12.0], "Glucose": [114.0, 114.0, 114.0, 114.0, 116.0, 116.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [12.0, 12.0, 12.0, 12.0, 11.0, 11.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S34
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.103}, "series": {"MAP": [105.0, 97.0, 101.0, 107.0, 107.0, 85.5], "SBP": [138.0, 140.0, 132.0, 152.0, 152.0, 129.0], "Resp": [18.0, 14.0, 16.0, 18.5, 18.5, 7.5], "HR": [94.0, 92.0, 94.0, 122.5, 122.5, 81.0], "Temp": [37.2, 37.2, 37.2, 37.2, 37.2, 37.2], "O2Sat": [93.0, 95.0, 95.0, 96.0, 97.0, 95.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.89, 0.89, 0.89, 0.89, 0.76, 0.76], "Platelets": [166.0, 166.0, 166.0, 166.0, 171.0, 171.0], "Bilirubin_total": [1.1, 1.1, 1.1, 1.1, 1.4, 1.4], "WBC": [8.0, 8.0, 8.0, 8.0, 12.4, 12.4], "Glucose": [170.0, 170.0, 170.0, 170.0, 169.0, 174.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [22.0, 22.0, 22.0, 22.0, 19.0, 19.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S25
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.928}, "series": {"MAP": [86.0, 75.0, 78.0, 80.0, 86.0, 72.0], "SBP": [126.0, 105.0, 111.0, 106.0, 114.0, 106.0], "Resp": [23.0, 23.0, 23.0, 23.0, 23.0, 23.0], "HR": [124.0, 108.0, 110.0, 101.0, 109.0, 100.0], "Temp": [38.0, 38.0, 37.9, 37.9, 37.8, 37.8], "O2Sat": [97.0, 97.0, 98.0, 97.0, 97.0, 97.0], "Lactate": [1.42, 1.42, 1.42, 1.42, 1.42, 1.21], "Creatinine": [1.69, 1.69, 1.69, 1.69, 1.69, 1.69], "Platelets": [85.0, 85.0, 85.0, 85.0, 85.0, 85.0], "Bilirubin_total": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0], "WBC": [7.7, 7.7, 7.7, 7.7, 7.7, 7.7], "Glucose": [118.0, 118.0, 118.0, 118.0, 118.0, 144.0], "pH": [7.44, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [37.0, null, null, null, null, null], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [57.0, 57.0, 57.0, 57.0, 57.0, 57.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S13
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.172}, "series": {"MAP": [75.0, 75.0, 74.0, 71.0, 73.0, 70.0], "SBP": [111.0, 110.0, 109.0, 100.0, 105.0, 114.0], "Resp": [9.0, 17.0, 16.0, 17.0, 20.0, 22.0], "HR": [96.0, 99.0, 100.0, 109.0, 109.5, 115.0], "Temp": [37.3, 37.3, 37.3, 36.8, 36.8, 36.8], "O2Sat": [96.0, 96.0, 97.0, 94.0, 95.5, 94.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.59, 0.59, 0.59, 0.59, 0.59, 0.59], "Platelets": [221.0, 221.0, 221.0, 221.0, 221.0, 221.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [20.9, 20.9, 20.9, 20.9, 20.9, 20.9], "Glucose": [139.0, 139.0, 139.0, 139.0, 139.0, 139.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [10.0, 10.0, 10.0, 10.0, 10.0, 10.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S20
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.758}, "series": {"MAP": [68.0, 84.0, 74.0, 80.0, 82.0, 72.0], "SBP": [94.0, 122.0, 108.0, 116.0, 118.0, 106.0], "Resp": [22.0, 23.0, 17.0, 19.0, 24.0, 24.0], "HR": [92.0, 88.0, 88.0, 88.0, 86.0, 84.0], "Temp": [36.9, 36.9, 36.9, 37.6, 37.6, 37.6], "O2Sat": [98.0, 97.0, 98.0, 99.0, 98.0, 95.0], "Lactate": [2.31, 2.31, 2.31, 2.31, 2.31, 2.31], "Creatinine": [2.54, 2.54, 2.54, 2.54, 2.54, 3.87], "Platelets": [74.0, 74.0, 74.0, 74.0, 74.0, 80.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [19.0, 19.0, 19.0, 19.0, 19.0, 18.1], "Glucose": [125.0, 125.0, 125.0, 121.0, 121.0, 132.0], "pH": [7.37, 7.37, 7.37, 7.37, 7.37, 7.37], "HCO3": [null, null, null, null, null, null], "BaseExcess": [-4.1, -4.1, -4.1, -4.1, -4.1, -4.1], "PaCO2": [35.0, 35.0, 35.0, 35.0, 35.0, 35.0], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [25.0, 25.0, 25.0, 25.0, 25.0, 32.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S04
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.074}, "series": {"MAP": [97.0, 92.0, 85.0, 88.0, 92.0, 92.0], "SBP": [136.0, 134.0, 125.0, 130.0, 135.0, 132.0], "Resp": [24.0, 22.0, 19.0, 18.0, 19.0, 18.0], "HR": [86.0, 77.0, 70.0, 69.0, 77.0, 69.0], "Temp": [36.0, 36.0, 36.0, 36.0, 36.0, 36.0], "O2Sat": [98.0, 96.0, 94.0, 97.0, 98.0, 96.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [null, null, null, null, 1.2, 1.2], "Platelets": [null, null, null, null, 214.0, 214.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [null, null, null, null, 7.1, 7.1], "Glucose": [null, null, null, null, 102.0, 102.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [null, null, null, null, 17.0, 17.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S19
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.178}, "series": {"MAP": [68.5, 91.0, 95.5, 87.5, 87.5, 116.0], "SBP": [90.0, 121.0, 136.5, 121.0, 121.0, 142.0], "Resp": [22.0, 24.0, 22.0, 22.0, 22.0, 22.0], "HR": [73.0, 79.0, 81.0, 83.0, 83.0, 79.0], "Temp": [37.1, 36.6, 36.6, 36.6, 36.6, 36.6], "O2Sat": [100.0, 89.0, 93.5, 96.0, 96.0, 100.0], "Lactate": [2.03, 1.85, 1.85, 1.85, 1.85, 1.85], "Creatinine": [2.07, 2.07, 2.07, 2.07, 2.07, 2.07], "Platelets": [345.0, 345.0, 345.0, 345.0, 345.0, 345.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [17.4, 17.4, 17.4, 17.4, 17.4, 17.4], "Glucose": [138.0, 164.0, 164.0, 164.0, 164.0, 164.0], "pH": [7.43, 7.4, 7.4, 7.4, 7.4, 7.4], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [29.0, 34.0, 34.0, 34.0, 34.0, 34.0], "FiO2": [0.6, 0.5, 0.5, 0.5, 0.5, 0.5], "BUN": [27.0, 27.0, 27.0, 27.0, 27.0, 27.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S36
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.215}, "series": {"MAP": [90.0, 92.0, 98.5, 102.0, 102.0, 82.0], "SBP": [128.0, 134.0, 138.0, 110.0, 144.0, 122.0], "Resp": [19.0, 15.0, 16.0, 14.0, 16.0, 11.0], "HR": [72.0, 72.0, 70.0, 68.0, 76.0, 94.0], "Temp": [36.8, 36.8, 36.8, 36.9, 36.9, 36.9], "O2Sat": [97.0, 99.0, 97.0, 98.0, 100.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.72, 0.72, 0.72, 0.72, 0.72, 0.72], "Platelets": [385.0, 385.0, 385.0, 385.0, 385.0, 385.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [7.6, 7.6, 7.6, 7.6, 7.6, 7.6], "Glucose": [88.0, 88.0, 88.0, 88.0, 88.0, 88.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [2.0, 2.0, 2.0, 2.0, 2.0, 2.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S02
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.121}, "series": {"MAP": [104.0, 100.0, 93.0, 105.0, 97.0, 101.0], "SBP": [142.0, 129.0, 130.0, 138.0, 140.0, 132.0], "Resp": [4.0, 20.0, 6.0, 18.0, 14.0, 16.0], "HR": [72.0, 73.0, 76.0, 94.0, 92.0, 94.0], "Temp": [37.4, 37.4, 37.4, 37.2, 37.2, 37.2], "O2Sat": [95.0, 98.0, 97.0, 93.0, 95.0, 95.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.89, 0.89, 0.89, 0.89, 0.89, 0.89], "Platelets": [166.0, 166.0, 166.0, 166.0, 166.0, 166.0], "Bilirubin_total": [1.1, 1.1, 1.1, 1.1, 1.1, 1.1], "WBC": [8.0, 8.0, 8.0, 8.0, 8.0, 8.0], "Glucose": [199.0, 199.0, 199.0, 170.0, 170.0, 170.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [22.0, 22.0, 22.0, 22.0, 22.0, 22.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S06
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.148}, "series": {"MAP": [86.0, 97.0, 95.0, 77.5, 90.0, 90.0], "SBP": [95.0, 106.0, 104.0, 93.0, 116.0, 116.0], "Resp": [23.0, 24.0, 24.0, 18.5, 12.0, 12.0], "HR": [80.0, 90.0, 86.0, 80.5, 88.0, 88.0], "Temp": [38.6, 38.5, 37.8, 37.6, 38.0, 38.0], "O2Sat": [100.0, 100.0, 99.0, 100.0, 100.0, 100.0], "Lactate": [3.01, 3.01, 3.01, 3.01, 3.01, 3.01], "Creatinine": [1.1, 1.1, 1.1, 1.1, 1.35, 1.35], "Platelets": [113.0, 113.0, 113.0, 113.0, 69.0, 69.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [11.3, 11.3, 11.3, 11.3, 10.6, 10.6], "Glucose": [139.0, 146.0, 130.0, 136.0, 127.5, 101.0], "pH": [7.46, 7.46, 7.46, 7.46, 7.46, 7.46], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [38.3, 38.3, 38.3, 38.3, 38.3, 38.3], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [13.0, 13.0, 13.0, 13.0, 26.0, 26.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S30
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.169}, "series": {"MAP": [76.0, 80.0, 66.0, 64.0, 64.5, 65.5], "SBP": [140.0, 138.0, 129.5, 119.0, 125.5, 141.5], "Resp": [16.0, 16.0, 21.0, 21.0, 22.0, 21.0], "HR": [94.0, 91.0, 96.5, 100.0, 97.0, 96.0], "Temp": [37.7, 37.7, 37.7, 37.7, 37.7, 37.7], "O2Sat": [100.0, 100.0, 96.5, 94.5, 98.5, 96.5], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.65, 0.65, 0.65, 0.65, 0.65, 0.65], "Platelets": [340.0, 340.0, 340.0, 340.0, 340.0, 340.0], "Bilirubin_total": [2.1, 2.1, 2.1, 2.1, 2.1, 2.1], "WBC": [16.2, 16.2, 16.2, 16.2, 16.2, 16.2], "Glucose": [94.0, 94.0, 94.0, 94.0, 94.0, 94.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [6.0, 6.0, 6.0, 6.0, 6.0, 6.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S40
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.984}, "series": {"MAP": [83.0, 83.0, 80.0, 69.0, 67.0, 67.0], "SBP": [109.0, 109.0, 105.0, 90.0, 88.0, 88.0], "Resp": [34.0, 34.0, 33.0, 33.0, 33.0, 33.0], "HR": [112.0, 113.0, 110.0, 106.0, 107.0, 105.0], "Temp": [37.2, 37.2, 37.4, 37.4, 37.4, 37.4], "O2Sat": [96.0, 96.0, 96.0, 96.0, 98.0, 96.0], "Lactate": [1.05, 1.05, 1.05, 1.05, 1.05, 1.05], "Creatinine": [2.07, 2.07, 2.07, 2.07, 2.07, 2.07], "Platelets": [211.0, 211.0, 211.0, 211.0, 211.0, 211.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [19.1, 19.1, 19.1, 19.1, 19.1, 19.1], "Glucose": [109.0, 109.0, 109.0, 109.0, 109.0, 109.0], "pH": [7.31, 7.31, 7.31, 7.31, 7.31, 7.31], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [47.0, 47.0, 47.0, 47.0, 47.0, 47.0], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [94.0, 94.0, 94.0, 94.0, 94.0, 94.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S26
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.752}, "series": {"MAP": [120.0, 118.0, 108.0, 104.0, 132.0, 74.0], "SBP": [214.0, 212.0, 198.0, 180.0, 139.0, 142.0], "Resp": [17.0, 18.0, 22.0, 22.0, 20.0, 30.0], "HR": [80.0, 90.0, 94.0, 92.0, 102.0, 110.0], "Temp": [37.5, 37.5, 37.5, 37.5, 38.9, 38.9], "O2Sat": [95.5, 96.0, 97.0, 95.0, 95.0, 95.5], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.02, 1.02, 1.02, 1.02, 1.02, 1.02], "Platelets": [202.0, 202.0, 202.0, 202.0, 202.0, 202.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [10.4, 10.4, 10.4, 10.4, 10.4, 10.4], "Glucose": [215.0, 122.0, 122.0, 122.0, 122.0, 166.0], "pH": [7.44, 7.44, 7.44, null, 7.54, 7.54], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [35.0, 35.0, 35.0, null, 31.0, 31.0], "FiO2": [0.5, 0.5, 0.5, null, 0.4, 0.4], "BUN": [26.0, 26.0, 26.0, 26.0, 26.0, 26.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S32
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.973}, "series": {"MAP": [79.0, 87.0, 84.0, 87.0, 75.0, 80.0], "SBP": [102.0, 112.0, 108.0, 110.0, 96.0, 102.0], "Resp": [29.0, 27.0, 28.0, 30.0, 31.0, 28.0], "HR": [106.0, 109.0, 106.0, 110.0, 109.0, 109.0], "Temp": [37.3, 37.3, 37.3, 37.3, 37.3, 37.2], "O2Sat": [94.0, 96.0, 97.5, 98.0, 94.0, 95.0], "Lactate": [1.05, 1.05, 1.05, 1.05, 1.05, 1.05], "Creatinine": [2.07, 2.07, 2.07, 2.07, 2.07, 2.07], "Platelets": [211.0, 211.0, 211.0, 211.0, 211.0, 211.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [19.1, 19.1, 19.1, 19.1, 19.1, 19.1], "Glucose": [109.0, 109.0, 109.0, 109.0, 109.0, 109.0], "pH": [7.31, 7.31, 7.31, 7.31, 7.31, 7.31], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [47.0, 47.0, 47.0, 47.0, 47.0, 47.0], "FiO2": [0.4, 0.4, 0.4, 0.4, 0.4, 0.4], "BUN": [94.0, 94.0, 94.0, 94.0, 94.0, 94.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S37
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.146}, "series": {"MAP": [106.0, 108.0, 106.0, 110.0, 107.0, 119.0], "SBP": [156.0, 152.0, 175.0, 143.0, 169.0, 162.0], "Resp": [15.0, 18.0, 19.0, 12.0, 14.0, 15.0], "HR": [84.0, 84.0, 96.0, 88.0, 103.0, 90.0], "Temp": [36.4, 36.4, 36.5, 36.5, 36.5, 36.5], "O2Sat": [97.0, 98.0, 98.0, 98.0, 97.0, 97.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [0.79, 0.79, 0.79, 0.79, 0.79, 0.79], "Platelets": [211.0, 211.0, 211.0, 211.0, 211.0, 211.0], "Bilirubin_total": [null, null, null, null, null, null], "WBC": [14.8, 14.8, 14.8, 14.8, 14.8, 14.8], "Glucose": [119.0, 119.0, 114.0, 114.0, 114.0, 114.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [12.0, 12.0, 12.0, 12.0, 12.0, 12.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S03
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.062}, "series": {"MAP": [83.0, 95.0, 99.0, 103.0, 104.0, 102.0], "SBP": [114.0, 128.0, 132.0, 142.0, 146.0, 140.0], "Resp": [12.0, 13.0, 12.0, 14.0, 22.0, 21.0], "HR": [67.0, 67.0, 59.0, 60.0, 59.0, 64.0], "Temp": [37.3, 36.6, 36.6, 36.6, 36.2, 36.2], "O2Sat": [100.0, 100.0, 100.0, 100.0, 100.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.09, 1.09, 1.09, 1.09, 1.09, 1.09], "Platelets": [283.0, 283.0, 283.0, 283.0, 283.0, 283.0], "Bilirubin_total": [0.7, 0.7, 0.7, 0.7, 0.7, 0.7], "WBC": [15.6, 15.6, 15.6, 15.6, 15.6, 15.6], "Glucose": [152.0, 144.0, 144.0, 144.0, 167.0, 167.0], "pH": [null, null, null, null, null, null], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, null, null, null, null, null], "FiO2": [null, null, null, null, null, null], "BUN": [10.0, 10.0, 10.0, 10.0, 10.0, 10.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```

---
## Tình huống S05
```json
{"source": "ICU patient (PhysioNet 2019, hourly, last measured value carried forward ≤24h)", "as_of": "T", "model": {"name": "logreg_sepsis_bal", "p_sepsis": 0.339}, "series": {"MAP": [68.0, 79.0, 79.0, 84.5, 87.0, 86.0], "SBP": [97.0, 110.0, 114.5, 121.5, 125.0, 121.5], "Resp": [17.0, 17.0, 16.0, 16.0, 16.5, 16.5], "HR": [67.0, 62.0, 66.0, 71.0, 73.0, 72.5], "Temp": [35.45, 35.45, 35.7, 35.7, 35.8, 35.95], "O2Sat": [100.0, 100.0, 100.0, 100.0, 100.0, 100.0], "Lactate": [null, null, null, null, null, null], "Creatinine": [1.9, 1.9, 1.9, 1.9, 1.9, 1.81], "Platelets": [50.0, 50.0, 50.0, 50.0, 50.0, 47.0], "Bilirubin_total": [1.1, 1.1, 1.1, 1.1, 1.1, 1.5], "WBC": [16.7, 16.7, 16.7, 16.7, 16.7, 17.1], "Glucose": [111.0, 111.0, 111.0, 111.0, 111.0, 132.0], "pH": [null, 7.33, 7.33, 7.33, 7.33, 7.33], "HCO3": [null, null, null, null, null, null], "BaseExcess": [null, null, null, null, null, null], "PaCO2": [null, 42.0, 42.0, 42.0, 42.0, 42.0], "FiO2": [null, 0.3, 0.3, 0.3, 0.3, 0.3], "BUN": [27.0, 27.0, 27.0, 27.0, 27.0, 26.0]}, "index": ["T-5", "T-4", "T-3", "T-2", "T-1", "T"]}
```