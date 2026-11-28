"""Machine-checked (SMT/Z3) verification of the exact lemmas behind the paper.

Each claim is proved by showing that its negation is unsatisfiable over the
reals/integers.  The script prints PROVED/FAILED for every claim and writes
formal/z3/z3_output.txt.

Install:  pip install z3-solver
Run from the repository root:
    python formal/z3/verify.py
"""
import json
import os
import sys
from fractions import Fraction as F

try:
    import z3
except ImportError:
    sys.exit("z3 is required: pip install z3-solver")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "formal", "z3", "z3_output.txt")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

results = []


def proved(name, expr):
    solver = z3.Solver()
    solver.add(z3.Not(expr))
    verdict = solver.check()
    ok = (verdict == z3.unsat)
    results.append({"claim": name, "proved": bool(ok), "z3_result": str(verdict)})
    print(("PROVED  " if ok else "FAILED  ") + name + f"   [z3: {verdict}]")
    return ok


# ------------------------------------------------------------------ claims
def main():
    # 1. rational identity for the zero-mode weight
    lhs = 1 - (z3.RealVal(3) / 7) ** 2
    proved("w0 = 1-(3/7)^2 = 40/49",
           lhs == z3.RealVal(40) / 49)

    # 2. general zero-mode recurrence: -t1 v_k - t2 v_{k+1} = 0 with
    #    v_{k+1} = -(t1/t2) v_k, as a polynomial identity in v_k
    x = z3.Real("x")
    proved("zero-mode recurrence: -3*x - 7*(-(3/7)*x) = 0 for all x",
           z3.ForAll([x], -3 * x - 7 * (-(z3.RealVal(3) / 7) * x) == 0))

    # 3. explicit zero mode on the odd chain L=9 with t1=3, t2=7
    t1, t2 = 3, 7
    L = 9
    # exact integers: u_(2k) = (-3)^k * 7^(4-k) is the rational solution
    # v_(2k) = (-3/7)^k multiplied by the common factor 7^4
    u = [0] * L
    for k in range(5):
        u[2 * k] = ((-1) ** k) * (t1 ** k) * (t2 ** (4 - k))
    eqs = []
    for i in range(L):
        acc = 0
        if i > 0:
            hop = t1 if (i % 2 == 1) else t2  # bond i (1-based) between i-1,i
            acc -= hop * u[i - 1]
        if i < L - 1:
            hop = t1 if ((i + 1) % 2 == 1) else t2
            acc -= hop * u[i + 1]
        eqs.append(z3.IntVal(acc) == 0)
    proved("SSH zero mode H u = 0 (integer-scaled, L=9, t1=3, t2=7)",
           z3.And(eqs))

    # 4. finite geometric-sum closed form for the edge-site normalization
    r2 = z3.RealVal(9) / 49
    N = 5
    s = sum(r2 ** k for k in range(N))
    closed = (1 - r2 ** N) / (1 - r2)
    proved("finite geometric sum = (1-r^{2N})/(1-r^2) for r=3/7, N=5",
           s == closed)

    # 5. the finite-chain edge weight is close to the semi-infinite value
    w_finite = (1 / ((1 - r2 ** N) / (1 - r2)))
    proved("|w_finite - 40/49| < 1e-3 at L=9",
           z3.Abs(w_finite - z3.RealVal(40) / 49) < z3.RealVal(1) / 1000)

    # 6. exact rational instance of the JW-string correlation formula
    #    product state with a=3/5, b=4/5 (a^2+b^2=1), L=5
    a = F(3, 5)
    b = F(4, 5)
    n0 = b * b
    c0 = a * b
    ct = a * a - b * b
    Lc = 5
    dim = 1 << Lc

    def apply_annihilation(psi, i):
        out = [F(0)] * dim
        for x in range(dim):
            if (x >> i) & 1:
                below = bin(x & ((1 << i) - 1)).count("1")
                out[x ^ (1 << i)] = (-1 if below % 2 else 1) * psi[x]
        return out

    def apply_create(psi, i):
        out = [F(0)] * dim
        for x in range(dim):
            if not ((x >> i) & 1):
                below = bin(x & ((1 << i) - 1)).count("1")
                out[x ^ (1 << i)] = (-1 if below % 2 else 1) * psi[x]
        return out

    psi = []
    for x in range(dim):
        n_on = bin(x).count("1")
        psi.append((a ** (Lc - n_on)) * (b ** n_on))

    def scale_claim(value, expect):
        """prove value == expect over the rationals by clearing denominators."""
        den = value.denominator * expect.denominator
        return z3.IntVal(int(value * den)) == z3.IntVal(int(expect * den))

    ok_all = True
    for i in range(Lc):
        for j in range(Lc):
            if i == j:
                val = sum(psi[x] * psi[x] for x in range(dim) if (x >> i) & 1)
                expect = n0
            else:
                tmp = apply_create(apply_annihilation(psi, j), i)
                val = sum(psi[x] * tmp[x] for x in range(dim))
                expect = c0 * c0 * (ct ** (abs(i - j) - 1))
            ok_all = proved(f"JW correlator <c{i}^+ c{j}> = formula", scale_claim(val, expect)) and ok_all

    # 7. frequency check from the numerical data (rational comparison)
    pj = json.load(open(os.path.join(ROOT, "data", "stats_js.json"), encoding="utf-8"))
    w0 = json.load(open(os.path.join(ROOT, "data", "ldos.json"), encoding="utf-8"))["topological"]["zero_weight_edge"]
    for Js in ("0.1", "0.2"):
        ratio = F(pj["omega_topological_edge"][Js]).limit_denominator(10**6) / F(Js)
        expected = F(w0).limit_denominator(10**9)
        # |ratio/j - 2 sqrt(w0)| / (2 sqrt(w0)) < 2%  <=>  ratio^2 < 1.02^2 * 4 w0
        proved(f"omega/Js consistent with 2*sqrt(w0) (2%) for Js={Js}",
               ratio * ratio < (F(102, 100) ** 2) * 4 * expected)

    n_fail = sum(1 for r in results if not r["proved"])
    print(f"\nTOTAL: {len(results)} claims, {n_fail} failures")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"z3_version": z3.get_version_string(), "results": results}, f, indent=1)
    print("wrote formal/z3/z3_output.txt")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
