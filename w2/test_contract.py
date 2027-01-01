"""Unit tests for the #43 spec-lock contract (w2/contract.py) — pure functions, no sims.

Edge cases required by aneks v2.1: 10 MHz -> 50 ns; RWA vs static mode; B=0 with u=0;
B!=0 with u=0 (data error); beta=1.04 +- 0.11 -> WARN; beta>1 without u(beta) -> FAIL;
stable ground state; rad_only PASS->conditional but FAIL stands; Omega=0 -> invalid;
unknown never PASS; aggregation priority; serialization None -> unknown object.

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
    def test_10MHz_50ns(self):                       # aneks 1: contract test
        t, st = C.t_pi(2 * math.pi * 10e6)         # Omega = 2*pi*f, f = 10 MHz
        self.assertEqual(st, "valid")
        self.assertAlmostEqual(t, 50e-9, places=18)

    def test_modes_same_formula_different_meaning(self):
        for mode in C.RF_MODES:
            t, st = C.t_pi(2 * math.pi * 10e6, mode=mode)
            self.assertEqual(st, "valid")
            self.assertAlmostEqual(t, 50e-9, places=18)
        with self.assertRaises(ValueError):
            C.t_pi(1.0, mode="bogus")

    def test_omega_zero_invalid_never_inf_pass(self):  # aneks 1: Omega=0
        t, st = C.t_pi(0.0)
        self.assertEqual(st, "invalid")
        self.assertIsNone(t)
        t, st = C.t_pi(None)
        self.assertEqual(st, "unknown")


class TestTauOverTRf(unittest.TestCase):
    def test_pass_fail_inconclusive_boundaries(self):
        t_rf = 50e-9
        v, vv, uu = C.tau_over_t_rf(tau_s=100 * t_rf, t_rf_s=t_rf, u_tau_s=0.0)   # v=K, u=0 -> PASS
        self.assertEqual(v, "PASS")
        v, _, _ = C.tau_over_t_rf(tau_s=99e-7 * 0 + 99 * t_rf, t_rf_s=t_rf, u_tau_s=0.0)  # v<K -> FAIL
        self.assertEqual(v, "FAIL")
        # v=K but u pushes lower bound below K -> INCONCLUSIVE
        v, _, _ = C.tau_over_t_rf(tau_s=100 * t_rf, t_rf_s=t_rf, u_tau_s=5 * t_rf)
        self.assertEqual(v, "INCONCLUSIVE")
        # v-u >= K -> PASS
        v, _, _ = C.tau_over_t_rf(tau_s=200 * t_rf, t_rf_s=t_rf, u_tau_s=50 * t_rf)
        self.assertEqual(v, "PASS")

    def test_u_unknown_never_pass(self):               # aneks 3.iv
        v, _, _ = C.tau_over_t_rf(tau_s=1e6 * 50e-9, t_rf_s=50e-9, u_tau_s=None)
        self.assertIn(v, ("INCONCLUSIVE", "unknown"))
        self.assertNotEqual(v, "PASS")

    def test_unknown_inputs(self):
        self.assertEqual(C.tau_over_t_rf(None, 50e-9)[0], "unknown")
        self.assertEqual(C.tau_over_t_rf(1e-6, None)[0], "unknown")

    def test_stable_ground_state(self):                # aneks 3.i: tau=inf explicit
        v, vv, _ = C.tau_over_t_rf(None, 50e-9, stable=True)
        self.assertEqual(v, "PASS")
        self.assertEqual(vv, math.inf)

    def test_rad_only_degrades_pass_not_fail(self):     # aneks 3.v
        t_rf = 50e-9
        v, _, _ = C.tau_over_t_rf(tau_s=500 * t_rf, t_rf_s=t_rf, u_tau_s=0.0, tau_kind="rad_only")
        self.assertEqual(v, "conditional")
        v, _, _ = C.tau_over_t_rf(tau_s=50 * t_rf, t_rf_s=t_rf, u_tau_s=0.0, tau_kind="rad_only")
        self.assertEqual(v, "FAIL")                  # tau_total <= tau_rad: hard FAIL stands


class TestBState(unittest.TestCase):
    def test_zero_with_zero_uncertainty_is_measured_zero(self):   # aneks 2
        self.assertEqual(C.b_state(0.0, 0.0), "measured_zero")

    def test_nonzero_with_zero_uncertainty_is_data_error(self):
        with self.assertRaises(ValueError):
            C.b_state(1.5, 0.0)

    def test_states(self):
        self.assertEqual(C.b_state(4104.15, 0.20), "measured_nonzero")
        self.assertEqual(C.b_state(0.05, 0.20), "measured_zero")
        self.assertEqual(C.b_state(None, None), "unknown")
        # unknown is never a number: 0.0 is NOT exported for unknown
        self.assertNotEqual(C.b_state(None, None), "measured_zero")


class TestSerialization(unittest.TestCase):
    def test_none_converts_explicitly_to_unknown_object(self):    # aneks 4
        a = C.to_artifact(None)
        self.assertEqual(a, {"value": None, "status": "unknown"})
        a = C.to_artifact(232e-9, 25e-9, "measured")
        self.assertEqual(a["status"], "measured")
        with self.assertRaises(ValueError):
            C.to_artifact(1.0, status="bogus")


class TestBetaGuard(unittest.TestCase):
    def test_beta_1_04_warn(self):                      # aneks 5: beta=1.04 +- 0.11 -> WARN
        r, b, u = C.beta_guard(4.5e6, 232e-9, u_a=4.5e6 * 0.5, u_tau=25e-9)
        self.assertAlmostEqual(b, 1.044, places=3)
        self.assertEqual(r, "WARN")                  # beta-u = 0.93 <= 1

    def test_beta_3_no_uncertainty_is_fail(self):      # aneks 5.i
        r, b, _ = C.beta_guard(3.0 / 232e-9, 232e-9, u_a=None, u_tau=None)
        self.assertEqual(r, "FAIL")
        self.assertGreater(b, 1.0 + 1e-12)

    def test_beta_consistent_pass(self):
        r, _, _ = C.beta_guard(4.0e6, 232e-9, u_a=1e5, u_tau=25e-9)
        self.assertEqual(r, "PASS")

    def test_beta_unknown_inputs(self):
        self.assertEqual(C.beta_guard(None, 232e-9)[0], "unknown")
        self.assertEqual(C.beta_guard(4.5e6, None)[0], "unknown")

    def test_beta_sum_over_lines(self):                # aneks 5.ii
        # sum_i A_ki * tau_k: two lines 2.5e6 each, tau 232 ns -> sum beta = 1.16 -> WARN/FAIL
        r, s, _ = C.beta_sum_guard([2.5e6, 2.5e6], 232e-9, u_list=[2.5e6 * 0.5, 2.5e6 * 0.5])
        self.assertGreater(s, 1.0)
        self.assertIn(r, ("WARN", "FAIL"))
        r, s, _ = C.beta_sum_guard([2.0e6, 2.0e6], 232e-9, u_list=[1e5, 1e5])
        self.assertLess(s, 1.0)
        self.assertEqual(r, "PASS")

    def test_tau_total_le_tau_rad(self):               # aneks 5.iii
        self.assertEqual(C.tau_total_le_tau_rad(232e-9, 25e-9, 222e-9, 100e-9), "WARN")
        self.assertEqual(C.tau_total_le_tau_rad(300e-9, 1e-9, 222e-9, 1e-9), "FAIL")
        self.assertEqual(C.tau_total_le_tau_rad(232e-9, 25e-9, 300e-9, 50e-9), "PASS")
        self.assertEqual(C.tau_total_le_tau_rad(None, 1e-9, 222e-9, 1e-9), "unknown")


class TestAggregation(unittest.TestCase):
    def test_priority_table(self):                     # aneks 6
        self.assertEqual(C.aggregate_applicability(["applicable", "valid"]), "applicable")
        self.assertEqual(C.aggregate_applicability(["applicable", "conditional"]), "conditional")
        self.assertEqual(C.aggregate_applicability(["conditional", "invalid"]), "invalid")
        self.assertEqual(C.aggregate_applicability(["unknown"]), "conditional")
        self.assertEqual(C.aggregate_applicability(["INCONCLUSIVE"]), "conditional")


class TestForbiddenPatterns(unittest.TestCase):
    def test_scan(self):                               # aneks 4: grep FAST patterns
        self.assertEqual(C.scan_forbidden_patterns("x = 1.0\n"), [])
        hits = C.scan_forbidden_patterns("df.fillna(0.0)\ny = d.get('tau', 0.0)\nz = a or 0.0\n")
        self.assertEqual(len(hits), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
