"""Does an effective-sample-size law explain the grid?

Prediction: with AR(1) shadowing (correlation rho), K repetitions behave like
    K_eff = K * (1-rho)/(1+rho)
independent trials, so coverage(K) ~= mean_i [ 1 - (1 - p_i * p_awake)^K_eff ],
with p_i = Phi((m_i + g)/sigma) the single-repetition success probability.

If this holds to a few percentage points across the grid, the paper has a closed-form
design law (and the correlation penalty (1+rho)/(1-rho) in repetitions).
"""
import csv, json, math
import numpy as np
from scipy.stats import norm

rows = list(csv.DictReader(open("data/processed/coverage_grid.csv")))
for r in rows:
    for k in ("rho", "sigma", "gain_db", "p_awake", "coverage"):
        r[k] = float(r[k])
    r["K"] = int(r["K"])

# rebuild the same receiver set as coverage_grid.py
rng = np.random.default_rng(20261205)
N = 40_000
ds = rng.uniform(10.0, 400.0, N)
pl0, n_exp, tx, pn, thr = 40.0, 3.4, 20.0, -95.0, 5.0
margin = tx - (pl0 + 10 * n_exp * np.log10(ds)) - pn - thr   # dB

err = {}
for rho in sorted({r["rho"] for r in rows}):
    e_eff, e_naive = [], []
    for r in rows:
        if r["rho"] != rho or r["K"] == 1:
            continue
        g, sigma, pa, K = r["gain_db"], r["sigma"], r["p_awake"], r["K"]
        p_i = norm.cdf((margin + g) / sigma)
        q = 1 - pa * p_i
        k_eff = K * (1 - rho) / (1 + rho)
        pred_eff = float(np.mean(1 - np.power(q, k_eff)))
        pred_naive = float(np.mean(1 - np.power(q, K)))
        e_eff.append(abs(pred_eff - r["coverage"]))
        e_naive.append(abs(pred_naive - r["coverage"]))
    err[str(rho)] = {"MAE_Keff": round(float(np.mean(e_eff)), 4),
                     "MAE_naive_K": round(float(np.mean(e_naive)), 4),
                     "max_abs_err_Keff": round(float(np.max(e_eff)), 4)}
    print(f"rho={rho:<5} MAE(K_eff law)={np.mean(e_eff):.4f}  MAE(no correction)={np.mean(e_naive):.4f}  max={np.max(e_eff):.4f}")

json.dump(err, open("data/processed/keff_validation.json", "w"), indent=1)

# ---------------- figure ----------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.6))
colors = {0.0: "#1f77b4", 0.5: "#2ca02c", 0.8: "#ff7f0e", 0.95: "#d62728", 0.99: "#7f0e7f"}

for rho in sorted({r["rho"] for r in rows}):
    sel = [r for r in rows if r["rho"] == rho and r["sigma"] == 6.0 and r["gain_db"] == 0.0 and r["p_awake"] == 1.0]
    sel.sort(key=lambda r: r["K"])
    ks = [r["K"] for r in sel]
    sim = [r["coverage"] for r in sel]
    ax[0].plot(ks, sim, "o-", ms=4, lw=1.2, color=colors[rho], label=f"$\\rho$={rho} (sim)")
    p_i = norm.cdf(margin / 6.0)
    keff = [k * (1 - rho) / (1 + rho) for k in ks]
    pred = [float(np.mean(1 - np.power(1 - p_i, ke))) for ke in keff]
    ax[0].plot(ks, pred, "--", lw=1.0, color=colors[rho], alpha=0.8)

ax[0].set_xscale("log", base=2)
ax[0].set_xlabel("broadcast repetitions $K$")
ax[0].set_ylabel("coverage probability")
ax[0].set_title("(a) coverage saturates under correlated shadowing", fontsize=9)
ax[0].grid(alpha=0.3)
ax[0].legend(fontsize=6.5, loc="lower right")

# panel (b): repetitions needed to substitute a +6 dB more robust MCS, by rho
sig, gain = 6.0, 6.0
p_i = norm.cdf(margin / sig)
target = float(np.mean(1 - np.power(1 - norm.cdf((margin + gain) / sig), 1.0)))  # K=1 at +6 dB
need = []
for rho in sorted({r["rho"] for r in rows}):
    kk = np.arange(1, 4097)
    keff = kk * (1 - rho) / (1 + rho)
    cov = np.array([float(np.mean(1 - np.power(1 - p_i, k))) for k in keff])
    idx = np.searchsorted(cov, target)
    need.append(int(kk[idx]) if idx < len(kk) else 4096)
ax[1].bar([str(r) for r in sorted({r["rho"] for r in rows})], need,
          color=[colors[r] for r in sorted({r["rho"] for r in rows})])
ax[1].set_yscale("log")
ax[1].axhline(1, ls=":", color="k", lw=0.8)
ax[1].set_xlabel("shadowing correlation $\\rho$")
ax[1].set_ylabel("repetitions $K$ to match +6 dB MCS")
ax[1].set_title("(b) repetition cost of replacing 6 dB of link margin", fontsize=9)
ax[1].grid(alpha=0.3, axis="y")

fig.tight_layout()
fig.savefig("data/processed/fig1_coverage.png", dpi=200)
print("wrote data/processed/fig1_coverage.png")
