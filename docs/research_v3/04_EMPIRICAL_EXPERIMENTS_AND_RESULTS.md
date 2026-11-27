# Empirical Experiments & Validation Record (`commonground.v3`)

All numbers below were produced live (`Python 3.12.10`, `z3-solver`, `python-sat`, pure-Python `math` with zero `numpy` dependency, and `Lean 4.35.0`) without modifying any frozen `v1`/`v2` module.

## Reproduce Commands

From `engine/` (with `LEAN_BIN` pointing to Lean `4.35.0`, or auto-detected under `~/.elan/toolchains/leanprover--lean4---v4.35.0`):

```bash
"$LEAN_BIN" ../proofs/v3/EpistemicAbduction.lean
python -m pytest tests/test_v3_properties.py tests/test_v3_research.py tests/test_v3_lab_api.py -v
python ../experimental-lab/validate_benchmarks.py --lean
python -m commonground.v3.benchmarks > ../results/v3-benchmarks/summary.json
python -m commonground.v3.benchmarks --ablation --out ../results/v3-benchmarks/ablation_suite.json
```

---

## Summary of Recorded Experimental Findings

### Experiment 1: Resolving `AUDIT-3` (Abstention Collapse), `AUDIT-4` (Runtime), and `BACKLOG.md` (Size Gaming) on Swiss CO2-2021

- **Idempotence Normal-Form Closure**: `(E1 ∧ E2 ∧ E3 ∧ E4) ∨ (E1 ∧ E2 ∧ E3 ∧ E4)` evaluates to `elementary_size = 4` (closing the v2 `size = 1` loophole).
- **Swiss CO2 Golden Dataset (`examples/co2-2021/golden.json`)**:

| Camp & Objective Mode | Best Cost | Abstained to $A_0$? | Derived Share $\delta(A)$ | Runtime (incl. Lean 4.35) | Selected Root Axiom IDs | Verification Badge |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `yes` — `v2_flat` ($\lambda=0.30$) | `3.0000` | **Yes** (`true`) | `0.0%` (`0/7`) | `7.99 s` *(vs. ~15 min in v2 DFS)* | Stated $E^+$ verbatim | `SOLVER-CHECKED` |
| `yes` — **`v3` Two-Part MDL** ($\lambda=0.30, \mu=0.35$) | `4.0000` | **No** (`false`) | **`71.4%` (`5/7`)** | `9.54 s` | `yes-1, yes-2, YA3, YA4, YAF, YA5, YA6, YA7` | **`SUFFICIENT (kernel-checked)`** |
| `no` — `v2_flat` ($\lambda=0.30$) | `2.7000` | **Yes** (`true`) | `0.0%` (`0/6`) | `3.81 s` | Stated $E^+$ verbatim | `SOLVER-CHECKED` |
| `no` — **`v3` Two-Part MDL** ($\lambda=0.30, \mu=0.35$) | `3.0500` | **No** (`false`) | **`83.3%` (`5/6`)** | `5.48 s` | `no-4, NA1, NA2, NA4, NA5, NA6` | **`SUFFICIENT (kernel-checked)`** |

### Experiment 2: Five-Way Deduction Link Verification & Abductive Bridge Synthesis

| Claimed Deduction Link | Verdict | Evidence / Diagnostic Output |
| :--- | :--- | :--- |
| `u1 (TinyShare) ⊢ u2 (NoEffect)` | **`enthymematic`** | Finite countermodel (size 2) + synthesized non-trivial bridge `TinyShareOfEmissions(switzerland) → NoEffectOnClimate(law)` |
| `u3 (∀x CarbonTax→PriceRise), u4 (PriceRise) ⊢ u5 (CarbonTax)` | **`fallacious`** | Caught `quantified_affirming_the_consequent` + finite countermodel (size 1) + Hitchcock universalized repair |
| `u6 (∀x AlpineVulnerable→MustAct), u7 ⊢ u8` | **`valid`** | **`KERNEL-CHECKED`** by Lean 4.35.0 |
| `c1 ⊢ c2` and `c2 ⊢ c1` | **`circular`** | Cycle trace `["c1", "c2", "c1"]` |

