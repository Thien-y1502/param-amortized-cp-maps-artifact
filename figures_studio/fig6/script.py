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

df = pd.read_csv(DATA_DIR / "fig_accuracy_physicality_points.csv")
styles = {
    "CPTP-ME (W8,dM2)": (r"CPTP-ME ($W=8, d_M=2$)", OI["blue"], "o"),
    "Free-linear (W8,dM2)": (r"Free-linear ($W=8, d_M=2$)", OI["vermilion"], "s"),
    "GRU-AR": ("GRU-AR", OI["gold"], "^"),
    "Banchi-RNN": ("Banchi-RNN", OI["purple"], "D"),
    "AIQD-su(2)": (r"AIQD-su(2)", OI["green"], "v"),
}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 3.85))
pa = df[df.panel == "a"]
for _, r in pa.iterrows():
    lab, col, mk = styles[r["method"]]
    ax1.scatter(r["x_val"], r["y_val"], color=col, marker=mk, s=55, zorder=4, label=lab)
ax1.axhline(1e-7, color=OI["grey"], ls=":", lw=1.0)
ortho_callout(ax1, "Zero-defect floor", (0.014, 1e-7), (0.032, 8e-7), color=OI["grey"], fontsize=8.8)
ax1.set_xscale("log"); ax1.set_yscale("log")
ax1.set_xlim(1.5e-3, 1.5e-1); ax1.set_ylim(4e-8, 8e-2)
ax1.set_xlabel(r"Mean trace distance, $D_1$ test")
ax1.set_ylabel("Invalid-state fraction")
ax1.set_title("Accuracy versus output validity")
style_axes(ax1, grid="both")
ax1.text(0.02, 1.05, "(a)", transform=ax1.transAxes, fontweight="bold", fontsize=10.5)

pb = df[df.panel == "b"]
for _, r in pb.iterrows():
    lab, col, mk = styles[r["method"]]
    ax2.scatter(r["x_val"], r["y_val"], color=col, marker=mk, s=55, zorder=4)
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlim(2e-3, 1.5e-1); ax2.set_ylim(5e-8, 6e-1)
ax2.set_xlabel(r"Mean unseen-state error, $D_2$ test")
ax2.set_ylabel("Mean linearity defect")
ax2.set_title("Map-level consistency")
style_axes(ax2, grid="both")
ax2.text(0.02, 1.05, "(b)", transform=ax2.transAxes, fontweight="bold", fontsize=10.5)

handles, labels = ax1.get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=8.8, bbox_to_anchor=(0.5, -0.02))
fig.tight_layout(rect=[0, 0.10, 1, 1])
export_figure(fig, OUT_DIR, "fig6", overleaf_pdf=OVERLEAF_PDF, source_csvs=[DATA_DIR / "fig_accuracy_physicality_points.csv"], preset="springer_snjnl", dpi=600)
