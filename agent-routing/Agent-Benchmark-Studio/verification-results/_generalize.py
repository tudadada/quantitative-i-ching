"""Hold-out robustness check: same two policies, task-id ranges the project never reports.

Imports the project's own modules read-only; writes nothing outside verification-results.
"""
import json
import numpy as np
from math import comb

from state_routing import StateRouter, run
from state_routing.demo import Fixture, Rules
from state_routing.pilot import train

counts, rates = train()
policies = {'muc2': StateRouter(counts, rates), 'rules': Rules()}

RANGES = {
    'project_test_10000_10399': range(10000, 10400),
    'holdout_20000_20399': range(20000, 20400),
    'holdout_30000_30399': range(30000, 30400),
    'holdout_large_40000_41999': range(40000, 42000),
    'overlaps_training_ids_0_399': range(0, 400),
}

rng = np.random.default_rng(20261212)
report = {}
for label, ids in RANGES.items():
    rec = {}
    for name, policy in policies.items():
        correct, cost = [], []
        for tid in ids:
            fx = Fixture(tid)
            res = run(fx, policy)
            correct.append(res.answer.text == fx.task.gold)
            cost.append(res.tool_cost)
        rec[name] = {'correct': np.array(correct, dtype=int), 'cost': np.array(cost, dtype=float)}
    c2, cr = rec['muc2']['correct'], rec['rules']['correct']
    t2, tr = rec['muc2']['cost'], rec['rules']['cost']
    n = len(c2)
    idx = rng.integers(0, n, size=(8000, n))
    b = int(((c2 == 1) & (cr == 0)).sum())
    c = int(((c2 == 0) & (cr == 1)).sum())
    m = b + c
    p = min(1.0, sum(comb(m, k) for k in range(0, min(b, c) + 1)) / 2 ** m * 2) if m else 1.0

    def ci(v):
        return [round(float(x), 4) for x in np.quantile(v, [0.025, 0.975])]

    d_acc = c2 - cr
    d_cost = t2 - tr
    du = (c2 - 0.06 * t2) - (cr - 0.06 * tr)
    report[label] = {
        'n': n,
        'correct_muc2': int(c2.sum()), 'correct_rules': int(cr.sum()),
        'accuracy_muc2': round(float(c2.mean()), 4), 'accuracy_rules': round(float(cr.mean()), 4),
        'cost_per_correct_muc2': round(float(t2.sum() / c2.sum()), 4),
        'cost_per_correct_rules': round(float(tr.sum() / cr.sum()), 4),
        'mcnemar_p': round(p, 4),
        'accuracy_delta': round(float(d_acc.mean()), 4),
        'accuracy_delta_ci95': ci(d_acc[idx].mean(axis=1)),
        'mean_cost_delta': round(float(d_cost.mean()), 4),
        'mean_cost_delta_ci95': ci(d_cost[idx].mean(axis=1)),
        'utility_delta': round(float(du.mean()), 4),
        'utility_delta_ci95': ci(du[idx].mean(axis=1)),
    }

print(json.dumps(report, indent=2, ensure_ascii=False))
json.dump(report, open('verification-results/holdout-robustness.json', 'w', encoding='utf-8'),
          indent=2, ensure_ascii=False)
