# Expected outputs

After `run_all.ps1`, the CSVs in `output/tables/` should contain the values below, which are
the ones printed in the manuscript. Coverage estimates use 40,000 receivers per cell; the
largest 95% binomial half-width is 0.0049 and the paper reports standard error <= 0.0025.

| manuscript table | file | spot values |
|---|---|---|
| Table 1 (coverage + local increments) | `table1_coverage.csv` | rho = 0: K=1 0.2948, K=4 0.4388, K=16 0.5867, K=64 0.7384; rho = 0.99 increments 0.85 / 1.53 / 3.15 and b(8-64) = 2.68 |
| Table 2 (exchange, exact integer) | `table2_exchange.csv` | p_a = 1, g = 3 dB: 2 (2-3), 3, 4, 9 (9-10), 30 (28-31); p_a = 1, g = 9 dB, rho = 0.99: 326 (316-340); p_a = 0.3, g = 3 dB: 2, 2, 2, 2, 2; maximum symmetric 95% confidence-interval half-width 12 copies |
| Table 3 (MCS points) | `table3_mcs_operating_points.csv` | MCS0 -82 dBm / 8.6 Mb/s, MCS7 -64 dBm / 86.0 Mb/s |
| Table 4 (equal budget) | `table4_equal_budget.csv` | B = 16, p_a = 1: nominal 0.4925, MCS0 0.7142 (best); p_a = 0.3: nominal 0.4046, MCS2 0.5304 (best), MCS0 0.3425 |
| Table 5 (duty cycle) | `table5_duty_cycle.csv` | p_a = 1: 0.2948 / 0.5146 / 0.5867 / 0.7384 |
| Table 6 (theta + ESS baselines) | `table6_theta.csv` | rho = 0.5: theta = 0.95, MAE fit = 0.0118, held-out = 0.0123, ESS MAE = 0.1354; rho = 0.99: theta = 0.53, MAE fit = 0.1062, held-out = 0.1119, ESS MAE = 0.3420 |
| Table 7 (interference) | `table7_interference.csv` | no interference: 0.29495, 0.401525, 0.5272, 3.9 pp/doubling; 10 bursty q = 0.1: 0.225025, 0.379675, 0.501725, 4.6 pp/doubling |

Figure 1 is written to `output/figures/fig1.pdf` by `code/09_figure.py` (panels: coverage
vs K; exact K_eq for one +6 dB copy at p_a = 1 and p_a = 0.3). Figure 2 is written to
`output/figures/fig2.pdf` by `code/13_equal_budget_figure.py` (equal-airtime-budget
coverage at p_a = 1 and p_a = 0.3).

Numbers are rounded to four decimals in the CSVs; the manuscript rounds further.