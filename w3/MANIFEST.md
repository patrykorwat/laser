# W3 artifact manifest schema (issue #37)

Each generated W3 artifact (e.g. `results_w3.json`) may have a sidecar manifest
`<artifact>.manifest.json` (here: `results_w3.manifest.json`) identifying the code
and environment that produced it. Historical artifacts whose provenance cannot be
verified get `"unknown"` — never a guessed value.

## Schema

| Key | Type | Meaning |
|---|---|---|
| `artifact` | string | repo-relative path of the artifact |
| `artifact_sha256` | string | SHA-256 of the artifact (64 lowercase hex) or `"unknown"` |
| `generated_by` | string | script that writes the artifact |
| `commit` | string | git commit SHA or `"unknown"` |
| `utc` | string | ISO-8601 UTC timestamp or `"unknown"` |
| `python` | string | Python version or `"unknown"` |
| `dependencies` | object | package name → version or `"unknown"` |
| `input_dataset` | string | identifier of the inputs used, or `"unknown"` |

Build/refresh: `python3 w3/check_manifest.py --write w3/results_w3.json`
Validate: `python3 w3/check_manifest.py`

## Example

See `results_w3.manifest.json`. For the historical `results_w3.json` (committed before
this manifest existed) `commit`, `utc`, `python` and dependency versions are marked
`"unknown"`; only `artifact_sha256` is computed from the file itself.
