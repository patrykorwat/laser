"""Fast regression tests for W2 pipeline data flow — NO simulations, NO solver, NO ATX.

Covers:
  - variant isolation of scan optima (the `best` loop-variable bug: a shared `best`
    let the last omtag overwrite earlier ones, so selectivity_Om50GHz could use
    OmA10's optimum). Tests the PRODUCTION functions from pipeline_utils that
    atomic_isotope_selectivity.py actually calls.
  - atomic safe JSON checkpoint writes (roundtrip / old file preserved on error / no temp litter).
  - data-level variant alignment of a results_isotope_selectivity.json-style dict.

Run: python3 w2/test_pipeline_integrity.py   (or pytest w2/test_pipeline_integrity.py)
"""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pipeline_utils import (aggregate_scan, selectivity_rf_area,
                            safe_dump_json, check_variant_alignment)

# production module must use the very functions tested here (import runs no sims:
# heavy work is under __main__)
import atomic_isotope_selectivity as ais


def _fake_scan():
    """Two variants with distinct, unambiguous optima.

    Om50GHz: U235 best at ra=1.0 (Pm=0.90), U233 best at ra=2.0 (Pm=0.80)
    OmA10:    U235 best at ra=5.0 (Pm=0.30), U233 best at ra=6.0 (Pm=0.95)
    A shared leftover `best` after the loop would hold OmA10 values (5.0/6.0).
    """
    jobs, ps = [], []
    for ra, p235, p233 in [(0.2, 0.10, 0.05), (1.0, 0.90, 0.20), (3.0, 0.50, 0.80), (6.28, 0.40, 0.60)]:
        jobs.append(("U235", "Om50GHz", ra)); ps.append(p235)
        jobs.append(("U233", "Om50GHz", ra)); ps.append(p233)
    for ra, p235, p233 in [(0.2, 0.05, 0.10), (5.0, 0.30, 0.50), (6.0, 0.10, 0.95), (6.28, 0.20, 0.40)]:
        jobs.append(("U235", "OmA10", ra)); ps.append(p235)
        jobs.append(("U233", "OmA10", ra)); ps.append(p233)
    return jobs, ps


class TestVariantIsolation(unittest.TestCase):
    def test_production_uses_tested_functions(self):
        self.assertIs(ais.aggregate_scan, aggregate_scan)
        self.assertIs(ais.selectivity_rf_area, selectivity_rf_area)

    def test_aggregate_scan_isolates_variants(self):
        jobs, ps = _fake_scan()
        b = aggregate_scan(jobs, ps)
        self.assertEqual(b["Om50GHz"]["U235"], (0.90, 1.0))
        self.assertEqual(b["Om50GHz"]["U233"], (0.80, 3.0))
        self.assertEqual(b["OmA10"]["U235"], (0.30, 5.0))
        self.assertEqual(b["OmA10"]["U233"], (0.95, 6.0))

    def test_selectivity_uses_own_variant_not_last_loop_iteration(self):
        jobs, ps = _fake_scan()
        b = aggregate_scan(jobs, ps)
        # regression: with the old shared-`best` bug, Om50GHz selectivity would use 5.0 (OmA10's U235 optimum)
        self.assertEqual(selectivity_rf_area(b, "Om50GHz", "U235"), 1.0)
        self.assertEqual(selectivity_rf_area(b, "OmA10", "U235"), 5.0)
        self.assertNotEqual(selectivity_rf_area(b, "Om50GHz", "U235"),
                            selectivity_rf_area(b, "OmA10", "U235"))


