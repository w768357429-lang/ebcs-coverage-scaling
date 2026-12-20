"""Paired receiver-bootstrap 95% intervals for the integer exchange count K_eq.

For each (p_a, rho) cell, simulate the baseline first-hit index of each of the
40,000 receivers at g = 0 and the single-copy success of a g-dB more robust copy
on the same receiver draw (common random numbers). Resample receivers with
replacement B = 2000 times; in each resample recompute C(K; 0) and the target
C(1; g), then find the smallest integer K that reaches the target.
The point estimates are checked against data/processed/keq_tail.json before writing.

Output: data/processed/keq_uncertainty.json
"""
import json
import numpy as np

BASE_SEED = 20261205
BOOT_SEED = 20261219
N = 40_000
SIGMA = 6.0
PT, PN, PL0, NEXP, THR = 20.0, -95.0, 40.0, 3.4, 5.0
RHOS = [0.0, 0.5, 0.8, 0.95, 0.99]
PAS = [1.0, 0.3]
GAINS = [3.0, 4.0, 6.0, 7.0, 9.0, 12.0]
KMAX = 1024
B = 2000


def point_and_targets(pa, rho):
    rng = np.random.default_rng(BASE_SEED)
    d = rng.uniform(10.0, 400.0, N)
    m0 = PT - (PL0 + 10.0 * NEXP * np.log10(d)) - PN - THR
    x = rng.normal(0.0, SIGMA, N)
    awake = np.ones(N, dtype=bool) if pa >= 1.0 else (rng.random(N) < pa)
    hit0 = awake & ((m0 + x) >= 0.0)
    first = np.full(N, KMAX + 1, dtype=np.int16)
    first[hit0] = 1
    target_hit = np.column_stack([awake & ((m0 + g + x) >= 0.0) for g in GAINS])
    for k in range(2, KMAX + 1):
        x = rho * x + np.sqrt(1.0 - rho ** 2) * rng.normal(0.0, SIGMA, N)
        awake = np.ones(N, dtype=bool) if pa >= 1.0 else (rng.random(N) < pa)
        hit0 = awake & ((m0 + x) >= 0.0)
        first[hit0 & (first == KMAX + 1)] = k
    return first, target_hit


def k_from_sample(first_sample, target):
    counts = np.bincount(first_sample, minlength=KMAX + 2)[1:KMAX + 1]
    cdf = np.cumsum(counts) / first_sample.size
    k = int(np.searchsorted(cdf, target, side="left") + 1)
    if k > KMAX or (k == KMAX and target > cdf[-1]):
        return KMAX + 1
    return k


def main():
    ref = json.load(open("data/processed/keq_tail.json"))
    boot_rng = np.random.default_rng(BOOT_SEED)
    out = {
        "method": "paired receiver bootstrap (resample receivers with replacement)",
        "base_seed": BASE_SEED,
        "bootstrap_seed": BOOT_SEED,
        "N": N,
        "B": B,
        "sigma": SIGMA,
        "kmax": KMAX,
        "by_pa": {},
    }
    table2_halfwidths = []
    for pa in PAS:
        out["by_pa"][str(pa)] = {}
        for rho in RHOS:
            first, target_hit = point_and_targets(pa, rho)
            cells = {}
            # point estimates on the full sample
            cdf = np.cumsum(np.bincount(first, minlength=KMAX + 2)[1:KMAX + 1]) / N
            for gi, g in enumerate(GAINS):
                tgt = float(target_hit[:, gi].mean())
                k_point = int(np.searchsorted(cdf, tgt, side="left") + 1)
                if tgt > cdf[-1]:
                    k_point = KMAX + 1
                rep = ref["by_pa"][str(pa)][str(rho)][str(g)]["k_eq_int"]
                rep_str = ">1024" if k_point == KMAX + 1 else str(k_point)
                if str(rep) != rep_str:
                    raise RuntimeError(f"K_eq mismatch pa={pa} rho={rho} g={g}: {rep} vs {rep_str}")
                cells[str(g)] = {
                    "k_eq_int": rep,
                    "boot_median": None,
                    "ci95": None,
                    "ci95_over_kmax": False,
                }
            boot = np.zeros((B, len(GAINS)), dtype=np.int16)
            for b in range(B):
                idx = boot_rng.integers(0, N, N)
                tg = target_hit[idx].mean(axis=0)
                cnt = np.bincount(first[idx], minlength=KMAX + 2)[1:KMAX + 1]
                cdf_b = np.cumsum(cnt) / N
                kk = np.searchsorted(cdf_b, tg, side="left") + 1
                kk[(kk > KMAX) | ((kk == KMAX) & (tg > cdf_b[-1]))] = KMAX + 1
                boot[b] = kk
            for gi, g in enumerate(GAINS):
                vals = boot[:, gi].astype(float)
                lo, hi = np.percentile(vals, [2.5, 97.5])
                lo_i, hi_i = int(round(lo)), int(round(hi))
                med = float(np.median(vals))
                cell = cells[str(g)]
                cell["boot_median"] = med
                cell["ci95_over_kmax"] = bool(hi_i >= KMAX + 1)
                cell["ci95"] = [lo_i, hi_i]
                if g in (3.0, 6.0, 9.0):
                    table2_halfwidths.append((hi_i - lo_i) / 2.0)
            out["by_pa"][str(pa)][str(rho)] = cells
            print(f"pa={pa:<3} rho={rho:<4} " +
                  " ".join(f"g{g:g}:{cells[str(g)]['k_eq_int']} {cells[str(g)]['ci95']}" for g in (6.0, 9.0)),
                  flush=True)

    out["table2_max_ci95_halfwidth"] = int(round(max(table2_halfwidths)))
    json.dump(out, open("data/processed/keq_uncertainty.json", "w"), indent=1)
    print("max Table 2 95% CI half-width:", out["table2_max_ci95_halfwidth"])
    print("wrote data/processed/keq_uncertainty.json")


if __name__ == "__main__":
    main()