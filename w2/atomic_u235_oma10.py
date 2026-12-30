import os, sys, json
import numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "w1"))
os.chdir(HERE)
import robustness_w2 as rw
AgU, AmU, TAU = 0.37128, -0.0683457, 232.0
def decay_point(args):
    I, ra = args
    w = rw.W2(6, 7, I, Ag=AgU, Am=AmU, Om_over_A=10.0)
    return rw.run_full_lindblad(w, float(ra), TAU, rtol=1e-7)
if __name__ == "__main__":
    ra = 2 * np.pi
    with Pool(2) as pool:
        f1, f0 = pool.map(decay_point, [(3.5, ra), (0, ra)])
    S = f1["Pm"] / f0["Pm"] if f0["Pm"] > 0 else None
    xp = S * rw.XF / ((S - 1) * rw.XF + 1) if S else None
    R = {"rf_area": ra, "rtol": 1e-7, "Pm_Igt0": round(f1["Pm"], 6), "Pm_I0": round(f0["Pm"], 8),
         "n_emit_total": round(f1["n_emit_total"], 5), "n_emit_optical": round(f1["n_emit_optical"], 6),
         "n_emit_RF": round(f1["n_emit_RF"], 5), "S": S and round(S, 2), "xp": xp and round(xp, 5)}
    print(json.dumps(R), flush=True)
    json.dump(R, open("results_atomic_U235_OmA10.json", "w"), indent=1)
    print("saved", flush=True)
