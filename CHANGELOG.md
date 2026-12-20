# Changelog

## v1.2.2 — 2026-12-20

- Extended `code/16_robustness_checks.py` and `data/processed/robustness_checks.json`: interference K_eq and B=16 checks across rho in {0.8, 0.95, 0.99} and pa in {1, 0.3}; block wake-gate checks across pa in {0.3, 0.1} and rho in {0.5, 0.8, 0.95, 0.99}.
- Updated the manuscript robustness statements to report the extended range, the theta MAE reduction, and the copy-spacing interpretation of rho; aligned Data availability with the repository version.

## v1.2.1 — 2026-12-20

- Fixed `code/10_tables.py` Table 5 filter to select sigma = 6 dB, so `output/tables/table5_duty_cycle.csv` matches the manuscript and `EXPECTED.md`.
- Fixed `code/10_tables.py` Table 7 export to include the per-doubling increment column (pp per doubling) used in the manuscript.
- Added `code/16_robustness_checks.py` and `data/processed/robustness_checks.json` (interference K_eq/B=16, block wake-gate and gamma0/radius sensitivity); added to both run scripts.
- Added `code/17_equal_budget_ci.py` and `data/processed/equal_budget_ci.json` (paired receiver-bootstrap winner-minus-runner-up intervals for Table 4).
- Corrected `code/14_keq_uncertainty.py` to report the symmetric bootstrap half-width (12 copies); updated `keq_uncertainty.json`, `DATA_DICTIONARY.md` and `EXPECTED.md`.
- Aligned the `07_mcs_airtime.py` docstring source with IEEE Std 802.11ax-2021 Table 27-51; removed the orphan `data/processed/airtime.json`; documented artifact seeds in `DATA_DICTIONARY.md`; updated README/version metadata.

## v1.2.0 — 2026-12-19

- Added `code/14_keq_uncertainty.py`: paired receiver-bootstrap 95% intervals for the integer exchange count (`B = 2000`, bootstrap seed 20261219); writes `data/processed/keq_uncertainty.json`.
- Added `code/15_theta_holdout.py`: leave-one-setting-out, leave-one-sigma, leave-one-gain and leave-one-duty-cycle refits of the exceedance exponent; writes `data/processed/theta_holdout.json`.
- Updated `code/10_tables.py`, `output/tables/table2_exchange.csv`, `output/tables/table6_theta.csv`, `output/EXPECTED.md`, `data/DATA_DICTIONARY.md` and the run scripts.
- Updated `CITATION.cff` and version metadata to v1.2.0.

## v1.1.0 — 2026-12-16

- Updated data, tables and figures for the current manuscript.
- Removed the legacy `table` block from `mcs_airtime.json`; scripts and documentation aligned.

## v1.0.0 — 2026-12-06

- Initial release: coverage grid, tail study, exceedance-exponent fit, effective-sample-size error, interference, density, MCS-anchored airtime tables, Figure 1 and derived tables.
- 180-cell coverage grid, tail study to K = 512, exceedance-exponent fit, effective-sample-size
  error, co-channel interference grid, receiver-density study, MCS-anchored airtime tables
  (MCS4 and MCS7 references), Figure 1 and the eight derived tables.