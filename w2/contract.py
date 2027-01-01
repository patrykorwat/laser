"""Spec-lock #43 contract (v2 + aneks v2.1) — pure functions, NO simulation, NO solver.

Implements the frozen contract posted on issue #43:
  (a) K criterion  tau/t_RF >= K  with 1-sigma uncertainty model
  (c) t_RF = pi/Omega_RF (rad/s, hbar=1); static vs resonant_rwa modes; Omega=0 -> invalid
  (f) b_state: measured_nonzero | measured_zero | unknown  (three disjoint states)
  (g) "unknown" serialization: {"value": null, "status": "unknown"}; None never auto-unknown
  (h) beta guard: Aki*tau_k <= 1 (+ sum_i A_ki*tau_k <= 1), edge cases per aneks v2.1
  (d) applicability aggregation: invalid > conditional/indeterminate > applicable

Units: angular frequency rad/s (hbar=1); time canonical unit in artifacts = seconds (s).
"""
import math

K_DEFAULT = 100.0            # K := 1/eps_max, eps_max = 1% (contract constant, u(K)=0 always)
FLOAT_TOL = 1.0 + 1e-12

STATUSES = ("valid", "invalid", "conditional", "unknown", "not_applicable")
VERDICTS = ("PASS", "FAIL", "INCONCLUSIVE", "unknown")          # tau/t_RF verdicts
RF_MODES = ("static_transverse", "resonant_rwa")
B_STATES = ("measured_nonzero", "measured_zero", "unknown")
QTY_STATUS = ("measured", "scan", "model", "unknown", "stable")
APPLICABILITY = ("applicable", "conditional", "invalid")
GUARD = ("PASS", "WARN", "WARN_NO_UNCERTAINTY", "FAIL", "unknown")


def t_pi(omega_rf_rad_s, mode="static_transverse"):
    """(c) pi-pulse time. Returns (t_s, status).

    t_pi = pi/Omega_RF for both modes (rad/s); the MEANING of Omega differs:
      resonant_rwa:     H(t)/hbar = Omega cos(wt) sigma_x -> RWA gives (Omega/2) sigma_x
      static_transverse: H/hbar = (Omega/2) sigma_x constant (no RWA cancellation)
    Omega = 0 -> invalid; Omega unknown -> unknown. Never infinity-as-PASS.
    """
    if mode not in RF_MODES:
        raise ValueError("unknown rf mode: %r" % (mode,))
    if omega_rf_rad_s is None:
        return None, "unknown"
    if omega_rf_rad_s == 0:
        return None, "invalid"
    if omega_rf_rad_s < 0:
        return None, "invalid"
    return math.pi / omega_rf_rad_s, "valid"


def _u_v(tau_s, u_tau_s, t_rf_s, u_t_rf_s):
    """(a.ii) u(v) for v = tau/t_RF, independent 1-sigma propagation."""
    return math.sqrt((u_tau_s / t_rf_s) ** 2 + (tau_s * u_t_rf_s / t_rf_s ** 2) ** 2)


def tau_over_t_rf(tau_s, t_rf_s, u_tau_s=0.0, u_t_rf_s=0.0, k=K_DEFAULT,
                  tau_kind="total", stable=False):
    """(a) verdict for tau/t_RF >= K. Returns (verdict, v, u_v).

    tau_kind: "total" (preferred) or "rad_only".
    stable=True marks a stable level (tau = inf): v = inf -> PASS (u=0).
    Rules: FAIL iff v < K; PASS iff v-u >= K (requires known u); else INCONCLUSIVE.
    u unknown (None) -> never PASS (max INCONCLUSIVE). rad_only degrades only
    PASS -> conditional verdict (FAIL stands, since tau_total <= tau_rad).
    """
    if stable:
        return "PASS", math.inf, 0.0
    if tau_s is None or t_rf_s is None:
        return "unknown", None, None
    t_s, t_status = t_rf_s if isinstance(t_rf_s, tuple) else (t_rf_s, "valid")
    if t_rf_s is None or t_rf_s <= 0:
        return "unknown", None, None
    v = tau_s / t_rf_s
    if u_tau_s is not None and u_t_rf_s is not None:
        u = _u_v(tau_s, u_tau_s, t_rf_s, u_t_rf_s)
    else:
        u = None
    if v < k:
        verdict = "FAIL"
    elif u is None:
        verdict = "INCONCLUSIVE"          # u unknown -> never PASS (anex 3.iv)
    elif v - u >= k:
        verdict = "PASS"
    else:
        verdict = "INCONCLUSIVE"
    if tau_kind == "rad_only" and verdict == "PASS":
        verdict = "conditional"           # aneks 3.v: only PASS degrades; FAIL stands
    return verdict, v, u


