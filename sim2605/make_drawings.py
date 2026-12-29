"""Engineering-style drawings (rysunki projektowe) for DEVICE_BUILD.md.

D1: optical-table layout, top view, dimensioned, with title block.
D2: gas-cell part drawing: front view + section A-A, dimensioned, hatched, title block.
D3: timing diagram (clean).
White background, black linework, thin dimension lines, dash-dot centerlines.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon, FancyArrowPatch
import numpy as np

BLACK = "#111111"; DIMC = "#444444"; BEAM = "#b02020"; FILL = "#f7f7f2"


def dim_h(ax, x1, x2, y, text, off=6, fs=7):
    """horizontal dimension line with extension lines and arrowheads"""
    ax.annotate("", xy=(x1, y), xytext=(x2, y),
                arrowprops=dict(arrowstyle="<|-|>", lw=0.7, color=DIMC,
                                mutation_scale=8, shrinkA=0, shrinkB=0))
    for x in (x1, x2):
        ax.plot([x, x], [y - off, y + off], lw=0.5, color=DIMC)
    ax.text((x1 + x2) / 2, y + off * 0.6, text, ha="center", va="bottom", fontsize=fs, color=DIMC)


def dim_v(ax, y1, y2, x, text, off=6, fs=7):
    ax.annotate("", xy=(x, y1), xytext=(x, y2),
                arrowprops=dict(arrowstyle="<|-|>", lw=0.7, color=DIMC,
                                mutation_scale=8, shrinkA=0, shrinkB=0))
    for y in (y1, y2):
        ax.plot([x - off, x + off], [y, y], lw=0.5, color=DIMC)
    ax.text(x - off * 0.6, (y1 + y2) / 2, text, ha="right", va="center",
            fontsize=fs, color=DIMC, rotation=90)


def centerline(ax, x1, y1, x2, y2):
    ax.plot([x1, x2], [y1, y2], lw=0.6, color=DIMC, dashes=(8, 3, 1.5, 3))


def title_block(ax, x, y, w, h, rows):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=BLACK, lw=1.2))
    n = len(rows)
    for i in range(1, n):
        ax.plot([x, x + w], [y + h * i / n, y + h * i / n], lw=0.6, color=BLACK)
    ax.plot([x + w * 0.62, x + w * 0.62], [y, y + h], lw=0.6, color=BLACK)
    for i, (k, v) in enumerate(rows):
        yy = y + h * (n - i - 0.5) / n
        ax.text(x + 2, yy, k, fontsize=5.5, va="center", color=DIMC)
        ax.text(x + w * 0.62 + 2, yy, v, fontsize=6.5, va="center", color=BLACK)


def part(ax, x, y, w, h, label, sub="", fc=FILL):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=BLACK, lw=1.1))
    ax.text(x + w / 2, y + h / 2 + (3 if sub else 0), label, ha="center", va="center", fontsize=7.5)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 4, sub, ha="center", va="center", fontsize=6, color=DIMC)


# ================= D1: optical table layout (top view), scale 1:10 =================
fig, ax = plt.subplots(figsize=(13.5, 8.2))
ax.set_aspect("equal"); ax.axis("off")
# table 1200 x 600 mm
TX, TY, TW, TH = 40, 90, 1200, 600
ax.add_patch(Rectangle((TX, TY), TW, TH, fc="white", ec=BLACK, lw=1.6))
ax.text(TX + TW / 2, TY + TH + 14, "OPTICAL TABLE 1200 × 600 mm — TOP VIEW — SCALE 1:10",
        ha="center", fontsize=10, weight="bold")
# border ticks every 100 mm
for x in range(0, 1201, 100):
    ax.plot([TX + x, TX + x], [TY, TY + 6], lw=0.5, color=DIMC)
    ax.text(TX + x, TY - 12, str(x), ha="center", fontsize=5.5, color=DIMC)
for y in range(0, 601, 100):
    ax.plot([TX, TX + 6], [TY + y, TY + y], lw=0.5, color=DIMC)
    ax.text(TX - 12, TY + y, str(y), ha="right", va="center", fontsize=5.5, color=DIMC)

cy = TY + 330  # beam axis height
# components along beam (x in mm from table origin)
parts = [
    (60, "LASER", "Ti:sapph/Yb/fiber\n1 THz BW, 1 kHz–1 MHz", 150, 90),
    (260, "AREA CTRL", "2π ± 0.01 rad\nδI/I ≤ 1%", 110, 70),
    (420, "BEAM SHAPER", "top-hat\nw0 = 100 µm", 110, 70),
    (580, "MIRRORS M1–M2", "steering", 70, 50),
    (700, "LENS f = 500 mm", "focus into cell", 60, 60),
    (820, "GAS CELL", "L = 100 mm\nP = 1–10 torr\nCaF2 Brewster win.", 140, 110),
]
for x, lab, sub, w, h in parts:
    part(ax, TX + x, cy - h / 2, w, h, lab, sub)
# beam axis
centerline(ax, TX + 30, cy, TX + 1010, cy)
for x1, x2 in [(210, 260), (370, 420), (530, 580), (650, 700), (760, 820)]:
    ax.add_patch(FancyArrowPatch((TX + x1, cy), (TX + x2, cy), arrowstyle="-|>",
                                 mutation_scale=12, lw=1.4, color=BEAM))
# beam in cell: focus
ax.add_patch(FancyArrowPatch((TX + 760, cy), (TX + 890, cy), arrowstyle="-|>", mutation_scale=12, lw=1.4, color=BEAM))
ax.plot([TX + 890, TX + 890], [cy - 12, cy + 12], lw=1.0, color=BEAM)
ax.text(TX + 890, cy + 20, "beam waist w0 = 100 µm", fontsize=6.5, ha="center", color=BEAM)
# separation beam from above (perpendicular, drawn as second axis)
cx_sep = TX + 890
ax.add_patch(FancyArrowPatch((cx_sep, TY + 520), (cx_sep, cy + 60), arrowstyle="-|>",
                             mutation_scale=12, lw=1.4, color=BEAM))
part(ax, cx_sep - 60, TY + 520 - 30, 120, 60, "SEP. LASER", "broadband < gap\ndelay 1–10 ns")
# ion extraction to collector
ax.add_patch(FancyArrowPatch((cx_sep, cy - 60), (cx_sep, TY + 150), arrowstyle="-|>",
                             mutation_scale=12, lw=1.0, color="#206020"))
part(ax, cx_sep - 70, TY + 90, 140, 60, "COLLECTOR A", "I>0 product (xp ≈ 99%)", fc="#e2f0e2")
part(ax, cx_sep - 70, TY + 20, 140, 55, "COLLECTOR B / pump", "I=0 tails → turbopump", fc="#eeeeee")
ax.add_patch(FancyArrowPatch((cx_sep + 70, TY + 47), (cx_sep + 200, TY + 47), arrowstyle="-|>",
                             mutation_scale=10, lw=0.9, color=DIMC))
ax.text(cx_sep + 205, TY + 47, "to turbopump, base < 1e-6 torr", fontsize=6, va="center", color=DIMC)
# gas feed
ax.add_patch(FancyArrowPatch((TX + 60, TY + 120), (TX + 820, cy - 55), arrowstyle="-|>",
                             mutation_scale=10, lw=0.9, color="#206020"))
ax.text(TX + 380, TY + 100, "feed gas 1–10 torr (vaporizer + MFC)", fontsize=6.5, color="#206020")
# diagnostics
part(ax, TX + 300, TY + 460, 220, 60, "DIAGNOSTICS", "Pm(I>0) fluor. ~0.5 | Pm(I=0) resid. ~1e-4 | area meter")
ax.plot([TX + 410, TX + 890], [TY + 460, cy + 55], lw=0.5, color=DIMC, dashes=(2, 2))
# dimensions
dim_h(ax, TX + 60, TX + 820, TY - 40, "760 mm (laser → cell entrance)")
dim_h(ax, TX + 820, TX + 960, TY - 40, "cell 100 mm + 40 mm")
dim_h(ax, TX, TX + TW, TY + TH + 40, "1200 mm")
dim_v(ax, TY, TY + TH, TX + TW + 40, "600 mm")
dim_v(ax, cy - 55, cy + 55, TX + 820 - 15, "cell Ø110 mm", off=5)
dim_h(ax, TX + 700, TX + 890, cy + 75, "f = 500 mm → waist at cell center", off=5)
# title block
title_block(ax, TX + TW - 330, TY - 150, 330, 100, [
    ("TITLE", "ISOTOPE SEPARATOR — OPTICAL LAYOUT (W1, single 2π pulse)"),
    ("DWG NO", "SIM2605-D1   SCALE 1:10   SHEET 1/1"),
    ("DATE", "2026-12-29   UNITS: mm"),
    ("LICENSE", "CC BY-SA 4.0   sim2605/DEVICE_BUILD.md"),
])
ax.set_xlim(TX - 60, TX + TW + 90); ax.set_ylim(TY - 190, TY + TH + 70)
fig.tight_layout(); fig.savefig("figs/device_schematic.png", dpi=150)
plt.close(fig)

# ================= D2: gas cell part drawing =================
fig, ax = plt.subplots(figsize=(12.5, 7.5))
ax.set_aspect("equal"); ax.axis("off")
ax.text(60, 780, "GAS CELL — PART DRAWING — FRONT VIEW + SECTION A-A — SCALE 1:2",
        fontsize=10, weight="bold")

# ---- front view (left) ----
fx, fy = 80, 420   # cell body lower-left
FL, FH = 100, 40   # body 100 x 40 (i.e. Ø40)
ax.add_patch(Rectangle((fx, fy), FL, FH, fc=FILL, ec=BLACK, lw=1.4))
# flanges
for x in [fx - 10, fx + FL]:
    ax.add_patch(Rectangle((x, fy - 5), 10, FH + 10, fc=FILL, ec=BLACK, lw=1.2))
# windows at Brewster angle at both ends
for x, sgn in [(fx - 10, -1), (fx + FL + 10, +1)]:
    ang = np.deg2rad(56)
    dx, dy = 5 / np.tan(ang), 5
    ax.add_patch(Rectangle((x - 2.5 * sgn, fy - 8), 5, FH + 16, fc="#dce9f7", ec=BLACK, lw=1.0))
ax.text(fx - 40, fy - 30, "window CaF2 t = 5 mm\nBrewster 56° @800 nm", fontsize=6, ha="left")
# ports
ax.add_patch(Rectangle((fx + 40, fy + FH), 20, 12, fc=FILL, ec=BLACK, lw=1.0))   # gas inlet top
ax.add_patch(Rectangle((fx + 40, fy - 12), 20, 12, fc=FILL, ec=BLACK, lw=1.0))   # pump port bottom
ax.text(fx + 50, fy + FH + 18, "G 1/4 in feed", fontsize=6, ha="center")
ax.text(fx + 50, fy - 22, "pump port KF25", fontsize=6, ha="center")
# beam axis through center
cyy = fy + FH / 2
centerline(ax, fx - 60, cyy, fx + FL + 60, cyy)
ax.add_patch(FancyArrowPatch((fx - 55, cyy), (fx + FL + 55, cyy), arrowstyle="-|>",
                             mutation_scale=11, lw=1.2, color=BEAM))
ax.text(fx + FL / 2, cyy + 6, "optical axis", fontsize=6, ha="center", color=BEAM)
# dimensions front view
dim_h(ax, fx - 10, fx + FL + 10, fy + FH + 40, "120 mm (incl. flanges)")
dim_h(ax, fx, fx + FL, fy - 40, "100 mm (interaction length L)")
dim_v(ax, fy, fy + FH, fx - 40, "Ø40 mm body", off=5)
ax.text(fx + FL / 2, fy - 70, "FRONT VIEW", ha="center", fontsize=8, weight="bold")

# ---- section A-A (right) ----
sx = 420
ax.add_patch(Rectangle((sx, fy), FL, FH, fc="white", ec=BLACK, lw=1.4))
# hatch walls (top/bottom walls thickness 5)
ax.add_patch(Rectangle((sx, fy + FH - 5), FL, 5, fc="#dddddd", ec=BLACK, lw=0.8, hatch="////"))
ax.add_patch(Rectangle((sx, fy), FL, 5, fc="#dddddd", ec=BLACK, lw=0.8, hatch="////"))
# inner bore
ax.add_patch(Rectangle((sx, fy + 5), FL, FH - 10, fc="white", ec=BLACK, lw=0.8))
# windows in section
ax.add_patch(Rectangle((sx - 2.5, fy - 8), 5, FH + 16, fc="#dce9f7", ec=BLACK, lw=0.9))
ax.add_patch(Rectangle((sx + FL - 2.5, fy - 8), 5, FH + 16, fc="#dce9f7", ec=BLACK, lw=0.9))
# beam waist at center
ax.plot([sx + FL / 2, sx + FL / 2], [cyy - 3, cyy + 3], lw=1.2, color=BEAM)
centerline(ax, sx - 50, cyy, sx + FL + 50, cyy)
ax.add_patch(FancyArrowPatch((sx - 45, cyy), (sx + FL + 45, cyy), arrowstyle="-|>",
                             mutation_scale=11, lw=1.2, color=BEAM))
ax.text(sx + FL / 2, cyy - 14, "w0 = 100 µm", fontsize=6, ha="center", color=BEAM)
# section label
ax.text(sx + FL / 2, fy - 70, "SECTION A-A", ha="center", fontsize=8, weight="bold")
ax.plot([sx - 20, sx + FL + 20], [fy + FH + 8, fy + FH + 8], lw=0.7, color=BLACK)
ax.text(sx - 25, fy + FH + 10, "A", fontsize=8, weight="bold")
ax.text(sx + FL + 25, fy + FH + 10, "A", fontsize=8, weight="bold")
# dims section
dim_v(ax, fy + 5, fy + FH - 5, sx - 25, "clear aperture Ø30 mm", off=5)
dim_h(ax, sx, sx + FL, fy - 40, "L = 100 mm")
dim_v(ax, fy, fy + FH, sx + FL + 40, "Ø40 mm", off=6)
# notes
ax.text(80, 250, "NOTES:\n"
        "1. Material: stainless steel 316L, electropolished.\n"
        "2. Windows: CaF2, t = 5 mm, Brewster angle 56° @ 800 nm, AR-coated opposite face.\n"
        "3. Operating pressure 1–10 torr; base pressure < 1e-6 torr (turbopump on KF25 port).\n"
        "4. Interaction volume V = π w0² L = π (0.1 mm)² (100 mm) ≈ 3.1e-3 mm³... = 3.1e-9 m³.\n"
        "5. All dimensions in mm; tolerances per ISO 2768-m unless noted.",
        fontsize=7, va="top")
title_block(ax, 700, 120, 340, 110, [
    ("TITLE", "GAS CELL — PART DRAWING (W1 separator)"),
    ("DWG NO", "SIM2605-D2   SCALE 1:2   SHEET 1/1"),
    ("DATE / UNITS", "2026-12-29   mm"),
    ("MATERIAL", "316L stainless / CaF2 windows"),
    ("LICENSE", "CC BY-SA 4.0   sim2605/DEVICE_BUILD.md"),
])
ax.set_xlim(0, 1080); ax.set_ylim(80, 820)
fig.tight_layout(); fig.savefig("figs/device_cell.png", dpi=150)
plt.close(fig)

# ================= D3: timing diagram =================
fig, ax = plt.subplots(figsize=(11, 3.2))
ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 30)
ax.text(2, 27, "TIMING — single-pass cycle (DWG SIM2605-D3)", fontsize=9, weight="bold")
# excitation pulse
ax.add_patch(Rectangle((5, 16), 2, 6, fc="#f8d7da", ec=BLACK, lw=1.0))
ax.text(6, 23.5, "2π excitation pulse, t_p = 2π/Ω = 1–20 ps", fontsize=7.5)
# separation pulse
ax.add_patch(Rectangle((30, 16), 2, 6, fc="#f8d7da", ec=BLACK, lw=1.0))
ax.text(31, 23.5, "separation pulse (broadband, < gap)", fontsize=7.5)
# delay dimension
dim_h(ax, 7, 30, 12, "delay 1–10 ns", off=3, fs=7)
# collectors
ax.add_patch(Rectangle((60, 16), 3, 6, fc="#e2f0e2", ec=BLACK, lw=1.0))
ax.text(63.5, 19, "ions (m, I>0) → COLLECTOR A, xp ≈ 99%", fontsize=7.5, va="center")
ax.add_patch(Rectangle((60, 6), 3, 5, fc="#eeeeee", ec=BLACK, lw=1.0))
ax.text(63.5, 8.5, "neutrals (g, I=0, Pm=0 exact) → pumped away", fontsize=7.5, va="center")
ax.text(6, 4, "NO dark interval — cycle = 2 pulses, ps–ns total (the patented scheme needs a 1–100 ns dark interval)",
        fontsize=7.5, color="#b02020")
fig.tight_layout(); fig.savefig("figs/device_timing.png", dpi=150)
print("drawings written: device_schematic.png device_cell.png device_timing.png")
