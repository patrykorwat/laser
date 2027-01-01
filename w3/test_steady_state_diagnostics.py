"""Diagnostic tests for w3/cpt_steady.steady_state (issue #48, P1).

Rule: test FIRST, code change SECOND. The Liouvillian superoperator is built in COLUMN-major
vec convention (kron(I,H)-kron(H.T,I), kron(L.conj(),L)) and the solution is reshaped with
order="F" (the pre-fix C-order gave the transpose). Six tests, on the small demo systems
(cheap lstsq, no heavy compute):
  1. reshape C-order == reshape F-order transpose (the convention mismatch, quantified)
  2. residual ||L vec(rho)||, trace=1, Hermiticity, PSD of the PRODUCTION steady_state return
  3. Pm / S_ss invariance under the transpose (diagonal projector) — reported numbers unaffected
  4. dark states from ker(C^T) are exactly stationary (||L vec(rho_dark)|| ~ 0); SVD nullity of
     Lv is printed as diagnostic only, not asserted
  5. dynamics from the physical rho0 converge to the stationary Pm by t ~ 1e6 ns (slow CPT
     pumping at the demo Gamma)
  6. run_all() agrees with the committed results_w3.json: exact for ng=nm rows and Pm(I=0);
     dark-state rows asserted only as suppressed below 1e-9 (lstsq floor is LAPACK-dependent,
     so S_ss digits for those rows are not portable and must not be quoted)

Run: python3 w3/test_steady_state_diagnostics.py
"""
import os
import sys
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "sim2605"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w2"))

import cpt_steady as cs
from sim import System


def liouvillian(s, Om_GHz, Gamma):
    """Rebuild Lv exactly as steady_state does, and return (Lv, d, Pm)."""
    d = s.dim
    H = 0.5 * 2 * np.pi * Om_GHz * s.V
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
    return Lv, d, s.P_m


def solve(s, Om_GHz=50.0, Gamma=1e-3):
    """lstsq solution of the steady-state system, exactly as in cpt_steady.steady_state."""
    Lv, d, Pm = liouvillian(s, Om_GHz, Gamma)
    tr = np.zeros((1, d * d), dtype=complex)
    for i in range(d):
        tr[0, i * d + i] = 1.0
    A = np.vstack([Lv, tr])
    b = np.zeros(d * d + 1, dtype=complex); b[-1] = 1.0
    x = np.linalg.lstsq(A, b, rcond=None)[0]
    return Lv, d, Pm, x


