"""Item 6 simulated: separation step after the W1 2*pi pulse.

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

def run_separation(s, Pm0_after_pulse, t_delay_ns, tau_life_ns, k_ion_per_ns):
    """Rate model on the m population p (scalar): during delay, p decays with 1/tau_life;
    during separation pulse (duration t_sep), ionization removes with rate k_ion.
    Returns fraction of initial m population that is ionized (collected)."""
    t_sep = 1.0  # ns separation pulse
    p = Pm0_after_pulse * np.exp(-t_delay_ns / tau_life_ns)      # survive the delay
    collected = p * (1 - np.exp(-k_ion_per_ns * t_sep))           # ionized fraction
    return collected

# --- get Pm after the W1 pulse ---
s_eo = System(4, 5, 3.5)     # I = 7/2 (235U-like)
s_i0 = System(4, 5, 0)       # I = 0
pm_eo = Pm_single(s_eo)
pm_i0 = Pm_single(s_i0)      # ~0 (plus area residual handled separately)
print(f"after 2pi pulse: Pm(I>0) = {pm_eo:.4f}, Pm(I=0) = {pm_i0:.2e}")

# residual I=0 from area jitter
sig_area = 0.01
resid_i0 = float(np.sin(sig_area / 2) ** 2)
print(f"I=0 residual from area jitter {sig_area} rad: {resid_i0:.2e}")

# separation laser: sigma_ion ~ 1e-17 cm^2 = 1e-21 m^2, intensity e.g. 1e9 W/cm^2 = 1e13 W/m^2
# k_ion = sigma * I / (hbar w), w ~ 2pi c / 800nm
c = 3e8; hbar = 1.055e-34
w = 2 * np.pi * c / 800e-9
k_ion = {}
for I_sep_Wcm2 in [1e8, 1e9, 1e10]:
    I_SI = I_sep_Wcm2 * 1e4
    sig_ion = 1e-21
    k_ion[I_sep_Wcm2] = sig_ion * I_SI / (hbar * w)   # per second
    # per ns:
print("k_ion [1/ns]:", {f"{k:.0e} W/cm2": round(v * 1e-9, 4) for k, v in k_ion.items()})

xf = 0.007
rows = []
for tau_life_ns in [1e3, 1e6, 1e9]:          # 1 us, 1 ms, 1 s metastable lifetime
    for t_delay_ns in [1, 10, 100]:
        for I_sep in [1e8, 1e9, 1e10]:
            k = k_ion[I_sep] * 1e-9              # per ns
            col_eo = run_separation(s_eo, pm_eo, t_delay_ns, tau_life_ns, k)
            col_i0 = run_separation(s_i0, resid_i0, t_delay_ns, tau_life_ns, k)
            # collected product enriched in I>0: xp = S xf / ((S-1) xf + 1), S = col_eo/col_i0
            S = col_eo / col_i0 if col_i0 > 0 else np.inf
            xp = S * xf / ((S - 1) * xf + 1) if np.isfinite(S) else 1.0
            rows.append(dict(tau_life_ns=tau_life_ns, t_delay_ns=t_delay_ns,
                             I_sep_Wcm2=I_sep, S=round(S, 1), xp=round(xp, 5),
                             col_eo=round(col_eo, 4), col_i0=float(f"{col_i0:.2e}")))
print("\n== separation scan (tau_life, delay, sep intensity) ==")
for r in rows:
    if r["I_sep_Wcm2"] == 1e9:
        print(f"  tau={r['tau_life_ns']:.0e} ns, delay={r['t_delay_ns']:3d} ns, I_sep=1e9: "
              f"collected I>0={r['col_eo']:.3f}, I=0={r['col_i0']:.1e}, S={r['S']:.0f}, xp={r['xp']*100:.2f}%")
# best-case summary
best = max(rows, key=lambda r: r["xp"])
print("best:", best)
R["separation"] = dict(Pm_eo_after_2pi=pm_eo, resid_i0_area=resid_i0,
                       k_ion_per_ns={str(k): v * 1e-9 for k, v in k_ion.items()},
                       scan=rows, best=best)

# also: decay loss during delay for m (item 6 lifetime requirement)
print("\n== required m-state lifetime for delay t_d (loss < 1%) ==")
for t_d in [1, 10, 100]:
    print(f"  delay {t_d} ns needs tau_life > {t_d/0.01:.0f} ns for <1% loss")
R["lifetime_requirement"] = {t_d: t_d / 0.01 for t_d in [1, 10, 100]}

with open("results_separation.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_separation.json")
