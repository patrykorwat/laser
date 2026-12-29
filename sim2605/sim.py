"""Reproduction of the simulation in arXiv:2605.00959 (Levitt, 2026).

Model (as stated in the paper):
  - two electronic states |g,Jg>, |m,Jm>, energy separation w0 (rotating frame removes it)
  - nuclear spin I -> hyperfine levels F, |J-I| <= F <= J+I
  - dipole coupling amplitudes c_{F F'} from Wigner 6j, Eq. (1), Delta F = 0,+-1
  - H_drive = (Om/2) * [[0, C],[C^T, 0]]  (broadband pulse, all channels in phase)
  - H_free  = diag( E_g(F) ) (+) diag( E_m(F') ),  E_J(F) = (A_J/2)[F(F+1)-J(J+1)-I(I+1)]
  - rho0 = sum_F w_F |g,F><g,F|,  w_F = (2F+1)/sum_F(2F+1)   (thermal / high-T)
  - Ramsey sequence: U1 = exp(-i H_drive pi/Om), U_tau = exp(-i H_free tau), U2 = U1^dagger
  - Pm = Tr( P_m rho_f ),  rho_f = U2 U_tau U1 rho0 U1^dagger U_tau^dagger U2^dagger
"""
import numpy as np
from scipy.linalg import expm
from fractions import Fraction
from wigner import c_coupling, wigner_6j


def fr(x):
    return Fraction(x).limit_denominator(10**6)


def F_range(J, I):
    J, I = fr(J), fr(I)
    lo = abs(J - I)
    Fs = []
    F = lo
    while F <= J + I:
        Fs.append(F)
        F += 1
    return Fs


class System:
    def __init__(self, Jg, Jm, I, A_g=1.0, A_m=1.0, B_g=0.0, B_m=0.0):
        """A_g, A_m: hyperfine constants in the same units as frequencies (e.g. GHz).
        B_g, B_m: small quadrupole-like term B*K(K+1) (breaks commensurability)."""
        self.Jg, self.Jm, self.I = fr(Jg), fr(Jm), fr(I)
        self.Fg = F_range(Jg, I)
        self.Fm = F_range(Jm, I)
        self.ng, self.nm = len(self.Fg), len(self.Fm)
        self.dim = self.ng + self.nm
        self.A_g, self.A_m = A_g, A_m
        # coupling matrix C[F, F'] = c_{F F'}
        C = np.zeros((self.ng, self.nm))
        for i, F in enumerate(self.Fg):
            for j, Fp in enumerate(self.Fm):
                C[i, j] = c_coupling(F, Fp, self.Jg, self.Jm, self.I)
        self.C = C
        self.n_channels = int(np.count_nonzero(np.abs(C) > 1e-14))
        # "pulse calibrated to area pi on the root-mean-square coupling":
        # c_rms^2 = (1/n_channels) * sum_{channels} c^2 ;  H_drive = (Om/2) C / c_rms
        self.c_rms = float(np.sqrt((C ** 2).sum() / self.n_channels))
        self.Cn = C / self.c_rms  # normalized coupling used in H_drive
        # V = [[0, Cn],[Cn^T, 0]] ; H_drive = (Om/2) V  with normalized coupling Cn
        V = np.zeros((self.dim, self.dim))
        V[:self.ng, self.ng:] = self.Cn
        V[self.ng:, :self.ng] = self.Cn.T
        self.V = V
        # H_free (rotating frame): hyperfine energies
        def E(F, J, A, B):
            K = float(F) * (float(F) + 1) - float(J) * (float(J) + 1) - float(self.I) * (float(self.I) + 1)
            return float(A / 2) * K + float(B) * K * (K + 1)
        Eg = np.array([E(F, self.Jg, A_g, B_g) for F in self.Fg])
        Em = np.array([E(F, self.Jm, A_m, B_m) for F in self.Fm])
        self.H_free = np.diag(np.concatenate([Eg, Em]))
        self.P_m = np.diag(np.concatenate([np.zeros(self.ng), np.ones(self.nm)]))
        # thermal initial state
        w = np.array([float(2 * F + 1) for F in self.Fg])
        w /= w.sum()
        self.rho0 = np.diag(np.concatenate([w, np.zeros(self.nm)]))

    def H_drive(self, Om_GHz):
        """Om_GHz in cycles/GHz -> angular frequency rad/ns (x 2pi)."""
        return 0.5 * 2 * np.pi * Om_GHz * self.V

    def H_free_rad(self, A_g_GHz, A_m_GHz):
        """Rebuild H_free in rad/ns from hyperfine constants in GHz."""
        return 2 * np.pi * self.H_free  # H_free was built with A in GHz

    def propagate(self, Om_GHz, tau_ns, pulse_area=np.pi, model="paper"):
        """Om_GHz: Rabi frequency in GHz (cycles); tau_ns in ns.
           model='paper': U1 = exp(-i H_drive * area/Om)  (H_free off during pulse)
           model='full' : U1 = exp(-i (H_drive + H_free) * area/Om)"""
        Om = 2 * np.pi * Om_GHz          # rad/ns
        Hf = 2 * np.pi * self.H_free     # rad/ns
        tp = pulse_area / Om             # ns
        if model == "paper":
            U1 = expm(-1j * self.H_drive(Om_GHz) * tp)
        else:
            U1 = expm(-1j * (self.H_drive(Om_GHz) + Hf) * tp)
        Utau = expm(-1j * Hf * tau_ns)
        U2 = U1.conj().T
        rho = U2 @ Utau @ U1 @ self.rho0 @ U1.conj().T @ Utau.conj().T @ U2.conj().T
        return float(np.real(np.trace(self.P_m @ rho))), rho

    def Pm_dephased(self, pulse_area=np.pi):
        """Analytic dephased (impulsive) limit: U1 = exp(-i area/2 V),
        dark interval with full dephasing between hyperfine levels:
        rho -> diag(U1 rho0 U1^dag) in the energy eigenbasis, then U2 = U1^dag."""
        U1 = expm(-1j * (pulse_area / 2.0) * self.V)
        rho1 = U1 @ self.rho0 @ U1.conj().T
        D = np.diag(np.diag(rho1))  # dephasing kills off-diagonal coherences
        A = U1 @ self.P_m @ U1.conj().T
        return float(np.real(np.trace(A @ D)))

    def Pm_dephased_scan_area(self, areas):
        return [self.Pm_dephased(a) for a in areas]


