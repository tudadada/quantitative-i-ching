# ICSP v0.7 — Hardened & Alias-Compressed Multi-Agent State Protocol

Builds strictly on ICSP v0.6 invariants (3-state `'0'/'1'/'?'`, `consistent_round`, fuzzy transition band `0.3 < mu < 0.7`, `flips12`, `n_obs`-normalized counts, and 2-phase Tier-1 routing) while resolving the two remaining gaps identified in peer audit and security/network review:

## 1. Safe Alias Compression (Solving 18-Variable Payload Overhead)
- **Deterministic Net-Indexed Aliases (`v1..v6`, `o1..o6`, `g1..g6`):** Each net receives a unique prefix from its `id`, and layer `i` (1-based) receives `<prefix><i>`. Unlike `v0.1` (which stripped axis names entirely and caused bit-counting errors), `v0.7` keeps explicit alias keys inside `body` matching the exact layer position in `code`.
- **Session Handshake (`build_session_init`):** Sends the full 256-bit `reg_hash_full`, alias dictionary `axes_map` / `net_aliases`, and `actions` once when a session opens.
- **Wire Payload (`compact=True`):** Omits per-packet `axes` lists, redundant `k`/`danger`/`missing` arrays (deterministically reconstructed from `code` + `reg_hash`), and whitespace via canonical JSON. `expand_message(msg, reg)` reconstructs the full `v0.6`-equivalent packet losslessly.

## 2. Cryptographic Integrity, Anti-Replay, and Sanitization
- **RFC 8785 (JCS) Canonicalization (`icsp/canonical.py`):** Normalizes floats (e.g. `6.0 == 6`) and UTF-16 key ordering so Python, Rust, and JS nodes compute identical `reg_hash` digests (`16` hex / 64-bit wire, `64` hex / 256-bit handshake).
- **HMAC-SHA256 Authentication (`sig`):** Constant-time `hmac.compare_digest` verification over canonical payload prevents forged `PASS` messages or threshold tampering.
- **Anti-Replay & TTL (`ReplayGuard`):** Enforces monotonic `seq` per `(sender, registry)`, timestamp `ts` + `ttl`, and clock-skew bounds. `last_seq` advances **only after** full signature & contract validation succeeds (preventing seq-exhaustion DoS).
- **Idempotency (`idem`) & String Sanitization:** Blocks duplicate `AUTO_ACTION` triggers on retries and rejects control characters or markdown fence breakouts (` ``` `) in metadata forwarded to Tier-2 LLMs.

## 3. Stateful Tier-1 Operational Safeguards (`StatefulRouter`)
- **Graceful Schema Rollout (`accepted_hashes`):** Allows temporary dual-hash acceptance windows during `@2 -> @3` or threshold upgrades.
- **Stuck-Sensor Detection (`stuck_ticks_threshold`):** Escalates constant frozen readings to `LLM_DEEP_INSPECT` (`sensor_stuck:<axis>`) instead of misrouting stuck sensors to `PASS`.
- **Anti-Flapping Hysteresis (`inspect_cooldown_ticks`):** Prevents rapid `PASS <-> LLM_DEEP_INSPECT` oscillation near fuzzy boundaries.
- **Tier-2 Circuit Breaker & Sender Rate Limiting:** Trips into `DEGRADED_FALLBACK` on repeated LLM failures/429s and throttles senders flooding `REJECT_INVALID`.
