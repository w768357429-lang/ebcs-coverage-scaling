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
from matplotlib.lines import Line2D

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
IN_JSON = Path("data/processed") / "equal_budget.json"
OUT_PDF = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/figures/fig2.pdf")
OUT_PNG = OUT_PDF.with_name(OUT_PDF.stem + "_preview.png")

plt.rcParams.update({
    "pgf.texsystem": "pdflatex",
    "pgf.rcfonts": False,
    "text.usetex": True,
    "font.family": "serif",
    "axes.unicode_minus": False,
    "font.size": 9.2,
    "axes.labelsize": 9.6,
    "xtick.labelsize": 8.6,
    "ytick.labelsize": 8.6,
    "legend.fontsize": 8.4,
})

data = json.load(open(IN_JSON))
series = [
    ("nominal", "nominal repetition", "#4d4d4d", "--", "s"),
    ("MCS3", "MCS3 ($r=1.5$)", "#0072B2", "-", "o"),
    ("MCS2", "MCS2 ($r=2$)", "#009E73", "-", "^"),
    ("MCS1", "MCS1 ($r=3$)", "#E69F00", "-", "v"),
    ("MCS0", "MCS0 ($r=6$)", "#D55E00", "-", "D"),
]

fig, axes = plt.subplots(1, 2, figsize=(5.4, 2.45), sharey=True)
fig.subplots_adjust(left=0.105, right=0.985, top=0.90, bottom=0.38, wspace=0.10)
for ax, pa, panel in ((axes[0], 1.0, "(a) $p_a = 1$ (always-awake)"),
                      (axes[1], 0.3, "(b) $p_a = 0.3$ (duty-cycled)")):
    rows = sorted([r for r in data["rows"] if abs(float(r["p_a"]) - pa) < 1e-9],
                  key=lambda r: int(r["B"]))
    budgets = [int(r["B"]) for r in rows]
    for key, label, color, ls, marker in series:
        if key == "nominal":
            ys = [float(r["nominal"]) for r in rows]
        else:
            ys = [float(r["steps"][key]["coverage"]) for r in rows]
        ax.plot(budgets, ys, color=color, linestyle=ls, marker=marker,
                markersize=3.6, linewidth=1.15, label=label)
    for r in rows:
        best = r["best"]
        y = float(r["nominal"]) if best == "nominal" else float(r["steps"][best]["coverage"])
        ax.scatter([int(r["B"])], [y], s=55, facecolors="none", edgecolors="black",
                   linewidths=1.0, zorder=5)
    ax.set_xscale("log", base=2)
    ax.set_xticks(budgets)
    ax.set_xticklabels([str(b) for b in budgets])
    ax.set_xlabel("nominal budget $B$ (copy slots)")
    ax.set_title(panel, fontsize=9.8)
    ax.set_ylim(0.30, 0.92)
    ax.set_yticks([0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
    ax.grid(alpha=0.25)

axes[0].set_ylabel("coverage probability")
handles, labels = axes[0].get_legend_handles_labels()
handles.append(Line2D([0], [0], marker="o", color="w", markerfacecolor="none",
                      markeredgecolor="black", markersize=6.5, label="best at budget"))
labels.append("best at budget")
fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=8.4,
           frameon=False, bbox_to_anchor=(0.5, 0.005),
           handlelength=1.8, columnspacing=0.9, handletextpad=0.45)
OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUT_PDF)
if shutil.which("pdftoppm"):
    subprocess.run(["pdftoppm", "-png", "-r", "220", "-singlefile",
                    str(OUT_PDF), str(OUT_PNG.with_suffix(""))], check=True)
print("wrote", OUT_PDF)
