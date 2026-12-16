"""Full grid for the EBCS opportunistic-broadcast coverage kernel.

Question: how do *repetition* and *rate robustness* (MCS gain) trade off for coverage of
duty-cycled, unassociated receivers under spatially correlated shadowing?

Model (deliberately minimal, everything parameterised):
  SNR_i(k) = Tx - (PL0 + 10 n log10 d_i) - Pn + G_mcs + X_i(k)
  X_i(k) = rho X_i(k-1) + sqrt(1-rho^2) eps,  X ~ N(0, sigma^2)
  reception at repetition k iff device awake (Bernoulli p_awake) and SNR_i(k) >= thr
  coverage(K) = P(at least one successful repetition within K)

Outputs: coverage grid CSV + a small summary JSON with the numbers used in the paper.
"""
import csv, json, itertools
import numpy as np

rng = np.random.default_rng(20261205)
N = 40_000
ds = rng.uniform(10.0, 400.0, N)
pl0, n_exp, tx, pn, thr = 40.0, 3.4, 20.0, -95.0, 5.0
base = tx - (pl0 + 10 * n_exp * np.log10(ds)) - pn - thr      # SNR margin before shadowing/MCS (dB)

RHOS = [0.0, 0.5, 0.8, 0.95, 0.99]
SIGMAS = [4.0, 6.0, 8.0]
GAINS = [0.0, 3.0, 6.0, 9.0]
PAWAKES = [1.0, 0.3, 0.1]
KMAX = 64
KEEP = [1, 2, 4, 8, 16, 32, 64]

rows = []
cells = list(csv.DictReader(open("data/raw/design_matrix.csv")))
for _cell in cells:
    rho, sigma, g, pa = (float(_cell["rho"]), float(_cell["sigma"]),
                         float(_cell["gain_db"]), float(_cell["p_awake"]))
    x = rng.normal(0.0, sigma, N).astype(np.float32)
    hit = np.zeros(N, dtype=bool)
    cov = {}
    for k in range(1, KMAX + 1):
        awake = True if pa >= 1.0 else (rng.random(N) < pa)
        hit |= awake & ((base + g + x) >= 0.0)
        if k in KEEP:
            cov[k] = float(hit.mean())
        if k < KMAX:
            x = (rho * x + np.sqrt(max(0.0, 1 - rho ** 2)) * rng.normal(0.0, sigma, N)).astype(np.float32)
    for k in KEEP:
        rows.append({"rho": rho, "sigma": sigma, "gain_db": g, "p_awake": pa, "K": k, "coverage": cov[k]})

import csv
with open("data/processed/coverage_grid.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["rho", "sigma", "gain_db", "p_awake", "K", "coverage"])
    w.writeheader(); w.writerows(rows)

def cov(rho, sigma, g, pa, K):
    for r in rows:
        if r["rho"] == rho and r["sigma"] == sigma and r["gain_db"] == g and r["p_awake"] == pa and r["K"] == K:
            return r["coverage"]
    return None

summary = {"N_receivers": N, "model": "log-distance PL n=3.4, sigma dB AR(1) shadowing, awake Bernoulli",
           "sigma6_rho_scan": {}, "mcs_vs_repetition": {}, "duty_cycle": {}, "kmax_ceiling": {}}

print("== coverage vs K, sigma=6, gain=0, always awake ==")
print("rho    K=1    K=4    K=16   K=64")
for rho in RHOS:
    v = [cov(rho, 6.0, 0.0, 1.0, k) for k in (1, 4, 16, 64)]
    summary["sigma6_rho_scan"][str(rho)] = v
    print(f"{rho:<5} " + "  ".join(f"{x:.3f}" for x in v))

print("\n== repetition needed to match a more robust MCS (sigma=6, rho=0.0) ==")
for g in (3.0, 6.0, 9.0):
    target = cov(0.0, 6.0, g, 1.0, 1)
    ks = [k for k in KEEP if cov(0.0, 6.0, 0.0, 1.0, k) >= target]
    need = ks[0] if ks else ">64"
    summary["mcs_vs_repetition"][f"gain_{g}dB"] = {"target_coverage_K1": target, "repetitions_needed_at_gain0": need}
    print(f"  gain {g} dB, K=1 -> {target:.3f}; gain 0 needs K = {need}")

print("\n== duty cycle effect (sigma=6, rho=0.0, gain=0) ==")
for pa in PAWAKES:
    v = [cov(0.0, 6.0, 0.0, pa, k) for k in (1, 16, 64)]
    summary["duty_cycle"][str(pa)] = v
    print(f"  p_awake={pa}: K=1 {v[0]:.3f}  K=16 {v[1]:.3f}  K=64 {v[2]:.3f}")

print("\n== ceiling: coverage at K=64 as a function of rho (sigma=6, gain=0) ==")
for rho in RHOS:
    summary["kmax_ceiling"][str(rho)] = cov(rho, 6.0, 0.0, 1.0, 64)
    print(f"  rho={rho}: {summary['kmax_ceiling'][str(rho)]:.3f}")

json.dump(summary, open("data/processed/coverage_summary.json", "w"), indent=1)
print("\nwrote data/coverage_grid.csv and data/coverage_summary.json")
