# Protocol fixed before the first run

Question: Does an action-conditioned one-bit transition prior improve offline research-agent routing over a uniform prior or a simple rule?

Three policies use exactly the same evidence tools, six observable flags and five-unit budget. The flags are missing evidence, disagreement, absence of verified evidence, tool blocked, last action stalled, and absence of a primary source. Remaining budget is tracked separately. Search costs 1, independent verification costs 2, and recovering a blocked tool costs 1. Answering ends the episode at no extra cost.

Use controlled document fixtures with canonical values, conflicting documents, unavailable documents and simulated tool errors. The agent selects a value using the best accessible evidence. Exact answer match is the outcome. Split by disjoint task IDs: exploratory logging on tasks 0–799 with 3 exploratory passes per task, evaluation on tasks 10000–10399. Gold values are used for training outcome estimates and evaluation only, never in the policy inputs. Tools are deterministic for each task and policy interaction history.

Fit the same action-conditioned Markov decision process twice. Transition pseudocount mass 6, stay weight 0.70. Distribute the remaining 0.30 uniformly among either all 63 other states or the 6 one-bit neighbors. Observed transitions can change multiple flags. Both learned policies share the same answer reward estimates and optimize expected accuracy minus 0.06 per tool-cost unit. Include a deterministic rules baseline. Score accuracy, average cost and cost per correct answer. Report paired 95% percentile bootstrap intervals over tasks (2000 draws, seed 622). Primary criterion: positive lower bound on utility increase versus both baselines. Report accuracy and cost effects even when criterion fails. No retuning after viewing test results.

This is a controlled workflow test with synthetic document and tool logs. It measures the routing layer under these assumptions, not live LLM quality or actual API token cost.
