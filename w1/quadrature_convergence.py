"""Gauss-Hermite quadrature convergence of the FINAL quantity (xp, not just Pm(I=0)).

For the cooling-combined scenarios (cooled 10 MHz and 300 K, all selected perturbations)
compute xp vs number of GH nodes. Output: results_quad_conv.json
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from robustness import evolve, XF

def avg_pair(sD, nodes, **kw):
    xs, ws = np.polynomial.hermite_e.hermegauss(nodes); ws = ws / ws.sum()
    p0 = sum(w * evolve(4, 5, 0, delta=sD * x, **kw)[0] for w, x in zip(ws, xs))
    p1 = sum(w * evolve(4, 5, 3.5, delta=sD * x, **kw)[0] for w, x in zip(ws, xs))
    S = p1 / p0
    return dict(Pm_I0=p0, Pm_Igt0=p1, S=S, xp=S * XF / ((S - 1) * XF + 1))

if __name__ == "__main__":
    sig = np.pi * (6e-10) ** 2
    g = 0.1 * 133.322 / (1.380649e-23 * 300) * sig * 190.0 * 1e-9  # 0.1 torr, 300 K background
    kw = dict(gamma_coll=g, Bgauss=0.5, eps_pol=1e-3, Bq_over_A=0.013, eta_loss=0.01,
              shape="gauss", Om_over_A=10)
    R = {}
    for tag, sD in [("300 K Doppler (0.163 GHz)", 0.163), ("cooled 10 MHz", 0.010)]:
        R[tag] = {}
        for n in [5, 7, 9, 15, 21, 31]:
            d = avg_pair(sD, n, **kw)
            R[tag][str(n)] = d
            print(f"{tag} nodes={n:>2}: Pm(I=0)={d['Pm_I0']:.6e} Pm(I>0)={d['Pm_Igt0']:.5f} S={d['S']:.2f} xp={d['xp']*100:.3f}%")
    json.dump(R, open("results_quad_conv.json", "w"), indent=1, default=float)
    print("saved results_quad_conv.json")
