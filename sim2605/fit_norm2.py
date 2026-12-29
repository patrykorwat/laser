"""Evaluate Pm_dephased at candidate normalizations and compare with Table I."""
import numpy as np
from scipy.linalg import expm
from sim import System, TABLE_I, parse


def Pm_scaled(s, alpha, area=np.pi):
    V = alpha * s.V
    U1 = expm(-1j * (area / 2.0) * V)
    rho1 = U1 @ s.rho0 @ U1.conj().T
    D = np.diag(np.diag(rho1))
    A = U1 @ s.P_m @ U1.conj().T
    return float(np.real(np.trace(A @ D)))


print(f"{'sys':>14} {'paper':>6} | {'raw':>6} {'1/rms_ch':>8} {'1/rms_all':>9} {'1/rms_th':>8} {'1/rms_w':>8}")
for Jg, Jm, I, dim, Pm_paper in TABLE_I:
    s = System(parse(Jg), parse(Jm), parse(I))
    C = s.C
    c2 = C ** 2
    nch = s.n_channels
    w = np.array([float(2 * F + 1) for F in s.Fg]); w /= w.sum()
    rms_ch = np.sqrt(c2.sum() / nch)                    # over nonzero channels
    rms_all = np.sqrt(c2.sum() / (s.ng * s.nm))          # over all F,F' incl. zeros
    rms_th = np.sqrt(np.sum(w[:, None] * c2))            # thermal-weighted
    # rms over ground levels of row norms (equal weights)
    rms_w = np.sqrt(np.mean(c2.sum(axis=1)))
    row = f"{Jg},{Jm},{I}"
    print(f"{row:>14} {Pm_paper:6.3f} | {Pm_scaled(s,1.0):6.3f} {Pm_scaled(s,1/rms_ch):8.4f} "
          f"{Pm_scaled(s,1/rms_all):9.4f} {Pm_scaled(s,1/rms_th):8.4f} {Pm_scaled(s,1/rms_w):8.4f}")
