"""W1 continuation: does 'Pm(I=0)=0 exactly' survive beyond the scalar two-level model?

The paper's / sim2605 model is a reduced (F-only) model: one coupling per (F,F') channel, no
magnetic sublevels M, no polarization, no beam profile. For the *echo* (pi - tau - pi^dagger)
U2 U1 = 1 for I=0 for ANY per-M Rabi frequency, so the model is harmless there. For W1 (single
2pi pulse) Pm(I=0)=0 requires the area to be 2pi for EVERY populated sublevel. This script tests:

  A. M-dependence of the Rabi frequency (linear pol., J -> J+1, I=0): c_M^2 ~ (J+1)^2 - M^2
  B. Circular pol. from stretched state M=-J (true two-level) -> exact
  C. Spatial beam profile (Gaussian TEM00): area(r) = 2pi*exp(-r^2/w0^2) * (calibrated on axis)
     -> fraction of the gas that sees area error < eps; Pm(I=0) averaged over the beam
  D. Rotational thermal distribution: fraction of molecules in the single addressed (J, branch)
Output: results_msub.json
"""
import os, json
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))

R = {}
PM_EO = 0.5545   # Pm(I>0) for (4,5,7/2), single_pulse.py
XF = 0.007

def sel(p0, pm=PM_EO, xf=XF):
    S = pm / p0
    return S, S * xf / ((S - 1) * xf + 1)

# A. linear polarization, I=0, J->J+1, all M populated equally
A = []
for J in [3.5, 4.0]:
    Ms = np.arange(-J, J + 1)
    c = np.sqrt((J + 1) ** 2 - Ms ** 2)
    best = None
    for name, ref in [("rms", np.sqrt((c ** 2).mean())), ("max", c.max())]:
        p = np.sin(np.pi * c / ref) ** 2           # area 2pi*c/ref per sublevel
        S, xp = sel(p.mean())
        A.append(dict(J=J, calibration=name, Pm_I0_mean=float(p.mean()), S=float(S), xp=float(xp)))
    # optimal global calibration scan
    scan = [(f, float(np.sin(np.pi * c * f / np.sqrt((c ** 2).mean())) ** 2).mean() if False else
             float((np.sin(np.pi * c * f / np.sqrt((c ** 2).mean())) ** 2).mean()))
            for f in np.linspace(0.5, 1.5, 2001)]
    f_best, p_best = min(scan, key=lambda t: t[1])
    S, xp = sel(p_best)
    A.append(dict(J=J, calibration=f"best scale {f_best:.3f}", Pm_I0_mean=p_best, S=float(S), xp=float(xp)))
R["A_linear_pol_M_spread"] = A

# B. stretched state, sigma+ : two-level, c=1 -> Pm = sin^2(delta/2), identical to single_pulse.py
R["B_stretched_circular"] = dict(note="exact two-level, Pm(I=0)=sin^2(delta/2) (see results_single.json); "
                                 "requires optical pumping into M=+-J, hyperfine I>0 then differs from F-only model")

# C. Gaussian beam: amplitude ~ exp(-r^2/w0^2); area(r)=2pi*g, g=exp(-r^2/w0^2); molecules uniform in plane
# Pm(I=0)(r)=sin^2(pi*(g-1)) ; on-axis calibrated. Average over disk of radius a*w0 (aperture) or full beam.
C = []
for a in [0.05, 0.1, 0.2, 0.5, 1.0, 2.0]:
    r2 = np.linspace(0, a ** 2, 20001)         # uniform in area -> uniform in r^2
    g = np.exp(-r2)
    p = np.sin(np.pi * (g - 1)) ** 2
    S, xp = sel(p.mean())
    C.append(dict(aperture_over_w0=a, area_err_edge_rad=float(2 * np.pi * (1 - np.exp(-a ** 2))),
                  Pm_I0_mean=float(p.mean()), S=float(S), xp=float(xp),
                  fraction_of_beam_power_used=float(1 - np.exp(-2 * a ** 2))))
R["C_gaussian_beam_aperture"] = C
# flat-top ideal: required amplitude uniformity for sigma_area = 0.01 rad
R["C_required_amplitude_uniformity_for_0p01rad"] = 0.01 / (2 * np.pi)

# D. rotational population of a single (J,branch) at T for a heavy molecule (B in cm^-1), Boltzmann
kB_cm = 0.695035
D = []
for name, B in [("FeH B=6.5 cm-1", 6.5), ("UF5-like heavy B=0.05 cm-1", 0.05), ("paper heavy B=0.01 cm-1", 0.01)]:
    T = 300.0
    J = np.arange(0, 2000)
    w = (2 * J + 1) * np.exp(-B * J * (J + 1) / (kB_cm * T))
    w /= w.sum()
    D.append(dict(molecule=name, T=T, max_single_J_fraction=float(w.max()), J_at_max=int(J[w.argmax()])))
R["D_rotational_single_J_fraction"] = D

json.dump(R, open("results_msub.json", "w"), indent=1)
for k, v in R.items():
    print(k)
    if isinstance(v, list):
        for r in v: print("   ", {a: (round(b, 6) if isinstance(b, float) else b) for a, b in r.items()})
    else:
        print("   ", v)
