"""Analytic Lindblad benchmark: two-level system {g,e}, single decay channel L = sqrt(G)|g><e|.

Compares the solve_ivp Lindblad integration (same solver settings as robustness_w2.py)
against the exact solution:
    P_e(t) = P_e(0) exp(-G t)
    |rho_eg(t)| = |rho_eg(0)| exp(-G t / 2)
for two initial states. PASS if max deviation < 1e-6. Output: benchmark_results.json
"""
import os, json
import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)

G = 1.0 / 17.2          # 1/ns, tau = 17.2 ns (the FeH-TDA model value)
N = 2
e = np.array([0.0, 1.0]); g = np.array([1.0, 0.0])
L = np.sqrt(G) * np.outer(g, e)
Gam = L.conj().T @ L
Pm = np.outer(e, e)

def lindblad(rho0, T):
    def f(t, y):
        r = y.reshape(N, N)
        dr = -0.5 * (Gam @ r + r @ Gam) + L @ r @ L.conj().T   # H = 0
        return dr.ravel()
    sol = solve_ivp(f, [0, T], rho0.ravel(), method="DOP853", rtol=1e-9, atol=1e-11,
                    t_eval=np.linspace(0, T, 9))
    return sol.t, np.array([y.reshape(N, N) for y in sol.y.T])

R = {"benchmark": "two-level Lindblad decay vs analytic", "tau_ns": 1.0 / G,
     "solver": "DOP853 rtol=1e-9 atol=1e-11", "cases": {}}
ok = True
for name, rho0 in [("pure_excited", np.outer(e, e)),
                   ("coherent_superposition", 0.5 * np.outer(e + g, e + g))]:
    T = 3.0 / G
    ts, rs = lindblad(rho0.astype(complex), T)
    pe_num = np.real(np.array([np.trace(Pm @ r) for r in rs]))
    pe_ana = rho0[1, 1].real * np.exp(-G * ts)
    coh_num = np.abs(np.array([r[0, 1] for r in rs]))
    coh_ana = abs(rho0[0, 1]) * np.exp(-G * ts / 2)
    tr = np.array([np.trace(r) for r in rs])
    herm = max(np.max(np.abs(r - r.conj().T)) for r in rs)
    mineig = min(np.min(np.linalg.eigvalsh((r + r.conj().T) / 2)) for r in rs)
    dpe = float(np.max(np.abs(pe_num - pe_ana))); dcoh = float(np.max(np.abs(coh_num - coh_ana)))
    case_ok = dpe < 1e-6 and dcoh < 1e-6 and abs(tr - 1).max() < 1e-9 and herm < 1e-10 and mineig > -1e-9
    ok = ok and case_ok
    R["cases"][name] = dict(max_dPe=dpe, max_dCoh=dcoh, max_trace_dev=float(abs(tr - 1).max()),
                            herm=float(herm), min_eig=float(mineig), pass_=bool(case_ok))
    print(f"{name}: dPe={dpe:.2e} dCoh={dcoh:.2e} tr_dev={abs(tr-1).max():.1e} herm={herm:.1e} "
          f"min_eig={mineig:.1e} -> {'PASS' if case_ok else 'FAIL'}")
R["all_pass"] = bool(ok)
json.dump(R, open("benchmark_results.json", "w"), indent=1)
print("all_pass:", ok, "-> benchmark_results.json")
