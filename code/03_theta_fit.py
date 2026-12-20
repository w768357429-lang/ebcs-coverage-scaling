"""Exceedance-exponent fit on the full Monte Carlo grid (exact p, no histogram).

Fits C(K; rho) ~= C_iid(theta(rho) * K) by minimum mean absolute error over all
(sigma, g, p_a) cells and K in {2,4,8,16,32,64}, using the exact population
probabilities over the 40,000 simulated receivers. This is the fit reported in Table 6
of the manuscript and is consistent with code/06_density_exchange_checks.py (part D).
"""
import csv
import json
import numpy as np
from scipy.stats import norm

P = "data/processed"
rows = list(csv.DictReader(open(P + "/coverage_grid.csv")))
for r in rows:
    for k in ("rho", "sigma", "gain_db", "p_awake", "coverage"):
        r[k] = float(r[k])
    r["K"] = int(r["K"])

N = 40_000
rng = np.random.default_rng(20261205)
d = rng.uniform(10.0, 400.0, N)
margin = 20.0 - (40.0 + 10 * 3.4 * np.log10(d)) + 95.0 - 5.0
window = {2, 4, 8, 16, 32, 64}

out = {}
for rho in (0.0, 0.5, 0.8, 0.95, 0.99):
    cells = []
    for r in rows:
        if r["rho"] != rho or r["K"] not in window:
            continue
        p = norm.cdf((margin + r["gain_db"]) / r["sigma"]) * r["p_awake"]
        cells.append((r["K"], p, r["coverage"]))

    def mean_abs_error(power_fn):
        errs = []
        for K, p, obs in cells:
            pred = float(np.mean(1.0 - np.power(1.0 - p, power_fn(K))))
            errs.append(abs(pred - obs))
        return float(np.mean(errs))

    best = None
    for th in np.linspace(0.02, 1.5, 149):
        val = mean_abs_error(lambda K, th=th: th * K)
        if best is None or val < best[0]:
            best = (val, float(th))
    theta = round(best[1], 3)
    out[str(rho)] = {
        "theta": theta,
        "MAE": round(mean_abs_error(lambda K, th=theta: th * K), 4),
        "MAE_naive": round(mean_abs_error(lambda K: K), 4),
        "MAE_ess": round(mean_abs_error(lambda K: K * (1.0 - rho) / (1.0 + rho)), 4),
        "window_K": sorted(window),
        "n_cells": len(cells),
    }
    print(f"rho={rho:<5} theta={theta:.3f} MAE={out[str(rho)]['MAE']:.4f} "
          f"iid={out[str(rho)]['MAE_naive']:.4f} ess={out[str(rho)]['MAE_ess']:.4f}")

json.dump(out, open(P + "/theta_fit.json", "w"), indent=1)
print("wrote", P + "/theta_fit.json")