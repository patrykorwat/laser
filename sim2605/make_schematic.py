"""Device schematic figures for DEVICE_BUILD.md (W1 single-2pi-pulse separator)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
import numpy as np

# ---------- Fig D1: block diagram ----------
fig, ax = plt.subplots(figsize=(13, 7))
ax.set_xlim(0, 13); ax.set_ylim(0, 7); ax.axis("off")

def box(x, y, w, h, text, fc="#dce9f7", fs=8.5, ec="#335577"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06",
                                fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

def arrow(x1, y1, x2, y2, label="", fs=7.5, col="#aa2222"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=16, lw=1.6, color=col))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.12, label, ha="center", fontsize=fs, color=col)

# laser chain
box(0.2, 5.6, 2.2, 1.0, "Ultrafast laser\nTi:sapph / Yb / fiber\nBW ~ 1 THz, rep 1 kHz")
box(2.7, 5.6, 2.0, 1.0, "Pulse energy/area ctrl\n2pi +- 0.01 rad on c_rms\n(delta I/I <= 1%)")
box(5.0, 5.6, 2.0, 1.0, "Beam shaping\ntop-hat, w0 = 100 um\nBrewster windows")
# gas cell
box(7.3, 4.4, 3.2, 2.4, "GAS CELL (interaction)\nP = 1-10 torr, 300 K\nstainless, L = 10 cm\nUF6-class feed + buffer\ndiff. pumping stages", fc="#fdeeda", ec="#886622")
box(7.9, 5.9, 2.0, 0.7, "2pi excitation pulse\nt_p = 1-20 ps\nOmega/2pi >= 50 GHz", fc="#f8d7da", ec="#882222")
arrow(7.0, 6.1, 7.9, 6.25)
arrow(9.0, 5.9, 9.0, 6.8, "into cell")
# separation
box(10.8, 5.6, 2.0, 1.0, "Separation laser\nbroadband, < gap\nphotoionize / dissociate m\ndelay ~1-10 ns", fc="#f8d7da", ec="#882222")
arrow(10.5, 6.1, 10.8, 6.1, "2nd pulse")
# ion optics + collectors
box(10.8, 3.2, 2.0, 1.0, "TOF / electrostatic\nextraction\nE-field plates")
box(10.8, 1.6, 2.0, 0.9, "COLLECTOR A\neven-odd (I>0)\nproduct, xp ~ 99%", fc="#d8f0d8", ec="#227722")
box(10.8, 0.4, 2.0, 0.9, "COLLECTOR B\neven-even (I=0) tails\n(Pm = 0 exact)", fc="#eeeeee", ec="#666666")
arrow(11.8, 5.6, 11.8, 4.2)
arrow(11.8, 3.2, 11.8, 2.5)
arrow(11.8, 1.6, 11.8, 1.3)
# diagnostics
box(7.3, 2.6, 3.2, 1.0, "Diagnostics\nfluorescence Pm(I>0) ~ 0.5\nresidual Pm(I=0) ~ 1e-4 (beam noise)\npressure, beam profiler, area meter", fc="#e8e8f8", ec="#444488")
arrow(9.0, 4.4, 9.0, 3.6)
# gas handling
box(0.2, 3.2, 2.6, 1.2, "Gas handling\nvaporizer, mass-flow\nfeed 0.7% 235U (example)\npurge / getters")
arrow(2.8, 3.8, 7.3, 5.0)
box(0.2, 1.2, 2.6, 1.0, "Vacuum pumps\nturbopumps on cell\nbase < 1e-6 torr")
arrow(1.5, 2.2, 7.3, 4.5)
# throughput note
ax.text(0.2, 0.3, "Throughput @3 torr, 1 kHz, V_int = pi*w0^2*L ~ 3e-9 m^3: N ~ 3e14 mol/pulse "
        "-> ~3e17 mol/s ~ 15 g/day UF6; pulse energy ~16 nJ @1 ps, 1 THz (d=1 D) -> ~mW average",
        fontsize=8, color="#333333")
ax.set_title("Fig. D1 — Device block diagram: W1 single-2π-pulse broadband isotope separator", fontsize=11)
fig.tight_layout(); fig.savefig("figs/device_schematic.png", dpi=130)

# ---------- Fig D2: gas cell cross-section + timing ----------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6.5), height_ratios=[2, 1])
ax1.set_xlim(0, 12); ax1.set_ylim(0, 4); ax1.axis("off")
# cell body
ax1.add_patch(FancyBboxPatch((1.0, 0.8), 10.0, 2.4, boxstyle="round,pad=0.05",
                             fc="#f5f0e0", ec="#886622", lw=2))
ax1.text(6.0, 3.45, "interaction length L = 10 cm", ha="center", fontsize=8)
# windows
for x in [1.0, 11.0]:
    ax1.add_patch(FancyBboxPatch((x - 0.08, 0.8), 0.16, 2.4, fc="#bcd6ee", ec="#335577"))
ax1.text(0.7, 0.4, "CaF2/BaF2\nBrewster window", ha="center", fontsize=7)
ax1.text(11.3, 0.4, "CaF2/BaF2\nBrewster window", ha="center", fontsize=7)
# beam
ax1.add_patch(FancyArrowPatch((0.2, 2.0), (11.8, 2.0), arrowstyle="-|>", mutation_scale=14, lw=2, color="#aa2222"))
ax1.add_patch(Circle((6.0, 2.0), 0.35, fc="none", ec="#aa2222", lw=1.5))
ax1.text(6.0, 2.55, "beam waist w0 = 100 µm\nV_int = π w0² L ≈ 3.1e-9 m³", ha="center", fontsize=8, color="#aa2222")
# gas in/out
ax1.add_patch(FancyArrowPatch((6.0, 3.2), (6.0, 3.9), arrowstyle="-|>", mutation_scale=12, color="#227722"))
ax1.text(6.0, 3.95, "feed gas 1–10 torr", ha="center", fontsize=8, color="#227722")
ax1.add_patch(FancyArrowPatch((3.0, 0.8), (3.0, 0.2), arrowstyle="-|>", mutation_scale=12, color="#666666"))
ax1.text(3.0, -0.05, "to turbopump + cold trap", ha="center", fontsize=8, color="#666666")
# ion extraction
ax1.add_patch(FancyArrowPatch((9.5, 2.0), (9.5, 3.2), arrowstyle="-|>", mutation_scale=12, color="#882222"))
ax1.text(9.6, 2.7, "ions (m-state,\nI>0) extracted", fontsize=7.5, color="#882222")
ax1.set_title("Fig. D2a — Gas-cell cross-section (not to scale)")

# timing diagram
ax2.set_xlim(0, 10); ax2.set_ylim(0, 3); ax2.axis("off")
ax2.add_patch(FancyBboxPatch((0.5, 1.6), 1.0, 0.8, fc="#f8d7da", ec="#882222"))
ax2.text(1.0, 2.0, "2π pulse\nt_p = 2π/Ω", ha="center", va="center", fontsize=8)
ax2.add_patch(FancyBboxPatch((4.0, 1.6), 1.0, 0.8, fc="#f8d7da", ec="#882222"))
ax2.text(4.5, 2.0, "separation pulse\n(photoion./dissoc.)", ha="center", va="center", fontsize=7)
ax2.add_patch(FancyArrowPatch((1.5, 2.0), (4.0, 2.0), arrowstyle="-|>", mutation_scale=13, color="#333333"))
ax2.text(2.75, 2.25, "delay 1–10 ns", ha="center", fontsize=8)
ax2.add_patch(FancyArrowPatch((5.0, 1.6), (8.5, 1.6), arrowstyle="-|>", mutation_scale=13, color="#227722"))
ax2.text(6.7, 1.85, "ions to collector A (I>0, xp≈99%); neutrals (I=0) pumped away", ha="center", fontsize=8, color="#227722")
ax2.text(5.0, 0.7, "NO dark interval — cycle = 1 pulse + separation pulse (ps–ns total)", ha="center", fontsize=9, color="#882222")
ax2.set_title("Fig. D2b — Timing (single-pass cycle)")
fig.tight_layout(); fig.savefig("figs/device_cell.png", dpi=130)
print("written figs/device_schematic.png figs/device_cell.png")
