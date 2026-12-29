"""Engineering drawings (rysunki projektowe) for w1/DEVICE_BUILD.md.

D1: optical-table layout, top view, dimensioned, title block.
D2: gas-cell part drawing: front view + section A-A.
D3: timing diagram.
Text is auto-wrapped/shrunk to fit its box (no overflow).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
import numpy as np
import textwrap

BLACK = "#111111"; DIMC = "#444444"; BEAM = "#b02020"; FILL = "#f7f7f2"
LICENSE_TXT = "CC BY 4.0 — w1/DEVICE_BUILD.md"


def upi(ax, figw):
    """data units per inch"""
    x0, x1 = ax.get_xlim()
    return (x1 - x0) / (figw * 0.96)


def text_w(s, fs, u):
    return len(s) * 0.52 * fs / 72.0 * u


def fit_lines(s, fs, w, u, max_lines=4):
    """wrap string s so each line fits width w (data units) at fontsize fs"""
    out = []
    for part in s.split("\n"):
        chars = max(8, int(w / (0.52 * fs / 72.0 * u)))
        out += textwrap.wrap(part, chars) or [""]
    return out[:max_lines]


def dim_h(ax, x1, x2, y, text, off=6, fs=7):
    ax.annotate("", xy=(x1, y), xytext=(x2, y),
                arrowprops=dict(arrowstyle="<|-|>", lw=0.7, color=DIMC, mutation_scale=8))
    for x in (x1, x2):
        ax.plot([x, x], [y - off, y + off], lw=0.5, color=DIMC)
    ax.text((x1 + x2) / 2, y + off * 0.7, text, ha="center", va="bottom", fontsize=fs, color=DIMC)


def dim_v(ax, y1, y2, x, text, off=6, fs=7):
    ax.annotate("", xy=(x, y1), xytext=(x, y2),
                arrowprops=dict(arrowstyle="<|-|>", lw=0.7, color=DIMC, mutation_scale=8))
    for y in (y1, y2):
        ax.plot([x - off, x + off], [y, y], lw=0.5, color=DIMC)
    ax.text(x - off * 0.7, (y1 + y2) / 2, text, ha="right", va="center", fontsize=fs,
            color=DIMC, rotation=90)


def centerline(ax, x1, y1, x2, y2):
    ax.plot([x1, x2], [y1, y2], lw=0.6, color=DIMC, dashes=(8, 3, 1.5, 3), zorder=0.5)


def title_block(ax, x, y, w, h, rows, u, fs=5.5):
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec=BLACK, lw=1.2))
    n = len(rows)
    for i in range(1, n):
        ax.plot([x, x + w], [y + h * i / n, y + h * i / n], lw=0.6, color=BLACK)
    ax.plot([x + w * 0.26, x + w * 0.26], [y, y + h], lw=0.6, color=BLACK)
    for i, (k, v) in enumerate(rows):
        yy = y + h * (n - i - 0.5) / n
        ax.text(x + 2, yy, k, fontsize=fs - 1, va="center", color=DIMC)
        ax.text(x + w * 0.26 + 2, yy, v, fontsize=fs, va="center", color=BLACK)


def part(ax, x, y, w, h, label, sub, u, fc=FILL, fs=7.0, up=0.0):
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=BLACK, lw=1.1, zorder=2))
    lines = fit_lines(label + ("\n" + sub if sub else ""), fs, w - 8, u, max_lines=5)
    n = len(lines)
    nlab = len(fit_lines(label, fs, w - 8, u))
    pitch = fs * 0.95 / 72.0 * u
    y0 = y + h / 2 + h * up + (n - 1) * pitch / 2
    for j, ln in enumerate(lines):
        ax.text(x + w / 2, y0 - j * pitch, ln, ha="center", va="center", fontsize=fs, zorder=3,
                color=BLACK if j < nlab else DIMC)


# ================= D1: optical table layout =================
fig, ax = plt.subplots(figsize=(13.5, 8.2))
ax.set_aspect("equal"); ax.axis("off")
TX, TY, TW, TH = 40, 90, 1200, 600
ax.add_patch(Rectangle((TX, TY), TW, TH, fc="white", ec=BLACK, lw=1.6))
ax.set_xlim(TX - 60, TX + TW + 90); ax.set_ylim(TY - 200, TY + TH + 70)
U = upi(ax, 13.5)
ax.text(TX + TW / 2, TY + TH + 16, "OPTICAL TABLE 1200 × 600 mm — TOP VIEW — SCALE 1:10",
        ha="center", fontsize=10, weight="bold")
for x in range(0, 1201, 200):
    ax.plot([TX + x, TX + x], [TY, TY + 6], lw=0.5, color=DIMC)
    ax.text(TX + x, TY - 14, str(x), ha="center", fontsize=5.5, color=DIMC)
for y in range(0, 601, 200):
    ax.plot([TX, TX + 6], [TY + y, TY + y], lw=0.5, color=DIMC)
    ax.text(TX - 14, TY + y, str(y), ha="right", va="center", fontsize=5.5, color=DIMC)

cy = TY + 330
centerline(ax, TX + 30, cy, TX + 1120, cy)
parts = [
    (60, "LASER", "Ti:sapph/Yb/fiber\n1 THz, 1 kHz–1 MHz", 160, 100),
    (270, "AREA CTRL", "2π ± 0.01 rad\nδI/I ≤ 1%", 130, 85),
    (450, "BEAM SHAPER", "top-hat\nw0 = 100 µm", 120, 80),
    (620, "MIRRORS M1–M2", "steering", 100, 70),
    (770, "LENS f=500", "focus into cell", 100, 75),
    (910, "GAS CELL", "L = 100 mm\n1–10 torr\nCaF2 win.", 200, 150),
]
for x, lab, sub, w, h in parts:
    part(ax, TX + x, cy - h / 2, w, h, lab, sub, U, up=(0.24 if lab == "GAS CELL" else 0.0))
for x1, x2 in [(220, 270), (400, 450), (570, 620), (720, 770), (870, 910)]:
    ax.add_patch(FancyArrowPatch((TX + x1, cy), (TX + x2, cy), arrowstyle="-|>",
                                 mutation_scale=12, lw=1.4, color=BEAM))
ax.add_patch(FancyArrowPatch((TX + 870, cy), (TX + 1010, cy), arrowstyle="-|>",
                             mutation_scale=12, lw=1.4, color=BEAM))
ax.plot([TX + 1010, TX + 1010], [cy - 14, cy + 14], lw=1.0, color=BEAM)
ax.text(TX + 1118, cy + 30, "beam waist\nw0 = 100 µm", fontsize=6, ha="left", color=BEAM)
# separation laser above
cx_sep = TX + 1010
part(ax, cx_sep - 80, TY + 500, 160, 80, "SEP. LASER", "broadband < gap\ndelay 1–10 ns", U, fc="#f8d7da")
ax.add_patch(FancyArrowPatch((cx_sep, TY + 500), (cx_sep, cy + 76), arrowstyle="-|>",
                             mutation_scale=12, lw=1.4, color=BEAM))
# collectors below
ax.add_patch(FancyArrowPatch((cx_sep, cy - 70), (cx_sep, TY + 170), arrowstyle="-|>",
                             mutation_scale=12, lw=1.0, color="#206020"))
part(ax, cx_sep - 80, TY + 100, 160, 65, "COLLECTOR A", "I>0 product, xp≈99%", U, fc="#e2f0e2")
part(ax, cx_sep - 80, TY + 25, 160, 65, "COLLECTOR B / PUMP", "I=0 tails → turbopump", U, fc="#eeeeee")
ax.add_patch(FancyArrowPatch((cx_sep + 80, TY + 57), (cx_sep + 190, TY + 57), arrowstyle="-|>",
                             mutation_scale=10, lw=0.9, color=DIMC))
ax.text(cx_sep + 195, TY + 57, "to turbopump, base < 1e-6 torr", fontsize=6, va="center", color=DIMC)
# gas feed
ax.add_patch(FancyArrowPatch((TX + 80, TY + 130), (TX + 910, cy - 80), arrowstyle="-|>",
                             mutation_scale=10, lw=0.9, color="#206020"))
ax.text(TX + 350, TY + 118, "feed gas 1–10 torr (vaporizer + MFC)", fontsize=6.5, color="#206020")
# diagnostics
part(ax, TX + 300, TY + 480, 280, 75, "DIAGNOSTICS", "Pm(I>0) fluor ~0.5 | resid ~1e-4 | area meter", U, fc="#e8e8f8")
ax.plot([TX + 440, TX + 1010], [TY + 480, cy + 80], lw=0.5, color=DIMC, dashes=(2, 2))
# dims
dim_h(ax, TX + 60, TX + 910, TY - 45, "850 mm (laser → cell entrance)")
dim_h(ax, TX + 910, TX + 1110, TY - 45, "cell 200 mm")
dim_h(ax, TX, TX + TW, TY + TH + 42, "1200 mm")
dim_v(ax, TY, TY + TH, TX + TW + 45, "600 mm")
dim_v(ax, cy - 75, cy + 75, TX + 890, "cell 200 mm", off=4)
dim_h(ax, TX + 770, TX + 1005, cy + 95, "f = 500 mm → waist at cell center", off=5)
title_block(ax, TX + TW - 340, TY - 185, 340, 105, [
    ("TITLE", "ISOTOPE SEPARATOR — OPTICAL LAYOUT (W1)"),
    ("DWG NO", "SIM2605-D1  SCALE 1:10  SHEET 1/1"),
    ("DATE", "2026-12-29  UNITS: mm"),
    ("LICENSE", LICENSE_TXT),
], U)
ax.text(TX, TY - 105, "Throughput @3 torr, 1 kHz, V_int = π w0² L ≈ 3.1e-9 m³: N ≈ 3e14 mol/pulse → ≈ 3e17 mol/s ≈ 15 g/day (UF6-class).\n"
        "Pulse energy ≈ 1.7 µJ @ 1 ps, 1 THz (d = 1 D) → mW-class average power.", fontsize=6, color="#333333", va="top")
fig.tight_layout(); fig.savefig("figs/device_schematic.png", dpi=150)
plt.close(fig)

# ================= D2: gas cell part drawing =================
fig, ax = plt.subplots(figsize=(12.5, 7.5))
ax.set_aspect("equal"); ax.axis("off")
ax.set_xlim(0, 1080); ax.set_ylim(60, 830)
U = upi(ax, 12.5)
ax.text(60, 800, "GAS CELL — PART DRAWING — FRONT VIEW + SECTION A-A — SCALE 1:2",
        fontsize=10, weight="bold")
fx, fy = 120, 480
FL, FH = 100, 40
ax.add_patch(Rectangle((fx, fy), FL, FH, fc=FILL, ec=BLACK, lw=1.4))
for x in [fx - 10, fx + FL]:
    ax.add_patch(Rectangle((x, fy - 5), 10, FH + 10, fc=FILL, ec=BLACK, lw=1.2))
for x in [fx - 10, fx + FL + 10]:
    ax.add_patch(Rectangle((x - 2.5, fy - 8), 5, FH + 16, fc="#dce9f7", ec=BLACK, lw=1.0))
ax.add_patch(Rectangle((fx + 40, fy + FH), 20, 12, fc=FILL, ec=BLACK, lw=1.0))
ax.add_patch(Rectangle((fx + 40, fy - 12), 20, 12, fc=FILL, ec=BLACK, lw=1.0))
ax.text(fx + 50, fy + FH + 20, "G 1/4 in feed", fontsize=6, ha="center")
ax.text(fx + 50, fy - 24, "pump port KF25", fontsize=6, ha="center")
cyy = fy + FH / 2
centerline(ax, fx - 70, cyy, fx + FL + 70, cyy)
ax.add_patch(FancyArrowPatch((fx - 60, cyy), (fx + FL + 60, cyy), arrowstyle="-|>",
                             mutation_scale=11, lw=1.2, color=BEAM))
ax.text(fx + FL / 2, cyy + 8, "optical axis", fontsize=6, ha="center", color=BEAM)
# leader for window note (away from dims)
ax.annotate("window CaF2, t = 5 mm,\nBrewster 56° @ 800 nm", xy=(fx - 10, fy + FH / 2),
            xytext=(fx - 115, fy + FH + 75), fontsize=6,
            arrowprops=dict(arrowstyle="->", lw=0.6, color=DIMC))
dim_h(ax, fx - 10, fx + FL + 10, fy + FH + 45, "120 mm (incl. flanges)")
dim_h(ax, fx, fx + FL, fy - 55, "100 mm (interaction length L)")
dim_v(ax, fy, fy + FH, fx - 45, "Ø40 mm body", off=5)
ax.text(fx + FL / 2, fy - 85, "FRONT VIEW", ha="center", fontsize=8, weight="bold")

sx = 520
ax.add_patch(Rectangle((sx, fy), FL, FH, fc="white", ec=BLACK, lw=1.4))
ax.add_patch(Rectangle((sx, fy + FH - 5), FL, 5, fc="#dddddd", ec=BLACK, lw=0.8, hatch="////"))
ax.add_patch(Rectangle((sx, fy), FL, 5, fc="#dddddd", ec=BLACK, lw=0.8, hatch="////"))
ax.add_patch(Rectangle((sx, fy + 5), FL, FH - 10, fc="white", ec=BLACK, lw=0.8))
ax.add_patch(Rectangle((sx - 2.5, fy - 8), 5, FH + 16, fc="#dce9f7", ec=BLACK, lw=0.9))
ax.add_patch(Rectangle((sx + FL - 2.5, fy - 8), 5, FH + 16, fc="#dce9f7", ec=BLACK, lw=0.9))
ax.plot([sx + FL / 2, sx + FL / 2], [cyy - 3, cyy + 3], lw=1.2, color=BEAM)
centerline(ax, sx - 60, cyy, sx + FL + 60, cyy)
ax.add_patch(FancyArrowPatch((sx - 55, cyy), (sx + FL + 55, cyy), arrowstyle="-|>",
                             mutation_scale=11, lw=1.2, color=BEAM))
ax.text(sx + FL / 2, cyy - 16, "w0 = 100 µm", fontsize=6, ha="center", color=BEAM)
ax.text(sx + FL / 2, fy - 85, "SECTION A-A", ha="center", fontsize=8, weight="bold")
ax.plot([sx - 20, sx + FL + 20], [fy + FH + 10, fy + FH + 10], lw=0.7, color=BLACK)
ax.text(sx - 28, fy + FH + 13, "A", fontsize=8, weight="bold")
ax.text(sx + FL + 28, fy + FH + 13, "A", fontsize=8, weight="bold")
dim_v(ax, fy + 5, fy + FH - 5, sx - 42, "clear aperture Ø30 mm", off=5)
dim_h(ax, sx, sx + FL, fy - 55, "L = 100 mm")
dim_v(ax, fy, fy + FH, sx + FL + 45, "Ø40 mm", off=6)
ax.text(80, 330, "NOTES:\n"
        "1. Material: stainless steel 316L, electropolished.\n"
        "2. Windows: CaF2, t = 5 mm, Brewster angle 56° @ 800 nm, AR-coated opposite face.\n"
        "3. Operating pressure 1–10 torr; base pressure < 1e-6 torr (turbopump on KF25 port).\n"
        "4. Interaction volume V = π w0² L = π (0.1 mm)² (100 mm) = 3.1e-9 m³.\n"
        "5. All dimensions in mm; tolerances per ISO 2768-m unless noted.",
        fontsize=7, va="top")
title_block(ax, 720, 110, 340, 115, [
    ("TITLE", "GAS CELL — PART DRAWING (W1)"),
    ("DWG NO", "SIM2605-D2  SCALE 1:2  SHEET 1/1"),
    ("DATE / UNITS", "2026-12-29  mm"),
    ("MATERIAL", "316L stainless / CaF2 windows"),
    ("LICENSE", LICENSE_TXT),
], U)
fig.tight_layout(); fig.savefig("figs/device_cell.png", dpi=150)
plt.close(fig)

# ================= D3: timing =================
fig, ax = plt.subplots(figsize=(11, 3.2))
ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 30)
ax.text(2, 27, "TIMING — single-pass cycle (DWG SIM2605-D3)", fontsize=9, weight="bold")
ax.add_patch(Rectangle((5, 16), 2, 6, fc="#f8d7da", ec=BLACK, lw=1.0))
ax.text(8, 19, "2π excitation pulse, t_p = 2π/Ω = 1–20 ps", fontsize=7.5, va="center")
ax.add_patch(Rectangle((32, 16), 2, 6, fc="#f8d7da", ec=BLACK, lw=1.0))
ax.text(35, 19, "separation pulse (broadband, below gap)", fontsize=7.5, va="center")
dim_h(ax, 7, 32, 12, "delay 1–10 ns", off=3, fs=7)
ax.add_patch(Rectangle((62, 16), 3, 6, fc="#e2f0e2", ec=BLACK, lw=1.0))
ax.text(66, 19, "ions (m, I>0) → COLLECTOR A, xp ≈ 99% (purity; yield reported separately)", fontsize=7.5, va="center")
ax.add_patch(Rectangle((62, 6), 3, 5, fc="#eeeeee", ec=BLACK, lw=1.0))
ax.text(66, 8.5, "neutrals (g, I=0, Pm=0 exact) → pumped away", fontsize=7.5, va="center")
ax.text(5, 3.5, "NO dark interval — cycle = 2 pulses, ps–ns total (the patented scheme needs a 1–100 ns dark interval)",
        fontsize=7.5, color="#b02020")
fig.tight_layout(); fig.savefig("figs/device_timing.png", dpi=150)
print("drawings rewritten: no-overflow versions written")
