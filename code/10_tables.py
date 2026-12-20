"""Derive the seven manuscript tables from the canonical results in data/processed."""
import csv
import json
import os

P = "data/processed"
OUT = "output/tables"
os.makedirs(OUT, exist_ok=True)


def write(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print("wrote", os.path.join(OUT, name))


summary = json.load(open(os.path.join(P, "coverage_summary.json")))
grid = list(csv.DictReader(open(os.path.join(P, "coverage_grid.csv"))))
rev = json.load(open(os.path.join(P, "rev_sims.json")))
mcs = json.load(open(os.path.join(P, "mcs_airtime.json")))
keq = json.load(open(os.path.join(P, "keq_tail.json")))
keq_unc = json.load(open(os.path.join(P, "keq_uncertainty.json")))
eq = json.load(open(os.path.join(P, "equal_budget.json")))
theta = json.load(open(os.path.join(P, "theta_fit.json")))
theta_cv = json.load(open(os.path.join(P, "theta_holdout.json")))
intf = json.load(open(os.path.join(P, "intf_v2.json")))

rhos = ["0.0", "0.5", "0.8", "0.95", "0.99"]

# Table 1: coverage versus copies and segmented per-doubling increments (sigma=6, g=0, p_a=1)
rows = []
for r in rhos:
    vals = summary["sigma6_rho_scan"][r]
    d = {}
    for g in grid:
        if (abs(float(g["rho"]) - float(r)) < 1e-9 and abs(float(g["sigma"]) - 6.0) < 1e-9
                and abs(float(g["gain_db"])) < 1e-9 and abs(float(g["p_awake"]) - 1.0) < 1e-9):
            d[int(g["K"])] = float(g["coverage"])
    inc = [(d[4] - d[1]) / 2 * 100, (d[16] - d[4]) / 2 * 100, (d[64] - d[16]) / 2 * 100]
    ks = [8, 16, 32, 64]
    x = [float(__import__("math").log2(k)) for k in ks]
    y = [d[k] * 100 for k in ks]
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x)
    rows.append([r, *[round(float(v), 4) for v in vals],
                 *[round(v, 2) for v in inc], round(b, 2)])
write("table1_coverage.csv",
      ["rho", "K1", "K4", "K16", "K64", "inc_1_4", "inc_4_16", "inc_16_64", "b_8_64"], rows)

# Table 2: exact integer K_eq(g; rho) at p_a=1 and p_a=0.3 with paired-bootstrap 95% intervals
rows = []
for pa in ("1.0", "0.3"):
    for g in ("3.0", "6.0", "9.0"):
        vals = []
        for rho in rhos:
            k = keq["by_pa"][pa][rho][g]["k_eq_int"]
            ci = keq_unc["by_pa"][pa][rho][g]["ci95"]
            if ci is not None and (ci[0] != k or ci[1] != k):
                vals.append(f"{k} ({ci[0]}-{ci[1]})")
            else:
                vals.append(k)
        rows.append([pa, g] + vals)
write("table2_exchange.csv", ["p_a", "gain_db"] + ["rho" + r for r in rhos], rows)

# Table 3: MCS operating points
sens = mcs["sensitivity"]
rates = mcs["rates"]
write("table3_mcs_operating_points.csv", ["mcs", "sensitivity_dbm", "phy_rate_mbps"],
      [[k, sens[k], rates[k]] for k in sens])

# Table 4: equal-airtime-budget coverage at rho=0.8
rows = []
for row in eq["rows"]:
    steps = row["steps"]
    rows.append([row["B"], row["p_a"], row["nominal"],
                 steps["MCS3"]["coverage"], steps["MCS2"]["coverage"],
                 steps["MCS1"]["coverage"], steps["MCS0"]["coverage"], row["best"]])
write("table4_equal_budget.csv",
      ["B", "p_a", "nominal", "MCS3", "MCS2", "MCS1", "MCS0", "best"], rows)

# Table 5: duty cycle (rho=0, g=0)
sel = [g for g in grid if float(g["rho"]) == 0.0 and float(g["sigma"]) == 6.0
       and float(g["gain_db"]) == 0.0]
rows = []
for pa in ("1.0", "0.3", "0.1"):
    vals = []
    for K in ("1", "8", "16", "64"):
        hit = [g for g in sel if float(g["p_awake"]) == float(pa) and g["K"] == K]
        vals.append(round(float(hit[0]["coverage"]), 4))
    rows.append([pa] + vals)
write("table5_duty_cycle.csv", ["p_awake", "K1", "K8", "K16", "K64"], rows)

# Table 6: exceedance exponent, in-sample and held-out MAE, and ESS baselines
rows = []
for r in rhos:
    d = theta[r]
    cv = theta_cv["by_rho"][r]
    rows.append([r, d["theta"], d["MAE"], cv["mae_leave_one_setting"], d["MAE_naive"], d["MAE_ess"]])
write("table6_theta.csv", ["rho", "theta", "MAE_fit", "MAE_holdout", "MAE_iid", "MAE_ess"], rows)

# Table 7: interference
rows = []
for row in intf:
    cov = row["coverage"]
    inc = (cov["64"] - cov["1"]) / 6.0 * 100.0
    rows.append([row["n_int"], row["mode"], row["q"], cov.get("1"), cov.get("16"), cov.get("64"),
                 round(inc, 1)])
write("table7_interference.csv", ["interferers", "behaviour", "q", "K1", "K16", "K64", "pp_per_doubling"], rows)
print("done")