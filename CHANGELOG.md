# Changelog

## v1.2.5 (2026-12-20)

- Extended the `K_eq` integer search in `code/11_reviewer_recompute.py` and `code/14_keq_uncertainty.py` from 512 to 1024 copies and regenerated `keq_tail.json` and `keq_uncertainty.json`. The `+12` dB MCS0 step at `p_a = 1`, `rho = 0.99` is no longer right-censored: `K_eq = 793` (95% paired-bootstrap interval 766-820).
- Added `code/18_independent_seed.py` and `data/processed/independent_seed_budget.json`: three fresh seeds (20261221-20261223) reproduce the equal-budget point-estimate winners in all 18 seed-by-budget rows; the only interval including zero is the always-awake B=64 MCS0-vs-MCS1 pair on one seed.
- Added `code/19_block_wake_precision.py` and `data/processed/block_wake_precision.json`: N = 200,000, seed 20261224, p_a = 0.1, four-copy block wake gates resolve rho = 0.5 and 0.8 in favour of nominal repetition, leave rho = 0.95 tied, and show MCS2 leading at rho = 0.99.
- Aligned output-table filenames with the manuscript numbering: `output/tables/table5_theta.csv` and `output/tables/table6_duty_cycle.csv`.
- Updated the manuscript, `output/EXPECTED.md`, `data/DATA_DICTIONARY.md`, README, CITATION.cff and both run scripts.

## v1.2.4 (2026-12-20)

- Corrected the Table 1 Monte Carlo footnote: one-estimate 95% half-width is at most 0.0049 and the independent-difference half-width is about 0.0069; comparisons within a table reuse common random numbers.
- Aligned the duty-cycled exchange range as 2-3 copies on the tabulated 3-9 dB gains (3-4 for +12 dB), labelled the K>=8 theta errors as in-sample, and qualified the p_a=0.1 block-gate comparisons as point estimates rather than resolved rankings.
- Scoped the fixed-budget correlation claim to the tested rho=0.8, clarified the equal-budget best-choice selection protocol, distinguished the Table 1 (8<=K<=64 slope) and Table 7 (1<=K<=64 average increment) windows, and labelled the theta held-out validation as holding out settings on a fixed receiver sample.
- Changed the logarithmic-law equation to 100 C(K) with slope b(rho,D,w) in percentage points per doubling, clarified the local least-squares approximation and its curvature, and removed the unsupported shadowing-invariance sentence.
- Clarified seed provenance for the tail-growth check and uniform-distance density slopes, added the one-copy integer resolution caveat for interference K_eq values, varied repeated headline statistics, fixed the duplicated ICC booktitle string, and replaced the vague shadowing-spread wording with the reported 8.1-8.2 dB office and 3.6-4.3 dB industrial ranges.

## v1.2.3 (2026-12-20)

- Added paired receiver-level 95% confidence intervals, winner-runner-up margins and a tie flag to the co-channel B=16 comparisons in `code/16_robustness_checks.py` and `data/processed/robustness_checks.json`.
- Revised Section 5.7 to call a lead only when the paired interval excludes zero, report the rho=0.8/q=0.3 and rho=0.8/fading-always-on pairs as ties, and include the rho=0.95/q=0.3 MCS1 lead in the summary.
- Clarified the rho=0 (10.1) and rho=0.5 (10.4) density slopes, added the always-awake qualifier to the 2.7-7.9 points-per-doubling range, corrected the provenance of Table 2, described the theta fit as using analytic conditional success probabilities, and reported the p_a=0.1 block-wake-gate results.

## v1.2.2 (2026-12-20)

- Extended `code/16_robustness_checks.py` and `data/processed/robustness_checks.json`: interference K_eq and B=16 checks across rho in {0.8, 0.95, 0.99} and pa in {1, 0.3}; block wake-gate checks across pa in {0.3, 0.1} and rho in {0.5, 0.8, 0.95, 0.99}.
- Updated the manuscript robustness statements to report the extended range, the theta MAE reduction, and the copy-spacing interpretation of rho; aligned Data availability with the repository version.

## v1.2.1 (2026-12-20)

- Fixed the `code/10_tables.py` duty-cycle filter to select sigma = 6 dB, so the duty-cycle table matches the manuscript and `EXPECTED.md`.
- Fixed `code/10_tables.py` Table 7 export to include the per-doubling increment column (pp per doubling) used in the manuscript.
- Added `code/16_robustness_checks.py` and `data/processed/robustness_checks.json` (interference K_eq/B=16, block wake-gate and gamma0/radius sensitivity); added to both run scripts.
- Added `code/17_equal_budget_ci.py` and `data/processed/equal_budget_ci.json` (paired receiver-bootstrap winner-minus-runner-up intervals for Table 4).
- Corrected `code/14_keq_uncertainty.py` to report the symmetric bootstrap half-width (12 copies); updated `keq_uncertainty.json`, `DATA_DICTIONARY.md` and `EXPECTED.md`.
- Aligned the `07_mcs_airtime.py` docstring source with IEEE Std 802.11ax-2021 Table 27-51; removed the orphan `data/processed/airtime.json`; documented artifact seeds in `DATA_DICTIONARY.md`; updated README/version metadata.

## v1.2.0 (2026-12-19)

- Added `code/14_keq_uncertainty.py`: paired receiver-bootstrap 95% intervals for the integer exchange count (`B = 2000`, bootstrap seed 20261219); writes `data/processed/keq_uncertainty.json`.
- Added `code/15_theta_holdout.py`: leave-one-setting-out, leave-one-sigma, leave-one-gain and leave-one-duty-cycle refits of the exceedance exponent; writes `data/processed/theta_holdout.json`.
- Updated `code/10_tables.py`, the exchange and theta tables, `output/EXPECTED.md`, `data/DATA_DICTIONARY.md` and the run scripts.
- Updated `CITATION.cff` and version metadata to v1.2.0.

## v1.1.0 (2026-12-16)

- Updated data, tables and figures for the current manuscript.
- Removed the legacy `table` block from `mcs_airtime.json`; scripts and documentation aligned.

## v1.0.0 (2026-12-06)

- Initial release: coverage grid, tail study, exceedance-exponent fit, effective-sample-size error, interference, density, MCS-anchored airtime tables, Figure 1 and derived tables.
- 180-cell coverage grid, tail study to K = 512, exceedance-exponent fit, effective-sample-size
  error, co-channel interference grid, receiver-density study, MCS-anchored airtime tables
  (MCS4 and MCS7 references), Figure 1 and the eight derived tables.
