#!/usr/bin/env python3
"""Automated evidence-ledger and cross-document consistency validation (issue #31).

Checks performed (all must PASS, exit 1 on any failure):
  1. EVIDENCE_LEDGER.csv is well-formed (8 columns, unique claim_id).
  2. No duplicate active claim: same (value, unit) on >= 2 ACTIVE rows with
     different parameters, and no duplicate claim_id among active rows.
  3. Active MEASUREMENT/LITERATURE rows have a non-empty source containing a
     DOI, arXiv id, journal reference or this-repo path.
  4. Rows about uranium identify isotope/ionization stage and level
     (regex U-233/U-235/U-238/U I/U II/U III plus cm-1 level or term symbol).
  5. No markdown document references a withdrawn artifact
     (results_atomic_U235_OmA10.json) or cites a SUPERSEDED/WRONG_ASSIGNMENT
     claim id as active evidence (mention allowed only next to the word
     "superseded"/"wrong"/"do not use").
  6. Issue-status claims in w2 docs ("#N ... open/closed") match the versioned
     manifest w2/ISSUE_STATUS.json.

Usage:
  python3 validate_ledger.py            # validate repo (paths relative to repo root)
  python3 validate_ledger.py --selftest     # run built-in positive/negative fixtures
"""
import csv
import json
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
LEDGER = os.path.join(REPO, "w2", "lifetime_validation", "EVIDENCE_LEDGER.csv")
STATUS = os.path.join(REPO, "w2", "ISSUE_STATUS.json")
W2DOCS = [
    os.path.join(REPO, "w2", "README.md"),
    os.path.join(REPO, "w2", "ROADMAP.md"),
    os.path.join(REPO, "w2", "VALIDATION_BASELINE.md"),
    os.path.join(REPO, "w2", "TECHNICAL_FEASIBILITY.md"),
    os.path.join(REPO, "w2", "lifetime_validation", "LITERATURE_REVIEW.md"),
    os.path.join(REPO, "w2", "lifetime_validation", "ATOMIC_U235_SOURCE_AUDIT.md"),
    os.path.join(REPO, "w2", "lifetime_validation", "ATOMIC_U235_PROVENANCE_AUDIT.md"),
    os.path.join(REPO, "README.md"),
]
WITHDRAWN_FILES = ["results_atomic_U235_OmA10.json"]
INACTIVE = {"WRONG_ASSIGNMENT", "SUPERSEDED", "MISSING"}
U_RE = re.compile(r"U[- ](233|235|238|I{1,3}\b)")
LEVEL_RE = re.compile(r"(cm-1|nm\b|term|[0-9]L|[0-9]K|[0-9]M|Delta|Phi)", re.I)
SRC_RE = re.compile(r"(DOI\s*10\.\d{4}/|arXiv:\d{4}\.\d{4,5}|\(\d{4}\)|w[12]/[a-z_0-9]+\.py|NIST)", re.I)
ISSUE_RE = re.compile(r"#(\d{1,3})[^\n]{0,60}?\b(closed|open)\b", re.I)
RANGE_RE = re.compile(r"#(\d{1,3})\s*[–-]\s*#?(\d{1,3})\b[^\n]{0,40}?\b(closed|open)\b", re.I)


def expand_issue_claims(text):
    """Yield (issue_number, claimed_state) for explicit '#N open/closed' claims AND for
    range claims like '#24-#30 open' / '#24–#30 closed' expanded to each member."""
    for m in ISSUE_RE.finditer(text):
        yield m.group(1), m.group(2).lower()
    for m in RANGE_RE.finditer(text):
        lo, hi, state = int(m.group(1)), int(m.group(2)), m.group(3).lower()
        for n in range(lo, hi + 1):
            yield str(n), state


def load_ledger(path):
    with open(path, newline="") as f:
        rows = list(csv.reader(f))
    if not rows:
        raise SystemExit("ledger empty")
    hdr = rows[0]
    if len(hdr) != 8:
        return hdr, None, ["header has %d cols, expected 8" % len(hdr)]
    errs, data = [], []
    for i, r in enumerate(rows[1:], start=2):
        if len(r) != 8:
            errs.append("line %d: %d cols, expected 8 (%s)" % (i, len(r), r[0] if r else "?"))
            continue
        data.append(dict(zip(hdr, r)))
    return hdr, data, errs


