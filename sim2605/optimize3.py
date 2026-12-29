"""Optimal dark time with realistic hyperfine spread, and pressure ceiling vs spread."""
import json
import numpy as np
from sim import System

R = {}
kB = 1.380649e-23; T = 300.0
m_UF6 = 352e-3 / 6.02214076e23; mu = m_UF6 / 2
vrel = float(np.sqrt(8 * kB * T / (np.pi * mu)))
sigma = np.pi * (6e-10) ** 2
Om = 50.0
xf = 0.007
S_req = 1277.0  # xp >= 0.9

def Pcoll(P_pa, tau_ns):
    return P_pa / (kB * T) * sigma * vrel * tau_ns * 1e-9

def xp(S):
    return S * xf / ((S - 1) * xf + 1)

rows = []
for A in [0.01, 0.03, 0.1, 0.3, 1.0]:   # GHz hyperfine constant -> spread ~ 30*A GHz
    s = System(4, 5, 3.5, A_g=A, A_m=0.83 * A, B_g=0.013 * A, B_m=0.021 * A)
    deph = s.Pm_dephased(np.pi)
    taus = np.linspace(0.01, 200.0 / max(A, 0.01) * 0.1 + 20, 800)
    Pm = np.array([s.propagate(Om, t, model="full")[0] for t in taus])
    # windowed average (0.5 ns window) to avoid picking oscillation peaks
    w = np.maximum((taus[1] - taus[0]) * 0.5 / (taus[1] - taus[0]), 1)
    k = int(max(1, 0.25 / (taus[1] - taus[0])))  # ~0.25 ns half-window
    Pm_avg = np.convolve(Pm, np.ones(2 * k + 1) / (2 * k + 1), mode="same")
    idx = np.argmax(Pm_avg >= 0.95 * deph)
    tau_star = float(taus[idx])
    pm = float(Pm_avg[idx])
    pc_req = pm / S_req
    n_req = pc_req / (sigma * vrel * tau_star * 1e-9)
    P_pa = n_req * kB * T
    spread = 30 * A  # GHz approx
    rows.append(dict(A_GHz=A, spread_GHz=spread, tau_star_ns=tau_star, Pm_at_tau=pm,
                     dephased=deph, Pcoll_req=pc_req, P_max_torr=P_pa / 133.322))
    print(f"A={A:5.2f} GHz (spread~{spread:5.1f} GHz): dephased={deph:.4f}, tau*={tau_star:7.3f} ns, "
          f"Pm(tau*)={pm:.4f} -> P <= {P_pa/133.322:8.4f} torr for xp>=90%")
R["tau_star_vs_spread"] = rows

# combined optimization over (tau, theta) at spread ~1 GHz
A = 0.03
s = System(4, 5, 3.5, A_g=A, A_m=0.83 * A, B_g=0.013 * A, B_m=0.021 * A)
taus = np.linspace(0.05, 30, 300)
thetas = np.linspace(0.3, np.pi, 10)
best_rows = []
for P_torr in [3, 1, 0.5, 0.3, 0.1, 0.03]:
    P_pa = P_torr * 133.322
    best = (0, None, None)
    for th in thetas:
        Pm_arr = np.array([s.propagate(Om, t, pulse_area=th, model="full")[0] for t in taus])
        for t, pm in zip(taus, Pm_arr):
            pc = min(Pcoll(P_pa, t), 1.0)
            x = xp(pm / pc)
            if x > best[0]:
                best = (x, t, th)
    best_rows.append(dict(P_torr=P_torr, xp_max=round(best[0], 4), tau_ns=round(float(best[1]), 2),
                          theta=round(float(best[2]), 3)))
    print(f"P={P_torr:6.3f} torr: max xp={best[0]*100:6.2f}% at tau={best[1]:6.2f} ns, theta={best[2]:.2f}")
R["xp_vs_P_spread1GHz"] = best_rows

with open("results_opt3.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_opt3.json")
