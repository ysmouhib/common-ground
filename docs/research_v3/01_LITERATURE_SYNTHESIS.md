# Literature Synthesis: Root-Idea Reconstruction, Discourse Coherence, Common Ground, and Hybrid Reasoning

> **Evidence & Citation Discipline**: Following the repository's verification standard (`AGENTS.md`, `docs/research/RESEARCH.md`), every work cited in this synthesis has been bibliographically verified (authors, title, venue, year, and DOI/arXiv identifier where applicable). No unverified citations are included.

---

## 1. Overview of Intersecting Research Communities

Reconstructing actors' foundational ("root") ideas from attributed text, verifying the internal coherence and deductive validity of ordered vs. unordered utterances, formalizing multi-level common ground, and choosing the optimal formal engine sits at the intersection of **six distinct research traditions** that rarely cross-cite one another:

1. **Abductive Reasoning, Inverse Axiom Discovery & Enthymeme Reconstruction** (KR, Logic, Argument Mining)
2. **Structured, Value-Based, Epistemic & Paraconsistent Argumentation Logics** (Non-Monotonic KR)
3. **Dynamic Discourse Semantics & Belief Revision** (Formal Pragmatics, Belief Change)
4. **Formal, Pragmatic & Political-Theoretic Common Ground** (Philosophy of Language, Legal/Social Theory)
5. **Probabilistic Argumentation, Epistemic Graphs, Soft Logic & MDL** (Statistical Relational AI, Information Theory)
6. **Interactive Theorem Proving & Autoformalization in Lean 4** (Type Theory, Neuro-Symbolic ATP/ITP)

---

## 2. Pillar I: Abductive Axiom Discovery, Reverse Mathematics & Enthymemes

### 2.1 From Theorems Back to Axioms: Reverse Mathematics, WSC, and ALP
- **Simpson, S. G. (2009). *Subsystems of Second Order Arithmetic* (2nd ed.). Cambridge University Press / ASL.**
  - *Core idea*: In **Reverse Mathematics** (initiated by Harvey Friedman), rather than proving theorems from axioms, one fixes a weak base theory $B$ ($\mathsf{RCA}_0$) and asks which minimal axiom system $A$ over $B$ suffices to prove theorem $T$—ideally establishing $B \vdash A \leftrightarrow T$.
  - *Implication for Common Ground*: Reveals why *base theory $B$* is indispensable. Without an explicit background theory $B_{\text{ont}}$ capturing shared linguistic and conceptual definitions, "retrieving axioms from a theorem" degenerates either into the theorem itself ($\{T\} \vdash T$) or disconnected predicates.
- **Lin, F. (2001). On strongest necessary and weakest sufficient conditions. *Artificial Intelligence*, 128(1–2), 143–159. `doi:10.1016/S0004-3702(01)00070-4`.**
  - **Doherty, P., Łukaszewicz, W., & Szałas, A. (2001). Computing strongest necessary and weakest sufficient conditions of first-order formulas. *Proc. IJCAI-01*, 145–153.**
  - **Doherty, P., & Szałas, A. (2024). Dual forgetting operators in the context of weakest sufficient and strongest necessary conditions. *Artificial Intelligence*, 326, 104036. `doi:10.1016/j.artint.2023.104036`.**
  - *Core idea*: Given background theory $T$, target $\varphi$, and restricted target vocabulary $P$, the **Weakest Sufficient Condition ($\text{WSC}$)** is the least logically committal formula over $P$ satisfying $T \models \psi \to \varphi$, dual to the **Strongest Necessary Condition ($\text{SNC}$)** ($T \models \varphi \to \psi$). In FOL, general WSC/SNC requires second-order quantifier elimination and is not always FOL-expressible, whereas over a finite candidate pool $K$ (via selector literals $s_k \to k$), WSC reduces exactly to the disjunction of minimal sufficient premise sets.
  - *Implication*: Distinguishes *weakest bridge synthesis* (for repairing a single missing deductive warrant $P \to C$) from *parsimonious generative root selection* (where universal laws are logically stronger than instances).
