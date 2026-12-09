import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, r"<LOCAL_WORKSPACE_REDACTED>")
from q1_figure_kit import OI, apply_style, export_figure, ortho_callout, place_top_legend, style_axes

DATA_DIR = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OUT_DIR = pathlib.Path(__file__).resolve().parent
OVERLEAF_PDF = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>") / (OUT_DIR.name + ".pdf")
apply_style(preset="springer_snjnl")

iqr = pd.read_csv(DATA_DIR / "fig_error_time_iqr.csv")
means = pd.read_csv(DATA_DIR / "fig_error_time_means.csv")

styles = [
    ("CPTP-ME (W8,dM2)", r"CPTP-ME ($W=8, d_M=2$)", OI["blue"], "-", 2.0),
    ("Free-linear (W8,dM2)", r"Free-linear ($W=8, d_M=2$)", OI["green"], "--", 1.7),
    ("GRU-AR", "GRU-AR", OI["vermilion"], "-.", 1.7),
    ("Semi-Markov (W8,dM1)", r"Semi-Markov ($W=8, d_M=1$)", OI["gold"], ":", 1.8),
    ("Banchi-RNN", "Banchi-RNN", OI["purple"], (0, (5, 2, 1, 2)), 1.6),
]

fig, ax = plt.subplots(figsize=(8.6, 3.8))
for key, lab, col, ls, lw in styles:
    sub_b = iqr[iqr.method == key].sort_values("t_delta")
    sub_m = means[means.method == key].sort_values("t_delta")
    ax.fill_between(sub_b.t_delta, sub_b.q25, sub_b.q75, color=col, alpha=0.14, lw=0)
    ax.plot(sub_m.t_delta, sub_m["mean"], ls=ls, lw=lw, color=col, label=lab)

ax.axvline(10.0, color=OI["grey"], ls="--", lw=1.25)
ortho_callout(ax, "Training horizon ($t\\Delta = 10$)", (10.0, 0.0102), (14.4, 0.0108), color=OI["slate"], fontsize=9.2)
ax.set_xlim(0.0, 20.0)
ax.set_ylim(0.0, 0.0128)
ax.set_xlabel(r"Time $t\Delta$")
ax.set_ylabel(r"Trace distance $D_{\mathrm{tr}}(\widehat{\rho}_t, \rho_t)$")
style_axes(ax, grid="major")
fig.tight_layout()
place_top_legend(fig, ncol=3, y=0.93, top_margin=0.84)
export_figure(fig, OUT_DIR, "fig4", overleaf_pdf=OVERLEAF_PDF, source_csvs=[DATA_DIR / "fig_error_time_means.csv", DATA_DIR / "fig_error_time_iqr.csv"], preset="springer_snjnl", dpi=600)
