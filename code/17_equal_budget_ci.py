"""Paired receiver-bootstrap intervals for the equal-airtime-budget table.

Re-simulates the rho = 0.8 curves with the same seed and draw order as
code/11_exchange_recompute.py, checks the point estimates against
data/processed/equal_budget.json, then resamples receivers with replacement
(B = 2000, bootstrap seed 20261219) to quantify the winner-versus-runner-up
margin in each budget row.

Output: data/processed/equal_budget_ci.json
"""
import json
import numpy as np

SEED = 20261205
BOOT_SEED = 20261219
N = 40_000
SIGMA = 6.0
RHO = 0.8
KMAX = 64
PT, PN, PL0, NEXP, THR = 20.0, -95.0, 40.0, 3.4, 5.0
GAINS = [0.0, 4.0, 7.0, 9.0, 12.0]
STEPS = [("MCS3", 4.0, 1.5), ("MCS2", 7.0, 2.0), ("MCS1", 9.0, 3.0), ("MCS0", 12.0, 6.0)]
BUDGETS = [16, 32, 64]
BOOT = 2000


def receiver_curves(pa):
    """Per-receiver cumulative hit arrays shape (N, KMAX) for each gain."""
    rng = np.random.default_rng(SEED)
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
    ref = json.load(open("data/processed/equal_budget.json"))
    ref_rows = {(r["B"], r["p_a"]): r for r in ref["rows"]}
    boot_rng = np.random.default_rng(BOOT_SEED)
    out = {
        "method": "paired receiver bootstrap over equal-budget candidates; winner-minus-runner-up difference",
        "base_seed": SEED,
        "bootstrap_seed": BOOT_SEED,
        "N": N,
        "B": BOOT,
        "sigma": SIGMA,
        "rho": RHO,
        "rows": [],
    }
    for pa in (1.0, 0.3):
        curves = receiver_curves(pa)
        # Draw bootstrap indices once per p_a row; reused across the three budgets.
        idx_sets = [boot_rng.integers(0, N, N) for _ in range(BOOT)]
        for budget in BUDGETS:
            candidates = [("nominal", 0.0, budget)] + [
                (name, g, int(budget // r)) for name, g, r in STEPS
            ]
            point = {}
            for name, g, k in candidates:
                point[name] = float(curves[g][:, k - 1].mean())
            ref_row = ref_rows[(budget, pa)]
            ref_point = {"nominal": ref_row["nominal"], **{
                name: ref_row["steps"][name]["coverage"] for name, _, _ in STEPS
            }}
            for name, _, _ in candidates:
                if abs(point[name] - ref_point[name]) > 5e-5:
                    raise RuntimeError(f"point mismatch pa={pa} B={budget} {name}: {point[name]} vs {ref_point[name]}")
            ranked = sorted(point, key=point.get, reverse=True)
            best, second = ranked[0], ranked[1]
            diffs = np.empty(BOOT)
            wins = np.zeros(BOOT, dtype=bool)
            # Cache per-receiver indicator arrays for each candidate.
            arrays = {name: curves[g][:, k - 1] for name, g, k in candidates}
            for b, idx in enumerate(idx_sets):
                vals = {name: float(arr[idx].mean()) for name, arr in arrays.items()}
                bbest = max(vals, key=vals.get)
                wins[b] = (bbest == best)
                diffs[b] = vals[best] - vals[second]
            lo, hi = np.percentile(diffs, [2.5, 97.5])
            row = {
                "B": budget,
                "p_a": pa,
                "coverage": {k: round(v, 4) for k, v in point.items()},
                "best": best,
                "runner_up": second,
                "margin": round(point[best] - point[second], 5),
                "diff_ci95": [round(float(lo), 5), round(float(hi), 5)],
                "best_bootstrap_frequency": round(float(wins.mean()), 4),
                "tie_at_95": bool(lo <= 0.0 <= hi),
            }
            out["rows"].append(row)
            print(f"pa={pa:<3} B={budget:<2} best={best} runner={second} "
                  f"margin={row['margin']:.4f} CI={row['diff_ci95']} "
                  f"win_freq={row['best_bootstrap_frequency']:.3f} tie={row['tie_at_95']}", flush=True)
    json.dump(out, open("data/processed/equal_budget_ci.json", "w"), indent=1)
    print("wrote data/processed/equal_budget_ci.json")


if __name__ == "__main__":
    main()
