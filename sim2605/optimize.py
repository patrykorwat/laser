"""More optimal process: (a) optimal pulse area, (b) optimal dark time vs collisional
floor, (c) best (Jg,Jm,I) choice, (d) closed-form vs propagated simulation cost.
"""
import json, time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sim import System, TABLE_I, parse

R = {}

# ---------- O1: pulse-area scan (dephased limit, normalized coupling) ----------
print("== O1: optimal pulse area theta (dephased limit) ==")
areas = np.linspace(0.05, 2 * np.pi, 628)
o1 = []
for Jg, Jm, I, dim, Pm_paper in TABLE_I:
    s = System(parse(Jg), parse(Jm), parse(I))
    vals = s.Pm_dephased_scan_area(areas)
    i = int(np.argmax(vals))
    o1.append(dict(Jg=str(Jg), Jm=str(Jm), I=str(I), Pm_pi=round(vals[int(np.argmin(abs(areas - np.pi)))], 4),
                   Pm_max=round(vals[i], 4), theta_opt=round(areas[i], 3),
                   theta_opt_over_pi=round(areas[i] / np.pi, 3)))
    print(f"  {str(Jg):>4},{str(Jm):>4},{str(I):>4}: Pm(pi)={vals[int(np.argmin(abs(areas-np.pi)))]:.4f} "
          f"-> max {vals[i]:.4f} at theta={areas[i]:.3f} rad ({areas[i]/np.pi:.2f} pi)")
R["area_opt"] = o1

# ---------- O2: tau* vs collisional floor for (4,5,7/2), Om/2pi=50 GHz ----------
print("== O2: optimal dark time tau vs Pcoll (Jg=4,Jm=5,I=7/2) ==")
kB = 1.380649e-23; T = 300.0
m_UF6 = 352e-3 / 6.02214076e23; mu = m_UF6 / 2
vrel = float(np.sqrt(8 * kB * T / (np.pi * mu)))
sigma = np.pi * (6e-10) ** 2
s = System(4, 5, 3.5, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)
taus = np.linspace(0.2, 30, 300)
Pm_tau = np.array([s.propagate(50.0, t, model="full")[0] for t in taus])

def Pcoll(P_pa, tau):
    return P_pa / (kB * T) * sigma * vrel * tau

def xp(S, xf=0.007):
    return S * xf / ((S - 1) * xf + 1)

o2 = []
for P_torr in [10, 3, 1, 0.3, 0.1, 0.03, 0.01]:
    P_pa = P_torr * 133.322
    best = None
    for t, pm in zip(taus, Pm_tau):
        pc = min(Pcoll(P_pa, t * 1e-9), 1.0)
        S = pm / pc if pc > 0 else np.inf
        x = xp(S)
        if best is None or x > best[2]:
            best = (t, pm, x, S)
    o2.append(dict(P_torr=P_torr, tau_opt_ns=round(best[0], 2), Pm_at_opt=round(best[1], 4),
                   xp_max=round(best[2], 4), S=round(best[3], 1)))
    print(f"  P={P_torr:6.3f} torr: tau*={best[0]:6.2f} ns  Pm={best[1]:.3f}  S={best[3]:8.1f}  xp={best[2]*100:6.2f}%")
R["tau_opt"] = o2
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(taus, Pm_tau)
ax.axhline(s.Pm_dephased(np.pi), ls="--", c="k")
ax.set_xlabel("$\\tau$ [ns]"); ax.set_ylabel("$P_m$"); ax.set_title("$P_m(\\tau)$ for choosing $\\tau^*$")
fig.tight_layout(); fig.savefig("figs/tau_scan.png", dpi=110)

# ---------- O3: best (Jg, Jm, I) over a wider grid ----------
print("== O3: best angular-momentum choices (dephased limit) ==")
grid = []
for Jg in [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 7]:
    for dJ in [-1, 0, 1]:
        Jm = Jg + dJ
        if Jm < 0.5: continue
        for I in [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5]:
            s = System(Jg, Jm, I)
            if s.n_channels == 0: continue
            grid.append((s.Pm_dephased(np.pi), Jg, Jm, I, s.n_channels))
grid.sort(reverse=True)
print("  top 12:")
for pm, Jg, Jm, I, nch in grid[:12]:
    print(f"    Pm={pm:.4f}  Jg={Jg} Jm={Jm} I={I} nch={nch}")
print("  bottom 5:")
for pm, Jg, Jm, I, nch in grid[-5:]:
    print(f"    Pm={pm:.4f}  Jg={Jg} Jm={Jm} I={I} nch={nch}")
R["grid_top"] = [dict(Pm=round(pm, 4), Jg=Jg, Jm=Jm, I=I, nch=nch) for pm, Jg, Jm, I, nch in grid[:20]]
R["grid_bottom"] = [dict(Pm=round(pm, 4), Jg=Jg, Jm=Jm, I=I, nch=nch) for pm, Jg, Jm, I, nch in grid[-5:]]

# ---------- O4: closed-form dephased limit vs full propagation cost ----------
print("== O4: simulation cost ==")
s = System(4, 5, 3.5)
t0 = time.perf_counter(); p_closed = s.Pm_dephased(np.pi); t1 = time.perf_counter()
t_closed = t1 - t0
t0 = time.perf_counter()
for t in np.linspace(0, 30, 300):
    s.propagate(50.0, t, model="full")
t1 = time.perf_counter()
t_prop = t1 - t0
print(f"  closed-form dephased Pm: {t_closed*1e3:.2f} ms -> {p_closed:.4f}")
print(f"  300-point propagation:    {t_prop*1e3:.1f} ms  (speedup x{t_prop/t_closed:.0f})")
R["bench"] = dict(closed_ms=t_closed * 1e3, prop300_ms=t_prop * 1e3, speedup=t_prop / t_closed)

with open("results_opt.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_opt.json")