- **Kakas, A. C., Kowalski, R. A., & Toni, F. (1992). Abductive logic programming. *Journal of Logic and Computation*, 2(6), 719–770. `doi:10.1093/logcom/2.6.719`.**
  - **Eiter, T., & Gottlob, G. (1995). The complexity of logic-based abduction. *Journal of the ACM*, 42(1), 3–42. `doi:10.1145/200836.200838`.**
  - **Muggleton, S., & De Raedt, L. (1994). Inductive logic programming: Theory and methods. *Journal of Logic Programming*, 19–20, 629–679. `doi:10.1016/0743-1066(94)90035-3`.**
  - *Core idea*: ALP defines an abductive framework $\langle T, \mathcal{A}, \mathcal{IC} \rangle$ where observations $O$ are explained by abducibles $\Delta \subseteq \mathcal{A}$ such that $T \cup \Delta \models O$ and integrity constraints $\mathcal{IC}$ hold. When rules themselves ($\forall x(P(x) \to Q(x))$) are hypothesized from specific claims plus negative rejections ($R_{\text{soft}}$), the problem formally merges **ALP** with **Inductive Logic Programming (ILP)**.
- **Hobbs, J. R., Stickel, M. E., Appelt, D. E., & Martin, P. (1993). Interpretation as abduction. *Artificial Intelligence*, 63(1–2), 69–142. `doi:10.1016/0004-3702(93)90015-4`.**
  - **Charniak, E., & Shimony, S. E. (1994). Cost-based abduction and MAP explanation. *Artificial Intelligence*, 66(2), 345–374. `doi:10.1016/0004-3702(94)90030-2`.**
  - *Core idea*: Discourse comprehension seeks minimum-cost abductive proofs where shared assumptions factor across multiple goals ("more bang for the buck"), and Charniak & Shimony ground additive assumption costs as $-\log P(\cdot)$ in a DAG (MAP / Most Probable Explanation).
  - *Crucial Critique of v2*: In Hobbs et al. (1993), **surface observations cannot simply be declared cost-free axioms**; leaving an observation unproved incurs its full *assumability disutility* $c(o) > 0$, while back-chaining through a rule $P \to Q$ transfers a fraction $w < 1$ of that cost ($w \cdot c(Q) < c(Q)$)! Because `common-ground` v2 set $p(e) = 1 \implies u(e) = 0$ for all stated claims $e \in E^+$, v2 lost Hobbs's sub-unit propagation incentive and suffered **Abstention Collapse** on deductive chains (`AUDIT-3`).

### 2.2 Enthymeme Reconstruction + Formal Verification in Argument Mining
- **Hitchcock, D. (1985). Enthymematic arguments. *Informal Logic*, 7(2–3), 83–97. `doi:10.22329/il.v7i2.2707`.**
  - **Habernal, I., Wachsmuth, H., Gurevych, I., & Stein, B. (2018). The argument reasoning comprehension task: Identification and reconstruction of implicit warrants. *Proc. NAACL-HLT 2018*, 1930–1940. `doi:10.18653/v1/N18-1175`.**
  - **Li, H., Schlegel, V., Sun, Y., Batista-Navarro, R., & Nenadic, G. (2025). Large language models in argument mining: A survey. `arXiv:2506.16383`.**
- **David, V., & Hunter, A. (2025). A logic-based framework for decoding enthymemes in argument maps involving implicitness in premises and claims. *Proc. IJCAI-25*, 4445–4453. `doi:10.24963/ijcai.2025/495`.**
  - *Core idea*: Encodes global enthymeme decoding across an entire argument map as **MaxSAT optimization**, maximizing agreement between logically decoded arguments and mined support/attack edges.
- **Feng, X., & Hunter, A. (2026). Making implicit premises explicit in logical understanding of enthymemes. `arXiv:2603.06114v3`.**
  - *Core idea*: Uses LLM-proposed intermediate premises + AMR-to-propositional translation + embedding-based atom alignment + PySAT checking. Demonstrates why vocabulary siloing kills pure symbolic solvers, though thresholded atom merging compromises soundness unless separated into an explicit, auditable bridge theory $B_{\text{ont}}$.
