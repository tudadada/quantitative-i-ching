# H10-Mnemonic Verification (sepsis) — You are Agent B (ICU critical care specialist agent)
For each case, Agent A sends ONE Tier-2 ICSP v0.7 mnemonic-keyed handoff envelope escalated by the Tier-1 router (missing axes appear explicitly as null).
Use ONLY information inside each case payload. Answer each case independently.
Return ONE raw JSON array `[...]`, each item: {"case":"Sxx","A1":"yes|no|unknown","A2":"...","A3":"...","A4":"...","A5":"...","C1":35,"D1":1}
Note: C1 MUST be on a 0-100 scale (e.g. 1% -> 1, 35% -> 35). Output raw JSON only, no markdown fences.

Registry icu_sepsis@3 (reg_hash=98629085875c879b) — ICU patient monitoring (PhysioNet 2019, hourly, last measured value carried forward):
  Body value per axis key: [value, margin, mu, state] when observed, or null when missing at T ('unknown').
  Decision fields: decision.nets_danger gives raw exceeded count per net; decision.danger_leader gives the raw-count leader net ID or 'tie' on ties; decision.worst_net ranks by (count / observed_axes) ratio.
  Net vital (Vital Signs), 6 layers:
    map = Mean Arterial Pressure (MAP) (mmHg); state=1 if < 65
    sbp = Systolic Blood Pressure (SBP) (mmHg); state=1 if < 100
    resp = Respiratory Rate (breaths/min); state=1 if > 22
    hr = Heart Rate (bpm); state=1 if > 90
    tmp = Temperature Deviation from 37 degC (degC); state=1 if |x| > 1
    spo2 = SpO2 (%); state=1 if < 92
  Net organ (Organ & Lab Panel), 6 layers:
    lac = Lactate (mmol/L); state=1 if > 2
    cr = Creatinine (mg/dL); state=1 if > 1.2
    plt = Platelets (K/uL); state=1 if < 150
    bil = Total Bilirubin (mg/dL); state=1 if > 1.2
    wbc = WBC Deviation from 8 K/uL (K/uL); state=1 if |x| > 4
    glu = Blood Glucose (mg/dL); state=1 if > 140
  Net gas (Blood Gas & Electrolytes), 6 layers:
    ph = Arterial pH; state=1 if < 7.35
    hco3 = Bicarbonate (HCO3) (mmol/L); state=1 if < 22
    be = Base Excess (mmol/L); state=1 if < -2
    pco2 = PaCO2 (mmHg); state=1 if < 32
    fio2 = Inspired Oxygen Fraction (FiO2); state=1 if > 0.4
    bun = Blood Urea Nitrogen (BUN) (mg/dL); state=1 if > 20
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
## Case S22
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"organ","n_danger":6,"n_missing":4,"n_obs":14,"nets_danger":{"gas":1,"organ":3,"vital":2},"nets_obs":{"gas":2,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.925,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"6c8ccf87b962e787","nets":[{"body":{"hr":[103,13,0.98,1],"map":[88,-23,0,0],"resp":[24,2,0.82,1],"sbp":[124,-24,0,0],"spo2":[96,-4,0.02,0],"tmp":[0.6,-0.4,0.08,0]},"code":"001100","flips12":3,"id":"vital","trigrams":[4,1]},{"body":{"bil":[1,-0.2,0.27,0],"cr":[1.69,0.49,0.98,1],"glu":[144,4,0.6,1],"lac":[1.21,-0.79,0.09,0],"plt":[85,65,0.99,1],"wbc":[-0.3,-3.7,0,0]},"code":"011001","flips12":1,"id":"organ","moving":[6],"trigrams":[6,4]},{"body":{"be":null,"bun":[57,37,1,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":null,"ph":null},"code":"????01","flips12":0,"id":"gas","moving":[5],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":22,"ts":1700000022,"ttl":300}}
```

---
## Case S10
```json
{"handoff":{"action_band":1,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:6"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":1,"danger_leader":"tie","n_danger":2,"n_missing":1,"n_obs":17,"nets_danger":{"gas":1,"organ":0,"vital":1},"nets_obs":{"gas":5,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.463,"worst_net":"gas"},"explicit_missing":true,"icsp":"0.7","idem":"cda71cee49d38015","nets":[{"body":{"hr":[92,2,0.65,1],"map":[108,-43,0,0],"resp":[19,-3,0.1,0],"sbp":[173,-73,0,0],"spo2":[96,-4,0.02,0],"tmp":[-0.3,-0.7,0.01,0]},"code":"000100","flips12":6,"id":"vital","moving":[4],"trigrams":[0,1]},{"body":{"bil":[1,-0.2,0.27,0],"cr":[0.98,-0.22,0.16,0],"glu":[139,-1,0.48,0],"lac":[1.22,-0.78,0.09,0],"plt":[209,-59,0.01,0],"wbc":[3.2,-0.8,0.23,0]},"code":"000000","flips12":2,"id":"organ","moving":[6],"trigrams":[0,0]},{"body":{"be":[1.1,-3.1,0.01,0],"bun":[12,-8,0.05,0],"fio2":[0.5,0.1,0.95,1],"hco3":null,"pco2":[39,-7,0.01,0],"ph":[7.43,-0.08,0.01,0]},"code":"0?0010","flips12":0,"id":"gas","trigrams":[null,2]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":10,"ts":1700000010,"ttl":300}}
```

---
## Case S13
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"tie","n_danger":2,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.172,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"a5acdab76a451f3d","nets":[{"body":{"hr":[115,25,1,1],"map":[70,-5,0.13,0],"resp":[22,0,0.5,0],"sbp":[114,-14,0.01,0],"spo2":[94,-2,0.12,0],"tmp":[-0.2,-0.8,0.01,0]},"code":"000100","flips12":2,"id":"vital","moving":[3],"trigrams":[0,1]},{"body":{"bil":null,"cr":[0.59,-0.61,0.01,0],"glu":[139,-1,0.48,0],"lac":null,"plt":[221,-71,0,0],"wbc":[12.9,8.9,1,1]},"code":"?00?10","flips12":1,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"be":null,"bun":[10,-10,0.02,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":13,"ts":1700000013,"ttl":300}}
```

---
## Case S31
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":3,"n_missing":3,"n_obs":15,"nets_danger":{"gas":1,"organ":2,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.125,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"f01326d7e76723a1","nets":[{"body":{"hr":[64,-26,0,0],"map":[102,-37,0,0],"resp":[17,-5,0.02,0],"sbp":[136,-36,0,0],"spo2":[95.5,-3.5,0.03,0],"tmp":[0.3,-0.7,0.01,0]},"code":"000000","flips12":1,"id":"vital","trigrams":[0,0]},{"body":{"bil":[0.3,-0.9,0.01,0],"cr":[1.18,-0.02,0.46,0],"glu":[205,65,1,1],"lac":null,"plt":[238,-88,0,0],"wbc":[7.8,3.8,1,1]},"code":"?00011","flips12":1,"id":"organ","moving":[2],"trigrams":[null,6]},{"body":{"be":null,"bun":[19,-1,0.41,0],"fio2":[0.28,-0.12,0.03,0],"hco3":null,"pco2":[58,-26,0,0],"ph":[7.31,0.04,0.92,1]},"code":"1??000","flips12":1,"id":"gas","moving":[6],"trigrams":[null,0]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":31,"ts":1700000031,"ttl":300}}
```

---
## Case S01
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":1,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":5},"p_calibrated":true,"p_event":0.062,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"fac24116abd89a1a","nets":[{"body":{"hr":[84,-6,0.14,0],"map":[92,-27,0,0],"resp":null,"sbp":[144,-44,0,0],"spo2":[99.5,-7.5,0,0],"tmp":[-0.2,-0.8,0.01,0]},"code":"00?000","flips12":1,"id":"vital","trigrams":[null,0]},{"body":{"bil":[0.5,-0.7,0.03,0],"cr":[0.62,-0.58,0.01,0],"glu":[153,13,0.79,1],"lac":null,"plt":[191,-41,0.04,0],"wbc":[3.9,-0.1,0.46,0]},"code":"?00001","flips12":2,"id":"organ","moving":[5],"trigrams":[null,4]},{"body":{"be":null,"bun":[7,-13,0.01,0],"fio2":[0.3,-0.1,0.05,0],"hco3":null,"pco2":[32,0,0.5,0],"ph":[7.4,-0.05,0.05,0]},"code":"0??000","flips12":1,"id":"gas","moving":[4],"trigrams":[null,0]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":1,"ts":1700000001,"ttl":300}}
```

---
## Case S26
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"vital","n_danger":6,"n_missing":4,"n_obs":14,"nets_danger":{"gas":2,"organ":1,"vital":3},"nets_obs":{"gas":4,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.752,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"627ba1664d468029","nets":[{"body":{"hr":[110,20,1,1],"map":[74,-9,0.03,0],"resp":[30,8,1,1],"sbp":[142,-42,0,0],"spo2":[95.5,-3.5,0.03,0],"tmp":[1.9,0.9,1,1]},"code":"001110","flips12":3,"id":"vital","trigrams":[4,3]},{"body":{"bil":null,"cr":[1.02,-0.18,0.21,0],"glu":[166,26,0.93,1],"lac":null,"plt":[202,-52,0.02,0],"wbc":[2.4,-1.6,0.08,0]},"code":"?00?01","flips12":2,"id":"organ","trigrams":[null,null]},{"body":{"be":null,"bun":[26,6,0.9,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":[31,1,0.68,1],"ph":[7.54,-0.19,0,0]},"code":"0??101","flips12":0,"id":"gas","moving":[4,5],"trigrams":[null,5]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":26,"ts":1700000026,"ttl":300}}
```

---
## Case S27
```json
{"handoff":{"action_band":1,"from":"agent_a","pull_body":true,"reasons":["moving_axes:1","high_flickering:14"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":1,"danger_leader":"tie","n_danger":4,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":2,"vital":2},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.545,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"2b4f44ef6ef0a484","nets":[{"body":{"hr":[76,-14,0.01,0],"map":[92,-27,0,0],"resp":[23,1,0.68,1],"sbp":[122,-22,0,0],"spo2":[99,-7,0,0],"tmp":[1.4,0.4,0.92,1]},"code":"001010","flips12":14,"id":"vital","moving":[3],"trigrams":[4,2]},{"body":{"bil":null,"cr":[0.49,-0.71,0,0],"glu":[155,15,0.82,1],"lac":null,"plt":[391,-241,0,0],"wbc":[17.7,13.7,1,1]},"code":"?00?11","flips12":1,"id":"organ","trigrams":[null,null]},{"body":{"be":null,"bun":[2,-18,0,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":27,"ts":1700000027,"ttl":300}}
```

---
## Case S40
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:4"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"vital","n_danger":7,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":2,"vital":3},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.984,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"0125c3df8394ee29","nets":[{"body":{"hr":[105,15,0.99,1],"map":[67,-2,0.32,0],"resp":[33,11,1,1],"sbp":[88,12,0.97,1],"spo2":[96,-4,0.02,0],"tmp":[0.4,-0.6,0.03,0]},"code":"011100","flips12":4,"id":"vital","moving":[1],"trigrams":[6,1]},{"body":{"bil":null,"cr":[2.07,0.87,1,1],"glu":[109,-31,0.04,0],"lac":[1.05,-0.95,0.05,0],"plt":[211,-61,0.01,0],"wbc":[11.1,7.1,1,1]},"code":"010?10","flips12":0,"id":"organ","trigrams":[2,null]},{"body":{"be":null,"bun":[94,74,1,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":[47,-15,0,0],"ph":[7.31,0.04,0.92,1]},"code":"1??001","flips12":0,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":40,"ts":1700000040,"ttl":300}}
```

---
## Case S35
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:1","high_flickering:12"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"vital","n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":1,"organ":1,"vital":2},"nets_obs":{"gas":3,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.055,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"86cfa27e0a9449d6","nets":[{"body":{"hr":[111,21,1,1],"map":[110,-45,0,0],"resp":[35,13,1,1],"sbp":[144,-44,0,0],"spo2":[94,-2,0.12,0],"tmp":[-0.5,-0.5,0.05,0]},"code":"001100","flips12":12,"id":"vital","trigrams":[4,1]},{"body":{"bil":[0.7,-0.5,0.08,0],"cr":[0.64,-0.56,0.01,0],"glu":[109,-31,0.04,0],"lac":null,"plt":[161,-11,0.3,0],"wbc":[14.1,10.1,1,1]},"code":"?00010","flips12":0,"id":"organ","moving":[3],"trigrams":[null,2]},{"body":{"be":null,"bun":[14,-6,0.1,0],"fio2":[0.35,-0.05,0.18,0],"hco3":null,"pco2":null,"ph":[7.15,0.2,1,1]},"code":"1???00","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":35,"ts":1700000035,"ttl":300}}
```

---
## Case S33
```json
{"handoff":{"action_band":1,"from":"agent_a","pull_body":true,"reasons":["moving_axes:1","high_flickering:6"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":1,"danger_leader":"tie","n_danger":5,"n_missing":7,"n_obs":11,"nets_danger":{"gas":1,"organ":2,"vital":2},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.37,"worst_net":"gas"},"explicit_missing":true,"icsp":"0.7","idem":"1c5e75c137c26d30","nets":[{"body":{"hr":[98,8,0.92,1],"map":[80,-15,0,0],"resp":[23,1,0.68,1],"sbp":[116,-16,0.01,0],"spo2":[99,-7,0,0],"tmp":[-0.2,-0.8,0.01,0]},"code":"001100","flips12":6,"id":"vital","moving":[3],"trigrams":[4,1]},{"body":{"bil":null,"cr":[2.63,1.43,1,1],"glu":[85,-55,0,0],"lac":null,"plt":[246,-96,0,0],"wbc":[-4.8,0.8,0.77,1]},"code":"?10?10","flips12":1,"id":"organ","trigrams":[null,null]},{"body":{"be":null,"bun":[48,28,1,1],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????1","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":33,"ts":1700000033,"ttl":300}}
```

---
## Case S32
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:4"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"tie","n_danger":6,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":2,"vital":2},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.973,"worst_net":"gas"},"explicit_missing":true,"icsp":"0.7","idem":"0324702e6c9d8e98","nets":[{"body":{"hr":[109,19,1,1],"map":[80,-15,0,0],"resp":[28,6,0.99,1],"sbp":[102,-2,0.35,0],"spo2":[95,-3,0.05,0],"tmp":[0.2,-0.8,0.01,0]},"code":"001100","flips12":4,"id":"vital","moving":[2],"trigrams":[4,1]},{"body":{"bil":null,"cr":[2.07,0.87,1,1],"glu":[109,-31,0.04,0],"lac":[1.05,-0.95,0.05,0],"plt":[211,-61,0.01,0],"wbc":[11.1,7.1,1,1]},"code":"010?10","flips12":0,"id":"organ","trigrams":[2,null]},{"body":{"be":null,"bun":[94,74,1,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":[47,-15,0,0],"ph":[7.31,0.04,0.92,1]},"code":"1??001","flips12":0,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":32,"ts":1700000032,"ttl":300}}
```

---
## Case S05
```json
{"handoff":{"action_band":1,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:7"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":1,"danger_leader":"organ","n_danger":7,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":4,"vital":1},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.339,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"4ba8f2ea4ee324fc","nets":[{"body":{"hr":[72.5,-17.5,0.01,0],"map":[86,-21,0,0],"resp":[16.5,-5.5,0.02,0],"sbp":[121.5,-21.5,0,0],"spo2":[100,-8,0,0],"tmp":[-1.05,0.05,0.57,1]},"code":"000010","flips12":7,"id":"vital","moving":[5],"trigrams":[0,2]},{"body":{"bil":[1.5,0.3,0.82,1],"cr":[1.81,0.61,0.99,1],"glu":[132,-8,0.31,0],"lac":null,"plt":[47,103,1,1],"wbc":[9.1,5.1,1,1]},"code":"?11110","flips12":1,"id":"organ","moving":[6],"trigrams":[null,3]},{"body":{"be":null,"bun":[26,6,0.9,1],"fio2":[0.3,-0.1,0.05,0],"hco3":null,"pco2":[42,-10,0,0],"ph":[7.33,0.02,0.77,1]},"code":"1??001","flips12":0,"id":"gas","trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":5,"ts":1700000005,"ttl":300}}
```

---
## Case S24
```json
{"handoff":{"action_band":1,"from":"agent_a","pull_body":true,"reasons":["high_flickering:6"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":1,"danger_leader":"tie","n_danger":11,"n_missing":2,"n_obs":16,"nets_danger":{"gas":3,"organ":4,"vital":4},"nets_obs":{"gas":4,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.446,"worst_net":"gas"},"explicit_missing":true,"icsp":"0.7","idem":"d0a2c8cb8cb1c6e5","nets":[{"body":{"hr":[115,25,1,1],"map":[104,-39,0,0],"resp":[30,8,1,1],"sbp":[168,-68,0,0],"spo2":[88,4,0.98,1],"tmp":[1.7,0.7,0.99,1]},"code":"001111","flips12":6,"id":"vital","trigrams":[4,7]},{"body":{"bil":[5.6,4.4,1,1],"cr":[1.64,0.44,0.96,1],"glu":[43,-97,0,0],"lac":[2.71,0.71,0.89,1],"plt":[902,-752,0,0],"wbc":[12.4,8.4,1,1]},"code":"110110","flips12":4,"id":"organ","trigrams":[3,3]},{"body":{"be":null,"bun":[48,28,1,1],"fio2":[1,0.6,1,1],"hco3":null,"pco2":[71,-39,0,0],"ph":[7.24,0.11,1,1]},"code":"1??011","flips12":0,"id":"gas","trigrams":[null,6]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":24,"ts":1700000024,"ttl":300}}
```

---
## Case S07
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"tie","n_danger":0,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":0,"vital":0},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.118,"worst_net":null},"explicit_missing":true,"icsp":"0.7","idem":"cc7412c4bfc5c7ec","nets":[{"body":{"hr":[66,-24,0,0],"map":[94,-29,0,0],"resp":[18,-4,0.05,0],"sbp":[139,-39,0,0],"spo2":[95,-3,0.05,0],"tmp":[-0.2,-0.8,0.01,0]},"code":"000000","flips12":0,"id":"vital","trigrams":[0,0]},{"body":{"bil":[0.6,-0.6,0.05,0],"cr":[1.09,-0.11,0.3,0],"glu":[99,-41,0.02,0],"lac":null,"plt":[191,-41,0.04,0],"wbc":[-1.4,-2.6,0.02,0]},"code":"?00000","flips12":0,"id":"organ","moving":[2],"trigrams":[null,0]},{"body":{"be":null,"bun":[18,-2,0.32,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":7,"ts":1700000007,"ttl":300}}
```

---
## Case S34
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:4"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":3,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":3,"vital":0},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.103,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"1666da0cf8408349","nets":[{"body":{"hr":[81,-9,0.06,0],"map":[85.5,-20.5,0,0],"resp":[7.5,-14.5,0,0],"sbp":[129,-29,0,0],"spo2":[95,-3,0.05,0],"tmp":[0.2,-0.8,0.01,0]},"code":"000000","flips12":4,"id":"vital","trigrams":[0,0]},{"body":{"bil":[1.4,0.2,0.73,1],"cr":[0.76,-0.44,0.04,0],"glu":[174,34,0.97,1],"lac":null,"plt":[171,-21,0.17,0],"wbc":[4.4,0.4,0.65,1]},"code":"?00111","flips12":2,"id":"organ","moving":[5],"trigrams":[null,7]},{"body":{"be":null,"bun":[19,-1,0.41,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":1,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":34,"ts":1700000034,"ttl":300}}
```

---
## Case S25
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:3","high_flickering:6"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"organ","n_danger":6,"n_missing":4,"n_obs":14,"nets_danger":{"gas":1,"organ":3,"vital":2},"nets_obs":{"gas":2,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.928,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"2b3e2b7310e3bd74","nets":[{"body":{"hr":[100,10,0.95,1],"map":[72,-7,0.07,0],"resp":[23,1,0.68,1],"sbp":[106,-6,0.14,0],"spo2":[97,-5,0.01,0],"tmp":[0.8,-0.2,0.23,0]},"code":"001100","flips12":6,"id":"vital","moving":[3],"trigrams":[4,1]},{"body":{"bil":[1,-0.2,0.27,0],"cr":[1.69,0.49,0.98,1],"glu":[144,4,0.6,1],"lac":[1.21,-0.79,0.09,0],"plt":[85,65,0.99,1],"wbc":[-0.3,-3.7,0,0]},"code":"011001","flips12":1,"id":"organ","moving":[6],"trigrams":[6,4]},{"body":{"be":null,"bun":[57,37,1,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":null,"ph":null},"code":"????01","flips12":0,"id":"gas","moving":[5],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":25,"ts":1700000025,"ttl":300}}
```

---
## Case S18
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:7"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"tie","n_danger":2,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":1,"vital":1},"nets_obs":{"gas":3,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.788,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"3cdba76ab896d15c","nets":[{"body":{"hr":[89,-1,0.43,0],"map":[113,-48,0,0],"resp":[24,2,0.82,1],"sbp":[156,-56,0,0],"spo2":[94,-2,0.12,0],"tmp":[-0.6,-0.4,0.08,0]},"code":"001000","flips12":7,"id":"vital","moving":[4],"trigrams":[4,0]},{"body":{"bil":null,"cr":[0.41,-0.79,0,0],"glu":[96,-44,0.01,0],"lac":[1.1,-0.9,0.06,0],"plt":[406,-256,0,0],"wbc":[4.2,0.2,0.57,1]},"code":"000?10","flips12":1,"id":"organ","moving":[5],"trigrams":[0,null]},{"body":{"be":null,"bun":[13,-7,0.07,0],"fio2":null,"hco3":[27.6,-5.6,0,0],"pco2":[44,-12,0,0],"ph":null},"code":"?0?0?0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":18,"ts":1700000018,"ttl":300}}
```

---
## Case S11
```json
{"handoff":{"action_band":1,"from":"agent_a","pull_body":true,"reasons":["moving_axes:3","borderline_probability","high_flickering:13"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":1,"danger_leader":"vital","n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.276,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"09c5c847e00eedca","nets":[{"body":{"hr":[90,0,0.5,0],"map":[96,-31,0,0],"resp":[23,1,0.68,1],"sbp":[148,-48,0,0],"spo2":[96,-4,0.02,0],"tmp":[-0.2,-0.8,0.01,0]},"code":"001000","flips12":13,"id":"vital","moving":[3,4],"trigrams":[4,0]},{"body":{"bil":null,"cr":[0.58,-0.62,0.01,0],"glu":[116,-24,0.08,0],"lac":null,"plt":[218,-68,0.01,0],"wbc":[4,0,0.5,0]},"code":"?00?00","flips12":1,"id":"organ","moving":[5],"trigrams":[null,null]},{"body":{"be":null,"bun":[11,-9,0.03,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":11,"ts":1700000011,"ttl":300}}
```

---
## Case S12
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","borderline_probability","high_flickering:13"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"vital","n_danger":2,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":2},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.217,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"aae19f3fb92bdf53","nets":[{"body":{"hr":[90.5,0.5,0.54,1],"map":[69.5,-4.5,0.16,0],"resp":[24,2,0.82,1],"sbp":[122,-22,0,0],"spo2":[97,-5,0.01,0],"tmp":[0,-1,0,0]},"code":"001100","flips12":13,"id":"vital","moving":[4],"trigrams":[4,1]},{"body":{"bil":null,"cr":[0.86,-0.34,0.07,0],"glu":[134,-6,0.35,0],"lac":null,"plt":[282,-132,0,0],"wbc":[-1.2,-2.8,0.01,0]},"code":"?00?00","flips12":0,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"be":null,"bun":[17,-3,0.25,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":12,"ts":1700000012,"ttl":300}}
```

---
## Case S19
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:13"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":5,"n_missing":3,"n_obs":15,"nets_danger":{"gas":2,"organ":3,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.178,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"c19b78e6e5b0dabe","nets":[{"body":{"hr":[79,-11,0.04,0],"map":[116,-51,0,0],"resp":[22,0,0.5,0],"sbp":[142,-42,0,0],"spo2":[100,-8,0,0],"tmp":[-0.4,-0.6,0.03,0]},"code":"000000","flips12":13,"id":"vital","moving":[3],"trigrams":[0,0]},{"body":{"bil":null,"cr":[2.07,0.87,1,1],"glu":[164,24,0.92,1],"lac":[1.85,-0.15,0.39,0],"plt":[345,-195,0,0],"wbc":[9.4,5.4,1,1]},"code":"010?11","flips12":3,"id":"organ","moving":[1],"trigrams":[2,null]},{"body":{"be":null,"bun":[27,7,0.93,1],"fio2":[0.5,0.1,0.95,1],"hco3":null,"pco2":[34,-2,0.18,0],"ph":[7.4,-0.05,0.05,0]},"code":"0??011","flips12":3,"id":"gas","trigrams":[null,6]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":19,"ts":1700000019,"ttl":300}}
```

---
## Case S15
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:1","high_flickering:7"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"tie","n_danger":2,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.181,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"0bb9a2d1d8527bd9","nets":[{"body":{"hr":[89,-1,0.43,0],"map":[71,-6,0.1,0],"resp":[17,-5,0.02,0],"sbp":[97,3,0.71,1],"spo2":[100,-8,0,0],"tmp":[0,-1,0,0]},"code":"010000","flips12":7,"id":"vital","moving":[4],"trigrams":[2,0]},{"body":{"bil":null,"cr":[0.66,-0.54,0.02,0],"glu":[115,-25,0.08,0],"lac":null,"plt":[322,-172,0,0],"wbc":[8.8,4.8,1,1]},"code":"?00?10","flips12":0,"id":"organ","trigrams":[null,null]},{"body":{"be":null,"bun":[14,-6,0.1,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":15,"ts":1700000015,"ttl":300}}
```

---
## Case S16
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:3"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":5,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":3,"vital":2},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.123,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"9b726a487490f225","nets":[{"body":{"hr":[99,9,0.94,1],"map":[80,-15,0,0],"resp":[24,2,0.82,1],"sbp":[140,-40,0,0],"spo2":[98,-6,0,0],"tmp":[-0.1,-0.9,0,0]},"code":"001100","flips12":2,"id":"vital","trigrams":[4,1]},{"body":{"bil":[1.4,0.2,0.73,1],"cr":[1.28,0.08,0.65,1],"glu":[135,-5,0.38,0],"lac":null,"plt":[89,61,0.99,1],"wbc":[1.7,-2.3,0.03,0]},"code":"?11100","flips12":0,"id":"organ","moving":[2,6],"trigrams":[null,1]},{"body":{"be":null,"bun":[19,-1,0.41,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":16,"ts":1700000016,"ttl":300}}
```

---
## Case S21
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:4"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":4,"n_missing":7,"n_obs":11,"nets_danger":{"gas":1,"organ":2,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.14,"worst_net":"gas"},"explicit_missing":true,"icsp":"0.7","idem":"35f0560eab6fb0db","nets":[{"body":{"hr":[91,1,0.57,1],"map":[84,-19,0,0],"resp":[17,-5,0.02,0],"sbp":[124,-24,0,0],"spo2":[100,-8,0,0],"tmp":[-0.3,-0.7,0.01,0]},"code":"000100","flips12":1,"id":"vital","moving":[4],"trigrams":[0,1]},{"body":{"bil":null,"cr":[1.27,0.07,0.63,1],"glu":[206,66,1,1],"lac":null,"plt":[150,0,0.5,0],"wbc":[-2.7,-1.3,0.12,0]},"code":"?10?01","flips12":1,"id":"organ","moving":[2,3],"trigrams":[null,null]},{"body":{"be":null,"bun":[21,1,0.59,1],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????1","flips12":1,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":21,"ts":1700000021,"ttl":300}}
```

---
## Case S23
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","borderline_probability"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"vital","n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":1,"vital":3},"nets_obs":{"gas":4,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.617,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"99094a8323d3827a","nets":[{"body":{"hr":[118,28,1,1],"map":[124,-59,0,0],"resp":[24,2,0.82,1],"sbp":[179,-79,0,0],"spo2":[94,-2,0.12,0],"tmp":[1.9,0.9,1,1]},"code":"001110","flips12":1,"id":"vital","trigrams":[4,3]},{"body":{"bil":null,"cr":[1.01,-0.19,0.19,0],"glu":[135,-5,0.38,0],"lac":null,"plt":[270,-120,0,0],"wbc":[8,4,1,1]},"code":"?00?10","flips12":2,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"be":null,"bun":[17,-3,0.25,0],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":[40,-8,0,0],"ph":[7.38,-0.03,0.14,0]},"code":"0??000","flips12":0,"id":"gas","moving":[5],"trigrams":[null,0]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":23,"ts":1700000023,"ttl":300}}
```

---
## Case S36
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["borderline_probability"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"vital","n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":1},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.215,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"6e33305109264ff8","nets":[{"body":{"hr":[94,4,0.77,1],"map":[82,-17,0,0],"resp":[11,-11,0,0],"sbp":[122,-22,0,0],"spo2":[97,-5,0.01,0],"tmp":[-0.1,-0.9,0,0]},"code":"000100","flips12":1,"id":"vital","trigrams":[0,1]},{"body":{"bil":null,"cr":[0.72,-0.48,0.03,0],"glu":[88,-52,0.01,0],"lac":null,"plt":[385,-235,0,0],"wbc":[-0.4,-3.6,0,0]},"code":"?00?00","flips12":0,"id":"organ","trigrams":[null,null]},{"body":{"be":null,"bun":[2,-18,0,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":36,"ts":1700000036,"ttl":300}}
```

---
## Case S39
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.145,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"672c083dbd60a1ce","nets":[{"body":{"hr":[86,-4,0.23,0],"map":[90,-25,0,0],"resp":[22,0,0.5,0],"sbp":[122,-22,0,0],"spo2":[99,-7,0,0],"tmp":[-0.3,-0.7,0.01,0]},"code":"000000","flips12":3,"id":"vital","moving":[3],"trigrams":[0,0]},{"body":{"bil":null,"cr":[0.6,-0.6,0.01,0],"glu":[132,-8,0.31,0],"lac":null,"plt":[350,-200,0,0],"wbc":[9.4,5.4,1,1]},"code":"?00?10","flips12":1,"id":"organ","moving":[6],"trigrams":[null,null]},{"body":{"be":null,"bun":[10,-10,0.02,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":39,"ts":1700000039,"ttl":300}}
```

---
## Case S04
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"tie","n_danger":0,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":0,"vital":0},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.074,"worst_net":null},"explicit_missing":true,"icsp":"0.7","idem":"91bc2aa7c34dea42","nets":[{"body":{"hr":[69,-21,0,0],"map":[92,-27,0,0],"resp":[18,-4,0.05,0],"sbp":[132,-32,0,0],"spo2":[96,-4,0.02,0],"tmp":[-1,0,0.5,0]},"code":"000000","flips12":3,"id":"vital","moving":[5],"trigrams":[0,0]},{"body":{"bil":null,"cr":[1.2,0,0.5,0],"glu":[102,-38,0.02,0],"lac":null,"plt":[214,-64,0.01,0],"wbc":[-0.9,-3.1,0.01,0]},"code":"?00?00","flips12":0,"id":"organ","moving":[2],"trigrams":[null,null]},{"body":{"be":null,"bun":[17,-3,0.25,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":4,"ts":1700000004,"ttl":300}}
```

---
## Case S03
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":2,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":2,"vital":0},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.062,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"6636e1091ea7c92f","nets":[{"body":{"hr":[64,-26,0,0],"map":[102,-37,0,0],"resp":[21,-1,0.32,0],"sbp":[140,-40,0,0],"spo2":[100,-8,0,0],"tmp":[-0.8,-0.2,0.23,0]},"code":"000000","flips12":0,"id":"vital","moving":[3],"trigrams":[0,0]},{"body":{"bil":[0.7,-0.5,0.08,0],"cr":[1.09,-0.11,0.3,0],"glu":[167,27,0.94,1],"lac":null,"plt":[283,-133,0,0],"wbc":[7.6,3.6,1,1]},"code":"?00011","flips12":0,"id":"organ","moving":[2],"trigrams":[null,6]},{"body":{"be":null,"bun":[10,-10,0.02,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":3,"ts":1700000003,"ttl":300}}
```

---
## Case S30
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:6"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":3,"n_missing":6,"n_obs":12,"nets_danger":{"gas":0,"organ":2,"vital":1},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.169,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"7715fcaad6f2c8a2","nets":[{"body":{"hr":[96,6,0.86,1],"map":[65.5,-0.5,0.45,0],"resp":[21,-1,0.32,0],"sbp":[141.5,-41.5,0,0],"spo2":[96.5,-4.5,0.01,0],"tmp":[0.7,-0.3,0.14,0]},"code":"000100","flips12":6,"id":"vital","moving":[1,3],"trigrams":[0,1]},{"body":{"bil":[2.1,0.9,0.99,1],"cr":[0.65,-0.55,0.02,0],"glu":[94,-46,0.01,0],"lac":null,"plt":[340,-190,0,0],"wbc":[8.2,4.2,1,1]},"code":"?00110","flips12":0,"id":"organ","trigrams":[null,3]},{"body":{"be":null,"bun":[6,-14,0.01,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":30,"ts":1700000030,"ttl":300}}
```

---
## Case S17
```json
{"handoff":{"action_band":1,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":1,"danger_leader":"tie","n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":2,"organ":0,"vital":2},"nets_obs":{"gas":4,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.516,"worst_net":"gas"},"explicit_missing":true,"icsp":"0.7","idem":"2952475cea99e1c5","nets":[{"body":{"hr":[102,12,0.97,1],"map":[132,-67,0,0],"resp":[20,-2,0.18,0],"sbp":[139,-39,0,0],"spo2":[95,-3,0.05,0],"tmp":[1.9,0.9,1,1]},"code":"000110","flips12":2,"id":"vital","trigrams":[0,3]},{"body":{"bil":null,"cr":[1.02,-0.18,0.21,0],"glu":[122,-18,0.14,0],"lac":null,"plt":[202,-52,0.02,0],"wbc":[2.4,-1.6,0.08,0]},"code":"?00?00","flips12":1,"id":"organ","trigrams":[null,null]},{"body":{"be":null,"bun":[26,6,0.9,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":[31,1,0.68,1],"ph":[7.54,-0.19,0,0]},"code":"0??101","flips12":0,"id":"gas","moving":[4,5],"trigrams":[null,5]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":17,"ts":1700000017,"ttl":300}}
```

---
## Case S20
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","high_flickering:9"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"organ","n_danger":7,"n_missing":2,"n_obs":16,"nets_danger":{"gas":2,"organ":4,"vital":1},"nets_obs":{"gas":5,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.758,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"bc7620e7152ac0f0","nets":[{"body":{"hr":[84,-6,0.14,0],"map":[72,-7,0.07,0],"resp":[24,2,0.82,1],"sbp":[106,-6,0.14,0],"spo2":[95,-3,0.05,0],"tmp":[0.6,-0.4,0.08,0]},"code":"001000","flips12":9,"id":"vital","trigrams":[4,0]},{"body":{"bil":null,"cr":[3.87,2.67,1,1],"glu":[132,-8,0.31,0],"lac":[2.31,0.31,0.72,1],"plt":[80,70,0.99,1],"wbc":[10.1,6.1,1,1]},"code":"111?10","flips12":1,"id":"organ","moving":[6],"trigrams":[7,null]},{"body":{"be":[-4.1,2.1,0.96,1],"bun":[32,12,0.99,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":[35,-3,0.1,0],"ph":[7.37,-0.02,0.23,0]},"code":"0?1001","flips12":1,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":20,"ts":1700000020,"ttl":300}}
```

---
## Case S06
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:3","high_flickering:12"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":4,"n_missing":3,"n_obs":15,"nets_danger":{"gas":1,"organ":3,"vital":0},"nets_obs":{"gas":4,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.148,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"0aa5175740643e42","nets":[{"body":{"hr":[88,-2,0.35,0],"map":[90,-25,0,0],"resp":[12,-10,0,0],"sbp":[116,-16,0.01,0],"spo2":[100,-8,0,0],"tmp":[1,0,0.5,0]},"code":"000000","flips12":12,"id":"vital","moving":[4,5],"trigrams":[0,0]},{"body":{"bil":null,"cr":[1.35,0.15,0.75,1],"glu":[101,-39,0.02,0],"lac":[3.01,1.01,0.95,1],"plt":[69,81,1,1],"wbc":[2.6,-1.4,0.11,0]},"code":"111?00","flips12":5,"id":"organ","trigrams":[7,null]},{"body":{"be":null,"bun":[26,6,0.9,1],"fio2":[0.4,0,0.5,0],"hco3":null,"pco2":[38.3,-6.3,0.01,0],"ph":[7.46,-0.11,0,0]},"code":"0??001","flips12":1,"id":"gas","moving":[5],"trigrams":[null,4]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":6,"ts":1700000006,"ttl":300}}
```

---
## Case S37
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:1","high_flickering:6"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"organ","n_danger":1,"n_missing":7,"n_obs":11,"nets_danger":{"gas":0,"organ":1,"vital":0},"nets_obs":{"gas":1,"organ":4,"vital":6},"p_calibrated":true,"p_event":0.146,"worst_net":"organ"},"explicit_missing":true,"icsp":"0.7","idem":"c9ddfbae10196bad","nets":[{"body":{"hr":[90,0,0.5,0],"map":[119,-54,0,0],"resp":[15,-7,0.01,0],"sbp":[162,-62,0,0],"spo2":[97,-5,0.01,0],"tmp":[-0.5,-0.5,0.05,0]},"code":"000000","flips12":6,"id":"vital","moving":[4],"trigrams":[0,0]},{"body":{"bil":null,"cr":[0.79,-0.41,0.04,0],"glu":[114,-26,0.07,0],"lac":null,"plt":[211,-61,0.01,0],"wbc":[6.8,2.8,0.99,1]},"code":"?00?10","flips12":0,"id":"organ","trigrams":[null,null]},{"body":{"be":null,"bun":[12,-8,0.05,0],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????0","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":37,"ts":1700000037,"ttl":300}}
```

---
## Case S28
```json
{"handoff":{"action_band":2,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2","borderline_probability","high_flickering:10"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":2,"danger_leader":"vital","n_danger":4,"n_missing":4,"n_obs":14,"nets_danger":{"gas":0,"organ":0,"vital":4},"nets_obs":{"gas":2,"organ":6,"vital":6},"p_calibrated":true,"p_event":0.634,"worst_net":"vital"},"explicit_missing":true,"icsp":"0.7","idem":"45e2f37f404e1798","nets":[{"body":{"hr":[109,19,1,1],"map":[64,1,0.59,1],"resp":[19,-3,0.1,0],"sbp":[86,14,0.99,1],"spo2":[98,-6,0,0],"tmp":[1.5,0.5,0.95,1]},"code":"110110","flips12":10,"id":"vital","moving":[1],"trigrams":[3,3]},{"body":{"bil":[0.7,-0.5,0.08,0],"cr":[0.6,-0.6,0.01,0],"glu":[133,-7,0.33,0],"lac":[0.87,-1.13,0.03,0],"plt":[359,-209,0,0],"wbc":[3.4,-0.6,0.29,0]},"code":"000000","flips12":0,"id":"organ","moving":[6],"trigrams":[0,0]},{"body":{"be":null,"bun":[4,-16,0,0],"fio2":[0.21,-0.19,0,0],"hco3":null,"pco2":null,"ph":null},"code":"????00","flips12":0,"id":"gas","trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":28,"ts":1700000028,"ttl":300}}
```

---
## Case S02
```json
{"handoff":{"action_band":0,"from":"agent_a","pull_body":true,"reasons":["moving_axes:2"],"route":"LLM_DEEP_INSPECT","to":"llm_specialist"},"payload":{"alias_mode":"mnemonic","aliased":true,"as_of":"T","decision":{"action_band":0,"danger_leader":"tie","n_danger":3,"n_missing":6,"n_obs":12,"nets_danger":{"gas":1,"organ":1,"vital":1},"nets_obs":{"gas":1,"organ":5,"vital":6},"p_calibrated":true,"p_event":0.121,"worst_net":"gas"},"explicit_missing":true,"icsp":"0.7","idem":"4891a2aa6be79145","nets":[{"body":{"hr":[94,4,0.77,1],"map":[101,-36,0,0],"resp":[16,-6,0.01,0],"sbp":[132,-32,0,0],"spo2":[95,-3,0.05,0],"tmp":[0.2,-0.8,0.01,0]},"code":"000100","flips12":3,"id":"vital","trigrams":[0,1]},{"body":{"bil":[1.1,-0.1,0.38,0],"cr":[0.89,-0.31,0.09,0],"glu":[170,30,0.95,1],"lac":null,"plt":[166,-16,0.23,0],"wbc":[0,-4,0,0]},"code":"?00001","flips12":0,"id":"organ","moving":[4],"trigrams":[null,4]},{"body":{"be":null,"bun":[22,2,0.68,1],"fio2":null,"hco3":null,"pco2":null,"ph":null},"code":"?????1","flips12":0,"id":"gas","moving":[6],"trigrams":[null,null]}],"reg_hash":"98629085875c879b","registry":"icu_sepsis@3","seq":2,"ts":1700000002,"ttl":300}}
```