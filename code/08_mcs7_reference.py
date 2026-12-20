"""Reference-MCS robustness for the airtime claim: repeat the decision with MCS7 as the reference.

MCS7 reference (-64 dBm, 86.0 Mb/s). Steps:
   MCS7 -> MCS6:  1 dB, r = 86.0/77.4 = 1.11
   MCS7 -> MCS5:  2 dB, r = 86.0/68.8 = 1.25
   MCS7 -> MCS4:  6 dB, r = 86.0/51.6 = 1.67
   MCS7 -> MCS3: 10 dB, r = 86.0/34.4 = 2.50
"""
import json
from pathlib import Path
import numpy as np

ROOT = Path.cwd()
SEED = 20261205
N = 40_000
SIGMA = 6.0
PT, PN, THR = 20.0, -95.0, 5.0
PL0, NEXP = 40.0, 3.4
KEEP = [1, 2, 4, 8, 16, 32, 64]


def curve(g, rho, n=N):
    rng = np.random.default_rng(SEED)
    d = rng.uniform(10.0, 400.0, n)
    m = PT - (PL0 + 10 * NEXP * np.log10(d)) - PN - (THR - g)
    x = rng.normal(0.0, SIGMA, n)
    hit = np.zeros(n, dtype=bool)
    out = {}
    for k in range(1, 65):
        hit |= (m + x) >= 0.0
        if k in KEEP:
            out[k] = float(hit.mean())
        if k < 64:
            x = rho * x + np.sqrt(1 - rho ** 2) * rng.normal(0.0, SIGMA, n)
    return out


RATE7 = 86.0
targets = [("MCS6", 1, 77.4), ("MCS5", 2, 68.8), ("MCS4", 6, 51.6), ("MCS3", 10, 34.4)]
out = {}
for rho in (0.0, 0.95):
    base = curve(0.0, rho)
    row = []
    for name, g, rate in targets:
        c = curve(g, rho)
        r = round(RATE7 / rate, 2)
        keq = next((K for K in KEEP[1:] if base[K] >= c[1]), ">64")
        verdict = "SD" if (keq == ">64" or r < keq) else ("tie" if r == keq else "RP")
        row.append(f"{name}: r={r} K={keq} {verdict}")
        out[f"rho{rho}_{name}"] = {"g": g, "r": r, "keq": keq, "verdict": verdict}
    print(f"rho={rho}: " + " | ".join(row))

out_path = ROOT / "data" / "processed" / "mcs7_ref.json"
out_path.parent.mkdir(parents=True, exist_ok=True)
json.dump(out, open(out_path, "w"), indent=1)
print("wrote data/mcs7_ref.json")
