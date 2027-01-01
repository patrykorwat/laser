# Issue & data-blocker policy (canonical)

Machine-readable state lives in `w2/ISSUE_STATUS.json`:
`issues` (GH state per issue), `blockers` (data-blocker registry:
parent / class / missing / scope / removal_criterion / status /
last_verified_sha), `children` (parent→children graph). The enums and
invariants of `blockers`/`children` are enforced by
`validate_ledger.check_status_registry` (runs in FAST).
This document defines the **rules**; it deliberately contains no
hardcoded lists of issue numbers — concrete state lives only in the JSON.

## 1. Priority labels (P0/P1/P2)

Priority is the **urgency of the blockage**, not the quality of evidence.
A P0 data-blocker does not mean the underlying physics is settled — it
means the missing data currently prevents validation.

**Priority change** must be recorded as an explicit tuple in a comment:
`[old priority; new priority; justification; author; date]`.
A priority change does **not** automatically change the state of
evidence, the blockade status, or any parent/child relation.

## 2. `data-blocker` tickets — operational class criteria

Class is decided by these criteria (not by example lists):

- `validation-blocking` — while OPEN, the parent claim **cannot be
  validated at all**: no evidence could close the parent. Consequence for
  the gate: milestone freeze must carry it in the open-blocker registry.
- `applicability-limiting` — while OPEN, results may be used only within
  a formally narrowed scope; the claim is not invalidated, its
  applicability is restricted. Consequence: results must carry the
  restriction; closing FIX tickets never removes it automatically.
- `non-blocking data gap` — recorded for completeness; does not block
  other work or milestone closure.

**Precedence rule:** classes are disjoint by decision — if a ticket
matches both validation-blocking and applicability-limiting, it is
classified `validation-blocking` (the stronger class wins).

Enum mapping (enforced by the validator): `blockers.<id>.class` must be
exactly one of `validation-blocking | applicability-limiting |
non-blocking`; `status` ∈ {OPEN, CLOSED}. An OPEN blocker must have an
OPEN parent (the parent-stays-open rule below).

- **Priority inheritance is a snapshot** taken from the parent at
  creation time, not automatic semantic inheritance; re-labels follow §1.
- **Removal of a blocker requires a direct reference to the acceptance
  criterion that was fulfilled** (source / measurement / test / commit),
  not a loose comment and not a label change alone.

## 3. Parent/child closure rule

The `children` map in `w2/ISSUE_STATUS.json` is the canonical
parent→children graph. A parent closes only when **all** its children
are closed with evidence: list of children + explicit status of each +
closure conditions + evidence (paths/commands), not just issue numbers.
**A closed FIX child with an open data-blocker child keeps the parent
OPEN** (enforced: OPEN blocker ⇒ OPEN parent), unless the parent's scope
is formally narrowed in a comment. Closing a FIX never removes an
applicability restriction by itself.

## 4. Evidence rules

- `audit-done` ≠ `DoD-done` ≠ scientific/physical validation.
- Test PASS (numerical) is not physical validation.
- Literature values from compilations (e.g. NIST Handbook refs PKE80 /
  M00) are candidates for `EVIDENCE_LEDGER.csv`, not ledger entries,
  until checked against a primary source with uncertainty.
  **Quarantine:** while any validation-blocking blocker about absolute
  transition strengths is OPEN, no compiled NIST numbers enter the
  ledger.
- Ledger guard (policy notation here; target: assertion in
  `validate_ledger.py` as a hard requirement of the #43 implementation):
  for any LIT-* pair, Aki·τk = βki ≤ 1 must hold (1/Aki is an upper
  bound on τ_rad, not τ_rad itself); β < 1 strictly when other
  E1-allowed channels exist. Unknown inputs give status `unknown`,
  never PASS.
- Grep-based closure evidence must state the exact command (pattern,
  flags, `-i`, `-E` for alternation), the commit hash, and cover text
  files including `.log` (or justify exclusion explicitly).
