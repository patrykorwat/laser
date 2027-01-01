"""W3: cw broadband optical pumping + spontaneous decay (CPT dark states).

Steady state of the Lindblad equation with a broadband drive (all 6j channels in phase)
and decay m->g with branching |c|^2. For ng > nm (Jg > Jm) dark states exist and the
I>0 population is pumped entirely into them: Pm(I>0) is suppressed below ~1e-9 (lstsq
numerical floor; the stored S_ss digits are not portable across LAPACK environments) while
Pm(I=0) = 0.5 (saturated two-level). For ng = nm there are no dark states and S_ss = 1.
No pulses at all — cw broadband light. Run from repo root: python3 w3/cpt_steady.py

Importing this module performs NO calculations and writes NO files (issue #35);
all execution lives in main() under the __main__ guard.
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'w2'))   # pipeline_utils.safe_dump_json
from sim import System   # noqa: E402
from pipeline_utils import safe_dump_json  # noqa: E402

OUT = os.path.join(HERE, "results_w3.json")   # absolute: independent of launch cwd
SYSTEMS = [(4, 5, 3.5), (5, 4, 4.5), (3, 2, 2.5), (1, 2, 8.5), (6, 5, 4.5)]
OM_GHZ = 50.0
GAMMA = 1e-3   # 1/ns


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
    # column-major vec convention matches the superoperator (kron(I,H)-kron(H.T,I)):
    # reshape with order="F" (issue #48; C-order would give the transpose). Pm/S_ss are
    # transpose-invariant (diagonal projector), verified by test_steady_state_diagnostics.py.
    rho = np.linalg.lstsq(A, b, rcond=None)[0].reshape(d, d, order="F")
    return (rho + rho.conj().T) / 2


def run_all():
    """Compute all systems and return the results dict (same schema as before)."""
    R = {}
    print(f"== W3: cw CPT steady state (Om/2pi={OM_GHZ} GHz, Gamma={GAMMA} /ns) ==")
    rows = []
    for Jg, Jm, I in SYSTEMS:
        s = System(Jg, Jm, I); s0 = System(Jg, Jm, 0)
        rho = steady_state(s, OM_GHZ, GAMMA); rho0 = steady_state(s0, OM_GHZ, GAMMA)
        pe = float(np.real(np.trace(s.P_m @ rho)))
        p0 = float(np.real(np.trace(s0.P_m @ rho0)))
        S = p0 / max(pe, 1e-12)
        rows.append(dict(Jg=Jg, Jm=Jm, I=I, ng=s.ng, nm=s.nm, Pm_I0=round(p0, 4),
                         Pm_Ipos=float(f"{pe:.2e}"), S_ss=float(f"{S:.3e}")))
        print(f"  ({Jg},{Jm},{I}) ng={s.ng},nm={s.nm}: Pm(I=0)={p0:.4f} Pm(I>0)={pe:.2e} S_ss={S:.2e}")
    R["W3_cpt_steady"] = rows
    return R


def main():
    R = run_all()
    safe_dump_json(OUT, R, indent=1)
    print("saved w3/results_w3.json")


if __name__ == "__main__":
    main()
