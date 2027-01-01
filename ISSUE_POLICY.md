# Issue & data-blocker policy (canonical)

Added in the Krok-0 sync commit, extended after the reviewer evidence packet
(micro-fix commit). Machine-readable issue states live in
`w2/ISSUE_STATUS.json` (validated against w2 docs by
`w2/reproducibility/validate_ledger.py`). This document is the canonical
home for tracker rules; comments on individual issues are non-canonical
copies.

## 1. Priority labels (P0/P1/P2)

Priority is the **urgency of the blockage**, not the quality of evidence.
A P0 data-blocker does not mean the underlying physics is settled — it
means the missing data currently prevents validation.

**Priority change** must be recorded as an explicit tuple in a comment:
`[old priority; new priority; justification; author; date]`.
A priority change does **not** automatically change the state of
evidence, the blockade status, or any child/parent relation.

## 2. `data-blocker` tickets

Current data-blockers: **#50** (no state with τ ≫ t_RF), **#52** (no
measured branching ratios), **#54** (no measured quadrupole B beyond
5L6/7M7/7L6), **#56** (no primary Aki for 7M7; NIST value is a
compilation). Each references its parent via „blocks #N”.

- **Priority inheritance is a snapshot** taken from the parent at
  creation time (numeric copy), not automatic semantic inheritance. If
  the parent's priority changes later, the blocker keeps its recorded
  priority unless re-labelled per §1; see the tuple rule above.
- **Removal of a blocker requires a direct reference to the acceptance
  criterion that was fulfilled** (source / measurement / test / commit),
  not a loose comment and not a label change alone.
- **Blocker classes — operational definitions:**
  - `validation-blocking` — while open, the parent claim **cannot be
    validated at all**; closure of the parent milestone is impossible.
    Current: #56 (absolute Aki), #54 (B-term coverage).
  - `applicability-limiting` — while open, results may be used only
    within a formally narrowed scope; the claim is not invalidated but
    its applicability is restricted. Current: #50 (τ ≫ t_RF criterion),
    #52 (branching / closed-cycle scope).
  - `non-blocking data gap` — recorded for completeness; does not block
    other work or milestone closure. None currently open.
  - Mapping to machine-readable state: every data-blocker is an OPEN row
    in `w2/ISSUE_STATUS.json`; its class is declared in the issue body.

## 3. Parent/child closure rule

A parent audit issue (e.g. #25, #26, #6, #28) closes only when **all**
its children are closed with evidence: list of children + explicit
status of each + closure conditions + evidence (paths/commands), not
just issue numbers. **A closed FIX child with an open data-blocker
child keeps the parent OPEN**, unless the parent's scope is formally
narrowed (recorded in a comment). Closing a FIX never removes an
applicability restriction by itself.

## 4. Evidence rules

- `audit-done` ≠ `DoD-done` ≠ scientific/physical validation.
- Test PASS (numerical) is not physical validation.
- Literature values from compilations (e.g. NIST Handbook refs PKE80 /
  M00) are candidates for `EVIDENCE_LEDGER.csv`, not ledger entries,
  until checked against a primary source with uncertainty (see #56).
  **Quarantine:** no compiled NIST numbers enter the ledger while #56
  is open.
- Ledger guard (policy notation here; target: assertion in
  `validate_ledger.py` after the #43 spec-lock): for any LIT-* pair,
  Aki·τk = βki ≤ 1 must hold (1/Aki is an upper bound on τ_rad, not
  τ_rad itself); β < 1 strictly when other E1-allowed channels exist.
- Grep-based closure evidence must state the exact command (pattern,
  flags, `-i`), the commit hash, and cover text files including `.log`
  (or justify exclusion explicitly).