def check_ledger(hdr, data, errs):
    if data is None:
        return errs
    ids = [r["claim_id"] for r in data]
    for i in set(ids):
        if ids.count(i) > 1:
            errs.append("duplicate claim_id: %s" % i)
    active = [r for r in data if r["evidence_type"] not in INACTIVE]
    seen_val = {}
    for r in active:
        key = (r["value"].strip(), r["unit"].strip())
        if key[0] and key in seen_val:
            other = seen_val[key]
            if other["parameter"].strip() != r["parameter"].strip():
                errs.append("conflicting active duplicate value %s %s: %s vs %s"
                            % (key[0], key[1], other["claim_id"], r["claim_id"]))
            else:
                errs.append("duplicate active row (same value+parameter): %s and %s"
                            % (other["claim_id"], r["claim_id"]))
        else:
            seen_val[key] = r
    for r in active:
        if r["evidence_type"] in ("MEASUREMENT", "LITERATURE", "LITERATURE (upper limit)", "COMPUTATION"):
            if not r["source"].strip():
                errs.append("%s: empty source" % r["claim_id"])
            elif not SRC_RE.search(r["source"]):
                errs.append("%s: source lacks DOI/arXiv/year/repo path: %r" % (r["claim_id"], r["source"][:80]))
        if "U" in r["parameter"] and r["evidence_type"] not in INACTIVE:
            if not U_RE.search(r["parameter"]):
                errs.append("%s: uranium row without isotope/ion-stage id: %r" % (r["claim_id"], r["parameter"][:80]))
            elif not LEVEL_RE.search(r["parameter"]) and "level" not in r["parameter"].lower() and "lifetime" not in r["parameter"].lower():
                errs.append("%s: uranium row without level/term id: %r" % (r["claim_id"], r["parameter"][:80]))
    return errs


def superseded_ids(data):
    return {r["claim_id"] for r in (data or []) if r["evidence_type"] in ("WRONG_ASSIGNMENT", "SUPERSEDED")}


def check_docs(data, errs):
    sup = superseded_ids(data)
    for path in W2DOCS:
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8").read()
        for w in WITHDRAWN_FILES:
            idx = text.find(w)
            while idx != -1:
                ctx = text[max(0, idx - 160): idx + len(w) + 160].lower()
                if not any(k in ctx for k in ("withdrawn", "removed", "superseded", "deleted", "do not use", "not reproducible")):
                    errs.append("%s references withdrawn artifact %s" % (os.path.relpath(path, REPO), w))
                idx = text.find(w, idx + 1)
        for m in re.finditer(r"(LIT-\d{3}|CALC-\d{3}|MISS-\d{3}|MODEL-\d{3})", text):
            cid = m.group(1)
            if cid in sup:
                ctx = text[max(0, m.start() - 120): m.end() + 120].lower()
                if not any(k in ctx for k in ("superseded", "wrong", "do not use", "withdrawn", "misattribut")):
                    errs.append("%s cites superseded id %s without superseded-context" % (os.path.relpath(path, REPO), cid))
    # issue status claims vs manifest
    if os.path.exists(STATUS):
        manifest = json.load(open(STATUS))["issues"]
        for path in W2DOCS:
            if not os.path.exists(path):
                continue
            text = open(path, encoding="utf-8").read()
            for num, state in expand_issue_claims(text):
                if num in manifest:
                    want = manifest[num].lower()
                    if want != state and not (state == "open" and want == "open"):
                        errs.append("%s claims #%s %s but manifest says %s"
                                    % (os.path.relpath(path, REPO), num, state.upper(), want.upper()))
    return errs


BLOCKER_CLASSES = ("validation-blocking", "applicability-limiting", "non-blocking")
BLOCKER_FIELDS = ("parent", "class", "missing", "scope", "removal_criterion", "status", "last_verified_sha")


