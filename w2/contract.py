"""Spec-lock #43 contract (v2 + aneks v2.1 + doprecyzowania review kroku 6) — pure
functions, NO simulation, NO solver.

Status model (unified, closed enums — review krok 6):
  FIELD_STATUS  (per field / criterion): valid | invalid | conditional | unknown | not_applicable
  VERDICT       (tau/t_RF criterion):   PASS | FAIL | conditional | unknown | invalid
    - INCONCLUSIVE is an alias of conditional (data exist but do not decide);
      unknown = input data missing. They are NOT interchangeable.
  APPLICABILITY (per result row):        applicable | conditional | invalid
  Aggregation (deterministic): invalid > conditional > applicable;
    unknown maps to conditional; not_applicable is neutral (aggregation of only
    not_applicable / empty list = not_applicable). "applicable" is a qualification
    of the result, not a field status.

Units: angular frequency rad/s (hbar=1); time canonical unit in artifacts = s.
Omega_RF denotes the Rabi/coupling angular frequency (rad/s) — NOT the RF carrier
frequency and NOT the B1 field amplitude (factor-2 risk documented on #43).
rf_coupling_mode enum: "static_transverse_coupling" | "resonant_rwa".
"""
import math
import re

K_DEFAULT = 100.0            # K := 1/eps_max, eps_max = 1% (contract constant, u(K)=0 always)
FLOAT_TOL = 1.0 + 1e-12

FIELD_STATUS = ("valid", "invalid", "conditional", "unknown", "not_applicable")
VERDICTS = ("PASS", "FAIL", "conditional", "unknown", "invalid")
RF_MODES = ("static_transverse_coupling", "resonant_rwa")
B_STATES = ("measured_nonzero", "measured_zero", "unknown")
QTY_STATUS = ("measured", "scan", "model", "unknown", "stable")
APPLICABILITY = ("applicable", "conditional", "invalid")
GUARD = ("PASS", "WARN", "WARN_NO_UNCERTAINTY", "FAIL", "unknown")


def t_pi(omega_rf_rad_s, mode="static_transverse_coupling"):
    """(c) pi-pulse time, BOTH modes explicitly:
      resonant_rwa:            H(t)/hbar = Omega*cos(wt)*sigma_x -> RWA: (Omega/2) sigma_x
                               -> t_pi = pi/Omega          (the 1/2 of RWA cancels the 2 of Omega/2)
      static_transverse_coupling: H/hbar = (Omega/2) sigma_x constant (NO cancellation)
                               -> rotation at Omega -> t_pi = pi/Omega
    Argument is the Rabi/coupling angular frequency Omega [rad/s].
    Omega = 0 -> invalid (absolute priority over stable); None/NaN/Inf/negative -> unknown/invalid.
    Returns (t_s, status)."""
    if mode not in RF_MODES:
        raise ValueError("unknown rf mode: %r" % (mode,))
    if omega_rf_rad_s is None:
        return None, "unknown"
    if isinstance(omega_rf_rad_s, float) and math.isnan(omega_rf_rad_s):
        return None, "unknown"
    if not math.isfinite(omega_rf_rad_s) or omega_rf_rad_s <= 0:
        return None, "invalid"
    return math.pi / omega_rf_rad_s, "valid"


def _u_v(tau_s, u_tau_s, t_rf_s, u_t_rf_s, cov_tau_t=0.0):
    """(a) u(v) for v = tau/t_RF, first-order, WITH covariance term:
    u(v)^2 = (u_tau/t)^2 + (tau*u_t/t^2)^2 - 2*(tau/t^3)*cov(tau, t)."""
    return math.sqrt((u_tau_s / t_rf_s) ** 2 + (tau_s * u_t_rf_s / t_rf_s ** 2) ** 2
                     - 2.0 * tau_s * cov_tau_t / t_rf_s ** 3)


