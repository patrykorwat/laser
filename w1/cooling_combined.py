"""W1: (a) does Doppler cooling / a molecular beam help? scan of sigma_D; (b) GH-quadrature convergence;
(c) COMBINED SELECTED perturbations (Doppler, collisions, Zeeman, polarization, quadrupole,
    dark branch, pulse shape — isotope shift NOT included; state preparation not included).
Cooling here means an ASSUMED narrower sigma_D (molecular-beam-like), not a simulated cooling
process. The collision rate is computed once at 0.1 torr / 300 K background gas and reused
for the cooled cases (beam-through-background scenario). GH quadrature default nodes = 9;
convergence of the final xp is checked separately in quadrature_convergence.py.
Model inputs only (U-like 500 nm, 377 amu; abstract (4,5,7/2)). Output: results_cooling.json
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from robustness import evolve, XF

def avg_pair(sD, nodes=9, **kw):
    xs, ws = np.polynomial.hermite_e.hermegauss(nodes); ws = ws / ws.sum()
    p0 = sum(w * evolve(4, 5, 0, delta=sD * x, **kw)[0] for w, x in zip(ws, xs))
    p1 = sum(w * evolve(4, 5, 3.5, delta=sD * x, **kw)[0] for w, x in zip(ws, xs))
    S = p1 / p0; return dict(Pm_I0=p0, Pm_Igt0=p1, S=S, xp=S * XF / ((S - 1) * XF + 1))

if __name__ == "__main__":
    R = {}; sD0 = 0.163        # GHz, 300 K, 500 nm, 377 amu
    # (b) quadrature convergence at sigma_D = sD0 (cheap: I=0 only; final-xp convergence in quadrature_convergence.py)
    conv = {}
    for n in [5, 7, 9, 15]:
        xs, ws = np.polynomial.hermite_e.hermegauss(n); ws = ws / ws.sum()
        conv[n] = float(sum(w * evolve(4, 5, 0, delta=sD0 * x)[0] for w, x in zip(ws, xs)))
    R["GH_convergence_Pm_I0"] = conv; print("GH convergence Pm(I=0):", conv)
    # (a) cooling scan; T_equiv = 300 K (sD/sD0)^2
    R["cooling_scan"] = {}
    for sD in [sD0, 0.05, 0.016, 0.005, 0.0016]:
        T = 300 * (sD / sD0) ** 2
        for OmA in [3, 10]:
            d = avg_pair(sD, Om_over_A=OmA); d["T_equiv_K"] = T
            R["cooling_scan"][f"sD={sD} OmA={OmA}"] = d
            print(f"sigma_D={sD*1000:6.1f} MHz (T_eq={T:7.3f} K) Om/A={OmA:>2}: Pm(I=0)={d['Pm_I0']:.2e} Pm(I>0)={d['Pm_Igt0']:.3f} S={d['S']:.1f} xp={d['xp']*100:.1f}%")
    # (c) combined selected perturbations: Doppler (cooled and 300 K), 0.1 torr/300 K background collisions, 0.5 G, 1e-3 pol, B/A=0.013, 1% dark branch, tau=1us, gaussian pulse
    sig = np.pi * (6e-10) ** 2; g = 0.1 * 133.322 / (1.380649e-23 * 300) * sig * 190.0 * 1e-9
    kw = dict(gamma_coll=g, Bgauss=0.5, eps_pol=1e-3, Bq_over_A=0.013, eta_loss=0.01, shape="gauss", Om_over_A=10)
    R["combined"] = {}
    for tag, sD in [("300 K Doppler", sD0), ("cooled 10 MHz", 0.010), ("no Doppler", 0.0)]:
        d = avg_pair(sD, **kw) if sD > 0 else None
        if d is None:
            p1 = evolve(4, 5, 3.5, **kw)[0]; p0 = evolve(4, 5, 0, **kw)[0]; S = p1 / p0
            d = dict(Pm_I0=p0, Pm_Igt0=p1, S=S, xp=S * XF / ((S - 1) * XF + 1))
        R["combined"][tag] = d
        print(f"COMBINED {tag}: Pm(I=0)={d['Pm_I0']:.2e} Pm(I>0)={d['Pm_Igt0']:.3f} S={d['S']:.1f} xp={d['xp']*100:.1f}%")
    json.dump(R, open("results_cooling.json", "w"), indent=1, default=float)