### Experiment 3: Ordered vs. Unordered Discourse Coherence & Belnap $\mathcal{FOUR}$

| Scenario | Unordered $\kappa_{\text{unord}}$ | Ordered $\kappa_{\text{ord}}$ | Key Structural Separation |
| :--- | :---: | :---: | :--- |
| **Reductio ad Absurdum** (`philosopher`) | `0.7500` *(2 MUSes)* | **`1.0000`** *(0 MUSes)* | Subordinate `REDUCTIO` scope discharges `¬ZeroImpact(switzerland)` cleanly instead of polluting root endorsements |
| **Explicit AGM Belief Revision** (`panelist`) | `0.6667` *(1 MUS)* | **`1.0000`** *(0 MUSes)* | `REVISE` link contracts prior `BELIEF` (`b1`) and retains updated `EMPIRICAL` claim (`b3`) |
| **Converse Voter Paradox** (`voter`) | `0.7500` *(1 MUS)* | `0.7500` *(silent conflict)* | Belnap $\mathcal{FOUR}$ isolates `"B"` (Both) to `{CutTaxes, ExpandSubsidies, BalancedBudget}` while preserving `"T"` on `ProtectGlaciers` |

### Experiment 4: 4-Tier Multi-Actor Common Ground & Divergence Topology

