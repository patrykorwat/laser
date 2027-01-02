"""Unit tests for the #43 spec-lock contract (w2/contract.py) — pure functions, no sims.

Covers the review krok-6 edge-case list: 10 MHz -> 50 ns; both RF modes; Omega=0
priority over stable; B=0 with u(B)=0 vs MISSING u(B); u(B)<0/NaN; beta=1.04+-0.11
-> WARN; beta just below/above 1+1e-12; beta>1 without u -> FAIL; covariances
(+/- and Cauchy-Schwarz); beta_sum with each beta_i<=1 but sum>1 and sum==1;
tau_total<=tau_rad PASS/WARN/FAIL/u-unknown; three disjoint incomplete-sum-A cases;
tau source choice (u_rel, numeric LIT tie-break, u unknown -> inf); serialization
(None needs explicit status, inf -> "+Infinity"/stable, NaN rejected); status
hierarchy and aggregation; forbidden patterns incl. int variants and nan_to_num.

Run: python3 w2/test_contract.py   (or pytest w2/test_contract.py)
"""
import math
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import contract as C


class TestTPi(unittest.TestCase):
    def test_10MHz_50ns(self):
        t, st = C.t_pi(2 * math.pi * 10e6)          # Omega = 2*pi*f, f = 10 MHz
        self.assertEqual(st, "valid")
        self.assertAlmostEqual(t, 50e-9, places=18)

    def test_both_modes_defined(self):
        self.assertEqual(set(C.RF_MODES), {"static_transverse_coupling", "resonant_rwa"})
        for mode in C.RF_MODES:
            t, st = C.t_pi(2 * math.pi * 10e6, mode=mode)
            self.assertEqual(st, "valid")
            self.assertAlmostEqual(t, 50e-9, places=18)
        with self.assertRaises(ValueError):
            C.t_pi(1.0, mode="static_transverse")   # old short name must NOT pass

    def test_omega_zero_invalid_not_inf_pass(self):
        self.assertEqual(C.t_pi(0.0), (None, "invalid"))
        self.assertEqual(C.t_pi(None), (None, "unknown"))
        self.assertEqual(C.t_pi(float("nan")), (None, "unknown"))
        self.assertEqual(C.t_pi(-1.0), (None, "invalid"))
        self.assertEqual(C.t_pi(float("inf")), (None, "invalid"))


class TestTauOverTRf(unittest.TestCase):
    def test_verdict_bands_1sigma(self):
        t_rf = 50e-9
        self.assertEqual(C.tau_over_t_rf(100 * t_rf, t_rf, 0.0)[0], "PASS")          # v=K,u=0
        self.assertEqual(C.tau_over_t_rf(99 * t_rf, t_rf, 0.0)[0], "FAIL")           # v+u<K
        self.assertEqual(C.tau_over_t_rf(100 * t_rf, t_rf, 5 * t_rf)[0], "conditional")  # band
        self.assertEqual(C.tau_over_t_rf(200 * t_rf, t_rf, 50 * t_rf)[0], "PASS")     # v-u>=K

    def test_u_unknown_never_pass(self):
        v = C.tau_over_t_rf(1e6 * 50e-9, 50e-9, u_tau_s=None)[0]
        self.assertEqual(v, "conditional")          # v>=K but no u -> never PASS
        self.assertEqual(C.tau_over_t_rf(50 * 50e-9, 50e-9, u_tau_s=None)[0], "FAIL")  # v<K hard

    def test_unknown_inputs(self):
        self.assertEqual(C.tau_over_t_rf(None, 50e-9)[0], "unknown")
        self.assertEqual(C.tau_over_t_rf(1e-6, None)[0], "unknown")

    def test_omega_zero_beats_stable(self):            # absolute priority Omega=0
        self.assertEqual(C.tau_over_t_rf(None, 0.0, stable=True)[0], "invalid")

    def test_stable_ground_state(self):
        v, vv, _ = C.tau_over_t_rf(None, 50e-9, stable=True)
        self.assertEqual((v, vv), ("PASS", math.inf))

    def test_rad_only_degrades_pass_not_fail(self):
        t_rf = 50e-9
        self.assertEqual(C.tau_over_t_rf(500 * t_rf, t_rf, 0.0, tau_kind="rad_only")[0], "conditional")
        self.assertEqual(C.tau_over_t_rf(50 * t_rf, t_rf, 0.0, tau_kind="rad_only")[0], "FAIL")

    def test_pathological_inputs_raise(self):
        with self.assertRaises(ValueError):
            C.tau_over_t_rf(-1e-6, 50e-9)
        with self.assertRaises(ValueError):
            C.tau_over_t_rf(float("nan"), 50e-9)


