# Data dictionary

## data/processed/coverage_grid.csv

One row per simulated configuration and repetition count (1260 rows).

| column | type | unit | meaning |
|---|---|---|---|
| rho | float | - | lag-1 correlation of the AR(1) shadowing, in {0, 0.5, 0.8, 0.95, 0.99} |
| sigma | float | dB | standard deviation of the shadowing, in {4, 6, 8} |
| gain_db | float | dB | link margin recovered by stepping down to a more robust MCS, in {0, 3, 6, 9} |
| p_awake | float | - | receiver duty cycle (probability of being awake for a copy), in {1, 0.3, 0.1} |
| K | integer | copies | number of transmissions of the frame, in {1, 2, 4, 8, 16, 32, 64} |
| coverage | float | probability | fraction of receivers that decode at least one copy |

## data/processed/coverage_summary.json

`N_receivers` (count), `model` (text), `sigma6_rho_scan` (rho -> coverage at K = 1, 4, 16, 64
for sigma = 6 dB, g = 0, always awake), `mcs_vs_repetition`, `duty_cycle`, `kmax_ceiling`.

## data/processed/keq_tail.json

Exact integer exchange count from `code/11_reviewer_recompute.py`: for each duty cycle
`p_a` in {1, 0.3, 0.1}, correlation `rho`, and gain `g` in {3, 4, 6, 7, 9, 12} dB, the
smallest integer `k_eq_int` in 1..1024 with `C(k; p_a) >= C(1; g, p_a)`, plus
`k_eq_interp` (log-linear interpolation) and the coverage values at those points. This is
the source for Table 2 and the exchange-rate panel of Figure 1.

## data/processed/keq_uncertainty.json

Paired receiver-bootstrap 95% intervals for the Table 2 entries, from
`code/14_keq_uncertainty.py`: base seed 20261205, bootstrap seed 20261219, N = 40,000
receivers, B = 2000 resamples. Keys `by_pa -> p_a -> rho -> gain_db` give `k_eq_int`,
`boot_median`, `ci95` and `ci95_over_kmax` (`kmax = 1024`); at p_a = 1, rho = 0.99, g = 12 dB the interval is 766-820. `table2_max_ci95_halfwidth` is the largest
symmetric half-width over the Table 2 cells (12 copies; p_a = 0.3 intervals equal the integer).

## data/processed/equal_budget.json

Equal-airtime-budget comparison from `code/11_reviewer_recompute.py` at `rho = 0.8`,
`sigma = 6` dB: for `B` in {16, 32, 64} and `p_a` in {1, 0.3}, coverage of `B` nominal
copies versus `floor(B/r)` copies at the MCS4 step-down points of Table 3, plus the best
choice. This is the source for Table 4.

## data/processed/equal_budget_ci.json

Paired receiver-bootstrap intervals for the Table 4 winner-versus-runner-up margins, from
`code/17_equal_budget_ci.py`: base seed 20261205, bootstrap seed 20261219, N = 40,000
receivers, B = 2000 resamples. Each row gives `B`, `p_a`, `coverage`, `best`,
`runner_up`, `margin` (best minus runner-up), `diff_ci95`, `best_bootstrap_frequency`
and `tie_at_95`.

## data/processed/robustness_checks.json

Sensitivity, block-wake-gate and interference exchange checks from
`code/16_robustness_checks.py` (base seed 20261205, N = 40,000, sigma = 6 dB). Sections:
`meta`; `interference` (no interference and 10 interferers under bursty q = 0.1/0.3,
static always-on and fading always-on, for rho in {0.8, 0.95, 0.99} and p_a in {1, 0.3}:
`k_eq_g6`, K1/4/16/64 coverage and `b16` ranking; each interference `b16` block also carries `runner_up`, `margin`, paired receiver-level `margin_ci95`, `tie_at_95` and `ranking_criterion`);
`wake_gate` (independent versus length-4/8 block gates at p_a in {0.3, 0.1} and
rho in {0.5, 0.8, 0.95, 0.99}: K_eq for g = 4/6/7/9/12 dB and B = 16 ranking);
`calibration` (gamma0 in {3, 5, 7} dB and cell radius in {300, 400, 500} m at rho = 0.8,
p_a in {1, 0.3}: K_eq for MCS4 steps and B = 16 ranking).

## data/processed/independent_seed_budget.json

