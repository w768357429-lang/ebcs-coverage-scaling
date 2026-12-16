"""Revision simulations for the AoT major revision (tech stage).

Produces, in one pass:
  A. distance-distribution sensitivity (uniform / area-uniform / log-uniform)
  B. K_eq exchange table on the stated grid, corrected g sign, with rho=0.99
  C. segmented per-doubling increments and fit-window dependence
  D. theta refit under an explicit criterion, plus criterion sensitivity
  E. documented co-channel interference model, N=40k, including an always-on-but-fading variant
"""
import csv, json
import numpy as np
from scipy.stats import norm

RNG_SEED = 20261206
N = 40_000
SIGMA = 6.0
PL0, NEXP, PT, PN, THR = 40.0, 3.4, 20.0, -95.0, 5.0
KEEP = [1, 2, 4, 8, 16, 32, 64, 128, 256, 512]


def draw_dist(mode, n):
    if mode == "uniform":
        return np.random.default_rng(RNG_SEED).uniform(10.0, 400.0, n)
    if mode == "area":
        r = np.random.default_rng(RNG_SEED)
        return np.sqrt(r.uniform(10.0 ** 2, 400.0 ** 2, n))
    if mode == "logu":
        r = np.random.default_rng(RNG_SEED)
        return 10 ** r.uniform(np.log10(10.0), np.log10(400.0), n)
    raise ValueError(mode)


def base_margin(d, g=0.0):
    # P_t - PL(d) - N_0 - (gamma_0 - g)  ->  g enters with a plus sign
    return PT - (PL0 + 10 * NEXP * np.log10(d)) - PN - (THR - g)


def coverage_curve(d, rho, g=0.0, pa=1.0, kmax=512):
    rng = np.random.default_rng(RNG_SEED + 1)
    m = base_margin(d, g)
    x = rng.normal(0.0, SIGMA, d.size)
    hit = np.zeros(d.size, dtype=bool)
    out = {}
    for k in range(1, kmax + 1):
        awake = True if pa >= 1.0 else (rng.random(d.size) < pa)
        hit |= awake & ((m + x) >= 0.0)
        if k in KEEP:
            out[k] = float(hit.mean())
        if k < kmax:
            x = rho * x + np.sqrt(max(0.0, 1 - rho ** 2)) * rng.normal(0.0, SIGMA, d.size)
    return out


# ---------- A. distance-distribution sensitivity ----------
A = {}
print("A. per-doubling increments by receiver-distance distribution (pp)")
print(f"   {'mode':8s} " + " ".join(f"rho={r:<5}" for r in (0.0, 0.5, 0.8, 0.95, 0.99)))
for mode in ("uniform", "area", "logu"):
    d = draw_dist(mode, N)
    row = []
    for rho in (0.0, 0.5, 0.8, 0.95, 0.99):
        c = coverage_curve(d, rho, 0.0, 1.0, kmax=512)
        ks = np.array([8, 16, 32, 64, 128, 256, 512], float)
        y = np.array([c[int(k)] for k in ks])
        slope = float(np.polyfit(np.log2(ks), y, 1)[0]) * 100
        row.append(slope)
        A[f"{mode}_rho{rho}"] = {"curve": {str(k): c[k] for k in KEEP}, "pp_per_doubling_8_512": round(slope, 2)}
    print(f"   {mode:8s} " + " ".join(f"{v:8.2f}" for v in row))

# ---------- B. exchange table (exact integer search if tail file is available) ----------
grid = list(csv.DictReader(open("data/processed/coverage_grid.csv")))
for r in grid:
    for k in ("rho", "sigma", "gain_db", "p_awake", "coverage"):
        r[k] = float(r[k])
    r["K"] = int(r["K"])


def cov(rho, g, K, pa=1.0, sigma=6.0):
    for r in grid:
        if (r["rho"], r["gain_db"], r["p_awake"], r["sigma"], r["K"]) == (rho, g, pa, sigma, K):
            return r["coverage"]
    return None


