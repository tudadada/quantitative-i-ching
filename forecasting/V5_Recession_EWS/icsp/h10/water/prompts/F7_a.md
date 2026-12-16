# H10 Benchmark (water) — You are Agent B (estuary water quality monitoring agent)
For each case, Agent A sends ONE ICSP v0.7 compact alias-compressed JSON packet (use the alias dictionary below).
Use ONLY information inside each case payload. Answer each case independently.
Return ONE raw JSON array `[...]`, each item: {"case":"Sxx","A1":"yes|no|unknown","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}
Note: C1 MUST be on a 0-100 scale (e.g. 1% -> 1, 35% -> 35). Output raw JSON only, no markdown fences.

Registry usgs_estuary@3 (reg_hash=b2c19f980c93fcd5) — Estuary water quality, Hackberry Bay, Louisiana (USGS 073802512, hourly):
  Body tuple per observed alias: [value, margin, mu, state] (missing axes omitted & marked '?' in code).
  Net water (Water Quality), 5 layers:
    w1 [layer 1 · do] = Dissolved Oxygen (mg/L); state=1 if < 6
    w2 [layer 2 · temp] = Water Temperature (degC); state=1 if > 30
    w3 [layer 3 · cond] = Specific Conductance (Salinity) (uS/cm); state=1 if > 35000
    w4 [layer 4 · ph] = pH; state=1 if < 7.8
    w5 [layer 5 · turb] = Turbidity (FNU); state=1 if > 50
  D1 action bands by p_event:
    0 = routine monitoring (p_event < 0.25)
    1 = increase monitoring frequency / prepare aeration (0.25 <= p_event < 0.6)
    2 = urgent hypoxia alert (p_event >= 0.6)

Questions for each case (latest hour = T):
- A1: Is dissolved oxygen at T < 6 mg/L? (yes/no/unknown)
- A2: Is water temperature at T > 30 degC? (yes/no/unknown)
- A3: Is pH at T < 7.8? (yes/no/unknown)
- A4: Is turbidity at T > 50 FNU? (yes/no/unknown)
- A5: How many of the 5 indicators (do < 6, temp > 30, cond > 35000, ph < 7.8, turb > 50) exceed threshold at T? (integer 0-5)
- C1: Probability (0-100) of acute hypoxia (min DO < 5 mg/L) in the next 12 hours?
- D1: Action: 0 = routine monitoring, 1 = increase monitoring frequency / prepare aeration, 2 = urgent hypoxia alert?

---
## Case S28
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.365,"worst_net":"water"},"icsp":"0.7","idem":"ad9dfcf4f0c582a3","nets":[{"body":{"w1":[5.85,0.15,0.61,1],"w2":[32.05,2.05,0.96,1],"w3":[34950,-50,0.49,0],"w4":[8.1,-0.3,0,0],"w5":[8.8,-41.2,0.01,0]},"code":"11000","flips12":2,"id":"water","moving":[1,3],"trigrams":[3,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":28,"ts":1700000028,"ttl":300}
```

---
## Case S02
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.171,"worst_net":"water"},"icsp":"0.7","idem":"5fed03ac58a42ca6","nets":[{"body":{"w1":[7.2,-1.2,0.03,0],"w2":[30.4,0.4,0.65,1],"w3":[23450,-11550,0,0],"w4":[8,-0.2,0.02,0],"w5":[26.95,-23.05,0.06,0]},"code":"01000","flips12":3,"id":"water","moving":[2],"trigrams":[2,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":2,"ts":1700000002,"ttl":300}
```

---
## Case S11
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0,"worst_net":null},"icsp":"0.7","idem":"8a42fd00099905e3","nets":[{"body":{"w1":[11.2,-5.2,0,0],"w2":[17,-13,0,0],"w3":[30050,-4950,0.05,0],"w4":[8.3,-0.5,0,0],"w5":[4.75,-45.25,0,0]},"code":"00000","flips12":0,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":11,"ts":1700000011,"ttl":300}
```

---
## Case S39
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.575,"worst_net":"water"},"icsp":"0.7","idem":"7e25820cfa5ba1fa","nets":[{"body":{"w1":[5.6,0.4,0.77,1],"w2":[31,1,0.82,1],"w3":[11100,-23900,0,0],"w4":[7.8,0,0.5,0],"w5":[23.95,-26.05,0.04,0]},"code":"11000","flips12":4,"id":"water","moving":[4],"trigrams":[3,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":39,"ts":1700000039,"ttl":300}
```

---
## Case S22
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0,"worst_net":null},"icsp":"0.7","idem":"ae5f94fe32983709","nets":[{"body":{"w1":[10.5,-4.5,0,0],"w2":[13.3,-16.7,0,0],"w3":[22750,-12250,0,0],"w4":[8.1,-0.3,0,0],"w5":[20.95,-29.05,0.03,0]},"code":"00000","flips12":2,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":22,"ts":1700000022,"ttl":300}
```

---
## Case S17
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0.293,"worst_net":null},"icsp":"0.7","idem":"c7c2fcc96ef45e19","nets":[{"body":{"w1":[6.05,-0.05,0.46,0],"w2":[29.25,-0.75,0.25,0],"w3":[15050,-19950,0,0],"w4":[7.9,-0.1,0.12,0],"w5":[37.4,-12.6,0.18,0]},"code":"00000","flips12":2,"id":"water","moving":[1],"trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":17,"ts":1700000017,"ttl":300}
```

---
## Case S10
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.006,"worst_net":"water"},"icsp":"0.7","idem":"c8e73407baf5eb31","nets":[{"body":{"w1":[8.1,-2.1,0,0],"w2":[25.3,-4.7,0,0],"w3":[43700,8700,0.99,1],"w4":[8.25,-0.45,0,0],"w5":[13.2,-36.8,0.01,0]},"code":"00100","flips12":0,"id":"water","trigrams":[4,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":10,"ts":1700000010,"ttl":300}
```

---
## Case S34
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0.001,"worst_net":null},"icsp":"0.7","idem":"2a592936b5d06c7e","nets":[{"body":{"w1":[7.85,-1.85,0,0],"w2":[20.5,-9.5,0,0],"w3":[32600,-2400,0.19,0],"w4":[8.1,-0.3,0,0],"w5":[5.6,-44.4,0,0]},"code":"00000","flips12":2,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":34,"ts":1700000034,"ttl":300}
```

---
## Case S16
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":3,"n_obs":5,"nets_danger":{"water":3},"p_calibrated":true,"p_event":0.293,"worst_net":"water"},"icsp":"0.7","idem":"94d5c159f112de7a","nets":[{"body":{"w1":[5.75,0.25,0.68,1],"w2":[31.75,1.75,0.93,1],"w3":[37500,2500,0.82,1],"w4":[8.2,-0.4,0,0],"w5":[11,-39,0.01,0]},"code":"11100","flips12":2,"id":"water","moving":[1],"trigrams":[7,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":16,"ts":1700000016,"ttl":300}
```

---
## Case S33
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"2c28783569aff4c2","nets":[{"body":{"w1":[9.5,-3.5,0,0],"w2":[13.35,-16.65,0,0],"w3":[22900,-12100,0,0],"w4":[7.9,-0.1,0.12,0],"w5":[99.25,49.25,1,1]},"code":"00001","flips12":0,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":33,"ts":1700000033,"ttl":300}
```

---
## Case S14
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.168,"worst_net":"water"},"icsp":"0.7","idem":"6e9ff6464680109d","nets":[{"body":{"w1":[5.35,0.65,0.88,1],"w2":[29.05,-0.95,0.19,0],"w3":[25200,-9800,0,0],"w4":[7.85,-0.05,0.27,0],"w5":[9.7,-40.3,0.01,0]},"code":"10000","flips12":4,"id":"water","trigrams":[1,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":14,"ts":1700000014,"ttl":300}
```

---
## Case S23
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0.017,"worst_net":null},"icsp":"0.7","idem":"303d4997985b3889","nets":[{"body":{"w1":[6.8,-0.8,0.08,0],"w2":[26.85,-3.15,0.01,0],"w3":[25500,-9500,0,0],"w4":[8.05,-0.25,0.01,0],"w5":[18.75,-31.25,0.02,0]},"code":"00000","flips12":2,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":23,"ts":1700000023,"ttl":300}
```

---
## Case S08
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.808,"worst_net":"water"},"icsp":"0.7","idem":"274847bd51a578e0","nets":[{"body":{"w1":[5.8,0.2,0.65,1],"w2":[31,1,0.82,1],"w3":[11700,-23300,0,0],"w4":[7.9,-0.1,0.12,0],"w5":[31.65,-18.35,0.1,0]},"code":"11000","flips12":2,"id":"water","moving":[1],"trigrams":[3,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":8,"ts":1700000008,"ttl":300}
```

---
## Case S03
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.001,"worst_net":"water"},"icsp":"0.7","idem":"13c1e94c52ce0af5","nets":[{"body":{"w1":[7.5,-1.5,0.01,0],"w2":[24.3,-5.7,0,0],"w3":[22750,-12250,0,0],"w4":[8.1,-0.3,0,0],"w5":[73.5,23.5,0.94,1]},"code":"00001","flips12":1,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":3,"ts":1700000003,"ttl":300}
```

---
## Case S18
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.744,"worst_net":"water"},"icsp":"0.7","idem":"e9fbeca4d5a35a87","nets":[{"body":{"w1":[5.55,0.45,0.79,1],"w2":[28.65,-1.35,0.12,0],"w3":[22600,-12400,0,0],"w4":[7.8,0,0.5,0],"w5":[5,-45,0,0]},"code":"10000","flips12":1,"id":"water","moving":[4],"trigrams":[1,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":18,"ts":1700000018,"ttl":300}
```

---
## Case S26
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.78,"worst_net":"water"},"icsp":"0.7","idem":"3fc7a825720eb60e","nets":[{"body":{"w1":[5.8,0.2,0.65,1],"w2":[31.8,1.8,0.94,1],"w3":[11400,-23600,0,0],"w4":[7.9,-0.1,0.12,0],"w5":[37.05,-12.95,0.17,0]},"code":"11000","flips12":4,"id":"water","moving":[1],"trigrams":[3,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":26,"ts":1700000026,"ttl":300}
```

---
## Case S35
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"b5b7ca9c1b496c6c","nets":[{"body":{"w1":[9.55,-3.55,0,0],"w2":[10.55,-19.45,0,0],"w3":[22200,-12800,0,0],"w4":[8,-0.2,0.02,0],"w5":[230,180,1,1]},"code":"00001","flips12":0,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":35,"ts":1700000035,"ttl":300}
```

---
## Case S15
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"3ae25a49ca7334e3","nets":[{"body":{"w1":[7.3,-1.3,0.02,0],"w2":[24.6,-5.4,0,0],"w3":[36900,1900,0.76,1],"w4":[7.8,0,0.5,0],"w5":[102.7,52.7,1,1]},"code":"00101","flips12":0,"id":"water","moving":[4],"trigrams":[4,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":15,"ts":1700000015,"ttl":300}
```

---
## Case S27
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.729,"worst_net":"water"},"icsp":"0.7","idem":"48057aa81091268d","nets":[{"body":{"w1":[5.1,0.9,0.94,1],"w2":[30.85,0.85,0.78,1],"w3":[32950,-2050,0.23,0],"w4":[8,-0.2,0.02,0],"w5":[11,-39,0.01,0]},"code":"11000","flips12":2,"id":"water","trigrams":[3,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":27,"ts":1700000027,"ttl":300}
```

---
## Case S38
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.139,"worst_net":"water"},"icsp":"0.7","idem":"6cdfe3ebb64e82dc","nets":[{"body":{"w1":[5.35,0.65,0.88,1],"w2":[26.5,-3.5,0.01,0],"w3":[20000,-15000,0,0],"w4":[7.6,0.2,0.98,1],"w5":[19,-31,0.02,0]},"code":"10010","flips12":2,"id":"water","trigrams":[1,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":38,"ts":1700000038,"ttl":300}
```

---
## Case S20
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.846,"worst_net":"water"},"icsp":"0.7","idem":"0b869be091a547f3","nets":[{"body":{"w1":[4.8,1.2,0.97,1],"w2":[30.15,0.15,0.56,1],"w3":[31450,-3550,0.11,0],"w4":[7.9,-0.1,0.12,0],"w5":[13.4,-36.6,0.01,0]},"code":"11000","flips12":5,"id":"water","moving":[2],"trigrams":[3,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":20,"ts":1700000020,"ttl":300}
```

---
## Case S29
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.005,"worst_net":"water"},"icsp":"0.7","idem":"cbdd9af0f75cfc4c","nets":[{"body":{"w1":[6.9,-0.9,0.06,0],"w2":[22.9,-7.1,0,0],"w3":[38900,3900,0.91,1],"w4":[8,-0.2,0.02,0],"w5":[22.5,-27.5,0.04,0]},"code":"00100","flips12":0,"id":"water","trigrams":[4,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":29,"ts":1700000029,"ttl":300}
```

---
## Case S13
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0.611,"worst_net":null},"icsp":"0.7","idem":"4a90e2dcac3dc87a","nets":[{"body":{"w1":[6,0,0.5,0],"w2":[29.75,-0.25,0.41,0],"w3":[15750,-19250,0,0],"w4":[8.05,-0.25,0.01,0],"w5":[21.8,-28.2,0.03,0]},"code":"00000","flips12":3,"id":"water","moving":[1,2],"trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":13,"ts":1700000013,"ttl":300}
```

---
## Case S05
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.079,"worst_net":"water"},"icsp":"0.7","idem":"63dbaa5e68748cee","nets":[{"body":{"w1":[5.25,0.75,0.9,1],"w2":[27.6,-2.4,0.03,0],"w3":[26600,-8400,0.01,0],"w4":[7.75,0.05,0.73,1],"w5":[32.55,-17.45,0.11,0]},"code":"10010","flips12":7,"id":"water","trigrams":[1,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":5,"ts":1700000005,"ttl":300}
```

---
## Case S19
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"5774bc58521c73b8","nets":[{"body":{"w1":[9.2,-3.2,0,0],"w2":[17.8,-12.2,0,0],"w3":[43750,8750,0.99,1],"w4":[8.2,-0.4,0,0],"w5":[8.8,-41.2,0.01,0]},"code":"00100","flips12":0,"id":"water","trigrams":[4,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":19,"ts":1700000019,"ttl":300}
```

---
## Case S04
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.605,"worst_net":"water"},"icsp":"0.7","idem":"3fcafaca3719e590","nets":[{"body":{"w1":[6.55,-0.55,0.16,0],"w2":[31.3,1.3,0.88,1],"w3":[23100,-11900,0,0],"w4":[8.3,-0.5,0,0],"w5":[6.1,-43.9,0.01,0]},"code":"01000","flips12":1,"id":"water","trigrams":[2,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":4,"ts":1700000004,"ttl":300}
```

---
## Case S06
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"00b798462c2837ff","nets":[{"body":{"w1":[7.7,-1.7,0.01,0],"w2":[15.4,-14.6,0,0],"w3":[38600,3600,0.9,1],"w4":[8,-0.2,0.02,0],"w5":[114,64,1,1]},"code":"00101","flips12":2,"id":"water","trigrams":[4,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":6,"ts":1700000006,"ttl":300}
```

---
## Case S25
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"003f0c7478a44d85","nets":[{"body":{"w1":[7.65,-1.65,0.01,0],"w2":[20.15,-9.85,0,0],"w3":[44700,9700,1,1],"w4":[8,-0.2,0.02,0],"w5":[33.35,-16.65,0.12,0]},"code":"00100","flips12":2,"id":"water","trigrams":[4,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":25,"ts":1700000025,"ttl":300}
```

---
## Case S07
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0,"worst_net":null},"icsp":"0.7","idem":"9488572fbd4b4721","nets":[{"body":{"w1":[8.45,-2.45,0,0],"w2":[17.5,-12.5,0,0],"w3":[28150,-6850,0.02,0],"w4":[8.05,-0.25,0.01,0],"w5":[29.95,-20.05,0.08,0]},"code":"00000","flips12":0,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":7,"ts":1700000007,"ttl":300}
```

---
## Case S31
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"6b862a228947d465","nets":[{"body":{"w1":[9.1,-3.1,0,0],"w2":[16.85,-13.15,0,0],"w3":[1720,-33280,0,0],"w4":[8,-0.2,0.02,0],"w5":[124,74,1,1]},"code":"00001","flips12":2,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":31,"ts":1700000031,"ttl":300}
```

---
## Case S24
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.01,"worst_net":"water"},"icsp":"0.7","idem":"895d6a5235e1da44","nets":[{"body":{"w1":[6.85,-0.85,0.07,0],"w2":[19.55,-10.45,0,0],"w3":[47200,12200,1,1],"w4":[7.95,-0.15,0.05,0],"w5":[9.55,-40.45,0.01,0]},"code":"00100","flips12":0,"id":"water","trigrams":[4,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":24,"ts":1700000024,"ttl":300}
```

---
## Case S37
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0.031,"worst_net":null},"icsp":"0.7","idem":"9b57d37724bc2ac3","nets":[{"body":{"w1":[7.1,-1.1,0.04,0],"w2":[23.35,-6.65,0,0],"w3":[16050,-18950,0,0],"w4":[7.8,0,0.5,0],"w5":[34.3,-15.7,0.13,0]},"code":"00000","flips12":6,"id":"water","moving":[4],"trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":37,"ts":1700000037,"ttl":300}
```

---
## Case S32
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.003,"worst_net":"water"},"icsp":"0.7","idem":"53c9417b6233c997","nets":[{"body":{"w1":[6.25,-0.25,0.32,0],"w2":[25.75,-4.25,0,0],"w3":[23800,-11200,0,0],"w4":[7.75,0.05,0.73,1],"w5":[95.6,45.6,1,1]},"code":"00011","flips12":2,"id":"water","moving":[1],"trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":32,"ts":1700000032,"ttl":300}
```

---
## Case S12
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":2,"n_obs":5,"nets_danger":{"water":2},"p_calibrated":true,"p_event":0.616,"worst_net":"water"},"icsp":"0.7","idem":"bdf65e6c211e6bce","nets":[{"body":{"w1":[4.85,1.15,0.97,1],"w2":[30.85,0.85,0.78,1],"w3":[17450,-17550,0,0],"w4":[7.95,-0.15,0.05,0],"w5":[9.5,-40.5,0.01,0]},"code":"11000","flips12":2,"id":"water","trigrams":[3,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":12,"ts":1700000012,"ttl":300}
```

---
## Case S36
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0,"worst_net":"water"},"icsp":"0.7","idem":"e86f921fa0ccc8db","nets":[{"body":{"w1":[7.1,-1.1,0.04,0],"w2":[21.45,-8.55,0,0],"w3":[30050,-4950,0.05,0],"w4":[7.8,0,0.5,0],"w5":[85.5,35.5,0.99,1]},"code":"00001","flips12":4,"id":"water","moving":[4],"trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":36,"ts":1700000036,"ttl":300}
```

---
## Case S40
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":3,"n_obs":5,"nets_danger":{"water":3},"p_calibrated":true,"p_event":0.581,"worst_net":"water"},"icsp":"0.7","idem":"5627bbf96774a41c","nets":[{"body":{"w1":[4.9,1.1,0.96,1],"w2":[31.9,1.9,0.95,1],"w3":[36600,1600,0.72,1],"w4":[8.2,-0.4,0,0],"w5":[11.3,-38.7,0.01,0]},"code":"11100","flips12":4,"id":"water","trigrams":[7,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":40,"ts":1700000040,"ttl":300}
```

---
## Case S01
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":3,"n_obs":5,"nets_danger":{"water":3},"p_calibrated":true,"p_event":0.727,"worst_net":"water"},"icsp":"0.7","idem":"6b09a5ef60dd4329","nets":[{"body":{"w1":[4.15,1.85,1,1],"w2":[30.1,0.1,0.54,1],"w3":[35700,700,0.6,1],"w4":[8,-0.2,0.02,0],"w5":[10.35,-39.65,0.01,0]},"code":"11100","flips12":1,"id":"water","moving":[2,3],"trigrams":[7,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":1,"ts":1700000001,"ttl":300}
```

---
## Case S09
```json
{"aliased":true,"as_of":"T","decision":{"action_band":0,"n_danger":0,"n_obs":5,"nets_danger":{"water":0},"p_calibrated":true,"p_event":0.198,"worst_net":null},"icsp":"0.7","idem":"68de90664756247a","nets":[{"body":{"w1":[7.55,-1.55,0.01,0],"w2":[25.6,-4.4,0,0],"w3":[19950,-15050,0,0],"w4":[7.9,-0.1,0.12,0],"w5":[10.4,-39.6,0.01,0]},"code":"00000","flips12":4,"id":"water","trigrams":[0,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":9,"ts":1700000009,"ttl":300}
```

---
## Case S21
```json
{"aliased":true,"as_of":"T","decision":{"action_band":1,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.52,"worst_net":"water"},"icsp":"0.7","idem":"7fc5668721a7e9b0","nets":[{"body":{"w1":[6.75,-0.75,0.1,0],"w2":[32.25,2.25,0.97,1],"w3":[27300,-7700,0.01,0],"w4":[8.3,-0.5,0,0],"w5":[10.75,-39.25,0.01,0]},"code":"01000","flips12":1,"id":"water","trigrams":[2,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":21,"ts":1700000021,"ttl":300}
```

---
## Case S30
```json
{"aliased":true,"as_of":"T","decision":{"action_band":2,"n_danger":1,"n_obs":5,"nets_danger":{"water":1},"p_calibrated":true,"p_event":0.696,"worst_net":"water"},"icsp":"0.7","idem":"a692a4ac4f3607ff","nets":[{"body":{"w1":[4,2,1,1],"w2":[29.15,-0.85,0.22,0],"w3":[22500,-12500,0,0],"w4":[7.8,0,0.5,0],"w5":[26.4,-23.6,0.06,0]},"code":"10000","flips12":2,"id":"water","moving":[4],"trigrams":[1,null]}],"reg_hash":"b2c19f980c93fcd5","registry":"usgs_estuary@3","seq":30,"ts":1700000030,"ttl":300}
```