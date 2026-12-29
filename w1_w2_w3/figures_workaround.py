"""Figures for the patent-workaround section of REPORT.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')  # sim2605/ (sim.py, wigner.py)
sys.path.insert(0, ROOT)   # sim2605 root (sim.py, wigner.py)
os.chdir(HERE)             # outputs land next to this script

import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sim import System, TABLE_I, parse
from workaround import Pm_W2  # reuse RF-assisted evaluator

# ---- Fig W1: Pm(theta) single pulse, I=0 vs I>0 ----
fig, ax = plt.subplots(figsize=(7, 4.2))
thetas = np.linspace(0.02, 4 * np.pi, 1500)
s = System(4, 5, 3.5)
s0 = System(4, 5, 0)
v_eo = s.Pm_dephased_scan_area(thetas)
v_i0 = s0.Pm_dephased_scan_area(thetas)  # = sin^2(theta/2): 0 at 2pi
ax.plot(thetas / np.pi, v_eo, label="$I=7/2$  (single broadband pulse)", color="tab:blue")
ax.plot(thetas / np.pi, v_i0, label="$I=0$  (= $\\sin^2\\theta/2$)", color="tab:red", ls="--")
ax.axvline(2.0, color="k", ls=":", lw=1.5)
ax.annotate("$\\theta=2\\pi$: $P_m(I{=}0)=0$ exactly,\n$P_m(I{>}0)=0.460$ trapped", (2.0, 0.62),
            textcoords="offset points", xytext=(10, 0), fontsize=9)
ax.axvline(1.0, color="gray", ls=":", lw=1)
ax.text(1.0, 1.02, "patented $\\pi$", fontsize=8, ha="center")
ax.set_xlabel("single-pulse area $\\theta$ [$\\pi$]"); ax.set_ylabel("$P_m$ after ONE pulse")
ax.set_title("Work-around W1: one broadband $2\\pi$ pulse — no Ramsey sequence, no dark interval")
ax.legend(fontsize=9); ax.set_ylim(-0.02, 1.05)
fig.tight_layout(); fig.savefig("figs/fig_workaround_2pi.png", dpi=120)

# ---- Fig W2: comparison bar chart ----
rows = [("1,2,1/2", 1, 2, 0.5), ("2,3,5/2", 2, 3, 2.5), ("3,4,7/2", 3, 4, 3.5),
        ("4,5,7/2", 4, 5, 3.5), ("5,6,9/2", 5, 6, 4.5), ("1,2,17/2", 1, 2, 8.5)]
labels, base, w1, w2 = [], [], [], []
for lab, Jg, Jm, I in rows:
    s = System(Jg, Jm, I)
    base.append(s.Pm_dephased(np.pi))                       # patented pi-tau-pi^dagger (dephased)
    th = np.linspace(0.05, 4 * np.pi, 1200)
    vals = s.Pm_dephased_scan_area(th)
    w1.append(vals[int(np.argmin(abs(th - 2 * np.pi)))])
    w2.append(max(Pm_W2(s, rf_area=a) for a in np.linspace(0.2, 2 * np.pi, 12)))
    labels.append(lab)
x = np.arange(len(labels)); wd = 0.27
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.bar(x - wd, base, wd, label="patented $\\pi$-$\\tau$-$\\pi^\\dagger$ (dephased)", color="gray")
ax.bar(x, w1, wd, label="W1: single $2\\pi$ pulse (no dark interval)", color="tab:blue")
ax.bar(x + wd, w2, wd, label="W2: $\\pi$-RF-$\\pi$ (RF on $I{>}0$ only)", color="tab:green")
ax.set_xticks(x); ax.set_xticklabels([f"$J_g,J_m,I$={l}" for l in labels], fontsize=8)
ax.set_ylabel("$P_m(I>0)$;  $P_m(I{=}0)=0$ in all three")
ax.set_title("Work-around mechanisms vs patented sequence")
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("figs/fig_workaround_compare.png", dpi=120)

# ---- Fig W3: enrichment, W1 vs patented ----
kB = 1.380649e-23; T = 300.0
m_UF6 = 352e-3 / 6.02214076e23; mu = m_UF6 / 2
vrel = float(np.sqrt(8 * kB * T / (np.pi * mu)))
sig = np.pi * (6e-10) ** 2
xf = 0.007
def xp(S): return S * xf / ((S - 1) * xf + 1)
def Pcoll(P_torr, t_ns): return P_torr * 133.322 / (kB * T) * sig * vrel * t_ns * 1e-9
Pm = 0.4598
Ps = np.geomspace(0.01, 100, 300)
fig, ax = plt.subplots(figsize=(7, 4.2))
ax.semilogx(Ps, [xp(Pm / min(Pcoll(P, 8.0), 1)) * 100 for P in Ps], "k--",
            label="patented: dark interval $\\tau=8$ ns")
for Om in [50, 200, 1000]:
    tp = 1.0 / Om  # ns
    ax.semilogx(Ps, [xp(Pm / min(Pcoll(P, tp), 1)) * 100 for P in Ps],
                label=f"W1: single $2\\pi$ pulse, $\\Omega/2\\pi={Om}$ GHz ($t_p={tp*1000:.0f}$ ps)")
ax.axhline(90, ls=":", c="r"); ax.text(0.012, 91, "90%", color="r", fontsize=9)
ax.set_xlabel("pressure [torr]"); ax.set_ylabel("single-pass $x_p$ [%]")
ax.set_title("W1 kills the collisional floor: no dark interval, floor $\\propto t_p$ (ps) not $\\tau$ (ns)")
ax.legend(fontsize=8); ax.set_ylim(0, 100)
fig.tight_layout(); fig.savefig("figs/fig_workaround_enrichment.png", dpi=120)
print("written: fig_workaround_2pi.png fig_workaround_compare.png fig_workaround_enrichment.png")