def check_status_registry(errs):
    """Validate the optional blockers/children registry in ISSUE_STATUS.json.

    Enums: blockers.class in BLOCKER_CLASSES; status in {OPEN, CLOSED}.
    Invariants: referenced issues exist; an OPEN blocker must have an OPEN
    parent (parent stays OPEN while a data-blocker child is open).
    """
    if not os.path.exists(STATUS):
        return errs
    doc = json.load(open(STATUS))
    issues = doc.get("issues", {})
    blockers = doc.get("blockers", {})
    children = doc.get("children", {})
    for bid, b in blockers.items():
        if bid not in issues:
            errs.append("blockers: #%s not present in issues" % bid)
        if b.get("class") not in BLOCKER_CLASSES:
            errs.append("blockers: #%s invalid class %r (enum: %s)" % (bid, b.get("class"), list(BLOCKER_CLASSES)))
        if b.get("status") not in ("OPEN", "CLOSED"):
            errs.append("blockers: #%s invalid status %r" % (bid, b.get("status")))
        parent = str(b.get("parent", ""))
        if parent not in issues:
            errs.append("blockers: #%s parent #%s not in issues" % (bid, parent))
        elif b.get("status") == "OPEN" and issues.get(parent) != "OPEN":
            errs.append("blockers: #%s OPEN but parent #%s is %s (parent must stay OPEN)"
                        % (bid, parent, issues.get(parent)))
        for f in BLOCKER_FIELDS:
            if b.get(f) in (None, ""):
                errs.append("blockers: #%s missing field %r" % (bid, f))
    for parent, kids in children.items():
        if parent not in issues:
            errs.append("children: parent #%s not in issues" % parent)
        for k in kids:
            k = str(k)
            if k not in issues:
                errs.append("children: #%s lists unknown child #%s" % (parent, k))
            elif k in blockers and str(blockers[k].get("parent")) != parent:
                errs.append("children: #%s lists #%s but blocker parent is #%s"
                            % (parent, k, blockers[k].get("parent")))
    return errs


def check_beta_guard(data, errs):
    """#43 contract point (h): for any active ledger pair (A_ki, tau_k) of the same
    level, Aki*tau_k = beta <= 1 must hold (FAIL if beta - u(beta) > 1; WARN inside
    1 sigma). Currently no Aki LIT-* rows exist (quarantine #56), so this is a
    structural guard; unit-tested in w2/test_contract.py."""
    if not data:
        return errs
    import re as _re
    active = [r for r in data if r["evidence_type"] not in INACTIVE]
    aki = {}   # level -> (value, u)
    tau = {}
    for r in active:
        p = r["parameter"]
        lvl = _re.search(r"(cm-1|[0-9][A-Z][0-9])", p)
        lvl = lvl.group(1) if lvl else p[:40]
        try:
            val = float(r["value"])
        except ValueError:
            continue
        u = None
        m = _re.search(r"\+-\s*([0-9.]+)", r["uncertainty"] or "")
        if m:
            u = float(m.group(1))
        unit = r["unit"].strip().lower()
        if _re.search(r"Aki|Einstein A|transition probability", p, _re.I):
            if unit in ("mhz", "ghz"):       # normalize to s^-1
                f = 1e6 if unit == "mhz" else 1e9
                val *= f
                u = u * f if u is not None else None
            aki[lvl] = (val, u, r["claim_id"])
        if _re.search(r"lifetime|tau", p, _re.I):
            f = {"ns": 1e-9, "us": 1e-6, "µs": 1e-6, "ms": 1e-3, "s": 1.0}.get(unit)
            if f is not None and f != 1.0:    # normalize to s
                val *= f
                u = u * f if u is not None else None
            tau[lvl] = (val, u, r["claim_id"])
    sys.path.insert(0, os.path.join(REPO, "w2"))
    n_pairs = 0
    try:
        import contract as C
        for lvl, (a, ua, cid_a) in aki.items():
            if lvl in tau:
                n_pairs += 1
                t, ut, cid_t = tau[lvl]
                res, beta, _ = C.beta_guard(a, t, ua, ut)
                if res == "FAIL":
                    errs.append("beta guard FAIL: %s x %s (level %s): beta=%.4g > 1 beyond 1 sigma"
                                % (cid_a, cid_t, lvl, beta))
    finally:
        sys.path.pop(0)
    print("beta_guard: %d Aki x tau pairs checked%s"
          % (n_pairs, " (0 pairs = quarantine #56 active, no Aki LIT-* rows)" if n_pairs == 0 else ""))
    return errs


