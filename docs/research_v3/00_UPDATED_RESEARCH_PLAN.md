# Common Ground v3 — Updated Research & Engineering Plan (Post-v2 Audit)

See full synchronized research progression in `docs/research_v3/`:
- `00_UPDATED_RESEARCH_PLAN.md` (this blueprint)
- `01_LITERATURE_SYNTHESIS.md` (verified multi-disciplinary literature review)
- `02_FORMAL_THEORY_V3.md` (mathematical framework: generative MDL abduction, ordered vs. unordered coherence, 4-tier common ground)
- `03_PARADIGM_EVALUATION_AND_LEAN4.md` (critical evaluation of Lean 4 vs. ABA/ASPIC+, paraconsistent logic, probabilistic factor graphs / PSL, and hybrid connection hypergraphs)
- `04_EMPIRICAL_EXPERIMENTS_AND_RESULTS.md` (reproducible experiments on CO2-2021 and diagnostic multi-actor benchmarks)

---

## Summary of Six v2 Bottlenecks Diagnosed & Targeted by v3

1. **Abstention Collapse on Deductive Chains (`AUDIT-3`)**: In v2, `cost(A) = Σ(1 - p(a)) + λ|A|` assigns `p(e) = 1` to all stated claims regardless of whether they are root premises or derived conclusions. Consequently, reconstructing any deductive chain `{P, P → Q}` costs `2λ + (1 - p) > 2λ = cost({P, Q})` for all `λ > 0` and `p < 1`, causing v2 to abstain on both camps of `examples/co2-2021/`. **v3 Fix**: Two-Part Generative MDL (`L(R) + L(G | R) + L(E | R, G)`) distinguishing ungrounded derived claims from elementary root axioms.
2. **Cross-Camp Vocabulary Siloing (`results/co2-exhaustive/crosscamp.md`)**: Without an ontological bridge theory `B_ont` (e.g., `∀x (Unjust(x) → ¬Fair(x))`) and normative/empirical decomposition, `Fair(law)` (`yes`) and `Unjust(law)` (`no`) are independent symbols, yielding 0 conflicts, 0 common ground, and 42 tied pairs. **v3 Fix**: Explicit background bridge theory `B_ont` + 4-Tier Common Ground (Surface Explicit, Deductive Intersection, Latent Shared Root Axioms, Pragmatic/Structural Topology).
3. **Dropped Discourse Deduction Links**: `extract.py` extracts `supports`/`attacks` edges, which `abduce.py` ignores. **v3 Fix**: Link-level deduction verifier classifying every claimed inference as Valid, Enthymematic (with minimal abductive bridge synthesis), Defeasibly Cogent, Circular, or Fallacious/Inconsistent.
4. **Static Unordered Set Collapse**: `Record` discards utterance order and scope. **v3 Fix**: Formalizing and implementing Ordered Dynamic Coherence (temporal AGM/lexicographic base revision, SDRT suppositional/reductio scope, constructive forward derivation order) alongside Unordered Static Coherence.
5. **Exponential `2^|K|` Z3 Re-Solving (`AUDIT-4`)**: 15–20 minutes for 16 pool items. **v3 Fix**: Exact Weighted MaxSAT (`pysat.examples.rc2.RC2`) over minimal justification hypergraphs and MUSes (milliseconds).
6. **Single-Paradigm Flat FOL Limitation**: `lean.py` only re-checks flat one-sorted FOL (`Entity : Type`), while strict FOL autoformalization trails direct LLM reasoning on FOLIO (`71.1%` vs `79.9%`). **v3 Fix**: Live evaluation and prototyping across (a) Lean 4 Dependent/Modal/Typed Epistemic DSLs + `#print axioms` root tracking, (b) Structured Argumentation (ABA / ASPIC+) & Belnap 4-Valued Paraconsistent Logic, (c) Probabilistic Soft Logic (PSL) / Epistemic Factor Graphs, and (d) Stratified Neuro-Symbolic Epistemic Hypergraphs.
