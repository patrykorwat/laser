"""W1 slow-pulse regime: full M-resolved model + spontaneous decay (Lindblad) during the pulse.

Extends full_M_model.py: dρ/dt = -i[H,ρ] + Σ_q (L_q ρ L_q† - ½{L_q†L_q, ρ}),
L_q = sqrt(Γ) d_q^T ⊗ 1_I  (m -> g, CG branching, Σ rate = Γ per m state).
Stretched σ+ drive from |Jg, M=+Jg>, unpolarised nuclear spin, area 2π, A_g=30 MHz, A_m=25 MHz.
Reports Pm(I=0), Pm(I>0) at the end of the pulse and S = Pm(I>0)/Pm(I=0), xp for xf=0.007.
Output: results_slow.json
"""
import os, json
import numpy as np
from scipy.integrate import solve_ivp
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from full_M_model import hfs, dipole

XF = 0.007


def run(Jg, Jm, I, Om_over_A, tau_ns, Ag=0.03, Am=0.025, area=2 * np.pi):
    nI = int(round(2 * I + 1)); ng = int(round(2 * Jg + 1)) * nI; nm = int(round(2 * Jm + 1)) * nI
    N = ng + nm
    d1 = dipole(Jg, Jm, I, 1); c_ref = d1.max()
    H0 = np.zeros((N, N)); D = np.kron(d1 / c_ref, np.eye(nI))
    H0[ng:, :ng] = D; H0[:ng, ng:] = D.T
    Om = 2 * np.pi * Om_over_A * Ag
    Hf = np.zeros((N, N))
    if I > 0:
        Hf[:ng, :ng] = 2 * np.pi * hfs(Jg, I, Ag); Hf[ng:, ng:] = 2 * np.pi * hfs(Jm, I, Am)
    H = 0.5 * Om * H0 + Hf
    Ls = []
    if tau_ns is not None:
        G = 1.0 / tau_ns
        for q in (-1, 0, 1):
            dq = dipole(Jg, Jm, I, q)
            L = np.zeros((N, N)); L[:ng, ng:] = np.sqrt(G) * np.kron(dq.T, np.eye(nI))
            Ls.append(L)
    LdL = sum((L.conj().T @ L for L in Ls), np.zeros((N, N)))
    rho0 = np.zeros((N, N), complex)
    e = np.zeros((int(2 * Jg + 1),) * 2); e[0, 0] = 1
    rho0[:ng, :ng] = np.kron(e, np.eye(nI) / nI)

    def f(t, y):
        r = y.reshape(N, N)
        dr = -1j * (H @ r - r @ H) - 0.5 * (LdL @ r + r @ LdL)
        for L in Ls:
            dr += L @ r @ L.conj().T
        return dr.ravel()
    T = area / Om
    sol = solve_ivp(f, [0, T], rho0.ravel(), rtol=1e-8, atol=1e-10)
    r = sol.y[:, -1].reshape(N, N)
    return float(np.real(np.trace(r[ng:, ng:]))), T


if __name__ == "__main__":
    R = {}
    for (Jg, Jm, I) in [(1, 2, 0.5), (4, 5, 3.5)]:
        for tau in [None, 17.2, 1000.0]:
            key = f"({Jg},{Jm},{I}) tau_rad={tau}"
            rows = []
            for r in [1, 3, 10, 30, 100]:
                p1, T = run(Jg, Jm, I, r, tau); p0, _ = run(Jg, Jm, 0, r, tau)
                S = p1 / p0 if p0 > 1e-14 else float("inf")
                xp = S * XF / ((S - 1) * XF + 1) if np.isfinite(S) else 1.0
                rows.append(dict(Om_over_A=r, t_pulse_ns=T, Pm_I0=p0, Pm_Igt0=p1, S=S, xp=xp))
                print(f"{key:28s} Om/A={r:>4}  t_p={T:7.2f} ns  Pm(I=0)={p0:.2e}  Pm(I>0)={p1:.4f}  S={S:.3g}  xp={xp*100:.2f}%")
            R[key] = rows
    json.dump(R, open("results_slow.json", "w"), indent=1)