def b_state(B, u_B):
    """(f) three disjoint B states. Raises ValueError on data error (B!=0, u=0)."""
    if B is None:
        return "unknown"
    if u_B is None:
        return "unknown"
    if u_B < 0:
        raise ValueError("negative uncertainty")
    if u_B == 0.0 and B != 0.0:
        raise ValueError("data error: B != 0 with u(B) = 0 (anex 2)")
    return "measured_zero" if abs(B) <= u_B else "measured_nonzero"


def to_artifact(value, uncertainty=None, status="unknown"):
    """(g) explicit serialization: None -> {"value": None, "status": "unknown"}.

    None is never AUTOMATICALLY interpreted as unknown; conversion happens here,
    explicitly, at the serialization boundary.
    """
    if status not in QTY_STATUS:
        raise ValueError("bad qty status: %r" % (status,))
    if value is None:
        return {"value": None, "status": "unknown"}
    return {"value": value, "uncertainty": uncertainty, "status": status}


def beta_guard(a_ki, tau_k, u_a=None, u_tau=None, cov=0.0):
    """(h) beta = A_ki * tau_k guard for one line. Returns (result, beta, u_beta).

    Independent A,tau: u(beta)^2 = (tau*u_A)^2 + (A*u_tau)^2 + 2*A*tau*cov.
    FAIL iff beta - u > 1 (u known) OR beta > 1+tol with u unknown (anex 5.i).
    WARN if beta > 1 but beta - u <= 1. WARN_NO_UNCERTAINTY in (1, 1+tol] without u.
    unknown inputs -> "unknown" (but never masks beta > 1+tol, see 5.i).
    """
    if a_ki is None or tau_k is None:
        return "unknown", None, None
    beta = a_ki * tau_k
    if u_a is None or u_tau is None:
        if beta > FLOAT_TOL:
            return "FAIL", beta, None      # evidently unphysical, u unknown -> FAIL
        if beta > 1.0:
            return "WARN_NO_UNCERTAINTY", beta, None
        return "unknown", beta, None
    u_beta = math.sqrt((tau_k * u_a) ** 2 + (a_ki * u_tau) ** 2 + 2.0 * a_ki * tau_k * cov)
    if beta - u_beta > 1.0:
        return "FAIL", beta, u_beta
    if beta > 1.0:
        return "WARN", beta, u_beta
    return "PASS", beta, u_beta


def beta_sum_guard(a_list, tau_k, u_list=None):
    """(h.ii) sum_i A_ki * tau_k <= 1 over all known lines of level k."""
    if tau_k is None or any(a is None for a in a_list):
        return "unknown", None, None
    s = sum(a_list) * tau_k
    if u_list is None:
        if s > FLOAT_TOL:
            return "FAIL", s, None
        if s > 1.0:
            return "WARN_NO_UNCERTAINTY", s, None
        return "unknown", s, None
    # independent lines: u(sum A) = sqrt(sum u_A^2)
    u_s = math.sqrt(sum(u * u for u in u_list)) * tau_k
    if s - u_s > 1.0:
        return "FAIL", s, u_s
    if s > 1.0:
        return "WARN", s, u_s
    return "PASS", s, u_s


def tau_total_le_tau_rad(tau_total, u_tot, tau_rad, u_rad):
    """(h.iii) tau_total <= tau_rad with 1-sigma rule: WARN within combined u, FAIL beyond."""
    if tau_total is None or tau_rad is None:
        return "unknown"
    diff = tau_rad - tau_total
    if u_tot is None or u_rad is None:
        return "FAIL" if diff < -FLOAT_TOL else "unknown"
    u = math.sqrt(u_tot * u_tot + u_rad * u_rad)
    if diff < -u:
        return "FAIL"
    if diff < 0:
        return "WARN"
    return "PASS"


def aggregate_applicability(statuses):
    """(d/6) deterministic aggregation: invalid > conditional/indeterminate > applicable."""
    s = set(statuses)
    if "invalid" in s:
        return "invalid"
    if s & {"conditional", "indeterminate", "unknown", "INCONCLUSIVE"}:
        return "conditional"
    return "applicable"


FORBIDDEN_PATTERNS = ("fillna(0", "or 0.0")


def scan_forbidden_patterns(text):
    """(g) static scan for silent-zero patterns; also .get(<phys>, 0.0)/.get(..., 0)."""
    import re
    hits = []
    for i, line in enumerate(text.splitlines(), 1):
        if "fillna(0" in line or "or 0.0" in line:
            hits.append((i, line.strip()))
        if re.search(r"\.get\([^,]+,\s*0(\.0)?\s*\)", line):
            hits.append((i, line.strip()))
    return hits
