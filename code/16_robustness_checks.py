"""Robustness checks for interference, wake-gate correlation and calibration sensitivity.

A. Co-channel interference: K_eq for +6 dB and B=16 ranking at rho in {0.8, 0.95, 0.99},
   p_a in {1, 0.3}, for no interference and 10 interferers (bursty q=0.1/0.3, always-on,
   always-on fading).
B. Awake-gate correlation: independent per-copy gate vs block gates of length 4 and 8
   at p_a in {0.3, 0.1}, rho in {0.5, 0.8, 0.95, 0.99} (K_eq for +6 dB and B=16 ranking).
C. Calibration sensitivity: gamma0 in {3,5,7} dB and cell radius in {300,400,500} m,
   at rho=0.8, p_a in {1,0.3}; K_eq for MCS4 steps and B=16 ranking.

Same model, N=40,000, seed=20261205 as the canonical runs. Output:
  data/processed/robustness_checks.json
"""
import json
import numpy as np

SEED = 20261205
N = 40_000
SIGMA = 6.0
PT, PN, PL0, NEXP, THR = 20.0, -95.0, 40.0, 3.4, 5.0
MCS_STEPS = [("MCS3", 4.0, 1.5), ("MCS2", 7.0, 2.0), ("MCS1", 9.0, 3.0), ("MCS0", 12.0, 6.0)]


def pl(d):
    return PL0 + 10.0 * NEXP * np.log10(d)


def paired_ci(a, b):
    """Paired receiver-level 95% CI for the difference mean(a) - mean(b)."""
    d = a.astype(np.int8) - b.astype(np.int8)
    m = float(d.mean())
    se = float(d.std(ddof=1) / np.sqrt(d.size))
    z = 1.959963984540054
    return [round(m - z * se, 5), round(m + z * se, 5)]