def check_forbidden_zero_patterns(repo, errs):
    """#43 contract point (g): silent-zero patterns in w2 production code are FAIL:
    fillna(0...), `or 0.0`, .get(<phys>, 0.0)/.get(..., 0). Test files excluded."""
    import re as _re
    w2 = os.path.join(repo, "w2")
    pat = _re.compile(r"fillna\(0|or 0\.0|\.get\([^,]+,\s*0(\.0)?\s*\)")
    # contract.py defines the patterns themselves and is excluded from its own scan
    for fn in sorted(os.listdir(w2)):
        if not fn.endswith(".py") or fn.startswith("test_") or fn == "contract.py":
            continue
        path = os.path.join(w2, fn)
        for i, line in enumerate(open(path, encoding="utf-8"), 1):
            if pat.search(line):
                errs.append("%s:%d silent-zero pattern: %s" % (os.path.relpath(path, repo), i, line.strip()[:100]))
    return errs


def validate(repo=REPO):
    global LEDGER, STATUS, W2DOCS
    old = (LEDGER, STATUS, W2DOCS)
    LEDGER = os.path.join(repo, "w2", "lifetime_validation", "EVIDENCE_LEDGER.csv")
    STATUS = os.path.join(repo, "w2", "ISSUE_STATUS.json")
    W2DOCS = [os.path.join(repo, p) for p in (
        "w2/README.md", "w2/ROADMAP.md", "w2/VALIDATION_BASELINE.md", "w2/TECHNICAL_FEASIBILITY.md",
        "w2/lifetime_validation/LITERATURE_REVIEW.md", "w2/lifetime_validation/ATOMIC_U235_SOURCE_AUDIT.md",
        "w2/lifetime_validation/ATOMIC_U235_PROVENANCE_AUDIT.md", "README.md")]
    try:
        hdr, data, errs = load_ledger(LEDGER)
        errs = check_ledger(hdr, data, errs)
        errs = check_docs(data, errs)
        errs = check_status_registry(errs)
        errs = check_beta_guard(data, errs)
        errs = check_forbidden_zero_patterns(repo, errs)
        return errs
    finally:
        LEDGER, STATUS, W2DOCS = old


def selftest():
    import tempfile
    hdr = ["claim_id", "parameter", "value", "unit", "source", "evidence_type", "uncertainty", "limitations"]
    good = [
        ["LIT-001", "U-235 ground 5L6 0 cm-1 hyperfine A", "-60.559", "MHz",
         "Childs Opt. Lett. 4 35 (1979) DOI 10.1364/OL.4.000035", "MEASUREMENT", "+-0.003 MHz", "ok"],
        ["LIT-002", "U-235 5K5 620.323 cm-1 hyperfine A", "-68.3457", "MHz",
         "Childs Opt. Lett. 4 63 (1979) DOI 10.1364/OL.4.000063", "MEASUREMENT", "not stated", "ok"],
        ["LIT-003", "SUPERSEDED (was: -68.3457 as 7M7 A)", "-68.3457", "MHz",
         "misattributed", "WRONG_ASSIGNMENT", "n/a", "do not use"],
    ]
    bad = [
        ["LIT-001", "U-235 ground 5L6 0 cm-1 hyperfine A", "-60.559", "MHz",
         "Childs Opt. Lett. 4 35 (1979) DOI 10.1364/OL.4.000035", "MEASUREMENT", "+-0.003 MHz", "ok"],
        ["LIT-002", "U-235 7M7 16900 cm-1 hyperfine A", "-68.3457", "MHz",
         "some source 1997", "MEASUREMENT", "n/a", "conflicts with LIT-001 value, wrong level"],
    ]
    with tempfile.TemporaryDirectory() as td:
        for name, rows, expect_fail in (("good", good, False), ("bad", bad, True)):
            p = os.path.join(td, name + ".csv")
            with open(p, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(hdr)
                w.writerows(rows)
            h, d, errs = load_ledger(p)
            errs = check_ledger(h, d, errs)
            failed = bool(errs)
            print("selftest %s: errors=%s -> %s" % (name, errs, "FAIL" if failed else "PASS"))
            if failed != expect_fail:
                print("SELFTEST MISMATCH for", name)
                return 1
    print("selftest OK: contradictory ledger FAILS, superseded ledger PASSES")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(selftest())
    errs = validate()
    if errs:
        print("LEDGER/DOC VALIDATION: FAIL (%d problems)" % len(errs))
        for e in errs:
            print("  -", e)
        raise SystemExit(1)
    print("LEDGER/DOC VALIDATION: PASS")
