# H10 Benchmark (sepsis) — You are Agent B (ICU critical care specialist agent)
For each case, Agent A sends ONE ICSP v0.7 compact alias-compressed JSON packet (use the alias dictionary below).
Use ONLY information inside each case payload. Answer each case independently.
Return ONE raw JSON array `[...]`, each item: {"case":"Sxx","A1":"yes|no|unknown","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}
Note: C1 MUST be on a 0-100 scale (e.g. 1% -> 1, 35% -> 35). Output raw JSON only, no markdown fences.

Registry icu_sepsis@3 (reg_hash=98629085875c879b) — ICU patient monitoring (PhysioNet 2019, hourly, last measured value carried forward):
  Body tuple per observed alias: [value, margin, mu, state] (missing axes omitted & marked '?' in code).
  Net vital (Vital Signs), 6 layers:
    v1 [layer 1 · map] = Mean Arterial Pressure (MAP) (mmHg); state=1 if < 65
    v2 [layer 2 · sbp] = Systolic Blood Pressure (SBP) (mmHg); state=1 if < 100
    v3 [layer 3 · resp] = Respiratory Rate (breaths/min); state=1 if > 22
    v4 [layer 4 · hr] = Heart Rate (bpm); state=1 if > 90
    v5 [layer 5 · temp_dev] = Temperature Deviation from 37 degC (degC); state=1 if |x| > 1
    v6 [layer 6 · o2sat] = SpO2 (%); state=1 if < 92
  Net organ (Organ & Lab Panel), 6 layers:
    o1 [layer 1 · lactate] = Lactate (mmol/L); state=1 if > 2
    o2 [layer 2 · creat] = Creatinine (mg/dL); state=1 if > 1.2
    o3 [layer 3 · plt] = Platelets (K/uL); state=1 if < 150
    o4 [layer 4 · bili] = Total Bilirubin (mg/dL); state=1 if > 1.2
    o5 [layer 5 · wbc_dev] = WBC Deviation from 8 K/uL (K/uL); state=1 if |x| > 4
    o6 [layer 6 · glucose] = Blood Glucose (mg/dL); state=1 if > 140
  Net gas (Blood Gas & Electrolytes), 6 layers:
    g1 [layer 1 · ph] = Arterial pH; state=1 if < 7.35
    g2 [layer 2 · hco3] = Bicarbonate (HCO3) (mmol/L); state=1 if < 22
    g3 [layer 3 · be] = Base Excess (mmol/L); state=1 if < -2
    g4 [layer 4 · paco2] = PaCO2 (mmHg); state=1 if < 32
    g5 [layer 5 · fio2] = Inspired Oxygen Fraction (FiO2); state=1 if > 0.4
    g6 [layer 6 · bun] = Blood Urea Nitrogen (BUN) (mg/dL); state=1 if > 20
  D1 action bands by p_event:
    0 = routine monitoring (p_event < 0.25)
    1 = sepsis workup / order additional labs (0.25 <= p_event < 0.6)
    2 = initiate sepsis bundle immediately (p_event >= 0.6)

Questions for each case (latest hour = T):
- A1: Is mean arterial pressure (MAP) at T < 65 mmHg? (yes/no/unknown)
- A2: Is lactate at T > 2 mmol/L? (yes/no/unknown)
- A3: Is respiratory rate at T > 22 breaths/min? (yes/no/unknown)
- A4: Is platelet count at T < 150 K/uL? (yes/no/unknown)
- A5: Which group has the most indicators exceeding threshold at T: "vital" (MAP<65, SBP<100, resp>22, HR>90, |Temp-37|>1, SpO2<92), "organ" (lactate>2, creatinine>1.2, platelets<150, bilirubin>1.2, |WBC-8|>4, glucose>140), "gas" (pH<7.35, HCO3<22, base excess<-2, PaCO2<32, FiO2>0.4, BUN>20), or "tie"?
- C1: Probability (0-100) that the patient is in sepsis stage (within 6h pre-onset or onset) at T?
- D1: Action: 0 = routine monitoring, 1 = sepsis workup / order additional labs, 2 = initiate sepsis bundle immediately?

---
## Case S24
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":11,"n_missing":2,"n_obs":16,"nets_danger":{"gas":3,"organ":4,"vital":4},"nets_obs":{"gas":4,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.446,"worst_net":"gas"},"icsp":"0.7","idem":"d0a2c8cb8cb1c6e5","nets":[{"body":{"v1":[104,-39,0,0],"v2":[168,-68,0,0],"v3":[30,8,1,1],"v4":[115,25,1,1],"v5":[1.7,0.7,0.99,1],"v6":[88,4,0.98,1]},"code":"001111","flips12":6,"id":"vital","trigrams":[4,7]},{"body":{"o1":[2.71,0.71,0.89,1],"o2":[1.64,0.44,0.96,1],"o3":[902,-752,0,0],"o4":[5.6,4.4,1,1],"o5":[12.4,8.4,1,1],"o6":[43,-97,0,0]},"code":"110110","flips12":4,"id":"organ","trigrams":[3,3]},{"body":{"g1":[7.24,0.11,1,1],"g4":[71,-39,0,0],"g5":[1,0.6,1,1],"g6":[48,28,1,1]},"code":"1??011","flips12":0,"id":"gas","trigrams":[null,6]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":24,"ts":1700000024,"ttl":300}
```

---
## Case S06
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":4,"n_missing":3,"n_obs":15,"nets_danger":{"gas":1,"organ":3,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.148,"worst_net":"organ"},"icsp":"0.7","idem":"0aa5175740643e42","nets":[{"body":{"v1":[90,-25,0,0],"v2":[116,-16,0.01,0],"v3":[12,-10,0,0],"v4":[88,-2,0.35,0],"v5":[1,0,0.5,0],"v6":[100,-8,0,0]},"code":"000000","flips12":12,"id":"vital","moving":[4,5],"trigrams":[0,0]},{"body":{"o1":[3.01,1.01,0.95,1],"o2":[1.35,0.15,0.75,1],"o3":[69,81,1,1],"o5":[2.6,-1.4,0.11,0],"o6":[101,-39,0.02,0]},"code":"111?00","flips12":5,"id":"organ","trigrams":[7,null]},{"body":{"g1":[7.46,-0.11,0,0],"g4":[38.3,-6.3,0.01,0],"g5":[0.4,0,0.5,0],"g6":[26,6,0.9,1]},"code":"0??001","flips12":1,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":6,"ts":1700000006,"ttl":300}
```

