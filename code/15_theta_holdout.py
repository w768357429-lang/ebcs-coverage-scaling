"""Holdout validation for the coverage exponent theta.

theta is fitted on the 216 MC cells per rho (36 settings of sigma, MCS gain and
p_a times 6 values of K) by minimising MAE between MC coverage and
1 - mean_d[(1 - p(d))^(theta*K)]. To check that the reported MAE is not only an
in-sample fit, refit theta on training folds and evaluate on the held-out
settings:
  - leave-one-setting-out (36 folds over (sigma, gain_db, p_awake))
  - leave-one-sigma-out (3 folds)
  - leave-one-gain-out (4 folds)
  - leave-one-pa-out (3 folds)
The point estimates are checked against data/processed/theta_fit.json.

Output: data/processed/theta_holdout.json
"""
import csv
import json
import time
import numpy as np
from scipy.stats import norm

BASE_SEED = 20261205
N = 40_000
SIGMA_MODEL = 6.0
WINDOW = [2, 4, 8, 16, 32, 64]
TH = np.round(np.linspace(0.02, 1.5, 149), 6)


def main():
    rows = list(csv.DictReader(open("data/processed/coverage_grid.csv")))
    for r in rows:
        r["rho"] = float(r["rho"])
        r["sigma"] = float(r["sigma"])
        r["gain_db"] = float(r["gain_db"])
        r["p_awake"] = float(r["p_awake"])
        r["coverage"] = float(r["coverage"])
        r["K"] = int(r["K"])
    ref = json.load(open("data/processed/theta_fit.json"))
    rng = np.random.default_rng(BASE_SEED)
    d = rng.uniform(10.0, 400.0, N)
    margin = 20.0 - (40.0 + 10.0 * 3.4 * np.log10(d)) + 95.0 - 5.0
    out = {
        "method": "leave-one-group-out refit of theta; MAE evaluated on held-out cells",
        "theta_grid": {"min": 0.02, "max": 1.5, "n": 149},
        "window_K": WINDOW,
        "base_seed": BASE_SEED,
        "n_settings": 36,
        "by_rho": {},
    }
    t0 = time.time()
    for rho in (0.0, 0.5, 0.8, 0.95, 0.99):
        cells = [r for r in rows if r["rho"] == rho and r["K"] in WINDOW]
        if len(cells) != 216:
            raise RuntimeError(f"expected 216 cells for rho={rho}, got {len(cells)}")
        settings = sorted(set((c["sigma"], c["gain_db"], c["p_awake"]) for c in cells))
        nset = len(settings)
        pred = np.zeros((nset, len(WINDOW), len(TH)), dtype=np.float64)
        obs = np.zeros((nset, len(WINDOW)), dtype=np.float64)
        for j, (sigma, g, pa) in enumerate(settings):
            p = norm.cdf((margin + g) / sigma) * pa
            L = np.log1p(-p)
            for jk, K in enumerate(WINDOW):
                pred[j, jk, :] = 1.0 - np.exp(L[:, None] * (TH[None, :] * K)).mean(axis=0)
                v = [c["coverage"] for c in cells
                     if (c["sigma"], c["gain_db"], c["p_awake"], c["K"]) == (sigma, g, pa, K)]
                if len(v) != 1:
                    raise RuntimeError(f"missing/duplicate cell {sigma, g, pa, K}")
                obs[j, jk] = v[0]

        def fit(mask):
            mae = np.abs(pred[mask] - obs[mask, :, None]).mean(axis=(0, 1))
            ib = int(np.argmin(mae))
            return float(TH[ib]), float(mae[ib])

        def eval_at(mask, theta):
            it = int(np.argmin(np.abs(TH - theta)))
            return float(np.abs(pred[mask][:, :, it] - obs[mask]).mean())

        def loo(group_fn):
            groups = sorted(set(group_fn(s) for s in settings))
            fold_theta = []
            fold_mae = []
            for grp in groups:
                test = np.array([group_fn(s) == grp for s in settings])
                th, _ = fit(~test)
                fold_theta.append(th)
                fold_mae.append(eval_at(test, th))
            return float(np.mean(fold_mae)), min(fold_theta), max(fold_theta)

        full = np.ones(nset, dtype=bool)
        th_full, mae_in = fit(full)
        mae_set, tmin_set, tmax_set = loo(lambda s: s)
        mae_sig, _, _ = loo(lambda s: s[0])
        mae_gain, _, _ = loo(lambda s: s[1])
        mae_pa, _, _ = loo(lambda s: s[2])
        r = {
            "theta": th_full,
            "mae_in_sample": round(mae_in, 4),
            "mae_leave_one_setting": round(mae_set, 4),
            "mae_leave_sigma": round(mae_sig, 4),
            "mae_leave_gain": round(mae_gain, 4),
            "mae_leave_pa": round(mae_pa, 4),
            "theta_loo_setting_min": tmin_set,
            "theta_loo_setting_max": tmax_set,
        }
        rr = ref[str(rho)]
        if abs(r["theta"] - rr["theta"]) > 1e-9:
            raise RuntimeError(f"theta mismatch rho={rho}: {r['theta']} vs {rr['theta']}")
        if abs(r["mae_in_sample"] - rr["MAE"]) > 2e-4:
            raise RuntimeError(f"MAE mismatch rho={rho}: {r['mae_in_sample']} vs {rr['MAE']}")
        out["by_rho"][str(rho)] = r
        print(str(rho), r, f"elapsed {time.time() - t0:.1f}s", flush=True)
    json.dump(out, open("data/processed/theta_holdout.json", "w"), indent=1)
    print("wrote data/processed/theta_holdout.json")


if __name__ == "__main__":
    main()