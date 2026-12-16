# Bộ đề H9 (sepsis) — bạn là Agent B (bác sĩ hồi sức tích cực)
Mỗi tình huống, Agent A gửi cho bạn MỘT bảng CSV chuỗi thời gian mô tả trạng thái tới thời điểm T (ô trống = thiếu số liệu).
Chỉ dùng thông tin trong bảng. Trả lời từng tình huống độc lập.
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
## Tình huống S28
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.634
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,63,82.5,14,101,38.5,99,,0.6,359,0.7,11.4,133,,,,,,4
T-4,71,97,22,104,38.5,100,,0.6,359,0.7,11.4,133,,,,,,4
T-3,71,87,20,113,38.5,99,0.87,0.6,359,0.7,11.4,133,,,,,0.21,4
T-2,59,80,21,108,38.5,99,0.87,0.6,359,0.7,11.4,133,,,,,0.21,4
T-1,76,96,18,109,38.5,99,0.87,0.6,359,0.7,11.4,133,,,,,0.21,4
T,64,86,19,109,38.5,98,0.87,0.6,359,0.7,11.4,133,,,,,0.21,4
```

---
## Tình huống S20
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.758
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,68,94,22,92,36.9,98,2.31,2.54,74,,19,125,7.37,,-4.1,35,0.4,25
T-4,84,122,23,88,36.9,97,2.31,2.54,74,,19,125,7.37,,-4.1,35,0.4,25
T-3,74,108,17,88,36.9,98,2.31,2.54,74,,19,125,7.37,,-4.1,35,0.4,25
T-2,80,116,19,88,37.6,99,2.31,2.54,74,,19,121,7.37,,-4.1,35,0.4,25
T-1,82,118,24,86,37.6,98,2.31,2.54,74,,19,121,7.37,,-4.1,35,0.4,25
T,72,106,24,84,37.6,95,2.31,3.87,80,,18.1,132,7.37,,-4.1,35,0.4,32
```

---
## Tình huống S15
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.181
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,70,94,19,81,37,100,1.33,0.66,322,,16.8,115,7.33,,,51,1,14
T-4,74,97,17,89,36.9,99,1.33,0.66,322,,16.8,115,7.33,,,51,1,14
T-3,72,94,17,89,37,100,1.33,0.66,322,,16.8,115,7.33,,,51,1,14
T-2,68,93,20,89,37,98,1.33,0.66,322,,16.8,115,7.33,,,51,1,14
T-1,76,104,17,97,37,100,1.33,0.66,322,,16.8,115,7.33,,,51,1,14
T,71,97,17,89,37,100,,0.66,322,,16.8,115,,,,,,14
```

---
## Tình huống S21
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.14
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,75,110,15,70,36.8,97,,0.99,163,1.1,6.2,179,,,,,,17
T-4,86,122,16,75,36.8,99,,0.99,163,1.1,6.2,179,,,,,,17
T-3,80,118,16,85,36.8,100,,0.99,163,1.1,6.2,179,,,,,,17
T-2,83,120,16,86,36.7,100,,1.27,150,,5.3,206,,,,,,21
T-1,79,114,16,84,36.7,100,,1.27,150,,5.3,206,,,,,,21
T,84,124,17,91,36.7,100,,1.27,150,,5.3,206,,,,,,21
```