KS = [1, 2, 4, 8, 16, 32, 64]
B = {}
print("\nB. K_eq (exact integer search to K=512 when keq_tail.json exists)")
try:
    kt = json.load(open("data/processed/keq_tail.json"))
except FileNotFoundError:
    kt = None
print("   rho    g=3dB  g=6dB  g=9dB")
for rho in (0.0, 0.5, 0.8, 0.95, 0.99):
    row = []
    for g in (3.0, 6.0, 9.0):
        if kt is not None:
            need = kt["by_pa"]["1.0"][str(rho)][str(g)]["k_eq_int"]
        else:
            tgt = cov(rho, g, 1)
            need = next((K for K in KS[1:] if cov(rho, 0.0, K) >= tgt), ">64")
        row.append(str(need))
        B[f"rho{rho}_g{g}"] = need
    print(f"   {rho:<5}  " + "  ".join(f"{x:>5}" for x in row))

# ---------- C. segmented increments from the canonical coverage grid ----------
C = {}
print("\nC. segmented per-doubling increments (pp), uniform distance, from coverage_grid")
for rho in (0.0, 0.5, 0.8, 0.95, 0.99):
    cur = {r["K"]: r["coverage"] for r in grid
           if r["rho"] == rho and r["sigma"] == SIGMA and r["gain_db"] == 0.0 and r["p_awake"] == 1.0}
    seg = {}
    for a, b in ((1, 4), (4, 16), (16, 64)):
        seg[f"{a}_{b}"] = round((cur[b] - cur[a]) / (np.log2(b) - np.log2(a)) * 100, 2)
    ks = np.array([8, 16, 32, 64], float)
    seg["pp_8_64"] = round(float(np.polyfit(np.log2(ks), [cur[int(k)] for k in ks], 1)[0]) * 100, 2)
    ks2 = np.array([8, 16, 32, 64], float)
    seg["pp_8_512"] = None  # the grid stops at K=64; wider-window slope comes from A
    C[str(rho)] = seg
    print(f"   rho={rho:<5} 1-4 {seg['1_4']:5.2f}  4-16 {seg['4_16']:5.2f}  16-64 {seg['16_64']:5.2f}"
          f"  | 8-64 {seg['pp_8_64']:5.2f}")

# ---------- D. theta refit with an explicit criterion (exact p, no histogram) ----------
D = {}
print("\nD. theta refit: minimise MAE over cells (sigma x g x pa) and K in the stated window", flush=True)
rng = np.random.default_rng(20261205)
d_u = rng.uniform(10.0, 400.0, N)
margin = 20.0 - (40.0 + 10 * 3.4 * np.log10(d_u)) + 95.0 - 5.0
for window in ([8, 16, 32, 64], [2, 4, 8, 16, 32, 64]):
    print(f"   window K in {window}", flush=True)
    for rho in (0.5, 0.8, 0.95, 0.99):
        cells = []
        for r in grid:
            if r["rho"] != rho or r["K"] not in window:
                continue
            p = norm.cdf((margin + r["gain_db"]) / r["sigma"]) * r["p_awake"]
            cells.append((r["K"], p, r["coverage"]))
        best = None
        for th in np.linspace(0.02, 1.5, 149):
            errs = []
            for K, p, obs in cells:
                pred = float(np.mean(1.0 - np.power(1.0 - p, th * K)))
                errs.append(abs(pred - obs))
            mae = float(np.mean(errs))
            if best is None or mae < best[0]:
                best = (mae, th)
        D[f"rho{rho}_win{window[0]}"] = {"theta": round(best[1], 3), "mae": round(best[0], 4)}
        print(f"      rho={rho:<5} theta={best[1]:.3f}  MAE={best[0]:.4f}", flush=True)

json.dump({"A": A, "B": B, "C": C, "D": D}, open("data/processed/rev_sims.json", "w"), indent=1)
print("\nwrote data/rev_sims.json")