class TestSafeDumpJson(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.json")
            safe_dump_json(p, {"a": 1, "b": [1.5, 2]}, indent=1)
            with open(p) as f: self.assertEqual(json.load(f), {"a": 1, "b": [1.5, 2]})
            self.assertEqual([f for f in os.listdir(d) if f.endswith(".tmp")], [])

    def test_error_preserves_old_file_and_cleans_tmp(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.json")
            safe_dump_json(p, {"good": True})
            with self.assertRaises(TypeError):
                safe_dump_json(p, {"bad": object()})   # not serializable, no default=
            with open(p) as f: self.assertEqual(json.load(f), {"good": True})  # old version intact
            self.assertEqual([f for f in os.listdir(d) if f.endswith(".tmp")], [])  # no litter


class TestVariantAlignment(unittest.TestCase):
    def _aligned(self):
        return {
            "unitary_Om50GHz_U235": {"best_Pm": 0.9, "best_rf_area": 1.0},
            "unitary_Om50GHz_U233": {"best_Pm": 0.8, "best_rf_area": 3.0},
            "unitary_OmA10_U235": {"best_Pm": 0.3, "best_rf_area": 5.0},
            "decay_tau232_Om50GHz_U235": {"rf_area": 1.0, "Pm": 0.7},
            "selectivity_Om50GHz_at_U235_opt": {"rf_area": 1.0, "Pm_U235": 0.7, "Pm_U233": 0.6, "S_235_over_233": 1.1},
        }

    def test_aligned_passes(self):
        self.assertEqual(check_variant_alignment(self._aligned()), [])

    def test_mismatch_detected(self):
        r = self._aligned()
        r["selectivity_Om50GHz_at_U235_opt"]["rf_area"] = 5.0   # OmA10's value leaked in
        errs = check_variant_alignment(r)
        self.assertTrue(any("selectivity_Om50GHz" in e for e in errs), errs)

    def test_old_results_without_new_keys_not_rejected(self):
        self.assertEqual(check_variant_alignment({"params": {}, "note": "old file"}), [])


class TestLineProvenance49(unittest.TestCase):
    """#49: the optical line metadata must pin 591.5385 nm (air) to 5L6->7M7 with an
    explicit air/vac convention and must NOT smuggle a compiled Aki into the ledger."""

    def test_line_provenance_pinned(self):
        import atomic_u235 as au
        lp = au.LINE_PROVENANCE
        self.assertEqual(lp["line_nm"], 591.5385)
        self.assertEqual(lp["line_convention"], "air")
        # vacuum wavelength from level energy 1e7/16900.386 cm-1, 4 places (review krok 11)
        self.assertAlmostEqual(lp["line_vacuum_nm"], 1e7 / 16900.386, places=4)
        self.assertIn("7M7", lp["upper_level"])
        self.assertIn("16900.386", lp["upper_level"])
        self.assertIn("5L6", lp["lower_level"])
        # air/vac difference quantified as systematic-error risk, NOT a detuning
        self.assertIn("140 GHz", lp["air_vacuum_shift_note"])
        self.assertIn("NOT a physical detuning", lp["air_vacuum_shift_note"])
        # NIST references split into separate fields
        self.assertIn("LA-8251-MS", lp["aki_ref_pke80"])
        self.assertIn("ApJS 130, 403", lp["aki_ref_m00"])
        self.assertIn("wavelength_air", lp["line_wavelength_source"])
        # quarantine: compiled NIST Aki must stay out of the ledger while #56 is open
        self.assertIn("#56", lp["line_source"])

    def test_no_aki_in_ledger_while_56_open(self):
        # review krok 11 bloker 3: the quarantine is a fact about the LEDGER, not just a note
        import csv
        with open(os.path.join(HERE, "lifetime_validation", "EVIDENCE_LEDGER.csv"),
                  encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        active = [r for r in rows if r["evidence_type"] not in ("WRONG_ASSIGNMENT", "SUPERSEDED", "MISSING")]
        aki_rows = [r for r in active if "Aki" in r["parameter"] or "Einstein A" in r["parameter"]]
        self.assertEqual(aki_rows, [], "active Aki rows in ledger while #56 open: %r" % aki_rows)


class TestBStates51(unittest.TestCase):
    """#51: three disjoint B states; unmeasured (None) is "unknown", never silently 0.0;
    numerical behavior unchanged (hq(J,I,0)==0)."""

    def test_three_disjoint_states(self):
        import robustness_w2 as rw
        self.assertEqual(rw.b_state_of(None), "unknown")
        self.assertEqual(rw.b_state_of(0.0), "measured_zero")
        self.assertEqual(rw.b_state_of(4.10415), "measured_nonzero")
        states = {rw.b_state_of(x) for x in (None, 0.0, 4.10415)}
        self.assertEqual(len(states), 3)                    # disjoint
        self.assertNotEqual(rw.b_state_of(None), "measured_zero")  # None != 0

    def test_default_is_unknown_not_zero(self):
        import robustness_w2 as rw
        w = rw.W2(6, 7, 3.5)                                 # no Bg/Bm passed
        self.assertIsNone(w.Bg)
        self.assertEqual(w.b_state_ground, "unknown")
        self.assertEqual(w.b_state_excited, "unknown")

    def test_hf_numerically_unchanged_none_vs_zero(self):
        import numpy as np
        import robustness_w2 as rw
        w_none = rw.W2(6, 7, 3.5)                            # Bg=None (unknown)
        w_zero = rw.W2(6, 7, 3.5, Bg=0.0, Bm=0.0)            # explicit measured_zero
        self.assertEqual(w_zero.b_state_ground, "measured_zero")
        self.assertTrue(np.array_equal(w_none.Hf, w_zero.Hf))  # identical Hamiltonian

    def test_unknown_never_exported_as_number(self):
        import contract as C
        a = C.to_artifact(None, status="unknown")
        self.assertIsNone(a["value"])                        # not 0.0
        self.assertEqual(a["status"], "unknown")
        self.assertIn("unknown", C.SCHEMA_ENUMS["b_state"])


class TestTauMetadata53(unittest.TestCase):
    """#53: scanned tau must carry contract metadata — never a bare number."""

    def test_tau_meta_scan(self):
        import robustness_w2 as rw
        m = rw.tau_meta(17.2)
        self.assertEqual(m["tau"]["status"], "scan")
        self.assertEqual(m["assumption"], "scan")
        self.assertEqual(m["tau_source"], "scan")
        self.assertAlmostEqual(m["tau"]["value"], 17.2e-9)

    def test_tau_meta_measured(self):
        import robustness_w2 as rw
        m = rw.tau_meta(232.0, source="LIT-016")
        self.assertEqual(m["tau"]["status"], "measured")
        self.assertEqual(m["tau_source"], "LIT-016")

    def test_export_torus_params(self):
        # review krok 13 (nieblokujące): integration test on the REAL export path
        import atomic_u235 as au
        import atomic_isotope_selectivity as ais
        import contract as C
        p1 = au.build_params()
        self.assertEqual(p1["b_state_ground"], "measured_nonzero")
        self.assertEqual(p1["b_state_excited"], "measured_nonzero")
        self.assertEqual(p1["tau"]["status"], "measured")
        self.assertEqual(p1["line_nm"], 591.5385)
        p2 = ais.build_params()
        self.assertEqual(p2["U235_b_state_ground"], "measured_nonzero")
        self.assertEqual(p2["U233_b_state_excited"], "measured_nonzero")
        for k, v in p1.items():
            if "b_state" in k:
                self.assertIn(v, C.SCHEMA_ENUMS["b_state"])
        for k, v in p2.items():
            if "b_state" in k:
                self.assertIn(v, C.SCHEMA_ENUMS["b_state"])

    def test_b_state_rejects_bool_nan(self):
        import robustness_w2 as rw
        with self.assertRaises(ValueError):
            rw.b_state_of(False)          # bool is not a measurement (Gemini uwaga)
        with self.assertRaises(ValueError):
            rw.b_state_of(float("nan"))
        with self.assertRaises(ValueError):
            rw.b_state_of(float("inf"))


class TestTauCoverageAllDecayPaths53(unittest.TestCase):
    """#53 warunek zamknięcia (GPT krok 14): test must detect REMOVAL of tau_meta
    from ANY decay write path — not just test the helper. Source-level guard +
    schema validation of a representative scan record with uncertainty=None."""

    def test_every_decay_write_site_has_tau_meta(self):
        import re
        src = open(os.path.join(HERE, "robustness_w2.py"), encoding="utf-8").read()
        lines = src.splitlines()
        # decay_all_segments row spans multiple lines — assignment line matched, window covers the dict(
        sites = [i for i, ln in enumerate(lines) if 'R["decay' in ln and "=" in ln and "dict(" in ln]
        self.assertGreaterEqual(len(sites), 5, "expected >=5 decay write sites, found %d" % len(sites))
        for i in sites:
            window = "\n".join(lines[i:i + 14])     # dict( spans several lines
            self.assertIn("tau_meta(", window,
                          "decay write site at line %d lacks tau_meta — metadata removed" % (i + 1))

    def test_scan_record_with_uncertainty_none_passes_schema(self):
        import robustness_w2 as rw
        import contract as C
        rec = {"Pm": 0.5, **rw.tau_meta(17.2)}
        self.assertIsNone(rec["tau"]["uncertainty"])          # allowed for scan rows
        self.assertEqual(C.validate_schema_record(rec), [])     # schema permits it

    def test_schema_rejects_bad_tau_object(self):
        import contract as C
        self.assertTrue(C.validate_schema_record({"tau": {"value": 1e-7, "status": "scan"}}))       # missing uncertainty key
        self.assertTrue(C.validate_schema_record({"tau": {"value": 1e-7, "uncertainty": None, "status": "bogus"}}))
        self.assertTrue(C.validate_schema_record({"tau": {"value": 1e-7, "uncertainty": -1.0, "status": "scan"}}))
        self.assertTrue(C.validate_schema_record({"b_state_ground": "zero"}))                      # bad enum
        self.assertEqual(C.validate_schema_record({"note": "old record without keys"}), [])         # backward compat


class TestClosedCycleFlags55(unittest.TestCase):
    """#55: closed-cycle assumption exported explicitly (flag in artifacts + docs);
    closed_cycle=true + eta_loss="unknown" => applicability=conditional until #52."""

    def test_model_assumption_flags(self):
        import contract as C
        f = C.model_assumption_flags()
        self.assertEqual(f["closed_cycle"], True)
        self.assertEqual(f["eta_loss"], "unknown")
        self.assertEqual(f["applicability"], "conditional")
        self.assertEqual(C.validate_schema_record(f), [])          # schema-valid

    def test_export_torus_carries_flags(self):
        import atomic_u235 as au
        import atomic_isotope_selectivity as ais
        p1 = au.build_params()
        p2 = ais.build_params()
        for p in (p1, p2):
            self.assertEqual(p["closed_cycle"], True)
            self.assertEqual(p["eta_loss"], "unknown")
            self.assertEqual(p["applicability"], "conditional")

    def test_closed_cycle_true_is_not_proof_of_zero_loss(self):
        # invariant per contract: the flag alone must not upgrade applicability
        import contract as C
        f = C.model_assumption_flags()
        self.assertNotEqual(f["applicability"], "applicable")
        agg = C.aggregate_applicability([f["applicability"], "valid"])
        self.assertEqual(agg, "conditional")

    def test_flags_reach_robustness_artifact(self):
        # export-torus assertion (GPT krok 15): flags must land in the RESULTS artifact
        # of robustness_w2 (model_assumptions), not only in the two build_params dicts
        src = open(os.path.join(HERE, "robustness_w2.py"), encoding="utf-8").read()
        self.assertIn('R["model_assumptions"]', src)
        self.assertIn("model_assumption_flags()", src)

    def test_eta_loss_object_form_allowed(self):
        # Gemini krok 15: eta_loss may also be a qty object {value, uncertainty, status}
        import contract as C
        rec = {"eta_loss": {"value": None, "uncertainty": None, "status": "unknown"}}
        self.assertEqual(C.validate_schema_record(rec), [])
        self.assertTrue(C.validate_schema_record({"eta_loss": 1.5}))          # out of [0,1]
        self.assertTrue(C.validate_schema_record({"eta_loss": "yes"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