class TestBState(unittest.TestCase):
    def test_full_matrix(self):
        self.assertEqual(C.b_state(0.0, 0.0), "measured_zero")       # exact zero admissible
        self.assertEqual(C.b_state(0.0, None), "unknown")             # missing u != u=0
        self.assertEqual(C.b_state(None, 0.20), "unknown")
        self.assertEqual(C.b_state(None, None), "unknown")
        self.assertEqual(C.b_state(4104.15, 0.20), "measured_nonzero")
        self.assertEqual(C.b_state(0.05, 0.20), "measured_zero")      # |B|<=u
        with self.assertRaises(ValueError):
            C.b_state(1.5, 0.0)                                       # B!=0, u=0
        with self.assertRaises(ValueError):
            C.b_state(1.0, -0.1)                                      # u<0
        with self.assertRaises(ValueError):
            C.b_state(float("nan"), 0.1)                              # B NaN


class TestSerialization(unittest.TestCase):
    def test_status_required_bare_none_raises(self):
        with self.assertRaises(ValueError):
            C.to_artifact(None)                       # no silent auto-unknown
        self.assertEqual(C.to_artifact(None, status="unknown"),
                         {"value": None, "status": "unknown"})
        with self.assertRaises(ValueError):
            C.to_artifact(None, status="measured")

    def test_inf_serialized_tagged_stable(self):
        a = C.to_artifact(math.inf, status="stable")
        self.assertEqual(a, {"value": "+Infinity", "status": "stable", "uncertainty": None})
        with self.assertRaises(ValueError):
            C.to_artifact(math.inf, status="measured")

    def test_nan_rejected_bad_status_rejected(self):
        with self.assertRaises(ValueError):
            C.to_artifact(float("nan"), status="measured")
        with self.assertRaises(ValueError):
            C.to_artifact(1.0, status="bogus")
        a = C.to_artifact(232e-9, 25e-9, "measured")
        self.assertEqual(a["status"], "measured")