---
## Tình huống S24
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.446
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,90.5,136.5,30,121.5,38.7,86.5,3.95,1.64,902,5.6,20.4,92,7.16,,,81,1,48
T-4,98,157,30,121,38.85,90,3.95,1.64,902,5.6,20.4,92,7.16,,,81,1,48
T-3,102,139,30,119,38.9,91,2.14,1.64,902,5.6,20.4,30,7.21,,,68,1,48
T-2,102,139,30,119,38.9,92,2.14,1.64,902,5.6,20.4,74,7.21,,,68,1,48
T-1,104,177,30,117,38.9,87.5,2.71,1.64,902,5.6,20.4,103,7.24,,,71,1,48
T,104,168,30,115,38.7,88,2.71,1.64,902,5.6,20.4,43,7.24,,,71,1,48
```

---
## Tình huống S07
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.118
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,85,126,18,55,36.4,96,,1.09,190,,5.3,99,,,,,,18
T-4,94,135,18,53,36.4,95,,1.09,190,,5.3,99,,,,,,18
T-3,111,170,18,59,36.8,94,,1.09,191,0.6,6.6,99,,,,,,18
T-2,105,158,18,59,36.8,97,,1.09,191,0.6,6.6,99,,,,,,18
T-1,99,155,18,63,36.8,95,,1.09,191,0.6,6.6,99,,,,,,18
T,94,139,18,66,36.8,95,,1.09,191,0.6,6.6,99,,,,,,18
```

---
## Tình huống S18
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.788
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,101,154,28,89,37.2,95,,0.41,406,,12.2,96,,,,,,13
T-4,113,166,28,115,37.2,92,,0.41,406,,12.2,96,,,,,,13
T-3,113,156,24,89,36.4,94,,0.41,406,,12.2,96,,,,,,13
T-2,113,156,24,89,36.4,94,,0.41,406,,12.2,96,,,,,,13
T-1,113,156,24,89,36.4,94,1.1,0.41,406,,12.2,96,,27.6,,44,,13
T,113,156,24,89,36.4,94,1.1,0.41,406,,12.2,96,,27.6,,44,,13
```

---
## Tình huống S22
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.925
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,81,108,16,104,37.7,98,1.21,1.69,85,1,7.7,144,,,,,0.4,57
T-4,81,108,16,104,37.7,98,1.21,1.69,85,1,7.7,144,,,,,0.4,57
T-3,85,123,21,103,37.6,98,1.21,1.69,85,1,7.7,144,,,,,0.4,57
T-2,78,109,21,97,37.6,94,1.21,1.69,85,1,7.7,144,,,,,0.4,57
T-1,78,106,24,97,37.6,93,1.21,1.69,85,1,7.7,144,,,,,0.4,57
T,88,124,24,103,37.6,96,1.21,1.69,85,1,7.7,144,,,,,0.4,57
```

---
## Tình huống S12
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.217
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,74,130,14,91.5,37.1,100,,0.83,282,0.8,6.8,109,,,,,,16
T-4,68,115,15,93,37.1,100,,0.83,282,0.8,6.8,109,,,,,,16
T-3,58,101,20,87,36.8,94,,0.83,282,0.8,6.8,109,,,,,,16
T-2,61,102,20,93.5,37.1,100,,0.83,282,0.8,6.8,109,,,,,,16
T-1,65,111,24,88,37,100,,0.83,282,0.8,6.8,109,,,,,,16
T,69.5,122,24,90.5,37,97,,0.86,282,,6.8,134,,,,,,17
```

---
## Tình huống S19
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.178
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,68.5,90,22,73,37.1,100,2.03,2.07,345,,17.4,138,7.43,,,29,0.6,27
T-4,91,121,24,79,36.6,89,1.85,2.07,345,,17.4,164,7.4,,,34,0.5,27
T-3,95.5,136.5,22,81,36.6,93.5,1.85,2.07,345,,17.4,164,7.4,,,34,0.5,27
T-2,87.5,121,22,83,36.6,96,1.85,2.07,345,,17.4,164,7.4,,,34,0.5,27
T-1,87.5,121,22,83,36.6,96,1.85,2.07,345,,17.4,164,7.4,,,34,0.5,27
T,116,142,22,79,36.6,100,1.85,2.07,345,,17.4,164,7.4,,,34,0.5,27
```

