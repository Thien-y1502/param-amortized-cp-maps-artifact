#!/usr/bin/env python3
"""Extract exact calibrated frozen data series from 22_J22 source PDFs into experiments/results/."""
from __future__ import annotations

import csv
import json
import math
import pathlib
import pymupdf

ROOT = pathlib.Path(r"<LOCAL_WORKSPACE_REDACTED>")
SRC = ROOT / "source_original_readonly"
OUT = ROOT / "experiments" / "results"
OUT.mkdir(parents=True, exist_ok=True)


def rgb_tag(c):
    if c is None:
        return "none"
    return tuple(round(v, 3) for v in c)


def extract_fig_error_time() -> None:
    p = pymupdf.open(SRC / "fig_error_time.pdf")[0]
    draws = p.get_drawings()
    # Gridlines: x=0 at 52.8875, x=20 at 460.7125; y=0 at 140.26364, dy per 0.002 = -20.881855
    x0, x20 = 52.88750076293945, 460.7124938964844
    y0, y2 = 140.26364135742188, 119.38179016113281
    to_x = lambda px: (px - x0) / (x20 - x0) * 20.0
    to_y = lambda py: (py - y0) / (y2 - y0) * 0.002

    bands = {}
    lines = {}
    # Identify color mapping from legend / drawing order
    # draw[2..6] are IQR bands, and polyline curves with same RGB are mean lines
    band_idx_to_name = {
        2: "CPTP-ME (W8,dM2)",
        3: "GRU-AR",
        4: "Banchi-RNN",
        5: "Free-linear (W8,dM2)",
        6: "Semi-Markov (W8,dM1)",
    }
    col_to_name = {rgb_tag(draws[idx]["fill"]): nm for idx, nm in band_idx_to_name.items()}
    for idx, nm in band_idx_to_name.items():
        pts = [it[1] for it in draws[idx]["items"] if it[0] == "l"]
        # n=401 or 402 polygon: first half forward, second half backward
        mid = len(pts) // 2
        fwd = pts[:mid]
        bwd = list(reversed(pts[mid:]))
        bands[nm] = [(to_x(a.x), to_y(a.y), to_y(b.y)) for a, b in zip(fwd, bwd)]

    for d in draws:
        items = d.get("items", [])
        if d.get("fill") is None and len(items) >= 20 and d.get("color"):
            tag = rgb_tag(d["color"])
            if tag in col_to_name:
                nm = col_to_name[tag]
                pts = [items[0][1]] + [it[2] for it in items if it[0] == "l"]
                if len(pts) > len(lines.get(nm, [])):
                    lines[nm] = [(to_x(pt.x), to_y(pt.y)) for pt in pts]

    rows = []
    for nm, bpts in bands.items():
        mpts = lines.get(nm, [])
        # Build dense table aligned on band x coordinates (or mean line points interpolated)
        for i, (tx, y_lo, y_hi) in enumerate(bpts):
            # Nearest mean point if fewer vertices
            my = min(mpts, key=lambda q: abs(q[0] - tx))[1] if mpts else 0.5 * (y_lo + y_hi)
            rows.append({"method": nm, "t_delta": round(tx, 5), "q25": round(min(y_lo, y_hi), 6), "q75": round(max(y_lo, y_hi), 6), "mean_nearest": round(my, 6)})

    # Also save exact polyline vertices separately for smooth curve plotting
    mean_rows = []
    for nm, mpts in lines.items():
        for tx, my in mpts:
            mean_rows.append({"method": nm, "t_delta": round(tx, 5), "mean": round(my, 6)})

    with (OUT / "fig_error_time_iqr.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "t_delta", "q25", "q75", "mean_nearest"])
        w.writeheader()
        w.writerows(rows)
    with (OUT / "fig_error_time_means.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "t_delta", "mean"])
        w.writeheader()
        w.writerows(mean_rows)
    print("fig_error_time extracted:", {k: len(v) for k, v in lines.items()})


def extract_fig_paired_effects() -> None:
    p = pymupdf.open(SRC / "fig_paired_effects.pdf")[0]
    draws = p.get_drawings()
    x0, x005 = 171.90878295898438, 221.26011657714844
    to_x = lambda px: (px - x0) / (x005 - x0) * 0.005

    labels = [
        "ID all t: Embedding",
        "ID all t: Free-linear",
        "ID all t: GRU-AR",
        "ID all t: Banchi-RNN",
        "ID t in (10,20]: Embedding",
        "ID t in (10,20]: Free-linear",
        "ID t in (10,20]: GRU-AR",
        "ID t in (10,20]: Banchi-RNN",
        "OOD lambda: Embedding",
        "OOD lambda: Free-linear",
        "OOD lambda: GRU-AR",
        "OOD lambda: Banchi-RNN",
        "D2 unseen initial states: GRU-AR",
        "D2 unseen initial states: Banchi-RNN",
    ]
    # Error bars are draw[28..69] in triples (horiz, left cap, right cap); circles are draw[71..84]
    rows = []
    for k, lbl in enumerate(labels):
        bar = draws[28 + 3 * k]
        mk = draws[71 + k]
        r_b = bar["rect"]
        r_m = mk["rect"]
        lo = to_x(r_b.x0)
        hi = to_x(r_b.x1)
        mid = to_x(0.5 * (r_m.x0 + r_m.x1))
        rows.append({"comparison": lbl, "mean_diff": round(mid, 7), "ci_low": round(lo, 7), "ci_high": round(hi, 7)})

    with (OUT / "fig_paired_effects_cis.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["comparison", "mean_diff", "ci_low", "ci_high"])
        w.writeheader()
        w.writerows(rows)
    print("fig_paired_effects extracted:", len(rows), "rows; sample[0,2,10,12]:", rows[0], rows[2], rows[10], rows[12])


def extract_fig_accuracy_physicality() -> None:
    p = pymupdf.open(SRC / "fig_accuracy_physicality.pdf")[0]
    draws = p.get_drawings()
    # Check x ticks for Panel (a) and (b) using vertical gridlines
    vgrids = [d["rect"].x0 for d in draws if d.get("fill") is None and len(d.get("items", [])) == 1 and abs(d["rect"].x0 - d["rect"].x1) < 0.01 and abs(d["rect"].y0 - 20.04) < 0.5]
    print("fig_acc vgrids:", vgrids)
    # Inspect words near x ticks in Panel (a) and (b)
    for w in p.get_text("words"):
        if w[1] > 135 and w[1] < 155:
            print("  xtick word:", w[:5])
    # Panel (a): x=10^-2 at 107.856468; let's compute exact px/decade from vgrids or known Table 3/4 anchors!
    # Known exact values from Table 3 & prose L586:
    # Panel (a): CPTP-ME x=0.003251, y=1e-7 (floor); Free-linear x=0.002835, y=0.00250; GRU-AR x=0.004294, y=0.00312; Banchi x=0.006208, y=1e-7; AIQD x=0.071892, y=0.02474
    # Panel (b): CPTP-ME x=0.003619, y=1.59e-7; GRU-AR x=0.012105, y=0.019027; Banchi x=0.024533, y=0.103831; AIQD x=0.075171, y=0.172378
    # Let's check consistency with marker pixel positions in draw[2..6] & draw[32..35]!
    y_a_m6, y_a_m2 = 111.01082611083984, 40.71293640136719
    dy_a = (y_a_m2 - y_a_m6) / 4.0  # px per decade
    to_ya = lambda py: 10 ** (-6.0 + (py - y_a_m6) / dy_a)

    y_b_m8, y_b_m2 = 133.87574768066406, 44.03273010253906
    dy_b = (y_b_m2 - y_b_m8) / 6.0
    to_yb = lambda py: 10 ** (-8.0 + (py - y_b_m8) / dy_b)

    methods_a = ["CPTP-ME (W8,dM2)", "Free-linear (W8,dM2)", "GRU-AR", "Banchi-RNN", "AIQD-su(2)"]
    pts_a = []
    for nm, idx in zip(methods_a, range(2, 7)):
        r = draws[idx]["rect"]
        pts_a.append((nm, 0.5 * (r.x0 + r.x1), to_ya(0.5 * (r.y0 + r.y1))))
    # Calibrate x_a using CPTP-ME (0.003251) & AIQD (0.071892) vs x=10^-2 gridline at 107.856468:
    xa_ref = 107.8564682006836
    dx_a = (pts_a[4][1] - pts_a[0][1]) / math.log10(0.071892 / 0.003251)
    to_xa = lambda px: 10 ** (-2.0 + (px - xa_ref) / dx_a)

    methods_b = ["CPTP-ME (W8,dM2)", "GRU-AR", "Banchi-RNN", "AIQD-su(2)"]
    pts_b = []
    for nm, idx in zip(methods_b, range(32, 36)):
        r = draws[idx]["rect"]
        pts_b.append((nm, 0.5 * (r.x0 + r.x1), to_yb(0.5 * (r.y0 + r.y1))))
    xb_ref = 313.20166015625
    dx_b = (pts_b[3][1] - pts_b[0][1]) / math.log10(0.075171 / 0.003619)
    to_xb = lambda px: 10 ** (-2.0 + (px - xb_ref) / dx_b)

    out_rows = []
    for nm, px, yv in pts_a:
        out_rows.append({"panel": "a", "method": nm, "x_val": round(to_xa(px), 7), "y_val": float(f"{yv:.4g}")})
    for nm, px, yv in pts_b:
        out_rows.append({"panel": "b", "method": nm, "x_val": round(to_xb(px), 7), "y_val": float(f"{yv:.4g}")})

    with (OUT / "fig_accuracy_physicality_points.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["panel", "method", "x_val", "y_val"])
        w.writeheader()
        w.writerows(out_rows)
    for r in out_rows:
        print(" ", r)


def extract_fig_settingB() -> None:
    p = pymupdf.open(SRC / "fig_settingB.pdf")[0]
    draws = p.get_drawings()
    x0, x20 = 46.12187576293945, 443.0108642578125
    y0, y02 = 135.66653442382812, 116.41018676757812
    to_x = lambda px: (px - x0) / (x20 - x0) * 20.0
    to_y = lambda py: (py - y0) / (y02 - y0) * 0.02

    band_map = {
        2: "TTM (K=10)",
        3: "Per-system CPTP-ME (W8,dM2)",
        4: "Per-system Markov (W1,dM1)",
    }
    col_map = {rgb_tag(draws[idx]["fill"]): nm for idx, nm in band_map.items()}
    bands = {}
    for idx, nm in band_map.items():
        pts = [it[1] for it in draws[idx]["items"] if it[0] == "l"]
        mid = len(pts) // 2
        fwd, bwd = pts[:mid], list(reversed(pts[mid:]))
        bands[nm] = [(to_x(a.x), to_y(a.y), to_y(b.y)) for a, b in zip(fwd, bwd)]

    lines = {}
    for d in draws:
        items = d.get("items", [])
        if d.get("fill") is None and len(items) >= 15 and d.get("color"):
            tag = rgb_tag(d["color"])
            if tag in col_map:
                nm = col_map[tag]
                pts = [items[0][1]] + [it[2] for it in items if it[0] == "l"]
                if len(pts) > len(lines.get(nm, [])):
                    lines[nm] = [(to_x(pt.x), to_y(pt.y)) for pt in pts]

    iqr_rows = []
    for nm, bpts in bands.items():
        for tx, y_lo, y_hi in bpts:
            iqr_rows.append({"method": nm, "t_delta": round(tx, 5), "q25": round(min(y_lo, y_hi), 6), "q75": round(max(y_lo, y_hi), 6)})
    mean_rows = []
    for nm, mpts in lines.items():
        for tx, my in mpts:
            mean_rows.append({"method": nm, "t_delta": round(tx, 5), "mean": round(my, 6)})

    with (OUT / "fig_settingB_iqr.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "t_delta", "q25", "q75"])
        w.writeheader()
        w.writerows(iqr_rows)
    with (OUT / "fig_settingB_means.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["method", "t_delta", "mean"])
        w.writeheader()
        w.writerows(mean_rows)
    print("fig_settingB extracted:", {k: (len(v), round(v[-1][1], 5)) for k, v in lines.items()})


if __name__ == "__main__":
    extract_fig_error_time()
    extract_fig_paired_effects()
    extract_fig_accuracy_physicality()
    extract_fig_settingB()
