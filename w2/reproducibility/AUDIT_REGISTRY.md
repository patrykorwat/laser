# Audit registry — reproducibility evidence per commit

Each FAST/FULL audit run is recorded here with the audited commit SHA and the
SHA-256 of its durable log file (ATX: `/home/porwat/audit-logs/`, or local fallback).
A log outside the repo is an attestation of execution, not an independently
reproduced result; the in-repo evidence is the manifest
(`last_audit_manifest.json`) plus this registry.

| Commit SHA (full) | Mode | Result | Host | Durable log | Log SHA-256 |
|---|---|---|---|---|---|
| 9f505ad71c5848aeaf1cd88196716427e7d94e3e | fast | PASS (4 s) | ATX | /home/porwat/audit-logs/fast_9f505ad.log | (see ATX) |
| 33ecca56347864c762209336aff29402dc828c9b | fast | PASS (37 s; cold cache after reset) | ATX | /home/porwat/audit-logs/fast_33ecca5.log | (see ATX) |
| 2ebdfe55a62488f8a72916201c63123f92f3ecbd | fast | PASS (10 s) | ATX | /home/porwat/audit-logs/fast_2ebdfe5.log | (see ATX) |
| a8f8f87a93c4f33f6c6fe4a11bfd1bc2cd019db7 | fast | PASS (6 s) | ATX | /home/porwat/audit-logs/fast_a8f8f87.log | (see ATX) |
| dd419b06e4dbdc6eba7719932038a50eb8fe0d34 | fast | PASS (3 s, local; ATX pending Tailscale) | local | /tmp/fast_dd419b0_local.log | (local /tmp — transient) |
| ca30421aa246a5a33c4584b72b09cbe821725b1f | fast | PASS (4 s; 73 unittest 0 failed; selftest PASS) | ATX | /home/porwat/audit-logs/fast_ca30421.log | (see ATX) |
| 1e38cac18c4c038668b62ed120263c46cdeb6193 | fast | PASS (3 s; 77 unittest 0 failed) | ATX | /home/porwat/audit-logs/fast_1e38cac.log | (see ATX) |
| c78c9484fe58c1b983599a1ae3b890ad7b46f3b1 | fast | PASS (3 s; 83 unittest 0 failed; selftest PASS) | ATX | /home/porwat/audit-logs/fast_c78c948.log | **PENDING — ATX Tailscale re-auth required** (fill on next ATX access) |

Note: worktree porcelain count on ATX (12 lines) reflects audit byproducts
(manifest copy-back + per-script logs), not source changes; the audited
snapshot is extracted via `git archive <SHA>`.
