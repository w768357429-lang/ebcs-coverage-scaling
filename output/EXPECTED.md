# Expected outputs

After `run_all.ps1`, the CSVs in `output/tables/` should contain the values below, which are
the ones printed in the manuscript. Coverage estimates use 40,000 receivers per cell; the
largest 95% binomial half-width is 0.0049 and the paper reports standard error <= 0.0025.

| manuscript table | file | spot values |
|---|---|---|
| Table 1 (coverage + local increments) | `table1_coverage.csv` | rho = 0: K=1 0.2948, K=4 0.4388, K=16 0.5867, K=64 0.7384; rho = 0.99 increments 0.85 / 1.53 / 3.15 and b(8-64) = 2.68 |
| Table 2 (exchange, exact integer) | `table2_exchange.csv` | p_a = 1, g = 3 dB: 2, 3, 4, 9, 30; p_a = 0.3, g = 3 dB: 2, 2, 2, 2, 2 |
| Table 3 (MCS points) | `table3_mcs_operating_points.csv` | MCS0 -82 dBm / 8.6 Mb/s, MCS7 -64 dBm / 86.0 Mb/s |
| Table 4 (equal budget) | `table4_equal_budget.csv` | B = 16, p_a = 1: nominal 0.4925, MCS0 0.7142 (best); p_a = 0.3: nominal 0.4046, MCS2 0.5304 (best), MCS0 0.3425 |
| Table 5 (duty cycle) | `table5_duty_cycle.csv` | p_a = 1: 0.2948 / 0.5151 / 0.5867 / 0.7384 |
| Table 6 (theta + ESS baselines) | `table6_theta.csv` | rho = 0.5: theta = 0.95, MAE = 0.0118, ESS MAE = 0.1354; rho = 0.99: theta = 0.53, MAE = 0.1062, ESS MAE = 0.3420 |
| Table 7 (interference) | `table7_interference.csv` | no interference: 0.29495, 0.401525, 0.5272; 10 bursty q = 0.1: 0.225025, 0.379675, 0.501725 |

Figure 1 is written to `output/figures/fig1.pdf` (panels: coverage vs K; exact K_eq for one
+6 dB copy at p_a = 1 and p_a = 0.3).

Numbers are rounded to four decimals in the CSVs; the manuscript rounds further.