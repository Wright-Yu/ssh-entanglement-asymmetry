"""Independent self-audit of the paper's claims.

Exact-rational checks of the key analytic identities (with `fractions`), plus
consistency checks of every number quoted in the paper against data/*.json.

Run from the repository root:
    python src/audit.py
Writes docs/self_audit_data.json and prints PASS/FAIL lines.
"""
import json
import os
import numpy as np
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")

results = []


def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + ("   " + detail if detail else ""))
    return ok


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------------------
# 1. exact-rational check of the initial Jordan-Wigner correlators
# ---------------------------------------------------------------------------
def apply_annihilation(psi, i, L):
    """c_i |psi> on a list over 2^L bitstrings (bit 0 = site 0), with JW sign."""
    out = [F(0)] * (1 << L)
    for x in range(1 << L):
        if (x >> i) & 1:
            below = bin(x & ((1 << i) - 1)).count("1")
            sign = -1 if below % 2 else 1
            out[x ^ (1 << i)] = sign * psi[x]
    return out


def apply_create(psi, i, L):
    """c_i^dagger |psi>: flips bit i from 0 to 1 with the same JW sign rule."""
    out = [F(0)] * (1 << L)
    for x in range(1 << L):
        if not ((x >> i) & 1):
            below = bin(x & ((1 << i) - 1)).count("1")
            sign = -1 if below % 2 else 1
            out[x ^ (1 << i)] = sign * psi[x]
    return out


def exact_correlators(L, a, b):
    """Exact <c_i^+ c_j> and <c_i> for the product state prod(a|0>+b|1>), a^2+b^2=1."""
    dim = 1 << L
    psi = []
    for x in range(dim):
        n_on = bin(x).count("1")
        psi.append((a ** (L - n_on)) * (b ** n_on))
    C = {}
    for i in range(L):
        for j in range(L):
            if j == i:
                C[(i, j)] = sum(psi[x] * psi[x] for x in range(dim) if (x >> i) & 1)
            else:
                tmp = apply_annihilation(psi, j, L)
                tmp = apply_create(tmp, i, L)
                C[(i, j)] = sum(psi[x] * tmp[x] for x in range(dim))
    cvec = {}
    for i in range(L):
        tmp = apply_annihilation(psi, i, L)
        cvec[i] = sum(psi[x] * tmp[x] for x in range(dim))
    return psi, C, cvec


def check_jw_formula():
    L = 5
    a = F(3, 5)
    b = F(4, 5)
    assert a * a + b * b == 1
    n0 = b * b
    c0 = a * b
    ct = a * a - b * b
    psi, C, cvec = exact_correlators(L, a, b)
    ok = True
    for i in range(L):
        for j in range(L):
            expect = n0 if i == j else c0 * c0 * (ct ** (abs(i - j) - 1))
            ok = ok and (C[(i, j)] == expect)
    for i in range(L):
        ok = ok and (cvec[i] == c0 * (ct ** i))
    check("JW correlator formula (exact rationals, L=5, a=3/5, b=4/5)", ok)
    check("initial density n0 = b^2 = 16/25", n0 == F(16, 25))
    return ok


# ---------------------------------------------------------------------------
# 2. exact-rational SSH zero mode on an odd chain
# ---------------------------------------------------------------------------
def exact_ssh_hamiltonian(L, t1, t2):
    H = [[F(0) for _ in range(L)] for _ in range(L)]
    for j in range(1, L):  # bond j (1-based) between sites j-1 and j
        t = t1 if j % 2 == 1 else t2
        H[j - 1][j] -= t
        H[j][j - 1] -= t
    return H


def apply_matrix(H, v):
    n = len(H)
    return [sum(H[i][j] * v[j] for j in range(n)) for i in range(n)]


