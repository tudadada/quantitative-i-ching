"""Quickstart multi-domain simulation showcase for Fuzzy Hypercube Platform."""

import numpy as np

from domains import get_domain_profile, list_domain_profiles
from pipelines import UniversalMonitor


def simulate_domain(domain_id: str) -> None:
    prof = get_domain_profile(domain_id)
    mon = UniversalMonitor(prof, instance_id=f"{domain_id}-demo")

    nom = []
    bad = []
    for cl in prof.clusters:
        for ax in cl.axes:
            lo, hi = ax.min_val, ax.max_val
            if ax.polarity.value == "high":
                nom.append(lo + 0.15 * (hi - lo))
                bad.append(lo + 0.92 * (hi - lo))
            elif ax.polarity.value == "low":
                nom.append(lo + 0.85 * (hi - lo))
                bad.append(lo + 0.08 * (hi - lo))
            else:
                nom.append(0.5 * (lo + hi))
                bad.append(hi)

    nom_arr = np.array(nom, dtype=float)
    bad_arr = np.array(bad, dtype=float)

    print(f"=== {prof.title} ({domain_id}) | {len(prof.clusters)} clusters, {prof.total_axes} axes ===")
    for t in range(1, 15):
        vec = nom_arr if t < 5 or t > 10 else bad_arr
        res = mon.step(vec)
        if res["event"] in ("NEW_INCIDENT", "RESOLVED", "SUPPRESSED_SPIKE") or t in (1, 5, 8, 14):
            sub_str = ", ".join(f"{s['name']}={s['risk']*100:.0f}%" for s in res["subsystems"])
            print(f"  tick={t:2d} | event={res['event']:<14} | risk={res['risk']*100:5.1f}% | tension={res['internal_tension']*100:5.1f}% | {sub_str}")
    print()


if __name__ == "__main__":
    for d in list_domain_profiles():
        simulate_domain(d)
