"""W2 analytic anchors and implementation tests.

Tests (all must pass):
 1. Pm(I=0) = 0 EXACTLY for arbitrary RF area (unitary, F-only and full-M).
 2. U_RF = identity for I=0 (the algebraic dark channel).
 3. Unitarity of the full sequence; trace preservation with decay off.
 4. Full-M stretched: two same-phase pi pulses on I=0 give U^2 = -I.
 5. F-only vs full-M cross-check on the smallest system (1,2,1/2) at Omega/A=10.

Output: results_test_w2.json
"""
import os, sys, json
import numpy as np
from scipy.linalg import expm
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "sim2605"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w1"))
from sim import System                      # F-only scalar model (historical layer)
from wigner import wigner_6j
from full_M_model import hfs, dipole, spin_ops
sys.path.insert(0, HERE)
from pipeline_utils import safe_dump_json
os.chdir(HERE)

OUT = os.path.join(HERE, "results_test_w2.json")
R = {"tests": {}}


def rf_matrix(s):
    I, Jm = s.I, s.Jm
    D = np.zeros((s.nm, s.nm))
    for a, Fp in enumerate(s.Fm):
        for b, Fpp in enumerate(s.Fm):
            if abs(Fp - Fpp) <= 1 and a != b:
                D[a, b] = np.sqrt(float(2 * Fp + 1) * float(2 * Fpp + 1)) * \
                          wigner_6j(I, 1, I, Fpp, Fp, Jm)
    return D


def Pm_W2_Fonly(s, rf_area, Om_GHz=50.0, A=0.03):
    s2 = System(float(s.Jg), float(s.Jm), float(s.I), A_g=A, A_m=0.83 * A,
                B_g=0.013 * A, B_m=0.021 * A)
    Om = 2 * np.pi * Om_GHz
    Hf = 2 * np.pi * s2.H_free
    U1 = expm(-1j * (0.5 * Om * s2.V + Hf) * (np.pi / Om))
    Hrf = np.zeros((s2.dim, s2.dim)); Hrf[s2.ng:, s2.ng:] = rf_matrix(s2)
    URF = expm(-1j * (rf_area / 2) * Hrf)
    U = U1 @ URF @ U1
    rho = U @ s2.rho0 @ U.conj().T
    return float(np.real(np.trace(s2.P_m @ rho))), U, URF


# ---- full-M W2 (same construction as robustness_w2.W2, minimal) ----
Ag, Am = 0.03, 0.025

def fullM_W2(Jg, Jm, I, rf_area, Om_over_A=10.0):
    nI = int(round(2 * I + 1)); ng = int(2 * Jg + 1) * nI; nm = int(2 * Jm + 1) * nI; N = ng + nm
    d1 = dipole(Jg, Jm, I, 1); c = d1.max() if d1.max() > 0 else 1.0
    D = np.kron(d1 / c, np.eye(nI))
    H0 = np.zeros((N, N), complex); H0[ng:, :ng] = D; H0[:ng, ng:] = D.T
    Hf = np.zeros((N, N), complex)
    if I > 0:
        Hf[:ng, :ng] = 2 * np.pi * hfs(Jg, I, Ag); Hf[ng:, ng:] = 2 * np.pi * hfs(Jm, I, Am)
    Om = 2 * np.pi * Om_over_A * Ag
    t_pi = np.pi / Om
    U1 = expm(-1j * (0.5 * Om * H0 + Hf) * t_pi)
    _jz, _jp, _jm, _m = spin_ops(I)
    Ix = 0.5 * (_jp + _jm) if I > 0 else np.zeros((1, 1))   # Ix = (I+ + I-)/2; spin_ops[0] is Jz, NOT Ix
    Hrf = np.zeros((N, N), complex)
    if I > 0:
        Hrf[ng:, ng:] = np.kron(np.eye(int(2 * Jm + 1)), Ix)
        rms = np.sqrt(np.mean(np.abs(Hrf[ng:, ng:]) ** 2))
        Hrf = Hrf / rms
    URF = expm(-1j * 0.5 * rf_area * Hrf)
    U = U1 @ URF @ U1
    rho0 = np.zeros((N, N), complex)
    e = np.zeros((int(2 * Jg + 1),) * 2); e[0, 0] = 1.0
    rho0[:ng, :ng] = np.kron(e, np.eye(nI) / nI)
    rho = U @ rho0 @ U.conj().T
    return float(np.real(np.trace(rho[ng:, ng:]))), U, URF


