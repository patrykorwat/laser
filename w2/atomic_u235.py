"""Atomic 235U W2 evaluation with LITERATURE parameters, multiprocessing-parallel.
Parameters: 5L6 (J_g=6, I=7/2, A_g=371.28 MHz) -> 7M7 16900.386 cm-1 (J_m=7,
A_m=-68.3457 MHz, tau=232+-25 ns), 591.5 nm line. Sources: EVIDENCE_LEDGER.csv
LIT-006/007/011/012. Output: results_atomic_U235.json
"""
import os, sys, json
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w1"))
os.chdir(HERE)
import robustness_w2 as rw

AgU = -0.060559          # GHz; A(5L6, 235U) = -60.559(3) MHz, Opt. Lett. 4, 35 (LIT-013)
AmU = None               # A(7M7, 235U): in Gangrsky Z.Phys.D 42 (1997) table, NOT yet transcribed (#30) -> run blocked until set
TAU = 232.0                       # ns
XF = rw.XF

def unitary_point(args):
    Jg, Jm, I, omtag, ra = args
    kw = dict(Om_GHz=50.0) if omtag == "Om50GHz" else dict(Om_over_A=10.0)
    w = rw.W2(Jg, Jm, I, Ag=AgU, Am=AmU, **kw)
    p, _, _ = w.run(float(ra))
    return p

def decay_point(args):
    Jg, Jm, I, omtag, ra = args
    kw = dict(Om_GHz=50.0) if omtag == "Om50GHz" else dict(Om_over_A=10.0)
    w = rw.W2(Jg, Jm, I, Ag=AgU, Am=AmU, **kw)
    return rw.run_full_lindblad(w, float(ra), TAU)

if __name__ == "__main__":
    R = {"params": {"Jg": 6, "Jm": 7, "I": 3.5, "Ag_GHz": AgU, "Am_GHz": AmU,
                     "tau_ns": TAU, "line_nm": 591.5, "line_note": "591.5 nm U I line; dipole normalized to max element — no absolute A-coefficient used (issue #26)",
                     "sources": "lifetime_validation/EVIDENCE_LEDGER.csv LIT-006/007/011/012"}}
    if AmU is None:
        raise SystemExit("A(7M7,235U) not yet transcribed from Gangrsky (issue #30) — refusing to run with wrong parameters")
    ras = list(np.linspace(0.2, 2 * np.pi, 16))
    for omtag in ["Om50GHz", "OmA10"]:
        jobs = [(6, 7, 3.5, omtag, ra) for ra in ras]
        with Pool(min(20, os.cpu_count() or 4)) as pool:
            ps = pool.map(unitary_point, jobs)
        best = int(np.argmax(ps))
        R[f"unitary_{omtag}"] = {"best_Pm": round(float(ps[best]), 5), "best_rf_area": round(float(ras[best]), 3),
                                 "rows": [round(float(p), 5) for p in ps]}
        # I=0 at best area
        p0 = unitary_point((6, 7, 0, omtag, ras[best]))
        R[f"unitary_{omtag}"]["Pm_I0"] = p0
        print(f"[U235] unitary {omtag}: best Pm(I>0)={ps[best]:.4f} @ rf {ras[best]:.2f}, Pm(I=0)={p0:.2e}", flush=True)
        # full-Lindblad with decay tau=232 ns at best area
        with Pool(4) as pool:
            f1, f0 = pool.map(decay_point, [(6, 7, 3.5, omtag, ras[best]), (6, 7, 0, omtag, ras[best])])
        S = f1["Pm"] / f0["Pm"] if f0["Pm"] > 0 else None
        xp = S * XF / ((S - 1) * XF + 1) if S else None
        R[f"decay_tau232_{omtag}"] = {"rf_area": round(float(ras[best]), 3),
            "Pm_Igt0": round(f1["Pm"], 6), "Pm_I0": round(f0["Pm"], 8),
            "n_emit_total": round(f1["n_emit_total"], 5), "n_emit_optical": round(f1["n_emit_optical"], 6),
            "n_emit_RF": round(f1["n_emit_RF"], 5), "S": S and round(S, 2), "xp": xp and round(xp, 5)}
        print(f"[U235] {omtag} tau=232ns full-Lindblad: Pm(I>0)={f1['Pm']:.4f} Pm(I=0)={f0['Pm']:.2e} "
              f"S={S and round(S,1)} xp={xp and round(100*xp,2)}% n_emit_opt={f1['n_emit_optical']:.4f}", flush=True)
    json.dump(R, open("results_atomic_U235.json", "w"), indent=1, default=float)
    print("saved results_atomic_U235.json", flush=True)