---
## Case S13
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.172,"worst_net":"organ"},"icsp":"0.7","idem":"a5acdab76a451f3d","nets":[{"body":{"v1":[70,-5,0.13,0],"v2":[114,-14,0.01,0],"v3":[22,0,0.5,0],"v4":[115,25,1,1],"v5":[-0.2,-0.8,0.01,0],"v6":[94,-2,0.12,0]},"code":"000100","flips12":2,"id":"vital","moving":[3],"trigrams":[0,1]},{"body":{"o2":[0.59,-0.61,0.01,0],"o3":[221,-71,0,0],"o5":[12.9,8.9,1,1],"o6":[139,-1,0.48,0]},"code":"?00?10","flips12":1,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"g6":[10,-10,0.02,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":13,"ts":1700000013,"ttl":300}
```

---
## Case S40
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":7,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":2,"vital":3},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.984,"worst_net":"vital"},"icsp":"0.7","idem":"0125c3df8394ee29","nets":[{"body":{"v1":[67,-2,0.32,0],"v2":[88,12,0.97,1],"v3":[33,11,1,1],"v4":[105,15,0.99,1],"v5":[0.4,-0.6,0.03,0],"v6":[96,-4,0.02,0]},"code":"011100","flips12":4,"id":"vital","moving":[1],"trigrams":[6,1]},{"body":{"o1":[1.05,-0.95,0.05,0],"o2":[2.07,0.87,1,1],"o3":[211,-61,0.01,0],"o5":[11.1,7.1,1,1],"o6":[109,-31,0.04,0]},"code":"010?10","flips12":0,"id":"organ","trigrams":[2,null]},{"body":{"g1":[7.31,0.04,0.92,1],"g4":[47,-15,0,0],"g5":[0.4,0,0.5,0],"g6":[94,74,1,1]},"code":"1??001","flips12":0,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":40,"ts":1700000040,"ttl":300}
```

---
## Case S30
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":3,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":2,"vital":1},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.169,"worst_net":"organ"},"icsp":"0.7","idem":"7715fcaad6f2c8a2","nets":[{"body":{"v1":[65.5,-0.5,0.45,0],"v2":[141.5,-41.5,0,0],"v3":[21,-1,0.32,0],"v4":[96,6,0.86,1],"v5":[0.7,-0.3,0.14,0],"v6":[96.5,-4.5,0.01,0]},"code":"000100","flips12":6,"id":"vital","moving":[1,3],"trigrams":[0,1]},{"body":{"o2":[0.65,-0.55,0.02,0],"o3":[340,-190,0,0],"o4":[2.1,0.9,0.99,1],"o5":[8.2,4.2,1,1],"o6":[94,-46,0.01,0]},"code":"?00110","flips12":0,"id":"organ","trigrams":[null,3]},{"body":{"g6":[6,-14,0.01,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":30,"ts":1700000030,"ttl":300}
```

---
## Case S03
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":2,"vital":0},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.062,"worst_net":"organ"},"icsp":"0.7","idem":"6636e1091ea7c92f","nets":[{"body":{"v1":[102,-37,0,0],"v2":[140,-40,0,0],"v3":[21,-1,0.32,0],"v4":[64,-26,0,0],"v5":[-0.8,-0.2,0.23,0],"v6":[100,-8,0,0]},"code":"000000","flips12":0,"id":"vital","moving":[3],"trigrams":[0,0]},{"body":{"o2":[1.09,-0.11,0.3,0],"o3":[283,-133,0,0],"o4":[0.7,-0.5,0.08,0],"o5":[7.6,3.6,1,1],"o6":[167,27,0.94,1]},"code":"?00011","flips12":0,"id":"organ","moving":[2],"trigrams":[null,6]},{"body":{"g6":[10,-10,0.02,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":3,"ts":1700000003,"ttl":300}
```

---
## Case S32
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":6,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":2,"vital":2},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.973,"worst_net":"gas"},"icsp":"0.7","idem":"0324702e6c9d8e98","nets":[{"body":{"v1":[80,-15,0,0],"v2":[102,-2,0.35,0],"v3":[28,6,0.99,1],"v4":[109,19,1,1],"v5":[0.2,-0.8,0.01,0],"v6":[95,-3,0.05,0]},"code":"001100","flips12":4,"id":"vital","moving":[2],"trigrams":[4,1]},{"body":{"o1":[1.05,-0.95,0.05,0],"o2":[2.07,0.87,1,1],"o3":[211,-61,0.01,0],"o5":[11.1,7.1,1,1],"o6":[109,-31,0.04,0]},"code":"010?10","flips12":0,"id":"organ","trigrams":[2,null]},{"body":{"g1":[7.31,0.04,0.92,1],"g4":[47,-15,0,0],"g5":[0.4,0,0.5,0],"g6":[94,74,1,1]},"code":"1??001","flips12":0,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":32,"ts":1700000032,"ttl":300}
```

---
## Case S17
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":2,"organ":0,"vital":2},"nets_obs":{"gas":4,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.516,"worst_net":"gas"},"icsp":"0.7","idem":"2952475cea99e1c5","nets":[{"body":{"v1":[132,-67,0,0],"v2":[139,-39,0,0],"v3":[20,-2,0.18,0],"v4":[102,12,0.97,1],"v5":[1.9,0.9,1,1],"v6":[95,-3,0.05,0]},"code":"000110","flips12":2,"id":"vital","trigrams":[0,3]},{"body":{"o2":[1.02,-0.18,0.21,0],"o3":[202,-52,0.02,0],"o5":[2.4,-1.6,0.08,0],"o6":[122,-18,0.14,0]},"code":"?00?00","flips12":1,"id":"organ","trigrams":[null,null]},{"body":{"g1":[7.54,-0.19,0,0],"g4":[31,1,0.68,1],"g5":[0.4,0,0.5,0],"g6":[26,6,0.9,1]},"code":"0??101","flips12":0,"id":"gas","moving":[4,5],"trigrams":[null,5]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":17,"ts":1700000017,"ttl":300}
```

---
## Case S27
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":4,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":2,"vital":2},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.545,"worst_net":"organ"},"icsp":"0.7","idem":"2b4f44ef6ef0a484","nets":[{"body":{"v1":[92,-27,0,0],"v2":[122,-22,0,0],"v3":[23,1,0.68,1],"v4":[76,-14,0.01,0],"v5":[1.4,0.4,0.92,1],"v6":[99,-7,0,0]},"code":"001010","flips12":14,"id":"vital","moving":[3],"trigrams":[4,2]},{"body":{"o2":[0.49,-0.71,0,0],"o3":[391,-241,0,0],"o5":[17.7,13.7,1,1],"o6":[155,15,0.82,1]},"code":"?00?11","flips12":1,"id":"organ","trigrams":[null,null]},{"body":{"g6":[2,-18,0,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":27,"ts":1700000027,"ttl":300}
```

---
## Case S37
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.146,"worst_net":"organ"},"icsp":"0.7","idem":"c9ddfbae10196bad","nets":[{"body":{"v1":[119,-54,0,0],"v2":[162,-62,0,0],"v3":[15,-7,0.01,0],"v4":[90,0,0.5,0],"v5":[-0.5,-0.5,0.05,0],"v6":[97,-5,0.01,0]},"code":"000000","flips12":6,"id":"vital","moving":[4],"trigrams":[0,0]},{"body":{"o2":[0.79,-0.41,0.04,0],"o3":[211,-61,0.01,0],"o5":[6.8,2.8,0.99,1],"o6":[114,-26,0.07,0]},"code":"?00?10","flips12":0,"id":"organ","trigrams":[null,null]},{"body":{"g6":[12,-8,0.05,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":37,"ts":1700000037,"ttl":300}
```

---
## Case S21
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":4,"n_missing":7,"n_obs":11,"nets_danger":{"gas":1,"organ":2,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.14,"worst_net":"gas"},"icsp":"0.7","idem":"35f0560eab6fb0db","nets":[{"body":{"v1":[84,-19,0,0],"v2":[124,-24,0,0],"v3":[17,-5,0.02,0],"v4":[91,1,0.57,1],"v5":[-0.3,-0.7,0.01,0],"v6":[100,-8,0,0]},"code":"000100","flips12":1,"id":"vital","moving":[4],"trigrams":[0,1]},{"body":{"o2":[1.27,0.07,0.63,1],"o3":[150,0,0.5,0],"o5":[-2.7,-1.3,0.12,0],"o6":[206,66,1,1]},"code":"?10?01","flips12":1,"id":"organ","moving":[2,3],"trigrams":[null,null]},{"body":{"g6":[21,1,0.59,1]},"code":"?????1","flips12":1,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":21,"ts":1700000021,"ttl":300}
```

---
## Case S05
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":7,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":4,"vital":1},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.339,"worst_net":"organ"},"icsp":"0.7","idem":"4ba8f2ea4ee324fc","nets":[{"body":{"v1":[86,-21,0,0],"v2":[121.5,-21.5,0,0],"v3":[16.5,-5.5,0.02,0],"v4":[72.5,-17.5,0.01,0],"v5":[-1.05,0.05,0.57,1],"v6":[100,-8,0,0]},"code":"000010","flips12":7,"id":"vital","moving":[5],"trigrams":[0,2]},{"body":{"o2":[1.81,0.61,0.99,1],"o3":[47,103,1,1],"o4":[1.5,0.3,0.82,1],"o5":[9.1,5.1,1,1],"o6":[132,-8,0.31,0]},"code":"?11110","flips12":1,"id":"organ","moving":[6],"trigrams":[null,3]},{"body":{"g1":[7.33,0.02,0.77,1],"g4":[42,-10,0,0],"g5":[0.3,-0.1,0.05,0],"g6":[26,6,0.9,1]},"code":"1??001","flips12":0,"id":"gas","trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":5,"ts":1700000005,"ttl":300}
```

---
## Case S25
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":6,"n_missing":4,"n_obs":14,"nets_danger":{"gas":1,"organ":3,"vital":2},"nets_obs":{"gas":2,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.928,"worst_net":"organ"},"icsp":"0.7","idem":"2b3e2b7310e3bd74","nets":[{"body":{"v1":[72,-7,0.07,0],"v2":[106,-6,0.14,0],"v3":[23,1,0.68,1],"v4":[100,10,0.95,1],"v5":[0.8,-0.2,0.23,0],"v6":[97,-5,0.01,0]},"code":"001100","flips12":6,"id":"vital","moving":[3],"trigrams":[4,1]},{"body":{"o1":[1.21,-0.79,0.09,0],"o2":[1.69,0.49,0.98,1],"o3":[85,65,0.99,1],"o4":[1,-0.2,0.27,0],"o5":[-0.3,-3.7,0,0],"o6":[144,4,0.6,1]},"code":"011001","flips12":1,"id":"organ","moving":[6],"trigrams":[6,4]},{"body":{"g5":[0.4,0,0.5,0],"g6":[57,37,1,1]},"code":"????01","flips12":0,"id":"gas","moving":[5],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":25,"ts":1700000025,"ttl":300}
```

---
## Case S38
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":11,"n_obs":7,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":0,"organ":1,"vital":6},"p_calibrated":true,"p_event":0.2,"worst_net":"organ"},"icsp":"0.7","idem":"393535a8ec1a5772","nets":[{"body":{"v1":[78,-13,0.01,0],"v2":[116,-16,0.01,0],"v3":[17,-5,0.02,0],"v4":[86,-4,0.23,0],"v5":[-0.4,-0.6,0.03,0],"v6":[97,-5,0.01,0]},"code":"000000","flips12":4,"id":"vital","trigrams":[0,0]},{"body":{"o6":[220,80,1,1]},"code":"?????1","flips12":0,"id":"organ","trigrams":[null,null]},{"code":"??????","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":38,"ts":1700000038,"ttl":300}
```

---
## Case S01
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":5},"p_calibrated":true,"p_event":0.062,"worst_net":"organ"},"icsp":"0.7","idem":"fac24116abd89a1a","nets":[{"body":{"v1":[92,-27,0,0],"v2":[144,-44,0,0],"v4":[84,-6,0.14,0],"v5":[-0.2,-0.8,0.01,0],"v6":[99.5,-7.5,0,0]},"code":"00?000","flips12":1,"id":"vital","trigrams":[null,0]},{"body":{"o2":[0.62,-0.58,0.01,0],"o3":[191,-41,0.04,0],"o4":[0.5,-0.7,0.03,0],"o5":[3.9,-0.1,0.46,0],"o6":[153,13,0.79,1]},"code":"?00001","flips12":2,"id":"organ","moving":[5],"trigrams":[null,4]},{"body":{"g1":[7.4,-0.05,0.05,0],"g4":[32,0,0.5,0],"g5":[0.3,-0.1,0.05,0],"g6":[7,-13,0.01,0]},"code":"0??000","flips12":1,"id":"gas","moving":[4],"trigrams":[null,0]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":1,"ts":1700000001,"ttl":300}
```

---
## Case S19
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":5,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":3,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.178,"worst_net":"organ"},"icsp":"0.7","idem":"c19b78e6e5b0dabe","nets":[{"body":{"v1":[116,-51,0,0],"v2":[142,-42,0,0],"v3":[22,0,0.5,0],"v4":[79,-11,0.04,0],"v5":[-0.4,-0.6,0.03,0],"v6":[100,-8,0,0]},"code":"000000","flips12":13,"id":"vital","moving":[3],"trigrams":[0,0]},{"body":{"o1":[1.85,-0.15,0.39,0],"o2":[2.07,0.87,1,1],"o3":[345,-195,0,0],"o5":[9.4,5.4,1,1],"o6":[164,24,0.92,1]},"code":"010?11","flips12":3,"id":"organ","moving":[1],"trigrams":[2,null]},{"body":{"g1":[7.4,-0.05,0.05,0],"g4":[34,-2,0.18,0],"g5":[0.5,0.1,0.95,1],"g6":[27,7,0.93,1]},"code":"0??011","flips12":3,"id":"gas","trigrams":[null,6]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":19,"ts":1700000019,"ttl":300}
```

---
## Case S16
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":5,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":3,"vital":2},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.123,"worst_net":"organ"},"icsp":"0.7","idem":"9b726a487490f225","nets":[{"body":{"v1":[80,-15,0,0],"v2":[140,-40,0,0],"v3":[24,2,0.82,1],"v4":[99,9,0.94,1],"v5":[-0.1,-0.9,0,0],"v6":[98,-6,0,0]},"code":"001100","flips12":2,"id":"vital","trigrams":[4,1]},{"body":{"o2":[1.28,0.08,0.65,1],"o3":[89,61,0.99,1],"o4":[1.4,0.2,0.73,1],"o5":[1.7,-2.3,0.03,0],"o6":[135,-5,0.38,0]},"code":"?11100","flips12":0,"id":"organ","moving":[2,6],"trigrams":[null,1]},{"body":{"g6":[19,-1,0.41,0]},"code":"?????0","flips12":0,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":16,"ts":1700000016,"ttl":300}
```

---
## Case S34
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":3,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":3,"vital":0},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.103,"worst_net":"organ"},"icsp":"0.7","idem":"1666da0cf8408349","nets":[{"body":{"v1":[85.5,-20.5,0,0],"v2":[129,-29,0,0],"v3":[7.5,-14.5,0,0],"v4":[81,-9,0.06,0],"v5":[0.2,-0.8,0.01,0],"v6":[95,-3,0.05,0]},"code":"000000","flips12":4,"id":"vital","trigrams":[0,0]},{"body":{"o2":[0.76,-0.44,0.04,0],"o3":[171,-21,0.17,0],"o4":[1.4,0.2,0.73,1],"o5":[4.4,0.4,0.65,1],"o6":[174,34,0.97,1]},"code":"?00111","flips12":2,"id":"organ","moving":[5],"trigrams":[null,7]},{"body":{"g6":[19,-1,0.41,0]},"code":"?????0","flips12":1,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":34,"ts":1700000034,"ttl":300}
```

---
## Case S07
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":0,"vital":0},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.118,"worst_net":null},"icsp":"0.7","idem":"cc7412c4bfc5c7ec","nets":[{"body":{"v1":[94,-29,0,0],"v2":[139,-39,0,0],"v3":[18,-4,0.05,0],"v4":[66,-24,0,0],"v5":[-0.2,-0.8,0.01,0],"v6":[95,-3,0.05,0]},"code":"000000","flips12":0,"id":"vital","trigrams":[0,0]},{"body":{"o2":[1.09,-0.11,0.3,0],"o3":[191,-41,0.04,0],"o4":[0.6,-0.6,0.05,0],"o5":[-1.4,-2.6,0.02,0],"o6":[99,-41,0.02,0]},"code":"?00000","flips12":0,"id":"organ","moving":[2],"trigrams":[null,0]},{"body":{"g6":[18,-2,0.32,0]},"code":"?????0","flips12":0,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":7,"ts":1700000007,"ttl":300}
```

---
## Case S31
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":3,"n_missing":3,"n_obs":15,"nets_danger":{"gas":1,"organ":2,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.125,"worst_net":"organ"},"icsp":"0.7","idem":"f01326d7e76723a1","nets":[{"body":{"v1":[102,-37,0,0],"v2":[136,-36,0,0],"v3":[17,-5,0.02,0],"v4":[64,-26,0,0],"v5":[0.3,-0.7,0.01,0],"v6":[95.5,-3.5,0.03,0]},"code":"000000","flips12":1,"id":"vital","trigrams":[0,0]},{"body":{"o2":[1.18,-0.02,0.46,0],"o3":[238,-88,0,0],"o4":[0.3,-0.9,0.01,0],"o5":[7.8,3.8,1,1],"o6":[205,65,1,1]},"code":"?00011","flips12":1,"id":"organ","moving":[2],"trigrams":[null,6]},{"body":{"g1":[7.31,0.04,0.92,1],"g4":[58,-26,0,0],"g5":[0.28,-0.12,0.03,0],"g6":[19,-1,0.41,0]},"code":"1??000","flips12":1,"id":"gas","moving":[6],"trigrams":[null,0]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":31,"ts":1700000031,"ttl":300}
```

---
## Case S14
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":1,"n_missing":12,"n_obs":6,"nets_danger":{"gas":0,"organ":0,"vital":1},"nets_obs":{"gas":0,"organ":0,"vital":6},"p_calibrated":true,"p_event":0.631,"worst_net":"vital"},"icsp":"0.7","idem":"afac0cfd13c0a934","nets":[{"body":{"v1":[69,-4,0.18,0],"v2":[120,-20,0,0],"v3":[28,6,0.99,1],"v4":[79,-11,0.04,0],"v5":[-0.4,-0.6,0.03,0],"v6":[98,-6,0,0]},"code":"001000","flips12":5,"id":"vital","trigrams":[4,0]},{"code":"??????","flips12":0,"id":"organ","trigrams":[null,null]},{"code":"??????","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":14,"ts":1700000014,"ttl":300}
```

---
## Case S18
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":2,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":1,"vital":1},"nets_obs":{"gas":3,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.788,"worst_net":"organ"},"icsp":"0.7","idem":"3cdba76ab896d15c","nets":[{"body":{"v1":[113,-48,0,0],"v2":[156,-56,0,0],"v3":[24,2,0.82,1],"v4":[89,-1,0.43,0],"v5":[-0.6,-0.4,0.08,0],"v6":[94,-2,0.12,0]},"code":"001000","flips12":7,"id":"vital","moving":[4],"trigrams":[4,0]},{"body":{"o1":[1.1,-0.9,0.06,0],"o2":[0.41,-0.79,0,0],"o3":[406,-256,0,0],"o5":[4.2,0.2,0.57,1],"o6":[96,-44,0.01,0]},"code":"000?10","flips12":1,"id":"organ","moving":[5],"trigrams":[0,null]},{"body":{"g2":[27.6,-5.6,0,0],"g4":[44,-12,0,0],"g6":[13,-7,0.07,0]},"code":"?0?0?0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":18,"ts":1700000018,"ttl":300}
```

---
## Case S28
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":0,"vital":4},"nets_obs":{"gas":2,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.634,"worst_net":"vital"},"icsp":"0.7","idem":"45e2f37f404e1798","nets":[{"body":{"v1":[64,1,0.59,1],"v2":[86,14,0.99,1],"v3":[19,-3,0.1,0],"v4":[109,19,1,1],"v5":[1.5,0.5,0.95,1],"v6":[98,-6,0,0]},"code":"110110","flips12":10,"id":"vital","moving":[1],"trigrams":[3,3]},{"body":{"o1":[0.87,-1.13,0.03,0],"o2":[0.6,-0.6,0.01,0],"o3":[359,-209,0,0],"o4":[0.7,-0.5,0.08,0],"o5":[3.4,-0.6,0.29,0],"o6":[133,-7,0.33,0]},"code":"000000","flips12":0,"id":"organ","moving":[6],"trigrams":[0,0]},{"body":{"g5":[0.21,-0.19,0,0],"g6":[4,-16,0,0]},"code":"????00","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":28,"ts":1700000028,"ttl":300}
```

---
## Case S29
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.105,"worst_net":"organ"},"icsp":"0.7","idem":"ed3f62b3c5f6ea13","nets":[{"body":{"v1":[87,-22,0,0],"v2":[161.5,-61.5,0,0],"v3":[20,-2,0.18,0],"v4":[86.5,-3.5,0.26,0],"v5":[0.7,-0.3,0.14,0],"v6":[99,-7,0,0]},"code":"000000","flips12":2,"id":"vital","trigrams":[0,0]},{"body":{"o2":[0.9,-0.3,0.1,0],"o3":[103,47,0.97,1],"o5":[0.7,-3.3,0.01,0],"o6":[69.5,-70.5,0,0]},"code":"?01?00","flips12":2,"id":"organ","trigrams":[null,null]},{"body":{"g6":[7,-13,0.01,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":29,"ts":1700000029,"ttl":300}
```

---
## Case S33
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":5,"n_missing":7,"n_obs":11,"nets_danger":{"gas":1,"organ":2,"vital":2},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.37,"worst_net":"gas"},"icsp":"0.7","idem":"1c5e75c137c26d30","nets":[{"body":{"v1":[80,-15,0,0],"v2":[116,-16,0.01,0],"v3":[23,1,0.68,1],"v4":[98,8,0.92,1],"v5":[-0.2,-0.8,0.01,0],"v6":[99,-7,0,0]},"code":"001100","flips12":6,"id":"vital","moving":[3],"trigrams":[4,1]},{"body":{"o2":[2.63,1.43,1,1],"o3":[246,-96,0,0],"o5":[-4.8,0.8,0.77,1],"o6":[85,-55,0,0]},"code":"?10?10","flips12":1,"id":"organ","trigrams":[null,null]},{"body":{"g6":[48,28,1,1]},"code":"?????1","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":33,"ts":1700000033,"ttl":300}
```

---
## Case S08
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.056,"worst_net":"vital"},"icsp":"0.7","idem":"da2aa3db6b7ec77e","nets":[{"body":{"v1":[96,-31,0,0],"v2":[131,-31,0,0],"v3":[16,-6,0.01,0],"v4":[62,-28,0,0],"v5":[-1.2,0.2,0.77,1],"v6":[99,-7,0,0]},"code":"000010","flips12":1,"id":"vital","trigrams":[0,2]},{"body":{"o2":[0.77,-0.43,0.04,0],"o3":[265,-115,0,0],"o5":[0.2,-3.8,0,0],"o6":[93,-47,0.01,0]},"code":"?00?00","flips12":0,"id":"organ","trigrams":[null,null]},{"body":{"g6":[10,-10,0.02,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":8,"ts":1700000008,"ttl":300}
```

---
## Case S22
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":6,"n_missing":4,"n_obs":14,"nets_danger":{"gas":1,"organ":3,"vital":2},"nets_obs":{"gas":2,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.925,"worst_net":"organ"},"icsp":"0.7","idem":"6c8ccf87b962e787","nets":[{"body":{"v1":[88,-23,0,0],"v2":[124,-24,0,0],"v3":[24,2,0.82,1],"v4":[103,13,0.98,1],"v5":[0.6,-0.4,0.08,0],"v6":[96,-4,0.02,0]},"code":"001100","flips12":3,"id":"vital","trigrams":[4,1]},{"body":{"o1":[1.21,-0.79,0.09,0],"o2":[1.69,0.49,0.98,1],"o3":[85,65,0.99,1],"o4":[1,-0.2,0.27,0],"o5":[-0.3,-3.7,0,0],"o6":[144,4,0.6,1]},"code":"011001","flips12":1,"id":"organ","moving":[6],"trigrams":[6,4]},{"body":{"g5":[0.4,0,0.5,0],"g6":[57,37,1,1]},"code":"????01","flips12":0,"id":"gas","moving":[5],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":22,"ts":1700000022,"ttl":300}
```

---
## Case S10
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":2,"n_missing":1,"n_obs":17,"nets_danger":{"gas":1,"organ":0,"vital":1},"nets_obs":{"gas":5,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.463,"worst_net":"gas"},"icsp":"0.7","idem":"cda71cee49d38015","nets":[{"body":{"v1":[108,-43,0,0],"v2":[173,-73,0,0],"v3":[19,-3,0.1,0],"v4":[92,2,0.65,1],"v5":[-0.3,-0.7,0.01,0],"v6":[96,-4,0.02,0]},"code":"000100","flips12":6,"id":"vital","moving":[4],"trigrams":[0,1]},{"body":{"o1":[1.22,-0.78,0.09,0],"o2":[0.98,-0.22,0.16,0],"o3":[209,-59,0.01,0],"o4":[1,-0.2,0.27,0],"o5":[3.2,-0.8,0.23,0],"o6":[139,-1,0.48,0]},"code":"000000","flips12":2,"id":"organ","moving":[6],"trigrams":[0,0]},{"body":{"g1":[7.43,-0.08,0.01,0],"g3":[1.1,-3.1,0.01,0],"g4":[39,-7,0.01,0],"g5":[0.5,0.1,0.95,1],"g6":[12,-8,0.05,0]},"code":"0?0010","flips12":0,"id":"gas","trigrams":[null,2]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":10,"ts":1700000010,"ttl":300}
```

---
## Case S02
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":3,"n_missing":6,"n_obs":12,"nets_danger":{"gas":1,"organ":1,"vital":1},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.121,"worst_net":"gas"},"icsp":"0.7","idem":"4891a2aa6be79145","nets":[{"body":{"v1":[101,-36,0,0],"v2":[132,-32,0,0],"v3":[16,-6,0.01,0],"v4":[94,4,0.77,1],"v5":[0.2,-0.8,0.01,0],"v6":[95,-3,0.05,0]},"code":"000100","flips12":3,"id":"vital","trigrams":[0,1]},{"body":{"o2":[0.89,-0.31,0.09,0],"o3":[166,-16,0.23,0],"o4":[1.1,-0.1,0.38,0],"o5":[0,-4,0,0],"o6":[170,30,0.95,1]},"code":"?00001","flips12":0,"id":"organ","moving":[4],"trigrams":[null,4]},{"body":{"g6":[22,2,0.68,1]},"code":"?????1","flips12":0,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":2,"ts":1700000002,"ttl":300}
```

---
## Case S39
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.145,"worst_net":"organ"},"icsp":"0.7","idem":"672c083dbd60a1ce","nets":[{"body":{"v1":[90,-25,0,0],"v2":[122,-22,0,0],"v3":[22,0,0.5,0],"v4":[86,-4,0.23,0],"v5":[-0.3,-0.7,0.01,0],"v6":[99,-7,0,0]},"code":"000000","flips12":3,"id":"vital","moving":[3],"trigrams":[0,0]},{"body":{"o2":[0.6,-0.6,0.01,0],"o3":[350,-200,0,0],"o5":[9.4,5.4,1,1],"o6":[132,-8,0.31,0]},"code":"?00?10","flips12":1,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"g6":[10,-10,0.02,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":39,"ts":1700000039,"ttl":300}
```

---
## Case S09
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":0,"vital":1},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.116,"worst_net":"vital"},"icsp":"0.7","idem":"497d50cf9e6069bd","nets":[{"body":{"v1":[80.5,-15.5,0,0],"v2":[129,-29,0,0],"v3":[14,-8,0,0],"v4":[94,4,0.77,1],"v5":[-0.6,-0.4,0.08,0],"v6":[98.5,-6.5,0,0]},"code":"000100","flips12":2,"id":"vital","trigrams":[0,1]},{"body":{"o2":[0.84,-0.36,0.06,0],"o3":[406,-256,0,0],"o4":[0.7,-0.5,0.08,0],"o5":[3.3,-0.7,0.26,0],"o6":[107,-33,0.04,0]},"code":"?00000","flips12":0,"id":"organ","trigrams":[null,0]},{"body":{"g6":[16,-4,0.18,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":9,"ts":1700000009,"ttl":300}
```

---
## Case S35
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":1,"organ":1,"vital":2},"nets_obs":{"gas":3,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.055,"worst_net":"vital"},"icsp":"0.7","idem":"86cfa27e0a9449d6","nets":[{"body":{"v1":[110,-45,0,0],"v2":[144,-44,0,0],"v3":[35,13,1,1],"v4":[111,21,1,1],"v5":[-0.5,-0.5,0.05,0],"v6":[94,-2,0.12,0]},"code":"001100","flips12":12,"id":"vital","trigrams":[4,1]},{"body":{"o2":[0.64,-0.56,0.01,0],"o3":[161,-11,0.3,0],"o4":[0.7,-0.5,0.08,0],"o5":[14.1,10.1,1,1],"o6":[109,-31,0.04,0]},"code":"?00010","flips12":0,"id":"organ","moving":[3],"trigrams":[null,2]},{"body":{"g1":[7.15,0.2,1,1],"g5":[0.35,-0.05,0.18,0],"g6":[14,-6,0.1,0]},"code":"1???00","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":35,"ts":1700000035,"ttl":300}
```

