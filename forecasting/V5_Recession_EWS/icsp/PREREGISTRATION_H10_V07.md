# Preregistration H10 — Verification of ICSP v0.7 (English `@3` + Alias Compression) on Light & Ultra-Light LLMs

**Locked prior to generating H10 prompts or launching any LLM evaluation.**

## 1. Hypotheses
1. **Alias Safety (`H10-Alias`):** Replacing repeated full axis names with deterministic net-indexed aliases (`w1..w5` for `usgs_estuary@3`; `v1..v6`, `o1..o6`, `g1..g6` for `icu_sepsis@3`) plus `registry_card_v07()` preserves `A1–A4 >= 0.975` and `A5 >= 0.95` on `flash` and `flash_lite`, avoiding the `v0.1` positional bit-counting regression (`0.775`).
2. **Length & Compression (`H10-Length`):** In `compact` wire format, `ICSP v0.7` (`F7`) is strictly shorter than raw time-series JSON (`J`) in **both** 5-variable (`water`) and 18-variable (`sepsis`) domains (`msg_chars(F7) < msg_chars(J)`).
3. **English-Unified Small-LLM Reliability (`H10-EN`):** Eliminating mixed Vietnamese diacritics removes spelling/accent failures (`"khong"`, `"khôâng"`) previously observed on `flash_lite`, while retaining `D1_agree = 1.000` and `A5_acc = 1.000` advantage over raw `J` and `C` (CSV).

## 2. Experimental Design
- Exact same 40 balanced cases (`20` positive / `20` negative) from `H9a` (`water`, seed `907`) and `H9b` (`sepsis`, seed `909`).
- Conditions (all prompts, schemas, questions, and expected answers in English):
  - `J`: raw time-series JSON (`12h` water, `6h` sepsis)
  - `C`: raw time-series CSV (`12h` water, `6h` sepsis)
  - `F7`: ICSP v0.7 compact alias-compressed payload (`@3` English registry + `registry_card_v07`)
  - `T2_7`: 2-phase `T1+T2` pipeline on `LLM_DEEP_INSPECT` subset
- Blinded readers: `pure-reader` subagents (`read_file` + `send_message` only; `run_command` strictly prohibited; `answer_key.json` physically sequestered outside workspace during execution).
- Models: `flash` and `flash_lite` (2 readers `a`, `b` per condition with independent randomized case orders).

## 3. Evaluation Criteria
Same 5 criteria as H9 for `F7 vs J` and `F7 vs C`:
1. Consistency: `(|\Delta C1|_base - |\Delta C1|_F7 >= 2.0)` and `D1_agree(F7) >= D1_agree(base)`
2. Threshold reading (`A1–A4`): `A_acc(F7) >= A_acc(base) - 0.01`
3. Multi-net / count structure (`A5`): `A5_acc(F7) >= 0.95`
4. Calibration (`Brier`): `Brier(F7) <= Brier(base) + 0.01`
5. Compactness (`msg_chars`): `msg_chars(F7) < msg_chars(base)`
- All missing cases, missing keys, and malformed JSON objects are recorded and reported transparently.
