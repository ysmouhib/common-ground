# Critical Paradigm Evaluation: Lean 4 vs. Alternative Logics, Probabilistic Models, and Connection Hypergraphs

> **Research Question**: *What is the true potential power—and hard limitation—of Lean 4 (not only for proving deductions, but also for retrieving axioms, typing ontologies, or encoding richer logics) compared to non-classical argumentation logics, probabilistic graphical/soft-logic methods, intuitive connection graphs, or hybrid architectures?*

---

## 1. Executive Verdict

**Neither pure Lean 4 nor pure probabilistic/graph methods can optimally solve actor root-idea reconstruction alone; they fail on exact dual halves of the problem.**

1. **Where Lean 4 is Unmatched (and severely underutilized in `common-ground` v2)**:
   - In `common-ground` v2, [`lean.py`](../../engine/commonground/lean.py) treats Lean 4 merely as a flat, untyped first-order re-checker (`Entity : Type`), duplicating what Z3 + PySAT already decide in the Bernays–Schönfinkel fragment.
   - Lean 4's **Dependent Type Theory (CIC)** actually offers **four far deeper capabilities** for this research program:
     1. **Many-Sorted Ontology & Category-Error Prevention**: Dependent/inductive types (`Law`, `Actor`, `Value`, `Metric`) statically reject category mistakes (`Fair(glacierMelting)`) that untyped FOL silently accepts.
     2. **Shallow Embeddings of Non-Classical Logics**: Epistemic/doxastic modal logics ($K_a \varphi$, $B_a \varphi$, Common Ground $C_{\mathcal{A}} \varphi$ via Kripke accessibility relations), Bench-Capon value-priority orders, and temporal state transitions compile natively into Lean 4 `Prop` types with **zero external logic solver needed**!
     3. **Exact Axiomatic Dependency Extraction (`#print axioms`)**: Modeling candidate root ideas as explicit `axiom` declarations (or section hypotheses) lets Lean's kernel compute the exact minimal root footprint used by any proof term.
     4. **Abductive Bridge Discovery via Tactic-State Residual Goals**: Running white-box automation (`intros`, `simp_all`, `aesop`, `grind`) on an incomplete argument leaves explicit **unsolved subgoals** $\Gamma \vdash G$ whose canonical implicational closure $\forall \bar{x}, (\bigwedge \Gamma_{\text{rel}} \to G)$ directly synthesizes candidate missing warrants!

2. **Where Lean 4 Hits Fundamental Walls (Why Pure Lean 4 Fails on Real Discourse)**:
   - **Wall 1 — The Autoformalization & Paraphrase Cliff**: On `common-ground`'s own FOLIO benchmark (`README.md`), LLM $\to$ FOL $\to$ Solver scored **71.1%** vs. **79.9%** direct LLM reasoning (McNemar $p = 0.0039$). Translating ambiguous, metaphorical, elliptical human rhetoric into strict Lean 4 syntax introduces severe **semantic drift** and **symbol siloing** (`Fair(law)` vs. `Unjust(law)`).
   - **Wall 2 — Non-Deductive / Graded / Inductive Everyday Reasoning**: Most real-world arguments (Converse 1964; Toulmin 1958) are **defeasible, probabilistic, causal, or analogical** (*"Raising fuel prices by 12 cents hurts low-income commuters"* — true *ceteris paribus*, falsifiable by rebates!). Forcing defeasible claims into strict universal quantifiers $\forall x\,(P(x) \to Q(x))$ either manufactures spurious contradictions when an exception appears or forces ad-hoc predicate invention.
   - **Wall 3 — Combinatorial Abductive Optimization**: Lean 4's kernel is a **verifier**, not a combinatorial optimizer. Searching over $2^{|K|}$ candidate root subsets or continuous plausibility weights inside Lean elaboration is orders of magnitude slower ($\sim 10^2\text{--}10^3\times$) than Incremental SAT / Weighted MaxSAT (`RC2`) or convex PSL optimization!