class TestVectorizationDiagnostics(unittest.TestCase):
    SYSTEMS = [(1, 2, 0.5), (3, 2, 2.5), (4, 5, 3.5)]   # includes ng>nm (dark states) and ng=nm

    def test_reshape_conventions_differ_by_transpose(self):
        for Jg, Jm, I in self.SYSTEMS:
            _, d, _, x = solve(System(Jg, Jm, I))
            rho_C = x.reshape(d, d)                  # current code (C-order)
            rho_F = x.reshape(d, d, order="F")       # column-major convention
            np.testing.assert_allclose(rho_C, rho_F.T, atol=1e-12,
                                       err_msg=f"({Jg},{Jm},{I}): C-reshape is not F-reshape.T")

    def test_stationary_residual_and_physicality_of_production_return(self):
        # use the PRODUCTION function cs.steady_state (symmetrized, F-order reshape),
        # then check the residual of the RETURNED matrix vectorized in the same F-order
        for Jg, Jm, I in self.SYSTEMS:
            s = System(Jg, Jm, I)
            Lv, d, Pm, _ = solve(s)
            rho = cs.steady_state(s, 50.0, 1e-3)          # production return value
            res = float(np.linalg.norm(Lv @ rho.ravel(order="F")))
            self.assertLess(res, 1e-8, f"({Jg},{Jm},{I}): residual of returned rho {res:.2e}")
            self.assertAlmostEqual(float(np.real(np.trace(rho))), 1.0, places=8)
            self.assertLess(float(np.abs(rho - rho.conj().T).max()), 1e-12, "not Hermitian")
            min_eig = float(np.linalg.eigvalsh(rho).min())
            self.assertGreater(min_eig, -1e-8, f"not PSD: min eig {min_eig:.2e}")

    def test_populations_transpose_invariant(self):
        for Jg, Jm, I in self.SYSTEMS:
            s = System(Jg, Jm, I)
            _, d, Pm, x = solve(s)
            rho_C = x.reshape(d, d)
            rho_F = x.reshape(d, d, order="F")
            p_C = float(np.real(np.trace(Pm @ rho_C)))
            p_F = float(np.real(np.trace(Pm @ rho_F)))
            self.assertAlmostEqual(p_C, p_F, places=12,
                                   msg=f"({Jg},{Jm},{I}): Pm depends on reshape convention!")

    def test_dark_states_are_exactly_stationary(self):
        # justified property: for ng>nm, I>0 the kernel of C^T gives dark states in g, and
        # each pure dark-state density matrix must be stationary: ||Lv vec(rho_dark)|| ~ 0.
        # (The SVD nullity of Lv is printed as diagnostic only — its value depends on how many
        # dark directions exist and on numerical rank tolerance, so it is not asserted.)
        for Jg, Jm, I in self.SYSTEMS:
            s = System(Jg, Jm, I)
            Lv, d, _, _ = solve(s)
            sv = np.linalg.svd(Lv, compute_uv=False)
            nullity = int(np.count_nonzero(sv < 1e-8 * sv[0]))
            print(f"  ({Jg},{Jm},{I}) ng={s.ng} nm={s.nm}: nullity(Lv) = {nullity} (diagnostic only)")
            if s.ng > s.nm and I > 0:
                rankC = np.linalg.matrix_rank(s.C)
                dark = np.linalg.svd(s.C.T)[2][rankC:].conj().T   # ng x k, kernel of C^T
                self.assertGreater(dark.shape[1], 0)
                for k in range(dark.shape[1]):
                    psi = dark[:, k]
                    rho = np.zeros((d, d), complex)
                    rho[:s.ng, :s.ng] = np.outer(psi, psi.conj())
                    res = float(np.linalg.norm(Lv @ rho.ravel(order="F")))
                    self.assertLess(res, 1e-8, f"({Jg},{Jm},{I}) dark state {k}: residual {res:.2e}")

    def test_dynamics_converge_toward_stationary_Pm(self):
        # propagate the physical initial state rho0 under Lv for a few decay times; Pm(t)
        # should approach the stationary Pm (dark-state pumping is the mechanism)
        from scipy.linalg import expm
        for Jg, Jm, I in [(3, 2, 2.5), (4, 5, 3.5)]:
            s = System(Jg, Jm, I)
            Lv, d, Pm, x = solve(s)
            rho_stat = x.reshape(d, d, order="F")
            p_stat = float(np.real(np.trace(Pm @ rho_stat)))
            # rho0: ground manifold, unpolarized nuclear spin (as in the W2/W3 convention)
            rho0 = np.zeros((d, d), dtype=complex)
            rho0[:s.ng, :s.ng] = np.eye(s.ng) / s.ng
            y = rho0.ravel(order="F")
            tau = 1e3  # Gamma = 1e-3 /ns -> tau = 1000 ns
            p_t = None
            for t in [tau, 1e4, 1e5, 1e6]:   # CPT pumping into dark states is slow at Gamma=1e-3/ns
                yt = expm(Lv * t) @ y
                rho_t = yt.reshape(d, d, order="F")
                p_t = float(np.real(np.trace(Pm @ rho_t)))
                print(f"    ({Jg},{Jm},{I}) t={t:.0e} ns: Pm(t)={p_t:.4e}")
            # asymptotic: by t=1e6 ns (~1000 tau) the dynamics must reach the stationary Pm
            # (dark-state systems: p_stat ~ 1e-10; ng=nm systems: p_stat = 0.5)
            self.assertLess(abs(p_t - p_stat), 1e-3,
                            f"({Jg},{Jm},{I}) t=1e6 ns: Pm(t)={p_t:.4e}, stationary Pm={p_stat:.2e}")


class TestCommittedResultsInvariantUnderFix(unittest.TestCase):
    """After the order='F' fix, run_all() must agree with the committed results_w3.json.

    NOTE: rows with dark states (ng>nm, I>0) have Pm(I>0) at the lstsq numerical floor
    (~1e-10), which is environment-dependent at that level (macOS vs ATX LAPACK can flip the
    sign of the floor value, changing S_ss = Pm_I0/max(Pm_Ipos,1e-12) by orders of magnitude).
    The robust contract is: Pm(I=0) and the ng=nm rows reproduce closely, and dark-state rows
    stay suppressed below 1e-9 in absolute value. S_ss for dark-state rows must be read as
    "suppressed", not as a number (see SCIENCE_ASSESSMENT.md / LIMITATIONS.md).
    """

    def test_run_all_agrees_with_committed_json(self):
        import json
        R = cs.run_all()["W3_cpt_steady"]
        committed = json.load(open(os.path.join(HERE, "results_w3.json")))["W3_cpt_steady"]
        self.assertEqual(len(R), len(committed))
        for new, old in zip(R, committed):
            for k in ("Jg", "Jm", "I", "ng", "nm"):
                self.assertEqual(new[k], old[k])
            self.assertAlmostEqual(new["Pm_I0"], old["Pm_I0"], places=6)
            if new["ng"] > new["nm"] and new["I"] > 0:
                # dark-state row: suppressed to the numerical floor in both runs
                self.assertLess(abs(new["Pm_Ipos"]), 1e-9, f"dark-state Pm not suppressed: {new}")
                self.assertLess(abs(old["Pm_Ipos"]), 1e-9)
            else:
                self.assertAlmostEqual(new["Pm_Ipos"], old["Pm_Ipos"], places=6)
                self.assertAlmostEqual(new["S_ss"], old["S_ss"], places=6)


if __name__ == "__main__":
    unittest.main(verbosity=2)
