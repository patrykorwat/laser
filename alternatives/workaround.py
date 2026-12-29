"""Patent work-around candidates for arXiv:2605.00959 / US 63/974,702, 63/996,961.

NOTE (post-review): Pm_dephased_scan_area() here implements the two-pulse ECHO
(pulse - full dephasing - reversed pulse), i.e. the PATENTED sequence, not the W1
single 2pi pulse. True W1 numbers: single_pulse.py / results_single.json.

Patented (per the paper): broadband Ramsey sequence pi - tau - pi^dagger with a dark
interval tau, selectivity from failure of the echo due to hyperfine dephasing, trapping
in the excited (metastable) manifold.

Candidates that drop essential elements:
  W0  baseline: pi - tau - pi^dagger (patented)            -> Pm(I=0)=0, Pm(I>0)=~0.44
  W1  SINGLE broadband pulse of area 2*pi (no 2nd pulse, no dark interval):
      for I=0, C=[1] so U=exp(-i*pi*sigma_x)=-I -> Pm(I=0)=0 EXACTLY;
      for I>0 the per-channel areas differ from 2pi -> population trapped in m.
      Bonus: no dark interval => collisional floor Pcoll ~ n*sig*v*(2pi/Om) ~ ps-scale.
  W2  RF-assisted: optical pi - RF(pi on m-manifold hyperfine, I>0 only) - optical pi
      (same phase, no time-reversed pulse, no dark interval). I=0: U1^2 = -I -> Pm=0.
  W3  single-pulse dark-state (CPT) pumping when ng > nm (Jg > Jm): I=0 fully excited
      by a pi pulse (Pm=1); I>0 partially pumped into dark ground states (Pm<1).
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
from wigner import wigner_6j
from fractions import Fraction

R = {}

def fr(x):
    return Fraction(str(x)).limit_denominator(10**6)

# ---------------- W1: single pulse, scan area; focus on 2*pi ----------------
print("== W1: single broadband pulse, Pm vs area (I=0 must be 0 at theta=2pi) ==")
w1 = []
thetas = np.linspace(0.05, 4 * np.pi, 1200)
for Jg, Jm, I, dim, Pm_paper in TABLE_I + [(1, 2, 8.5, 0, None), (5, 4, 4.5, 0, None)]:
    s = System(parse(Jg), parse(Jm), parse(I))
    vals = s.Pm_dephased_scan_area(thetas)
    i2pi = int(np.argmin(abs(thetas - 2 * np.pi)))
    ipi = int(np.argmin(abs(thetas - np.pi)))
    w1.append(dict(Jg=str(Jg), Jm=str(Jm), I=str(I),
                   Pm_at_pi=round(vals[ipi], 4), Pm_at_2pi=round(vals[i2pi], 4),
                   Pm_max=round(max(vals), 4), theta_max=round(float(thetas[int(np.argmax(vals))]), 3)))
    print(f"  Jg={Jg},Jm={Jm},I={I}: Pm(pi)={vals[ipi]:.4f}  Pm(2pi)={vals[i2pi]:.4f}  max={max(vals):.4f}")
R["W1_single_pulse"] = w1

# I=0 exactness at 2pi for several Jg,Jm
mx = 0.0
for Jg in [1, 2, 4, 5]:
    s0 = System(Jg, Jg + 1, 0)
    for th in [2 * np.pi, 4 * np.pi, np.pi]:
        U = expm(-1j * (th / 2) * s0.V)
        rho = U @ s0.rho0 @ U.conj().T
        mx = max(mx, abs(np.trace(s0.P_m @ rho) - (1.0 if abs(th / np.pi - 1) < 0.01 or abs(th / np.pi - 3) < 0.01 else 0.0)))
print(f"  I=0: |Pm - expected| max over areas (pi->1, 2pi->0): {mx:.2e}")
R["W1_I0_exact"] = mx

# ---------------- W2: RF-assisted pi - RF - pi (same phase) ----------------
print("== W2: RF-assisted, optical pi - RF pi (m-manifold) - optical pi, same phase ==")

def rf_matrix(s):
    """RF (magnetic dipole of nuclear spin) within the m manifold:
    d_{F'F''} ~ sqrt((2F'+1)(2F''+1)) { I 1 I ; F'' F' Jm }  (zero unless |dF|<=1)."""
    I, Jm = s.I, s.Jm
    n = s.nm
    D = np.zeros((n, n))
    for a, Fp in enumerate(s.Fm):
        for b, Fpp in enumerate(s.Fm):
            if abs(Fp - Fpp) <= 1 and a != b:
                D[a, b] = np.sqrt(float(2 * Fp + 1) * float(2 * Fpp + 1)) * \
                          wigner_6j(I, 1, I, Fpp, Fp, Jm)
    return D

def Pm_W2(s, rf_area=np.pi, tau_ns=0.0, Om_GHz=50.0, A=0.03):
    """optical pi - dark tau - RF(rf_area on m) - optical pi (same phase, NOT U1^dagger)."""
    s2 = System(float(s.Jg), float(s.Jm), float(s.I), A_g=A, A_m=0.83 * A,
                B_g=0.013 * A, B_m=0.021 * A)
    Om = 2 * np.pi * Om_GHz
    U1 = expm(-1j * (np.pi / 2) * s2.V)               # optical pi (impulsive, rms-norm)
    Utau = expm(-1j * 2 * np.pi * s2.H_free * tau_ns)
    D = rf_matrix(s2)
    Hrf = np.zeros((s2.dim, s2.dim))
    Hrf[s2.ng:, s2.ng:] = D
    URF = expm(-1j * (rf_area / 2) * Hrf)
    U2 = U1.copy()                                      # same phase!
    U = U2 @ URF @ Utau @ U1
    rho = U @ s2.rho0 @ U.conj().T
    return float(np.real(np.trace(s2.P_m @ rho)))

w2 = []
for Jg, Jm, I, dim, Pm_paper in TABLE_I[:6]:
    s = System(parse(Jg), parse(Jm), parse(I))
    vals = [Pm_W2(s, rf_area=a) for a in np.linspace(0.2, 2 * np.pi, 16)]
    w2.append(dict(Jg=str(Jg), Jm=str(Jm), I=str(I), Pm_max=round(max(vals), 4),
                   rf_area_opt=round(float(np.linspace(0.2, 2 * np.pi, 16)[int(np.argmax(vals))]), 3)))
    print(f"  Jg={Jg},Jm={Jm},I={I}: max Pm over RF area = {max(vals):.4f}")
# I=0 check
s0 = System(4, 5, 0)
p0 = Pm_W2(s0)
print(f"  Pm(I=0) with RF stage: {p0:.2e}  (must be 0)")
R["W2_RF_assisted"] = w2
R["W2_I0"] = p0

# ---------------- W3: dark-state pumping, ng > nm ----------------
print("== W3: single pi pulse, ng>nm systems (dark states in g for I>0) ==")
w3 = []
for Jg, Jm, I in [(5, 4, 4.5), (6, 5, 4.5), (4, 3, 3.5), (5, 4, 3.5), (3, 2, 2.5), (6, 5, 3.5)]:
    s = System(Jg, Jm, I)
    if s.ng <= s.nm:
        continue
    U = expm(-1j * (np.pi / 2) * s.V)
    rho = U @ s.rho0 @ U.conj().T
    Pm_eo = float(np.real(np.trace(s.P_m @ rho)))          # excited fraction of I>0
    # dark fraction: project ground block onto kernel of C^T (dark states)
    # dark states |psi_g> with C^T psi = 0
    u, sv, vt = np.linalg.svd(s.C.T)                        # C^T: nm x ng
    rank = int(np.sum(sv > 1e-12))
    dark_dim = s.ng - rank
    # population in dark subspace after pulse:
    g_block = rho[:s.ng, :s.ng]
    # build projector onto dark states
    null = vt[rank:].conj().T                               # ng x dark_dim
    Pdark = float(np.real(np.trace(null.conj().T @ g_block @ null)))
    s0 = System(Jg, Jm, 0)
    U0 = expm(-1j * (np.pi / 2) * s0.V)
    rho0 = U0 @ s0.rho0 @ U0.conj().T
    Pm_I0 = float(np.real(np.trace(s0.P_m @ rho0)))
    w3.append(dict(Jg=Jg, Jm=Jm, I=I, ng=s.ng, nm=s.nm, dark_dim=dark_dim,
                   Pm_I0=round(Pm_I0, 4), Pm_Ipos=round(Pm_eo, 4), P_dark=round(Pdark, 4),
                   S=round(Pm_I0 / Pm_eo, 2) if Pm_eo > 0 else None))
    print(f"  Jg={Jg},Jm={Jm},I={I}: ng={s.ng}>nm={s.nm}, dark_dim={dark_dim}, "
          f"Pm(I=0)={Pm_I0:.3f}, Pm(I>0)={Pm_eo:.3f}, P_dark={Pdark:.3f}, S={Pm_I0/Pm_eo:.2f}")
R["W3_dark_state"] = w3

# ---------------- enrichment with W1 (no dark interval) ----------------
print("== W1 enrichment: Pcoll during the 2pi pulse only (t_p = 2pi/Om) ==")
kB = 1.380649e-23; T = 300.0
m_UF6 = 352e-3 / 6.02214076e23; mu = m_UF6 / 2
vrel = float(np.sqrt(8 * kB * T / (np.pi * mu)))
sig = np.pi * (6e-10) ** 2
xf = 0.007
def xp(S): return S * xf / ((S - 1) * xf + 1)
Pm_2pi = next(w["Pm_at_2pi"] for w in w1 if w["Jg"] == "4" and w["Jm"] == "5" and w["I"] == "7/2")
print(f"  Pm(I>0) at 2pi for (4,5,7/2): {Pm_2pi:.4f}")
enr = []
for Om_GHz in [50, 200, 1000]:
    tp_ns = 1.0 / Om_GHz  # t_p = 2pi/Om in ns when Om/2pi = Om_GHz
    for P_torr in [10, 3, 1, 0.3]:
        Pc = P_torr * 133.322 / (kB * T) * sig * vrel * tp_ns * 1e-9
        S = Pm_2pi / min(Pc, 1)
        enr.append(dict(Om_GHz=Om_GHz, t_p_ps=round(tp_ns * 1000, 2), P_torr=P_torr,
                        Pcoll=round(Pc, 6), S=round(S, 1), xp=round(xp(S), 4)))
        print(f"  Om/2pi={Om_GHz} GHz (t_p={tp_ns*1000:.1f} ps), P={P_torr} torr: Pcoll={Pc:.2e} S={S:8.1f} xp={xp(S)*100:6.2f}%")
R["W1_enrichment"] = enr

with open("results_workaround.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_workaround.json")