class TestBetaGuard(unittest.TestCase):
    def test_beta_1_04_warn(self):
        r, b, u = C.beta_guard(4.5e6, 232e-9, u_a=4.5e6 * 0.5, u_tau=25e-9)
        self.assertAlmostEqual(b, 1.044, places=3)
        self.assertEqual(r, "WARN")

    def test_threshold_just_below_and_above_tol(self):
        # beta = 1+5e-13 (<= 1+1e-12), u unknown -> WARN_NO_UNCERTAINTY, not FAIL
        a = (1 + 5e-13) / 232e-9
        self.assertEqual(C.beta_guard(a, 232e-9, u_a=None, u_tau=None)[0], "WARN_NO_UNCERTAINTY")
        # beta = 1+2e-12 (> 1+1e-12), u unknown -> FAIL
        a = (1 + 2e-12) / 232e-9
        self.assertEqual(C.beta_guard(a, 232e-9, u_a=None, u_tau=None)[0], "FAIL")

    def test_beta_3_no_uncertainty_is_fail(self):
        r, b, _ = C.beta_guard(3.0 / 232e-9, 232e-9, u_a=None, u_tau=None)
        self.assertEqual(r, "FAIL")

    def test_beta_consistent_pass(self):
        self.assertEqual(C.beta_guard(4.0e6, 232e-9, u_a=1e5, u_tau=25e-9)[0], "PASS")

    def test_beta_unknown_inputs(self):
        self.assertEqual(C.beta_guard(None, 232e-9)[0], "unknown")
        self.assertEqual(C.beta_guard(4.5e6, None)[0], "unknown")

    def test_covariance(self):
        a, t, ua, ut = 4.5e6, 232e-9, 1e6, 25e-9
        r0, _, u0 = C.beta_guard(a, t, ua, ut, cov=0.0)
        rp, _, up = C.beta_guard(a, t, ua, ut, cov=+0.5 * ua * ut)
        rn, _, un = C.beta_guard(a, t, ua, ut, cov=-0.5 * ua * ut)
        self.assertGreater(up, u0)
        self.assertLess(un, u0)
        with self.assertRaises(ValueError):            # Cauchy-Schwarz violation
            C.beta_guard(a, t, ua, ut, cov=2.0 * ua * ut)

    def test_pathological_raise(self):
        with self.assertRaises(ValueError):
            C.beta_guard(-1.0, 232e-9)
        with self.assertRaises(ValueError):
            C.beta_guard(4.5e6, 0.0)
        with self.assertRaises(ValueError):
            C.beta_guard(float("nan"), 232e-9)

    def test_beta_sum_each_le1_but_sum_gt1(self):
        t = 232e-9
        a1 = a2 = 2.5e6                                # each beta_i = 0.58 <= 1
        self.assertLess(a1 * t, 1.0)
        r, s, _ = C.beta_sum_guard([a1, a2], t, u_a_list=[1e4, 1e4], u_tau=1e-9)
        self.assertGreater(s, 1.0)                     # sum = 1.16 > 1
        self.assertIn(r, ("WARN", "FAIL"))

    def test_beta_sum_equality_boundary(self):
        t = 232e-9
        a = 1.0 / (2 * t)                              # two lines, sum beta = 1 exactly
        r, s, _ = C.beta_sum_guard([a, a], t, u_a_list=[1e3, 1e3], u_tau=1e-9)
        self.assertAlmostEqual(s, 1.0, places=9)
        self.assertEqual(r, "PASS")

    def test_tau_total_le_tau_rad_bands(self):
        self.assertEqual(C.tau_total_le_tau_rad(232e-9, 25e-9, 300e-9, 50e-9), "PASS")
        self.assertEqual(C.tau_total_le_tau_rad(232e-9, 25e-9, 222e-9, 100e-9), "WARN")
        self.assertEqual(C.tau_total_le_tau_rad(300e-9, 1e-9, 222e-9, 1e-9), "FAIL")
        self.assertEqual(C.tau_total_le_tau_rad(300e-9, None, 222e-9, None), "FAIL")   # >1 ppm, no u
        self.assertEqual(C.tau_total_le_tau_rad(222e-9 + 1e-18, None, 222e-9, None), "unknown")  # noise
        self.assertEqual(C.tau_total_le_tau_rad(None, 1e-9, 222e-9, 1e-9), "unknown")


class TestTauSourceChoice(unittest.TestCase):
    def test_min_relative_uncertainty_wins(self):
        srcs = [("LIT-016", 232e-9, 25e-9), ("LIT-099", 240e-9, 10e-9)]
        self.assertEqual(C.choose_tau_source(srcs), "LIT-099")

    def test_tie_numeric_lit_not_lexicographic(self):
        srcs = [("LIT-9", 232e-9, 25e-9), ("LIT-10", 232e-9, 25e-9)]
        self.assertEqual(C.choose_tau_source(srcs), "LIT-10")   # numeric, not "LIT-9" > "LIT-10"

    def test_unknown_u_is_inf_never_zero(self):
        srcs = [("LIT-016", 232e-9, None), ("LIT-017", 100e-9, 1e-9)]
        self.assertEqual(C.choose_tau_source(srcs), "LIT-017")


class TestIncompleteSumA(unittest.TestCase):
    def test_three_disjoint_cases(self):
        lines = [(4.5e6, 1e5), (1.0e6, 5e4)]
        # case 2: complete with uncertainties
        tau, u, st, case = C.incomplete_sum_A(lines, list_complete=True)
        self.assertEqual((st, case), ("measured", 2))
        self.assertAlmostEqual(tau, 1.0 / 5.5e6)
        self.assertIsNotNone(u)
        # case 1: incomplete transition list
        self.assertEqual(C.incomplete_sum_A(lines, list_complete=False)[2:], ("unknown", 1))
        # case 3: complete list, missing A values
        self.assertEqual(C.incomplete_sum_A([(4.5e6, 1e5), (None, None)], True)[2:], ("unknown", 3))


