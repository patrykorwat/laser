"""W1 corrected: SINGLE 2*pi pulse with H_free during the pulse (no echo!),
plus figures for the alternatives study."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')  # sim2605/ (sim.py, wigner.py)
sys.path.insert(0, ROOT)   # sim2605 root (sim.py, wigner.py)
os.chdir(HERE)             # outputs land next to this script

import json
import numpy as np
from scipy.linalg import expm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sim import System

R = {}

def Pm_single_pulse(s, Om_GHz, area, A_g=0.03, A_m=0.025, B_g=0.0004, B_m=0.0006):
    s2 = System(float(s.Jg), float(s.Jm), float(s.I), A_g=A_g, A_m=A_m, B_g=B_g, B_m=B_m)
    Om = 2 * np.pi * Om_GHz
    Hf = 2 * np.pi * s2.H_free
    tp = area / Om
    U = expm(-1j * (0.5 * Om * s2.V + Hf) * tp)
    rho = U @ s2.rho0 @ U.conj().T
    return float(np.real(np.trace(s2.P_m @ rho)))

print("== W1 single 2pi pulse vs Om (full model, no echo) ==")
w1 = []
for Jg, Jm, I in [(4, 5, 3.5), (1, 2, 8.5), (2, 3, 2.5)]:
    s = System(Jg, Jm, I)
    row = dict(Jg=Jg, Jm=Jm, I=I)
    for Om in [1, 2, 5, 10, 20, 50, 200, 1000]:
        row[f"Om{Om}"] = round(Pm_single_pulse(s, Om, 2 * np.pi), 4)
    w1.append(row)
    print(f"  ({Jg},{Jm},{I}): " + ", ".join(f"{k[2:]}:{v}" for k, v in row.items() if k.startswith("Om")))
# I=0 exactness vs Om
s0 = System(4, 5, 0)
i0 = {Om: Pm_single_pulse(s0, Om, 2 * np.pi) for Om in [1, 5, 50, 1000]}
print("  Pm(I=0) at 2pi vs Om:", {k: f"{v:.1e}" for k, v in i0.items()})
R["W1_single_vs_Om"] = w1
R["W1_I0_vs_Om"] = i0

# area scan near 2pi for I=0 (must stay 0 only exactly at 2pi*k) and I>0
print("== W1: I=0 Pm vs area near 2pi (shows exact zero only at 2pi) ==")
s0 = System(4, 5, 0)
for d in [-0.05, -0.01, 0.0, 0.01, 0.05]:
    print(f"  theta=2pi{d:+.2f}: Pm(I=0)={Pm_single_pulse(s0, 1000, 2*np.pi+d):.4f}")

# ---- figures ----
fig, ax = plt.subplots(figsize=(6.5, 4))
Oms = np.geomspace(1, 2000, 60)
for Jg, Jm, I, col in [(4, 5, 3.5, "tab:blue"), (1, 2, 8.5, "tab:red"), (2, 3, 2.5, "tab:green")]:
    s = System(Jg, Jm, I)
    vals = [Pm_single_pulse(s, Om, 2 * np.pi) for Om in Oms]
    ax.semilogx(Oms, vals, color=col, label=f"$J_g={Jg},J_m={Jm},I={I}$")
ax.axhline(0.4598, ls=":", c="k"); ax.text(1.2, 0.465, "impulsive limit 0.460", fontsize=8)
ax.set_xlabel("$\\Omega/2\\pi$ [GHz]"); ax.set_ylabel("$P_m(I>0)$ after single $2\\pi$ pulse")
ax.set_title("W1: single $2\\pi$ pulse, full model — $P_m(I{=}0)=0$ at every $\\Omega$")
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("figs/fig_alt_w1_omega.png", dpi=120)

# W3 CPT summary figure
import alt_study  # noqa: just to reuse? no - recompute quickly
fig, ax = plt.subplots(figsize=(6.5, 4))
systems = [("4,5,7/2 (ng=nm)", 4, 5, 3.5), ("5,4,9/2 (ng>nm)", 5, 4, 4.5), ("3,2,5/2 (ng>nm)", 3, 2, 2.5), ("1,2,17/2 (ng=nm)", 1, 2, 8.5)]
from alt_study import steady_state
labels, Ss, pmeo, pmi0 = [], [], [], []
for lab, Jg, Jm, I in systems:
    s = System(Jg, Jm, I); s0 = System(Jg, Jm, 0)
    rho = steady_state(s, 50.0, 1e-3); rho0 = steady_state(s0, 50.0, 1e-3)
    pe = float(np.real(np.trace(s.P_m @ rho))); p0 = float(np.real(np.trace(s0.P_m @ rho0)))
    labels.append(lab); pmeo.append(max(pe, 1e-12)); pmi0.append(p0)
    Ss.append(p0 / max(pe, 1e-12))
ax.barh(labels, np.log10(Ss), color=["gray", "tab:green", "tab:green", "gray"])
for i, v in enumerate(Ss):
    ax.text(np.log10(v) + 0.1, i, f"S~1e{int(np.log10(v))}", va="center", fontsize=8)
ax.set_xlabel("log10 steady-state selectivity $S_{ss}=P_m(I{=}0)/P_m(I{>}0)$")
ax.set_title("W3: cw broadband pumping + decay (CPT) — works when $n_g>n_m$ (dark states)")
fig.tight_layout(); fig.savefig("figs/fig_alt_w3_cpt.png", dpi=120)

with open("results_alt2.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_alt2.json; figs: fig_alt_w1_omega.png fig_alt_w3_cpt.png")
