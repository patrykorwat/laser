"""Independent cross-verification of the simulation.

Run with the venv python (.venv/bin/python) that has QuTiP:
  1. reproduce the paper's propagation WITH QuTiP (as the paper states it did)
     and compare with the scipy implementation in sim.py;
  2. internal consistency: unitarity, trace/hermiticity preservation,
     expm vs eigendecomposition;
  3. closed-form dephased limit vs explicit long-tau propagation.
"""
import numpy as np
from scipy.linalg import expm, eig
import qutip as qt
from sim import System

print("qutip", qt.__version__)
s = System(4, 5, 3.5, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)   # GHz constants
d = s.dim
ng = s.ng

# ---- build QuTiP objects exactly per the paper ----
Hd_q = qt.Qobj(0.5 * s.V)          # H_drive = (Om/2) V ; pulse area pi -> U1 = exp(-i pi Hd_q)
Hf_q = qt.Qobj(2 * np.pi * s.H_free)  # rad/ns
Pm_q = qt.Qobj(s.P_m)
rho0_q = qt.Qobj(s.rho0)

def pm_qutip(Om_GHz, tau_ns):
    Om = 2 * np.pi * Om_GHz
    tp = np.pi / Om
    U1 = (-1j * Hd_q * Om * tp).expm()
    Utau = (-1j * Hf_q * tau_ns).expm()
    U2 = U1.dag()
    rho = U2 * Utau * U1 * rho0_q * U1.dag() * Utau.dag() * U2.dag()
    return float(np.real((Pm_q * rho).tr()))

def pm_scipy(Om_GHz, tau_ns):
    p, _ = s.propagate(Om_GHz, tau_ns, model="paper")
    return p

print("\n== QuTiP (paper's tool) vs scipy sim.py ==")
mx = 0.0
for Om in [5, 20, 50, 200]:
    for tau in [0.5, 2, 8, 20]:
        a, b = pm_qutip(Om, tau), pm_scipy(Om, tau)
        mx = max(mx, abs(a - b))
        print(f"  Om/2pi={Om:4d} GHz tau={tau:5.1f} ns: qutip={a:.6f} scipy={b:.6f} diff={abs(a-b):.2e}")
print(f"  max |qutip - scipy| = {mx:.2e}")

# ---- internal consistency ----
print("\n== consistency checks ==")
U1 = expm(-1j * (np.pi / 2) * s.V)
print(f"  unitarity  ||U^dag U - I||      = {np.abs(U1.conj().T @ U1 - np.eye(d)).max():.2e}")
rho = U1 @ s.rho0 @ U1.conj().T
print(f"  trace preservation Tr rho       = {np.trace(rho).real:.15f}")
print(f"  hermiticity ||rho-rho^dag||     = {np.abs(rho - rho.conj().T).max():.2e}")
w, V = eig(s.V)
U_eig = V @ np.diag(np.exp(-1j * np.pi / 2 * w)) @ V.conj().T
print(f"  expm vs eigendecomposition       = {np.abs(U1 - U_eig).max():.2e}")

# ---- closed-form dephased limit vs explicit long-tau propagation ----
print("\n== dephased limit (closed form) vs long-tau propagation ==")
deph = s.Pm_dephased(np.pi)
print(f"  closed form: {deph:.6f}")
for tau in [50, 100, 200, 400]:
    p, _ = s.propagate(50.0, tau, model="full")
    print(f"  tau={tau:4d} ns full-model propagation: {p:.6f}  (diff {abs(p-deph):.2e})")
# tau-averaged over many random taus -> dephased limit
rng = np.random.default_rng(0)
taus = rng.uniform(20, 400, 200)
vals = [s.propagate(50.0, t, model="full")[0] for t in taus]
print(f"  avg over 200 random taus in [20,400] ns: {np.mean(vals):.6f} +- {np.std(vals)/np.sqrt(200):.2e}")