def tau_over_t_rf(tau_s, t_rf_s, u_tau_s=0.0, u_t_rf_s=0.0, k=K_DEFAULT,
                  tau_kind="total", stable=False, cov_tau_t=0.0):
    """(a) verdict for tau/t_RF >= K, 1-sigma inequalities (review krok 6):
      PASS  iff v - u(v) >= K
      FAIL  iff v + u(v) <  K        (with u unknown: FAIL iff v < K — hard bound)
      conditional (intermediate band, or u unknown with v >= K; never PASS without u)
    Priority: t_RF invalid (incl. Omega=0) -> "invalid", even for a stable level.
    tau_kind="rad_only" degrades only PASS -> conditional (tau_total <= tau_rad,
    so a FAIL on tau_rad remains a FAIL).
    stable=True: tau = inf -> v = inf -> PASS (u = 0), only if t_RF valid.
    Returns (verdict, v, u_v)."""
    if t_rf_s is None or (isinstance(t_rf_s, float) and math.isnan(t_rf_s)):
        return "unknown", None, None
    if not math.isfinite(t_rf_s) or t_rf_s <= 0:
        return "invalid", None, None
    if stable:                                # stable only after t_RF validity (Omega=0 wins)
        return "PASS", math.inf, 0.0
    if tau_s is None:
        return "unknown", None, None
    if math.isnan(tau_s) or math.isinf(tau_s) or tau_s <= 0:
        raise ValueError("tau must be positive and finite (stable levels use stable=True)")
    v = tau_s / t_rf_s
    if u_tau_s is None or u_t_rf_s is None:
        # u unknown: never PASS; hard FAIL only if v < K
        return ("FAIL" if v < k else "conditional"), v, None
    for uu, name in ((u_tau_s, "u_tau_s"), (u_t_rf_s, "u_t_rf_s")):
        if isinstance(uu, float) and (math.isnan(uu) or uu < 0):
            raise ValueError("%s must be >= 0 and not NaN" % name)
    if isinstance(cov_tau_t, float) and math.isnan(cov_tau_t):
        raise ValueError("cov_tau_t is NaN")
    u = _u_v(tau_s, u_tau_s, t_rf_s, u_t_rf_s, cov_tau_t)
    if v - u >= k:
        verdict = "PASS"
    elif v + u < k:
        verdict = "FAIL"
    else:
        verdict = "conditional"
    if tau_kind == "rad_only" and verdict == "PASS":
        verdict = "conditional"
    return verdict, v, u


def b_state(B, u_B):
    """(f) FULL matrix (review krok 6). Missing u(B) is NOT u(B)=0:
      B None            -> unknown
      u_B None          -> unknown            (no uncertainty field at all)
      u_B < 0 or NaN    -> ValueError (invalid data)
      B NaN             -> ValueError
      u_B == 0, B == 0  -> measured_zero      (exact zero admissible)
      u_B == 0, B != 0  -> ValueError (data error)
      |B| <= u_B        -> measured_zero      (k = 1 sigma boundary)
      else              -> measured_nonzero
    unknown is never exported as 0.0."""
    if B is None or u_B is None:
        return "unknown"
    if isinstance(B, float) and math.isnan(B):
        raise ValueError("B is NaN")
    if isinstance(u_B, float) and (math.isnan(u_B) or u_B < 0):
        raise ValueError("invalid u(B)")
    if u_B == 0.0 and B != 0.0:
        raise ValueError("data error: B != 0 with u(B) = 0")
    return "measured_zero" if abs(B) <= u_B else "measured_nonzero"


def to_artifact(value, uncertainty=None, status=None):
    """(g) EXPLICIT serialization (review krok 6): status is REQUIRED — a bare None
    never silently becomes unknown. value=None requires status="unknown".
    tau=inf is serialized as the tagged string "+Infinity" with status="stable"
    (standard JSON has no Infinity literal)."""
    if status is None:
        raise ValueError("explicit status required (None is never auto-unknown)")
    if status not in QTY_STATUS:
        raise ValueError("bad qty status: %r" % (status,))
    if value is None:
        if status != "unknown":
            raise ValueError("value None requires status 'unknown'")
        return {"value": None, "status": "unknown"}
    if isinstance(value, float) and math.isinf(value):
        if status != "stable":
            raise ValueError("infinite value requires status 'stable'")
        return {"value": "+Infinity", "status": "stable", "uncertainty": None}
    if isinstance(value, float) and math.isnan(value):
        raise ValueError("NaN is not a data value; use status 'unknown'")
    return {"value": value, "uncertainty": uncertainty, "status": status}