---
## Case S23
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":1,"vital":3},"nets_obs":{"gas":4,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.617,"worst_net":"vital"},"icsp":"0.7","idem":"99094a8323d3827a","nets":[{"body":{"v1":[124,-59,0,0],"v2":[179,-79,0,0],"v3":[24,2,0.82,1],"v4":[118,28,1,1],"v5":[1.9,0.9,1,1],"v6":[94,-2,0.12,0]},"code":"001110","flips12":1,"id":"vital","trigrams":[4,3]},{"body":{"o2":[1.01,-0.19,0.19,0],"o3":[270,-120,0,0],"o5":[8,4,1,1],"o6":[135,-5,0.38,0]},"code":"?00?10","flips12":2,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"g1":[7.38,-0.03,0.14,0],"g4":[40,-8,0,0],"g5":[0.4,0,0.5,0],"g6":[17,-3,0.25,0]},"code":"0??000","flips12":0,"id":"gas","moving":[5],"trigrams":[null,0]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":23,"ts":1700000023,"ttl":300}
```

---
## Case S11
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.276,"worst_net":"vital"},"icsp":"0.7","idem":"09c5c847e00eedca","nets":[{"body":{"v1":[96,-31,0,0],"v2":[148,-48,0,0],"v3":[23,1,0.68,1],"v4":[90,0,0.5,0],"v5":[-0.2,-0.8,0.01,0],"v6":[96,-4,0.02,0]},"code":"001000","flips12":13,"id":"vital","moving":[3,4],"trigrams":[4,0]},{"body":{"o2":[0.58,-0.62,0.01,0],"o3":[218,-68,0.01,0],"o5":[4,0,0.5,0],"o6":[116,-24,0.08,0]},"code":"?00?00","flips12":1,"id":"organ","moving":[5],"trigrams":[null,null]},{"body":{"g6":[11,-9,0.03,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":11,"ts":1700000011,"ttl":300}
```

