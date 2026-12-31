"""Fast W3 tests — NO model execution, NO solver, NO ATX (issues #35, #36, #37, #40).

Covers:
  - import safety: importing cpt_steady performs no calculations and writes no files
  - results validator: valid fixture, missing key, invalid type, malformed JSON, NaN/Inf
  - IO contract: safe write in a tmp dir, stable field names, error cases, and that the
    real w3/results_w3.json is never touched (SHA-256 checked before/after)
  - manifest: build/validate, unknown-marking

Run: python3 w3/test_w3.py   (or pytest w3/test_w3.py)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w2"))

import check_results
import check_manifest
from pipeline_utils import safe_dump_json

REAL_RESULTS = os.path.join(HERE, "results_w3.json")


def _fixture():
    return {"W3_cpt_steady": [
        dict(Jg=5, Jm=4, I=4.5, ng=10, nm=9, Pm_I0=0.5, Pm_Ipos=7.64e-11, S_ss=6.54e9),
        dict(Jg=4, Jm=5, I=3.5, ng=8, nm=8, Pm_I0=0.5, Pm_Ipos=0.5, S_ss=1.0),
    ]}


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


class TestImportSafety(unittest.TestCase):
    """#35: importing cpt_steady must not compute or write anything."""

    def test_module_has_main_and_guard(self):
        import cpt_steady
        self.assertTrue(callable(cpt_steady.main))
        src = open(os.path.join(HERE, "cpt_steady.py")).read()
        self.assertIn('if __name__ == "__main__":', src)

    def test_import_in_clean_cwd_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            code = ("import sys; sys.path.insert(0, %r); import cpt_steady; "
                    "print('imported')" % HERE)
            r = subprocess.run([sys.executable, "-c", code], cwd=d,
                               capture_output=True, text=True, timeout=60)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("imported", r.stdout)
            self.assertEqual(os.listdir(d), [], f"import created files: {os.listdir(d)}")

    def test_import_does_not_touch_real_results(self):
        before = _sha(REAL_RESULTS)
        import cpt_steady  # noqa: F401
        self.assertEqual(_sha(REAL_RESULTS), before)


class TestResultsValidator(unittest.TestCase):
    """#36: validator behavior on synthetic data (no real file is modified)."""

    def test_valid_fixture_passes(self):
        self.assertEqual(check_results.validate_results(_fixture()), [])

    def test_real_results_file_passes(self):
        obj, errs = check_results.load_results(REAL_RESULTS)
        self.assertEqual(errs, [])
        self.assertEqual(check_results.validate_results(obj), [])

    def test_missing_key_detected(self):
        bad = _fixture()
        del bad["W3_cpt_steady"][0]["S_ss"]
        errs = check_results.validate_results(bad)
        self.assertTrue(any("S_ss" in e and "missing" in e for e in errs), errs)

    def test_invalid_type_detected(self):
        bad = _fixture()
        bad["W3_cpt_steady"][1]["Pm_I0"] = "0.5"
        errs = check_results.validate_results(bad)
        self.assertTrue(any("Pm_I0" in e and "invalid type" in e for e in errs), errs)

    def test_malformed_json_detected(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "bad.json")
            open(p, "w").write('{"W3_cpt_steady": [')
            self.assertTrue(check_results.validate_file(p))

    def test_nan_inf_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            for name, text in [("nan.json", '{"W3_cpt_steady": [{"Jg": NaN}]}'),
                               ("inf.json", '{"W3_cpt_steady": [{"Jg": Infinity}]}')]:
                p = os.path.join(d, name)
                open(p, "w").write(text)
                errs = check_results.validate_file(p)
                self.assertTrue(any("non-finite" in e or "malformed" in e for e in errs), (name, errs))

    def test_inconsistent_ng_detected(self):
        bad = _fixture()
        bad["W3_cpt_steady"][0]["ng"] = 11  # should be 2*min(5,4.5)+1 = 10
        errs = check_results.validate_results(bad)
        self.assertTrue(any("ng=" in e for e in errs), errs)


class TestIOContract(unittest.TestCase):
    """#40: serialization contract — tmp dir only, real results untouched."""

    def test_roundtrip_and_field_stability_in_tmpdir(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "results_w3.json")
            fx = _fixture()
            safe_dump_json(p, fx, indent=1)
            with open(p) as f:
                back = json.load(f)
            self.assertEqual(back, fx)
            self.assertEqual(list(back["W3_cpt_steady"][0].keys()),
                             ["Jg", "Jm", "I", "ng", "nm", "Pm_I0", "Pm_Ipos", "S_ss"])

    def test_missing_directory_raises_clear_error(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(OSError):
                safe_dump_json(os.path.join(d, "no_such_dir", "r.json"), {})

    def test_failed_write_preserves_old_and_leaves_no_tmp(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "r.json")
            safe_dump_json(p, {"v": 1})
            with self.assertRaises(TypeError):
                safe_dump_json(p, {"bad": object()})
            with open(p) as f:
                self.assertEqual(json.load(f), {"v": 1})
            self.assertEqual([f for f in os.listdir(d) if f.endswith(".tmp")], [])

    def test_real_results_untouched_by_tests(self):
        # baseline hash from BASELINE.md at commit c753090
        self.assertEqual(_sha(REAL_RESULTS),
                         "a81356dd477ba444f7371640817ce411e4df1cc42d25e85d8ad6889bb966202c")


class TestManifest(unittest.TestCase):
    """#37: manifest build/validate."""

    def test_example_manifest_valid_and_hash_matches(self):
        mp = os.path.join(HERE, "results_w3.manifest.json")
        with open(mp) as f:
            m = json.load(f)
        self.assertEqual(check_manifest.validate_manifest(m), [])
        self.assertEqual(m["artifact_sha256"], _sha(REAL_RESULTS))
        self.assertEqual(m["commit"], "unknown")   # historical provenance marked, not guessed

    def test_build_manifest_computes_sha256(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.json")
            safe_dump_json(p, {"x": 1})
            m = check_manifest.build_manifest(p, commit="abc123")
            self.assertEqual(m["artifact_sha256"], _sha(p))
            self.assertEqual(m["commit"], "abc123")
            self.assertEqual(check_manifest.validate_manifest(m), [])

    def test_bad_manifest_detected(self):
        self.assertTrue(check_manifest.validate_manifest({"artifact": 3}))
        self.assertTrue(check_manifest.validate_manifest({"artifact_sha256": "xyz"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