def beta_guard(a_ki, tau_k, u_a=None, u_tau=None, cov=0.0):
    """(h) beta = A_ki * tau_k <= 1 for one line. Returns (result, beta, u_beta).

    u(beta)^2 = (tau*u_A)^2 + (A*u_tau)^2 + 2*A*tau*cov(A,tau); |cov| > u_A*u_tau
    (Cauchy-Schwarz violation) -> ValueError. Negative under-root -> ValueError.
    FAIL iff beta - u > 1 (u known) OR beta > 1+tol with u unknown (anex 5.i);
    WARN if 1 < beta <= 1+tol without u, or beta > 1 with beta-u <= 1.
    A<0, tau<=0, NaN/Inf inputs -> ValueError (never pass silently)."""
    for x, name in ((a_ki, "A"), (tau_k, "tau")):
        if x is None:
            continue
        if isinstance(x, float) and (math.isnan(x) or math.isinf(x)):
            raise ValueError("%s is NaN/Inf" % name)
    if a_ki is None or tau_k is None:
        return "unknown", None, None
    if a_ki < 0 or tau_k <= 0:
        raise ValueError("A_ki >= 0 and tau_k > 0 required")
    beta = a_ki * tau_k
    # hardening (review krok 9/10): validate whatever is PRESENT, BEFORE the None branch —
    # None = explicit "unknown", but it must not mask an invalid other input
    if not isinstance(cov, (int, float)) or isinstance(cov, bool) or not math.isfinite(cov):
        raise ValueError("cov must be a finite number")
    for uu, name in ((u_a, "u_a"), (u_tau, "u_tau")):
        if uu is not None and (not isinstance(uu, (int, float)) or isinstance(uu, bool)
                               or not math.isfinite(uu) or uu < 0):
            raise ValueError("%s must be a finite, non-negative number" % name)
    if u_a is None or u_tau is None:
        if beta > FLOAT_TOL:
            return "FAIL", beta, None
        if beta > 1.0:
            return "WARN_NO_UNCERTAINTY", beta, None
        return "unknown", beta, None
    if abs(cov) > u_a * u_tau:
        raise ValueError("Cauchy-Schwarz violation: |cov| > u_A*u_tau")
    var = (tau_k * u_a) ** 2 + (a_ki * u_tau) ** 2 + 2.0 * a_ki * tau_k * cov
    if math.isnan(var) or math.isinf(var) or var < 0:
        raise ValueError("invalid variance (NaN/Inf/negative) — never a silent PASS")
    u_beta = math.sqrt(var)
    if beta - u_beta > 1.0:
        return "FAIL", beta, u_beta
    if beta > 1.0:
        return "WARN", beta, u_beta
    return "PASS", beta, u_beta


def beta_sum_guard(a_list, tau_k, u_a_list=None, u_tau=None, cov_sum_tau=0.0):
    """(h.ii) sum_i A_ki * tau_k <= 1 over all known lines of level k.
    Branches share tau_k, so betas are CORRELATED through tau: propagate on the
    product (sum A)*tau, NOT as naive sum of u(beta_i)^2:
      u(s)^2 = tau^2 * sum u_A^2 + (sum A)^2 * u_tau^2 + 2*(sum A)*tau*cov(sum A, tau)."""
    if tau_k is None or any(a is None for a in a_list):
        return "unknown", None, None
    if tau_k <= 0 or any(a < 0 for a in a_list):
        raise ValueError("tau_k > 0 and A_ki >= 0 required")
    s_a = sum(a_list)
    s = s_a * tau_k
    if u_a_list is None or u_tau is None:
        if s > FLOAT_TOL:
            return "FAIL", s, None
        if s > 1.0:
            return "WARN_NO_UNCERTAINTY", s, None
        return "unknown", s, None
    var = tau_k ** 2 * sum(u * u for u in u_a_list) + s_a ** 2 * u_tau ** 2 \
        + 2.0 * s_a * tau_k * cov_sum_tau
    if var < 0:
        raise ValueError("negative variance under root")
    u_s = math.sqrt(var)
    if s - u_s > 1.0:
        return "FAIL", s, u_s
    if s > 1.0:
        return "WARN", s, u_s
    return "PASS", s, u_s


def tau_total_le_tau_rad(tau_total, u_tot, tau_rad, u_rad, cov=0.0):
    """(h.iii) tau_total <= tau_rad, 1-sigma rule on Delta = tau_total - tau_rad:
      u(Delta) = sqrt(u_tot^2 + u_rad^2 - 2*cov); Delta <= 0 -> PASS;
      0 < Delta <= u(Delta) -> WARN; Delta > u(Delta) -> FAIL.
    u unknown: FAIL only if Delta > tol (hard), else unknown."""
    if tau_total is None or tau_rad is None:
        return "unknown"
    d = tau_total - tau_rad
    if u_tot is None or u_rad is None:
        # u unknown: hard FAIL only on a clear violation (> 1 ppm of tau_rad), else unknown
        tol = 1e-6 * abs(tau_rad) if tau_rad else 0.0
        return "FAIL" if d > tol else "unknown"
    u = math.sqrt(max(u_tot ** 2 + u_rad ** 2 - 2.0 * cov, 0.0))
    if d <= 0:
        return "PASS"
    if d <= u:
        return "WARN"
    return "FAIL"


