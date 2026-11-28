# Formal verification

This directory contains machine-checked proofs/checks of the **exact
algebraic and combinatorial lemmas** behind the paper.  The numerical quench
dynamics and the continuum/thermodynamic-limit interpretation are *not*
formalized; they are covered by the independent many-body cross-check in
`src/qed.py` and by the data audit in `src/audit.py`.

## 1. Lean 4 (kernel-checked)

Toolchain used: **Lean 4.11.0** (x86_64-windows).  The file
[`lean/SshVerification.lean`](lean/SshVerification.lean) compiles with no imports
beyond the core library, no Mathlib:

```bash
lean formal/lean/SshVerification.lean     # exit code 0, no errors
```

See [`lean/lean_output.txt`](lean/lean_output.txt) for the recorded run.

Verified statements (all exact integer/rational arithmetic, no floating point):

| theorem | statement |
| --- | --- |
| `zero_mode_annihilated` | the exact zero mode of the open SSH chain with 9 sites, `t1=3`, `t2=7`, satisfies `H u = 0`; the vector is supported on the odd sites with amplitudes `(-3/7)^k` (scaled by `7^4`) |
| `w0_rational_identity` | `1 - (3/7)^2 = 40/49` (cross-multiplied integer identity) |
| `finite_weight_close` | for the finite 9-site chain the edge weight differs from `40/49` by less than `10^-3` (checked as integer inequalities) |
| `jw_correlators_match` | for the product state with `a=3/5`, `b=4/5` on 5 sites: all 25 correlators `<c_i^+ c_j>` and all 5 coherences `<c_i>` agree **exactly** with the Jordan–Wigner formulas used in the paper, including all JW signs |
| `norm_is_25_pow_5` | the integer-scaled norm of the product state equals `25^5` |

The Jordan–Wigner check is the formal counterpart of the identity whose
implementation was found to be buggy during the self-audit
(`src/audit.py`); the Lean theorem checks the formula itself exactly.

## 2. Z3 (SMT-checked)

[`z3/verify.py`](z3/verify.py) proves 32 algebraic claims by showing that their
negation is unsatisfiable over the reals/integers.  It covers the general
zero-mode recurrence, the geometric-sum identity, the explicit zero mode, the
`40/49` weight identity, the JW formula instance, and the frequency-check
inequalities.  See [`z3/z3_output.txt`](z3/z3_output.txt) for the recorded run.

```bash
pip install z3-solver
python formal/z3/verify.py                # 32 PROVED, 0 failures
```

## 3. What is *not* verified

- The numerical time evolution, eigenvalues and quench dynamics are computed in
  floating point and are not formalized.  They are validated by an independent
  many-body exact-diagonalization cross-check (`src/qed.py`, agreement
  `1.6e-15`) and by the 20 consistency checks in `src/audit.py`.
- The interpretation of the edge weight, the frequency formula and the
  qualitative claims of the paper are physics statements, not formal theorems.
- No claim of a full formalization of the paper is made.
