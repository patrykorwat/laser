# Issue & data-blocker policy (canonical)

Added in the Krok-0 sync commit. Machine-readable issue states live in
`w2/ISSUE_STATUS.json` (validated against w2 docs by
`w2/reproducibility/validate_ledger.py`). This document is the canonical
home for tracker rules; comments on individual issues are non-canonical
copies.

## 1. Priority labels (P0/P1/P2)

Priority is the **urgency of the blockage**, not the quality of evidence.
A P0 data-blocker does not mean the underlying physics is settled — it
means the missing data currently prevents validation.

## 2. `data-blocker` tickets

Current data-blockers: **#50** (no state with τ ≫ t_RF), **#52** (no
measured branching ratios), **#54** (no measured quadrupole B beyond
5L6/7M7/7L6), **#56** (no primary Aki for 7M7; NIST value is a
compilation). Each references its parent via „blocks #N”.

- **Priority inheritance is a snapshot** taken from the parent at
  creation time (numeric copy), not automatic semantic inheritance. If
  the parent's priority changes later, the blocker keeps its recorded
  priority unless a reviewer explicitly re-labels it; every re-label
  must carry justification + author + date in a comment.
- **Removal of a blocker requires proof that the closure criterion is
  met** (a source, a measurement, a test), not a label change.
- **Blocker classes:** (a) validation-blocking — prevents validating a
  claim; (b) applicability-limiting — narrows the scope in which results
  may be used; (c) non-blocking data gap — recorded for completeness,
  does not block other work. Classify each blocker in its body.

## 3. Parent/child closure rule

A parent audit issue (e.g. #25, #26, #6, #28) closes only when **all**
its children are closed with evidence: list of children + explicit
status of each + closure conditions + evidence (paths/commands), not
just issue numbers. **A closed FIX child with an open data-blocker
child keeps the parent OPEN**, unless the parent's scope is formally
narrowed (recorded in a comment).

## 4. Evidence rules

- `audit-done` ≠ `DoD-done` ≠ scientific/physical validation.
- Test PASS (numerical) is not physical validation.
- Literature values from compilations (e.g. NIST Handbook refs PKE80 /
  M00) are candidates for `EVIDENCE_LEDGER.csv`, not ledger entries,
  until checked against a primary source with uncertainty (see #56).
- Ledger guard for future validator versions: for any LIT-* pair,
  Aki·τk = βki ≤ 1 must hold (1/Aki is an upper bound on τ_rad, not
  τ_rad itself).
