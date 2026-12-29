"""W1 robustness budget: every remaining item of the review list, one effect at a time, on the full
M-resolved Lindblad model (stretched sigma+, area 2pi, (4,5,7/2) vs its I=0 counterpart (4,5,0)).

Effects: collisions (dephasing, rate n*sigma*v), Doppler (thermal detuning average), isotope shift
(laser centred on the I=0 line, I>0 detuned), Zeeman (B field), polarization impurity, Gaussian pulse
shape (same area), extra decay channel (fraction eta lost to a dark state).
Baseline: Om/A_g = 10, A_g=30 MHz (Om/2pi = 300 MHz), tau_rad = 1 us.  Output: results_robust.json
Everything is a *model input* (see MODEL_VALIDITY_AUDIT.md): no real molecule is identified.
"""
import os, sys, json
import numpy as np
from scipy.integrate import solve_ivp
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
from full_M_model import hfs, dipole, spin_ops
from quadrupole import hq

XF = 0.007
KB = 1.380649e-23; C = 2.99792458e8; AMU = 1.66053907e-27


def evolve(Jg, Jm, I, Om_over_A=10.0, tau=1000.0, Ag=0.03, Am=0.025, gamma_coll=0.0, delta=0.0,
           Bgauss=0.0, eps_pol=0.0, shape="square", eta_loss=0.0, area=2 * np.pi, Bq_over_A=0.0):
    nI = int(round(2 * I + 1)); ng = int(2 * Jg + 1) * nI; nm = int(2 * Jm + 1) * nI; N = ng + nm
    d1 = dipole(Jg, Jm, I, 1); c = d1.max()
    # eps_pol: TOTAL intensity fraction of the impurity (pi + sigma-) relative to sigma+; amplitude sqrt(frac/2) each
    ea = np.sqrt(eps_pol / 2.0)
    Dm = d1 + ea * (dipole(Jg, Jm, I, 0) + dipole(Jg, Jm, I, -1))
    D = np.kron(Dm / c, np.eye(nI))
    H0 = np.zeros((N, N)); H0[ng:, :ng] = D; H0[:ng, ng:] = D.T
    Hf = np.zeros((N, N))
    if I > 0:
        Hf[:ng, :ng] = 2 * np.pi * hfs(Jg, I, Ag); Hf[ng:, ng:] = 2 * np.pi * hfs(Jm, I, Am)
    if Bq_over_A and I > 0:   # electric-quadrupole hyperfine, B_m = 1.5 B_g
        Hf[:ng, :ng] += 2 * np.pi * hq(Jg, I, Bq_over_A * Ag); Hf[ng:, ng:] += 2 * np.pi * hq(Jm, I, 1.5 * Bq_over_A * Ag)
    if Bgauss:   # Zeeman, assumed g_g = 1.0, g_m = 1.2 ; 1.4 MHz/G per unit g
        zg = 2 * np.pi * 1.4e-3 * Bgauss
        Hf[:ng, :ng] += zg * 1.0 * np.kron(np.diag(spin_ops(Jg)[3]), np.eye(nI))
        Hf[ng:, ng:] += zg * 1.2 * np.kron(np.diag(spin_ops(Jm)[3]), np.eye(nI))
    Pm = np.zeros((N, N)); Pm[ng:, ng:] = np.eye(nm)
    Hf = Hf - 2 * np.pi * delta * Pm          # detuning of the m manifold (GHz -> rad/ns)
    Om = 2 * np.pi * Om_over_A * Ag
    Ls = []; G = 1.0 / tau
    for q in (-1, 0, 1):
        L = np.zeros((N, N)); L[:ng, ng:] = np.sqrt((1 - eta_loss) * G) * np.kron(dipole(Jg, Jm, I, q).T, np.eye(nI)); Ls.append(L)
    if gamma_coll > 0:
        # gamma_coll = collision rate [1/ns]; L = sqrt(2*gamma) P_m  =>  optical coherence decays at exactly gamma_coll
        Ls.append(np.sqrt(2.0 * gamma_coll) * Pm)
    Gam = sum((L.conj().T @ L for L in Ls), np.zeros((N, N))) + eta_loss * G * Pm   # loss = trace-decreasing
    rho0 = np.zeros((N, N), complex); e = np.zeros((int(2 * Jg + 1),) * 2); e[0, 0] = 1
    rho0[:ng, :ng] = np.kron(e, np.eye(nI) / nI)
    if shape == "square":
        T = area / Om; env = lambda t: 1.0
    else:                                      # Gaussian, same area: Om*s*sqrt(2pi) = area
        s = area / (Om * np.sqrt(2 * np.pi)); T = 8 * s; env = lambda t: np.exp(-(t - T / 2) ** 2 / (2 * s * s))

    def f(t, y):
        r = y.reshape(N, N); H = env(t) * 0.5 * Om * H0 + Hf
        dr = -1j * (H @ r - r @ H) - 0.5 * (Gam @ r + r @ Gam)
        for L in Ls:
            dr += L @ r @ L.conj().T
        return dr.ravel()
    sol = solve_ivp(f, [0, T], rho0.ravel(), method="DOP853", rtol=1e-10, atol=1e-12)
    r = sol.y[:, -1].reshape(N, N)
    return float(np.real(np.trace(r[ng:, ng:]))), float(1 - np.real(np.trace(r)))


