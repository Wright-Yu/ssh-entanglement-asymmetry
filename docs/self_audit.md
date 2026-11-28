# Self-audit and formal verification report

Date: 2026-11-28.  Commands (from the repository root):

```bash
python src/qed.py            # single-particle vs many-body ED cross-check
python src/audit.py          # exact-rational + data-consistency audit (20 checks)
python formal/z3/verify.py   # SMT proofs of the exact algebraic lemmas (32 claims)
lean formal/lean/SshVerification.lean   # Lean 4.11 kernel check (exit 0)
```

## 1. Result summary

| check | result |
| --- | --- |
| `src/qed.py` ED cross-check | max abs difference `1.61e-15` |
| `src/audit.py` | **20 / 20 PASS** |
| `formal/z3/verify.py` | **32 / 32 PROVED** (unsat certificates) |
| `formal/lean/SshVerification.lean` | **compiled, exit code 0** (Lean 4.11.0) |

The audit covers: (i) the exact Jordan–Wigner correlation formulas; (ii) the
exact SSH zero mode and edge-weight identity; (iii) every number quoted in the
paper (asymmetry minima, restoration fractions, finite-size and coupling scans,
frequency check, bulk-probe comparison, zero times).

## 2. Errors found in the first version and fixed

The self-audit found real problems, which were corrected before release:

1. **Zero-crossing times.** The paper said the topological-edge asymmetry
   reaches zero at `t ≈ 21, 55, 88`.  The data shows the actual minima at
   `t ≈ 17.5, 52.5, 87.0` (period `≈ 34.8`).  Fixed.
2. **Overstated bulk-probe control.** The paper claimed the bulk-probe curves of
   the two phases are "indistinguishable".  This is wrong at the transient
   level: the maximum difference between the two curves is `0.039`.  What is
   true is that the late-time statistics are phase-independent (mean `0.6276`
   vs `0.6275`, zero restoration fraction in both).  The text and the figure
   were corrected; the figure now shows both bulk curves.
3. **`ΔS_min ≃ 0.60`.** The actual minimum among the non-restoring cases is
   `0.5954` (topological bulk), so the paper now says `≳ 0.59`.
4. **Heaviside notation.** `Θ(|i-j|-1)` in Eq. (8) was ambiguous at `|i-j|=1`;
   the definition `Θ(0)=1` is now stated.
5. **Missing exact weight formula.** The numerical zero-mode weight `0.816` is
   in fact the exact semi-infinite-chain value `1-(t1/t2)^2 = 40/49 =
   0.816326530612…`; this identity and its numerical verification were added to
   Sec. 4.1.

In addition, the first version of the audit script itself had a bug in the
`c_i^dagger` action (it flipped a bit in the wrong direction).  After the fix,
the Jordan–Wigner formulas pass exactly (`L=5`, rational state `a=3/5, b=4/5`),
and the same identity is now kernel-checked in Lean.

## 3. What is machine-checked and what is not

**Machine-checked (Lean 4 kernel):**

- exact zero mode on the odd chain (`L=9`, `t1=3`, `t2=7`): `H u = 0`;
- `1-(3/7)^2 = 40/49` and `|w_finite - 40/49| < 10^-3` for the finite chain;
- all 25 correlators `<c_i^+ c_j>` and all 5 coherences `<c_i>` of the concrete
  product state (`L=5`, `a=3/5`, `b=4/5`) against the exact Jordan–Wigner
  formulas, with all sign conventions;
- the integer-scaled normalisation `25^5`.

**Machine-checked (Z3/SMT):** 32 algebraic claims, including the general
zero-mode recurrence, the geometric sum, the explicit zero mode, the `40/49`
identity and the frequency-check inequalities.

**Not formally verified:** the floating-point quench dynamics, the
thermodynamic-limit interpretation, and the physics narrative.  These rest on
an independent many-body cross-check (`1.6e-15`) and the 20 data checks above.
No claim of a complete formalization of the physics is made.

## 4. Reproducibility note

The Lean toolchain (4.11.0, ~280 MB) was downloaded into `tools/` during the
audit; it is excluded from the repository by `.gitignore`.  A user with Lean 4
installed (no Mathlib needed) can re-run the kernel check directly:

```bash
lean formal/lean/SshVerification.lean && echo OK
```

The Lean run log is stored in `formal/lean/lean_output.txt`; the Z3 output is
stored in `formal/z3/z3_output.txt`.
