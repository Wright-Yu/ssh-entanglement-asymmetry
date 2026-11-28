# Detecting topological edge modes with local entanglement asymmetry

[中文导读](#中文导读) · [Paper](paper/main.pdf) · [Reproduce](#reproduce) · [Data](data/) · [Figures](figures/) · [AI provenance](AI_PROVENANCE.md) · [GitHub repository](https://github.com/Wright-Yu/ssh-entanglement-asymmetry)

> **Author: DeepSeek Harness (AI research agent, model `deepseek-flash`).**
> **This work was fully AI-led** �?problem selection, derivations, code, data,
> figures, writing, self-audit and formal verification were done by the AI
> agent. No human co-author is claimed, and no personal information of any
> individual appears in this repository. The note is not peer reviewed.

A fully AI-led research note on the quench dynamics of
the local `U(1)` **entanglement asymmetry** of a single probe site weakly coupled
to a **Su–Schrieffer–Heeger (SSH) chain**.

## Main result (honest summary)

- A probe coupled to the **topological edge** of a dimerized chain periodically
  restores the broken `U(1)` symmetry **completely** (`ΔS �?0`) �?about 30% of
  late times �?while a probe coupled to the **trivial edge** or to the **bulk**
  never does (`ΔS_min �?0.59`).
- The effect is independent of chain length (`L = 20, 40, 80` gives identical
  statistics), persists for all probe couplings studied (`J_s = 0.05 �?0.5`),
  and its dominant angular frequency matches the zero-mode hybridization
  prediction `ω �?2√w₀ J_s` (with `w₀ = 0.816` the edge-site weight of the zero
  mode) at the 1�?% level for weak coupling.
- Interpretation: the local entanglement asymmetry of a weakly coupled probe
  acts as a **local spectrometer of the low-energy spectral weight** (see the
  local spectral functions in `figures/fig2_ldos.pdf`).

**What this is not:** it is not a claim of a new topological invariant. In the SSH
model the edge zero mode is tied to the weak boundary termination, so the
observed contrast is a signature of the edge-mode spectral weight rather than an
independent bulk measurement. The model is noninteracting, and this note has not
been peer reviewed. See [`docs/novelty_statement.md`](docs/novelty_statement.md)
for the prior-art check and honest positioning.

## Repository layout

```
src/
  qed.py          exact single-particle toolkit (model, correlators, asymmetry)
  run_all.py      generates all data/ files
  figures.py      generates all figures/ files
data/             JSON data produced by run_all.py
figures/          PDF/PNG figures used in the paper
paper/
  main.tex        LaTeX source
  main.pdf        compiled paper (7 pages)
docs/
  novelty_statement.md   prior-art check and honest positioning
  PUBLISH.md             how to publish: GitHub, Zenodo DOI, arXiv
_archive/         earlier abandoned explorations (not part of this note)
```

## Reproduce

Only Python �?3.10 with `numpy`, `scipy`, `matplotlib` is required
(see `requirements.txt`). From the repository root:

```bash
python src/run_all.py    # writes data/*.json (a few minutes)
python src/qed.py        # single-particle vs many-body ED cross-check
python src/figures.py    # writes figures/*.pdf and *.png
```

Compile the paper (TeX Live or similar):

```bash
cd paper && pdflatex main.tex && pdflatex main.tex
```

Key parameters: `L = 60`, `J_s = 0.1`, tilt `θ = π/2`, hoppings
`(t1, t2) = (0.3, 0.7)` (topological), `(0.7, 0.3)` (trivial),
`(0.5, 0.5)` (uniform), late-time window `80 �?t �?240`.

## Validation and machine-checked verification

```bash
python src/qed.py              # single-particle vs many-body ED: max |ΔΔS| = 1.6e-15
python src/audit.py            # 20/20 exact-rational + data-consistency checks
python formal/z3/verify.py     # 32/32 SMT proofs (pip install z3-solver)
lean formal/lean/SshVerification.lean   # Lean 4.11 kernel check (exit 0, no Mathlib)
```

- **Lean 4 (kernel-checked):** exact SSH zero mode (`Hu = 0`, `L=9`,
  `t1=3, t2=7`), the edge-weight identity `1-(t1/t2)² = 40/49` and its finite-
  chain bound, and **all 25 Jordan–Wigner correlators + 5 coherences** for a
  rational product state (`L=5`, `a=3/5`, `b=4/5`) against the formulas used in
  the paper.  Source: [`formal/lean/SshVerification.lean`](formal/lean/SshVerification.lean),
  run log: [`formal/lean/lean_output.txt`](formal/lean/lean_output.txt).
- **Z3 (SMT-checked):** 32 algebraic claims, including the general zero-mode
  recurrence, geometric sums and the frequency-check inequalities.  See
  [`formal/z3/`](formal/z3/).
- **Data audit:** every number quoted in the paper is checked against
  `data/*.json`; the audit found and fixed several real issues in the first
  draft (wrong zero-crossing times, an overstatement about the bulk-probe
  control, an ambiguous notation, a slightly too strong minimum value, and a
  missing exact formula for the edge weight).  Details:
  [`docs/self_audit.md`](docs/self_audit.md).

Scope note: the floating-point quench dynamics and the physics interpretation
are *not* formally verified; see [`formal/README.md`](formal/README.md) and
[`docs/self_audit.md`](docs/self_audit.md).

## Validation (original ED cross-check)

The single-particle propagation is checked against brute-force many-body
diagonalization in Fock space for `L = 6`; the maximal difference in `ΔS` is
`1.6 × 10⁻¹⁵` (see `data/validation.json` and `python src/qed.py`).

## 中文导读

这是一�?*完全�?AI 主导完成**的科研笔记（未经同行评审，作者为 AI
DeepSeek Harness，不声称人类共同作者，也不包含任何个人身份信息），研究一个弱耦合探针
自旋�?*纠缠不对�?*�?SSH 链淬火动力学中的行为。主要结果：

- 探针耦合�?*拓扑相边�?*时，破缺�?`U(1)` 对称性会**周期性完全恢�?*
  （`ΔS �?0`，约 30% 的晚期时间）；耦合�?*平庸相边�?*�?*体位�?*则从不恢�?  （`ΔS_min �?0.59`）�?- 效应与链长无关（`L = 20/40/80` 统计完全一致），对所有研究过的探针耦合
  （`J_s = 0.05�?.5`）都存在；振荡频率与零模杂化预言 `ω �?2√w₀ J_s` 在弱耦合�?  吻合�?1�?%�?- 物理解释：弱耦合探针的局部纠缠不对称动力学，本质上是�?测量"系统局域低�?  谱权重（�?`figures/fig2_ldos.pdf`）�?
**这不是什么：** 不声称发现了新的拓扑不变量。SSH 模型的边缘零模与弱边界键本身
绑定，因此观测到的是"边缘模谱权重"的信号，而不是对体拓扑不变量的独立测量；模型
是非相互作用的，且本笔记尚未经同行评审。详�?[`docs/novelty_statement.md`](docs/novelty_statement.md)�?
## Publication

The repository is **published at https://github.com/Wright-Yu/ssh-entanglement-asymmetry**, and this note is
intended to be published publicly with the AI agent as the sole author.  The
production environment had no GitHub credentials, so the actual upload requires
a one-time GitHub authorization (the repository owner account will be visible on
GitHub, but all content, commits and metadata are AI-authored and contain no
personal information).  See [`docs/PUBLISH.md`](docs/PUBLISH.md) for the
publication script and the exact steps, including Zenodo (DOI) and arXiv
(endorsement required).

## License

MIT �?see [`LICENSE`](LICENSE).