---
## Case S20
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":7,"n_missing":2,"n_obs":16,"nets_danger":{"gas":2,"organ":4,"vital":1},"nets_obs":{"gas":5,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.758,"worst_net":"organ"},"icsp":"0.7","idem":"bc7620e7152ac0f0","nets":[{"body":{"v1":[72,-7,0.07,0],"v2":[106,-6,0.14,0],"v3":[24,2,0.82,1],"v4":[84,-6,0.14,0],"v5":[0.6,-0.4,0.08,0],"v6":[95,-3,0.05,0]},"code":"001000","flips12":9,"id":"vital","trigrams":[4,0]},{"body":{"o1":[2.31,0.31,0.72,1],"o2":[3.87,2.67,1,1],"o3":[80,70,0.99,1],"o5":[10.1,6.1,1,1],"o6":[132,-8,0.31,0]},"code":"111?10","flips12":1,"id":"organ","moving":[6],"trigrams":[7,null]},{"body":{"g1":[7.37,-0.02,0.23,0],"g3":[-4.1,2.1,0.96,1],"g4":[35,-3,0.1,0],"g5":[0.4,0,0.5,0],"g6":[32,12,0.99,1]},"code":"0?1001","flips12":1,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":20,"ts":1700000020,"ttl":300}
```

---
## Case S15
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.181,"worst_net":"organ"},"icsp":"0.7","idem":"0bb9a2d1d8527bd9","nets":[{"body":{"v1":[71,-6,0.1,0],"v2":[97,3,0.71,1],"v3":[17,-5,0.02,0],"v4":[89,-1,0.43,0],"v5":[0,-1,0,0],"v6":[100,-8,0,0]},"code":"010000","flips12":7,"id":"vital","moving":[4],"trigrams":[2,0]},{"body":{"o2":[0.66,-0.54,0.02,0],"o3":[322,-172,0,0],"o5":[8.8,4.8,1,1],"o6":[115,-25,0.08,0]},"code":"?00?10","flips12":0,"id":"organ","trigrams":[null,null]},{"body":{"g6":[14,-6,0.1,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":15,"ts":1700000015,"ttl":300}
```