3. **Optimal Architectural Judgment — The 3-Stratum Neuro-Symbolic Epistemic Architecture (SNEA)**:
   Combine **all three mathematical regimes** in a strict division of labor where each engine handles only what it is mathematically optimal for:
   - **Stratum 1 (Intuitive Semantic & Discourse Connection Hypergraph)**: Ordered SDRT parsing, actor/scope attribution, bipolar NLI similarity/opposition clustering (solving vocabulary siloing by proposing candidate ontological bridges for $B_{\text{ont}}$!).
   - **Stratum 2 (Graded Coherence & Combinatorial Abduction Engine)**:
     - **Probabilistic Soft Logic (PSL) / Epistemic Factor Graph** for continuous credence propagation, graded inductive strength, and non-explosive tension scoring;
     - **Belnap $\mathcal{FOUR}$ / ABA+** for defeasible exceptions and paraconsistent isolation of local actor contradictions;
     - **Weighted MaxSAT (`RC2`) + Two-Part Generative MDL** for millisecond global search over candidate root bases.
   - **Stratum 3 (Lean 4.35 Dependent/Modal Kernel)**: Certifies the deductive spine, multi-sorted ontological typing, epistemic/modal theorems, contrastive non-triviality checks, and `#print axioms` provenance on the winning reconstructed systems!

---

## 2. Comprehensive Multi-Paradigm Comparison Matrix

| Evaluation Dimension | Classical FOL + Z3 / MaxSAT (`v2` + `v3 RC2`) | Lean 4 (CIC Dependent Type Theory) | Structured Argumentation (ABA / ASPIC+ / VAF) | Paraconsistent Logic (Belnap $\mathcal{FOUR}$) | Probabilistic / Soft Logic (PSL & Bayesian Factor Graphs) | Intuitive Semantic Connection Hypergraphs |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Soundness of Deductive Validity** | High (Solver + finite model checker; decidable in EPR) | **Absolute** (Small LCF-style type kernel + `#print axioms`) | Exact relative to rule base | Exact bilattice consequence ($\models_4$) | Approximate / Soft ($\to \infty$ weight limit recovers hard logic) | None (heuristic NLI / cosine similarity) |
| **Countermodel Generation ($A \not\models \varphi$)** | **Native & Fast** (Z3 + PySAT explicit finite models) | Weak natively (requires `plausible` / `slim_check` or external SMT) | Extension non-membership (grounded/preferred) | Explicit 4-valued valuation $\{T,F,B,N\}$ | Continuous violation witness $I(\varphi) < I(\psi)$ | Not supported |
| **Abductive Root / Axiom Search Speed** | **Ultra-Fast** ($\sim 1\text{--}20\text{ ms}$ via `RC2` Weighted MaxSAT) | Slow if searched in Lean; strong for **single-link residual goal extraction** | Fast via ASP / Assumption-set abduction | Fast (polynomial in ground atoms) | **Fast & Scalable** (Convex QP / ADMM in PSL; message passing in FGs) | Fast (graph centrality / PageRank / community roots) |
| **Handling Defeasible / *Ceteris Paribus* Claims** | Poor (universal $\forall x$ breaks on 1 exception) | Possible via explicit exception predicates or embedded preference relations | **Native & Ideal** ($\mathcal{R}_s$ vs. $\mathcal{R}_d$, undercutting vs. rebutting) | Partial (tolerates exception as $\mathbf{B}$) | **Native & Ideal** (soft rule weights $w_r \in \mathbb{R}_+$ absorb exceptions smoothly) | High recall, low precision |
| **Resilience to Actor Self-Contradiction ($\kappa < 1$)** | Classical FOL explodes (requires MSS fallback) | Classical `Prop` explodes (`False.elim`) | **Native** (admissible conflict-free extensions) | **Native & Optimal** (localizes $\mathbf{B}$ without *ex falso quodlibet*) | **Native** (inconsistency raises local hinge-loss energy; zero explosion) | Naturally tolerant |
| **Normative Values vs. Factual Premises** | Undifferentiated predicates | **Strong** (Distinct types `Fact`, `Norm`, `Value` + priority orders) | **Native in VAF / ABA+** (Audience value rankings $\succ_a$) | Undifferentiated | Modeled as high-prior root latent nodes | Node type tags |
| **Epistemic Attitudes ($K_a, B_a$, Common Belief)** | Requires awkward explicit world-argument encoding | **Native** (Clean Kripke modal DSLs in ~25 lines of Lean 4!) | Meta-level agent argumentation | Epistemic bilattices | Subjective credence distributions $P_a(\cdot)$ | Attributed edges |
| **Vulnerability to Autoformalization Drift** | **High** (71.1% on FOLIO) | **Very High** (strict dependent types + symbol alignment) | Medium-High (requires rule/atom alignment) | Medium | **Low-Medium** (can ingest continuous NLI/entailment probabilities directly!) | **Lowest** (operates directly on natural language EDUs) |

---

## 3. Deep Dive: Five Concrete Ways to Use Lean 4 (Evaluated)

To judge Lean 4 rigorously rather than speculatively, we distinguish **five concrete mechanisms** by which Lean 4 can participate in actor root-idea analysis:

### Mechanism L1: Post-Hoc Flat FOL Proof Certification (Current `lean.py`)
- **How it works**: Translates one-sorted `fol.Formula` into `(Entity : Type) ... theorem t_0 ... := by grind` and checks `#print axioms`.
- **Judgment**: **High trust, low marginal analytical power.** It guarantees Z3 had no soundness bug on `unsat`, but cannot detect unstated assumptions, cannot represent countermodels (`sat`), and inherits all limitations of one-sorted FOL.

### Mechanism L2: Many-Sorted Typed Domain Ontologies (`proofs/CommonGround.lean` Generalized)
- **How it works**: Declares distinct Lean types (`Actor`, `Policy`, `Group`, `ClimateOutcome`, `MoralValue`) and typed predicates (`Burdens : Policy → Group → Prop`, `Promotes : Policy → MoralValue → Prop`) plus shared ontological bridge axioms $B_{\text{ont}}$ (`axiom unjust_not_fair : ∀ p : Policy, Unjust p → ¬ Fair p`).
- **Judgment**: **High value.** Immediately prevents nonsensical cross-sort unifications during abduction and makes hidden lexical bridges explicit and kernel-audited.

### Mechanism L3: Abductive Residual Subgoal Extraction ("Inverse Theorem Proving" in Lean 4)
- **How it works**: Suppose actor $a$ claims premises $h_1, \dots, h_k$ entail conclusion $G$, which fails to close under `grind`. Instead of merely returning `accepted = False`, Lean 4 elaborates partial intro/simplification tactics (or tests candidate implicational bridges `(Bridge : MissingHyp)`) and inspects:
  1. The **unsolved tactic goal state** $\Gamma' \vdash G'$ reported by Lean's elaborator diagnostic;
  2. The **minimal sufficient implicational bridge** $W = (\bigwedge_{i \in I^*} h_i \to G)$ (and its universal generalization over shared typed terms $c : \tau \leadsto \forall x : \tau, \dots$), verifying in Lean both **Sufficiency** ($h, W \vdash G$) and **Non-Triviality** ($W \not\vdash G$ via finite countermodel + Lean refusal of `theorem trivial : W → G`).
- **Judgment**: **High value for local enthymeme synthesis**, especially when paired with Z3/MaxSAT to filter redundant or inconsistent bridges across the whole corpus!

### Mechanism L4: Shallow Embedding of Epistemic, Doxastic & Value-Priority Logics in Lean 4
- **How it works**: Because Lean 4 implements full higher-order Dependent Type Theory, we can define Kripke epistemic frames (`World : Type`, `acc_bel : Actor → World → World → Prop`), knowledge/belief modalities (`Believes a φ w := ∀ w', acc_bel a w w' → φ w'`), **Stalnaker Mutual Acceptance / Common Ground**, and **Bench-Capon Value-Priority Defeat** directly in ~40 lines of pure Lean 4—with zero external modal prover!
- **Judgment**: **Transformative theoretical power** for certifying multi-actor epistemic theorems (e.g., proving that two actors who share a normative value axiom $V$ but hold opposite empirical beliefs $B_a(E)$ vs. $B_b(\neg E)$ necessarily arrive at conflicting policy stances $B_a(\text{Adopt})$ vs. $B_b(\neg\text{Adopt})$ while sharing $V$ in their axiomatic common ground!). *We demonstrate and kernel-verify this live in `proofs/v3/EpistemicAbduction.lean`!*

### Mechanism L5: End-to-End Direct NL $\to$ Arbitrary Lean 4 Code Generation by LLMs
- **How it works**: Asking an LLM to translate raw debate paragraphs directly into unconstrained Lean 4 files.
- **Judgment**: **Strongly NOT recommended as an unconstrained primary pipeline** (and rightly forbidden by `SECURITY.md` for untrusted inputs!).
  1. Security: Arbitrary Lean 4 executes arbitrary code during elaboration (`#eval`, macros).
  2. Smuggling: Without AST-level structural constraints, LLMs routinely smuggle conclusions into overly strong `axiom` signatures or vacuous hypotheses (`False → Goal`).
  3. Fragility: Syntax/type elaboration failure rates on open-domain rhetoric exceed 40–60% without multi-turn compiler repair, and compiler repair optimizes *type-checkability*, NOT *semantic faithfulness to the speaker*!

---

## 4. Why Probabilistic & Connection-Graph Methods Are Indispensable Co-Engines

Consider a typical real-world monologue or political article:
> *"Carbon taxes raise petrol prices by 12 cents. Commuters in rural areas have no public transit alternatives. So this law will hit low- and middle-income families hard—and that's deeply unfair."*