TABLE_I = [
    # Jg, Jm, I, dim, Pm(paper), example
    (1, 2, "1/2", 4, 0.368),
    ("5/2", "7/2", "1/2", 4, 0.270),
    ("3/2", "5/2", "3/2", 8, 0.420),
    ("7/2", "9/2", "3/2", 8, 0.403),
    (2, 3, "5/2", 11, 0.470),
    (3, 4, "7/2", 15, 0.467),
    (4, 5, "7/2", 16, 0.444),
    ("9/2", "11/2", "7/2", 16, 0.428),
    (5, 6, "9/2", 20, 0.454),
    (6, 7, "9/2", 20, 0.431),
]


def parse(x):
    return float(Fraction(str(x)))


if __name__ == "__main__":
    print("=== Table I reproduction (dephased impulsive limit, pi pulse) ===")
    print(f"{'Jg':>4} {'Jm':>4} {'I':>4} {'dim':>4} {'nchan':>5} {'Pm_sim':>8} {'Pm_paper':>8} {'diff':>9}")
    for Jg, Jm, I, dim, Pm_paper in TABLE_I:
        s = System(parse(Jg), parse(Jm), parse(I))
        Pm = s.Pm_dephased(np.pi)
        print(f"{str(Jg):>4} {str(Jm):>4} {str(I):>4} {s.dim:>4} {s.n_channels:>5} {Pm:8.4f} {Pm_paper:8.3f} {Pm - Pm_paper:9.4f}")

    print()
    print("=== I = 0 check: Pm must be exactly 0 for all Om, tau ===")
    s0 = System(4, 5, 0)
    print("dim:", s0.dim, "C:", s0.C.ravel())
    for Om in [0.5, 5.0, 50.0, 500.0]:
        for tau in [0.0, 1.0, 8.0, 50.0]:
            Pm_p, _ = s0.propagate(Om, tau, model="paper")
            Pm_f, _ = s0.propagate(Om, tau, model="full")
            print(f"  Om/2pi={Om:6.1f} GHz tau={tau:5.1f} ns  Pm(paper)={Pm_p:.3e}  Pm(full)={Pm_f:.3e}")
