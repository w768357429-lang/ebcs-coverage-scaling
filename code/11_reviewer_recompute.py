"""Recompute exchange rates on every integer K and equal-airtime-budget curves.

Computes integer K_eq without grid truncation and evaluates fixed-budget comparisons.
All simulations use the paper's model and seed; no external data.
Outputs:
  data/processed/keq_tail.json      K_eq on integer K (1..1024) for p_a in {1, 0.3, 0.1}
  data/processed/equal_budget.json  C(B;0) versus C(floor(B/r);g), B in {16,32,64}
"""
import json
import numpy as np

SEED = 20261205
N = 40_000
SIGMA = 6.0
PT, PN, PL0, NEXP, THR = 20.0, -95.0, 40.0, 3.4, 5.0
RHOS = [0.0, 0.5, 0.8, 0.95, 0.99]
PAS = [1.0, 0.3, 0.1]
KMAX = 1024
GAINS = [0.0, 3.0, 4.0, 6.0, 7.0, 9.0, 12.0]
# MCS4 reference: target MCS, gain g, airtime ratio r
STEPS = [("MCS3", 4.0, 1.5), ("MCS2", 7.0, 2.0), ("MCS1", 9.0, 3.0), ("MCS0", 12.0, 6.0)]
BUDGETS = [16, 32, 64]


def all_curves(rho, pa, kmax=KMAX):
    """Return {g: [C(1), ..., C(kmax)]} with common random numbers across g."""
    rng = np.random.default_rng(SEED)
    d = rng.uniform(10.0, 400.0, N)
    m = {g: PT - (PL0 + 10 * NEXP * np.log10(d)) - PN - (THR - g) for g in GAINS}
    x = rng.normal(0.0, SIGMA, N)
    hit = {g: np.zeros(N, dtype=bool) for g in GAINS}
    curves = {g: [] for g in GAINS}
    for k in range(1, kmax + 1):
        awake = np.ones(N, dtype=bool) if pa >= 1.0 else (rng.random(N) < pa)
        for g in GAINS:
            hit[g] |= awake & ((m[g] + x) >= 0.0)
            curves[g].append(float(hit[g].mean()))
        if k < kmax:
            x = rho * x + np.sqrt(1.0 - rho ** 2) * rng.normal(0.0, SIGMA, N)
    return curves


def crossing(base, target):
    """Smallest integer k with base[k-1] >= target plus log-linear interpolation."""
    if base[0] >= target:
        return 1, 1.0
    for k in range(2, len(base) + 1):
        if base[k - 1] >= target:
            lo, hi = base[k - 2], base[k - 1]
            frac = (target - lo) / (hi - lo) if hi > lo else 0.0
            interp = 2.0 ** (np.log2(k - 1) + frac * (np.log2(k) - np.log2(k - 1)))
            return k, round(float(interp), 2)
    return None, None


keq = {"sigma": SIGMA, "N": N, "seed": SEED, "kmax": KMAX, "by_pa": {}}
equal_budget = {"sigma": SIGMA, "N": N, "seed": SEED, "rho": 0.8,
                "budgets": BUDGETS, "rows": []}
all_pa_curves = {}

for pa in PAS:
    keq["by_pa"][str(pa)] = {}
    for rho in RHOS:
        curves = all_curves(rho, pa)
        all_pa_curves[(pa, rho)] = curves
        cells = {}
        for g in [3.0, 4.0, 6.0, 7.0, 9.0, 12.0]:
            target = curves[g][0]
            k_int, k_interp = crossing(curves[0.0], target)
            cells[str(g)] = {
                "target_C1": round(target, 5),
                "k_eq_int": k_int if k_int is not None else ">1024",
                "k_eq_interp": k_interp if k_interp is not None else ">1024",
                "C_at_k_eq": round(curves[0.0][k_int - 1], 5) if k_int is not None else None,
            }
        keq["by_pa"][str(pa)][str(rho)] = cells
        print(f"K_eq pa={pa:<3} rho={rho:<4} " +
              " ".join(f"g{g:g}:{cells[str(g)]['k_eq_int']}" for g in (3.0, 6.0, 9.0)), flush=True)

# Equal-budget comparisons at rho=0.8 for pa=1 and 0.3 (and all budgets on the same curve)
for pa in (1.0, 0.3):
    curves = all_pa_curves[(pa, 0.8)]
    for B in BUDGETS:
        row = {"p_a": pa, "B": B, "nominal": round(curves[0.0][B - 1], 4), "steps": {}}
        for name, g, r in STEPS:
            k = int(B // r)
            c = round(curves[g][k - 1], 4) if k >= 1 else None
            row["steps"][name] = {"g": g, "r": r, "K": k, "coverage": c}
        vals = {"nominal": row["nominal"], **{n: d["coverage"] for n, d in row["steps"].items()}}
        row["best"] = max(vals, key=vals.get)
        equal_budget["rows"].append(row)
        print(f"B={B} pa={pa}: " + " ".join(f"{k}={v:.3f}" for k, v in vals.items()) +
              f" -> {row['best']}", flush=True)

json.dump(keq, open("data/processed/keq_tail.json", "w"), indent=1)
json.dump(equal_budget, open("data/processed/equal_budget.json", "w"), indent=1)
print("wrote data/processed/keq_tail.json and equal_budget.json")