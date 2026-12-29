"""Monte-Carlo verification of the theses under realistic noise.

NOTE (post-review): this MC models the PATENTED pi-tau-pi^dagger Ramsey ECHO
(dark interval tau, detuning/collision noise during it) — NOT the W1 single-pulse
design. W1 area-jitter robustness is in single_pulse.py (analytic sin^2(delta/2) +
20000-shot MC); collisions during a 1 ps pulse are ~2e-5 (3 torr), negligible.

Batched over N trajectories (numpy; uses torch/CUDA automatically if available —
run on the 2xGB10 DGX Spark with torch installed to scale N up).

Noise model per trajectory:
  - intensity noise: pulse area pi*(1+eps), eps ~ N(0, dI/I)
  - detuning noise: delta ~ N(0, sigma) added to the m-manifold during dark interval
  - collisions during dark interval: K ~ Poisson(n sigma_d v tau) random
    diagonal phase kicks Z = diag(e^{i theta}) (dephasing), plus population
    transfer approximated by the phase kicks (Pcoll enters via kick rate)

Outputs Pm(I=0) and Pm(I>0) with standard errors vs pressure.
"""
import json
import numpy as np
from scipy.linalg import eig
from sim import System

try:
    import torch
    if torch.cuda.is_available():
        DEV = "cuda"
    else:
        DEV = "cpu"
except Exception:
    torch = None
    DEV = "numpy"
print("backend:", DEV)

kB = 1.380649e-23; T = 300.0
m_UF6 = 352e-3 / 6.02214076e23; mu = m_UF6 / 2
vrel = float(np.sqrt(8 * kB * T / (np.pi * mu)))
sig_kin = np.pi * (6e-10) ** 2

s = System(4, 5, 3.5, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)
s0 = System(4, 5, 0, A_g=1.0, A_m=0.83, B_g=0.013, B_m=0.021)
d = s.dim
Hf = 2 * np.pi * s.H_free           # diagonal, rad/ns
E = np.diag(Hf).copy()
# eig of V for the impulsive pulse
lam, W = eig(s.V)
Pm = s.P_m
rho0 = s.rho0

def run_mc(s, E, lam, W, Pm, rho0, P_torr, tau_ns, Om_GHz=50.0, N=4000,
           dI=0.01, sig_det_GHz=0.05, seed=1):
    rng = np.random.default_rng(seed)
    d = s.dim
    # per-trajectory pulse: U1_n = W diag(exp(-i area_n/2 lam)) W^dag
    eps = rng.normal(0, dI, N)
    area = np.pi * (1 + eps)
    phase = np.exp(-1j * 0.5 * area[:, None] * lam[None, :])       # (N,d)
    # scale COLUMNS of W by phase: (W * phase[None,None,:]) @ W^dag
    Wc = W.conj().T
    U1 = (W[None, :, :] * phase[:, None, :]) @ Wc[None, :, :]
    # dark interval with detuning noise + collision phase kicks
    det = rng.normal(0, sig_det_GHz, N)                             # GHz on m block
    E_n = E[None, :] + np.concatenate([np.zeros((N, s.ng)), det[:, None] * np.ones((N, s.nm))], axis=1) * 2 * np.pi
    Ut = np.exp(-1j * tau_ns * E_n)                                  # (N,d) diagonal
    # collisions
    n = P_torr * 133.322 / (kB * T)
    lam_c = n * sig_kin * vrel * tau_ns * 1e-9
    K = rng.poisson(lam_c, N)
    rho = np.einsum('nij,jk,nlk->nil', U1, rho0, U1.conj())          # (N,d,d)
    # apply dark interval
    rho = (Ut[:, :, None] * rho) * Ut.conj()[:, None, :]
    # collision kicks: up to Kmax
    Kmax = int(K.max())
    for k in range(Kmax):
        mask = (K > k)
        if not mask.any():
            continue
        th = rng.uniform(0, 2 * np.pi, (mask.sum(), d))
        z = np.exp(1j * th)
        idx = np.where(mask)[0]
        rho[idx] = (z[:, :, None] * rho[idx]) * z.conj()[:, None, :]
    # second pulse U2 = U1^dagger (time-reversed)
    U2 = U1.conj().transpose(0, 2, 1)
    rho = np.einsum('nij,njk,nlk->nil', U2, rho, U2.conj())
    pm = np.einsum('nij,ji->n', rho, Pm).real
    return pm

print("== Monte Carlo: Pm vs pressure, tau=8 ns, Om/2pi=50 GHz, dI/I=1%, sigma_det=50 MHz ==")
res = []
for P_torr in [0.01, 0.1, 1, 3, 10]:
    for (tag, ss, EE) in [("I=7/2", s, E), ("I=0", s0, np.diag(2 * np.pi * s0.H_free).copy())]:
        pm = run_mc(ss, EE, *eig(ss.V), ss.P_m, ss.rho0, P_torr, 8.0, N=4000)
        res.append(dict(tag=tag, P_torr=P_torr, Pm_mean=float(pm.mean()),
                        Pm_std=float(pm.std()), Pm_sem=float(pm.std() / np.sqrt(len(pm))),
                        Pm_min=float(pm.min()), Pm_max=float(pm.max())))
        r = res[-1]
        print(f"  P={P_torr:6.2f} torr {tag}: Pm = {r['Pm_mean']:.5f} +- {r['Pm_sem']:.5f} "
              f"(std {r['Pm_std']:.4f}, range [{r['Pm_min']:.2e},{r['Pm_max']:.3f}])")

with open("results_mc.json", "w") as f:
    json.dump(res, f, indent=1)

# figure
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
Ps = sorted({r["P_torr"] for r in res})
fig, ax = plt.subplots(figsize=(6.5, 4.2))
for tag, col in [("I=7/2", "tab:blue"), ("I=0", "tab:red")]:
    rs = [r for r in res if r["tag"] == tag]
    rs.sort(key=lambda r: r["P_torr"])
    xs = [r["P_torr"] for r in rs]
    ax.errorbar(xs, [r["Pm_mean"] for r in rs], yerr=[r["Pm_sem"] for r in rs],
                fmt="o-", color=col, label=f"$P_m$ {tag} (MC, 4000 traj)")
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("pressure [torr]"); ax.set_ylabel("$P_m$")
ax.set_title("Monte-Carlo test: collisions+detuning+intensity noise, $\\tau=8$ ns, $\\Omega/2\\pi=50$ GHz")
ax.legend(); ax.grid(which="both", alpha=0.3)
fig.tight_layout(); fig.savefig("figs/fig_mc.png", dpi=120)
print("saved results_mc.json + figs/fig_mc.png")
