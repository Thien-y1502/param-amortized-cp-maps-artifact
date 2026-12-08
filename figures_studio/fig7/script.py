import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, r"<LOCAL_WORKSPACE_REDACTED>")
from q1_figure_kit import OI, apply_style, export_figure, ortho_callout, style_axes

DATA_DIR = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OUT_DIR = pathlib.Path(__file__).resolve().parent
OVERLEAF_PDF = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>") / (OUT_DIR.name + ".pdf")
apply_style(preset="springer_snjnl")

iqr = pd.read_csv(DATA_DIR / "fig_settingB_iqr.csv")
means = pd.read_csv(DATA_DIR / "fig_settingB_means.csv")

styles = [
    ("TTM (K=10)", r"TTM ($K=10$)", OI["blue"], "-", 2.0),
    ("Per-system CPTP-ME (W8,dM2)", r"Per-system CPTP-ME ($W=8, d_M=2$)", OI["purple"], "--", 1.8),
    ("Per-system Markov (W1,dM1)", r"Per-system Markov ($W=1, d_M=1$)", OI["vermilion"], "-.", 1.8),
]

fig, ax = plt.subplots(figsize=(8.6, 3.7))
for key, lab, col, ls, lw in styles:
    sb = iqr[iqr.method == key].sort_values("t_delta")
    sm = means[means.method == key].sort_values("t_delta")
    ax.fill_between(sb.t_delta, sb.q25, sb.q75, color=col, alpha=0.14, lw=0)
    ax.plot(sm.t_delta, sm["mean"], ls=ls, lw=lw, color=col, label=lab)

ax.axvline(1.0, color=OI["grey"], ls="--", lw=1.25)
ortho_callout(ax, "Exact-map access ends ($t_m\\Delta = 1$)", (1.0, 0.056), (5.8, 0.074), color=OI["slate"], fontsize=9.0)
ax.set_xlim(0.0, 20.0)
ax.set_ylim(0.0, 0.132)
ax.set_xlabel(r"Time $t\Delta$")
ax.set_ylabel("Mean trace distance")
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.06, 0.99), fontsize=8.8)
style_axes(ax, grid="major")
fig.tight_layout()
export_figure(fig, OUT_DIR, "fig7", overleaf_pdf=OVERLEAF_PDF, source_csvs=[DATA_DIR / "fig_settingB_means.csv", DATA_DIR / "fig_settingB_iqr.csv"], preset="springer_snjnl", dpi=600)