- **Quan, X., Gubelmann, R., & Freitas, A. (2026). Autoformalizing argumentative material inferences (GUARD). `arXiv:2609.16991v1`.**
  - *Core idea*: Reconstructs strengthened contexts $G$ such that $G \cup \{T\} \models C$ verified in Isabelle/HOL, filtering trivial/leaky axioms via **contrastive unprovability checks** (premise relevance & conclusion selectivity).

---

## 3. Pillar II: Beyond Classical FOL — Structured, Value-Based & Paraconsistent Logics

- **Dung, P. M. (1995). On the acceptability of arguments and its fundamental role in nonmonotonic reasoning, logic programming and $n$-person games. *Artificial Intelligence*, 77(2), 321–357. `doi:10.1016/0004-3702(94)00041-X`.**
- **Bondarenko, A., Dung, P. M., Kowalski, R. A., & Toni, F. (1997). An abstract, argumentation-theoretic approach to default reasoning. *Artificial Intelligence*, 93(1–2), 63–101. `doi:10.1016/S0004-3702(97)00015-5`.**
  - *Core idea*: Introduces **Assumption-Based Argumentation (ABA)** $\langle \mathcal{L}, \mathcal{R}, \mathcal{A}, \overline{\cdot} \rangle$, where arguments are deductive trees rooted in *assumptions* $A \subseteq \mathcal{A}$ via rules $\mathcal{R}$, and attacks target the *contrary* $\overline{\alpha}$ of an assumption $\alpha \in \mathcal{A}$.
  - *Implication*: ABA is the exact structural bridge between deductive root-axiom systems and dialectical debate! Unlike flat FOL, ABA distinguishes **strict inference rules** from **defeasible assumptions** that hold unless their contrary is derived.
- **Modgil, S., & Prakken, H. (2013). A general account of argumentation with preferences (ASPIC+). *Artificial Intelligence*, 195, 361–397. `doi:10.1016/j.artint.2012.10.008` (Corrigendum: *AIJ* 263, 2018, 107–110).**
  - *Core idea*: Separates **strict rules** ($\to$) from **defeasible rules** ($\Rightarrow$), and **axiom premises** ($K_n$) from **ordinary premises** ($K_p$), resolving conflicts via preference orderings while satisfying Caminada–Amgoud rationality postulates (closure and consistency of accepted conclusions).
- **Bench-Capon, T. J. M. (2003). Persuasion in practical argument using value-based argumentation frameworks. *Journal of Logic and Computation*, 13(3), 429–448. `doi:10.1093/logcom/13.3.429`.**
  - *Core idea*: Extends Dung AFs so arguments promote abstract **values** $v \in V$, and audience-specific value orderings $\succ_a$ determine whether attacks succeed.
  - *Implication*: Directly models normative vs. factual fault lines: two actors can agree on every causal rule and empirical fact, share the *set* of values $V$, and diverge solely in priority ordering $v_1 \succ_a v_2$ vs. $v_2 \succ_b v_1$!
- **Belnap, N. D. (1977). A useful four-valued logic. In J. M. Dunn & G. Epstein (Eds.), *Modern Uses of Multiple-Valued Logic* (pp. 8–37). Reidel.**
  - **Arieli, O., & Avron, A. (1998). The value of the four values. *Artificial Intelligence*, 102(1), 97–141. `doi:10.1016/S0004-3702(98)00032-0`.**
  - *Core idea*: Evaluates propositions over the bilattice $\mathcal{FOUR} = \{\mathbf{T}, \mathbf{F}, \mathbf{B} \text{ (Both)}, \mathbf{N} \text{ (Neither)}\}$ ordered by truth ($\le_t$) and information ($\le_k$).
  - *Implication*: Real human actors frequently exhibit localized inconsistencies (Converse 1964). In classical FOL, $p \land \neg p \models q$ (*ex falso quodlibet*), causing `common-ground` v2 to declare `vacuous_camps` and halt common-ground extraction whenever $\kappa < 1$. Belnap's 4-valued logic isolates inconsistency ($\mathbf{B}$) to the affected atoms while preserving sound non-explosive common ground elsewhere!
