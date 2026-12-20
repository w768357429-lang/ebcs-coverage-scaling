"""High-precision check of the p_a = 0.1, four-copy block-wake B=16 comparison.

The canonical N = 40,000 run left the nominal-versus-MCS2 ordering unresolved at
rho = 0.5 and 0.8. This script repeats the same model with N = 200,000 and a fresh seed
(20261224), four-copy block wake gates at p_a = 0.1, at rho in {0.5, 0.8, 0.95, 0.99}.
It reports all B=16 candidates, the best point estimate, and the paired receiver-level
95% normal-approximation interval for the MCS2-minus-nominal difference.

Output: data/processed/block_wake_precision.json
"""
import json
import numpy as np

SEED = 20261224
N = 200_000
SIGMA = 6.0
PA = 0.1
BLOCK = 4
RHOS = [0.5, 0.8, 0.95, 0.99]
KMAX = 64
PT, PN, PL0, NEXP, THR = 20.0, -95.0, 40.0, 3.4, 5.0
GAINS = [0.0, 4.0, 6.0, 7.0, 9.0, 12.0]
STEPS = [("MCS3", 4.0, 1.5), ("MCS2", 7.0, 2.0), ("MCS1", 9.0, 3.0), ("MCS0", 12.0, 6.0)]
Z = 1.959963984540054


def paired_ci(a, b):
    diff = a.astype(np.int8) - b.astype(np.int8)
    se = float(diff.std(ddof=1) / np.sqrt(diff.size))
    m = float(diff.mean())
    return m, [round(m - Z * se, 6), round(m + Z * se, 6)], se


def run_rho(rho):
    rng = np.random.default_rng(SEED)
    d = rng.uniform(10.0, 400.0, N)
    x = rng.normal(0.0, SIGMA, N)
    m = {g: PT - (PL0 + 10.0 * NEXP * np.log10(d)) - PN - (THR - g) for g in GAINS}
    hits = {g: np.zeros(N, dtype=bool) for g in GAINS}
    offset = rng.integers(0, BLOCK, N)
    gate = rng.random(N) < PA
    snaps = {}
    target_c1 = None
    keq_g6 = None
    c1 = None
    for k in range(1, KMAX + 1):
        if k > 1:
            newblock = ((k - 1 + offset) % BLOCK == 0)
            draw = rng.random(N) < PA
            gate = np.where(newblock, draw, gate)
        for g in GAINS:
            hits[g] |= gate & ((m[g] + x) >= 0.0)
        if k == 1:
            c1 = {g: hits[g].copy() for g in GAINS}
            target_c1 = float(hits[6.0].mean())
        if keq_g6 is None and hits[0.0].mean() >= target_c1:
            keq_g6 = k
        if k in (2, 5, 8, 10, 16):
            snaps[k] = {g: hits[g].copy() for g in GAINS}
        if k < KMAX:
            x = rho * x + np.sqrt(1.0 - rho ** 2) * rng.normal(0.0, SIGMA, N)

    candidates = [("nominal", snaps[16][0.0])] + [
        (name, snaps[int(16 // r)][g]) for name, g, r in STEPS
    ]
    point = {name: float(arr.mean()) for name, arr in candidates}
    ranked = sorted(point, key=point.get, reverse=True)
    best, second = ranked[0], ranked[1]
    arrs = dict(candidates)
    diff, ci, se = paired_ci(arrs["MCS2"], arrs["nominal"])
    best_diff, best_ci, _ = paired_ci(arrs[best], arrs[second])

    return {
        "rho": rho,
        "seed": SEED,
        "N": N,
        "p_a": PA,
        "block_length": BLOCK,
        "k_eq_g6": keq_g6,
        "coverage_b16": {name: round(v, 5) for name, v in point.items()},
        "best": best,
        "runner_up": second,
        "margin": round(point[best] - point[second], 6),
        "margin_ci95": best_ci,
        "tie_at_95": bool(best_ci[0] <= 0.0 <= best_ci[1]),
        "mcs2_minus_nominal": round(diff, 6),
        "mcs2_minus_nominal_ci95": ci,
        "mcs2_vs_nominal_tie": bool(ci[0] <= 0.0 <= ci[1]),
        "mcs2_vs_nominal_se": round(se, 6),
    }


def main():
    out = {
        "method": "fresh-seed high-precision block-wake B=16 check; paired receiver-level 95% normal-approximation CI",
        "seed": SEED,
        "N": N,
        "p_a": PA,
        "block_length": BLOCK,
        "sigma": SIGMA,
        "rows": [],
    }
    for rho in RHOS:
        row = run_rho(rho)
        out["rows"].append(row)
        print(f"rho={rho}: best={row['best']} runner={row['runner_up']} "
              f"MCS2-nominal={row['mcs2_minus_nominal']:+.5f} "
              f"CI={row['mcs2_minus_nominal_ci95']} tie={row['mcs2_vs_nominal_tie']} "
              f"k_eq_g6={row['k_eq_g6']}", flush=True)
    json.dump(out, open("data/processed/block_wake_precision.json", "w"), indent=1)
    print("wrote data/processed/block_wake_precision.json")


if __name__ == "__main__":
    main()