def choose_tau_source(sources):
    """(a.vii) pick measured tau_total: smallest relative uncertainty; u unknown ->
    u_rel = +inf (never 0); tie -> NUMERICALLY highest LIT id (LIT-10 > LIT-9)."""
    best = None
    for lit_id, tau, u in sources:
        u_rel = math.inf if (u is None or u < 0 or tau is None or tau <= 0) else u / tau
        m = re.match(r"LIT-(\d+)$", lit_id)
        num = int(m.group(1)) if m else -1
        key = (u_rel, -num)                    # tie -> NUMERICALLY highest LIT id wins
        if best is None or key < best[0]:
            best = (key, lit_id, tau, u)
    return best[1] if best else None


def incomplete_sum_A(lines, list_complete):
    """(b) THREE DISJOINT cases of sum A (full partition — review krok 6):
      (1) list_complete=False (incomplete transition list)  -> tau_rad unknown
      (2) list_complete=True, all A with uncertainties       -> tau_rad = 1/sum(A), u propagated
      (3) list_complete=True, some A missing (None entries)  -> tau_rad unknown
    Returns (tau_rad_s, u_tau_rad_s, status, case). 1/sum_known is NEVER exported as a value."""
    if not list_complete:
        return None, None, "unknown", 1
    if any(a is None for a, _ in lines):
        return None, None, "unknown", 3
    s = sum(a for a, _ in lines)
    if s <= 0:
        raise ValueError("sum A <= 0")
    tau = 1.0 / s
    u_a2 = sum(u * u for _, u in lines if u is not None)
    u = None if any(u is None for _, u in lines) else tau ** 2 * math.sqrt(u_a2)
    return tau, u, "measured", 2


def aggregate_applicability(statuses):
    """(d/6) deterministic: invalid > conditional > applicable; unknown->conditional;
    not_applicable neutral; all-not_applicable/empty -> not_applicable."""
    s = set(statuses)
    if not s or s <= {"not_applicable"}:
        return "not_applicable"
    if "invalid" in s:
        return "invalid"
    if s & {"conditional", "unknown", "INCONCLUSIVE", "indeterminate"}:
        return "conditional"
    return "applicable"


SCHEMA_ENUMS = {
    "assumption": {"measured", "scan", "model", "unknown"},
    "convention": {"air", "vacuum", "n/a"},
    "b_state": set(B_STATES),
    "rf_coupling_mode": set(RF_MODES),
    "applicability": set(APPLICABILITY),
    "closed_cycle": {True, False},
}


def _is_bad_number(x):
    return not isinstance(x, (int, float)) or isinstance(x, bool) \
        or not math.isfinite(x)


def _num(x):
    """Accept a raw number or a {"value","uncertainty","status"} object.
    Returns (value, uncertainty); unknown/stable/None-value -> (None, None).
    NaN/Inf/non-numeric are NOT valid measurements — caller skips with reason."""
    if isinstance(x, dict):
        if x.get("status") in ("unknown", "stable") or x.get("value") is None:
            return None, None
        v, u = x.get("value"), x.get("uncertainty")
        if _is_bad_number(v):
            return None, None
        if u is not None and (_is_bad_number(u) or u < 0):
            return v, None          # keep value; record-level detects the bad uncertainty
        return v, u
    if x is None or _is_bad_number(x):
        return None, None
    return x, None


def beta_guard_record(rec):
    """(h.v) Apply the beta guard to ONE record dict (used by check_results_consistency).
    Accepts raw numbers or {value, uncertainty, status} objects; covariance via
    "cov_A_tau". Returns (result, beta, u_beta, skipped_reason)."""
    if not isinstance(rec, dict):
        return None, None, None, "not a dict"
    a_raw = rec.get("a_ki", rec.get("Aki", rec.get("aki")))
    t_raw = rec.get("tau_k", rec.get("tau_total", rec.get("tau")))
    if a_raw is None and t_raw is None:
        return None, None, None, "no Aki/tau keys"
    a, ua = _num(a_raw)
    t, ut = _num(t_raw)
    if a_raw is not None and a is None:
        return "skipped", None, None, "Aki unknown/stable/NaN/Inf/non-numeric"
    if t_raw is not None and t is None:
        return "skipped", None, None, "tau unknown/stable/NaN/Inf/non-numeric"
    if a is None or t is None:
        return "skipped", None, None, "missing Aki or tau value"
    if a < 0 or t <= 0:
        return "skipped", None, None, "non-physical value (A<0 or tau<=0)"
    # bad uncertainty on an otherwise valid value must skip, not reach beta_guard
    if (a_raw is not None and ua is None and isinstance(a_raw, dict) and a_raw.get("uncertainty") is not None) \
            or (t_raw is not None and ut is None and isinstance(t_raw, dict) and t_raw.get("uncertainty") is not None):
        return "skipped", None, None, "bad uncertainty (NaN/Inf/non-numeric)"
    cov = rec.get("cov_A_tau", 0.0)
    if cov is None:
        cov = 0.0
    if _is_bad_number(cov):
        return "skipped", None, None, "bad cov_A_tau (NaN/Inf/non-numeric)"
    res, beta, u = beta_guard(a, t, ua, ut, cov)
    return res, beta, u, None