class TestAggregation(unittest.TestCase):
    def test_hierarchy(self):
        self.assertEqual(C.aggregate_applicability(["applicable", "valid"]), "applicable")
        self.assertEqual(C.aggregate_applicability(["applicable", "conditional"]), "conditional")
        self.assertEqual(C.aggregate_applicability(["conditional", "invalid"]), "invalid")
        self.assertEqual(C.aggregate_applicability(["unknown"]), "conditional")
        self.assertEqual(C.aggregate_applicability(["INCONCLUSIVE"]), "conditional")  # alias
        self.assertEqual(C.aggregate_applicability(["not_applicable", "applicable"]), "applicable")
        self.assertEqual(C.aggregate_applicability(["not_applicable"]), "not_applicable")
        self.assertEqual(C.aggregate_applicability([]), "not_applicable")


class TestForbiddenPatterns(unittest.TestCase):
    def test_scan_all_variants(self):
        self.assertEqual(C.scan_forbidden_patterns("x = 1.0\n"), [])
        text = ("df.fillna(0.0)\ny = d.get('tau', 0.0)\nz = a or 0.0\n"
                "w = b or 0\nv = d.get('B', 0)\nu = np.nan_to_num(x)\n")
        self.assertEqual(len(C.scan_forbidden_patterns(text)), 6)


class TestLedgerBetaGuard(unittest.TestCase):
    """Synthetic tests for validate_ledger.check_beta_guard (review krok 6, BLOKER 2):
    good pair, violating pair (beta>1 beyond 1 sigma), missing data, unit
    normalization s^-1 / MHz / ns / us / ms / s."""

    def _v(self):
        sys.path.insert(0, os.path.join(HERE, "reproducibility"))
        import validate_ledger as V
        sys.path.pop(0)
        return V

    def _rows(self, a_val, a_unit, a_unc, t_val, t_unit, t_unc):
        return [
            {"claim_id": "LIT-100", "parameter": "U-235 7M7 16900 cm-1 Einstein Aki",
             "value": a_val, "unit": a_unit, "uncertainty": a_unc, "evidence_type": "MEASUREMENT"},
            {"claim_id": "LIT-101", "parameter": "U-235 7M7 16900 cm-1 radiative lifetime",
             "value": t_val, "unit": t_unit, "uncertainty": t_unc, "evidence_type": "MEASUREMENT"},
        ]

    def test_good_pair_ns(self):
        V = self._v()
        errs = V.check_beta_guard(self._rows("4.0e6", "s-1", "+-1e5", "232", "ns", "+-25 ns"), [])
        self.assertEqual(errs, [])

    def test_violating_pair_fails(self):
        V = self._v()
        errs = V.check_beta_guard(self._rows("6.0e6", "s-1", "+-1e4", "232", "ns", "+-1 ns"), [])
        self.assertTrue(any("beta guard FAIL" in e for e in errs))

    def test_missing_uncertainty_no_crash(self):
        V = self._v()
        errs = V.check_beta_guard(self._rows("4.0e6", "s-1", "", "232", "ns", ""), [])
        self.assertEqual(errs, [])

    def test_unit_normalization(self):
        V = self._v()
        # A in MHz == 4e6 s-1; tau in us == 232 ns; tau in ms: 0.000232 ms
        for a_unit, a_val in (("MHz", "4.0"), ("s-1", "4.0e6")):
            for t_unit, t_val in (("us", "0.232"), ("ms", "0.000232"), ("s", "2.32e-7")):
                errs = V.check_beta_guard(self._rows(a_val, a_unit, "+-0.1" if a_unit == "MHz" else "+-1e5",
                                                     t_val, t_unit, "+-10" if t_unit == "us" else "+-0.01"),
                                         [])
                self.assertEqual(errs, [], (a_unit, t_unit))


class TestSchemaEnumConsistency(unittest.TestCase):
    """Review krok 7 pkt 1: validator schema must equal contract enums (single source)."""

    def test_schema_enums_match_contract(self):
        self.assertEqual(C.SCHEMA_ENUMS["rf_coupling_mode"], set(C.RF_MODES))
        self.assertIn("static_transverse_coupling", C.SCHEMA_ENUMS["rf_coupling_mode"])
        self.assertNotIn("static_transverse", C.SCHEMA_ENUMS["rf_coupling_mode"])
        self.assertEqual(C.SCHEMA_ENUMS["b_state"], set(C.B_STATES))
        self.assertEqual(C.SCHEMA_ENUMS["applicability"], set(C.APPLICABILITY))

    def test_validator_uses_schema_enums(self):
        src = open(os.path.join(HERE, "reproducibility", "check_results_consistency.py"),
                   encoding="utf-8").read()
        # after the refactor the validator delegates to contract.validate_schema_record
        self.assertIn("_C.validate_schema_record", src)
        self.assertNotIn('"static_transverse", "resonant_rwa"', src)
        self.assertNotIn('"measured_nonzero", "measured_zero"', src)