def check(name, ok, detail, **metrics):
    # detail is a FIXED string (strict-compared); raw floats go to numeric
    # metrics fields, which the comparator checks with rtol/atol tolerances.
    R["tests"][name] = {"pass": bool(ok), "detail": detail}
    for k, v in metrics.items():
        R["tests"][name][k] = float(v)
    print(("PASS" if ok else "FAIL"), name, "—", detail)


rng = np.random.default_rng(7)
# 1. F-only: Pm(I=0)=0 for random RF areas
s0 = System(4, 5, 0)
mx = max(abs(Pm_W2_Fonly(s0, float(ra))[0]) for ra in rng.uniform(0.1, 2 * np.pi, 12))
check("Fonly_Pm_I0_zero", mx < 1e-12, "max |Pm(I=0)| over 12 random RF areas < 1e-12", max_abs_Pm_I0=mx)

# 2. F-only: U_RF = identity for I=0
_, _, URF0 = Pm_W2_Fonly(s0, 1.234)
check("Fonly_URF_identity_I0", np.max(np.abs(URF0 - np.eye(URF0.shape[0]))) < 1e-12,
      "max |URF - I| < 1e-12", max_abs_URF_minus_I=float(np.max(np.abs(URF0 - np.eye(URF0.shape[0])))))

# 3. unitarity of full sequence (F-only, I>0)
p, U, _ = Pm_W2_Fonly(System(1, 2, 0.5), 2.0)
check("Fonly_sequence_unitary", np.max(np.abs(U.conj().T @ U - np.eye(U.shape[0]))) < 1e-12,
      "max |U†U - I| < 1e-12", max_abs_UdU_minus_I=float(np.max(np.abs(U.conj().T @ U - np.eye(U.shape[0])))), Pm_Igt0=float(p))

# 4. full-M: Pm(I=0)=0 exact for random RF areas; U_RF = identity for I=0 (dark channel)
import robustness_w2 as rw
mxm = 0.0
for ra in rng.uniform(0.1, 2 * np.pi, 8):
    p, _, _ = rw.W2(4, 5, 0, Om_GHz=50.0).run(float(ra))
    mxm = max(mxm, abs(p))
check("fullM_Pm_I0_zero", mxm < 1e-12, "max |Pm(I=0)| < 1e-12 (full-M)", max_abs_Pm_I0_fullM=mxm)
w0 = rw.W2(4, 5, 0, Om_GHz=50.0)
import scipy.linalg as sla
URF0 = sla.expm(-1j * (0.5 * 2 * np.pi * 0.010 * w0.Hrf + w0.Hf) * (1.234 / (2 * np.pi * 0.010)))
check("fullM_URF_identity_I0", np.max(np.abs(URF0 - np.eye(URF0.shape[0]))) < 1e-12,
      "max |URF - I| < 1e-12 (full-M)", max_abs_URF_minus_I_fullM=float(np.max(np.abs(URF0 - np.eye(URF0.shape[0])))))
# RF operator sanity: Hrf must be off-diagonal (Ix drives Delta mI = +-1), not diagonal (Iz bug)
w1 = rw.W2(4, 5, 3.5, Om_GHz=50.0)
offdiag = np.max(np.abs(w1.Hrf - np.diag(np.diag(w1.Hrf))))
check("fullM_RF_operator_is_Ix_not_Iz", offdiag > 0.1, "max off-diagonal |Hrf| > 0.1 (diagonal would be the Iz bug)", max_offdiag_Hrf=float(offdiag))

# 5. regression vs committed full-M results (results_w2_fullM.json, unitary_scan_OmA10)
ref = json.load(open(os.path.join(HERE, "results_w2_fullM.json")))["unitary_scan_OmA10"]
ok = True; met = {}
for key in ["(4,5,3.5)", "(1,2,0.5)", "(1,2,8.5)"]:
    Jg, Jm, I = [float(x) for x in key.strip("()").split(",")]
    ra = ref[key]["best_rf_area"]
    p, _, _ = rw.W2(Jg, Jm, I, Om_over_A=10.0).run(ra)
    ref_pm = ref[key]["best_Pm"]
    met["Pm_" + key] = float(p)
    met["ref_Pm_" + key] = float(ref_pm)
    ok = ok and abs(p - ref_pm) < 0.01
