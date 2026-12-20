"""Independent-seed replication of the equal-airtime-budget winner.

Repeats the rho = 0.8 equal-budget comparison with three fresh seeds that are not used
by the canonical tables or the bootstrap (20261221--20261223), N = 40,000 receivers,
sigma = 6 dB, p_a in {1, 0.3}, B in {16, 32, 64}. For each row it reports the best
candidate, runner-up, margin and a paired receiver-level 95% bootstrap interval on the
best-minus-runner-up difference (B = 2000 per seed), matching the criterion in
code/17_equal_budget_ci.py.

Output: data/processed/independent_seed_budget.json
"""
import json
import numpy as np

SEEDS = [20261221, 20261222, 20261223]
N = 40_000
SIGMA = 6.0
RHO = 0.8
KMAX = 64
PT, PN, PL0, NEXP, THR = 20.0, -95.0, 40.0, 3.4, 5.0
GAINS = [0.0, 4.0, 7.0, 9.0, 12.0]
STEPS = [("MCS3", 4.0, 1.5), ("MCS2", 7.0, 2.0), ("MCS1", 9.0, 3.0), ("MCS0", 12.0, 6.0)]
BUDGETS = [16, 32, 64]
BOOT = 2000


def receiver_curves(seed, pa):
    rng = np.random.default_rng(seed)
    d = rng.uniform(10.0, 400.0, N)
    m = {g: PT - (PL0 + 10.0 * NEXP * np.log10(d)) - PN - (THR - g) for g in GAINS}
    x = rng.normal(0.0, SIGMA, N)
    state = {g: np.zeros(N, dtype=bool) for g in GAINS}
    curves = {g: np.zeros((N, KMAX), dtype=bool) for g in GAINS}
    for k in range(1, KMAX + 1):
        awake = np.ones(N, dtype=bool) if pa >= 1.0 else (rng.random(N) < pa)
        for g in GAINS:
            state[g] |= awake & ((m[g] + x) >= 0.0)
            curves[g][:, k - 1] = state[g]
        if k < KMAX:
            x = RHO * x + np.sqrt(1.0 - RHO ** 2) * rng.normal(0.0, SIGMA, N)
    return curves


def main():
    out = {
        "method": "independent-seed replication of equal-budget winner; paired receiver bootstrap for best-minus-runner-up",
        "seeds": SEEDS,
        "N": N,
        "B": BOOT,
        "sigma": SIGMA,
        "rho": RHO,
        "rows": [],
    }
    for seed in SEEDS:
        for pa in (1.0, 0.3):
            curves = receiver_curves(seed, pa)
            boot_rng = np.random.default_rng(seed + 1)
            idx_sets = [boot_rng.integers(0, N, N) for _ in range(BOOT)]
            for budget in BUDGETS:
                candidates = [("nominal", 0.0, budget)] + [
                    (name, g, int(budget // r)) for name, g, r in STEPS
                ]
                point = {name: float(curves[g][:, k - 1].mean()) for name, g, k in candidates}
                ranked = sorted(point, key=point.get, reverse=True)
                best, second = ranked[0], ranked[1]
                arrays = {name: curves[g][:, k - 1] for name, g, k in candidates}
                diffs = np.empty(BOOT)
                wins = np.zeros(BOOT, dtype=bool)
                for b, idx in enumerate(idx_sets):
                    vals = {name: float(arr[idx].mean()) for name, arr in arrays.items()}
                    diffs[b] = vals[best] - vals[second]
                    wins[b] = (max(vals, key=vals.get) == best)
                lo, hi = np.percentile(diffs, [2.5, 97.5])
                row = {
                    "seed": seed,
                    "p_a": pa,
                    "B": budget,
                    "coverage": {k: round(v, 4) for k, v in point.items()},
                    "best": best,
                    "runner_up": second,
                    "margin": round(point[best] - point[second], 5),
                    "diff_ci95": [round(float(lo), 5), round(float(hi), 5)],
                    "best_bootstrap_frequency": round(float(wins.mean()), 4),
                    "tie_at_95": bool(lo <= 0.0 <= hi),
                }
                out["rows"].append(row)
                print(f"seed={seed} pa={pa:<3} B={budget:<2} best={best} runner={second} "
                      f"margin={row['margin']:.4f} CI={row['diff_ci95']} tie={row['tie_at_95']}",
                      flush=True)
    json.dump(out, open("data/processed/independent_seed_budget.json", "w"), indent=1)
    print("wrote data/processed/independent_seed_budget.json")


if __name__ == "__main__":
    main()