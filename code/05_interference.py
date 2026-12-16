"""E. Documented co-channel interference model for the revision (tech stage).

Model (now fully specified so Table 5 is reproducible):
  - n_int interferers placed uniformly at distance U(10,400) m from the receiver;
  - every interferer uses the same transmit power P_t = 20 dBm and the same log-distance path loss;
  - each interferer has a static log-normal shadowing term N(0, 6 dB) drawn once per realisation;
  - three temporal behaviours:
      bursty q   : active in a copy with probability q, independent across copies;
      always     : always active, static channel (worst case);
      always-fad : always active, but its shadowing is redrawn independently for every copy
                   (time-varying interference with the same mean);
  - SINR = S / (sum of active interferer powers + N_0), S in mW.
N = 40,000 receivers, sigma = 6 dB, rho = 0.95 for the serving link, K in {1,4,16,64}.
"""
import json
import numpy as np

SEED = 20261205
N = 40_000
SIGMA = 6.0
PT, PN, THR = 20.0, -95.0, 5.0
PL0, NEXP = 40.0, 3.4
RHO = 0.95
KEEP = [1, 4, 16, 64]
KMAX = 64


def pl(d):
    return PL0 + 10 * NEXP * np.log10(d)


def run(n_int, mode, q=0.0):
    rng = np.random.default_rng(SEED)
    d = rng.uniform(10.0, 400.0, N)
    if n_int:
        di = rng.uniform(10.0, 400.0, (N, n_int))
        yi = rng.normal(0.0, SIGMA, (N, n_int))
        i_static = 10 ** ((PT - pl(di) + yi) / 10.0)
    else:
        i_static = np.zeros((N, 0))
    n0 = 10 ** (PN / 10.0)
    x = rng.normal(0.0, SIGMA, N)
    hit = np.zeros(N, dtype=bool)
    out = {}
    for k in range(1, KMAX + 1):
        if n_int == 0:
            i_mw = np.zeros(N)
        elif mode == "bursty":
            i_mw = (i_static * (rng.random((N, n_int)) < q)).sum(axis=1)
        elif mode == "always":
            i_mw = i_static.sum(axis=1)
        elif mode == "always-fad":
            yi_k = rng.normal(0.0, SIGMA, (N, n_int))
            i_mw = (10 ** ((PT - pl(di) + yi_k) / 10.0)).sum(axis=1)
        else:
            raise ValueError(mode)
        s_dbm = PT - pl(d) + x
        sinr = 10 * np.log10(10 ** (s_dbm / 10.0) / (i_mw + n0))
        hit |= sinr >= THR
        if k in KEEP:
            out[k] = float(hit.mean())
        if k < KMAX:
            x = RHO * x + np.sqrt(1 - RHO ** 2) * rng.normal(0.0, SIGMA, N)
    return out


rows = []
print(f"{'n_int':>6} {'mode':>11} {'q':>5} " + " ".join(f"K={k:<6}" for k in KEEP))
for n_int, mode, q in [
    (0, "none", 0.0),
    (10, "bursty", 0.1), (10, "bursty", 0.3), (10, "always", 0.0), (10, "always-fad", 0.0),
    (30, "bursty", 0.1), (30, "bursty", 0.3), (30, "always", 0.0), (30, "always-fad", 0.0),
]:
    c = run(n_int, mode if n_int else "always", q)
    rows.append({"n_int": n_int, "mode": mode, "q": q, "coverage": {str(k): c[k] for k in KEEP}})
    print(f"{n_int:>6} {mode:>11} {q:>5} " + " ".join(f"{c[k]:7.3f}" for k in KEEP), flush=True)

json.dump(rows, open("data/processed/intf_v2.json", "w"), indent=1)
print("\nwrote data/intf_v2.json")
