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

df = pd.read_csv(DATA_DIR / "fig_paired_effects_cis.csv")
# Plot bottom-to-top so first row sits at top
df_rev = df.iloc[::-1].reset_index(drop=True)
y = np.arange(len(df_rev))

col_map = {
    "Embedding": OI["blue"],
    "Free-linear": OI["vermilion"],
    "GRU-AR": OI["gold"],
    "Banchi-RNN": OI["purple"],
}
mk_map = {"Embedding": "o", "Free-linear": "s", "GRU-AR": "^", "Banchi-RNN": "D"}

fig, ax = plt.subplots(figsize=(9.0, 4.9))
ax.axvline(0.0, color=OI["grey"], ls="--", lw=1.2)
for sep in (1.5, 5.5, 9.5):
    ax.axhline(sep, color=OI["grey"], ls=":", lw=0.75, alpha=0.6)

for i, row in df_rev.iterrows():
    comp = row["comparison"]
    fam = next(k for k in col_map if k in comp)
    c, mk = col_map[fam], mk_map[fam]
    x_lo = row["mean_diff"] - row["ci_low"]
    x_hi = row["ci_high"] - row["mean_diff"]
    ax.errorbar(row["mean_diff"], i, xerr=[[x_lo], [x_hi]], fmt=mk, color=c, ecolor=c,
                elinewidth=1.6, capsize=3.2, ms=5.5, zorder=4)

ax.set_yticks(y, df_rev["comparison"])
ax.set_xlabel("Paired difference (comparator minus CPTP-ME; positive favors CPTP-ME)")
ax.set_xlim(-0.0025, 0.0275)
style_axes(ax, grid="major")
fig.tight_layout()
export_figure(fig, OUT_DIR, "fig5", overleaf_pdf=OVERLEAF_PDF, source_csvs=[DATA_DIR / "fig_paired_effects_cis.csv"], preset="springer_snjnl", dpi=600)
