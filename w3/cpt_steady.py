"""W3: cw broadband optical pumping + spontaneous decay (CPT dark states).

Steady state of the Lindblad equation with a broadband drive (all 6j channels in phase)
and decay m->g with branching |c|^2. For ng > nm (Jg > Jm) dark states exist and the
I>0 population is pumped entirely into them: Pm(I>0) -> 0 while Pm(I=0) = 0.5 (saturated
two-level) => S_ss ~ 1e9-1e11. For ng = nm there are no dark states and S_ss = 1.
No pulses at all — cw broadband light. Run from repo root: python3 w3/cpt_steady.py
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')
sys.path.insert(0, ROOT)
os.chdir(HERE)
from sim import System   # noqa: E402


def steady_state(s, Om_GHz, Gamma):
    d = s.dim
    H = 0.5 * 2 * np.pi * Om_GHz * s.V          # broadband drive, rotating frame
    C2 = s.C ** 2
    col = C2.sum(axis=0)
    Ls = []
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
    I = np.eye(d)
    Lv = -1j * (np.kron(I, H) - np.kron(H.T, I))
    for L in Ls:
        LdL = L.conj().T @ L
        Lv += np.kron(L.conj(), L) - 0.5 * np.kron(I, LdL) - 0.5 * np.kron(LdL.T, I)
    tr = np.zeros((1, d * d), dtype=complex)
    for i in range(d):
        tr[0, i * d + i] = 1.0
    A = np.vstack([Lv, tr])
    b = np.zeros(d * d + 1, dtype=complex); b[-1] = 1.0
    rho = np.linalg.lstsq(A, b, rcond=None)[0].reshape(d, d)
    return (rho + rho.conj().T) / 2


R = {}
print("== W3: cw CPT steady state (Om/2pi=50 GHz, Gamma=1e-3 /ns) ==")
rows = []
for Jg, Jm, I in [(4, 5, 3.5), (5, 4, 4.5), (3, 2, 2.5), (1, 2, 8.5), (6, 5, 4.5)]:
    s = System(Jg, Jm, I); s0 = System(Jg, Jm, 0)
    rho = steady_state(s, 50.0, 1e-3); rho0 = steady_state(s0, 50.0, 1e-3)
    pe = float(np.real(np.trace(s.P_m @ rho)))
    p0 = float(np.real(np.trace(s0.P_m @ rho0)))
    S = p0 / max(pe, 1e-12)
    rows.append(dict(Jg=Jg, Jm=Jm, I=I, ng=s.ng, nm=s.nm, Pm_I0=round(p0, 4),
                     Pm_Ipos=float(f"{pe:.2e}"), S_ss=float(f"{S:.3e}")))
    print(f"  ({Jg},{Jm},{I}) ng={s.ng},nm={s.nm}: Pm(I=0)={p0:.4f} Pm(I>0)={pe:.2e} S_ss={S:.2e}")
R["W3_cpt_steady"] = rows
with open("results_w3.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved w3/results_w3.json")
