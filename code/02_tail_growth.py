"""Tail-growth check: does coverage grow linearly in K once correlation clusters the exceedances?

If yes, the design law is 'coverage = c0 + theta(1+rho) * K' rather than 1-(1-p)^K, and the
repetition cost of raising coverage is linear, not logarithmic.
"""
import json
import numpy as np

rng = np.random.default_rng(7)
N = 40_000
ds = rng.uniform(10.0, 400.0, N)
margin = 20.0 - (40.0 + 10 * 3.4 * np.log10(ds)) + 95.0 - 5.0   # dB

KMAX = 512
KEEP = [8, 16, 32, 64, 128, 256, 512]
res = {}
for rho in (0.5, 0.8, 0.95, 0.99):
    x = rng.normal(0.0, 6.0, N)
    hit = np.zeros(N, dtype=bool)
    cov = {}
    for k in range(1, KMAX + 1):
        hit |= (margin + x) >= 0.0
        if k in KEEP:
            cov[k] = float(hit.mean())
        if k < KMAX:
            x = rho * x + np.sqrt(1 - rho ** 2) * rng.normal(0.0, 6.0, N)
    ks = KEEP
    y = np.array([cov[k] for k in ks])
    slope, intercept = np.polyfit(ks, y, 1)
    lin_err = float(np.max(np.abs(y - (slope * np.array(ks) + intercept))))
    res[str(rho)] = {"cov": cov, "tail_slope_per_rep": round(float(slope), 6),
                     "linear_fit_max_err": round(lin_err, 4),
                     "slope_ratio_vs_rho0": None}
    print(f"rho={rho}: " + "  ".join(f"K={k}:{cov[k]:.3f}" for k in ks))
    print(f"        tail slope={slope*1000:.3f} per mille/rep, max deviation from linear={lin_err:.4f}")

base = res["0.5"]["tail_slope_per_rep"]
for r, v in res.items():
    v["slope_ratio_vs_rho0"] = round(v["tail_slope_per_rep"] / base, 3)
print("\nslope relative to rho=0.5:", {r: v["slope_ratio_vs_rho0"] for r, v in res.items()})

json.dump(res, open("data/processed/tail_growth.json", "w"), indent=1)
