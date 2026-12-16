"""Independent paired analysis of the 400-case simulation output. Read-only on project data."""
import json
import numpy as np

d = json.load(open('verification-results/run1-simulation-400.json', encoding='utf-8'))
L2 = d['rows']['Mức 2']
RU = d['rows']['Luật cố định']
assert [r['id'] for r in L2] == [r['id'] for r in RU], "rows are not paired by task id"

c2 = np.array([r['correct'] for r in L2], dtype=int)
cr = np.array([r['correct'] for r in RU], dtype=int)
t2 = np.array([r['tool_units'] for r in L2], dtype=float)
tr = np.array([r['tool_units'] for r in RU], dtype=float)

out = {'n_cases': len(c2)}
out['correct'] = {'muc2': int(c2.sum()), 'rules': int(cr.sum())}
out['tool_units_total'] = {'muc2': float(t2.sum()), 'rules': float(tr.sum())}
out['tool_units_per_correct'] = {'muc2': float(t2.sum() / c2.sum()),
                                 'rules': float(tr.sum() / cr.sum())}

# McNemar exact test on the paired accuracy table
b = int(((c2 == 1) & (cr == 0)).sum())
c = int(((c2 == 0) & (cr == 1)).sum())
from math import comb
n = b + c
p = min(1.0, sum(comb(n, k) for k in range(0, min(b, c) + 1)) / 2 ** n * 2) if n else 1.0
out['mcnemar'] = {'muc2_only_correct': b, 'rules_only_correct': c,
                  'discordant': n, 'exact_two_sided_p': p}

# Paired bootstrap, verifier-chosen seed (not the project's 622)
rng = np.random.default_rng(20261212)
idx = rng.integers(0, len(c2), size=(20000, len(c2)))


def ci(v):
    return [float(x) for x in np.quantile(v, [0.025, 0.975])]


d_acc = c2 - cr
out['bootstrap_accuracy_delta'] = {'point': float(d_acc.mean()),
                                   'ci95': ci(d_acc[idx].mean(axis=1))}
d_cost = t2 - tr
out['bootstrap_mean_tool_units_delta'] = {'point': float(d_cost.mean()),
                                          'ci95': ci(d_cost[idx].mean(axis=1))}
bs = t2[idx].sum(axis=1) / np.maximum(c2[idx].sum(axis=1), 1)
br = tr[idx].sum(axis=1) / np.maximum(cr[idx].sum(axis=1), 1)
out['bootstrap_cost_per_correct_delta'] = {
    'point': float(t2.sum() / c2.sum() - tr.sum() / cr.sum()), 'ci95': ci(bs - br)}

# Utility exactly as the project defines it: correct - 0.06 * tool_units
du = (c2 - 0.06 * t2) - (cr - 0.06 * tr)
out['bootstrap_utility_delta'] = {'point': float(du.mean()), 'ci95': ci(du[idx].mean(axis=1))}

print(json.dumps(out, indent=2, ensure_ascii=False))
json.dump(out, open('verification-results/stats-simulation-400.json', 'w', encoding='utf-8'),
          indent=2, ensure_ascii=False)
