"""W2: RF-assisted separation — optical pi - RF(pi on m-manifold hyperfine, I>0 only) - optical pi (same phase).

Drops the patented elements: no time-reversed second pulse, no dark interval.
Pm(I=0) = 0 exactly for all RF parameters (U_RF = 0 for I=0; two same-phase pi pulses give U1^2 = -I).
Run from repo root: python3 w2/rf_assisted.py
"""
import os, sys, json
import numpy as np
from scipy.linalg import expm
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
os.chdir(HERE)
from pipeline_utils import safe_dump_json
from sim import System
from wigner import wigner_6j   # noqa: E402  (wigner.py lives in sim2605/)


def rf_matrix(s):
    I, Jm = s.I, s.Jm
    D = np.zeros((s.nm, s.nm))
    for a, Fp in enumerate(s.Fm):
        for b, Fpp in enumerate(s.Fm):
            if abs(Fp - Fpp) <= 1 and a != b:
                D[a, b] = np.sqrt(float(2 * Fp + 1) * float(2 * Fpp + 1)) * \
                          wigner_6j(I, 1, I, Fpp, Fp, Jm)
    return D


def Pm_W2(s, rf_area, tau_ns=0.0, Om_GHz=50.0, A=0.03):
    s2 = System(float(s.Jg), float(s.Jm), float(s.I), A_g=A, A_m=0.83 * A,
                B_g=0.013 * A, B_m=0.021 * A)
    Om = 2 * np.pi * Om_GHz
    Hf = 2 * np.pi * s2.H_free
    U1 = expm(-1j * (0.5 * Om * s2.V + Hf) * (np.pi / Om))
    Utau = expm(-1j * Hf * tau_ns)
    Hrf = np.zeros((s2.dim, s2.dim)); Hrf[s2.ng:, s2.ng:] = rf_matrix(s2)
    URF = expm(-1j * (rf_area / 2) * Hrf)
    U = U1 @ URF @ Utau @ U1            # second optical pulse SAME phase
    rho = U @ s2.rho0 @ U.conj().T
    return float(np.real(np.trace(s2.P_m @ rho)))


R = {}
print("== W2: RF-assisted pi - RF - pi (same phase); scan RF area, tau ==")
rows = []
for Jg, Jm, I in [(4, 5, 3.5), (1, 2, 0.5), (2, 3, 2.5), (1, 2, 8.5), (5, 6, 4.5), (3, 4, 3.5)]:
    s = System(Jg, Jm, I)
    best = (0.0, None, None)
    for tau in [0.0, 0.5, 2.0]:
        for ra in np.linspace(0.2, 2 * np.pi, 16):
            p = Pm_W2(s, ra, tau)
            if p > best[0]:
                best = (p, ra, tau)
    rows.append(dict(Jg=Jg, Jm=Jm, I=I, Pm_max=round(best[0], 4),
                     rf_area=round(float(best[1]), 3), tau_ns=best[2]))
    print(f"  ({Jg},{Jm},{I}): max Pm = {best[0]:.4f} at RF area {best[1]:.2f}, tau {best[2]} ns")
s0 = System(4, 5, 0)
mx = max(abs(Pm_W2(s0, ra, tau, Om)) for ra in [1.0, np.pi, 2 * np.pi]
         for tau in [0.0, 2.0] for Om in [5, 50, 200])
print(f"  Pm(I=0) max over RF params: {mx:.2e}")
R["W2_RF_assisted"] = rows
R["W2_I0_max"] = mx
safe_dump_json("results_w2.json", R, indent=1)
print("saved w2/results_w2.json")
