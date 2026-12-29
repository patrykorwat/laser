"""W1: effect of the electric-quadrupole hyperfine term B on the full M-resolved model.

H_Q = B * [3 (J.I)^2 + 3/2 (J.I) - I(I+1)J(J+1)] / [2 I(2I-1) J(2J-1)]   (zero for I<2... I<1 or J<1)
Stretched sigma+, area 2pi, unitary (no decay) and Lindblad (tau=1 us) for (4,5,7/2); B scaled as B/A.
Output: results_quad.json
"""
import os, json, sys
import numpy as np
from scipy.linalg import expm
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from full_M_model import hfs, dipole
import full_M_model as F

def hq(J, I, B):
    if I < 1 or J < 1: return 0.0
    JI = hfs(J, I, 1.0)
    n = JI.shape[0]
    return B * (3 * JI @ JI + 1.5 * JI - I * (I + 1) * J * (J + 1) * np.eye(n)) / (2 * I * (2 * I - 1) * J * (2 * J - 1))

def pm(Jg, Jm, I, Om_over_A, Bg_over_A, Bm_over_A, Ag=0.03, Am=0.025):
    nI = int(round(2 * I + 1)); ng = int(2 * Jg + 1) * nI; nm = int(2 * Jm + 1) * nI
    d = dipole(Jg, Jm, I, 1); D = np.kron(d / d.max(), np.eye(nI))
    N = ng + nm; Hd = np.zeros((N, N)); Hd[ng:, :ng] = D; Hd[:ng, ng:] = D.T
    Hf = np.zeros((N, N))
    Hf[:ng, :ng] = 2 * np.pi * (hfs(Jg, I, Ag) + hq(Jg, I, Bg_over_A * Ag))
    Hf[ng:, ng:] = 2 * np.pi * (hfs(Jm, I, Am) + hq(Jm, I, Bm_over_A * Ag))
    Om = 2 * np.pi * Om_over_A * Ag
    U = expm(-1j * (0.5 * Om * Hd + Hf) * (2 * np.pi / Om))
    r0 = np.zeros((N, N)); e = np.zeros((int(2 * Jg + 1),) * 2); e[0, 0] = 1
    r0[:ng, :ng] = np.kron(e, np.eye(nI) / nI)
    r = U @ r0 @ U.conj().T
    return float(np.real(np.trace(r[ng:, ng:])))

if __name__ == "__main__":
    R = {}
    for name, (Jg, Jm, I) in {"(4,5,7/2)": (4, 5, 3.5), "(1,2,1/2) [no B: I<1]": (1, 2, 0.5)}.items():
        rows = []
        for BA in [0, 0.013, 0.1, 0.3, 1.0]:      # B/A_g; 0.013 ~ sim.py (0.4 MHz / 30 MHz)
            row = {str(Om): pm(Jg, Jm, I, Om, BA, 1.5 * BA) for Om in [1, 3, 10, 30, 100]}
            rows.append(dict(B_over_A=BA, Pm_Igt0=row))
            print(name, "B/A=", BA, {k: round(v, 4) for k, v in row.items()})
        R[name] = rows
    json.dump(R, open("results_quad.json", "w"), indent=1)
