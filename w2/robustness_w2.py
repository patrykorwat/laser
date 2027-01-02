"""W2 robustness in the FULL M-resolved model (stretched sigma+), unlike rf_assisted.py
which uses the F-only scalar sim.System.

Sequence: optical pi (broadband, hyperfine on) -> RF pulse on the m-manifold nuclear-spin
operator I_x (drives Delta mI, i.e. Delta F = +-1 within m; identically ZERO for I=0)
-> second optical pi, SAME phase. No dark interval.

Checks:
 (a) unitary full-M: RF-area scan for several (Jg,Jm,I); Pm(I=0) must stay 0 exactly;
 (b) Lindblad decay (m->g, tau = 17.2 ns / 1 us) during the RF pulse at the optimum;
 (c) Doppler average (GH quadrature, sigma_D = 0.163 GHz, 300 K U-like) at the optimum.

Model inputs only (abstract systems); no real molecule identified.
Output: results_w2_fullM.json

`n_emit_expected_RF` = EXPECTED number of spontaneous emissions over the RF segment only,
N = ∫ Γ·Tr(P_m ρ) dt (ensemble expectation, NOT a per-trajectory photon counter; it equals
the emission probability during that segment).

Two decay scopes exist and must not be confused:
  - W2.run(..., with_decay=True): decay ONLY during the RF segment; the two optical
    pi pulses are unitary (U1, U2). n_emit_expected_RF covers the RF segment only.
  - run_full_lindblad(...): Lindblad decay in ALL THREE segments (optical pi, RF,
    optical pi); reports n_emit_total / n_emit_optical / n_emit_RF.
See lifetime_validation/lindblad_validation.md (issue #3) and results_w2_fullM.json ->
decay_all_segments for the comparison of the two scopes.
"""
import os, sys, json, math
import numpy as np
from scipy.linalg import expm
from scipy.integrate import solve_ivp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w1"))   # full_M_model: hfs, dipole, spin_ops
from full_M_model import hfs, dipole, spin_ops  # NB: this chdirs to w1/
os.chdir(HERE)
sys.path.insert(0, HERE)
from pipeline_utils import safe_dump_json
OUT = os.path.join(HERE, "results_w2_fullM.json")

XF = 0.007
Ag, Am = 0.03, 0.025                 # GHz
_RF = {"om2pi": 0.010}               # GHz -> RF pi length = 1/(2f) = 50 ns at 10 MHz


def b_state_of(B):
    """#51 / contract (f): three DISJOINT B states.
    None -> "unknown" (unmeasured; NEVER exported as 0.0),
    explicit 0.0 -> "measured_zero" (exact zero, documented assumption),
    nonzero -> "measured_nonzero". bool/NaN/Inf are not measurements -> ValueError."""
    if B is None:
        return "unknown"
    if isinstance(B, bool) or not isinstance(B, (int, float)) \
            or (isinstance(B, float) and not math.isfinite(B)):
        raise ValueError("B must be a finite real number or None, got %r" % (B,))
    return "measured_zero" if B == 0 else "measured_nonzero"


def tau_meta(tau_ns, source="scan"):
    """#53 / contract (f,g): every tau is exported with metadata — a scanned tau is
    NEVER a bare number indistinguishable from a measurement.
    Returns contract-schema fields: tau object {value[s], uncertainty, status} +
    tau_source + assumption enum."""
    status = "measured" if source != "scan" else "scan"
    return {"tau": {"value": tau_ns * 1e-9, "uncertainty": None, "status": status},
            "tau_source": source,
            "assumption": status}


