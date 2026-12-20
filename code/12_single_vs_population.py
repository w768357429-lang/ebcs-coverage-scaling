"""Single-receiver vs population coverage at fixed log-margins (rho = 0.95).

Reproduces data/processed/single_vs_population.json used in Section 4.4 of the manuscript.
"""
import json
import numpy as np

rng = np.random.default_rng(11)
sigma, rho, N = 6.0, 0.95, 200_000
KEEP = [1, 2, 4, 8, 16, 32, 64, 128]
KMAX = 128


def curve(margin, n=N):
    x = rng.normal(0.0, sigma, n)
    hit = np.zeros(n, dtype=bool)
    out = {}
    for k in range(1, KMAX + 1):
        hit |= (margin + x) >= 0.0
        if k in KEEP:
            out[k] = float(hit.mean())
        if k < KMAX:
            x = rho * x + np.sqrt(1 - rho ** 2) * rng.normal(0.0, sigma, n)
    return out


res = {}
for m in (-2.0, -6.0, -12.0, -20.0):
    res[f"m{m}"] = curve(m)
    print(f"fixed margin {m:>5} dB: " + " ".join(f"K={k}:{res[f'm{m}'][k]:.3f}" for k in KEEP))

ds = rng.uniform(10.0, 400.0, N)
margin_pop = 20.0 - (40.0 + 10 * 3.4 * np.log10(ds)) + 95.0 - 5.0
x = rng.normal(0.0, sigma, N)
hit = np.zeros(N, dtype=bool)
pop = {}
for k in range(1, KMAX + 1):
    hit |= (margin_pop + x) >= 0.0
    if k in KEEP:
        pop[k] = float(hit.mean())
    if k < KMAX:
        x = rho * x + np.sqrt(1 - rho ** 2) * rng.normal(0.0, sigma, N)
print("population        : " + " ".join(f"K={k}:{pop[k]:.3f}" for k in KEEP))

res["population"] = pop
json.dump(res, open("data/processed/single_vs_population.json", "w"), indent=1)
print("wrote data/processed/single_vs_population.json")