def pair(**kw):
    p1, l1 = evolve(4, 5, 3.5, **kw); p0, l0 = evolve(4, 5, 0, **kw)
    S = p1 / p0 if p0 > 0 else None
    xp = S * XF / ((S - 1) * XF + 1) if S else None
    return dict(Pm_I0=p0, Pm_Igt0=p1, S=S, xp=xp, loss_I0=l0, loss_Igt0=l1)


def show(tag, d):
    print(f"{tag:42s} Pm(I=0)={d['Pm_I0']:.2e}  Pm(I>0)={d['Pm_Igt0']:.4f}  S={d['S'] and round(d['S'],1)}  xp={d['xp'] and round(100*d['xp'],2)}%")


if __name__ == "__main__":
    R = {}
    R["baseline"] = pair(); show("baseline (tau=1us, Om/A=10)", R["baseline"])
    # collisions: gamma = n*sigma*v, sigma=pi*(6e-10)^2, v=190 m/s, T=300 K
    sig = np.pi * (6e-10) ** 2; vrel = 190.0
    R["collisions"] = {}
    for P in [0.1, 1, 3, 10]:
        n = P * 133.322 / (KB * 300); g = n * sig * vrel * 1e-9      # per ns
        R["collisions"][str(P)] = dict(gamma_per_ns=g, **pair(gamma_coll=g)); show(f"collisions {P} torr (g={g:.1e}/ns)", R["collisions"][str(P)])
    # Doppler: sigma_D = nu*sqrt(kT/mc^2); (a) U-like 500 nm, UCl4-like 377 amu ; (b) FeH-like 328 nm, 57 amu
    xs, ws = np.polynomial.hermite_e.hermegauss(9); ws = ws / ws.sum()
    R["doppler"] = {}
    for name, lam, mass in [("U-like 500nm 377amu", 500e-9, 377), ("FeH-like 328nm 57amu", 328e-9, 57)]:
        sD = (C / lam) * np.sqrt(KB * 300 / (mass * AMU)) / C / 1e9        # GHz rms
        for OmA in [10, 100]:
            acc = [pair(Om_over_A=OmA, delta=sD * x) for x in xs]
            avg = {k: float(sum(w * a[k] for w, a in zip(ws, acc))) for k in ["Pm_I0", "Pm_Igt0"]}
            S = avg["Pm_Igt0"] / avg["Pm_I0"]; xp = S * XF / ((S - 1) * XF + 1)
            R["doppler"][f"{name} Om/A={OmA}"] = dict(sigma_D_GHz=sD, Om_2pi_GHz=OmA * 0.03, S=S, xp=xp, **avg)
            show(f"Doppler {name} sD={sD:.3f} GHz, Om/A={OmA}", dict(avg, S=S, xp=xp))
    # isotope shift: laser centred on I=0 line, I>0 line detuned by D (only I>0 yield changes); and the reverse
    R["isotope_shift"] = {}
    for D in [0.0, 0.03, 0.1, 0.3, 1.0]:
        p1, _ = evolve(4, 5, 3.5, delta=D); p0, _ = evolve(4, 5, 0, delta=0.0)
        p0r, _ = evolve(4, 5, 0, delta=D)
        R["isotope_shift"][str(D)] = dict(Pm_Igt0_detuned=p1, Pm_I0_centred=p0, Pm_I0_if_laser_on_Igt0_line=p0r)
        print(f"isotope shift {D} GHz: Pm(I>0, detuned)={p1:.4f}  Pm(I=0, laser centred on it)={p0:.2e}  Pm(I=0, laser on I>0 line)={p0r:.3f}")
    R["zeeman"] = {}
    for B in [0.5, 5, 50]:
        R["zeeman"][str(B)] = pair(Bgauss=B); show(f"Zeeman B={B} G (g=1.0/1.2 assumed)", R["zeeman"][str(B)])
    R["polarization"] = {}
    for fr in [1e-4, 1e-3, 1e-2, 1e-1]:      # total intensity fraction of pi+sigma- relative to sigma+
        R["polarization"][str(fr)] = pair(eps_pol=fr); show(f"polarization impurity {fr:g}", R["polarization"][str(fr)])
    R["quadrupole_with_decay"] = {}
    for BA in [0.013, 0.3, 1.0]:
        R["quadrupole_with_decay"][str(BA)] = pair(Bq_over_A=BA); show(f"quadrupole+decay B/A={BA}", R["quadrupole_with_decay"][str(BA)])
    R["gaussian_pulse"] = pair(shape="gauss"); show("Gaussian pulse (same area)", R["gaussian_pulse"])
    R["extra_decay_channel"] = {}
    for eta in [0.01, 0.1, 0.5]:
        R["extra_decay_channel"][str(eta)] = pair(eta_loss=eta); show(f"dark decay branch eta={eta}", R["extra_decay_channel"][str(eta)])
    json.dump(R, open("results_robust.json", "w"), indent=1, default=float)