class W2:
    def __init__(self, Jg, Jm, I, Om_over_A=None, Om_GHz=50.0, delta=0.0, Ag=Ag, Am=Am, Bg=None, Bm=None):
        # #51: Bg/Bm default None = UNMEASURED (b_state "unknown"), never a silent 0.0.
        # Numerical behavior is unchanged: hq(J,I,0) == 0, so skipping hq for None is identical.
        self.Jg, self.Jm, self.I = Jg, Jm, I
        self.Ag, self.Am = Ag, Am
        self.Bg, self.Bm = Bg, Bm
        self.nI = int(round(2 * I + 1))
        self.ng = int(2 * Jg + 1) * self.nI
        self.nm = int(2 * Jm + 1) * self.nI
        self.N = self.ng + self.nm
        d1 = dipole(Jg, Jm, I, 1)
        c = d1.max() if d1.max() > 0 else 1.0
        D = np.kron(d1 / c, np.eye(self.nI))
        self.H0 = np.zeros((self.N, self.N), complex); self.H0[self.ng:, :self.ng] = D; self.H0[:self.ng, self.ng:] = D.T
        Hf = np.zeros((self.N, self.N), complex)
        if I > 0:
            from quadrupole import hq
            Hf[:self.ng, :self.ng] = 2 * np.pi * (hfs(Jg, I, self.Ag) + (hq(Jg, I, self.Bg) if self.Bg is not None else 0))
            Hf[self.ng:, self.ng:] = 2 * np.pi * (hfs(Jm, I, self.Am) + (hq(Jm, I, self.Bm) if self.Bm is not None else 0))
        self.Pm = np.zeros((self.N, self.N)); self.Pm[self.ng:, self.ng:] = np.eye(self.nm)
        self.Hf = Hf - 2 * np.pi * delta * self.Pm
        # #51: export the three disjoint B states alongside the Hamiltonian
        self.b_state_ground = b_state_of(self.Bg)
        self.b_state_excited = b_state_of(self.Bm)
        # Rabi frequency must be POSITIVE: Om_over_A is a ratio to |A_g| (A_g can be
        # negative, e.g. -60.559 MHz for U-235 ground). Negative Om would give t_pi < 0
        # and integrate the Lindblad equation BACKWARD in time (breaks positivity of rho).
        self.Om = 2 * np.pi * (Om_over_A * abs(self.Ag) if Om_over_A is not None else Om_GHz)
        _jz, _jp, _jm, _m = spin_ops(I)
        Ix = 0.5 * (_jp + _jm)   # spin_ops returns (Jz, J+, J-, m): index 0 is Jz, NOT Ix
        Hrf = np.zeros((self.N, self.N), complex)
        Hrf[self.ng:, self.ng:] = np.kron(np.eye(int(2 * Jm + 1)), Ix)
        rms = np.sqrt(np.mean(np.abs(Hrf[self.ng:, self.ng:]) ** 2))
        self.Hrf = Hrf / (rms if rms > 0 else 1.0)   # unit-rms so rf_area is the true area
        self.rho0 = np.zeros((self.N, self.N), complex)
        e = np.zeros((int(2 * Jg + 1),) * 2); e[0, 0] = 1.0
        self.rho0[:self.ng, :self.ng] = np.kron(e, np.eye(self.nI) / self.nI)

    def U_optical_pi(self):
        t_pi = np.pi / self.Om
        return expm(-1j * (0.5 * self.Om * self.H0 + self.Hf) * t_pi)

    def run(self, rf_area, tau=1e15, with_decay=False, rtol=1e-9, return_rho=False):
        self.n_emit_expected_RF = 0.0   # reset: no stale state on object reuse
        self.last_rho = None
        U1 = self.U_optical_pi()
        rho = U1 @ self.rho0 @ U1.conj().T
        t_rf = rf_area / (2 * np.pi * _RF["om2pi"])   # rf_area = Om_rf * t_rf; pi at 10 MHz = 50 ns
        if with_decay and self.I >= 0:
            G = 1.0 / tau
            Ls = []
            for q in (-1, 0, 1):
                L = np.zeros((self.N, self.N), complex)
                L[:self.ng, self.ng:] = np.sqrt(G) * np.kron(dipole(self.Jg, self.Jm, self.I, q).T, np.eye(self.nI))
                Ls.append(L)
            Gam = sum((L.conj().T @ L for L in Ls), np.zeros((self.N, self.N), complex))
            Om_rf = 2 * np.pi * _RF["om2pi"]

            Pm = self.Pm
            def f(t, y):
                r = y[:-1].reshape(self.N, self.N)
                H = 0.5 * Om_rf * self.Hrf + self.Hf
                dr = -1j * (H @ r - r @ H) - 0.5 * (Gam @ r + r @ Gam)
                for L in Ls:
                    dr += L @ r @ L.conj().T
                dn = G * float(np.real(np.trace(Pm @ r)))   # spontaneous-emission events
                return np.concatenate([dr.ravel(), [dn]])
            y0 = np.concatenate([rho.ravel(), [0.0]])
            sol = solve_ivp(f, [0, t_rf], y0, method="DOP853", rtol=rtol, atol=1e-11)
            if not sol.success:
                raise RuntimeError(f"solve_ivp failed: {sol.message}")
            rho = sol.y[:-1, -1].reshape(self.N, self.N)
            self.n_emit_expected_RF = float(np.real(sol.y[-1, -1]))
            # solver cost metrics: nfev = RHS evaluations, steps = accepted steps (different!)
            self.last_solver_nfev = int(sol.nfev)
            self.last_solver_steps = int(len(sol.t) - 1)
        else:
            Om_rf = 2 * np.pi * _RF["om2pi"]
            URF = expm(-1j * (0.5 * Om_rf * self.Hrf + self.Hf) * t_rf)   # same H as decay branch
            rho = URF @ rho @ URF.conj().T
        rho = U1 @ rho @ U1.conj().T
        if return_rho:
            self.last_rho = rho
        return (float(np.real(np.trace(rho[self.ng:, self.ng:]))),
                float(1 - np.real(np.trace(rho))),
                self.n_emit_expected_RF)


