#!/usr/bin/env python3
"""Provenance/environment manifest for W3 artifacts (issue #37).

build_manifest() computes the SHA-256 of an artifact plus the current environment;
historical metadata that cannot be verified is set to "unknown", never guessed.
validate_manifest() checks a manifest dict against the schema (see MANIFEST.md).

Usage:
  python3 w3/check_manifest.py                 # validate w3/results_w3.manifest.json
  python3 w3/check_manifest.py --write <artifact>   # (re)build manifest next to artifact
Exit 0 = valid, 1 = violations.
"""
import hashlib
import json
import os
import platform
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MANIFEST = os.path.join(HERE, "results_w3.manifest.json")
UNKNOWN = "unknown"

REQUIRED_KEYS = {
    "artifact": str,            # repo-relative path of the artifact
    "artifact_sha256": str,     # 64 hex chars or "unknown"
    "generated_by": str,        # script that writes the artifact
    "commit": str,              # git SHA or "unknown"
    "utc": str,                 # ISO-8601 UTC or "unknown"
    "python": str,              # version or "unknown"
    "dependencies": dict,       # name -> version or "unknown"
    "input_dataset": str,       # identifier of inputs, or "unknown"
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build_manifest(artifact_path, commit=None, utc=None):
    """Build a manifest for artifact_path; anything unverifiable is UNKNOWN."""
    import datetime
    try:
        import numpy
        numpy_ver = numpy.__version__
    except Exception:
        numpy_ver = UNKNOWN
    return {
        "artifact": os.path.relpath(artifact_path, os.path.dirname(HERE)),
        "artifact_sha256": sha256_file(artifact_path),
        "generated_by": "w3/cpt_steady.py",
        "commit": commit or UNKNOWN,
        "utc": utc or datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "python": platform.python_version(),
        "dependencies": {"numpy": numpy_ver},
        "input_dataset": "cpt_steady.SYSTEMS + OM_GHZ + GAMMA (demonstration inputs; see EVIDENCE_LEDGER.csv)",
    }


def validate_manifest(m):
    """Return list of error strings (empty = valid)."""
    errs = []
    if not isinstance(m, dict):
        return [f"manifest must be an object, got {type(m).__name__}"]
    for k, t in REQUIRED_KEYS.items():
        if k not in m:
            errs.append(f"missing key '{k}'")
            continue
        if not isinstance(m[k], t) or isinstance(m[k], bool):
            errs.append(f"key '{k}' has invalid type {type(m[k]).__name__}")
    sha = m.get("artifact_sha256")
    if isinstance(sha, str) and sha != UNKNOWN:
        if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
            errs.append(f"artifact_sha256 is not 64 lowercase hex chars: {sha!r}")
    deps = m.get("dependencies")
    if isinstance(deps, dict):
        for name, ver in deps.items():
            if not isinstance(name, str) or not isinstance(ver, str):
                errs.append(f"dependencies entry not string->string: {name!r}: {ver!r}")
    return errs


def main(argv):
    if len(argv) > 2 and argv[1] == "--write":
        artifact = os.path.abspath(argv[2])
        m = build_manifest(artifact)
        out = os.path.join(HERE, os.path.splitext(os.path.basename(artifact))[0] + ".manifest.json")
        with open(out, "w") as f:
            json.dump(m, f, indent=1)
        print("wrote", out)
        return 0
    path = argv[1] if len(argv) > 1 else DEFAULT_MANIFEST
    try:
        with open(path) as f:
            m = json.load(f)
    except (OSError, ValueError) as e:
        print(f"MANIFEST VALIDATION: FAIL (cannot read/parse {path}: {e})")
        return 1
    errs = validate_manifest(m)
    if errs:
        print(f"MANIFEST VALIDATION: FAIL ({len(errs)} problems in {path})")
        for e in errs:
            print("  -", e)
        return 1
    print(f"MANIFEST VALIDATION: PASS ({path})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
