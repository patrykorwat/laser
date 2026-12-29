"""Item 6 simulated: separation step after the W1 2*pi pulse.

HISTORICAL / F-ONLY: this uses sim2605.sim.System, the scalar F-only reduced model.
results_separation.json is kept as the F-only reference; the full-M chain is in
separation_fullM.py -> results_separation_fullM.json. Do not mix the two.

Model: after the single 2*pi pulse, the m-manifold population of I>0 is separated by a
second broadband pulse that ionizes m (rate k_ion = sigma_ion * I_sep / hbar*w) or
dissociates it; the I=0 population stays in g. During the delay t_d the m state decays
(spontaneous, rate 1/tau) and collisions dephase (rate 1/tau_coll). We compute the
collected product fraction and purity xp for both isotopologues with a rate-equation /
density-matrix model, and scan t_d, sigma_ion, tau.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')  # sim2605/ (sim.py, wigner.py)
sys.path.insert(0, ROOT)   # sim2605 root (sim.py, wigner.py)
os.chdir(HERE)             # outputs land next to this script

import json
import numpy as np
from scipy.linalg import expm
from sim import System

R = {}

def Pm_single(s, area=2 * np.pi):
    U = expm(-1j * (area / 2.0) * s.V)
    rho = U @ s.rho0 @ U.conj().T
    return float(np.real(np.trace(s.P_m @ rho)))

def run_separation(Pm0, t_delay_ns, tau_life_ns, k_ion_per_ns, coll_rate_per_ns=0.0):
    """Rate model on the m population p: during the delay p decays spontaneously
    (1/tau_life) and is lost/dephased by collisions (coll_rate = n*sigma*v);
    during the 1 ns separation pulse a fraction (1-exp(-k_ion*t_sep)) is ionized.
    Returns (collected_fraction_of_initial_m, surviving_fraction)."""
    t_sep = 1.0
    loss = np.exp(-t_delay_ns * (1.0 / tau_life_ns + coll_rate_per_ns))
    p = Pm0 * loss
    collected = p * (1 - np.exp(-k_ion_per_ns * t_sep))
    return collected, p


# ---------- TWO SEPARATE MODEL CASES (do not mix) ----------
# Case U-model: abstract U-like system (Jg,Jm,I)=(4,5,7/2), feed xf = 0.007 (natural U)
s_eo = System(4, 5, 3.5)
s_i0 = System(4, 5, 0)
pm_eo_U = Pm_single(s_eo)
pm_i0_U = Pm_single(s_i0)
resid_i0 = float(np.sin(0.01 / 2) ** 2)   # area jitter 0.01 rad
print(f"[U-model case 4,5,7/2] after 2pi: Pm(I>0)={pm_eo_U:.4f}, Pm(I=0)={pm_i0_U:.2e}, resid(area 0.01)={resid_i0:.2e}")

# Case FeH-model: (3.5,4.5,1/2) from mol_pipeline, feed xf = 0.02119 (natural 57Fe)
s_eo_F = System(3.5, 4.5, 0.5)
pm_eo_F = Pm_single(s_eo_F)
print(f"[FeH-model case 3.5,4.5,1/2] after 2pi: Pm(I>0)={pm_eo_F:.4f}")

kB = 1.380649e-23; T = 300.0
vrel = 190.0; sig = np.pi * (6e-10) ** 2
c = 3e8; hbar = 1.055e-34
w = 2 * np.pi * c / 800e-9
SIGMA_ION = 1e-21   # ASSUMPTION (m^2), not computed/measured — flagged
k_ion = {I: SIGMA_ION * (I * 1e4) / (hbar * w) * 1e-9 for I in [1e8, 1e9, 1e10]}  # per ns

def xp_from(S, xf):
    return S * xf / ((S - 1) * xf + 1)

rows = []
for case, pm_eo, xf in [("U-model(4,5,7/2)", pm_eo_U, 0.007), ("FeH-model(3.5,4.5,1/2)", pm_eo_F, 0.02119)]:
    for P_torr in [1.0, 3.0, 10.0]:
        n = P_torr * 133.322 / (kB * T)
        coll = n * sig * vrel * 1e-9          # collision rate per ns during delay
        for tau_life_ns in [1e3, 1e6, 1e9]:
            for t_delay_ns in [1, 10, 100]:
                for I_sep in [1e8, 1e9, 1e10]:
                    col_eo, surv_eo = run_separation(pm_eo, t_delay_ns, tau_life_ns, k_ion[I_sep], coll)
                    col_i0, _ = run_separation(resid_i0, t_delay_ns, tau_life_ns, k_ion[I_sep], coll)
                    S = col_eo / col_i0 if col_i0 > 0 else np.inf
                    rows.append(dict(case=case, P_torr=P_torr, tau_life_ns=tau_life_ns,
                                     t_delay_ns=t_delay_ns, I_sep_Wcm2=I_sep,
                                     S=round(float(S), 1), xp=round(float(xp_from(S, xf)), 5),
                                     yield_eo=round(col_eo, 4),
                                     survival=round(surv_eo, 4)))
print("\nscan rows:", len(rows))
for r in rows:
    if r["I_sep_Wcm2"] == 1e9 and r["P_torr"] == 3.0 and r["case"].startswith("U-model"):
        print(f"  {r['case']} P={r['P_torr']} tau={r['tau_life_ns']:.0e} delay={r['t_delay_ns']}: "
              f"xp={r['xp']*100:.2f}% yield(I>0)={r['yield_eo']:.3f} survival={r['survival']:.3f}")
bestU = max((r for r in rows if r["case"].startswith("U-model")), key=lambda r: r["xp"])
bestF = max((r for r in rows if r["case"].startswith("FeH")), key=lambda r: r["xp"])
print("best U-model:", bestU["xp"], " best FeH-model:", bestF["xp"])
R = dict(
    cases="U-model=(4,5,7/2), xf=0.007 (natural U) | FeH-model=(3.5,4.5,1/2), xf=0.02119 (natural 57Fe)",
    Pm_after_2pi={"U-model": pm_eo_U, "FeH-model": pm_eo_F},
    resid_i0_area_0p01=resid_i0,
    sigma_ion_assumed_m2=SIGMA_ION,
    k_ion_per_ns={str(k): v for k, v in k_ion.items()},
    scan=rows, best_U_model=bestU, best_FeH_model=bestF,
    lifetime_rule="tau_m > 100x delay for <1% loss")
with open("results_separation.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_separation.json")
