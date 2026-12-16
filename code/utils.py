"""Shared constants: model parameters and the seed used for every simulation."""
SEED = 20261205
N_RECEIVERS = 40_000
PT_DBM = 20.0
N0_DBM = -95.0
PL0_DB = 40.0
PATH_LOSS_EXP = 3.4
GAMMA0_DB = 5.0
SIGMA_DB = 6.0
RHO_GRID = [0.0, 0.5, 0.8, 0.95, 0.99]
SIGMA_GRID = [4.0, 6.0, 8.0]
GAIN_GRID = [0.0, 3.0, 6.0, 9.0]
PA_GRID = [1.0, 0.3, 0.1]
K_GRID = [1, 2, 4, 8, 16, 32, 64]
K_TAIL = [128, 256, 512]
D_RANGE_M = (10.0, 400.0)