Equal-budget winner replication from `code/18_independent_seed.py`: three fresh seeds
(20261221, 20261222, 20261223), N = 40,000, rho = 0.8, sigma = 6 dB, B in {16, 32, 64},
p_a in {1, 0.3}. Each row gives `seed`, `p_a`, `B`, candidate `coverage`, `best`,
`runner_up`, `margin`, paired receiver-bootstrap `diff_ci95` (B = 2000) and `tie_at_95`.

## data/processed/block_wake_precision.json

High-precision block-wake check from `code/19_block_wake_precision.py`: N = 200,000,
seed = 20261224, p_a = 0.1, four-copy block gates, sigma = 6 dB, rho in {0.5, 0.8, 0.95,
0.99}. Each row gives the B = 16 candidate coverages, `best`, `runner_up`, `margin`,
`margin_ci95`, `tie_at_95`, the MCS2-minus-nominal difference and its paired
receiver-level 95% normal-approximation interval, and `k_eq_g6`.

## data/processed/rev_sims.json

| key | meaning |
|---|---|
| A | receiver-density study: uniform in distance, area-uniform and log-uniform populations; `curve` (K -> coverage) and `pp_per_doubling_8_512` |
| B | exact integer `K_eq(g; rho)` at `p_a = 1`, keys `rho<r>_g<g>` |
| C | segmented per-doubling increments between K = 1, 4, 16, 64 and the fitted increments over 8-64 and 8-512 |
| D | exceedance exponent fits (exact `p`, no histogram), keys `rho<r>_win<2|8>` with `theta` and `mae` |

## data/processed/intf_v2.json

List of nine interference conditions: `n_int` (interferers), `mode` (none / bursty / always
on / always on with fading), `q` (activation probability per copy), `coverage` (K -> coverage
for K = 1, 4, 16, 64). This supersedes the earlier coarse multi-AP grid.

## data/processed/mcs_airtime.json

`sensitivity` (MCS -> minimum input level, dBm) and `rates` (MCS -> PHY rate, Mb/s).
Sensitivity values follow IEEE Std 802.11ax-2021 Table
27-51 for a 20 MHz PPDU; they define relative dB steps and airtime ratios, not the absolute
SNR threshold used in the simulation.

## data/processed/mcs7_ref.json

Same airtime comparison repeated with MCS7 as the reference: `rho<r>_<MCS>` -> g, r, K_eq,
verdict.

## data/processed/theta_fit.json, keff_validation.json, tail_growth.json,
## single_vs_population.json

- `theta_fit.json`: exact-p minimum-MAE fit over all (sigma, g, p_a) cells and
  K in {2,4,8,16,32,64}: rho -> theta, MAE of the fitted law, i.i.d. baseline and ESS baseline.
- `theta_holdout.json`: leave-one-setting-out (36 folds), leave-one-sigma, leave-one-gain
  and leave-one-p_a refits of theta from `code/15_theta_holdout.py`: rho ->
  `theta`, `mae_in_sample`, `mae_leave_one_setting`, groupwise MAEs and fold theta range.
- `keff_validation.json`: rho -> MAE of the effective-sample-size predictor and of the
  correlation-blind predictor, plus the maximum absolute error.
- `tail_growth.json`: rho -> per-doubling increment and intercept fitted over K up to 512.
- `single_vs_population.json`: single-receiver curves at fixed margins and the population
  average used in Section 4.4, regenerated by `code/12_single_vs_population.py`.

Numbers outside the simulated range in legacy files are written as `>64`; current exchange
tables use exact integer search up to 1024 copies and only mark `>1024` if not reached.

## Seed provenance

Most canonical artifacts (`00_make_raw.py`, `01_coverage_grid.py`, `03_theta_fit.py`,
`04_keff_validation.py`, `05_interference.py`, `08_mcs7_reference.py`,
`11_reviewer_recompute.py`, `14_keq_uncertainty.py` base draws,
`15_theta_holdout.py`, `16_robustness_checks.py`, `17_equal_budget_ci.py` base draws)
use seed 20261205. Exceptions: `02_tail_growth.py` uses seed 7; `12_single_vs_population.py`
uses seed 11; `06_revision_checks.py` uses seeds 20261206 and 20261207 (with the dense
grid segment using 20261205); the paired receiver-bootstrap scripts `14_keq_uncertainty.py`
and `17_equal_budget_ci.py` use bootstrap seed 20261219. The independent-seed replication uses seeds 20261221-20261223 with bootstrap seed = base seed + 1; the high-precision block-wake check uses seed 20261224 and N = 200,000.
