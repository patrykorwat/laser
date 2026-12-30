#!/usr/bin/env python3
"""Regression test for validate_ledger.py (issue #31 acceptance criteria):
a deliberately contradictory ledger must FAIL; a ledger with explicit
SUPERSEDED entries must PASS. Runs validate_ledger.selftest() and exits 1 on mismatch.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([sys.executable, os.path.join(HERE, "validate_ledger.py"), "--selftest"],
                   capture_output=True, text=True)
print(r.stdout, end="")
if r.returncode != 0 or "SELFTEST MISMATCH" in r.stdout:
    print("TEST FAIL: selftest did not behave as required", file=sys.stderr)
    sys.exit(1)
# also validate the real repo ledger/docs
r2 = subprocess.run([sys.executable, os.path.join(HERE, "validate_ledger.py")],
                    capture_output=True, text=True)
print(r2.stdout, end="")
if r2.returncode != 0:
    print(r2.stderr, file=sys.stderr)
    sys.exit(1)
print("test_validate_ledger.py: PASS (selftest + repo validation)")