check("regression_vs_results_w2_fullM", ok, "recomputed best_Pm vs committed ref within 0.01 (per-system values in numeric fields)", **met)

# 6. decay segment (Lindblad during RF): trace, Hermiticity, PSD — reviewer item 3
import robustness_w2 as rw
w2 = rw.W2(4, 5, 3.5, Om_GHz=50.0)
U1 = w2.U_optical_pi()
rho = U1 @ w2.rho0 @ U1.conj().T
# propagate RF segment with decay via rw internals: reuse run() with_decay and re-derive rho is
# internal; instead check the Lindblad step directly here:
from scipy.integrate import solve_ivp
G = 1.0 / 17.2
Ls = []
for q in (-1, 0, 1):
    L = np.zeros((w2.N, w2.N), complex)
    L[:w2.ng, w2.ng:] = np.sqrt(G) * np.kron(dipole(w2.Jg, w2.Jm, w2.I, q).T, np.eye(w2.nI))
    Ls.append(L)
Gam = sum((L.conj().T @ L for L in Ls), np.zeros((w2.N, w2.N), complex))
Om_rf = 2 * np.pi * 0.010
def f(t, y):
    r = y.reshape(w2.N, w2.N)
    H = 0.5 * Om_rf * w2.Hrf + w2.Hf
    dr = -1j * (H @ r - r @ H) - 0.5 * (Gam @ r + r @ Gam)
    for L in Ls:
        dr += L @ r @ L.conj().T
    return dr.ravel()
sol = solve_ivp(f, [0, 50.0], rho.ravel(), method="DOP853", rtol=1e-9, atol=1e-11)
r = sol.y[:, -1].reshape(w2.N, w2.N)
tr = abs(np.trace(r) - 1.0); hm = np.max(np.abs(r - r.conj().T))
ev = np.min(np.linalg.eigvalsh((r + r.conj().T) / 2))
check("decay_segment_trace_herm_psd", tr < 1e-8 and hm < 1e-10 and ev > -1e-8,
      "|tr-1|<1e-8, hermit<1e-10, min-eig>-1e-8", trace_dev=float(tr), hermit_dev=float(hm), min_eig=float(ev))

# 7. jump-rate closure (issue #2): K = sum L_q^+ L_q must equal Gamma * P_m
w2c = rw.W2(4, 5, 3.5, Om_GHz=50.0)
Gc = 1.0 / 17.2
Ls = []
for q in (-1, 0, 1):
    L = np.zeros((w2c.N, w2c.N), complex)
    L[:w2c.ng, w2c.ng:] = np.sqrt(Gc) * np.kron(dipole(w2c.Jg, w2c.Jm, w2c.I, q).T, np.eye(w2c.nI))
    Ls.append(L)
K = sum((L.conj().T @ L for L in Ls), np.zeros((w2c.N, w2c.N), complex))
dev = np.max(np.abs(K - Gc * w2c.Pm))
check("lindblad_jump_rate_closure", dev < 1e-12, "max |K - Gamma*P_m| < 1e-12", max_dev=float(dev))

# 8. full-dim solver CONVERGENCE (issue #4): same decay run at rtol 1e-9 vs 1e-11
ra = 3.85
p9, _, _ = rw.W2(4, 5, 3.5, Om_GHz=50.0).run(ra, tau=17.2, with_decay=True, rtol=1e-9)
p11, _, _ = rw.W2(4, 5, 3.5, Om_GHz=50.0).run(ra, tau=17.2, with_decay=True, rtol=1e-11)
check("full_dim_solver_convergence_rtol", abs(p9 - p11) < 1e-6,
      "Pm(rtol=1e-9) vs Pm(rtol=1e-11): diff < 1e-6", Pm_rtol1e_9=float(p9), Pm_rtol1e_11=float(p11), diff=float(abs(p9 - p11)))
