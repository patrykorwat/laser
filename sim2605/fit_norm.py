"""Find the coupling normalization that reproduces Table I of arXiv:2605.00959.

Paper: 'a pulse calibrated to area pi on the root-mean-square coupling'.
Try U1 = exp(-i (pi/2) * alpha * C) and find alpha per system; compare with
candidate definitions of 1/c_rms.
"""
import numpy as np
from scipy.optimize import brentq
from sim import System, TABLE_I, parse


def Pm_scaled(s, alpha, area=np.pi):
    V = alpha * s.V
    from scipy.linalg import expm
    U1 = expm(-1j * (area / 2.0) * V)
    rho1 = U1 @ s.rho0 @ U1.conj().T
    D = np.diag(np.diag(rho1))
    A = U1 @ s.P_m @ U1.conj().T
    return float(np.real(np.trace(A @ D)))


for Jg, Jm, I, dim, Pm_paper in TABLE_I:
    s = System(parse(Jg), parse(Jm), parse(I))
    C = s.C
    c2 = C ** 2
    nch = s.n_channels
    # candidate rms definitions
    rms_flat = np.sqrt(c2.sum() / nch)                      # rms over channels
    w = np.array([float(2 * F + 1) for F in s.Fg]); w /= w.sum()
    rms_thermal = np.sqrt(np.sum(w[:, None] * c2) / 1.0)    # thermally weighted mean c^2
    row_norms = np.sqrt(c2.sum(axis=1))                      # per-ground-level norm
    # required alpha to match paper
    f = lambda a: Pm_scaled(s, a) - Pm_paper
    # scan for bracket
    alphas = np.linspace(0.05, 4.0, 400)
    vals = [Pm_scaled(s, a) for a in alphas]
    roots = []
    for i in range(len(alphas) - 1):
        if vals[i] - Pm_paper == 0 or (vals[i] - Pm_paper) * (vals[i + 1] - Pm_paper) < 0:
            roots.append(brentq(f, alphas[i], alphas[i + 1]))
    print(f"Jg={Jg} Jm={Jm} I={I}: Pm_paper={Pm_paper:.3f}  1/rms_flat={1/rms_flat:.4f} "
          f"1/sqrt(rms_thermal)={1/rms_thermal:.4f}  row_norms={np.round(row_norms,3)}")
    print(f"    required alpha roots: {[round(r,4) for r in roots]}  max Pm over alpha: {max(vals):.4f} at alpha={alphas[int(np.argmax(vals))]:.3f}")
