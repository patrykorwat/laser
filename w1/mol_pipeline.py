"""Item 1 simulated: molecule -> model parameters -> Pm pipeline (quantum chemistry).

Demo: FeH (open-shell, paramagnetic; Fe has I=0 isotopes 54,56,58 and 57Fe I=1/2).
  1. UHF ground state (def2-SVP) -> S, spin density at Fe nucleus -> Fermi-contact A_HF
  2. TDA excited states -> excitation energy w0, oscillator strength f -> dipole d
  3. Einstein A -> radiative lifetime tau of the excited state
  4. feed (Jg, Jm, I, A_HF) into sim.System -> Pm at the 2*pi single pulse (W1)
Sanity check of the hyperfine formula on the H atom (1420 MHz).

Run with .venvqc/bin/python (pyscf). For actinides (UCl4 etc.) the same pipeline
needs relativistic methods (DIRAC/ORCA 4-component or DKH/SOC-DFT) — heavier.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(os.path.dirname(HERE), 'sim2605')  # sim2605/ (sim.py, wigner.py)
sys.path.insert(0, ROOT)   # sim2605 root (sim.py, wigner.py)
os.chdir(HERE)             # outputs land next to this script

import json
import numpy as np
from pyscf import gto, scf, tdscf

R = {}

# ---------- constants ----------
MU0 = 4e-7 * np.pi
MU_B = 9.2740100783e-24
MU_N = 5.0507837461e-27
H_PLANCK = 6.62607015e-34
G_E = 2.00231930436
A0 = 5.29177210903e-11
E_AU_DIPOLE = 8.4783536255e-30   # e*a0 in C*m
M_E = 9.1093837015e-31
HBAR = 1.054571817e-34
C = 2.99792458e8
EPS0 = 8.8541878128e-12


def fermi_contact_MHz(mol, mf, nuc_idx=0, g_N=1.0):
    """Isotropic Fermi-contact hyperfine A [MHz] from UHF spin density at a nucleus."""
    dm = mf.make_rdm1()                      # (2, nao, nao), alpha/beta
    coords = np.zeros((1, 3))
    phi0 = mol.eval_gto("GTOval_sph", coords)[0]          # (nao,) at nucleus
    rho_s = np.einsum('pq,p,q->', dm[0] - dm[1], phi0, phi0).real   # spin density, a.u. (a0^-3)
    rho_SI = rho_s / A0**3
    # A_iso = (8 pi/3)(mu0/4pi) g_e mu_B g_N mu_N |psi(0)|^2 / h  (calibrated on H: 1420 MHz)
    A_hz = (8 * np.pi / 3) * (MU0 / (4 * np.pi)) * G_E * MU_B * g_N * MU_N * rho_SI / H_PLANCK
    return A_hz / 1e6, rho_s


# ---------- sanity: H atom hyperfine (expect ~1420 MHz) ----------
molH = gto.M(atom="H 0 0 0", basis="ccpvtz", spin=1, verbose=0)
mfH = scf.UHF(molH).run()
A_H, rho_H = fermi_contact_MHz(molH, mfH, g_N=5.5856947)   # proton g
print(f"sanity: H atom A_iso = {A_H:.1f} MHz (exp 1420.4 MHz)")
R["sanity_H_A_MHz"] = A_H

# ---------- demo molecule: FeH ----------
mol = gto.M(
    atom="Fe 0 0 0; H 0 0 1.60",
    basis="def2-svp",
    spin=3,          # quartet ground state (4Delta)
    verbose=0,
)
mf = scf.UHF(mol).run()
print(f"FeH UHF: E = {mf.e_tot:.6f} Ha, S^2 = {mf.spin_square()[0]:.3f} (expect S=3/2, S^2=3.75)")
R["FeH_E_tot"] = mf.e_tot
R["FeH_S2"] = float(mf.spin_square()[0])

# hyperfine at Fe nucleus; 57Fe: I=1/2, mu = +0.09044 mu_N -> g_N = 2*mu/I? g_N = mu/(I mu_N) = 0.18088
g_N_57Fe = 0.18088
A_Fe, rho_Fe = fermi_contact_MHz(mol, mf, nuc_idx=0, g_N=g_N_57Fe)
print(f"FeH Fermi-contact A_iso(57Fe) = {A_Fe:.1f} MHz  (spin density at Fe: {rho_Fe:.4f} a.u.)")
R["FeH_A_Fermi_MHz"] = A_Fe

# ---------- excited states: TDA ----------
td = tdscf.TDA(mf)
td.nstates = 12
td.conv_tol = 1e-5
e, v = td.kernel()
osc = td.oscillator_strength()
print("\nTDA excited states (w [eV], f):")
states = []
for i in range(len(e)):
    print(f"  state {i}: {e[i]*27.2114:.3f} eV, f = {osc[i]:.5f}")
    states.append(dict(E_eV=float(e[i]*27.2114), f=float(osc[i])))
R["FeH_TDA_states"] = states

# pick lowest state with f > 0.01 as the working transition
work = next((s for s in states if s["f"] > 0.01), states[0])
w0_eV = work["E_eV"]; f = work["f"]
w0 = w0_eV * 1.602176634e-19 / HBAR          # rad/s
# oscillator strength -> dipole: f = (2 m_e w)/(3 hbar e^2) |d|^2
E_CHARGE = 1.602176634e-19
d = np.sqrt(f * 3 * HBAR * E_CHARGE**2 / (2 * M_E * w0))
d_D = d / 3.33564e-30
print(f"\nworking transition: w0 = {w0_eV:.3f} eV ({w0/C*1e6:.1f} um), f = {f:.4f}, d = {d_D:.3f} D")
R["w0_eV"] = w0_eV; R["f"] = f; R["d_Debye"] = d_D

# ---------- radiative lifetime of the excited state (Einstein A, single channel) ----------
A_ein = w0**3 * d**2 / (3 * np.pi * EPS0 * HBAR * C**3)
tau = 1 / A_ein
print(f"Einstein A = {A_ein:.3e} /s -> tau = {tau*1e9:.2f} ns (if only this decay channel; real states: branching)")
R["tau_rad_ns"] = tau * 1e9

# ---------- feed into the separation model ----------
# FeH ground state: X 4Delta -> Lambda = 2 (NOT 3), S = 3/2; lowest rotational level Omega = 7/2
# (spectroscopy: X 4Delta_7/2, first rotational line J = 9/2 <- 7/2).
# Use Jg = Lambda + S = 3.5 (case-a approx), Jm = Jg + 1 = 4.5; I(57Fe) = 1/2.
# NOTE: in the IMPULSIVE limit Pm depends only on (Jg,Jm,I) -- A_HF does not enter V.
# A_HF enters the FULL model at finite Omega (H_free during pulse), computed below.
Jg, Jm, I = 3.5, 4.5, 0.5
A_HF_GHz = abs(A_Fe) / 1e3   # MHz -> GHz
from sim import System
from scipy.linalg import expm
s = System(Jg, Jm, I)
U = expm(-1j * np.pi * s.V)   # single 2*pi pulse, impulsive
Pm_2pi = float(np.real(np.trace(s.P_m @ (U @ s.rho0 @ U.conj().T))))
s0 = System(Jg, Jm, 0)
U0 = expm(-1j * np.pi * s0.V)
Pm_I0 = float(np.real(np.trace(s0.P_m @ (U0 @ s0.rho0 @ U0.conj().T))))
def Pm_full(Om_GHz, area=2*np.pi):
    s2 = System(Jg, Jm, I, A_g=A_HF_GHz, A_m=A_HF_GHz)
    Om = 2*np.pi*Om_GHz; Hf = 2*np.pi*s2.H_free
    Uf = expm(-1j*(0.5*Om*s2.V + Hf)*(area/Om))
    return float(np.real(np.trace(s2.P_m @ (Uf @ s2.rho0 @ Uf.conj().T))))
full = {Om: round(Pm_full(Om),4) for Om in [1,5,10,50,200,1000]}
print(f"W1 2pi, FeH QC params (Jg={Jg},Jm={Jm},I={I},A_HF={A_HF_GHz:.4f} GHz):")
print(f"  impulsive Pm(I>0)={Pm_2pi:.4f} (A_HF-independent), Pm(I=0)={Pm_I0:.2e}")
print(f"  full model Pm(I>0) vs Om/2pi GHz: {full}  <- A_HF enters here")
R["W1_from_QC"] = dict(Jg=Jg, Jm=Jm, I=I, A_HF_GHz=A_HF_GHz, Pm_2pi_impulsive=Pm_2pi,
                       Pm_I0=Pm_I0, Pm_full_vs_Om=full, w0_eV=w0_eV, d_Debye=d_D,
                       tau_rad_ns=tau*1e9,
                       note="FeH model only; NOT the U-like model case (4,5,7/2) in separation_sim.py")

with open("results_mol.json", "w") as fp:
    json.dump(R, fp, indent=1, default=float)
print("saved results_mol.json")