---
## Tình huống S37
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.146
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,106,156,15,84,36.4,97,,0.79,211,,14.8,119,,,,,,12
T-4,108,152,18,84,36.4,98,,0.79,211,,14.8,119,,,,,,12
T-3,106,175,19,96,36.5,98,,0.79,211,,14.8,114,,,,,,12
T-2,110,143,12,88,36.5,98,,0.79,211,,14.8,114,,,,,,12
T-1,107,169,14,103,36.5,97,,0.79,211,,14.8,114,,,,,,12
T,119,162,15,90,36.5,97,,0.79,211,,14.8,114,,,,,,12
```

---
## Tình huống S10
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.463
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,94,161,17,108,36.6,94,1.22,0.98,223,1.1,11.8,130,7.43,,1.1,39,0.5,11
T-4,94,161,17,108,36.6,94,1.22,0.98,223,1.1,11.8,130,7.43,,1.1,39,0.5,11
T-3,130,192,15,90,36.7,98,1.22,0.98,223,1.1,11.8,131,7.43,,1.1,39,0.5,11
T-2,128,197,16,92,36.7,97,1.22,0.98,209,1,11.2,139,7.43,,1.1,39,0.5,12
T-1,116,174,16,85,36.7,97,1.22,0.98,209,1,11.2,139,7.43,,1.1,39,0.5,12
T,108,173,19,92,36.7,96,1.22,0.98,209,1,11.2,139,7.43,,1.1,39,0.5,12
```

---
## Tình huống S38
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.2
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,76,112,17,83,36.8,95,,,,,,288,,,,,,
T-4,82,119,17,82,36.8,92,,,,,,288,,,,,,
T-3,64,92,17,78,36.8,96,,,,,,288,,,,,,
T-2,85,125,10,82,36.6,95,,,,,,288,,,,,,
T-1,83,116,10,77,36.6,98,,,,,,288,,,,,,
T,78,116,17,86,36.6,97,,,,,,220,,,,,,
```

---
## Tình huống S30
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.169
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,76,140,16,94,37.7,100,,0.65,340,2.1,16.2,94,,,,,,6
T-4,80,138,16,91,37.7,100,,0.65,340,2.1,16.2,94,,,,,,6
T-3,66,129.5,21,96.5,37.7,96.5,,0.65,340,2.1,16.2,94,,,,,,6
T-2,64,119,21,100,37.7,94.5,,0.65,340,2.1,16.2,94,,,,,,6
T-1,64.5,125.5,22,97,37.7,98.5,,0.65,340,2.1,16.2,94,,,,,,6
T,65.5,141.5,21,96,37.7,96.5,,0.65,340,2.1,16.2,94,,,,,,6
```

---
## Tình huống S02
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.121
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,104,142,4,72,37.4,95,,0.89,166,1.1,8,199,,,,,,22
T-4,100,129,20,73,37.4,98,,0.89,166,1.1,8,199,,,,,,22
T-3,93,130,6,76,37.4,97,,0.89,166,1.1,8,199,,,,,,22
T-2,105,138,18,94,37.2,93,,0.89,166,1.1,8,170,,,,,,22
T-1,97,140,14,92,37.2,95,,0.89,166,1.1,8,170,,,,,,22
T,101,132,16,94,37.2,95,,0.89,166,1.1,8,170,,,,,,22
```

---
## Tình huống S36
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.215
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,90,128,19,72,36.8,97,,0.72,385,,7.6,88,,,,,,2
T-4,92,134,15,72,36.8,99,,0.72,385,,7.6,88,,,,,,2
T-3,98.5,138,16,70,36.8,97,,0.72,385,,7.6,88,,,,,,2
T-2,102,110,14,68,36.9,98,,0.72,385,,7.6,88,,,,,,2
T-1,102,144,16,76,36.9,100,,0.72,385,,7.6,88,,,,,,2
T,82,122,11,94,36.9,97,,0.72,385,,7.6,88,,,,,,2
```

