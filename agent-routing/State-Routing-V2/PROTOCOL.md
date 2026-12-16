# Frozen evaluation protocol

Keep 64 observable states, cost 1 for search, 2 for verification, 1 for recovery, and budget 5. Compare fixed rules, one-step planning, and finite-horizon planning. The two planners share identical transition and answer-reward estimates from the existing pilot. The one-step planner evaluates a tool call followed immediately by answering. The finite-horizon planner accounts for additional affordable calls. Both use the same uniform transition prior and cost penalty 0.06. Freeze policies after training on the original 800 simulated tasks.

Evaluate matched tasks across baseline, frequently blocked, and weak-primary-source stress tests. Use 400 tasks per scenario with disjoint task IDs from training. All policies see identical task fixtures within each scenario. Baseline IDs 10000–10399 preserve comparability. Stress test IDs 11000–11399 and 12000–12399 are held out; alter tool behavior before revealing responses, using deterministic random draws. Stress tests describe synthetic shifts, not field frequencies.

Primary comparison on the pooled held-out tasks: finite-horizon versus one-step. Compute utility as correct minus 0.06 times cost. Require 95% paired bootstrap lower bound greater than zero for incremental planning value. Also report exact-answer rate, mean cost and cost per correct outcome. Direct comparison against fixed rules is secondary. Report scenario breakdowns without separate significance claims. No tuning after results.

A real LLM and corpus are needed for field validation. This package measures control decisions and simulated costs; it does not measure tokens or real API spend.
