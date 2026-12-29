"""Detailed study of the patent work-around alternatives (W1/W2/W3).

W1: single broadband 2*pi pulse -- finite-Omega full-model check, Pm(I=0) exactness,
    area scan around even multiples of pi, best systems.
W2: RF-assisted pi - RF - pi (same phase): optimize RF area / addressed transition /
    small dark time; finite-Omega optical pulses.
W3: steady-state broadband optical pumping with spontaneous decay (CPT dark states):
    Lindblad steady state, S_ss = rho_mm(I=0)/rho_mm(I>0).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')  # sim2605/ (sim.py, wigner.py)
sys.path.insert(0, ROOT)   # sim2605 root (sim.py, wigner.py)
os.chdir(HERE)             # outputs land next to this script

import json
import numpy as np
from scipy.linalg import expm, eig
from sim import System, TABLE_I, parse
from workaround import rf_matrix

R = {}

# ---------------- W1: single 2pi pulse, full model ----------------
print("== W1: single 2pi pulse, full model (H_free during pulse), finite Om ==")
w1 = []
for Jg, Jm, I in [(4, 5, 3.5), (1, 2, 8.5), (2, 3, 2.5), (5, 6, 4.5)]:
    s = System(Jg, Jm, I, A_g=0.03, A_m=0.025, B_g=0.0004, B_m=0.0006)  # ~1 GHz spread
    row = dict(Jg=Jg, Jm=Jm, I=I)
    for Om in [5, 20, 50, 200, 1000]:
        p, _ = s.propagate(Om, 0.0, pulse_area=2 * np.pi, model="full")
        row[f"Om{Om}"] = round(p, 4)
    s0 = System(Jg, Jm, 0, A_g=0.03, A_m=0.025, B_g=0.0004, B_m=0.0006)
    p0, _ = s0.propagate(50, 0.0, pulse_area=2 * np.pi, model="full")
    row["Pm_I0_at_2pi"] = p0
    w1.append(row)
    print(f"  Jg={Jg},Jm={Jm},I={I}: Pm(2pi) vs Om/2pi [GHz]: "
          + ", ".join(f"{k[2:]}:{v}" for k, v in row.items() if k.startswith("Om"))
          + f" | Pm(I=0)={p0:.2e}")
R["W1_full"] = w1

# area scan around 2pi and 4pi for best systems (dephased limit)
print("== W1: fine area scan, exact zeros at 2pi*k for I=0 ==")
areas = np.linspace(0.05, 4 * np.pi, 2000)
for Jg, Jm, I in [(4, 5, 3.5), (1, 2, 8.5)]:
    s = System(Jg, Jm, I)
    vals = s.Pm_dephased_scan_area(areas)
    for k in [1, 2]:
        idx = int(np.argmin(abs(areas - 2 * np.pi * k)))
        print(f"  ({Jg},{Jm},{I}) at theta={2*k}pi: Pm(I>0)={vals[idx]:.4f}")

# ---------------- W2: RF-assisted optimization ----------------
print("== W2: RF-assisted pi - tau - RF - pi (same phase); optimize RF area, tau, transition ==")

def Pm_W2_gen(s, rf_area, tau_ns, Om_GHz, rf_band=None, A=0.03):
    s2 = System(float(s.Jg), float(s.Jm), float(s.I), A_g=A, A_m=0.83 * A,
                B_g=0.013 * A, B_m=0.021 * A)
    Om = 2 * np.pi * Om_GHz
    Hf = 2 * np.pi * s2.H_free
    tp = np.pi / Om
    U1 = expm(-1j * (0.5 * Om * s2.V + Hf) * tp)          # finite-Omega optical pi
    Utau = expm(-1j * Hf * tau_ns)
    D = rf_matrix(s2)
    if rf_band is not None:  # address only one F'->F'+1 transition
        Dm = np.zeros_like(D)
        for a in range(s2.nm - 1):
            if abs(s2.Fm[a + 1] - s2.Fm[a] - 1) < 1e-9 and a == rf_band:
                Dm[a + 1, a] = D[a + 1, a]; Dm[a, a + 1] = D[a, a + 1]
        D = Dm
    Hrf = np.zeros((s2.dim, s2.dim)); Hrf[s2.ng:, s2.ng:] = D
    URF = expm(-1j * (rf_area / 2) * Hrf)
    U2 = U1.copy()
    U = U2 @ URF @ Utau @ U1
    rho = U @ s2.rho0 @ U.conj().T
    return float(np.real(np.trace(s2.P_m @ rho)))

w2 = []
for Jg, Jm, I in [(4, 5, 3.5), (1, 2, 0.5), (2, 3, 2.5), (1, 2, 8.5)]:
    s = System(Jg, Jm, I)
    best = (0, None, None, None)
    for tau in [0.0, 0.5, 2.0]:
        for band in [None] + list(range(s.nm - 1)):
            for ra in np.linspace(0.5, 2 * np.pi, 12):
                p = Pm_W2_gen(s, ra, tau, 50.0, rf_band=band)
                if p > best[0]:
                    best = (p, ra, tau, band)
    w2.append(dict(Jg=Jg, Jm=Jm, I=I, Pm_max=round(best[0], 4), rf_area=round(best[1], 3),
                   tau_ns=best[2], rf_band=best[3]))
    print(f"  Jg={Jg},Jm={Jm},I={I}: max Pm = {best[0]:.4f} (RF area={best[1]:.2f}, tau={best[2]}, band={best[3]})")
# I=0 exactness across parameters
s0 = System(4, 5, 0)
mx = max(abs(Pm_W2_gen(s0, ra, tau, Om)) for ra in [1.0, np.pi, 2 * np.pi]
         for tau in [0.0, 2.0] for Om in [5, 50, 200])
print(f"  Pm(I=0) max over RF params: {mx:.2e}")
R["W2_opt"] = w2
R["W2_I0_max"] = mx

# ---------------- W3: steady-state CPT optical pumping (Lindblad) ----------------
print("== W3: steady-state broadband drive + spontaneous decay (CPT) ==")

def steady_state(s, Om_GHz, Gamma, A=0.03):
    """Liouvillian steady state for broadband drive (all channels, phase-locked) +
    spontaneous decay m->g with branching |c|^2 (same A coefficient)."""
    d = s.dim
    H = 0.5 * 2 * np.pi * Om_GHz * s.V   # rad/ns; H_free small vs Om -> neglect in steady state? include:
    H = H + 2 * np.pi * s.H_free * 0  # rotating frame on resonance, hyperfine << Om
    # decay operators L_{F,F'} = sqrt(Gamma * w_{F'F}) |gF><mF'|, w = c^2 normalized per m level
    Ls = []
    C2 = (s.C ** 2)
    col = C2.sum(axis=0)
    for j in range(s.nm):
        if col[j] <= 1e-15:
            continue
        for i in range(s.ng):
            w = C2[i, j] / col[j]
            if w < 1e-15:
                continue
            L = np.zeros((d, d), dtype=complex)
            L[i, s.ng + j] = np.sqrt(Gamma * w)
            Ls.append(L)
    # Liouvillian
    I = np.eye(d)
    Lv = -1j * (np.kron(I, H) - np.kron(H.T, I))
    for L in Ls:
        LdL = L.conj().T @ L
        Lv += np.kron(L.conj(), L) - 0.5 * np.kron(I, LdL) - 0.5 * np.kron(LdL.T, I)
    # steady state = null vector; add trace constraint
    Lv2 = Lv.copy()
    tr = np.zeros((1, d * d), dtype=complex)
    for i in range(d):
        tr[0, i * d + i] = 1.0
    A_mat = np.vstack([Lv2, tr])
    b = np.zeros(d * d + 1, dtype=complex); b[-1] = 1.0
    rho_vec, *_ = np.linalg.lstsq(A_mat, b, rcond=None)
    rho = rho_vec.reshape(d, d)
    rho = (rho + rho.conj().T) / 2
    return rho

w3 = []
for Jg, Jm, I in [(4, 5, 3.5), (5, 4, 4.5), (3, 2, 2.5), (1, 2, 8.5)]:
    s = System(Jg, Jm, I)
    s0 = System(Jg, Jm, 0)
    for Om, Gam in [(50.0, 1e-3), (200.0, 1e-3), (50.0, 1e-2)]:
        rho = steady_state(s, Om, Gam)
        rho0 = steady_state(s0, Om, Gam)
        pm_eo = float(np.real(np.trace(s.P_m @ rho)))
        pm_i0 = float(np.real(np.trace(s0.P_m @ rho0)))
        S = pm_i0 / pm_eo if pm_eo > 1e-12 else float("inf")
        w3.append(dict(Jg=Jg, Jm=Jm, I=I, Om_GHz=Om, Gamma=Gam,
                       Pm_I0=round(pm_i0, 4), Pm_Ipos=round(pm_eo, 6), S=round(S, 1)))
        print(f"  ({Jg},{Jm},{I}) Om/2pi={Om} GHz, Gamma={Gam}: Pm(I=0)={pm_i0:.4f} "
              f"Pm(I>0)={pm_eo:.2e}  S_ss={S:.1f}")
R["W3_steady"] = w3

with open("results_alt.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_alt.json")