---
## Tình huống S32
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.973
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,79,102,29,106,37.3,94,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-4,87,112,27,109,37.3,96,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-3,84,108,28,106,37.3,97.5,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-2,87,110,30,110,37.3,98,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-1,75,96,31,109,37.3,94,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T,80,102,28,109,37.2,95,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
```

---
## Tình huống S11
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.276
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,124,180,20,92,38,95,,0.79,211,,14.8,114,,,,,,12
T-4,120,172,19,86,38,96,,0.79,211,,14.8,114,,,,,,12
T-3,102,154,23,90,38,94,,0.79,211,,14.8,114,,,,,,12
T-2,113,158,21,94,38,95,,0.79,211,,14.8,114,,,,,,12
T-1,108,154,17,92,38.4,95,,0.58,218,,12,116,,,,,,11
T,96,148,23,90,36.8,96,,0.58,218,,12,116,,,,,,11
```

---
## Tình huống S16
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.123
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,95,131,,98,37.1,95,,1.28,89,1.4,9.7,135,,,,,,19
T-4,95,131,,98,37.1,95,,1.28,89,1.4,9.7,135,,,,,,19
T-3,92,125,28,94,36.9,95,,1.28,89,1.4,9.7,135,,,,,,19
T-2,102,121,17,100,36.9,98,,1.28,89,1.4,9.7,135,,,,,,19
T-1,91,130,22,98,36.9,97,,1.28,89,1.4,9.7,135,,,,,,19
T,80,140,24,99,36.9,98,,1.28,89,1.4,9.7,135,,,,,,19
```

---
## Tình huống S08
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.056
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,,120,18,56,36.5,99,,,,,,136,,,,,,
T-4,74,104,18,58,35.3,97,,,,,,136,,,,,,
T-3,74,104,18,58,35.3,97,,0.77,265,,8.2,84,,,,,,10
T-2,74,104,18,58,35.3,97,,0.77,265,,8.2,84,,,,,,10
T-1,74,104,18,58,35.3,97,,0.77,265,,8.2,84,,,,,,10
T,96,131,16,62,35.8,99,,0.77,265,,8.2,93,,,,,,10
```

---
## Tình huống S29
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.105
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,70,139,19,65,37.7,95,,,,,,120,,,,,,
T-4,82,159,20,80,37.75,95.5,,,,,,120,,,,,,
T-3,84,158,25.5,76.5,37.8,94.5,,0.9,103,,8.7,69.5,,,,,,7
T-2,83,149,25,88,37.8,99,,0.9,103,,8.7,69.5,,,,,,7
T-1,75,144,17,85,37.8,98,,0.9,103,,8.7,69.5,,,,,,7
T,87,161.5,20,86.5,37.7,99,,0.9,103,,8.7,69.5,,,,,,7
```

---
## Tình huống S35
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.055
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,62,104,25,100,37,94.5,,0.64,161,0.7,22.1,109,7.15,,,,0.35,14
T-4,89,112,31,108,37,94,,0.64,161,0.7,22.1,109,7.15,,,,0.35,14
T-3,65,96,30,106,37,94,,0.64,161,0.7,22.1,109,7.15,,,,0.35,14
T-2,83,107,19,92,37,96,,0.64,161,0.7,22.1,109,7.15,,,,0.35,14
T-1,89,119,18,104,37,95,,0.64,161,0.7,22.1,109,7.15,,,,0.35,14
T,110,144,35,111,36.5,94,,0.64,161,0.7,22.1,109,7.15,,,,0.35,14
```

