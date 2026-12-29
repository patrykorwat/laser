"""CORRECT W1: true single broadband 2*pi pulse (no echo, no dark interval).

Fixes the mislabeling in the (since removed) workaround.py (which used the dephased *echo* formula).
Computes:
  - impulsive single-pulse Pm = Tr(P_m U rho0 U^dag), U = exp(-i area/2 V), at 2*pi
  - full model (H_free during pulse) vs Omega
  - I=0 residual vs area error: Pm(I=0) = sin^2(delta/2) exactly
  - Monte-Carlo single pulse with area jitter (collisions during 1 ps are ~2e-5 at 3 torr, negligible)
  - resulting S and single-pass xp
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')  # sim2605/ (sim.py, wigner.py)
sys.path.insert(0, ROOT)   # sim2605 root (sim.py, wigner.py)
os.chdir(HERE)             # outputs land next to this script

import json
import numpy as np
from scipy.linalg import expm
from sim import System, TABLE_I, parse

R = {}


def Pm_single_impulsive(s, area):
    U = expm(-1j * (area / 2.0) * s.V)
    rho = U @ s.rho0 @ U.conj().T
    return float(np.real(np.trace(s.P_m @ rho)))


def Pm_single_full(s, Om_GHz, area, A_g=0.03, A_m=0.025, B_g=0.0004, B_m=0.0006):
    s2 = System(float(s.Jg), float(s.Jm), float(s.I), A_g=A_g, A_m=A_m, B_g=B_g, B_m=B_m)
    Om = 2 * np.pi * Om_GHz
    Hf = 2 * np.pi * s2.H_free
    U = expm(-1j * (0.5 * Om * s2.V + Hf) * (area / Om))
    rho = U @ s2.rho0 @ U.conj().T
    return float(np.real(np.trace(s2.P_m @ rho)))


print("== W1 TRUE single pulse, impulsive, area = 2pi ==")
rows = []
for Jg, Jm, I, dim, pp in TABLE_I + [(1, 2, 8.5, 0, None), (1, 2, 0.5, 0, None)]:
    s = System(parse(Jg), parse(Jm), parse(I))
    p2 = Pm_single_impulsive(s, 2 * np.pi)
    rows.append(dict(Jg=str(Jg), Jm=str(Jm), I=str(I), Pm_2pi=round(p2, 4)))
    print(f"  ({Jg},{Jm},{I}): Pm(2pi) = {p2:.4f}")
R["W1_single_impulsive"] = rows

s0 = System(4, 5, 0)
R["W1_I0_2pi"] = Pm_single_impulsive(s0, 2 * np.pi)
R["W1_I0_pi"] = Pm_single_impulsive(s0, np.pi)
print(f"  I=0: Pm(2pi) = {R['W1_I0_2pi']:.2e}, Pm(pi) = {R['W1_I0_pi']:.4f}")

print("== W1 full model vs Om (4,5,7/2) ==")
s = System(4, 5, 3.5)
full = {Om: round(Pm_single_full(s, Om, 2 * np.pi), 4) for Om in [1, 5, 10, 50, 200, 1000]}
R["W1_full_vs_Om"] = full
print(" ", full)

print("== I=0 residual vs area error (exact two-level: sin^2(delta/2)) ==")
resid = {d: float(np.sin(d / 2) ** 2) for d in [0.001, 0.005, 0.01, 0.02, 0.05]}
R["I0_area_residual"] = resid
for d, r in resid.items():
    print(f"  delta={d:.3f} rad -> Pm(I=0)={r:.2e}")

print("== MC single pulse: area jitter (Gaussian sigma_area), 20000 shots ==")
rng = np.random.default_rng(7)
xf = 0.007
def xp(S): return S * xf / ((S - 1) * xf + 1)
pm_eo = 0.5545
mc = []
for sig in [0.001, 0.005, 0.01, 0.02, 0.05]:
    areas = 2 * np.pi + rng.normal(0, sig, 20000)
    # I=0 exact two-level: Pm = sin^2(area/2 - pi) = sin^2(err/2)
    p0 = np.sin((areas - 2 * np.pi) / 2) ** 2
    S = pm_eo / p0.mean()
    mc.append(dict(sigma_area=sig, Pm_I0_mean=float(p0.mean()), S=round(S, 1),
                   xp=round(float(xp(S)), 4)))
    print(f"  sigma_area={sig:.3f}: Pm(I=0)={p0.mean():.2e}, S={S:.0f}, xp={xp(S)*100:.2f}%")
R["W1_mc_area_jitter"] = mc

# collisional floor during the pulse itself: lambda = n sig v t_p
kB = 1.380649e-23; T = 300.0
vrel = 190.0; sig = np.pi * (6e-10) ** 2
coll = {}
for P_torr in [1, 3, 10, 100]:
    n = P_torr * 133.322 / (kB * T)
    coll[P_torr] = float(n * sig * vrel * 1e-12)  # 1 ps pulse
R["collisions_per_pulse"] = coll
print("  collisions during 1 ps pulse:", {k: f"{v:.1e}" for k, v in coll.items()})

with open("results_single.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_single.json")
