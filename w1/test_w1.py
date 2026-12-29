"""Regression tests for the W1 models. Run: python3 w1/test_w1.py (from repo root). Exit code != 0 on failure."""
import os, sys
import numpy as np
from scipy.integrate import solve_ivp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import full_M_model as F
import slow_pulse_decay as S

fails = []
def check(name, ok, info=""):
    print(("PASS " if ok else "FAIL ") + name, info)
    if not ok: fails.append(name)

# 1. tau -> infinity: Lindblad solver must reproduce the exact unitary result (small system)
for (Jg, Jm, I) in [(1, 2, 0.5)]:
    for r in [3, 30]:
        pu = F.run(Jg, Jm, I, "stretched", r)
        pl, _ = S.run(Jg, Jm, I, r, 1e15)       # decay effectively off, ODE solver path
        check(f"lindblad(tau=1e15) == unitary, ({Jg},{Jm},{I}) Om/A={r}", abs(pu - pl) < 1e-8, f"{pu:.3e} vs {pl:.3e}")

# 2. I=0, no decay: exactly 0 (exact path), ODE path must be at the 1e-9 level or better with tight tolerance
p0, _ = S.run(1, 2, 0, 10, None); check("I=0 unitary exactly ~0", p0 < 1e-15, f"{p0:.2e}")
p0o, _ = S.run(1, 2, 0, 10, 1e15); check("I=0 ODE path < 1e-9 (numerical floor, NOT physics)", p0o < 1e-9, f"{p0o:.2e}")

# 3. convergence vs tolerance with decay
a, _ = S.run(1, 2, 0.5, 10, 17.2, rtol=1e-8, atol=1e-10)
b, _ = S.run(1, 2, 0.5, 10, 17.2, rtol=1e-11, atol=1e-13)
check("tolerance convergence (decay)", abs(a - b) < 1e-6, f"{a:.8f} vs {b:.8f}")

# 4. physicality of rho with decay
d = {}; S.run(1, 2, 0.5, 10, 17.2, diag=d)
check("trace=1, hermitian, PSD", d["trace_err"] < 1e-8 and d["herm_err"] < 1e-8 and d["min_eig"] > -1e-8, str(d))

# 5. stretched I=0 closed two-level: Pm = sin^2(delta/2) analytic for area error
for dl in [0.1, 0.3]:
    pm = F.run(4, 5, 0, "stretched", 1e5, area=2 * np.pi + dl)
    check(f"I=0 stretched analytic sin^2(d/2), d={dl}", abs(pm - np.sin(dl / 2) ** 2) < 1e-9, f"{pm:.3e}")

# 6. impulsive limit: I>0 equals I=0 (nuclear spin spectator)
a = F.run(4, 5, 3.5, "stretched", 1e5); check("impulsive: Pm(I>0) -> Pm(I=0)", a < 1e-4, f"{a:.2e}")
sys.exit(1 if fails else 0)
