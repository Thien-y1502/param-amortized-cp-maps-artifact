#!/usr/bin/env python3
"""Rebuild all V2 figures (fig1..fig3 TikZ lmodern --| + fig4..fig7 Matplotlib cmr10) for 22_J22_Param_Amortized_CP_Maps."""

from __future__ import annotations

import pathlib
import subprocess
import sys

from PIL import Image, ImageDraw

STUDIO_V2 = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
sys.path.insert(0, str(STUDIO_V2))
from compile_tikz import compile_tikz

PAPER_DIR = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
FIG_STUDIO = PAPER_DIR / "figures_studio"
OVERLEAF = PAPER_DIR / "overleaf_package"


def build_tikz_diagrams() -> None:
    fig1_tex = r"""\documentclass[border=6pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning,fit,backgrounds,calc}
\definecolor{oiBlue}{HTML}{0072B2}
\definecolor{oiGreen}{HTML}{009E73}
\definecolor{oiOrange}{HTML}{E69F00}
\definecolor{oiPurple}{HTML}{CC79A7}
\definecolor{oiSlate}{HTML}{334155}
\begin{document}
\begin{tikzpicture}[
  >=Latex,
  font=\normalsize,
  bx/.style={draw=#1, fill=#1!9, rounded corners=2pt, line width=0.95pt, minimum height=11mm, align=center, inner sep=5pt},
  hdr/.style={font=\normalsize\bfseries, text=oiSlate, anchor=west},
  arr/.style={-{Latex[length=2.3mm]}, line width=0.95pt, color=oiSlate}
]
% Row 1: Microscopic System-Bath Origin
\node[hdr] at (-0.6, 6.05) {(a) Microscopic System--Bath Origin};
\node[bx=oiBlue, minimum width=26mm] (prep0) at (0.8, 3.70) {$\rho_0 \otimes \rho_B^\beta$};
\node[bx=oiOrange, minimum width=44mm] (ham) at (4.7, 5.10) {$H_{\mathrm{tot}} = H_S(\epsilon,\Delta) + H_B + H_{SB}$\\$J(\omega;\lambda,\gamma),\; \beta$};
\node[bx=oiGreen, minimum width=44mm] (unit) at (4.7, 3.70) {$U_{\boldsymbol{\theta}}(t)(\cdot)U_{\boldsymbol{\theta}}^{\dagger}(t)$};
\node[bx=oiGreen, minimum width=18mm] (trb) at (8.5, 3.70) {$\operatorname{Tr}_B$};
\node[bx=oiBlue, minimum width=36mm] (lam) at (11.9, 3.70) {$\Lambda_t^{\boldsymbol{\theta}}(\rho_0) = \rho_S(t)$};
\draw[arr] (prep0.east) -- (unit.west);
\draw[arr] (unit.east) -- (trb.west);
\draw[arr] (trb.east) -- (lam.west);
\draw[arr, dashed] (ham.south) -- (unit.north);

% Row 2: Hypernetwork Kraus Amortization
\node[hdr] at (-0.6, 2.35) {(b) Hypernetwork Kraus Amortization};
\node[bx=oiPurple, minimum width=24mm] (theta) at (0.7, 1.35) {Bath params\\$\boldsymbol{\theta}$};
\node[bx=oiBlue, minimum width=42mm] (hnet) at (4.6, 1.35) {Conditional Network\\Amortized generator};
\node[bx=oiOrange, minimum width=58mm] (kgen) at (10.6, 1.35) {Auxiliary state $\tau_{\boldsymbol{\theta}}$, weights $\{w_k(\boldsymbol{\theta})\}$,\\Kraus operators $\{K_{k,r}^{\boldsymbol{\theta}}\}$};
\draw[arr] (theta.east) -- (hnet.west);
\draw[arr] (hnet.east) -- (kgen.west);

% Row 3: Causal Density Propagation
\node[hdr] at (-0.6, 0.15) {(c) Causal Density-Operator Propagation};
\node[bx=oiGreen, minimum width=28mm] (sig0) at (0.8, -1.95) {Init joint state\\$\sigma_0 = \rho_0 \otimes \tau_{\boldsymbol{\theta}}$};
\node[bx=oiBlue, minimum width=36mm] (hist) at (4.7, -1.95) {Joint-state history\\$\sigma_t, \ldots, \sigma_{t-m_t}$};
\node[bx=oiGreen, minimum width=40mm] (upd) at (9.1, -1.95) {CPTP history update\\$\sum_k \bar{w}_{t,k}\Phi_k(\sigma_{t-k})$};
\node[bx=oiBlue, minimum width=26mm] (trm) at (12.9, -1.95) {Partial trace\\$\widehat{\rho}_{t+1} = \operatorname{Tr}_M \sigma_{t+1}$};

\draw[arr] (sig0.east) -- (hist.west);
\draw[arr] (hist.east) -- (upd.west);
\draw[arr] (upd.east) -- (trm.west);

% Orthogonal dashed parameter feeds & causal return loop
\draw[arr, dashed, color=oiOrange!85!black] ([xshift=-15mm]kgen.south) -- (upd.north);
\draw[arr, dashed, color=oiPurple!85!black] ([xshift=-25mm]kgen.south) |- (sig0.north |- 0,-0.52) -| (sig0.north);
\draw[arr, dashed, color=oiGreen!75!black] (upd.south) -- ++(0,-0.65) -| (hist.south) node[pos=0.25, below=2pt, font=\small, text=black] {Causal joint-state recursion};
\end{tikzpicture}
\end{document}
"""

    fig2_tex = r"""\documentclass[border=6pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta,positioning}
\definecolor{oiBlue}{HTML}{0072B2}
\definecolor{oiGreen}{HTML}{009E73}
\definecolor{oiSlate}{HTML}{334155}
\begin{document}
\begin{tikzpicture}[x=1.25cm, y=1.35cm, >=Latex, font=\normalsize]
\draw[-{Latex[length=2.3mm]}, line width=0.95pt, color=oiSlate] (0,0) -- (6.6,0) node[right=2pt] {Step $t$};
\draw[-{Latex[length=2.3mm]}, line width=0.95pt, color=oiSlate] (0,0) -- (0,2.25) node[above=2pt] {$D_{\mathrm{tr}}$};

\draw[dashed, color=oiSlate!55, line width=0.8pt] (0,1.65) -- (6.0,1.65);
\draw[dashed, color=oiSlate!55, line width=0.8pt] (0,0.825) -- (5.7,0.825);

\draw[line width=1.6pt, color=oiGreen] (0,1.65) -- (2.85,0) -- (5.7,0.825);
\filldraw[oiBlue] (0,1.65) circle (2.2pt);
\filldraw[oiBlue] (2.85,0) circle (2.2pt);
\filldraw[oiBlue] (5.7,0.825) circle (2.2pt);

\foreach \x/\s in {0/0, 2.85/1, 5.7/2} {
  \draw[line width=0.8pt] (\x, 0) -- (\x, -0.09) node[below=2pt] {\s};
}
\node[anchor=east] at (-0.12, 1.65) {$D_0$};
\node[anchor=east] at (-0.12, 0.825) {$D_0/2$};

\node[draw=oiGreen!70!black, fill=oiGreen!6, rounded corners=2pt, line width=0.75pt, inner sep=4pt, anchor=west, align=left, font=\small]
at (3.35, 1.25) {$\Lambda_1 = \mathcal{N}$ (full depolarization)\\$\Lambda_2 = \tfrac{1}{2}\mathcal{N} + \tfrac{1}{2}\mathrm{id}$ (revival)};
\end{tikzpicture}
\end{document}
"""

    fig3_tex = r"""\documentclass[border=6pt]{standalone}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usetikzlibrary{arrows.meta}
\definecolor{oiBlue}{HTML}{0072B2}
\definecolor{oiGreen}{HTML}{009E73}
\definecolor{oiVerm}{HTML}{D55E00}
\definecolor{oiSlate}{HTML}{334155}
\begin{document}
\begin{tikzpicture}[scale=1.45, >=Latex, font=\normalsize]
\draw[color=oiSlate!70, line width=0.9pt] (0,0) circle (1.42);
\draw[color=oiSlate!45, dashed, line width=0.75pt, domain=0:180, samples=48] plot ({1.42*cos(\x)}, {0.40*sin(\x)});
\draw[color=oiSlate!60, line width=0.75pt, domain=180:360, samples=48] plot ({1.42*cos(\x)}, {0.40*sin(\x)});

\draw[-{Latex[length=2.2mm]}, color=oiSlate, line width=0.85pt] (-1.75,0) -- (1.88,0) node[right=2pt] {$r_x$};
\draw[-{Latex[length=2.2mm]}, color=oiSlate, line width=0.85pt] (0,-1.68) -- (0,1.82) node[above=2pt] {$r_z$};
\draw[-{Latex[length=2.2mm]}, color=oiSlate!85, line width=0.85pt] (-0.98,-0.74) -- (1.05,0.82) node[above right=1pt] {$r_y$};

\filldraw[oiGreen] (0,1.42) circle (2.2pt) node[above left=2pt] {$\rho_z^+$};
\filldraw[oiGreen] (0,-1.42) circle (2.2pt) node[below left=2pt] {$\rho_z^-$};
\filldraw[oiGreen] (1.42,0) circle (2.2pt) node[below right=2pt] {$\rho_x^+$};
\filldraw[oiGreen] (0.72,0.56) circle (2.2pt) node[above left=2pt] {$\rho_y^+$};
\filldraw[oiVerm] (-0.52,0.26) circle (2.4pt) node[above left=2pt, text=oiVerm] {Unseen $\rho$};
\end{tikzpicture}
\end{document}
"""

    for name, code in [("fig1", fig1_tex), ("fig2", fig2_tex), ("fig3", fig3_tex)]:
        d = FIG_STUDIO / name
        d.mkdir(parents=True, exist_ok=True)
        tex_path = d / f"{name}.tex"
        tex_path.write_text(code, encoding="utf-8")
        res = compile_tikz(tex_path, d, stem=name, overleaf_pdf=OVERLEAF / f"{name}.pdf", dpi=600)
        print(f"[TikZ] {name}:", res["outputs"]["pdf"]["file"])