def model_assumption_flags():
    """#55 / contract aneks v2.1 pkt 6: the closed-cycle assumption exported EXPLICITLY.
    closed_cycle=true is a MODEL ASSUMPTION, never proof of zero loss; combined with
    eta_loss="unknown" it forces applicability=conditional until #52 closes.
    eta_loss semantics (#55): fractional population lost OUTSIDE the modeled g<->m
    cycle per full optical-RF-optical sequence in the considered process."""
    return {"closed_cycle": True,
            "eta_loss": "unknown",
            "applicability": "conditional",
            "assumption_note": "closed_cycle=true is a model assumption (#55), not a verified fact; "
                               "forces applicability=conditional until #52 (branching data) closes"}


def validate_schema_record(rec):
    """Contract schema validation for ONE record dict (moved here from
    check_results_consistency so it is directly unit-testable). Returns error list.
    Optional keys: records without contract keys (pre-#43 results) are valid.
    A scan record with uncertainty=None is ALLOWED (schema permits it)."""
    import re as _re
    errs = []
    if not isinstance(rec, dict):
        return errs
    for key, allowed in (("assumption", SCHEMA_ENUMS["assumption"]),
                         ("convention", SCHEMA_ENUMS["convention"]),
                         ("b_state", SCHEMA_ENUMS["b_state"]),
                         ("rf_coupling_mode", SCHEMA_ENUMS["rf_coupling_mode"]),
                         ("applicability", SCHEMA_ENUMS["applicability"]),
                         ("closed_cycle", SCHEMA_ENUMS["closed_cycle"])):
        if key in rec and rec[key] not in allowed:
            errs.append(f"{key}={rec[key]!r} not in enum {sorted(map(str, allowed))}")
    if "source" in rec:
        v = rec["source"]
        if not (v == "scan" or v == "unknown" or _re.fullmatch(r"LIT-\d{3}", str(v))):
            errs.append(f"bad source {v!r}")
    for key, v in rec.items():
        if "b_state" in key and v not in SCHEMA_ENUMS["b_state"]:
            errs.append(f"{key}={v!r} not in b_state enum")
    for key in ("eta_loss", "tau", "tau_rad"):
        if key in rec and isinstance(rec[key], dict):
            q = rec[key]
            if set(q) != {"value", "uncertainty", "status"}:
                errs.append(f"{key} object must have exactly value/uncertainty/status, got {sorted(q)}")
            elif q["status"] not in QTY_STATUS:
                errs.append(f"{key}.status={q['status']!r} not in qty enum")
            elif q["status"] == "unknown" and q["value"] is not None:
                errs.append(f"{key} status unknown but value not null")
            # uncertainty=None is allowed (scan rows); bad uncertainty types are not
            elif q["uncertainty"] is not None and _is_bad_number(q["uncertainty"]) or \
                    (q["uncertainty"] is not None and q["uncertainty"] < 0):
                errs.append(f"{key}.uncertainty invalid: {q['uncertainty']!r}")
    if "eta_loss" in rec and not isinstance(rec["eta_loss"], dict):
        # dict form is validated by the qty-object loop above; here only scalar/"unknown"
        if not (rec["eta_loss"] == "unknown"
                or (isinstance(rec["eta_loss"], (int, float)) and not isinstance(rec["eta_loss"], bool)
                    and 0 <= rec["eta_loss"] <= 1)):
            errs.append(f"eta_loss must be float in [0,1], 'unknown', or a qty object, got {rec['eta_loss']!r}")
    return errs


def scan_forbidden_patterns(text):
    """(g) silent-zero patterns: fillna(0...), `or 0.0`, `or 0` (int), .get(<phys>, 0.0/0),
    nan_to_num(...) defaults. Returns list of (lineno, line)."""
    import re as _re
    hits = []
    pat = _re.compile(r"fillna\(0|or 0\.0|or 0\b|\.get\([^,]+,\s*0(\.0)?\s*\)|nan_to_num")
    for i, line in enumerate(text.splitlines(), 1):
        if pat.search(line):
            hits.append((i, line.strip()))
    return hits
