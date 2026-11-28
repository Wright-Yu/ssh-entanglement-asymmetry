"""Generate all data for the paper.

Produces JSON files under data/ :
  validation.json    single-particle vs many-body cross-check
  ldos.json          local spectral functions of the SSH chain
  dynamics.json      Delta S(t) of the probe for the main cases
  stats_js.json      restoration statistics vs probe coupling Js
  finite_size.json   restoration statistics vs chain length L
  theta.json         dependence on the initial tilt angle theta
  summary.json       key numbers quoted in the paper

Robust observables (late-time window T_LATE):
  mean       time-averaged Delta S
  min        minimal Delta S  (degree of transient complete restoration)
  frac_low   fraction of time with Delta S < 0.1

Run from the repository root:
    python src/run_all.py
"""
import json
import os
import numpy as np

from qed import (ssh_bonds, hopping_matrix, with_probe, initial_correlators,
                 Propagator, site_asymmetry, local_spectral_function,
                 zero_mode_weight, ed_crosscheck)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

PHASES = {
    "topological": (0.3, 0.7),
    "trivial": (0.7, 0.3),
    "uniform": (0.5, 0.5),
}
TIMES = np.arange(0.0, 240.5, 0.5)
LATE = (80.0, 240.0)
LOW = 0.1


def stats(times, ds, late=LATE, low=LOW):
    m = (times >= late[0]) & (times <= late[1])
    d = ds[m]
    return dict(mean=float(d.mean()), std=float(d.std()),
                min=float(d.min()), frac_low=float(np.mean(d < low)),
                ds_initial=float(ds[0]))


def dynamics_curve(n_chain, t1, t2, probe_at, Js, theta=np.pi / 2, times=TIMES):
    h, target = with_probe(n_chain, t1, t2, probe_at=probe_at, Js=Js)
    prop = Propagator(h)
    C0, c0 = initial_correlators(h.shape[0], theta)
    ds, n_t, c_t = [], [], []
    for t in times:
        n, c = prop.site_state(t, C0, c0, 0)
        ds.append(site_asymmetry(n, c))
        n_t.append(n)
        c_t.append(abs(c))
    return np.array(ds), np.array(n_t), np.array(c_t), target


def save(name, obj):
    with open(os.path.join(DATA, name), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1)
    print("wrote data/" + name)