COMMON_HEADER = '''import pathlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, r"D:\\AI_WORK\\Fix_paper\\Q1_UPGRADE_202612\\_SHARED_Q1_STUDIO_V2")
from q1_figure_kit import OI, apply_style, export_figure, ortho_callout, place_top_legend, style_axes

DATA_DIR = pathlib.Path(r"D:\\AI_WORK\\Fix_paper\\Q1_UPGRADE_202612\\22_J22_Param_Amortized_CP_Maps\\experiments\\results")
OUT_DIR = pathlib.Path(__file__).resolve().parent
OVERLEAF_PDF = pathlib.Path(r"D:\\AI_WORK\\Fix_paper\\Q1_UPGRADE_202612\\22_J22_Param_Amortized_CP_Maps\\overleaf_package") / (OUT_DIR.name + ".pdf")
apply_style(preset="springer_snjnl")
'''


FIG_SCRIPTS = {
    "fig4": COMMON_HEADER + r'''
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
''',
    "fig5": COMMON_HEADER + r'''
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
''',
    "fig6": COMMON_HEADER + r'''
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
''',
    "fig7": COMMON_HEADER + r'''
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
''',
}


def build_contact_sheet() -> None:
    pngs = [FIG_STUDIO / f"fig{i}" / f"fig{i}.png" for i in range(1, 8)]
    imgs = [Image.open(p).convert("RGB") for p in pngs]
    tw, th = 760, 480
    cols = 3
    rows = (len(imgs) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
    draw = ImageDraw.Draw(canvas)
    for idx, im in enumerate(imgs):
        r, c = divmod(idx, cols)
        scale = min((tw - 30) / im.width, (th - 45) / im.height)
        nw, nh = int(im.width * scale), int(im.height * scale)
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        x0 = c * tw + (tw - nw) // 2
        y0 = r * th + 28 + (th - 35 - nh) // 2
        canvas.paste(resized, (x0, y0))
        draw.text((c * tw + 12, r * th + 8), f"fig{idx + 1}", fill=(20, 20, 20))
    canvas.save(FIG_STUDIO / "visual_v2_contact_sheet.png", quality=90)


def main() -> None:
    build_tikz_diagrams()
    for name, code in FIG_SCRIPTS.items():
        d = FIG_STUDIO / name
        d.mkdir(parents=True, exist_ok=True)
        sp = d / "script.py"
        sp.write_text(code, encoding="utf-8")
        subprocess.run([sys.executable, str(sp)], check=True)
        print(f"[Matplotlib] {name} built via script.py")
    build_contact_sheet()
    print("22_J22 V2 figure suite complete (7 figures).")


if __name__ == "__main__":
    main()
