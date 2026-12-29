"""Refined optimal-process analysis: tau* where Pm reaches 95/99% of dephased limit,
pressure required for xp>=90%, combined (tau, theta) optimization, and a check that
Pm(I=0)=0 for arbitrary pulse area theta (selectivity preserved).
"""
import json
import numpy as np
from sim import System

R = {}
kB = 1.380649e-23; T = 300.0
m_UF6 = 352e-3 / 6.02214076e23; mu = m_UF6 / 2
vrel = float(np.sqrt(8 * kB * T / (np.pi * mu)))
sigma = np.pi * (6e-10) ** 2

s = System(4, 5, 3.5, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)
Om = 50.0
taus = np.linspace(0.02, 10, 500)
Pm_tau = np.array([s.propagate(Om, t, model="full")[0] for t in taus])
deph = s.Pm_dephased(np.pi)
print(f"dephased limit {deph:.4f}")
for frac in [0.90, 0.95, 0.99]:
    idx = np.argmax(Pm_tau >= frac * deph)
    print(f"  Pm >= {frac:.0%} of dephased at tau >= {taus[idx]:.3f} ns (Pm={Pm_tau[idx]:.4f})")
    R[f"tau_{int(frac*100)}"] = float(taus[idx])

def Pcoll(P_pa, tau_ns):
    return P_pa / (kB * T) * sigma * vrel * tau_ns * 1e-9

def xp(S, xf=0.007):
    return S * xf / ((S - 1) * xf + 1)

S_req = 1277.0  # for xp >= 0.9 from 0.7%
print("== pressure required for xp>=90% (S>=1277) vs tau* ==")
rows = []
for frac, key in [(0.90, "tau_90"), (0.95, "tau_95"), (0.99, "tau_99")]:
    t = R[key]
    pm = float(np.interp(t, taus, Pm_tau))
    pc_req = pm / S_req
    n_req = pc_req / (sigma * vrel * t * 1e-9)
    P_pa = n_req * kB * T
    rows.append(dict(frac=frac, tau_ns=t, Pm=pm, Pcoll_req=pc_req, P_Pa=P_pa, P_torr=P_pa / 133.322))
    print(f"  tau={t:6.3f} ns: Pm={pm:.3f}  Pcoll<={pc_req:.2e}  -> P <= {P_pa:.3f} Pa = {P_pa/133.322:.4f} torr")
R["pressure_for_90pct"] = rows

# with optimal area theta* = 0.74 pi for (4,5,7/2)
print("== same but with optimal area theta* ~ 0.74 pi ==")
th = 2.327
Pm_tau_th = np.array([s.propagate(Om, t, pulse_area=th, model="full")[0] for t in taus])
deph_th = s.Pm_dephased(th)
print(f"  dephased limit at theta*: {deph_th:.4f}")
for frac in [0.95]:
    idx = np.argmax(Pm_tau_th >= frac * deph_th)
    t = taus[idx]; pm = Pm_tau_th[idx]
    pc_req = pm / S_req
    n_req = pc_req / (sigma * vrel * t * 1e-9)
    P_pa = n_req * kB * T
    print(f"  tau={t:.3f} ns: Pm={pm:.3f} -> P <= {P_pa/133.322:.4f} torr for xp>=90%")
    R["pressure_90pct_theta_opt"] = dict(tau_ns=float(t), Pm=float(pm), P_torr=float(P_pa / 133.322))

# selectivity check: Pm(I=0) == 0 for arbitrary area
print("== Pm(I=0) for arbitrary pulse area (must stay 0) ==")
s0 = System(4, 5, 0, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)
mx = 0.0
for th in np.linspace(0.1, 2 * np.pi, 20):
    for t in [0.5, 3.0, 8.0]:
        p, _ = s0.propagate(Om, t, pulse_area=th, model="full")
        mx = max(mx, abs(p))
print(f"  max |Pm(I=0)| over areas/taus: {mx:.2e}")
R["I0_area_scan_max"] = mx

# combined: max xp at fixed pressure over (tau, theta)
print("== max single-pass xp vs pressure, optimized over tau and theta (Jg=4,Jm=5,I=7/2) ==")
thetas = np.linspace(0.3, np.pi, 12)
best_rows = []
for P_torr in [3, 1, 0.3, 0.1, 0.03, 0.01]:
    P_pa = P_torr * 133.322
    best = (0, None, None)
    for th in thetas:
        Pm_arr = np.array([s.propagate(Om, t, pulse_area=th, model="full")[0] for t in taus])
        for t, pm in zip(taus, Pm_arr):
            pc = min(Pcoll(P_pa, t), 1.0)
            S = pm / pc
            x = xp(S)
            if x > best[0]:
                best = (x, t, th)
    best_rows.append(dict(P_torr=P_torr, xp_max=round(best[0], 4), tau_ns=round(float(best[1]), 3),
                          theta=round(float(best[2]), 3)))
    print(f"  P={P_torr:6.3f} torr: max xp={best[0]*100:6.2f}% at tau={best[1]:.2f} ns, theta={best[2]:.2f} rad")
R["xp_vs_P_optimized"] = best_rows

with open("results_opt2.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_opt2.json")
