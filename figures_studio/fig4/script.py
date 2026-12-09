import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd

sys.path.insert(0, r"<LOCAL_WORKSPACE_REDACTED>")
from q1_figure_kit import OI, add_clean_lateral_callout, apply_style, export_figure, place_top_legend, style_axes

DATA_DIR = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
OUT_DIR = pathlib.Path(__file__).resolve().parent
OVERLEAF_PDF = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>") / (OUT_DIR.name + ".pdf")
apply_style(preset="springer_snjnl", base_font=9.5, title_font=10.0, tick_font=9.0, legend_font=8.5)

iqr = pd.read_csv(DATA_DIR / "fig_error_time_iqr.csv")
means = pd.read_csv(DATA_DIR / "fig_error_time_means.csv")
t_end = float(iqr.t_delta.max())

styles = [
    ("CPTP-ME (W8,dM2)", r"CPTP-ME ($W=8, d_M=2$)", OI["blue"], "-", 2.0, True),
    ("Free-linear (W8,dM2)", r"Free-linear ($W=8, d_M=2$)", OI["green"], "--", 1.7, False),
    ("GRU-AR", "GRU-AR", OI["vermilion"], "-.", 1.7, True),
    ("Semi-Markov (W8,dM1)", r"Semi-Markov ($W=8, d_M=1$)", OI["gold"], ":", 1.8, False),
    ("Banchi-RNN", "Banchi-RNN", OI["purple"], (0, (5, 2, 1, 2)), 1.6, False),
]

fig, ax = plt.subplots(figsize=(6.35, 3.10))
for key, lab, col, ls, lw, show_iqr in styles:
    sub_b = iqr[(iqr.method == key) & (iqr.t_delta <= t_end)].sort_values("t_delta")
    sub_m = means[(means.method == key) & (means.t_delta <= t_end)].sort_values("t_delta")
    if show_iqr:
        ax.fill_between(sub_b.t_delta, sub_b.q25, sub_b.q75, color=col, alpha=0.14, lw=0)
    ax.plot(sub_m.t_delta, sub_m["mean"], ls=ls, lw=lw, color=col, label=lab)

ax.axvline(10.0, color=OI["grey"], ls="--", lw=1.25)
add_clean_lateral_callout(ax, (10.0, 0.0108), (11.5, 0.0108), r"Training horizon ($t\Delta = 10$)", color=OI["slate"], side="right", shrinkB=5, fontsize=8.6)
ax.set_xlim(0.0, t_end)
ax.set_ylim(0.0, 0.0128)
ax.set_xlabel(r"Time $t\Delta$")
ax.set_ylabel(r"Trace distance $D_{\mathrm{tr}}(\widehat{\rho}_t, \rho_t)$")
style_axes(ax, grid="major")
fig.tight_layout()
handles, labels = ax.get_legend_handles_labels()
handles.append(Patch(facecolor=OI["blue"], alpha=0.18, edgecolor=OI["grey"], lw=0.5, label="Shaded: 25th to 75th pct IQR"))
labels.append("Shaded: 25th to 75th pct IQR")
place_top_legend(fig, handles=handles, labels=labels, ncol=3, y=1.01, fontsize=8.5)
export_figure(fig, OUT_DIR, "fig4", overleaf_pdf=OVERLEAF_PDF, source_csvs=[DATA_DIR / "fig_error_time_means.csv", DATA_DIR / "fig_error_time_iqr.csv"], preset="springer_snjnl", dpi=600)
