"""W1 separation step on the FULL M-resolved model (robustness.evolve, Lindblad with decay).

`separation_sim.py` uses the historical F-only scalar model (sim2605.sim.System) and its
results_separation.json is kept as a HISTORICAL F-only reference only. This script
recomputes the same separation scan with the full-M model at the robustness baseline
((4,5,7/2) vs (4,5,0), stretched sigma+, Omega/A_g = 10, tau = 1 us) plus an MC over
pulse-area jitter sigma = 0.01 rad, then applies the same rate-model separation step
(delay decay + collision loss + ionization during a 1 ns separation pulse).

Output: results_separation_fullM.json
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from robustness import evolve, XF

SIGMA_ION = 1e-21   # ASSUMPTION (m^2), not computed/measured — flagged in separation_sim.py too
kB = 1.380649e-23; T = 300.0
vrel = 190.0; sig = np.pi * (6e-10) ** 2
c = 3e8; hbar = 1.055e-34
w = 2 * np.pi * c / 800e-9
k_ion = {I: SIGMA_ION * (I * 1e4) / (hbar * w) * 1e-9 for I in [1e8, 1e9, 1e10]}  # per ns

RNG = np.random.default_rng(2605)
SIG_AREA = 0.01  # rad, area jitter

# MC over area jitter: Pm vs area = 2*pi + delta
N0, N1 = 96, 24
deltas = RNG.normal(0.0, SIG_AREA, max(N0, N1))
pm_i0 = np.array([evolve(4, 5, 0, area=2 * np.pi + d)[0] for d in deltas[:N0]])
pm_i1 = np.array([evolve(4, 5, 3.5, area=2 * np.pi + d)[0] for d in deltas[:N1]])
print(f"[full-M + area jitter sigma={SIG_AREA} rad] Pm(I=0): mean={pm_i0.mean():.3e} max={pm_i0.max():.3e}")
print(f"[full-M + area jitter] Pm(I>0): mean={pm_i1.mean():.4f} min={pm_i1.min():.4f} max={pm_i1.max():.4f}")

def run_separation(Pm0, t_delay_ns, tau_life_ns, k_ion_per_ns, coll_rate_per_ns=0.0):
    """Same rate model as separation_sim.py: delay decay + collisions, then ionization
    during a 1 ns separation pulse. Returns (collected_fraction_of_initial_m, surviving)."""
    t_sep = 1.0
    loss = np.exp(-t_delay_ns * (1.0 / tau_life_ns + coll_rate_per_ns))
    p = Pm0 * loss
    collected = p * (1 - np.exp(-k_ion_per_ns * t_sep))
    return collected, p

def xp_from(S, xf):
    return S * xf / ((S - 1) * xf + 1)

# MC over jitter: S and xp per sample, then mean
xf = XF
rows = []
for P_torr in [1.0, 3.0, 10.0]:
    n = P_torr * 133.322 / (kB * T)
    coll = n * sig * vrel * 1e-9
    for tau_life_ns in [1e3, 1e6, 1e9]:
        for t_delay_ns in [1, 10, 100]:
            for I_sep in [1e8, 1e9, 1e10]:
                s_samples = []
                for a, b in zip(pm_i1, pm_i0[:N1]):
                    col_eo, surv_eo = run_separation(a, t_delay_ns, tau_life_ns, k_ion[I_sep], coll)
                    col_i0, _ = run_separation(b, t_delay_ns, tau_life_ns, k_ion[I_sep], coll)
                    s_samples.append(col_eo / col_i0 if col_i0 > 0 else np.inf)
                S = float(np.mean(s_samples))
                col_eo, surv_eo = run_separation(float(pm_i1.mean()), t_delay_ns, tau_life_ns, k_ion[I_sep], coll)
                rows.append(dict(P_torr=P_torr, tau_life_ns=tau_life_ns, t_delay_ns=t_delay_ns,
                                 I_sep_Wcm2=I_sep, S=round(S, 1), xp=round(float(xp_from(S, xf)), 5),
                                 yield_eo=round(col_eo, 4), survival=round(surv_eo, 4)))

best = max(rows, key=lambda r: r["xp"])
for r in rows:
    if r["I_sep_Wcm2"] == 1e9 and r["P_torr"] == 3.0:
        print(f"  P={r['P_torr']} tau={r['tau_life_ns']:.0e} delay={r['t_delay_ns']}: xp={r['xp']*100:.2f}% yield={r['yield_eo']:.3f}")
print("best full-M chain:", best["xp"])

R = dict(
    model="full M-resolved Lindblad (robustness.evolve), stretched sigma+, (4,5,7/2) vs (4,5,0), Om/A_g=10, tau=1 us",
    note="results_separation.json (separation_sim.py, sim.System) is the HISTORICAL F-only scalar model — do not mix",
    area_jitter_sigma_rad=SIG_AREA, n_mc={"I0": N0, "Igt0": N1},
    Pm_I0_mean=float(pm_i0.mean()), Pm_I0_max=float(pm_i0.max()),
    Pm_Igt0_mean=float(pm_i1.mean()), Pm_Igt0_min=float(pm_i1.min()), Pm_Igt0_max=float(pm_i1.max()),
    sigma_ion_assumed_m2=SIGMA_ION,
    k_ion_per_ns={str(k): v for k, v in k_ion.items()},
    scan=rows, best=best,
    lifetime_rule="tau_m > 100x delay for <1% loss",
)
with open("results_separation_fullM.json", "w") as f:
    json.dump(R, f, indent=1)
print("saved results_separation_fullM.json")
