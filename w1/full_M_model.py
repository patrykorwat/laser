"""W1 full M-resolved model (uncoupled basis |J M_J>|I M_I>), no F-only reduction.

H = (Om/2) D_q + H_hfs,  H_hfs = A_J (J.I) (+ B quadrupole omitted), D_q = electric dipole T^1_q
with matrix elements ~ CG(Jg M 1 q | Jm M+q) (reduced matrix element normalised below).
Initial state: electronic sublevel(s) in g, nuclear spin unpolarised.
Single pulse of area `area` (in units of Om*t), H_hfs ON during the pulse (finite Om/A) or OFF (impulsive).

Cases:
  stretched : rho_e = |Jg, M=+Jg><..|, sigma+ (q=+1)  -> closed two-level in the electronic space
  pi_q0     : (pi polarization q=0, NOT generic linear) rho_e = uniform over M_J, q=0, area calibrated on rms coupling
Prints Pm(I=0) and Pm(I>0) versus Om/A_HF  ->  results_fullM.json
"""
import os, json
import numpy as np
from scipy.linalg import expm
from sympy.physics.wigner import clebsch_gordan
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def spin_ops(j):
    d = int(round(2 * j + 1)); m = np.arange(j, -j - 1, -1)
    jz = np.diag(m)
    jp = np.zeros((d, d))
    for k in range(1, d):
        jp[k - 1, k] = np.sqrt(j * (j + 1) - m[k] * (m[k] + 1))
    return jz, jp, jp.T, m


def hfs(J, I, A):
    jz, jp, jm, _ = spin_ops(J)
    iz, ip, im, _ = spin_ops(I) if I > 0 else (np.zeros((1, 1)),) * 3 + (np.zeros(1),)
    JI = np.kron(jz, iz) + 0.5 * (np.kron(jp, im) + np.kron(jm, ip))
    return A * JI


def dipole(Jg, Jm, I, q):
    mg = np.arange(Jg, -Jg - 1, -1); mm = np.arange(Jm, -Jm - 1, -1)
    d = np.zeros((len(mm), len(mg)))
    for a, M in enumerate(mg):
        for b, Mp in enumerate(mm):
            if abs(Mp - (M + q)) < 1e-9:
                d[b, a] = float(clebsch_gordan(Jg, 1, Jm, M, q, Mp))
    return d


def run(Jg, Jm, I, case, Om_over_A, Ag=0.03, Am=0.025, area=2 * np.pi, hfs_on=True):
    nI = int(round(2 * I + 1)); ng = int(round(2 * Jg + 1)) * nI; nm = int(round(2 * Jm + 1)) * nI
    q = 1 if case == "stretched" else 0
    d = dipole(Jg, Jm, I, q)
    if case == "stretched":
        c_ref = d.max()                      # stretched coupling (CG=1)
        rho_e = np.zeros((int(2 * Jg + 1),) * 2); rho_e[0, 0] = 1.0   # M=+Jg (first index)
    else:
        c_ref = np.sqrt((d ** 2).sum() / (2 * Jg + 1))   # rms over M (sum over sublevels / n_g)
        rho_e = np.eye(int(2 * Jg + 1)) / (2 * Jg + 1)
    D = np.kron(d / c_ref, np.eye(nI))
    H = np.zeros((ng + nm, ng + nm))
    H[ng:, :ng] = D; H[:ng, ng:] = D.T
    A_ref = Ag                               # GHz; Om in units of A_g
    Om = 2 * np.pi * Om_over_A * A_ref
    Hf = np.zeros_like(H)
    if hfs_on and I > 0:
        Hf[:ng, :ng] = 2 * np.pi * hfs(Jg, I, Ag)
        Hf[ng:, ng:] = 2 * np.pi * hfs(Jm, I, Am)
    U = expm(-1j * (0.5 * Om * H + Hf) * (area / Om))
    rho0 = np.zeros_like(H)
    rho0[:ng, :ng] = np.kron(rho_e, np.eye(nI) / nI)
    rho = U @ rho0 @ U.conj().T
    return float(np.real(np.trace(rho[ng:, ng:])))


if __name__ == "__main__":
    R = {}
    for (Jg, Jm, I) in [(1, 2, 0.5), (4, 5, 3.5)]:
        for case in ["stretched", "pi_q0"]:
            rows = {}
            for r in [1, 3, 10, 30, 100, 1000, 1e5]:
                rows[str(r)] = dict(Pm_I0=run(Jg, Jm, 0, case, r), Pm_Igt0=run(Jg, Jm, I, case, r),
                                    Pm_Igt0_impulsive=run(Jg, Jm, I, case, r, hfs_on=False))
            R[f"({Jg},{Jm},{I}) {case}"] = rows
            print(f"({Jg},{Jm},{I}) {case}")
            for r, v in rows.items():
                print(f"   Om/A_g={float(r):>8.0f}  Pm(I=0)={v['Pm_I0']:.4f}  Pm(I>0, H_hfs on)={v['Pm_Igt0']:.4f}  impulsive={v['Pm_Igt0_impulsive']:.4f}")
    json.dump(R, open("results_fullM.json", "w"), indent=1)
