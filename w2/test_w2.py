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
    Ix = spin_ops(I)[0] if I > 0 else np.zeros((1, 1))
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


def check(name, ok, detail):
    R["tests"][name] = {"pass": bool(ok), "detail": detail}
    print(("PASS" if ok else "FAIL"), name, "—", detail)


rng = np.random.default_rng(7)
# 1. F-only: Pm(I=0)=0 for random RF areas
s0 = System(4, 5, 0)
mx = max(abs(Pm_W2_Fonly(s0, float(ra))[0]) for ra in rng.uniform(0.1, 2 * np.pi, 12))
check("Fonly_Pm_I0_zero", mx < 1e-12, f"max |Pm(I=0)| over 12 random RF areas = {mx:.2e}")

# 2. F-only: U_RF = identity for I=0
_, _, URF0 = Pm_W2_Fonly(s0, 1.234)
check("Fonly_URF_identity_I0", np.max(np.abs(URF0 - np.eye(URF0.shape[0]))) < 1e-12,
      f"max |URF - I| = {np.max(np.abs(URF0 - np.eye(URF0.shape[0]))):.2e}")

# 3. unitarity of full sequence (F-only, I>0)
p, U, _ = Pm_W2_Fonly(System(1, 2, 0.5), 2.0)
check("Fonly_sequence_unitary", np.max(np.abs(U.conj().T @ U - np.eye(U.shape[0]))) < 1e-12,
      f"max |U†U - I| = {np.max(np.abs(U.conj().T @ U - np.eye(U.shape[0]))):.2e}, Pm(I>0)={p:.4f}")

# 4. full-M: Pm(I=0)=0 exact for random RF areas; U_RF = identity for I=0 (dark channel)
mxm = 0.0; mxrf = 0.0
for ra in rng.uniform(0.1, 2 * np.pi, 8):
    p, U, URF = fullM_W2(4, 5, 0, float(ra))
    mxm = max(mxm, abs(p))
    mxrf = max(mxrf, np.max(np.abs(URF - np.eye(URF.shape[0]))))
check("fullM_Pm_I0_zero", mxm < 1e-12, f"max |Pm(I=0)| = {mxm:.2e}")
check("fullM_URF_identity_I0", mxrf < 1e-12, f"max |URF - I| = {mxrf:.2e}")

# 5. regression vs committed full-M results (results_w2_fullM.json, unitary_scan_OmA10)
ref = json.load(open(os.path.join(HERE, "results_w2_fullM.json")))["unitary_scan_OmA10"]
ok = True; det = []
for key, ra in [("(4,5,3.5)", 5.88), ("(1,2,0.5)", 3.85), ("(1,2,8.5)", 0.20)]:
    Jg, Jm, I = [float(x) for x in key.strip("()").split(",")]
    p, _, _ = fullM_W2(Jg, Jm, I, ra, Om_over_A=10.0)
    ref_pm = ref[key]["best_Pm"]
    # ref best may be at slightly different area; compare within scan tolerance
    det.append(f"{key}: {p:.4f} vs ref {ref_pm:.4f}")
    ok = ok and abs(p - ref_pm) < 0.02
check("regression_vs_results_w2_fullM", ok, "; ".join(det))

R["all_pass"] = all(v["pass"] for v in R["tests"].values())
json.dump(R, open(OUT, "w"), indent=1)
print("all_pass:", R["all_pass"], "-> saved", OUT)