---
## Tình huống S34
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.103
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,105,138,18,94,37.2,93,,0.89,166,1.1,8,170,,,,,,22
T-4,97,140,14,92,37.2,95,,0.89,166,1.1,8,170,,,,,,22
T-3,101,132,16,94,37.2,95,,0.89,166,1.1,8,170,,,,,,22
T-2,107,152,18.5,122.5,37.2,96,,0.89,166,1.1,8,170,,,,,,22
T-1,107,152,18.5,122.5,37.2,97,,0.76,171,1.4,12.4,169,,,,,,19
T,85.5,129,7.5,81,37.2,95,,0.76,171,1.4,12.4,174,,,,,,19
```

---
## Tình huống S05
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.339
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,68,97,17,67,35.45,100,,1.9,50,1.1,16.7,111,,,,,,27
T-4,79,110,17,62,35.45,100,,1.9,50,1.1,16.7,111,7.33,,,42,0.3,27
T-3,79,114.5,16,66,35.7,100,,1.9,50,1.1,16.7,111,7.33,,,42,0.3,27
T-2,84.5,121.5,16,71,35.7,100,,1.9,50,1.1,16.7,111,7.33,,,42,0.3,27
T-1,87,125,16.5,73,35.8,100,,1.9,50,1.1,16.7,111,7.33,,,42,0.3,27
T,86,121.5,16.5,72.5,35.95,100,,1.81,47,1.5,17.1,132,7.33,,,42,0.3,26
```

---
## Tình huống S06
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.148
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,86,95,23,80,38.6,100,3.01,1.1,113,,11.3,139,7.46,,,38.3,0.4,13
T-4,97,106,24,90,38.5,100,3.01,1.1,113,,11.3,146,7.46,,,38.3,0.4,13
T-3,95,104,24,86,37.8,99,3.01,1.1,113,,11.3,130,7.46,,,38.3,0.4,13
T-2,77.5,93,18.5,80.5,37.6,100,3.01,1.1,113,,11.3,136,7.46,,,38.3,0.4,13
T-1,90,116,12,88,38,100,3.01,1.35,69,,10.6,127.5,7.46,,,38.3,0.4,26
T,90,116,12,88,38,100,3.01,1.35,69,,10.6,101,7.46,,,38.3,0.4,26
```

---
## Tình huống S25
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.928
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,86,126,23,124,38,97,1.42,1.69,85,1,7.7,118,7.44,,,37,0.4,57
T-4,75,105,23,108,38,97,1.42,1.69,85,1,7.7,118,,,,,0.4,57
T-3,78,111,23,110,37.9,98,1.42,1.69,85,1,7.7,118,,,,,0.4,57
T-2,80,106,23,101,37.9,97,1.42,1.69,85,1,7.7,118,,,,,0.4,57
T-1,86,114,23,109,37.8,97,1.42,1.69,85,1,7.7,118,,,,,0.4,57
T,72,106,23,100,37.8,97,1.21,1.69,85,1,7.7,144,,,,,0.4,57
```

---
## Tình huống S23
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.617
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,130,192,21,116,38.6,94,,1.01,270,,16,152,7.38,,,40,0.4,17
T-4,116,190,21,118,38.6,95,,1.01,270,,16,152,7.38,,,40,0.4,17
T-3,116,190,24,116,38.9,95,,1.01,270,,16,135,7.38,,,40,0.4,17
T-2,114,185,24,120,38.9,96,,1.01,270,,16,135,7.38,,,40,0.4,17
T-1,124,179,24,118,38.9,94,,1.01,270,,16,135,7.38,,,40,0.4,17
T,124,179,24,118,38.9,94,,1.01,270,,16,135,7.38,,,40,0.4,17
```

---
## Tình huống S31
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.125
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,105,141,16.5,68.5,36.9,95,,1.18,238,0.3,15.8,241,,,,,,19
T-4,86,135,16,67,36.9,96.5,,1.18,238,0.3,15.8,241,,,,,,19
T-3,99,131,17.5,76.5,36.9,96,,1.18,238,0.3,15.8,241,7.31,,,58,0.28,19
T-2,89,122,17,72,36.9,94,,1.18,238,0.3,15.8,205,7.31,,,58,0.28,19
T-1,102,139,15,76,37.3,95,,1.18,238,0.3,15.8,205,7.31,,,58,0.28,19
T,102,136,17,64,37.3,95.5,,1.18,238,0.3,15.8,205,7.31,,,58,0.28,19
```

