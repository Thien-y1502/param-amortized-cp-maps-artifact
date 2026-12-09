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

df = pd.read_csv(DATA_DIR / "fig_accuracy_physicality_points.csv")
styles = {
    "CPTP-ME (W8,dM2)": (r"CPTP-ME ($W=8, d_M=2$)", OI["blue"], "o"),
    "Free-linear (W8,dM2)": (r"Free-linear ($W=8, d_M=2$)", OI["green"], "s"),
    "GRU-AR": ("GRU-AR", OI["vermilion"], "^"),
    "Banchi-RNN": ("Banchi-RNN", OI["purple"], "D"),
    "AIQD-su(2)": (r"AIQD-$\mathrm{su}(2)$", OI["gold"], "v"),
}

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.35, 3.10))
pa = df[df.panel == "a"]
for _, r in pa.iterrows():
    lab, col, mk = styles[r["method"]]
    ax1.scatter(r["x_val"], r["y_val"], color=col, marker=mk, s=46, edgecolors="white", linewidths=0.45, zorder=4, label=lab)
ax1.axhline(1e-7, color=OI["grey"], ls=":", lw=1.0)
add_clean_lateral_callout(ax1, (0.013, 1e-7), (0.024, 1.2e-6), "Zero-defect floor", color=OI["slate"], side="right", shrinkB=5, fontsize=8.5)
ax1.set_xscale("log"); ax1.set_yscale("log")
ax1.set_xlim(1.5e-3, 1.5e-1); ax1.set_ylim(4e-8, 8e-2)
ax1.set_xlabel(r"Mean trace distance, $D_1$ test")
ax1.set_ylabel("Invalid-state fraction")
ax1.set_title("(a) Accuracy vs. output validity", loc="left", pad=4, fontsize=9.8)
style_axes(ax1, grid="both")

pb = df[df.panel == "b"]
for _, r in pb.iterrows():
    lab, col, mk = styles[r["method"]]
    ax2.scatter(r["x_val"], r["y_val"], color=col, marker=mk, s=46, edgecolors="white", linewidths=0.45, zorder=4)
ax2.axhline(1e-7, color=OI["grey"], ls=":", lw=1.0)
ax2.text(0.0085, 1.8e-7, r"Free-linear: $0$ defect", fontsize=8.5, color=OI["green"], ha="left", va="bottom")
ax2.set_xscale("log"); ax2.set_yscale("log")
ax2.set_xlim(2e-3, 1.5e-1); ax2.set_ylim(4e-8, 6e-1)
ax2.set_xlabel(r"Mean unseen-state error, $D_2$ test")
ax2.set_ylabel("Mean linearity defect")
ax2.set_title("(b) Map-level consistency", loc="left", pad=4, fontsize=9.8)
style_axes(ax2, grid="both")

fig.tight_layout()
handles, labels = ax1.get_legend_handles_labels()
place_top_legend(fig, handles=handles, labels=labels, ncol=3, y=1.01, fontsize=8.5)
export_figure(fig, OUT_DIR, "fig6", overleaf_pdf=OVERLEAF_PDF, source_csvs=[DATA_DIR / "fig_accuracy_physicality_points.csv"], preset="springer_snjnl", dpi=600)
