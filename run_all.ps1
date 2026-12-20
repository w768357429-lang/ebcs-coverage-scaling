# Run the full pipeline from the repository root.
$ErrorActionPreference = "Stop"
python code/00_make_raw.py
python code/01_coverage_grid.py
python code/02_tail_growth.py
python code/03_theta_fit.py
python code/04_keff_validation.py
python code/05_interference.py
python code/11_reviewer_recompute.py
python code/12_single_vs_population.py
python code/06_revision_checks.py
python code/07_mcs_airtime.py
python code/08_mcs7_reference.py
python code/09_figure.py
python code/13_equal_budget_figure.py
python code/14_keq_uncertainty.py
python code/15_theta_holdout.py
python code/16_robustness_checks.py
python code/17_equal_budget_ci.py
python code/18_independent_seed.py
python code/19_block_wake_precision.py
python code/10_tables.py
Write-Host "All outputs written to output/. Compare with output/EXPECTED.md."