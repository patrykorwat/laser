"""Verification of the theses of arXiv:2605.00959 by direct simulation.

Outputs: results.json + figures in figs/.
"""
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sim import System, TABLE_I, parse

R = {}  # results

# ---------- T1: Table I (impulsive dephased limit, pi pulse on rms coupling) ----------
print("== T1: Table I reproduction ==")
t1 = []
for Jg, Jm, I, dim, Pm_paper in TABLE_I:
    s = System(parse(Jg), parse(Jm), parse(I))
    Pm = s.Pm_dephased(np.pi)
    t1.append(dict(Jg=str(Jg), Jm=str(Jm), I=str(I), dim=s.dim, dim_paper=dim,
                   n_channels=s.n_channels, Pm_sim=round(Pm, 4), Pm_paper=Pm_paper,
                   diff=round(Pm - Pm_paper, 4)))
    print(f"  {str(Jg):>4},{str(Jm):>4},{str(I):>4}  dim {s.dim}=={dim}  nch {s.n_channels}  "
          f"Pm {Pm:.4f} vs {Pm_paper:.3f}  diff {Pm-Pm_paper:+.4f}")
R["table_I"] = t1

# ---------- T2: I=0 -> Pm == 0 exactly, all Om, tau ----------
print("== T2: I=0 exact echo ==")
s0 = System(4, 5, 0)
mx_paper = mx_full = 0.0
for Om in [0.5, 2, 10, 50, 500, 5000]:
    for tau in [0.0, 0.3, 1.0, 8.0, 50.0]:
        p, _ = s0.propagate(Om, tau, model="paper")
        f, _ = s0.propagate(Om, tau, model="full")
        mx_paper = max(mx_paper, abs(p)); mx_full = max(mx_full, abs(f))
print(f"  max |Pm| paper-model: {mx_paper:.2e}   full-model: {mx_full:.2e}   (C={s0.C.ravel()})")
R["I0_max_Pm"] = {"paper": mx_paper, "full": mx_full, "C_I0": float(s0.C[0, 0])}

# ---------- T3: Fig. 2a -- Pm vs tau at Om/2pi = 50 GHz, A_HF/2pi = 1 GHz ----------
print("== T3: Pm vs tau (Jg=4,Jm=5) ==")
A_HF = 1.0  # GHz (scale of the hyperfine spread)
# incommensurate hyperfine spectrum: different A in the two manifolds + small quadrupole terms
s = System(4, 5, 3.5, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)
s0b = System(4, 5, 0, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)
taus = np.linspace(0, 20, 401)
Pm_tau, Pm0_tau = [], []
for t in taus:
    p, _ = s.propagate(50.0, t, model="full")
    p0, _ = s0b.propagate(50.0, t, model="full")
    Pm_tau.append(p); Pm0_tau.append(p0)
Pm_tau = np.array(Pm_tau); Pm0_tau = np.array(Pm0_tau)
deph = s.Pm_dephased(np.pi)
print(f"  dephased limit Pm = {deph:.4f}; Pm(tau=8ns) = {np.interp(8.0, taus, Pm_tau):.4f}; "
      f"Pm(tau=20ns) = {Pm_tau[-1]:.4f}; max Pm = {Pm_tau.max():.4f} at tau={taus[np.argmax(Pm_tau)]:.2f} ns; "
      f"max |Pm(I=0)| = {np.abs(Pm0_tau).max():.2e}")
R["fig2a"] = dict(A_HF_GHz=A_HF, Om_GHz=50.0, Pm_dephased=deph,
                  Pm_tau_8ns=float(np.interp(8.0, taus, Pm_tau)),
                  Pm_tau_20ns=float(Pm_tau[-1]), Pm_max=float(Pm_tau.max()),
                  tau_at_max=float(taus[np.argmax(Pm_tau)]),
                  I0_max=float(np.abs(Pm0_tau).max()),
                  taus=taus.tolist(), Pm_tau=Pm_tau.tolist())
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(taus, Pm_tau, label="I=7/2 (sim)")
ax.axhline(deph, ls="--", c="k", label=f"dephased limit {deph:.3f}")
ax.axhline(0.444, ls=":", c="r", label="paper 0.444")
ax.set_xlabel("dark time $\\tau$ [ns]"); ax.set_ylabel("$P_m$")
ax.set_title("Fig. 2a reproduction: $J_g=4, J_m=5, I=7/2$, $\\Omega/2\\pi=50$ GHz")
ax.legend(); fig.tight_layout(); fig.savefig("figs/fig2a.png", dpi=110)

# ---------- T4: Fig. 2b -- tau-averaged Pm vs Om ----------
print("== T4: tau-averaged Pm vs Om (full model: H_free during pulse) ==")
Oms = np.geomspace(0.5, 5000, 25)  # GHz
taus_av = np.linspace(4.0, 30.0, 40)
avg = []
for Om in Oms:
    vals = [s.propagate(Om, t, model="full")[0] for t in taus_av]
    avg.append(np.mean(vals))
avg = np.array(avg)
avg_paper = []
for Om in Oms:
    vals = [s.propagate(Om, t, model="paper")[0] for t in taus_av]
    avg_paper.append(np.mean(vals))