- **MacCartney, B., & Manning, C. D. (2009). An extended model of natural logic. *Proc. IWCS-8*, 140–156.**
  - *Core idea*: Computes seven set-theoretic entailment relations (equivalence, forward/reverse entailment, negation, alternation, cover, independence) directly over natural language monotonicity projectivity without full variable-bound FOL translation.

---

## 4. Pillar III: Ordered Discourse Semantics & Dynamic Belief Revision

- **Alchourrón, C. E., Gärdenfors, P., & Makinson, D. (1985). On the logic of theory change: Partial meet contraction and revision functions. *Journal of Symbolic Logic*, 50(2), 510–530. `doi:10.2307/2274239`.**
  - **Nebel, B. (1991). Belief revision and default reasoning: Syntax-based approaches. *Proc. KR'91*, 417–428.**
  - *Core idea*: Rational belief states evolve via expansion ($+$), contraction ($\div$), and revision ($\ast$). Nebel's prioritized syntax-based base revision operates directly on finite axiom bases ordered by epistemic entrenchment or recency.
- **Asher, N., & Lascarides, A. (2003). *Logics of Conversation*. Cambridge University Press.**
  - *Core idea*: Introduces **Segmented Discourse Representation Theory (SDRT)**, modeling text and dialogue as an **ordered hierarchical graph** of Elementary Discourse Units (EDUs) linked by coordinating (*Narration, Contrast, Parallel*) and subordinating (*Explanation, Elaboration, Alternation, Consequence*) rhetorical relations, governed by the **Right Frontier Constraint**.
  - *Implication*: Proves mathematically why **sentence order matters**:
    1. *Correction / Revision* ($u_t$ corrects $u_{t'}$ with $t' < t$): updates the actor's endorsed base dynamically rather than creating a static MUS contradiction;
    2. *Modal / Suppositional Subordination*: hypotheses introduced inside a conditional or *reductio* block open a subordinate SDRS box that cannot be exported flatly into top-level endorsements $E_a$;
    3. *Inferential Polarity*: *Explanation* ($u_2$ explains $u_1$: backward chaining $u_2 \vdash u_1$) vs. *Result/Consequence* ($u_1$ therefore $u_2$: forward chaining $u_1 \vdash u_2$).

---

## 5. Pillar IV: Formal, Pragmatic & Political-Theoretic Common Ground

- **Stalnaker, R. (2002). Common ground. *Linguistics and Philosophy*, 25(5–6), 701–721. `doi:10.1023/A:1020867916902`.**
  - *Core idea*: Common ground is the shared context set of propositions mutually *accepted* for the purposes of conversation ($\text{Accept}_a \varphi \land \text{Accept}_b \varphi \land \dots$), dynamically expanded both by explicit assertion and by **presupposition accommodation** (when speaker $a$ presupposes $\psi$ at turn $t$ and interlocutor $b$ does not challenge $\psi$).
- **Sunstein, C. R. (1995). Incompletely theorized agreements. *Harvard Law Review*, 108(7), 1733–1772. `doi:10.2307/1341816`.**
  - *Core idea*: Pluralistic actors frequently reach robust agreement on concrete outcomes or mid-level rules (*Tier 1 Common Ground*) while holding incompatible or orthogonal high-level foundational theories (*divergent Tier 3 Root Axioms*)—the dual of actors sharing deep root values (*Tier 3 Common Ground*) while clashing on concrete policy (*Tier 1 Clash*) due to conflicting empirical beliefs!
- **Craig, W. (1957). Three uses of the Herbrand-Gentzen theorem in relating model theory and proof theory. *Journal of Symbolic Logic*, 22(3), 269–285. `doi:10.2307/2963594`.**
  - *Core idea*: If $\alpha \models \beta$, there exists an interpolant $\theta$ in the shared non-logical vocabulary $\mathcal{L}(\alpha) \cap \mathcal{L}(\beta)$ such that $\alpha \models \theta$ and $\theta \models \beta$. Applied to $R_a \lor R_b \models \theta$, interpolants isolate cross-actor deductive common ground strictly within shared concepts!

---

## 6. Pillar V: Probabilistic Argumentation, Epistemic Graphs, PSL & Two-Part MDL

- **Hunter, A., Polberg, S., & Thimm, M. (2020). Epistemic graphs for representing and reasoning with positive and negative influences of arguments. *Artificial Intelligence*, 281, 103236 (`arXiv:1802.07489`). `doi:10.1016/j.artint.2020.103236`.**
  - *Core idea*: Generalizes bipolar argumentation by assigning probability distributions $P: 2^{\text{Args}} \to [0, 1]$ constrained by epistemic support/attack inequalities (e.g., coherent credence propagation without requiring deductive certainty).
- **Richardson, M., & Domingos, P. (2006). Markov logic networks. *Machine Learning*, 62(1–2), 107–136. `doi:10.1007/s10994-006-5833-1`.**
- **Bach, S. H., Broecheler, M., Huang, B., & Getoor, L. (2017). Hinge-loss Markov random fields and probabilistic soft logic. *Journal of Machine Learning Research*, 18(109), 1–67 (`arXiv:1505.04406`).**
  - *Core idea*: Relaxes boolean truth values to continuous truth/credence degrees $I(p) \in [0, 1]$ using Łukasiewicz t-norm/t-conorm semantics ($p \tilde{\land} q = \max(0, p + q - 1)$, $p \tilde{\to} q = \min(1, 1 - p + q)$). Distance-to-satisfaction $d_r(I) = \max(0, I(\text{body}) - I(\text{head}))$ yields a **convex Hinge-Loss MRF** whose MAP state can be found globally and fast in polynomial time!
  - *Implication*: PSL turns continuous coherence checking, graded plausibility priors, defeasible rules, and soft contradictions into a single convex optimization problem—where classical logic is recovered as the $w \to \infty$ hard-constraint limit!
- **Thagard, P. (1989). Explanatory coherence. *Behavioral and Brain Sciences*, 12(3), 435–467. `doi:10.1017/S0140525X00057046`.**
- **Rissanen, J. (1978). Modeling by shortest data description. *Automatica*, 14(5), 465–471. `doi:10.1016/0005-1098(78)90005-5`.**
  - **Grünwald, P. (2004). A tutorial introduction to the minimum description length principle. `arXiv:math/0406077`.**
  - *Core idea*: True **Two-Part MDL** minimizes $L(H) + L(D \mid H)$, trading hypothesis complexity $L(H)$ against *residual data description length given the hypothesis* $L(D \mid H)$—the exact missing term needed to repair v2's one-part cost function!

---

## 7. Pillar VI: Lean 4 Theorem Proving & Autoformalization

- **de Moura, L., & Ullrich, S. (2021). The Lean 4 theorem prover and programming language. *Proc. CADE-28*, LNCS 12699, 625–635. `doi:10.1007/978-3-030-79876-5_37`.**
  - *Core idea*: Dependent Type Theory (Calculus of Inductive Constructions with Quotient types) + hygienic metaprogramming + small trusted kernel + `#print axioms` dependency auditing.
- **Limperg, J., & From, A. H. (2023). Aesop: White-box best-first proof search for Lean. *Proc. CPP 2023*, 253–266. `doi:10.1145/3573105.3575671`.**
  - Together with Lean 4's built-in `grind` congruence/SMT-style tactic (used in `lean.py`), `Duper` (superposition ATP in Lean 4), `Lean-auto` (higher-order ATP bridge), and recent compiler-in-the-loop autoformalization frameworks (*Herald*, *FormL4*, Process-Supervised Verification), Lean 4 supports not merely flat one-sorted FOL checking, but **shallow embeddings of multi-sorted ontologies, Kripke modal/epistemic logics, preference-ordered rules, and tactic-state residual subgoal inspection for missing-premise discovery**—subject to the empirical **autoformalization semantic-faithfulness bottleneck** (Han et al. 2024 FOLIO; Biesterbos et al. 2026 belief bias).
