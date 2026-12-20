import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import matplotlib
matplotlib.use("pgf")
import matplotlib.backends.backend_pgf as backend_pgf
import matplotlib.pyplot as plt

class _RetryTemporaryDirectory(tempfile.TemporaryDirectory):
    def cleanup(self):
        if self._finalizer.detach() or os.path.exists(self.name):
            for _ in range(10):
                try:
                    self._rmtree(self.name, ignore_errors=False)
                    return
                except OSError:
                    time.sleep(0.5)
            self._rmtree(self.name, ignore_errors=True)

backend_pgf.TemporaryDirectory = _RetryTemporaryDirectory

ROOT = Path.cwd()
OUT_PDF = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/figures/fig1.pdf")
OUT_PNG = OUT_PDF.with_name(OUT_PDF.stem + "_preview.png")

plt.rcParams.update({
    "pgf.texsystem": "pdflatex",
    "pgf.rcfonts": False,
    "text.usetex": True,
    "font.family": "serif",
    "axes.unicode_minus": False,
    "font.size": 9.4,
    "axes.labelsize": 10.2,
    "xtick.labelsize": 8.8,
    "ytick.labelsize": 8.8,
    "legend.fontsize": 8.8,
})

rows = list(csv.DictReader(open(Path("data/processed") / "coverage_grid.csv")))
for r in rows:
    for k in ("rho", "sigma", "gain_db", "p_awake", "coverage"):
        r[k] = float(r[k])
    r["K"] = int(r["K"])
keq = json.load(open(Path("data/processed") / "keq_tail.json"))

rhos = [0.0, 0.5, 0.8, 0.95, 0.99]
# Okabe-Ito colour-blind-safe palette, with distinct markers and line styles.
styles = {
    0.0:  ("#0072B2", "o", "-"),
    0.5:  ("#009E73", "s", "--"),
    0.8:  ("#E69F00", "^", "-."),
    0.95: ("#D55E00", "v", ":"),
    0.99: ("#CC79A7", "D", (0, (3, 1, 1, 1))),
}
fig, ax = plt.subplots(1, 2, figsize=(5.4, 2.15))
fig.subplots_adjust(left=0.105, right=0.985, top=0.90, bottom=0.24, wspace=0.42)
ax[0].set_title("(a)", fontsize=9.8)
ax[1].set_title("(b)", fontsize=9.8)
for rho in rhos:
    sel = sorted([r for r in rows if r["rho"] == rho and r["sigma"] == 6.0
                  and r["gain_db"] == 0.0 and r["p_awake"] == 1.0], key=lambda r: r["K"])
    color, marker, ls = styles[rho]
    ax[0].plot([r["K"] for r in sel], [r["coverage"] for r in sel],
               marker=marker, linestyle=ls, ms=3.6, lw=1.15,
               color=color, label=f"$\\rho$ = {rho}")
ax[0].set_xscale("log", base=2)
ax[0].set_xticks([1, 2, 4, 8, 16, 32, 64])
ax[0].set_xticklabels(["1", "2", "4", "8", "16", "32", "64"])
ax[0].set_xlim(0.9, 72)
ax[0].set_xlabel("repetitions $K$")
ax[0].set_ylabel("coverage probability")
ax[0].grid(alpha=0.25)
ax[0].legend(loc="upper left", frameon=True, borderpad=0.3,
             labelspacing=0.22, handlelength=1.7, handletextpad=0.4)

labels = ["0", "0.5", "0.8", "0.95", "0.99"]
vals_awake = [keq["by_pa"]["1.0"][str(r)]["6.0"]["k_eq_int"] for r in rhos]
vals_duty = [keq["by_pa"]["0.3"][str(r)]["6.0"]["k_eq_int"] for r in rhos]
x = list(range(len(rhos)))
w = 0.36
ax[1].bar([i - w / 2 for i in x], vals_awake, width=w, color="#0072B2", label="$p_a=1$")
ax[1].bar([i + w / 2 for i in x], vals_duty, width=w, color="#E69F00", label="$p_a=0.3$")
for i, v in enumerate(vals_awake):
    ax[1].text(i - w / 2, v * 1.08, str(v), ha="center", va="bottom", fontsize=8.8)
for i, v in enumerate(vals_duty):
    ax[1].text(i + w / 2, v * 1.08, str(v), ha="center", va="bottom", fontsize=8.8)
ax[1].set_yscale("log")
ax[1].set_ylim(1, 400)
ax[1].set_yticks([1, 10, 100])
ax[1].set_yticklabels(["1", "10", "100"])
ax[1].set_xticks(x)
ax[1].set_xticklabels(labels)
ax[1].set_xlabel("shadowing correlation $\\rho$")
ax[1].set_ylabel("$K_{\\mathrm{eq}}$ for $+6$ dB (copies)")
ax[1].grid(alpha=0.25, axis="y")
ax[1].legend(loc="upper left", frameon=True, borderpad=0.3, fontsize=9.6,
             handlelength=1.3, handletextpad=0.4)

OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT_PDF)
if shutil.which("pdftoppm"):
    subprocess.run(["pdftoppm", "-png", "-r", "220", "-singlefile",
                    str(OUT_PDF), str(OUT_PNG.with_suffix(""))], check=True)
print("wrote", OUT_PDF)
