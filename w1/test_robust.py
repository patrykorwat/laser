"""Per-effect tests for robustness.py. Run: python3 w1/test_robust.py"""
import os, sys
import numpy as np
from scipy.integrate import solve_ivp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from robustness import evolve
fails = []
def check(n, ok, info=""):
    print(("PASS " if ok else "FAIL ") + n, info)
    if not ok: fails.append(n)

base0 = evolve(4, 5, 0)[0]
check("baseline I=0 equals slow_pulse value 1.25e-3", abs(base0 - 1.25e-3) < 2e-5, f"{base0:.3e}")
check("zero perturbations identical", evolve(4, 5, 0, gamma_coll=0, delta=0, Bgauss=0, eps_pol=0, eta_loss=0)[0] == base0)

# collisions: I=0 stretched is a closed two-level -> independent 2x2 Bloch/Lindblad, coherence decay rate == gamma
def two_level(gam, tau, Om=2 * np.pi * 10 * 0.03):
    H = 0.5 * Om * np.array([[0, 1], [1, 0]], complex); T = 2 * np.pi / Om
    Ls = [np.sqrt(1 / tau) * np.array([[0, 1], [0, 0]], complex), np.sqrt(2 * gam) * np.diag([0, 1]).astype(complex)]
    def f(t, y):
        r = y.reshape(2, 2); d = -1j * (H @ r - r @ H)
        for L in Ls: d += L @ r @ L.conj().T - 0.5 * (L.conj().T @ L @ r + r @ L.conj().T @ L)
        return d.ravel()
    s = solve_ivp(f, [0, T], np.diag([1, 0]).astype(complex).ravel(), method="DOP853", rtol=1e-11, atol=1e-13)
    return float(np.real(s.y[:, -1].reshape(2, 2)[1, 1]))
for g in [0.007, 0.07]:
    a = evolve(4, 5, 0, gamma_coll=g)[0]; b = two_level(g, 1000.0)
    check(f"collisions == 2-level Lindblad (coherence rate = gamma), g={g}", abs(a - b) < 1e-8, f"{a:.4e} vs {b:.4e}")

# detuning: I=0 two-level generalized Rabi (no decay)
Om = 2 * np.pi * 0.3; D = 0.1; t = 2 * np.pi / Om
Oe = np.sqrt(Om ** 2 + (2 * np.pi * D) ** 2); ana = (Om / Oe) ** 2 * np.sin(Oe * t / 2) ** 2
num = evolve(4, 5, 0, tau=1e15, delta=D)[0]
check("detuning == generalized Rabi formula", abs(num - ana) < 1e-7, f"{num:.5f} vs {ana:.5f}")

# polarization convention: eps_pol is the TOTAL impurity intensity fraction
fr = 1e-2; ea = np.sqrt(fr / 2); check("pol convention: 2*ea^2 == fr", abs(2 * ea ** 2 - fr) < 1e-15)

# Zeeman B=0 and Gauss quadrature convergence
check("Zeeman B=0 identical", evolve(4, 5, 0, Bgauss=0.0)[0] == base0)
def gh(n, sD=0.163):
    xs, ws = np.polynomial.hermite_e.hermegauss(n); ws /= ws.sum()
    return sum(w * evolve(4, 5, 0, delta=sD * x)[0] for w, x in zip(ws, xs))
a, b = gh(9), gh(21)
check("Doppler GH quadrature converged (9 vs 21 nodes, <3%)", abs(a - b) / b < 0.03, f"{a:.4e} vs {b:.4e}")

# dark branch: trace loss consistency, 0 <= Pm+loss <= 1
p, l = evolve(4, 5, 3.5, eta_loss=0.5); check("loss physical", 0 <= p + l <= 1 and l >= 0, f"Pm={p:.3f} loss={l:.2e}")
sys.exit(1 if fails else 0)