def b16_block(values, K=16):
    """values: {g: coverage at K}. Return B=16 nominal and step-down values."""
    out = {"nominal": float(values[(0.0, K)])}
    for name, g, r in MCS_STEPS:
        k = int(K // r)
        out[name] = {
            "g": g,
            "r": r,
            "K": k,
            "coverage": float(values[(g, k)]),
        }
    vals = {"nominal": out["nominal"], **{n: d["coverage"] for n, d in out.items() if n != "nominal"}}
    out["best"] = max(vals, key=vals.get)
    return out


def run_interference(n_int, mode, q=0.0, kmax=512, rho=0.95, pa=1.0):
    rng = np.random.default_rng(SEED)
    d = rng.uniform(10.0, 400.0, N)
    if n_int:
        di = rng.uniform(10.0, 400.0, (N, n_int))
        yi = rng.normal(0.0, SIGMA, (N, n_int))
        path_i = PT - pl(di)
        i_static = 10.0 ** ((path_i + yi) / 10.0)
        i_const = i_static.sum(axis=1) if mode == "always" else None
    else:
        di = None
        path_i = None
        i_static = np.zeros((N, 0))
        i_const = None
    n0 = 10.0 ** (PN / 10.0)
    x = rng.normal(0.0, SIGMA, N)
    s_path = PT - pl(d)

    hit0 = np.zeros(N, dtype=bool)
    hit6 = np.zeros(N, dtype=bool)
    hits = {g: np.zeros(N, dtype=bool) for g in (4.0, 7.0, 9.0, 12.0)}
    vals = {}
    keq6 = None
    target6 = None
    snaps = {}
    b16_hits = {}

    for k in range(1, kmax + 1):
        if n_int == 0:
            i_mw = np.zeros(N)
        elif mode == "bursty":
            i_mw = (i_static * (rng.random((N, n_int)) < q)).sum(axis=1)
        elif mode == "always":
            i_mw = i_const
        elif mode == "always-fad":
            yi_k = rng.normal(0.0, SIGMA, (N, n_int))
            i_mw = (10.0 ** ((path_i + yi_k) / 10.0)).sum(axis=1)
        else:
            raise ValueError(mode)

        s_dbm = s_path + x
        sinr_db = 10.0 * np.log10(10.0 ** (s_dbm / 10.0) / (i_mw + n0))
        awake = None if pa >= 1.0 else (rng.random(N) < pa)
        ok0 = sinr_db >= THR
        ok6 = sinr_db >= THR - 6.0
        if awake is not None:
            ok0 = ok0 & awake
            ok6 = ok6 & awake
        hit0 |= ok0
        hit6 |= ok6
        for g in hits:
            okg = sinr_db >= (THR - g)
            if awake is not None:
                okg = okg & awake
            hits[g] |= okg
        if k == 1:
            target6 = float(hit6.mean())
        if keq6 is None and hit0.mean() >= target6:
            keq6 = k
        if k in (2, 5, 8, 10, 16):
            b16_hits[{2: "MCS0", 5: "MCS1", 8: "MCS2", 10: "MCS3", 16: "nominal"}[k]] = hit0.copy() if k == 16 else None
            if k != 16:
                b16_hits[{2: "MCS0", 5: "MCS1", 8: "MCS2", 10: "MCS3"}[k]] = {
                    "MCS0": hits[12.0].copy(),
                    "MCS1": hits[9.0].copy(),
                    "MCS2": hits[7.0].copy(),
                    "MCS3": hits[4.0].copy(),
                }[{2: "MCS0", 5: "MCS1", 8: "MCS2", 10: "MCS3"}[k]]
        if k in (1, 2, 4, 5, 8, 10, 16, 64, 512):
            vals[("0.0", k)] = float(hit0.mean())
            for g in hits:
                vals[(str(g), k)] = float(hits[g].mean())
            snaps[str(k)] = {
                "nominal": float(hit0.mean()),
                "g4": float(hits[4.0].mean()),
                "g7": float(hits[7.0].mean()),
                "g9": float(hits[9.0].mean()),
                "g12": float(hits[12.0].mean()),
            }
        if k < kmax:
            x = rho * x + np.sqrt(1.0 - rho ** 2) * rng.normal(0.0, SIGMA, N)

    # B=16 uses coverage at exact K: nominal 16, MCS3 10, MCS2 8, MCS1 5, MCS0 2.
    b16 = {
        "nominal": snaps["16"]["nominal"],
        "MCS3": {"g": 4.0, "r": 1.5, "K": 10, "coverage": snaps["10"]["g4"]},
        "MCS2": {"g": 7.0, "r": 2.0, "K": 8, "coverage": snaps["8"]["g7"]},
        "MCS1": {"g": 9.0, "r": 3.0, "K": 5, "coverage": snaps["5"]["g9"]},
        "MCS0": {"g": 12.0, "r": 6.0, "K": 2, "coverage": snaps["2"]["g12"]},
    }
    vals_best = {"nominal": b16["nominal"], **{n: d["coverage"] for n, d in b16.items() if n != "nominal"}}
    ranked = sorted(vals_best, key=vals_best.get, reverse=True)
    best, second = ranked[0], ranked[1]
    ci = paired_ci(b16_hits[best], b16_hits[second])
    b16["best"] = best
    b16["runner_up"] = second
    b16["margin"] = round(vals_best[best] - vals_best[second], 5)
    b16["margin_ci95"] = ci
    b16["tie_at_95"] = bool(ci[0] <= 0.0 <= ci[1])
    b16["ranking_criterion"] = "paired receiver-level 95% CI on best-minus-runner-up; tie_at_95 if CI includes 0"
    return {
        "n_int": n_int,
        "mode": mode,
        "q": q,
        "rho": rho,
        "pa": pa,
        "target_C1_g6": round(target6, 5),
        "k_eq_g6": keq6 if keq6 is not None else ">512",
        "coverage_at": {"K1": snaps["1"], "K4": snaps["4"], "K16": snaps["16"], "K64": snaps["64"]},
        "b16": b16,
    }


def wake_sequence(rng, pa, mode, L=None):
    """Yield awake arrays for k=1..; independent or block-correlated with random phase."""
    gate = None
    offset = None
    if mode == "block":
        offset = rng.integers(0, L, N)
        gate = rng.random(N) < pa
    for k in range(1, 10_000):
        if mode == "independent":
            yield rng.random(N) < pa
        elif mode == "block":
            if k > 1:
                newblock = ((k - 1 + offset) % L == 0)
                draw = rng.random(N) < pa
                gate = np.where(newblock, draw, gate)
            yield gate
        else:
            raise ValueError(mode)


def run_wake(pa, rho, mode, L=None, kmax=64):
    rng = np.random.default_rng(SEED)
    d = rng.uniform(10.0, 400.0, N)
    x = rng.normal(0.0, SIGMA, N)
    gains = [0.0, 4.0, 6.0, 7.0, 9.0, 12.0]
    m = {g: PT - pl(d) - PN - (THR - g) for g in gains}
    hits = {g: np.zeros(N, dtype=bool) for g in gains}
    target = {}
    keq = {g: None for g in gains if g != 0.0}
    snaps = {}
    gate_iter = wake_sequence(rng, pa, mode, L=L)
    for k in range(1, kmax + 1):
        awake = next(gate_iter)
        for g in gains:
            hits[g] |= awake & ((m[g] + x) >= 0.0)
        if k == 1:
            target = {g: float(hits[g].mean()) for g in gains if g != 0.0}
        for g in keq:
            if keq[g] is None and hits[0.0].mean() >= target[g]:
                keq[g] = k
        if k in (2, 5, 8, 10, 16):
            snaps[str(k)] = {str(g): float(hits[g].mean()) for g in gains}
        if k < kmax:
            x = rho * x + np.sqrt(1.0 - rho ** 2) * rng.normal(0.0, SIGMA, N)
    vals = {}
    for k, row in snaps.items():
        for g_str, v in row.items():
            vals[(float(g_str), int(k))] = v
    # run_wake covers K_eq for all g; B=16 from K=16/10/8/5/2
    b16 = {
        "nominal": vals[(0.0, 16)],
        "MCS3": {"g": 4.0, "r": 1.5, "K": 10, "coverage": vals[(4.0, 10)]},
        "MCS2": {"g": 7.0, "r": 2.0, "K": 8, "coverage": vals[(7.0, 8)]},
        "MCS1": {"g": 9.0, "r": 3.0, "K": 5, "coverage": vals[(9.0, 5)]},
        "MCS0": {"g": 12.0, "r": 6.0, "K": 2, "coverage": vals[(12.0, 2)]},
    }
    b16["best"] = max(
        {"nominal": b16["nominal"], **{n: d["coverage"] for n, d in b16.items() if n != "nominal"}},
        key={"nominal": b16["nominal"], **{n: d["coverage"] for n, d in b16.items() if n != "nominal"}}.get,
    )
    return {
        "pa": pa,
        "rho": rho,
        "gate": mode,
        "block_length": L,
        "k_eq": {str(g): (keq[g] if keq[g] is not None else ">64") for g in keq},
        "b16": b16,
    }


def run_calibration(gamma0, dmax, rho=0.8, pa=1.0, kmax=512):
    rng = np.random.default_rng(SEED)
    d = rng.uniform(10.0, dmax, N)
    x = rng.normal(0.0, SIGMA, N)
    gains = [0.0, 4.0, 6.0, 7.0, 9.0, 12.0]
    m = {g: PT - pl(d) - PN - (gamma0 - g) for g in gains}
    hits = {g: np.zeros(N, dtype=bool) for g in gains}
    target = {}
    keq = {g: None for g in gains if g != 0.0}
    snaps = {}
    for k in range(1, kmax + 1):
        awake = np.ones(N, dtype=bool) if pa >= 1.0 else (rng.random(N) < pa)
        for g in gains:
            hits[g] |= awake & ((m[g] + x) >= 0.0)
        if k == 1:
            target = {g: float(hits[g].mean()) for g in gains if g != 0.0}
        for g in keq:
            if keq[g] is None and hits[0.0].mean() >= target[g]:
                keq[g] = k
        if k in (2, 5, 8, 10, 16):
            snaps[str(k)] = {str(g): float(hits[g].mean()) for g in gains}
        if k < kmax:
            x = rho * x + np.sqrt(1.0 - rho ** 2) * rng.normal(0.0, SIGMA, N)
    vals = {}
    for k, row in snaps.items():
        for g_str, v in row.items():
            vals[(float(g_str), int(k))] = v
    b16 = {
        "nominal": vals[(0.0, 16)],
        "MCS3": {"g": 4.0, "r": 1.5, "K": 10, "coverage": vals[(4.0, 10)]},
        "MCS2": {"g": 7.0, "r": 2.0, "K": 8, "coverage": vals[(7.0, 8)]},
        "MCS1": {"g": 9.0, "r": 3.0, "K": 5, "coverage": vals[(9.0, 5)]},
        "MCS0": {"g": 12.0, "r": 6.0, "K": 2, "coverage": vals[(12.0, 2)]},
    }
    bvals = {"nominal": b16["nominal"], **{n: d["coverage"] for n, d in b16.items() if n != "nominal"}}
    b16["best"] = max(bvals, key=bvals.get)
    return {
        "gamma0": gamma0,
        "dmax": dmax,
        "rho": rho,
        "pa": pa,
        "k_eq": {str(g): (keq[g] if keq[g] is not None else ">512") for g in keq},
        "b16": b16,
    }


out = {"meta": {"N": N, "seed": SEED, "sigma": SIGMA}, "interference": [], "wake_gate": [], "calibration": []}

print("A. interference K_eq (g=6 dB) and B=16 across rho and pa", flush=True)
for rho in (0.8, 0.95, 0.99):
    for pa in (1.0, 0.3):
        for n_int, mode, q in [
            (0, "none", 0.0),
            (10, "bursty", 0.1),
            (10, "bursty", 0.3),
            (10, "always", 0.0),
            (10, "always-fad", 0.0),
        ]:
            r = run_interference(n_int, mode if n_int else "none", q, rho=rho, pa=pa)
            out["interference"].append(r)
            best = r["b16"]["best"]
            best_val = r["b16"]["nominal"] if best == "nominal" else r["b16"][best]["coverage"]
            print(f"  rho={rho} pa={pa} n={n_int} {mode} q={q}: K_eq={r['k_eq_g6']}, "
                  f"B16 best={best} ({best}={best_val:.3f})", flush=True)

print("B. awake-gate correlation", flush=True)
for pa in (0.3, 0.1):
    for rho in (0.5, 0.8, 0.95, 0.99):
        for mode, L in [("independent", None), ("block", 4), ("block", 8)]:
            r = run_wake(pa, rho, mode, L=L)
            out["wake_gate"].append(r)
            print(f"  pa={pa} rho={rho} {mode}{'' if L is None else '-L'+str(L)}: K_eq_g6={r['k_eq']['6.0']}, "
                  f"B16 best={r['b16']['best']} nominal={r['b16']['nominal']:.3f}", flush=True)

print("C. calibration sensitivity at rho=0.8", flush=True)
for gamma0, dmax in [(5.0, 400.0), (3.0, 400.0), (7.0, 400.0), (5.0, 300.0), (5.0, 500.0)]:
    for pa in (1.0, 0.3):
        r = run_calibration(gamma0, dmax, rho=0.8, pa=pa)
        out["calibration"].append(r)
        print(f"  gamma0={gamma0} dmax={dmax} pa={pa}: K_eq g4/6/7/9/12="
              f"{r['k_eq']['4.0']}/{r['k_eq']['6.0']}/{r['k_eq']['7.0']}/{r['k_eq']['9.0']}/{r['k_eq']['12.0']}, "
              f"B16 best={r['b16']['best']} nominal={r['b16']['nominal']:.3f}", flush=True)

json.dump(out, open("data/processed/robustness_checks.json", "w"), indent=1)
print("\nwrote data/processed/robustness_checks.json", flush=True)