def main():
    summary = {}

    # ---------------------------------------------------------------- sanity
    val = []
    for row in ed_crosscheck(n_chain=6, t1=0.3, t2=0.7, probe_at="edge", Js=0.3,
                             times=(0.0, 1.5, 3.0)):
        t, ds_ed, ds_sp, n_ed, n_sp, dc = row
        val.append(dict(t=t, DeltaS_ED=ds_ed, DeltaS_SP=ds_sp,
                        dn=abs(n_ed - n_sp), dc=dc))
    save("validation.json", val)
    summary["validation_max_abs_diff"] = float(max(abs(v["DeltaS_ED"] - v["DeltaS_SP"]) for v in val))

    # ------------------------------------------------- local spectral function
    L = 60
    omega = np.linspace(-1.6, 1.6, 801)
    ldos = {"L": L, "omega": omega.tolist(), "eta": 0.02}
    for phase, (t1, t2) in PHASES.items():
        h = hopping_matrix(L + 1, ssh_bonds(L, t1, t2, offset=0))
        ldos[phase] = {
            "edge": local_spectral_function(h, 1, omega).tolist(),
            "bulk": local_spectral_function(h, L // 2 + 1, omega).tolist(),
            "zero_weight_edge": zero_mode_weight(h, 1),
            "zero_weight_bulk": zero_mode_weight(h, L // 2 + 1),
        }
    save("ldos.json", ldos)

    # ------------------------------------------------------- main dynamics
    Js_main = 0.1
    dyn = {"L": L, "Js": Js_main, "theta": float(np.pi / 2), "times": TIMES.tolist(),
           "late_window": LATE}
    for phase, (t1, t2) in PHASES.items():
        for probe_at in ("edge", "bulk"):
            ds, n_t, c_t, target = dynamics_curve(L, t1, t2, probe_at, Js_main)
            key = f"{phase}_{probe_at}"
            dyn[key] = {"ds": ds.tolist(), "n": n_t.tolist(), "abs_c": c_t.tolist(),
                        "target_site": int(target)}
            summary[f"stats_{key}"] = stats(TIMES, ds)
    save("dynamics.json", dyn)

    # ------------------------------------------------- statistics vs Js
    Js_list = [0.05, 0.1, 0.2, 0.3, 0.5]
    pj = {"L": L, "Js_list": Js_list, "theta": float(np.pi / 2),
          "late_window": LATE, "low": LOW}
    for phase, (t1, t2) in PHASES.items():
        for probe_at in ("edge", "bulk"):
            means, mins, fracs = [], [], []
            for Js in Js_list:
                ds, _, _, _ = dynamics_curve(L, t1, t2, probe_at, Js)
                st = stats(TIMES, ds)
                means.append(st["mean"]); mins.append(st["min"]); fracs.append(st["frac_low"])
            pj[f"{phase}_{probe_at}"] = {"mean": means, "min": mins, "frac_low": fracs}

    # dominant angular frequency of the edge-probe oscillation (zero-mode
    # hybridization is expected to give omega ~ 2 Js sqrt(w0))
    def dominant_omega(times, ds):
        x = ds - ds.mean()
        spec = np.abs(np.fft.rfft(x))
        freq = np.fft.rfftfreq(len(times), times[1] - times[0])
        spec[0] = 0.0
        return float(2.0 * np.pi * freq[np.argmax(spec)])

    for Js in Js_list:
        ds, _, _, _ = dynamics_curve(L, 0.3, 0.7, "edge", Js)
        pj.setdefault("omega_topological_edge", {})[f"{Js}"] = dominant_omega(TIMES, ds)
        ds2, _, _, _ = dynamics_curve(L, 0.7, 0.3, "edge", Js)
        pj.setdefault("omega_trivial_edge", {})[f"{Js}"] = dominant_omega(TIMES, ds2)
    pj["omega_expected_slope"] = 2.0 * np.sqrt(ldos["topological"]["zero_weight_edge"])
    save("stats_js.json", pj)

    # ------------------------------------------------- finite size
    Ls = [20, 40, 80]
    fs = {"Ls": Ls, "Js": Js_main, "theta": float(np.pi / 2),
          "late_window": LATE, "low": LOW}
    for phase, (t1, t2) in PHASES.items():
        for probe_at in ("edge", "bulk"):
            means, mins, fracs = [], [], []
            for Lx in Ls:
                ds, _, _, _ = dynamics_curve(Lx, t1, t2, probe_at, Js_main)
                st = stats(TIMES, ds)
                means.append(st["mean"]); mins.append(st["min"]); fracs.append(st["frac_low"])
            fs[f"{phase}_{probe_at}"] = {"mean": means, "min": mins, "frac_low": fracs}
    save("finite_size.json", fs)

    # ------------------------------------------------- tilt-angle dependence
    thetas = [np.pi / 4, np.pi / 2, 3 * np.pi / 4]
    th = {"L": L, "Js": Js_main, "thetas": [float(x) for x in thetas],
          "late_window": LATE, "low": LOW}
    for phase, (t1, t2) in PHASES.items():
        for probe_at in ("edge", "bulk"):
            means, mins, fracs, ds0 = [], [], [], []
            for theta in thetas:
                ds, _, _, _ = dynamics_curve(L, t1, t2, probe_at, Js_main, theta=theta)
                st = stats(TIMES, ds)
                means.append(st["mean"]); mins.append(st["min"])
                fracs.append(st["frac_low"]); ds0.append(st["ds_initial"])
            th[f"{phase}_{probe_at}"] = {"mean": means, "min": mins,
                                         "frac_low": fracs, "ds_initial": ds0}
    save("theta.json", th)

    # ------------------------------------------------- summary numbers
    summary["L_main"] = L
    summary["Js_main"] = Js_main
    summary["late_window"] = LATE
    summary["zero_weight"] = {
        phase: {"edge": ldos[phase]["zero_weight_edge"],
                "bulk": ldos[phase]["zero_weight_bulk"]}
        for phase in PHASES
    }
    save("summary.json", summary)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
