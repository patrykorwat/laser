"""Pure, dependency-free helpers for the W2 pipelines: safe JSON checkpoint writes,
variant-isolated scan aggregation, and data-level variant-alignment checks.

Kept free of numpy/scipy so the regression tests run anywhere (no ATX, no sims).
Production scripts (atomic_isotope_selectivity.py, reproducibility checks) call these
functions directly, so tests exercise the real production logic.
"""
import json
import os
import tempfile


def safe_dump_json(path, obj, **dump_kw):
    """Atomically write obj as JSON to path.

    Writes to a temp file in the SAME directory, flushes+fsyncs, then os.replace().
    On any error the temp file is removed and the previous version of path is kept.
    """
    path = os.path.abspath(path)
    d = os.path.dirname(path)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=os.path.basename(path) + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(obj, f, **dump_kw)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def aggregate_scan(jobs, ps):
    """Aggregate aligned (jobs, ps) scan results per variant, isolated per omtag.

    jobs: list of (iso, omtag, rf_area); ps: aligned list of Pm values.
    Returns {omtag: {iso: (best_Pm, best_rf_area)}} — variants never share state,
    so a later variant cannot overwrite an earlier one's optimum.
    """
    best_by_omtag = {}
    for (iso, omtag, ra), p in zip(jobs, ps):
        b = best_by_omtag.setdefault(omtag, {})
        if iso not in b or p > b[iso][0]:
            b[iso] = (float(p), float(ra))
    return best_by_omtag


def selectivity_rf_area(best_by_omtag, omtag, iso="U235"):
    """RF area of iso's optimum WITHIN the given omtag variant only."""
    return best_by_omtag[omtag][iso][1]


def check_variant_alignment(results, rtol=2e-3):
    """Data-level check that result keys are consistent with the data they name.

    For results_isotope_selectivity.json-style dicts:
      - selectivity_{omtag}_at_U235_opt.rf_area must equal unitary_{omtag}_U235.best_rf_area
      - decay_tau232_{omtag}_{iso}.rf_area must equal unitary_{omtag}_{iso}.best_rf_area
    Missing keys (e.g. older result files without these fields) are skipped, not rejected.
    Returns a list of error strings (empty = consistent).
    """
    errs = []
    for k, v in results.items():
        if not isinstance(v, dict):
            continue
        if k.startswith("selectivity_") and k.endswith("_at_U235_opt"):
            omtag = k[len("selectivity_"):-len("_at_U235_opt")]
            ref = results.get(f"unitary_{omtag}_U235")
            if isinstance(ref, dict) and "rf_area" in v and "best_rf_area" in ref:
                if abs(v["rf_area"] - ref["best_rf_area"]) > rtol:
                    errs.append(f"{k}: rf_area={v['rf_area']} != unitary_{omtag}_U235.best_rf_area={ref['best_rf_area']} (variant mixing?)")
        elif k.startswith("decay_tau232_"):
            rest = k[len("decay_tau232_"):]
            omtag, _, iso = rest.partition("_")
            ref = results.get(f"unitary_{omtag}_{iso}")
            if isinstance(ref, dict) and "rf_area" in v and "best_rf_area" in ref:
                if abs(v["rf_area"] - ref["best_rf_area"]) > rtol:
                    errs.append(f"{k}: rf_area={v['rf_area']} != unitary_{omtag}_{iso}.best_rf_area={ref['best_rf_area']} (variant mixing?)")
    return errs
