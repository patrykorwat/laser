"""Additional figures for REPORT.md: enrichment feasibility, pulse area, grid, tau*."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.optimize import brentq
from sim import System

kB = 1.380649e-23; T = 300.0
m_UF6 = 352e-3 / 6.02214076e23; mu = m_UF6 / 2
vrel = float(np.sqrt(8 * kB * T / (np.pi * mu)))
sig = np.pi * (6e-10) ** 2
xf = 0.007
Pm_eo = 0.444


def xp(S):
    return S * xf / ((S - 1) * xf + 1)


def Pcoll(P_torr, tau_ns):
    return P_torr * 133.322 / (kB * T) * sig * vrel * tau_ns * 1e-9


S_req = brentq(lambda S: xp(S) - 0.9, 2, 1e7)
Pc_req = Pm_eo / S_req
budget_torr_ns = Pc_req * kB * T / (sig * vrel) / 133.322 * 1e9  # torr*ns

# ---- Fig E: enrichment feasibility ----
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
ax = axes[0]
Ps = np.geomspace(1e-3, 1e3, 400)
for tau in [0.02, 0.2, 2.0, 8.0]:
    xs = [xp(Pm_eo / min(Pcoll(P, tau), 1.0)) * 100 for P in Ps]
    ax.semilogx(Ps, xs, label=f"$\\tau$ = {tau:g} ns")
ax.axhline(90, ls="--", c="k", lw=1)
ax.text(1.2e-3, 91, "90% target", fontsize=9)
ax.set_xlabel("pressure [torr]"); ax.set_ylabel("single-pass $x_p$ [%]")
ax.set_title("(a) $x_p$ vs pressure, UF6 300 K, $\\sigma_d$ = kinetic, $P_m(I{>}0)=0.444$")
ax.legend(fontsize=8); ax.set_ylim(0, 100)

ax = axes[1]
taus = np.geomspace(0.01, 100, 200)
Pmax = budget_torr_ns / taus
ax.loglog(taus, Pmax, "b-", lw=2)
ax.loglog(taus, Pmax, "b-")
ax.set_xlabel("dark time $\\tau$ [ns]"); ax.set_ylabel("max pressure for $x_p\\geq90\\%$ [torr]")
ax.set_title(f"(b) feasibility frontier: $P\\cdot\\tau \\leq {budget_torr_ns:.3f}$ torr·ns")
for tau, lab in [(0.017, "3 torr needs $\\tau\\lesssim17$ ps"), (0.5, "0.1 torr allows $\\tau\\lesssim0.5$ ns"),
                 (5.0, "0.01 torr allows $\\tau\\lesssim5$ ns")]:
    ax.plot(tau, budget_torr_ns / tau, "ro")
    ax.annotate(lab, (tau, budget_torr_ns / tau), textcoords="offset points", xytext=(8, -12), fontsize=8)
ax.grid(which="both", alpha=0.3)
fig.tight_layout(); fig.savefig("figs/fig_enrichment.png", dpi=120)

# ---- Fig A: pulse area scan ----
fig, ax = plt.subplots(figsize=(6.5, 4.2))
thetas = np.linspace(0.05, 2 * np.pi, 800)
for (Jg, Jm, I, col) in [(4, 5, 3.5, "tab:blue"), (1, 2, 8.5, "tab:red"), (2, 3, 2.5, "tab:green")]:
    s = System(Jg, Jm, I)
    vals = s.Pm_dephased_scan_area(thetas)
    ax.plot(thetas / np.pi, vals, color=col, label=f"$J_g={Jg}, J_m={Jm}, I={I}$")
    i = int(np.argmax(vals))
    ax.plot(thetas[i] / np.pi, vals[i], "*", color=col, ms=14)
ax.axvline(1.0, ls=":", c="k", lw=1); ax.text(1.01, 0.05, "paper: $\\theta=\\pi$", fontsize=8)
ax.set_xlabel("pulse area $\\theta$ [$\\pi$]"); ax.set_ylabel("$P_m$ (dephased limit)")
ax.set_title("Optimal pulse area $\\theta^*$ (selectivity kept: $P_m(I{=}0)=0$ for any $\\theta$)")
ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("figs/fig_area.png", dpi=120)

# ---- Fig G: grid heatmap Pm(Jg, I) for Jm = Jg+1 ----
Jgs = [1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 6, 7, 8, 9, 10]
Is = [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5, 8.5]
M = np.zeros((len(Is), len(Jgs)))
for j, Jg in enumerate(Jgs):
    for i, I in enumerate(Is):
        s = System(Jg, Jg + 1, I)
        M[i, j] = s.Pm_dephased(np.pi) if s.n_channels else np.nan
fig, ax = plt.subplots(figsize=(7.5, 4.2))
im = ax.imshow(M, origin="lower", aspect="auto", cmap="viridis",
               extent=[min(Jgs) - .25, max(Jgs) + .25, min(Is) - .5, max(Is) + .5])
ax.set_xlabel("$J_g$  ($J_m = J_g+1$)"); ax.set_ylabel("nuclear spin $I$")
ax.set_title("$P_m$ at $\\theta=\\pi$, dephased limit (Table I range 0.27–0.47 highlighted)")
fig.colorbar(im, label="$P_m$")
cs = ax.contour(np.arange(len(Jgs)), np.arange(len(Is)), M, levels=[0.47], colors="w", linewidths=1)
ij = np.unravel_index(np.nanargmax(M), M.shape)
ax.plot(Jgs[ij[1]], Is[ij[0]], "r*", ms=14)
ax.annotate(f"max {M[ij]:.3f}", (Jgs[ij[1]], Is[ij[0]]), textcoords="offset points", xytext=(6, 6), color="r")
fig.tight_layout(); fig.savefig("figs/fig_grid.png", dpi=120)

# ---- Fig T: tau* tradeoff at ~1 GHz spread ----
A = 0.03
s = System(4, 5, 3.5, A_g=A, A_m=0.83 * A, B_g=0.013 * A, B_m=0.021 * A)
taus = np.linspace(0.02, 30, 600)
Pm = np.array([s.propagate(50.0, t, model="full")[0] for t in taus])
k = int(max(1, 0.25 / (taus[1] - taus[0])))
Pm_avg = np.convolve(Pm, np.ones(2 * k + 1) / (2 * k + 1), mode="same")
deph = s.Pm_dephased(np.pi)
idx = int(np.argmax(Pm_avg >= 0.95 * deph))
tau_star = taus[idx]
fig, ax = plt.subplots(figsize=(6.5, 4.2))
ax.plot(taus, Pm, c="tab:blue", alpha=0.4, label="$P_m(\\tau)$ raw")
ax.plot(taus, Pm_avg, c="tab:blue", lw=2, label="$P_m(\\tau)$ 0.5-ns averaged")
ax.axhline(deph, ls="--", c="k", lw=1, label=f"dephased limit {deph:.3f}")
ax.axvline(tau_star, ls="-", c="r", lw=1.5)
ax.annotate(f"$\\tau^*={tau_star:.2f}$ ns (95% of plateau)", (tau_star, 0.05), color="r", fontsize=9)
ax2 = ax.twinx()
P_torr = 0.05
ax2.plot(taus, [Pcoll(P_torr, t) for t in taus], c="tab:red", ls=":", label="$P_{coll}$ at 0.05 torr")
ax2.set_ylabel("$P_{coll}$ (0.05 torr)", color="tab:red"); ax2.tick_params(axis="y", colors="tab:red")
ax2.axhline(3.48e-4, ls=":", c="tab:red", lw=1)
ax2.text(12, 5e-4, "$P_{coll}$ ceiling for $x_p\\geq90\\%$", color="tab:red", fontsize=8)
ax.set_xlabel("dark time $\\tau$ [ns]"); ax.set_ylabel("$P_m$")
ax.set_title("Choosing $\\tau^*$: $P_m$ plateau vs collisional floor $\\propto\\tau$ (spread ~1 GHz)")
ax.legend(fontsize=8, loc="lower right")
fig.tight_layout(); fig.savefig("figs/fig_tau_star.png", dpi=120)

print("figures written:", "fig_enrichment.png fig_area.png fig_grid.png fig_tau_star.png")
print(f"budget P*tau = {budget_torr_ns:.4f} torr*ns ; S_req = {S_req:.0f} ; tau* = {tau_star:.2f} ns")