Look at the nature of each link:
1. *"Petrol rises 12 cents + rural commuters lack transit $\leadsto$ hits low/middle-income families hard"*: This is a **probabilistic / causal *ceteris paribus* inference**, NOT a mathematical deduction! What if the law rebates $2\times$ the tax per capita via health insurance (which Camp `yes` argues is why the law *is* fair and social!)?
   - In **strict FOL / Lean 4**, formalizing Camp `no` as $\forall l\,(\text{Tax}(l) \to \text{HitsLowIncome}(l))$ and Camp `yes` as $\forall l\,(\text{RebateLaw}(l) \to \neg\text{HitsLowIncome}(l))$ creates an immediate hard logical crash (`UNSAT`) if `law` is both a `Tax` and a `RebateLaw`—forcing one rule to be discarded completely!
   - In **ASPIC+ / ABA+** and **Probabilistic Soft Logic (PSL) / Epistemic Factor Graphs**:
     - Both rules are **defeasible / weighted causal influences** ($w_{\text{tax}} = 0.80$, $w_{\text{rebate}} = 0.75$)!
     - Camp `no` assigns high credence to the tax-burden channel and low credence to rebate efficacy ($P_{\text{no}}(\text{RebateOffsets}) \approx 0.1$), yielding $P_{\text{no}}(\text{HitsLowIncome}) \approx 0.85 \implies P_{\text{no}}(\text{Unfair}) \approx 0.85$.
     - Camp `yes` assigns high credence to the eco-rebate surplus ($P_{\text{yes}}(\text{RebateOffsets}) \approx 0.9$), undercutting the tax-burden channel and yielding $P_{\text{yes}}(\text{Fair}) \approx 0.85$!
     - **Both camps share the exact same normative factor**: $\text{HitsLowIncome}(l) \xrightarrow{w=0.95} \neg\text{Fair}(l)$!

This example crystallizes our architectural synthesis:

```mermaid
flowchart LR
    subgraph S1["Stratum 1: Semantic & Discourse Connection Hypergraph"]
        NL["Attributed Text<br/>(s_1, a_1) ... (s_N, a_N)"] --> EDU["Ordered EDUs + Scope Tree σ<br/>+ Epistemic Types τ"]
        EDU --> NLI["Bipolar Connection Graph<br/>NLI Entailment/Contradiction + Bridge Proposals B_ont"]
    end

    subgraph S2["Stratum 2: Soft Coherence, Paraconsistency & MaxSAT Abduction"]
        NLI --> PSL["PSL / Epistemic Factor Graph<br/>Graded Coherence, Inductive Lift & Latent MPE"]
        NLI --> BEL["Belnap FOUR + Ordered AGM<br/>Dynamic Revision vs. Localized Inconsistency"]
        NLI --> MAXSAT["Weighted MaxSAT (RC2) + Two-Part MDL<br/>Exact Generative Root-Axiom Basis R_a*"]
    end

    subgraph S3["Stratum 3: Typed Lean 4.35 & Countermodel Certification Kernel"]
        MAXSAT --> LEAN["Lean 4 Typed/Modal Kernel<br/>Deductive Proofs + #print axioms + Residual Bridges"]
        MAXSAT --> Z3MOD["Z3 / PySAT + model.py<br/>Explicit Finite Countermodels for Non-Entailments"]
    end

    PSL --> CG["4-Tier Common Ground & Divergence Report<br/>(Surface, Deductive, Latent Root Values/Facts, Pragmatic)"]
    BEL --> CG
    LEAN --> CG
    Z3MOD --> CG
```

### Summary Rule for Choosing the Right Formalism by Task
1. **Extracting broad links, clustering paraphrases, & detecting candidate lexical bridges across speakers** $\implies$ **Intuitive Bipolar Connection Hypergraph** (NLI + discourse relations).
2. **Evaluating everyday inductive/causal arguments, graded credences ("believings"), & global explanatory tension** $\implies$ **Probabilistic Soft Logic (PSL) / Bayesian Epistemic Factor Graphs**.
3. **Handling ordered belief updates, concessions, *reductio* scopes, & non-explosive local contradictions** $\implies$ **Ordered SDRT + AGM Base Revision + Belnap $\mathcal{FOUR}$ / ABA+**.
4. **Fast exact combinatorial discovery of minimal generative root-axiom bases** $\implies$ **Weighted MaxSAT (`RC2`) under Two-Part Generative MDL**.
5. **Certifying strict deductive spines, multi-sorted ontological consistency, epistemic/modal theorems, & audited axiom footprints** $\implies$ **Lean 4 Kernel + Solver-Free Finite Countermodels**.