def check_zero_mode():
    t1, t2 = F(3), F(7)
    L = 9  # odd number of sites -> exact zero mode at E = 0
    H = exact_ssh_hamiltonian(L, t1, t2)
    r = t1 / t2
    v = [F(0)] * L
    for k in range((L + 1) // 2):
        v[2 * k] = (-r) ** k
    Hv = apply_matrix(H, v)
    ok = all(x == 0 for x in Hv)
    check("SSH zero mode H v = 0 (exact rationals, L=9, t1=3, t2=7)", ok,
          "v_(2k+1) = (-3/7)^k")

    # finite-chain normalization and its closed form
    N = (L + 1) // 2
    norm2 = sum((r ** (2 * k)) for k in range(N))
    closed = (1 - r ** (2 * N)) / (1 - r * r)
    ok_geo = (norm2 == closed)
    w1_finite = F(1) / norm2
    w1_semi = F(1) - r * r
    ok2 = ok_geo and (w1_semi == F(40, 49)) and (abs(float(w1_finite - w1_semi)) < 1e-3)
    check("edge weight: exact finite geometric sum equals closed form", ok_geo,
          f"N={N}, r=3/7")
    check("edge weight identity w0 = 1-(t1/t2)^2 = 40/49 (semi-infinite limit)", ok2,
          f"finite L=9: {float(w1_finite):.15f}, limit: {float(w1_semi):.15f}")
    return ok and ok2


# ---------------------------------------------------------------------------
# 3. numerical-data consistency with the paper
# ---------------------------------------------------------------------------
def check_data():
    s = load("summary.json")
    v = load("validation.json")
    ldos = load("ldos.json")
    pj = load("stats_js.json")
    fs = load("finite_size.json")
    th = load("theta.json")
    dyn = load("dynamics.json")

    check("ED vs single-particle max |DeltaS| < 1e-12",
          s["validation_max_abs_diff"] < 1e-12, f"{s['validation_max_abs_diff']:.2e}")

    w_edge = ldos["topological"]["zero_weight_edge"]
    check("numeric zero-mode weight equals 40/49", abs(w_edge - 40 / 49) < 1e-12,
          f"{w_edge:.15f}")
    check("trivial edge zero-mode weight = 0", ldos["trivial"]["zero_weight_edge"] == 0.0)
    check("bulk zero-mode weight < 1e-9 (both phases)",
          max(ldos["topological"]["zero_weight_bulk"],
              ldos["trivial"]["zero_weight_bulk"]) < 1e-9)

    te = s["stats_topological_edge"]
    tr = s["stats_trivial_edge"]
    tb = s["stats_topological_bulk"]
    check("topological edge: DeltaS_min < 1e-4", te["min"] < 1e-4, f"{te['min']:.2e}")
    check("topological edge: restoration fraction ~ 0.318",
          abs(te["frac_low"] - 0.3177570093457944) < 1e-9, f"{te['frac_low']:.6f}")
    check("trivial edge: DeltaS_min > 0.59", tr["min"] > 0.59, f"{tr['min']:.4f}")
    check("trivial edge / bulk: restoration fraction = 0",
          tr["frac_low"] == 0.0 and tb["frac_low"] == 0.0)
    check("topological bulk: DeltaS_min > 0.59", tb["min"] > 0.59, f"{tb['min']:.4f}")

    # bulk probe: late-time statistics are phase-independent, transients only weakly
    a = np.array(dyn["topological_bulk"]["ds"])
    b = np.array(dyn["trivial_bulk"]["ds"])
    tarr = np.array(dyn["times"])
    late = tarr >= 80
    maxdiff = float(np.max(np.abs(a - b)))
    late_meandiff = float(abs(a[late].mean() - b[late].mean()))
    check("bulk probe: late-time statistics phase-independent, transients differ only weakly",
          (late_meandiff < 1e-3) and (maxdiff < 0.1),
          f"late mean diff={late_meandiff:.2e}, max transient diff={maxdiff:.2e}")

    # zero times of the topological-edge signal (paper quotes three of them)
    ds = np.array(dyn["topological_edge"]["ds"])
    t = np.array(dyn["times"])
    mins = []
    for k in range(1, len(ds) - 1):
        if ds[k] < ds[k - 1] and ds[k] < ds[k + 1] and ds[k] < 1e-3:
            mins.append(float(t[k]))
    ok = (len(mins) >= 3 and abs(mins[0] - 17.5) <= 2.0
          and abs(mins[1] - 52.5) <= 2.0 and abs(mins[2] - 87.0) <= 2.0)
    check("topological edge reaches DeltaS < 1e-3 periodically at t≈17.5,52.5,87", ok,
          f"t = {[round(x, 1) for x in mins[:5]]}")

    # finite-size convergence
    ok = (all(x < 1e-4 for x in fs["topological_edge"]["min"]) and
          len(set(round(x, 12) for x in fs["topological_edge"]["frac_low"])) == 1 and
          all(x > 0.5 for x in fs["trivial_edge"]["min"]))
    check("finite-size: topological edge min~0, fraction constant; trivial min > 0.5", ok,
          f"frac = {fs['topological_edge']['frac_low']}")

    # Js robustness
    ok = (all(x < 1e-4 for x in pj["topological_edge"]["min"]) and
          all(x == 0.0 for x in pj["trivial_edge"]["frac_low"]))
    check("Js scan: topological edge min~0 for all Js; trivial fraction=0", ok)

    # frequency vs zero-mode hybridization
    w0 = w_edge
    ok = True
    vals = []
    for Js in ("0.1", "0.2"):
        ratio = pj["omega_topological_edge"][Js] / float(Js)
        vals.append(ratio)
        ok = ok and abs(ratio - 2 * np.sqrt(w0)) / (2 * np.sqrt(w0)) < 0.02
    check("omega/Js matches 2*sqrt(w0) within 2% (Js=0.1, 0.2)", ok,
          f"ratios={[round(x, 4) for x in vals]}, expected={2 * np.sqrt(w0):.4f}")

    # theta dependence
    ok = (th["topological_edge"]["min"][1] < 1e-4 and
          th["topological_edge"]["min"][0] < th["trivial_edge"]["min"][0])
    check("tilt-angle trend: theta=pi/2 gives min~0; theta=pi/4 topo < trivial", ok,
          f"topo={th['topological_edge']['min']}, trivial={th['trivial_edge']['min']}")
    return True


if __name__ == "__main__":
    print("=" * 78)
    print("EXACT-RATIONAL CHECKS")
    print("=" * 78)
    check_jw_formula()
    check_zero_mode()
    print("=" * 78)
    print("NUMERICAL-DATA CONSISTENCY CHECKS")
    print("=" * 78)
    check_data()
    n_fail = sum(1 for r in results if not r["ok"])
    print("=" * 78)
    print(f"TOTAL: {len(results)} checks, {n_fail} failures")
    os.makedirs(DOCS, exist_ok=True)
    with open(os.path.join(DOCS, "self_audit_data.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
    print("wrote docs/self_audit_data.json")