def run_full_lindblad(w2, rf_area, tau, rtol=1e-9, progress=None):
    """W2 sequence with Lindblad decay in ALL THREE segments (optical pi, RF, optical pi).
    Returns dict(Pm, n_emit_total, n_emit_optical, n_emit_RF). Issue #3.
    progress(seg_index_1based, nfev, steps) is called after each segment if given."""
    from scipy.integrate import solve_ivp
    ng, N = w2.ng, w2.N
    G = 1.0 / tau
    Pm = w2.Pm
    Ls = []
    for q in (-1, 0, 1):
        L = np.zeros((N, N), complex)
        L[:ng, ng:] = np.sqrt(G) * np.kron(dipole(w2.Jg, w2.Jm, w2.I, q).T, np.eye(w2.nI))
        Ls.append(L)
    Gam = sum((L.conj().T @ L for L in Ls), np.zeros((N, N), complex))

    def step(rho, H, T):
        def f(t, y):
            r = y[:-1].reshape(N, N)
            dr = -1j * (H @ r - r @ H) - 0.5 * (Gam @ r + r @ Gam)
            for L in Ls:
                dr += L @ r @ L.conj().T
            dn = G * float(np.real(np.trace(Pm @ r)))
            return np.concatenate([dr.ravel(), [dn]])
        y0 = np.concatenate([rho.ravel(), [0.0]])
        # t_eval=[T]: store ONLY the endpoint. Without it solve_ivp keeps every accepted
        # step (sol.y grows by ~N^2*16 bytes/step), which OOM-killed the ATX workers
        # (kernel log 2027-01-01 00:32, ~9.7 GB RSS) on long RF segments. Numerics are
        # unchanged: same method/rtol/atol, same internal steps, only the stored output
        # is reduced (we never used intermediate points).
        sol = solve_ivp(f, [0, T], y0, method="DOP853", rtol=rtol, atol=1e-11, t_eval=[T])
        if not sol.success:
            raise RuntimeError(sol.message)
        # with t_eval=[T], sol.t has 1 point -> solver_steps is not recoverable; report -1
        # (solver_nfev remains the meaningful cost metric)
        return sol.y[:-1, -1].reshape(N, N), float(np.real(sol.y[-1, -1])), int(sol.nfev), -1

    t_pi = np.pi / w2.Om
    Om_rf = 2 * np.pi * _RF["om2pi"]
    t_rf = rf_area / Om_rf
    H_opt = 0.5 * w2.Om * w2.H0 + w2.Hf
    H_rf = 0.5 * Om_rf * w2.Hrf + w2.Hf
    rho = w2.rho0.copy()
    n1 = 0.0; n2 = 0.0; n3 = 0.0
    rho, d1, f1, s1 = step(rho, H_opt, t_pi); n1 += d1
    if progress: progress(1, f1, s1)
    rho, d2, f2, s2 = step(rho, H_rf, t_rf); n2 += d2
    if progress: progress(2, f2, s2)
    rho, d3, f3, s3 = step(rho, H_opt, t_pi); n3 += d3
    if progress: progress(3, f3, s3)
    return dict(Pm=float(np.real(np.trace(Pm @ rho))), loss=float(1 - np.real(np.trace(rho))),
                n_emit_total=n1 + n2 + n3, n_emit_optical=n1 + n3, n_emit_RF=n2,
                solver_nfev=f1 + f2 + f3, solver_steps=s1 + s2 + s3)