---
## Tình huống S33
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.37
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,76,104,18,97,37.2,98,,2.63,246,,3.2,114,,,,,,48
T-4,75,103,18,93,37.2,98,,2.63,246,,3.2,114,,,,,,48
T-3,77.5,105.5,19,101,37.2,97.5,,2.63,246,,3.2,114,,,,,,48
T-2,84,114,20,97,37.2,97,,2.63,246,,3.2,85,,,,,,48
T-1,77.5,105.5,22,93,37.2,98,,2.63,246,,3.2,85,,,,,,48
T,80,116,23,98,36.8,99,,2.63,246,,3.2,85,,,,,,48
```

---
## Tình huống S01
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.062
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,80,122,,74,36.1,99,,0.67,190,,14.6,136,7.4,,,32,0.3,4
T-4,80,126,,72,36.3,100,,0.67,190,,14.6,136,7.4,,,32,0.3,4
T-3,76,124,,82,36.3,99,,0.67,190,,14.6,150,7.4,,,32,0.3,4
T-2,86,136,,80,36.3,100,,0.67,190,,14.6,150,7.4,,,32,0.3,4
T-1,86,134,,80,36.3,99,,0.62,191,0.5,11.9,153,7.4,,,32,0.3,7
T,92,144,,84,36.8,99.5,,0.62,191,0.5,11.9,153,7.4,,,32,0.3,7
```

---
## Tình huống S03
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.062
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,83,114,12,67,37.3,100,,1.09,283,0.7,15.6,152,,,,,,10
T-4,95,128,13,67,36.6,100,,1.09,283,0.7,15.6,144,,,,,,10
T-3,99,132,12,59,36.6,100,,1.09,283,0.7,15.6,144,,,,,,10
T-2,103,142,14,60,36.6,100,,1.09,283,0.7,15.6,144,,,,,,10
T-1,104,146,22,59,36.2,100,,1.09,283,0.7,15.6,167,,,,,,10
T,102,140,21,64,36.2,100,,1.09,283,0.7,15.6,167,,,,,,10
```

---
## Tình huống S14
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.631
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,59,123,32,79,36.5,100,,,,,,,,,,,,
T-4,62,124,28,80,36.5,99,,,,,,,,,,,,
T-3,67,116,30,86,36.6,96,,,,,,,,,,,,
T-2,73,118,28,85,36.6,98,,,,,,,,,,,,
T-1,65,120,29,83,36.6,100,,,,,,,,,,,,
T,69,120,28,79,36.6,98,,,,,,,,,,,,
```

---
## Tình huống S27
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.545
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,96,140,32,72,38,97,,0.68,338,,20.4,118,,,,,,4
T-4,106,142,28,116,38,98,,0.68,338,,20.4,118,,,,,,4
T-3,110,140,21,108,38,99,,0.68,338,,20.4,118,,,,,,4
T-2,90,96,23,96,38,98,,0.68,338,,20.4,118,,,,,,4
T-1,96,110,26,76,38.4,98,,0.49,391,,25.7,155,,,,,,2
T,92,122,23,76,38.4,99,,0.49,391,,25.7,155,,,,,,2
```

---
## Tình huống S13
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.172
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,75,111,9,96,37.3,96,,0.59,221,,20.9,139,,,,,,10
T-4,75,110,17,99,37.3,96,,0.59,221,,20.9,139,,,,,,10
T-3,74,109,16,100,37.3,97,,0.59,221,,20.9,139,,,,,,10
T-2,71,100,17,109,36.8,94,,0.59,221,,20.9,139,,,,,,10
T-1,73,105,20,109.5,36.8,95.5,,0.59,221,,20.9,139,,,,,,10
T,70,114,22,115,36.8,94,,0.59,221,,20.9,139,,,,,,10
```

