"""Regression tests for the MAIN W1 system (Jg,Jm,I) = (4,5,7/2) — the U-like model case.

Covers what test_w1.py only did for (1,2,1/2): Lindblad solver convergence,
trace/Hermiticity/positivity, Lindblad-vs-unitary in the long-lifetime limit,
and a quadrupole(B)-with-decay scan point. Run: python3 w1/test_main_system.py
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
import slow_pulse_decay as S
from robustness import evolve

JG, JM, I = 4, 5, 3.5
ok = True

def check(name, cond, info=""):
    global ok
    ok = ok and cond
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}  {info}")

print("== main system (4,5,7/2) regression tests ==")
# 1. solver tolerance convergence (Lindblad, tau=17.2 ns decay)
a, _ = S.run(JG, JM, I, 10, 17.2, rtol=1e-8, atol=1e-10)
b, _ = S.run(JG, JM, I, 10, 17.2, rtol=1e-11, atol=1e-13)
d = abs(a - b)
check("solver convergence (DOP853 tol 1e-8 vs 1e-11)", d < 1e-6, f"|dPm|={d:.2e}")
# 2. diagnostics: trace, hermiticity, positivity
dg = {}
S.run(JG, JM, I, 10, 17.2, diag=dg)
check("trace preserved", abs(dg.get("trace_err", 1)) < 1e-10, f"{dg.get('trace_err'):.2e}")
check("hermiticity", dg.get("herm_err", 1) < 1e-10, f"{dg.get('herm_err'):.2e}")
check("positive semidefinite", dg.get("min_eig", -1) > -1e-9, f"min_eig={dg.get('min_eig'):.2e}")
# 3. Lindblad vs exact unitary in the long-lifetime limit (tau=1e9 ns ~ no decay)
u = S.run(JG, JM, I, 10, None)[0]   # unitary reference (tau_ns=None)
l, _ = S.run(JG, JM, I, 10, 1e9, rtol=1e-11, atol=1e-13)
check("Lindblad -> unitary for tau->inf", abs(l - u) < 1e-6, f"|dPm|={abs(l-u):.2e} (unitary {u:.6f})")
# 4. quadrupole B with decay, full-M robustness model: Bq/A = 0 vs 1 at Om/A=10, tau=1000 ns
r0 = evolve(JG, JM, I, Om_over_A=10, tau=1000.0, Bq_over_A=0.0)
r1 = evolve(JG, JM, I, Om_over_A=10, tau=1000.0, Bq_over_A=1.0)
check("quadrupole Bq=A with decay changes Pm(I>0) modestly", abs(r0[1] - r1[1]) / max(r0[1], 1e-12) < 0.5,
      f"Pm(I>0): Bq=0 {r0[1]:.4f} -> Bq=A {r1[1]:.4f}; Pm(I=0): {r0[0]:.2e} -> {r1[0]:.2e}")

R = dict(system=[JG, JM, I], solver_conv_diff=float(d), diag=dg, unitary_vs_lindblad_diff=float(abs(l - u)),
         quadrupole_decay=dict(Bq0=[float(r0[0]), float(r0[1])], Bq1=[float(r1[0]), float(r1[1])]), all_pass=bool(ok))
with open("results_test_main.json", "w") as f:
    json.dump(R, f, indent=1, default=float)
print("ALL PASS" if ok else "SOME FAILED", "-> results_test_main.json")
sys.exit(0 if ok else 1)
