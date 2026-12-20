# Raw data

There is no externally collected raw dataset. All inputs to this study are synthetic Monte
Carlo draws produced by `code/01_coverage_grid.py` with the fixed seed 20261205:
`data/raw/design_matrix.csv` is the design: 180 rows (one per cell) listing the correlation,
shadowing spread, MCS gain and duty cycle, plus the seed that drives every random draw.
Receiver distances (uniform in [10, 400] m) and the AR(1) shadowing realisations are then
drawn inside `code/01_coverage_grid.py` from that seed.

Because the generator is in this repository and the seed is fixed, the raw layer is
reproducible rather than archived: running `code/01_coverage_grid.py` regenerates it. The
canonical results derived from it are stored in `data/processed/` so that the manuscript
tables can be re-derived without re-running the simulation.
