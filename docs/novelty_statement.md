# Novelty statement and prior-art check

**Date of literature check:** 2026-11-28. **Status of this note:** AI-assisted
first research attempt, not peer reviewed. **No priority claim is made.**

## What we claim

1. A *local-probe protocol*: a single probe site weakly coupled to one site of an
   SSH chain, quenched together with the chain from a symmetry-breaking product
   state, and monitored through its single-site `U(1)` entanglement asymmetry.
2. A controlled numerical observation: the topological-edge probe periodically
   restores the symmetry completely (`ΔS_min ≈ 0`, ~30% of late times), while
   trivial-edge and bulk probes do not (`ΔS_min ≳ 0.6`). The bulk probe is
   phase-independent, which isolates the effect to the edge.
3. Robustness: the effect is independent of `L = 20, 40, 80` and persists for
   `J_s = 0.05 … 0.5`; the dominant oscillation frequency matches the zero-mode
   hybridization prediction `ω ≈ 2√w₀ J_s` at the 1–2% level for weak coupling.
4. An interpretation in terms of the *local spectral function*: the probe is a
   local spectrometer of low-energy spectral weight.

## What we do **not** claim

- No new topological invariant or bulk-boundary correspondence is proposed.
- The effect is **not** an independent measurement of a bulk topological
  invariant: in the SSH model the edge zero mode is tied to the weak boundary
  termination, so topology and the local boundary bond are intertwined. The
  paper states this explicitly.
- The model is noninteracting; interaction and disorder effects are not studied.
- No claim that this is the first work on entanglement asymmetry, on SSH edge
  modes, or on local quench probes in general.

## Prior art that a reader should cite

1. **Entanglement asymmetry** introduced as a probe of symmetry breaking:
   M. Ares, S. Murciano, P. Calabrese, *Nat. Commun.* **14**, 2036 (2023),
   [doi:10.1038/s41467-023-37747-8](https://doi.org/10.1038/s41467-023-37747-8).
2. **Symmetry restoration and quantum Mpemba effect in many-body localization**
   (interacting Aubry–André model; entanglement asymmetry of a spatial subsystem):
   S. Liu, H.-K. Zhang, S. Yin, S.-X. Zhang, H. Yao,
   *Sci. Bull.* **70**, 3991 (2025),
   [arXiv:2408.07750](https://arxiv.org/abs/2408.07750). This is the closest
   prior work in spirit; it studies the asymmetry dynamics of a region of a
   disordered/quasiperiodic *interacting* chain, not an external local probe of
   a topological edge mode. It also reports that the asymmetry is frozen in the
   noninteracting Anderson-localized phase.
3. **Entanglement asymmetry for space-inversion symmetry on the honeycomb
   lattice** (free fermions, Dirac points, quench dynamics):
   R. Hara, S. Endo, S. Yamashika, *Phys. Rev. B* **113**, 144313 (2026),
   [arXiv:2511.14114](https://arxiv.org/abs/2511.14114).
4. **SSH model and edge modes:**
   W. P. Su, J. R. Schrieffer, A. J. Heeger, *Phys. Rev. Lett.* **42**, 1698
   (1979); J. K. Asbóth, L. Oroszlány, A. Pályi,
   [arXiv:1509.02295](https://arxiv.org/abs/1509.02295).

The broader entanglement-asymmetry literature is very active (chaotic systems,
non-Abelian symmetries, Floquet systems, holography), and searches are not
exhaustive. If a reader knows a paper that already does this precise
probe/edge-mode comparison, opening an issue in this repository would be
appreciated.

## Honest assessment of the contribution size

This is a small, controlled numerical study. Its value is mainly:

- a clean and intuitive demonstration that local entanglement asymmetry can
  detect the presence of an edge zero mode through a coherent probe–mode
  oscillation, with a quantitative frequency check;
- a fully reproducible, independently validated free-fermion implementation;
- a bridge between two active topics (entanglement asymmetry and topological
  edge modes) at the level of a first research attempt.

It is not expected to pass a high-impact journal review on novelty grounds. A
GitHub release plus a Zenodo DOI (and possibly an arXiv posting,
endorsement permitting) is the realistic publication path; see
[`PUBLISH.md`](PUBLISH.md).