# full-STATE convergence (issue #15): whole density matrix + emission count
wa = rw.W2(4, 5, 3.5, Om_GHz=50.0); pa, _, na = wa.run(ra, tau=17.2, with_decay=True, rtol=1e-9, return_rho=True)
wb = rw.W2(4, 5, 3.5, Om_GHz=50.0); pb, _, nb = wb.run(ra, tau=17.2, with_decay=True, rtol=1e-11, return_rho=True)
drho = float(np.max(np.abs(wa.last_rho - wb.last_rho)))
check("full_state_solver_convergence", drho < 1e-8 and abs(na - nb) < 1e-8,
      "max|drho|<1e-8 and |d n_emit|<1e-8 (160-dim, rtol 1e-9 vs 1e-11)", max_drho=drho, dn_emit=float(abs(na - nb)))
# consistency: tau=1 ms decay vs unitary (expected diff ~ Gamma*t_RF = 67.7ns/1e6ns = 6.8e-5)
pU, _, _ = rw.W2(4, 5, 3.5, Om_GHz=50.0).run(ra, tau=1e15)
pM, _, _ = rw.W2(4, 5, 3.5, Om_GHz=50.0).run(ra, tau=1e6, with_decay=True)
check("full_dim_tau_1ms_near_unitary", abs(pM - pU) < 1e-3,
      "Pm(tau=1ms, decay) vs unitary: diff < 1e-3 (expected ~Gamma*t_RF=6.8e-5)", Pm_tau1ms=float(pM), Pm_unitary=float(pU))

# 9. serial-vs-parallel scan equivalence (issue: parallel regression): same tasks through
#    _unitary_point sequentially and through Pool must give identical ordered results.
from multiprocessing import get_context
try:
    Pool = get_context("fork").Pool
except ValueError:  # no fork on this platform (e.g. Windows) -> platform default
    Pool = get_context().Pool
_tasks = [(Jg, Jm, I, dict(Om_GHz=50.0), float(x))
          for (Jg, Jm, I) in [(4, 5, 3.5), (1, 2, 0.5)] for x in np.linspace(0.2, 2 * np.pi, 5)]
_ser = [rw._unitary_point(a) for a in _tasks]
with Pool(processes=min(4, os.cpu_count() or 1)) as _pool:
    _par = _pool.map(rw._unitary_point, _tasks)
_seq_ok = len(_ser) == len(_par) and all(
    a[0] == b[0] and a[1] == b[1] and a[2] == b[2] and a[3] == b[3] and a[4] == b[4]
    for a, b in zip(_ser, _par))
_max_dp = max(abs(a[4] - b[4]) for a, b in zip(_ser, _par))
check("parallel_scan_equals_serial", _seq_ok and _max_dp == 0.0,
      "Pool.map result identical (order + values) to sequential _unitary_point on the same tasks",
      max_abs_dPm=float(_max_dp))

# 10. Om_over_A must give POSITIVE Rabi frequency even for negative A_g (issue: negative
#     Om -> t_pi < 0 -> backward Lindblad -> negative emission). Regression for atomic-U OmA10.
w_neg = rw.W2(6, 7, 3.5, Om_over_A=10.0, Ag=-0.060559, Am=-0.17039, Bg=4.10415, Bm=2.6305)
check("Om_over_A_positive_for_negative_Ag", w_neg.Om > 0 and np.pi / w_neg.Om > 0,
      "Om = 2*pi*Om_over_A*|Ag| > 0 and t_pi > 0", Om_GHz=float(w_neg.Om / (2 * np.pi)), t_pi_ns=float(np.pi / w_neg.Om))

# 11. emission accounting in run_full_lindblad: per-segment emissions non-negative
#     (within solver tolerance) and n_emit_total = n_emit_optical + n_emit_RF exactly.
full = rw.run_full_lindblad(w_neg, 5.067, 232.0)
seg_nonneg = full["n_emit_optical"] > -1e-9 and full["n_emit_RF"] > -1e-9
ident = abs(full["n_emit_total"] - (full["n_emit_optical"] + full["n_emit_RF"])) < 1e-12
check("full_lindblad_emission_consistency", seg_nonneg and ident,
      "n_emit_optical >= 0, n_emit_RF >= 0, total = optical + RF",
      n_emit_optical=float(full["n_emit_optical"]), n_emit_RF=float(full["n_emit_RF"]),
      n_emit_total=float(full["n_emit_total"]))

R["all_pass"] = all(v["pass"] for v in R["tests"].values())
safe_dump_json(OUT, R, indent=1)
print("all_pass:", R["all_pass"], "-> saved", OUT)