def doppler_avg(w2, rf_area, sD, nodes=9, **kw):
    xs, ws = np.polynomial.hermite_e.hermegauss(nodes); ws = ws / ws.sum()
    p = 0.0
    for w, x in zip(ws, xs):
        w2d = W2(w2.Jg, w2.Jm, w2.I, Om_GHz=50.0, delta=sD * x)
        p += w * w2d.run(rf_area, **kw)[0]
    return p


def _unitary_point(args):
    Jg, Jm, I, kw, ra = args
    p, l, _ = W2(Jg, Jm, I, **kw).run(float(ra))
    return (Jg, Jm, I, float(ra), p)


def _agg_scan(res):
    d = {}
    for (Jg, Jm, I, ra, p) in res:
        d.setdefault(f"({Jg},{Jm},{I})", []).append((ra, p))
    return d


if __name__ == "__main__":
    from multiprocessing import get_context
    # fork is fastest and forkserver is unreliable in some containers; fall back to the
    # platform default where fork is unavailable (e.g. Windows) -- portable selection
    try:
        Pool = get_context("fork").Pool
    except ValueError:
        Pool = get_context().Pool
    R = {}
    # #55: explicit closed-cycle model assumption in the exported artifact
    # (contract aneks v2.1 pkt 6 — closed_cycle=true + eta_loss="unknown" => conditional)
    import contract as _contract
    R["model_assumptions"] = _contract.model_assumption_flags()
    systems = [(4, 5, 3.5), (1, 2, 0.5), (2, 3, 2.5), (1, 2, 8.5), (4, 5, 0)]
    ras = [float(x) for x in np.linspace(0.2, 2 * np.pi, 16)]
    # (a) unitary full-M RF-area scan, broadband optical pi (Om/2pi = 50 GHz) and Om/A=10
    #     (parallel over systems x rf-areas; per-point results are deterministic)
    serial = "--serial" in sys.argv   # debug / cross-environment comparison mode
    nproc = min(8, os.cpu_count() or 1)
    tasks50 = [(Jg, Jm, I, dict(Om_GHz=50.0), ra) for (Jg, Jm, I) in systems for ra in ras]
    tasksA = [(Jg, Jm, I, dict(Om_over_A=10.0), ra) for (Jg, Jm, I) in systems for ra in ras]
    if serial:
        res50 = [_unitary_point(a) for a in tasks50]
        resA = [_unitary_point(a) for a in tasksA]
    else:
        with Pool(processes=nproc) as pool:
            res50 = pool.map(_unitary_point, tasks50)
            resA = pool.map(_unitary_point, tasksA)
    R["unitary_scan_Om50GHz"] = {}
    for key, lst in _agg_scan(res50).items():
        best = max(lst, key=lambda t: t[1])   # first maximum, same as sequential `>` update
        rows = [dict(rf_area=round(ra, 3), Pm=round(p, 6)) for ra, p in lst]
        R["unitary_scan_Om50GHz"][key] = dict(best_Pm=round(best[1], 5), best_rf_area=round(best[0], 3), rows=rows)
        print(f"(a) {key} Om/2pi=50GHz: best Pm={best[1]:.4f} at rf_area={best[0]:.2f}")
    R["unitary_scan_OmA10"] = {}
    for key, lst in _agg_scan(resA).items():
        best = max(lst, key=lambda t: t[1])
        R["unitary_scan_OmA10"][key] = dict(best_Pm=round(best[1], 5), best_rf_area=round(best[0], 3))
        print(f"(a') {key} Om/A=10: best Pm={best[1]:.4f} at rf_area={best[0]:.2f}")
    # (b) decay during RF pulse at the (a) optimum, (4,5,7/2)
    w2 = W2(4, 5, 3.5, Om_GHz=50.0)
    ra = R["unitary_scan_Om50GHz"]["(4,5,3.5)"]["best_rf_area"]
    R["decay_during_RF"] = {}
    for tau_ns in [17.2, 1e3, 1e6]:
        p, l, ne = w2.run(ra, tau=tau_ns, with_decay=True)
        R["decay_during_RF"][str(tau_ns)] = dict(Pm=round(p, 5), loss=round(l, 6) + 0.0, n_emit_expected_RF=round(ne, 4), **tau_meta(tau_ns))
        print(f"(b) tau={tau_ns} ns: Pm(I>0)={p:.4f} loss={l:.2e} n_emit_expected_RF={ne:.4f}")
    w20 = W2(4, 5, 0, Om_GHz=50.0)
    p0, l0, ne0 = w20.run(ra, tau=17.2, with_decay=True)
    R["decay_during_RF"]["I0_tau17.2"] = dict(Pm=round(p0, 8), loss=round(l0, 6) + 0.0, n_emit_expected_RF=round(ne0, 4), **tau_meta(17.2))
    print(f"(b) I=0 tau=17.2 ns: Pm={p0:.2e} loss={l0:.2e} n_emit_expected_RF={ne0:.4f}")
    # (c) Doppler 300 K at the optimum
    p_d = doppler_avg(W2(4, 5, 3.5, Om_GHz=50.0), ra, 0.163)
    p_d0 = doppler_avg(W2(4, 5, 0, Om_GHz=50.0), ra, 0.163)
    S = p_d / p_d0 if p_d0 > 0 else None
    xp = S * XF / ((S - 1) * XF + 1) if S else None
    R["doppler_300K"] = dict(Pm_Igt0=round(p_d, 5), Pm_I0=round(p_d0, 8), S=S and round(S, 2), xp=xp and round(xp, 5))
    print(f"(c) Doppler 300 K: Pm(I>0)={p_d:.4f} Pm(I=0)={p_d0:.2e} S={S and round(S,1)} xp={xp and round(100*xp,2)}%")
    # (b') I=0 with decay at long tau, and faster RF (100 MHz -> 10 ns pi) at tau=17.2 ns
    _p0, _l0, _ne0 = w20.run(ra, tau=1e6, with_decay=True)
    R["decay_during_RF"]["I0_tau1e6"] = dict(Pm=round(_p0, 8), n_emit_expected_RF=round(_ne0, 6), **tau_meta(1e6))
    print(f"(b') I=0 tau=1e6 ns: Pm={R['decay_during_RF']['I0_tau1e6']['Pm']:.2e}")
    _RF["om2pi"] = 0.100   # 100 MHz -> 10 ns RF pi
    for tau_ns in [17.2, 1e3]:
        p, _, ne = w2.run(ra, tau=tau_ns, with_decay=True)
        p0, _, ne0 = w20.run(ra, tau=tau_ns, with_decay=True)
        R["decay_RF100MHz"] = R.get("decay_RF100MHz", {})
        R["decay_RF100MHz"][str(tau_ns)] = dict(Pm_Igt0=round(p, 5), Pm_I0=round(p0, 5), **tau_meta(tau_ns))
        print(f"(b'') RF 100 MHz tau={tau_ns}: Pm(I>0)={p:.4f} Pm(I=0)={p0:.4f}")
    _RF["om2pi"] = 0.010
    # (c') Doppler 300 K at the Om/A=10 optima
    R["doppler_300K_OmA10"] = {}
    for key in ["(4,5,3.5)", "(1,2,8.5)"]:
        ra2 = R["unitary_scan_OmA10"][key]["best_rf_area"]
        p_d = doppler_avg(W2(*[float(x) for x in key.strip("()").split(",")], Om_over_A=10.0), ra2, 0.163)
        w2i0 = W2(float(key.strip("()").split(",")[0]), float(key.strip("()").split(",")[1]), 0, Om_over_A=10.0)
        p_d0 = doppler_avg(w2i0, ra2, 0.163)
        S = p_d / p_d0 if p_d0 > 0 else None
        xp = S * XF / ((S - 1) * XF + 1) if S else None
        R["doppler_300K_OmA10"][key] = dict(Pm_Igt0=round(p_d, 5), Pm_I0=round(p_d0, 8),
                                             S=S and round(S, 2), xp=xp and round(xp, 5), rf_area=ra2)
        print(f"(c') Doppler 300K Om/A=10 {key}: Pm(I>0)={p_d:.4f} Pm(I=0)={p_d0:.2e} S={S and round(S,1)} xp={xp and round(100*xp,2)}%")
    # issue #3: decay in ALL segments (optical pulses included) vs RF-only decay, both operating points
    R["decay_all_segments"] = {}
    # all 8 heavy cases (2 tags x 2 taus x {full-I>0, full-I0, rf-I>0, rf-I0}) in ONE pool
    _jobs = []
    for tag, kw in [("Om50GHz", dict(Om_GHz=50.0)), ("OmA10", dict(Om_over_A=10.0))]:
        ra3 = R["unitary_scan_Om50GHz" if tag == "Om50GHz" else "unitary_scan_OmA10"]["(4,5,3.5)"]["best_rf_area"]
        for tau_ns in [17.2, 1000.0]:
            _jobs.append((tag, kw, ra3, tau_ns))
    def _decay_job(j):
        tag, kw, ra3, tau_ns = j
        a = W2(4, 5, 3.5, **kw); b = W2(4, 5, 0, **kw)
        return (tag, tau_ns, run_full_lindblad(a, ra3, tau_ns), run_full_lindblad(b, ra3, tau_ns),
                a.run(ra3, tau=tau_ns, with_decay=True), b.run(ra3, tau=tau_ns, with_decay=True))
    with Pool(processes=min(8, os.cpu_count() or 1)) as _pool:
        _res = _pool.map(_decay_job, _jobs)
    for tag, kw in [("Om50GHz", dict(Om_GHz=50.0)), ("OmA10", dict(Om_over_A=10.0))]:
        R["decay_all_segments"][tag] = {}
    for (tag, tau_ns, full_i1, full_i0, rf_t1, rf_t0) in _res:
        rf_i1, _, ne_rf = rf_t1
        rf_i0, _, ne0_rf = rf_t0
        S = full_i1["Pm"] / full_i0["Pm"] if full_i0["Pm"] > 0 else None
        xp = S * XF / ((S - 1) * XF + 1) if S else None
        R["decay_all_segments"][tag][str(tau_ns)] = dict(
            full=dict(Pm_Igt0=round(full_i1["Pm"], 6), Pm_I0=round(full_i0["Pm"], 8),
                      n_emit_total=round(full_i1["n_emit_total"], 5),
                      n_emit_optical=round(full_i1["n_emit_optical"], 6),
                      n_emit_RF=round(full_i1["n_emit_RF"], 5), S=S and round(S, 2),
                      xp=xp and round(xp, 5),
                      solver_nfev=full_i1["solver_nfev"], solver_steps=full_i1["solver_steps"]),
            rf_only_decay=dict(Pm_Igt0=round(rf_i1, 6), Pm_I0=round(rf_i0, 8),
                               n_emit_RF=round(ne_rf, 5), n_emit_RF_I0=round(ne0_rf, 6)),
            **tau_meta(tau_ns))
        print(f"(#3) {tag} tau={tau_ns}: full-Lindblad Pm(I>0)={full_i1['Pm']:.4f} "
              f"Pm(I=0)={full_i0['Pm']:.2e} n_emit_opt={full_i1['n_emit_optical']:.4f} | "
              f"RF-only Pm(I>0)={rf_i1:.4f} Pm(I=0)={rf_i0:.2e}")
    # NOTE: atomic-235U evaluation lives only in atomic_u235.py (results_atomic_U235.json,
    # CONDITIONAL on #30-verified A(7M7)). The earlier block here used withdrawn wrong
    # isotope/level assignments (371.28 MHz = U-233 7M7; -68.3457 MHz = 5K5) and was removed
    # (issue #27, commits a390518/8e9badc).
    safe_dump_json(OUT, R, indent=1, default=float)
    print("saved", OUT)