---
## Tình huống S39
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.145
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,91,146,16,84,36.3,97,,0.6,350,,17.4,160,,,,,,10
T-4,104,157,16,84,36.3,97,,0.6,350,,17.4,160,,,,,,10
T-3,81,98,20,75,36.3,98,,0.6,350,,17.4,160,,,,,,10
T-2,85,124,17,83,36.3,99,,0.6,350,,17.4,132,,,,,,10
T-1,90,122,16,82,36.7,99,,0.6,350,,17.4,132,,,,,,10
T,90,122,22,86,36.7,99,,0.6,350,,17.4,132,,,,,,10
```

---
## Tình huống S40
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.984
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,83,109,34,112,37.2,96,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-4,83,109,34,113,37.2,96,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-3,80,105,33,110,37.4,96,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-2,69,90,33,106,37.4,96,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T-1,67,88,33,107,37.4,98,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
T,67,88,33,105,37.4,96,1.05,2.07,211,,19.1,109,7.31,,,47,0.4,94
```

---
## Tình huống S04
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.074
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,97,136,24,86,36,98,,,,,,,,,,,,
T-4,92,134,22,77,36,96,,,,,,,,,,,,
T-3,85,125,19,70,36,94,,,,,,,,,,,,
T-2,88,130,18,69,36,97,,,,,,,,,,,,
T-1,92,135,19,77,36,98,,1.2,214,,7.1,102,,,,,,17
T,92,132,18,69,36,96,,1.2,214,,7.1,102,,,,,,17
```

---
## Tình huống S09
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.116
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,91,145,19,100,36.3,98,,0.84,406,0.7,11.3,111,,,,,,16
T-4,86,132,15,96,36.3,98,,0.84,406,0.7,11.3,111,,,,,,16
T-3,86,123,16,92,36.3,98,,0.84,406,0.7,11.3,111,,,,,,16
T-2,81,119,10,92,36.3,99,,0.84,406,0.7,11.3,111,,,,,,16
T-1,81,119,10,92,36.3,99,,0.84,406,0.7,11.3,111,,,,,,16
T,80.5,129,14,94,36.4,98.5,,0.84,406,0.7,11.3,107,,,,,,16
```

---
## Tình huống S17
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.516
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,100,172,16,74,36.8,99,,1.02,202,,10.4,215,7.44,,,35,0.5,26
T-4,120,214,17,80,37.5,95.5,,1.02,202,,10.4,215,7.44,,,35,0.5,26
T-3,118,212,18,90,37.5,96,,1.02,202,,10.4,122,7.44,,,35,0.5,26
T-2,108,198,22,94,37.5,97,,1.02,202,,10.4,122,7.44,,,35,0.5,26
T-1,104,180,22,92,37.5,95,,1.02,202,,10.4,122,,,,,,26
T,132,139,20,102,38.9,95,,1.02,202,,10.4,122,7.54,,,31,0.4,26
```

---
## Tình huống S26
```csv
source: ICU patient (PhysioNet 2019, hourly, carried <=24h) | model: logreg_sepsis_bal, p_sepsis=0.752
t,MAP,SBP,Resp,HR,Temp,O2Sat,Lactate,Creatinine,Platelets,Bilirubin_total,WBC,Glucose,pH,HCO3,BaseExcess,PaCO2,FiO2,BUN
T-5,120,214,17,80,37.5,95.5,,1.02,202,,10.4,215,7.44,,,35,0.5,26
T-4,118,212,18,90,37.5,96,,1.02,202,,10.4,122,7.44,,,35,0.5,26
T-3,108,198,22,94,37.5,97,,1.02,202,,10.4,122,7.44,,,35,0.5,26
T-2,104,180,22,92,37.5,95,,1.02,202,,10.4,122,,,,,,26
T-1,132,139,20,102,38.9,95,,1.02,202,,10.4,122,7.54,,,31,0.4,26
T,74,142,30,110,38.9,95.5,,1.02,202,,10.4,166,7.54,,,31,0.4,26
```