"""Generate the raw design matrix: one row per simulated cell, in the order the
Monte Carlo stream is consumed. All cells share the seeded stream of 01_coverage_grid.py."""
import csv, os

os.makedirs("data/raw", exist_ok=True)
RHOS = [0.0, 0.5, 0.8, 0.95, 0.99]
SIGMAS = [4.0, 6.0, 8.0]
GAINS = [0.0, 3.0, 6.0, 9.0]
PAWAKES = [1.0, 0.3, 0.1]
SEED = 20261205

with open("data/raw/design_matrix.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["cell", "rho", "sigma", "gain_db", "p_awake", "seed"])
    i = 0
    for rho in RHOS:
        for sigma in SIGMAS:
            for g in GAINS:
                for pa in PAWAKES:
                    i += 1
                    w.writerow([i, rho, sigma, g, pa, SEED])
print("wrote", i, "cells to data/raw/design_matrix.csv")