avg_paper = np.array(avg_paper)
print("  Om/A_HF:", np.round(Oms / A_HF, 1))
print("  full avg Pm:", np.round(avg, 4))
print("  paper avg Pm (should be flat):", np.round(avg_paper, 4))
R["fig2b"] = dict(Om_GHz=Oms.tolist(), avg_full=avg.tolist(), avg_paper=avg_paper.tolist(),
                  A_HF_GHz=A_HF, dephased=deph)
fig, ax = plt.subplots(figsize=(6, 4))
ax.semilogx(Oms / A_HF, avg, "o-", label="full model (H_free in pulse), tau-avg")
ax.semilogx(Oms / A_HF, avg_paper, "s--", label="paper split model (flat by construction)")
ax.axhline(deph, ls="--", c="k")
ax.axvspan(0, 10, alpha=0.15, color="gray", label="$\\Omega<10 A_{HF}$")
ax.set_xlabel("$\\Omega/A_{HF}$"); ax.set_ylabel("$\\tau$-averaged $P_m$")
ax.set_title("Fig. 2b reproduction: $J_g=4,J_m=5,I=7/2$")
ax.legend(); fig.tight_layout(); fig.savefig("figs/fig2b.png", dpi=110)

# ---------- T5: grid scan over (Jg, Jm, I) ----------
print("== T5: Pm grid scan (dephased limit) ==")
grid = []
Is = [0.5, 1.5, 2.5, 3.5, 4.5]
for Jg in [1, 1.5, 2, 2.5, 3, 4, 5, 6]:
    for dJ in [-1, 0, 1]:
        Jm = Jg + dJ
        if Jm < 0.5:
            continue
        for I in Is:
            s = System(Jg, Jm, I)
            if s.n_channels == 0:
                continue
            Pm = s.Pm_dephased(np.pi)
            grid.append(dict(Jg=Jg, Jm=Jm, I=I, Pm=round(Pm, 4), nch=s.n_channels))
Pms = [g["Pm"] for g in grid if g["I"] > 0]
R["grid"] = grid
R["grid_summary"] = dict(min=min(Pms), max=max(Pms), n=len(Pms),
                         min_by_I={str(I): min(g["Pm"] for g in grid if g["I"] == I and g["Pm"] > 0 or g["I"] == I) for I in Is})
print(f"  I>0 range: [{min(Pms):.3f}, {max(Pms):.3f}], n={len(Pms)}")
for I in Is:
    vals = [g["Pm"] for g in grid if g["I"] == I]
    print(f"  I={I}: min {min(vals):.3f} max {max(vals):.3f} mean {np.mean(vals):.3f}")

# ---------- T6: enrichment, Eq. (2) and Eq. (3) ----------
print("== T6: enrichment ==")
kB = 1.380649e-23
T = 300.0
m_UF6 = 352e-3 / 6.02214076e23      # kg
mu = m_UF6 / 2
vrel = np.sqrt(8 * kB * T / (np.pi * mu))
sigma_kin = np.pi * (6e-10) ** 2     # ~6 Angstrom diameter -> kinetic-ish cross section
tau_dark = 8e-9                       # ns-scale dark interval used in the paper
Pm_eo = 0.444                         # 235U row

def Pcoll(P_pa, sigma=sigma_kin, tau=tau_dark):
    n = P_pa / (kB * T)
    return n * sigma * vrel * tau

def xp(S, xf):
    return S * xf / ((S - 1) * xf + 1)

xf = 0.007
# required S for xp >= 0.9
from scipy.optimize import brentq
S_req = brentq(lambda S: xp(S, xf) - 0.9, 2, 1e7)
Pcoll_req = Pm_eo / S_req
n_req = Pcoll_req / (sigma_kin * vrel * tau_dark)
P_req = n_req * kB * T
print(f"  vrel={vrel:.1f} m/s, sigma_kin={sigma_kin:.2e} m^2")
print(f"  S required for xp>=0.9 from xf=0.7%: {S_req:.0f}")
print(f"  -> required Pcoll <= {Pcoll_req:.2e}, i.e. P <= {P_req:.3f} Pa = {P_req/133.322:.4f} torr (sigma=kinetic, tau=8ns)")
for P_torr in [1000, 100, 10, 3, 1, 0.1, 0.01, 0.007]:
    P_pa = P_torr * 133.322
    pc = Pcoll(P_pa)
    S = Pm_eo / pc
    print(f"  P={P_torr:7.3f} torr: Pcoll={pc:.2e}  S={S:9.1f}  xp={xp(S, xf)*100:6.2f}%")
# the paper's arithmetic claim: delta Om/Om ~ 2BR/Dint < 1e-5 for B=0.01 cm-1, Dint=1e4 cm-1, R=100
ratio = 2 * 0.01 * 100 / 1e4
print(f"  2BR/Delta_int at R=100: {ratio:.2e}  (paper claims < 1e-5)")
R["enrichment"] = dict(vrel=vrel, sigma_kin=sigma_kin, tau_dark=tau_dark, xf=xf,
                       S_required=float(S_req), Pcoll_required=float(Pcoll_req),
                       P_required_Pa=float(P_req), P_required_torr=float(P_req / 133.322),
                       scan=[dict(P_torr=p, Pcoll=Pcoll(p * 133.322), S=Pm_eo / Pcoll(p * 133.322),
                                  xp=xp(Pm_eo / Pcoll(p * 133.322), xf)) for p in [1000, 100, 10, 3, 1, 0.1, 0.01, 0.007]],
                       rot_ratio_2BR_Dint=float(ratio))

with open("results.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results.json")