class TestBetaGuardRecord(unittest.TestCase):
    """Integration tests for the record-level guard used by check_results_consistency."""

    def test_raw_numbers(self):
        res, beta, u, why = C.beta_guard_record({"a_ki": 4.0e6, "tau_k": 232e-9})
        self.assertIsNone(why)
        self.assertGreater(beta, 0)

    def test_object_with_uncertainty_uses_1sigma(self):
        rec = {"a_ki": {"value": 4.5e6, "uncertainty": 2.25e6, "status": "measured"},
               "tau_k": {"value": 232e-9, "uncertainty": 25e-9, "status": "measured"}}
        res, beta, u, why = C.beta_guard_record(rec)
        self.assertIsNone(why)
        self.assertEqual(res, "WARN")              # beta=1.044, 1-sigma band -> WARN not FAIL
        self.assertIsNotNone(u)

    def test_unknown_status_skipped_with_reason(self):
        rec = {"a_ki": {"value": None, "status": "unknown"}, "tau_k": 232e-9}
        res, _, _, why = C.beta_guard_record(rec)
        self.assertEqual(res, "skipped")
        self.assertIn("unknown", why)

    def test_no_keys_skipped(self):
        res, _, _, why = C.beta_guard_record({"foo": 1})
        self.assertEqual(res, None)
        self.assertIn("no Aki/tau", why)


class TestKUncertaintyValidation(unittest.TestCase):
    """Review krok 7 pkt 3: K-path must reject bad uncertainties and use covariance."""

    def test_negative_or_nan_u_raise(self):
        t_rf = 50e-9
        with self.assertRaises(ValueError):
            C.tau_over_t_rf(1e-6, t_rf, u_tau_s=-1.0)
        with self.assertRaises(ValueError):
            C.tau_over_t_rf(1e-6, t_rf, u_tau_s=float("nan"))
        with self.assertRaises(ValueError):
            C.tau_over_t_rf(1e-6, t_rf, u_t_rf_s=-1e-12)
        with self.assertRaises(ValueError):
            C.tau_over_t_rf(1e-6, t_rf, u_t_rf_s=float("nan"))

    def test_k_covariance_changes_u(self):
        t_rf = 50e-9
        tau = 150 * t_rf                            # v=150, K=100
        u_tau, u_t = 10 * t_rf, 2 * t_rf
        _, _, u0 = C.tau_over_t_rf(tau, t_rf, u_tau, u_t, cov_tau_t=0.0)
        # Var(v) has -2*(tau/t^3)*cov: POSITIVE cov(tau,t) reduces u(v), negative raises it
        _, _, up = C.tau_over_t_rf(tau, t_rf, u_tau, u_t, cov_tau_t=+5 * t_rf * t_rf)
        _, _, un = C.tau_over_t_rf(tau, t_rf, u_tau, u_t, cov_tau_t=-5 * t_rf * t_rf)
        self.assertLess(up, u0)
        self.assertGreater(un, u0)
        self.assertGreaterEqual(up, 0.0)