1. **Swiss CO2 Debate with Ontological Bridge $\forall x\,(\text{Unjust}(x) \to \neg\text{Fair}(x))$**:
   - **Tier 1 (Surface)**: Shared claim `RaisesFuelPrice(law)`; explicit clashes `Fair(law)` vs. `Unjust(law)` and `Worthy(law)` vs. `¬Worthy(law)` *(resolving v2's false compatibility in `crosscamp.md`)*.
   - **Tier 2 (Deductive Intersection)**: Both root systems entail `RaisesFuelPrice(law)` and `∀l (Worthy(l) → Fair(l))`.
   - **Tier 3 (Latent Root Axioms)**: Joint multi-actor MaxSAT abduction recovers **`∀l (Worthy(l) → Fair(l))`** (`value`) as a **shared normative root axiom** of both camps.
   - **Tier 4 (Regime)**: Classified as **`III_EMPIRICAL_DISPUTE_UNDER_SHARED_VALUES`**.
2. **Clean-Grid Benchmark**: `eco_progressive` and `energy_nationalist` agree on Tier 1 `Adopt(cleanGridAct)` with zero shared Tier 3 value roots $\implies$ classified as **`II_OVERLAPPING_INCOMPLETELY_THEORIZED_AGREEMENT`** (Sunstein 1995).

### Experiment 5: Probabilistic Soft Logic (PSL) Factor Graph & Structured ABA

- **PSL Convex MAP Inference**: Given `no` camp's surface stance (`SupportLaw=0.0, FairLaw=0.05, NetHitsLowIncome=0.95`), PSL infers latent root posteriors `EcoRebateActive = 0.0846` alongside `NormFairnessRequired = 0.9000` (continuous coherence `0.9815`), smoothly handling *ceteris paribus* causal tensions without logical explosion.
- **ABA Grounded Extension**: `rebate_works` derives `EcoRebateOffsets`, defeating assumption `no_rebate_offset` and defending `default_fair` $\implies$ grounded conclusions `["EcoRebateOffsets", "Fair", "RaisesFuelPrice", "default_fair", "rebate_works"]`.

### Experiment 6: Lean 4.35.0 Epistemic & Modal Kernel Proofs (`proofs/v3/EpistemicAbduction.lean`)

Compiled cleanly (`exit_code = 0`) with `#print axioms` confirming **zero axiom dependencies** (pure constructive CIC kernel proofs) for all **eight** theorems:
- `CommonGroundV3.believes_mp`
- `CommonGroundV3.consistent_not_both`
- `CommonGroundV3.co2_shared_value_empirical_clash`
- `CommonGroundV3.overlapping_consensus_from_disjoint_roots`
- `CommonGroundV3.hitchcock_bridge_sufficient`
- `CommonGroundV3.belnap_four_non_explosion` *(4-valued paraconsistent non-explosion)*
- `CommonGroundV3.ordered_revision_restores_consistency` *(AGM prioritized belief contraction)*
- `CommonGroundV3.implication_conjunction_distribute_iff` *(soundness of anti-packing normal form)*

In addition, `engine/tests/test_v3_properties.py` verifies **6 property-based (`Hypothesis`) and adversarial invariants** (50 random formula examples proving idempotence and biconditional equivalence $\vDash f \leftrightarrow \bigwedge \text{elementary\_clauses}(f)$, closure of `Trigger → (E1 ∧ ... ∧ E4)` and `Gate ∨ (C1 ∧ C2 ∧ C3)` size gaming, multi-step reductio single-discharge, 7-pattern quantifier/syllogistic fallacy detection, contrapositive regime equivalence, and exact goal-directed Horn ABA equivalence at $n=25$ assumptions).

---

### Experiment 7: 11-Scenario Multi-Paradigm & Ontological-Bridge Ablation Study (`results/v3-benchmarks/ablation_suite.json`)

Executed across all **11 benchmark scenarios** (6 curated scientific presets + 5 open-source community benchmarks, covering 21 actors and 17 consistent actors with candidate pools):

#### 7.1 Abduction Objective Ablation (`v2_flat` vs. `v3` Two-Part Generative MDL)

| Objective Mode | Abstention Rate (`abstained_to_stated`) | Mean Derived Share $\bar{\delta}$ | Lean 4.35.0 Kernel Certification |
| :--- | :---: | :---: | :---: |
| `v2_flat` (One-part flat parsimony) | **`17 / 17` (`100.0%`)** | `5.62%` *(zero unstated roots)* | `0 / 17` unstated systems |
| **`v3` Two-Part MDL (`linear`)** | **`0 / 17` (`0.0%`)** | **`49.76%` ($8.85\times$ lift)** | **`16 / 17` (`94.1%` kernel-checked)** |
| **`v3` Two-Part MDL (`log`)** | **`0 / 17` (`0.0%`)** | **`49.76%` (`100%` invariant)** | Matches `linear` across all 17 actors |

*Note on the single `SOLVER-CHECKED` (non-`grind`) case*: On `sophist` in `quantifier_and_syllogism_clinic`, Z3 proves the pure alternating-quantifier entailment $\exists y\,\forall x\,\text{Trusts}(x,y) \vdash \forall x\,\exists y\,\text{Trusts}(x,y)$, whereas Lean's automated `grind` tactic without explicit Skolem witness instantiation leaves that goal solver-checked—empirically illustrating the boundary between SMT quantifier instantiation and automated `grind` proof search.

#### 7.2 Ontological Bridge ($B_{\text{ont}}$) Ablation (Quantifying Vocabulary Siloing)

| Multi-Actor Debate | With $B_{\text{ont}}$: Clashes / Shared Value Roots / Regime | Without $B_{\text{ont}}$ ($B_{\text{ont}}=\emptyset$): Clashes / Shared Value Roots / Regime |
| :--- | :--- | :--- |
| `preset:swiss-co2-2021` | `2` clashes · `1` shared value root · **`Regime III`** | `1` clash · `0` shared value roots · **`Regime IV` (false value clash!)** |
| `community:example_nuclear_vs_solar` | `2` clashes · `1` shared value root · **`Regime III`** | `1` clash · `0` shared value roots · **`Regime IV` (false value clash!)** |
| `community:open_weights_ai_governance_3actor` | `4` clashes · `1` shared value root · **`Regime III`** | `2` clashes · `0` shared value roots · **`Regime IV` (false value clash!)** |
| `preset:swiss-co2-full-golden` | `1` clash (`Fair` vs. `Unjust`) | `0` clashes *(100% false compatibility)* |

Removing explicit ontological bridges eliminates **50%–100% of surface polarity clashes** and **100% of shared normative value roots** across contested policy debates, collapsing `Regime III` into spurious `Regime IV`.