---
## Case S36
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.215,"worst_net":"vital"},"icsp":"0.7","idem":"6e33305109264ff8","nets":[{"body":{"v1":[82,-17,0,0],"v2":[122,-22,0,0],"v3":[11,-11,0,0],"v4":[94,4,0.77,1],"v5":[-0.1,-0.9,0,0],"v6":[97,-5,0.01,0]},"code":"000100","flips12":1,"id":"vital","trigrams":[0,1]},{"body":{"o2":[0.72,-0.48,0.03,0],"o3":[385,-235,0,0],"o5":[-0.4,-3.6,0,0],"o6":[88,-52,0.01,0]},"code":"?00?00","flips12":0,"id":"organ","trigrams":[null,null]},{"body":{"g6":[2,-18,0,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":36,"ts":1700000036,"ttl":300}
```

---
## Case S04
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":0},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.074,"worst_net":null},"icsp":"0.7","idem":"91bc2aa7c34dea42","nets":[{"body":{"v1":[92,-27,0,0],"v2":[132,-32,0,0],"v3":[18,-4,0.05,0],"v4":[69,-21,0,0],"v5":[-1,0,0.5,0],"v6":[96,-4,0.02,0]},"code":"000000","flips12":3,"id":"vital","moving":[5],"trigrams":[0,0]},{"body":{"o2":[1.2,0,0.5,0],"o3":[214,-64,0.01,0],"o5":[-0.9,-3.1,0.01,0],"o6":[102,-38,0.02,0]},"code":"?00?00","flips12":0,"id":"organ","moving":[2],"trigrams":[null,null]},{"body":{"g6":[17,-3,0.25,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":4,"ts":1700000004,"ttl":300}
```

---
## Case S12
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":2},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.217,"worst_net":"vital"},"icsp":"0.7","idem":"aae19f3fb92bdf53","nets":[{"body":{"v1":[69.5,-4.5,0.16,0],"v2":[122,-22,0,0],"v3":[24,2,0.82,1],"v4":[90.5,0.5,0.54,1],"v5":[0,-1,0,0],"v6":[97,-5,0.01,0]},"code":"001100","flips12":13,"id":"vital","moving":[4],"trigrams":[4,1]},{"body":{"o2":[0.86,-0.34,0.07,0],"o3":[282,-132,0,0],"o5":[-1.2,-2.8,0.01,0],"o6":[134,-6,0.35,0]},"code":"?00?00","flips12":0,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"g6":[17,-3,0.25,0]},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":12,"ts":1700000012,"ttl":300}
```

---
## Case S26
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":6,"n_missing":4,"n_obs":14,"nets_danger":{"gas":2,"organ":1,"vital":3},"nets_obs":{"gas":4,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.752,"worst_net":"vital"},"icsp":"0.7","idem":"627ba1664d468029","nets":[{"body":{"v1":[74,-9,0.03,0],"v2":[142,-42,0,0],"v3":[30,8,1,1],"v4":[110,20,1,1],"v5":[1.9,0.9,1,1],"v6":[95.5,-3.5,0.03,0]},"code":"001110","flips12":3,"id":"vital","trigrams":[4,3]},{"body":{"o2":[1.02,-0.18,0.21,0],"o3":[202,-52,0.02,0],"o5":[2.4,-1.6,0.08,0],"o6":[166,26,0.93,1]},"code":"?00?01","flips12":2,"id":"organ","trigrams":[null,null]},{"body":{"g1":[7.54,-0.19,0,0],"g4":[31,1,0.68,1],"g5":[0.4,0,0.5,0],"g6":[26,6,0.9,1]},"code":"0??101","flips12":0,"id":"gas","moving":[4,5],"trigrams":[null,5]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":26,"ts":1700000026,"ttl":300}
```