class TestBetaGuardHardening(unittest.TestCase):
    """Review krok 9: NaN/Inf uncertainties/covariance must raise, never a silent PASS."""

    def test_nan_inf_uncertainties_raise(self):
        a, t, ut = 4.0e6, 232e-9, 1e-9
        for bad in (float("nan"), float("inf"), float("-inf"), -1.0, "x"):
            with self.assertRaises(ValueError):
                C.beta_guard(a, t, u_a=bad, u_tau=ut)
            with self.assertRaises(ValueError):
                C.beta_guard(a, t, u_a=1e5, u_tau=bad)

    def test_nan_inf_cov_raises(self):
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(ValueError):
                C.beta_guard(4.0e6, 232e-9, u_a=1e5, u_tau=25e-9, cov=bad)

    def test_bad_uncertainty_never_physical_pass(self):
        # the exact krok-9 exploit: NaN u_A must NOT yield PASS
        with self.assertRaises(ValueError):
            C.beta_guard(4.0e6, 232e-9, float("nan"), 1e-9, 0.0)
        # record level: NaN uncertainty -> skipped with reason, never PASS
        rec = {"a_ki": {"value": 4.0e6, "uncertainty": float("nan"), "status": "measured"},
               "tau_k": {"value": 232e-9, "uncertainty": 25e-9, "status": "measured"}}
        res, _, _, why = C.beta_guard_record(rec)
        self.assertEqual(res, "skipped")
        self.assertIn("uncertainty", why)
        # raw NaN value -> skipped
        res, _, _, why = C.beta_guard_record({"a_ki": float("nan"), "tau_k": 232e-9})
        self.assertEqual(res, "skipped")
        # str value -> skipped
        res, _, _, why = C.beta_guard_record({"a_ki": "4e6", "tau_k": 232e-9})
        self.assertEqual(res, "skipped")
        # NaN covariance at record level -> skipped
        res, _, _, why = C.beta_guard_record({"a_ki": 4.0e6, "tau_k": 232e-9, "cov_A_tau": float("nan")})
        self.assertEqual(res, "skipped")
        self.assertIn("cov", why)

    def test_valid_still_pass(self):
        res, beta, u, why = C.beta_guard_record({"a_ki": 4.0e6, "tau_k": 232e-9,
                                                  "u_a": 1e5, "u_tau": 25e-9})
        # note: record-level uses uncertainty inside objects; raw u_ keys are not read by
        # beta_guard_record — use object form for the positive case
        rec = {"a_ki": {"value": 4.0e6, "uncertainty": 1e5, "status": "measured"},
               "tau_k": {"value": 232e-9, "uncertainty": 25e-9, "status": "measured"}}
        res, beta, u, why = C.beta_guard_record(rec)
        self.assertEqual((res, why), ("PASS", None))
        self.assertAlmostEqual(beta, 0.928, places=3)


class TestBetaGuardBlockersK10(unittest.TestCase):
    """Review krok 10: None must not mask invalid inputs; record-level negative
    uncertainty -> skipped with reason (not exception)."""

    def test_none_does_not_mask_bad_other_uncertainty(self):
        with self.assertRaises(ValueError):
            C.beta_guard(4.0e6, 232e-9, u_a=None, u_tau=float("nan"))
        with self.assertRaises(ValueError):
            C.beta_guard(4.0e6, 232e-9, u_a=float("nan"), u_tau=None)

    def test_none_does_not_mask_bad_cov(self):
        with self.assertRaises(ValueError):
            C.beta_guard(4.0e6, 232e-9, u_a=None, u_tau=None, cov=float("nan"))
        with self.assertRaises(ValueError):
            C.beta_guard(4.0e6, 232e-9, u_a=1e5, u_tau=None, cov=float("inf"))

    def test_both_none_still_unknown_path(self):
        res, beta, u = C.beta_guard(4.0e6, 232e-9, u_a=None, u_tau=None)
        self.assertEqual(res, "unknown")          # genuine unknown stays unknown
        self.assertAlmostEqual(beta, 0.928, places=3)

    def test_record_negative_uncertainty_skipped_not_raised(self):
        rec = {"a_ki": {"value": 4.0e6, "uncertainty": -1.0, "status": "measured"},
               "tau_k": {"value": 232e-9, "uncertainty": 25e-9, "status": "measured"}}
        res, _, _, why = C.beta_guard_record(rec)
        self.assertEqual(res, "skipped")
        self.assertIn("uncertainty", why)

    def test_record_negative_value_skipped(self):
        res, _, _, why = C.beta_guard_record({"a_ki": 4.0e6, "tau_k": -232e-9})
        self.assertEqual(res, "skipped")
        self.assertIn("non-physical", why)

    def test_positive_case_preserved(self):
        rec = {"a_ki": {"value": 4.0e6, "uncertainty": 1e5, "status": "measured"},
               "tau_k": {"value": 232e-9, "uncertainty": 25e-9, "status": "measured"}}
        res, beta, _, why = C.beta_guard_record(rec)
        self.assertEqual((res, why), ("PASS", None))
        self.assertAlmostEqual(beta, 0.928, places=3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
