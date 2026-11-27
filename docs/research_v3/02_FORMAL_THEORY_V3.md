# Formal Mathematical & Logical Framework (Common Ground v3)

> **Scope of this Document**: This monograph establishes the mathematical foundations for **Actor-Attributed Epistemic Reconstruction, Ordered vs. Unordered Discourse Coherence, Abductive Root-Idea Discovery, and Multi-Tier Common Ground**, resolving the six theoretical and algorithmic bottlenecks diagnosed in `common-ground` v2.

---

## 1. Actor-Attributed Epistemic Discourse Representation

Let $\mathcal{L}_{\Sigma}$ be a many-sorted (or typed) logical language over signature $\Sigma = (\mathcal{S}, \mathcal{C}, \mathcal{F}, \mathcal{P})$ with sorts $\mathcal{S}$, constants $\mathcal{C}$, functions $\mathcal{F}$, and predicates $\mathcal{P}$.

### Definition 1.1 (Actor-Attributed Epistemic Discourse)
An **Actor-Attributed Epistemic Discourse** is an 8-tuple:
$$\mathcal{D} = \langle \mathcal{A}, \mathcal{U}, \prec, \alpha, \tau, \sigma, \mathcal{E}_{\text{disc}}, B_{\text{ont}} \rangle$$
where:
1. $\mathcal{A} = \{a_1, \dots, a_m\}$ ($m \ge 1$) is a finite non-empty set of **actors** (monologue when $m=1$; dialogue/debate/multi-article exchange when $m \ge 2$).
2. $\mathcal{U} = \{u_1, \dots, u_N\}$ is a finite set of **Elementary Discourse Units (EDUs)**, each anchored to a verbatim span $(d_i, [\text{start}_i, \text{end}_i))$ in source text.
3. $\prec$ is a strict partial (or total temporal) order on $\mathcal{U}$ representing **discourse progression** ($u_i \prec u_j$ means $u_i$ precedes $u_j$ in the text or turn sequence). The **unordered projection** $\mathcal{D}^{\flat}$ forgets $\prec$ (setting $\prec = \emptyset$).
4. $\alpha : \mathcal{U} \to \mathcal{A}$ is the **attribution map** assigning each EDU $u$ to the actor $\alpha(u)$ uttering it, plus an **attitude polarity** $\pi(u) \in \{\mathsf{endorse}, \mathsf{reject\_firm}, \mathsf{reject\_soft}, \mathsf{suppose}, \mathsf{query}, \mathsf{report}\}$.
5. $\tau : \mathcal{U} \to \{\mathsf{Emp}, \mathsf{Bel}, \mathsf{Val}, \mathsf{Def}, \mathsf{Rule}\}$ classifies each EDU's **epistemic type**:
   - $\mathsf{Emp}$: empirical/factual claim ("knowledges", e.g., *"Switzerland emits 0.1% of global CO2"*);
   - $\mathsf{Bel}$: uncertain/predictive credence ("believings", e.g., *"Future green jobs will offset transition losses"*);
   - $\mathsf{Val}$: normative/axiological judgment (e.g., *"A law that burdens low-income households is unjust"*);
   - $\mathsf{Def}$: analytical/terminological stipulation;
   - $\mathsf{Rule}$: general inferential principle or causal law.
6. $\sigma : \mathcal{U} \to \mathcal{S}_{\text{scope}}$ assigns each EDU to a node in a rooted **SDRT Scope Tree** $(\mathcal{S}_{\text{scope}}, s_{\text{root}}, \triangleleft)$, where $s_{\text{root}}$ is the actor's assertive root context and child scopes $s' \triangleright s$ isolate **suppositional**, **counterfactual**, **quoted-opponent**, or **reductio ad absurdum** contexts.
7. $\mathcal{E}_{\text{disc}} \subseteq 2^{\mathcal{U}} \times \mathcal{U} \times \{\mathsf{deduce}, \mathsf{support\_defeasible}, \mathsf{attack\_rebut}, \mathsf{attack\_undercut}, \mathsf{revise}\}$ is a set of **directed discourse hyperedges**:
   - $(\Gamma, u, \mathsf{deduce})$ represents actor $\alpha(u)$'s explicit claim that premises $\Gamma = \{u_{i_1}, \dots, u_{i_k}\}$ deductively entail $u$ (*"Because $\Gamma$, therefore $u$"*).
   - $(\{u'\}, u, \mathsf{revise})$ with $u' \prec u$ and $\alpha(u') = \alpha(u)$ represents explicit self-correction or concession.
8. $B_{\text{ont}} \subset \mathcal{L}_{\Sigma}$ is a finite, consistent, actor-neutral **Ontological & Lexical Bridge Theory** (e.g., antonymy $\forall x\,(\text{Unjust}(x) \to \neg\text{Fair}(x))$, taxonomic subsumption, mutually exclusive categories) audited independently of any actor's controversial claims.

---

## 2. Abductive Root-Idea Discovery & Resolution of the v2 Abstention Collapse

### 2.1 Formal Diagnosis: Why `common-ground` v2 Abstained on Deductive Chains

In `common-ground` v2 (`THEORY.md` §2), given an actor's stated endorsed set $E^+$ and candidate pool $K \supseteq E^+$, an axiom system $A \subseteq K$ minimizes:
$$\text{cost}_{\text{v2}}(A) = \sum_{a \in A} (1 - p(a)) + \lambda |A|, \qquad \text{with } p(e) = 1 \;\forall e \in E^+.$$

#### Proposition 2.1 (Chain-Abstention Impossibility Theorem for One-Part Linear Cost)
*Suppose an actor explicitly states a deductive chain of $m \ge 2$ logically independent atomic/ground claims $e_1, e_2, \dots, e_m \in E^+$ in a monologue (intending $e_1 \vdash e_2 \vdash \dots \vdash e_m$), and the candidate pool $K$ contains the true unstated universal bridge warrants $w_i = \forall x\,(P_i(x) \to P_{i+1}(x))$ ($i = 1, \dots, m-1$) with plausibilities $p(w_i) \in [0, 1)$, such that $A_{\text{chain}} = \{e_1, w_1, \dots, w_{m-1}\}$ entails $\{e_1, \dots, e_m\}$. Then for **every** $\lambda > 0$ and **every** choice of plausibilities $p(w_i) < 1$:*
$$\text{cost}_{\text{v2}}(A_{\text{chain}}) > \text{cost}_{\text{v2}}(E^+).$$
*Consequently, $\text{cost}_{\text{v2}}$ **strictly prefers abstention** ($A_0 = E^+$, leaving all $m$ claims un-derived and discarding every underlying deductive warrant) over reconstructing the chain!*

**Proof.**
Each $e_i$ and each $w_i$ has conjunction-split normal-form size $1$. Thus $|E^+| = m$ and $|A_{\text{chain}}| = 1 + (m - 1) = m$. Since $p(e_i) = 1$ for all $e_i \in E^+$,
$$\text{cost}_{\text{v2}}(E^+) = \sum_{i=1}^m (1 - 1) + \lambda m = \lambda m.$$
By contrast, for $A_{\text{chain}} = \{e_1, w_1, \dots, w_{m-1}\}$,
$$\text{cost}_{\text{v2}}(A_{\text{chain}}) = (1 - 1) + \sum_{i=1}^{m-1}(1 - p(w_i)) + \lambda m = \lambda m + \sum_{i=1}^{m-1}(1 - p(w_i)) > \lambda m = \text{cost}_{\text{v2}}(E^+),$$
since $p(w_i) < 1 \implies 1 - p(w_i) > 0$ and $m \ge 2$. $\blacksquare$

> **Empirical Corollary (`AUDIT-3` in `common-ground` v2)**: Proposition 2.1 explains why v2's 10,044-check exhaustive search on the Swiss CO2 `yes` camp (`yes-1`: `StronglyAffected` $\to$ `yes-4`: `Responsible` $\to$ `yes-3`: `NotAnOption`) returned *only* $A_0 = E^+$ (`abstention = true`). Under $\text{cost}_{\text{v2}}$, an unstated warrant $w$ of size $s_w$ requiring $r$ root premises can beat $k$ stated claims of total size $S_e$ **only if** $S_e - (s_w + r) > \frac{1 - p(w)}{\lambda} > 0$, i.e., **strictly $S_e \ge s_w + r + 1$** (star fan-out compression, never chain explanation!).

---

### 2.2 Two-Part Generative Epistemic MDL (v3 Objective)

Why is $\{e_1, w_1, \dots, w_{m-1}\}$ scientifically a *better* root reconstruction than the flat bag $\{e_1, e_2, \dots, e_m\}$ when the speaker uttered *"Because $e_1$, $e_2$; therefore $e_3$*"?
1. **Rhetorical / Structural Evidence**: The text itself marks $e_2, e_3$ as **derived conclusions** (targets of `deduce`/`supports` edges in $\mathcal{E}_{\text{disc}}$), NOT independent brute axioms! Treating an explicitly argued conclusion $e_j$ as a brute, unexplained root violates the actor's own argumentative structure.
2. **Epistemic Generativity (Two-Part MDL, Rissanen 1978; Grünwald 2004; Hobbs et al. 1993)**: In a generative model of an actor's discourse:
   - Root axioms $R_a$ are generated from a prior over foundational principles ($L_{\text{prior}}(R_a)$);
   - Stated claims $E_a^+$ are generated by deductive derivations from $R_a \cup B_{\text{ont}}$. Any stated claim $e \in E_a^+$ that is **derived** ($R_a \setminus \{e\} \cup B_{\text{ont}} \models e$) has **zero residual description cost** ($L_{\text{resid}}(e \mid R_a) = 0$)! Conversely, any stated claim $e \in E_a^+ \cap R_a$ kept as an **unexplained brute fact** incurs an **unexplained-assumption code length** $\eta(e) \ge 0$ depending on its discourse role:
     - Elementary observational/factual starting points ($\text{in-deg}_{\mathcal{E}_{\text{disc}}}(e) = 0$, $\tau(e) \in \{\mathsf{Emp}, \mathsf{Val}\}$) have low base cost $\eta_{\text{root}}(e) = 0$;
     - Rhetorically derived claims ($\text{in-deg}_{\mathcal{E}_{\text{disc}}}(e) > 0$, e.g., *"Nichtstun ist **deshalb** keine Option"*) or composite policy evaluations (`ShouldAdopt(law)`, `NoEffectOnClimate(law)`) left *unexplained* as brute axioms incur an **Orphan Conclusion Penalty** $\mu(e) > 0$!

#### Definition 2.2 (Two-Part Generative Epistemic Cost)
For actor $a$'s active root-scope record $(E_a^+, R_{a,\text{soft}}, \mathcal{E}_{a,\text{disc}})$, background theory $B_{\text{ont}}$, and pool $K_a$, let $A \subseteq K_a$ be a candidate axiom basis satisfying:
- **(S1' Consistency)**: $A \cup B_{\text{ont}}$ is satisfiable (witnessed by a finite structure);
- **(S2' Sufficiency)**: $A \cup B_{\text{ont}} \models \varphi$ for every $\varphi \in E_a^+$;
- **(S3' Restraint)**: $A \cup B_{\text{ont}} \not\models r$ for every $r \in R_{a,\text{soft}}$ (and optionally joint restraint $A \cup B_{\text{ont}} \cup \{\neg r : r \in R_{a,\text{soft}}\} \not\models \bot$);
- **(S4' Non-Redundancy)**: For all $\alpha \in A$, $(A \setminus \{\alpha\}) \cup B_{\text{ont}} \not\models E_a^+$.

Define the **Two-Part Generative Epistemic Cost**:
$$\mathcal{J}_{\text{v3}}(A) = \underbrace{\sum_{\alpha \in A \setminus E_a^+} \psi(\alpha) + \lambda \sum_{\alpha \in A} \| \alpha \|_{\text{elem}}}_{L(H) \text{ : Hypothesis Complexity}} \;+\; \underbrace{\sum_{e \in E_a^+ \cap A} \mu(e) \;+\; \beta \sum_{(\Gamma, c, \mathsf{deduce}) \in \mathcal{E}_{a,\text{disc}}} \mathbb{I}\!\left[A \text{ fails to mediate } \Gamma \vdash c\right]}_{L(D \mid H) \text{ : Unexplained Derived-Claim & Link Residual}}$$
where:
- $\psi(\alpha) \in \{1 - p(\alpha),\; -\ln \max(p(\alpha), \epsilon)\}$ is the implausibility charge (both linear and log-probabilistic modes supported);
- $\|\alpha\|_{\text{elem}}$ counts elementary atomic clauses on a canonical **idempotence-reduced, conjunction-split normal form** (fixing the `(e1 ∧ e2) ∨ (e1 ∧ e2)` gaming vulnerability noted in `docs/BACKLOG.md` line 6!);
- $\mu(e) \ge 0$ is the unexplained-claim penalty ($\mu(e) = \mu_{\text{derived}} > 0$ whenever $e$ is a claimed conclusion in $\mathcal{E}_{a,\text{disc}}$ or a non-elementary target predicate, and $\mu(e) = 0$ for elementary premise leaves);
- $A$ *mediates* $(\Gamma, c, \mathsf{deduce})$ iff there exists a minimal consistent justification $J \subseteq A \cup \Gamma$ of $c$ modulo $B_{\text{ont}}$ using $\Gamma$.

#### Proposition 2.3 (Resolution of Chain-Abstention Collapse)
*Under $\mathcal{J}_{\text{v3}}$, for the deductive chain $e_1 \xrightarrow{\mathsf{deduce}} e_2 \xrightarrow{\mathsf{deduce}} \dots \xrightarrow{\mathsf{deduce}} e_m$ of Proposition 2.1, the generative root basis $A_{\text{chain}} = \{e_1, w_1, \dots, w_{m-1}\}$ strictly beats flat abstention $E^+$ whenever the average warrant plausibility satisfies:*
$$\bar{p}(w) > 1 - (\mu_{\text{derived}} + \beta).$$
*Proof.* $\mathcal{J}_{\text{v3}}(E^+) = \lambda m + (m-1)(\mu_{\text{derived}} + \beta)$ since $e_2, \dots, e_m$ remain brute axioms with unmediated deduction links, whereas $\mathcal{J}_{\text{v3}}(A_{\text{chain}}) = \lambda m + \sum_{i=1}^{m-1}(1 - p(w_i))$ since $e_2, \dots, e_m \notin A_{\text{chain}}$ are derived and every link $e_i \vdash e_{i+1}$ is mediated by $w_i$. Comparing the two yields $\sum_{i=1}^{m-1}(1 - p(w_i)) < (m-1)(\mu_{\text{derived}} + \beta)$, i.e., $\bar{p}(w) > 1 - (\mu_{\text{derived}} + \beta)$. $\blacksquare$

---

### 2.3 Exact Polynomial-Setup Reduction to Weighted MaxSAT (Solving `AUDIT-4`)

To eliminate v2's $O(2^{|K|})$ Z3-rebuild bottleneck (`AUDIT-4`: 20 minutes for $|K|=16$), we prove an exact reduction to **Weighted Partial MaxSAT** (`RC2`).

#### Theorem 2.4 (Exact Hitting-Set / Weighted MaxSAT Reduction for Pool Abduction)
*Let $K = \{\alpha_1, \dots, \alpha_n\}$ be the candidate pool and $B_{\text{ont}}$ the consistent ontological background. Suppose we precompute via MARCO (`argmap.py`):*
1. *All minimal unsatisfiable subsets $\mathcal{M}_{\bot} = \{M \subseteq K : M \cup B_{\text{ont}} \models \bot\}$;*
2. *For each target $e \in E_a^+$, all minimal $B_{\text{ont}}$-consistent justifications $\mathcal{J}(e) = \{J \subseteq K : J \cup B_{\text{ont}} \models e,\; J \cup B_{\text{ont}} \not\models \bot\}$;*
3. *For each soft rejection $r \in R_{a,\text{soft}}$, all minimal $B_{\text{ont}}$-consistent justifications $\mathcal{J}(r)$.*

*Introduce boolean variables $x_1, \dots, x_n$ ($x_i = 1 \iff \alpha_i \in A$) and auxiliary justification witnesses $y_{e,J}$ for each $e \in E_a^+, J \in \mathcal{J}(e)$, subject to hard CNF clauses:*
- **Consistency**: $\bigvee_{\alpha_i \in M} \neg x_i$ for every $M \in \mathcal{M}_{\bot}$;
- **Justification Definition**: $(\neg y_{e,J} \lor x_i)$ for all $\alpha_i \in J$, and $(y_{e,J} \lor \bigvee_{\alpha_i \in J} \neg x_i)$;
- **Sufficiency**: $\bigvee_{J \in \mathcal{J}(e)} y_{e,J}$ for every $e \in E_a^+$;
- **Soft-Rejection Restraint**: $\bigvee_{\alpha_i \in J} \neg x_i$ for every $r \in R_{a,\text{soft}}$ and every $J \in \mathcal{J}(r)$;

*and soft unit clauses $(\neg x_i, w_i)$ with positive weight $w_i > 0$ for each $\alpha_i \in K$ (plus link-mediation soft clauses for $\beta > 0$). Then:*
1. *Every feasible assignment $x$ satisfies (S1')–(S3');*
2. *Because every $w_i > 0$ (when $\beta = 0$, or after standard S4 post-trimming when $\beta > 0$), every minimum-cost MaxSAT optimum is automatically subset-minimal (S4') and equals the exact global minimizer of $\mathcal{J}_{\text{v3}}$ over $2^K$!*

**Proof.** By compactness and finiteness of $K$, $A \cup B_{\text{ont}}$ is inconsistent iff $A$ contains some MUS $M \in \mathcal{M}_{\bot}$. For any consistent $A$, $A \cup B_{\text{ont}} \models \varphi$ iff $A$ contains at least one minimal consistent justification $J \in \mathcal{J}(\varphi)$. Blocking all $M \in \mathcal{M}_{\bot}$ enforces (S1'); requiring at least one active $y_{e,J}$ per $e \in E_a^+$ enforces (S2'); blocking all $J \in \mathcal{J}(r)$ enforces $A \cup B_{\text{ont}} \not\models r$, i.e., (S3'). Strict positivity of weights $w_i > 0$ implies any idle $\alpha_i \in A$ whose removal preserves all required $y_{e,J}$ strictly decreases total cost, enforcing (S4'). $\blacksquare$

---

## 3. Link-Level Deduction Validity & Ordered vs. Unordered Coherence

### 3.1 Five-Way Classification of Claimed Actor Deductions

Given an actor's claimed inference hyperedge $d = (\Gamma, c, \mathsf{deduce}) \in \mathcal{E}_{a,\text{disc}}$ with premise formulas $\Phi(\Gamma)$ and conclusion $\varphi(c)$:

| Link Verdict | Formal Condition (modulo $B_{\text{ont}}$) | Evidence Produced |
| :--- | :--- | :--- |
| **1. Strictly Valid** | $\Phi(\Gamma) \cup B_{\text{ont}} \not\models \bot$ and $\Phi(\Gamma) \cup B_{\text{ont}} \models \varphi(c)$ | Lean 4 kernel proof (`SUFFICIENT`) + finite consistency model |
| **2. Enthymematic (Bridgeable)** | $\Phi(\Gamma) \cup B_{\text{ont}} \not\models \varphi(c)$, AND $\exists W \subseteq R_a^* \setminus \Phi(\Gamma)$ non-trivial ($\{W\} \cup B_{\text{ont}} \not\models \varphi(c)$) s.t. $\Phi(\Gamma) \cup W \cup B_{\text{ont}} \models \varphi(c)$ | Explicit countermodel without $W$ + Lean/Z3 proof with minimal bridge $W$ |
| **3. Defeasibly / Probabilistically Cogent** | Deductively invalid and no strict universal $W$ holds without violating $R_{a,\text{soft}}$, but $P_{\text{PSL}}(\varphi(c) \mid \Phi(\Gamma)) - P_{\text{PSL}}(\varphi(c)) \ge \tau_{\text{cogent}}$ | Explicit deductive countermodel + PSL/Factor-Graph support lift $\Delta P > 0$ |
| **4. Derivationally Circular** | Every minimal justification path for $\Gamma$ in $\mathcal{E}_{a,\text{disc}}$ passes through $c$ (directed cycle in $\mathcal{E}_{a,\text{disc}}$) | Minimal cycle trace $(c \leadsto \dots \leadsto \gamma \leadsto c)$ |
| **5. Fallacious / Contradictory** | Either $\Phi(\Gamma) \cup B_{\text{ont}} \models \bot$ (*vacuous premise explosion*), $\Phi(\Gamma) \cup B_{\text{ont}} \models \neg\varphi(c)$ (*self-undermining*), or classic structural fallacy (e.g., *affirming the consequent*: $\Gamma = \{P \to Q, Q\} \not\models P$) with no supported converse in $K_a$ | Countermodel where $\Phi(\Gamma)$ holds and $\varphi(c)$ fails (or MUS of $\Phi(\Gamma)$) |

> **Canonical Abductive Bridge Synthesis**: Even when $K_a$ lacks a pre-supplied bridge for an enthymematic link $\Phi(\Gamma) \not\models \varphi(c)$, the **Weakest Propositional/Ground Bridge** is canonically $W_{\text{min}} = \bigwedge \Phi(\Gamma) \to \varphi(c)$ (Lin's implicational residual), and its **Hitchcock Universalization** (`RESEARCH.md` §8.1; Hitchcock 1985) lifts shared constants $c_0 \in \text{Consts}(\Phi(\Gamma)) \cap \text{Consts}(\varphi(c))$ to a universally quantified schema $\forall x\,(\Phi(\Gamma)[c_0 \mapsto x] \to \varphi(c)[c_0 \mapsto x])$, tested automatically for consistency with $E_a^+ \cup B_{\text{ont}}$ and restraint against $R_{a,\text{soft}}$!

---

### 3.2 Ordered vs. Unordered Coherence: Formal Separation Theorem

Does sentence order matter when checking an actor's coherence? We prove mathematically that unordered and ordered semantics diverge across **four fundamental phenomena**.

#### Definition 3.1 (Unordered Static Coherence vs. Ordered Dynamic Coherence)
1. **Unordered Static Coherence** ($\kappa_{\text{unord}}(\mathcal{D}_a^{\flat})$): Flattens all utterances of actor $a$ into $S_a = \{\varphi(u) : u \in \mathcal{U}_a\}$, ignoring $\prec$ and $\sigma$:
   $$\kappa_{\text{unord}}(\mathcal{D}_a^{\flat}) = 1 - \frac{\min \{|C| : C \subseteq S_a,\; (S_a \setminus C) \cup B_{\text{ont}} \not\models \bot\}}{|S_a|}.$$
2. **Ordered Dynamic Epistemic Trajectory** ($\mathcal{B}_a^{(0)}, \mathcal{B}_a^{(1)}, \dots, \mathcal{B}_a^{(T)}$): Processes actor $a$'s utterances along total extension $u_1 \prec u_2 \prec \dots \prec u_T$ with scope stack $\sigma$:
   - **Scope Filtering (SDRT Right-Frontier Rule)**: Utterances with $\sigma(u_t) \neq s_{\text{root}}$ (inside suppositional/hypothetical scopes $s_{\text{supp}}$) are added to local box $\mathcal{B}_{a,s_{\text{supp}}}$. If $\mathcal{B}_{a,s_{\text{supp}}} \cup \mathcal{B}_a^{(t-1)} \cup B_{\text{ont}} \models \bot$ and $s_{\text{supp}}$ closes with negation $\neg\psi_{\text{head}}$, this discharges a **valid *reductio ad absurdum*** $\mathcal{B}_a^{(t)} = \mathcal{B}_a^{(t-1)} \cup \{\neg\psi_{\text{head}}\}$ with **zero inconsistency penalty**!
   - **Lexicographic / Recency-Prioritized AGM Base Revision ($\circledast$)**: When root-scope endorsement $\varphi_t$ conflicts with $\mathcal{B}_a^{(t-1)}$ ($\mathcal{B}_a^{(t-1)} \cup \{\varphi_t\} \cup B_{\text{ont}} \models \bot$):
     - If marked by a revision/concession discourse cue $(\{u_{t'}\}, u_t, \mathsf{revise}) \in \mathcal{E}_{a,\text{disc}}$, apply **Nebel Prioritized Base Contraction + Expansion**:
       $$\mathcal{B}_a^{(t)} = \left(\mathcal{B}_a^{(t-1)} \div_{\prec} \neg\varphi_t\right) \cup \{\varphi_t\},$$
       retaining a maximal $B_{\text{ont}}$-consistent subset of $\mathcal{B}_a^{(t-1)} \cup \{\varphi_t\}$ prioritized by recency ($t' < t$ yields first) and epistemic entrenchment ($\mathsf{Val}, \mathsf{Def} \succ \mathsf{Emp} \succ \mathsf{Bel}$). This increments *Revision Count* $r_{\text{explicit}}$ without penalizing **Dynamic Coherence** $\kappa_{\text{ord}}$!
     - If *unacknowledged* (silent contradiction without revision marker), it counts as a **Silent Drift / Unresolved Conflict**, reducing $\kappa_{\text{ord}}$.
   - **Constructive Forward-Derivation Ratio ($\gamma_{\text{fwd}}$)**: Measures the fraction of claimed deductions $(\Gamma, u_t, \mathsf{deduce})$ whose premises $\Gamma$ appear *prior* to $u_t$ ($\forall \gamma \in \Gamma, \gamma \prec u_t$, constructive buildup) vs. post-hoc rationalization ($\gamma \succ u_t$) vs. cyclic justification.

#### Theorem 3.2 (Strict Separation of Ordered and Unordered Coherence)
*There exist actor discourses $\mathcal{D}^{(1)}, \mathcal{D}^{(2)}, \mathcal{D}^{(3)}$ over the same logical vocabulary such that:*
1. **(Suppositional / Reductio Collapse)**: $\kappa_{\text{ord}}(\mathcal{D}^{(1)}) = 1.0$ (100% coherent valid proof by contradiction), whereas $\kappa_{\text{unord}}(\mathcal{D}^{(1)\flat}) = 0.50$ (flagged as blatantly self-contradictory when flattened!).
2. **(Rational Belief Revision vs. Static Contradiction)**: $\mathcal{D}^{(2)}$ (actor updates $p \leadsto \neg p$ after acknowledging new evidence) and $\mathcal{D}^{(2)}_{\text{flip}}$ (actor asserts $\neg p$ and later silently asserts $p$ while still relying on $\neg p$) have **identical unordered sets** $\mathcal{D}^{(2)\flat} = \mathcal{D}^{(2)\flat}_{\text{flip}}$ ($\kappa_{\text{unord}} = 0.5$), yet $\kappa_{\text{ord}}(\mathcal{D}^{(2)}) = 1.0$ vs. $\kappa_{\text{ord}}(\mathcal{D}^{(2)}_{\text{flip}}) = 0.5$, and yield **opposite terminal root axioms** ($R(\mathcal{D}^{(2)}) \models \neg p$ vs. $R(\mathcal{D}^{(2)}_{\text{flip}}) \models p$)!
3. **(Constructive Axiom-to-Theorem Order vs. Circularity)**: Reversing utterance order preserves $\kappa_{\text{unord}}$ identically while flipping forward constructive ratio $\gamma_{\text{fwd}}$ from $1$ to $0$.

### 3.3 Paraconsistent Belnap $\mathcal{FOUR}$ Semantics for Localized Inconsistency
When an actor has $\kappa_{\text{ord}} < 1$ (genuine unresolved internal contradiction, e.g., wanting universal tax cuts $\text{LowTax}$, expanded subsidies $\text{HighSpend}$, and balanced budgets $\text{Balanced}$ where $\text{LowTax} \land \text{HighSpend} \to \neg\text{Balanced}$), classical FOL explodes ($\{\text{LowTax}, \text{HighSpend}, \text{Balanced}\} \models \psi$ for *every* $\psi$).
Under **Belnap's 4-Valued Bilattice** $\mathcal{FOUR} = \{\mathbf{T}, \mathbf{F}, \mathbf{B}, \mathbf{N}\}$ (Belnap 1977; Arieli & Avron 1998), each atom $q$ is assigned truth-support pair $(q^+, q^-) \in \{0,1\}^2$:
- $\mathbf{T} = (1,0)$ (endorsed only), $\mathbf{F} = (0,1)$ (rejected only), $\mathbf{B} = (1,1)$ (contested/locally inconsistent), $\mathbf{N} = (0,0)$ (unmentioned).
- **Non-Explosion Guarantee**: Unrelated atoms $r$ retain valuation $\mathbf{T}$ or $\mathbf{N}$ rather than exploding to $\mathbf{B}$, allowing `common-ground` v3 to extract **non-vacuous common ground on consistent sub-domains** even when one actor has $\kappa < 1$!

---

## 4. Multi-Actor Common Ground: Formal 4-Tier Definition

The central conceptual question posed for multi-actor analysis—*"define properly common ground: both direct claims immediately extracted (agreements and disagreements) and elementary root ideas (stated or implicit) on which assumptions are based"*—cannot be captured by a single set intersection. We define the **4-Tier Epistemic Common Ground Structure** $\mathbf{CG}(\mathcal{D})$ for actors $\mathcal{A} = \{a_1, \dots, a_m\}$ ($m \ge 2$).

Let $\mathcal{B}_a$ denote actor $a$'s terminal active commitment base (from Section 3.2) and $R_a^*$ actor $a$'s optimal generative root basis (from Section 2.2) under shared ontological theory $B_{\text{ont}}$. (When $a$ has localized inconsistency $\kappa_a < 1$, replace $\mathcal{B}_a$ by the skeptical intersection over its maximal consistent subsets $\bigcap_{M \in \text{MSS}(\mathcal{B}_a)} \text{Cn}_{B_{\text{ont}}}(M)$, i.e., **skeptical / free-of-conflict consequence**, avoiding vacuous explosion!).

### Definition 4.1 (The Four Tiers of Common Ground & Disagreement)

1. **Tier 1 — Direct / Surface Common Ground & Explicit Clashes ($\text{CG}_{\text{direct}}$)**:
   Evaluated directly over the union of explicitly stated atomic/clause-level claims $S_{\text{stated}} = \bigcup_{a \in \mathcal{A}} E_a^+$ modulo $B_{\text{ont}}$:
   - **Direct Consensus**:
     $$\text{CG}_{\text{direct}}^{+} = \left\{ \varphi \in S_{\text{stated}} \;\middle|\; \forall a \in \mathcal{A},\; E_a^+ \cup B_{\text{ont}} \models_{\text{skep}} \varphi \right\}.$$
   - **Direct Polarity Clash (Explicit Disagreement)**:
     $$\text{Clash}_{\text{direct}}(a, b) = \left\{ (\varphi, \psi) \in E_a^+ \times E_b^+ \;\middle|\; \{\varphi, \psi\} \cup B_{\text{ont}} \models \bot \right\}$$
     generalized to $k$-way minimal stated conflicts $\text{MUS}_{B_{\text{ont}}}\!\left(\bigcup_{a \in \mathcal{A}} E_a^+\right)$.

2. **Tier 2 — Deductive Consequence Common Ground ($\text{CG}_{\text{ded}}$)**:
   Let $\Sigma_{\text{shared}} = \bigcap_{a \in \mathcal{A}} \Sigma(R_a^* \cup B_{\text{ont}})$ be the shared conceptual vocabulary. A non-trivial sentence $\theta \in \mathcal{L}_{\Sigma_{\text{shared}}}$ ($B_{\text{ont}} \not\models \theta$) belongs to $\text{CG}_{\text{ded}}$ iff:
   $$\forall a \in \mathcal{A}, \quad R_a^* \cup B_{\text{ont}} \models \theta \quad \Longleftrightarrow \quad \left(\bigvee_{a \in \mathcal{A}} \bigwedge R_a^*\right) \cup B_{\text{ont}} \models \theta.$$
   By **Craig's Interpolation Theorem** and **Lin's Strongest Necessary Condition ($\text{SNC}$)**, $\text{CG}_{\text{ded}}$ is the deductive meet of the actors' worldviews in the lattice of theories modulo $B_{\text{ont}}$.

3. **Tier 3 — Deep / Latent Axiomatic Common Ground ($\text{CG}_{\text{root}}$)**:
   To recover **shared unstated elementary ideas** even when actors clash on surface conclusions (e.g., $a$ asserts $\text{ShouldAdopt}(l)$ and $b$ asserts $\neg\text{ShouldAdopt}(l)$!), we perform **Joint Cross-Actor Abductive Factorization**:
   - Decompose each actor's root basis into **Normative/Value Roots** $R_a^{\mathsf{Val}}$, **General Causal/Structural Laws** $R_a^{\mathsf{Rule}}$, and **Situated Empirical Premises** $R_a^{\mathsf{Emp}}$: $R_a^* = R_a^{\mathsf{Val}} \cup R_a^{\mathsf{Rule}} \cup R_a^{\mathsf{Emp}}$.
   - Introduce a **Cross-Actor Sharing Bonus** (Hobbs factoring across actors!) in joint multi-actor MDL: an elementary candidate axiom $\alpha \in K_{\text{joint}}$ used by $s \ge 2$ actors pays its prior complexity $L_{\text{prior}}(\alpha)$ once globally plus small per-actor pointer cost $\lambda_{\text{ptr}} \ll \lambda$!
   - Define **Deep Axiomatic Common Ground**:
     $$\text{CG}_{\text{root}} = \bigcap_{a \in \mathcal{A}} \text{Elem}(R_a^*) \quad \text{(modulo logical equivalence under } B_{\text{ont}}\text{)},$$
     together with **Anti-Unified Shared Axiom Schemas** $\hat{\alpha}$ when actors instantiate the same general principle on different targets (e.g., $\forall p\,(\text{ReducesPollution}(p) \to \text{Valuable}(p))$).

4. **Tier 4 — Pragmatic / Conversational Common Ground ($\text{CG}_{\text{prag}}$, Ordered Multi-Turn Only)**:
   In an ordered dialogue $u_1 \prec \dots \prec u_T$, proposition $\psi$ belongs to $\text{CG}_{\text{prag}}$ if $\psi$ is asserted or presupposed by actor $a$ at turn $t$, actor $b$ responds at turn $t' > t$ within the same topic thread without firm/soft rejection of $\psi$ ($E_b^+ \cup \{\psi\} \cup B_{\text{ont}} \not\models \bot$), and $b$'s response depends on the discourse referent introduced by $\psi$ (*Stalnaker Accommodation*; flagged with a distinct badge `PRAGMATICALLY ACCOMMODATED — NOT PROVED`, preserving strict epistemic honesty!).

---

### Theorem 4.2 (Structural Diagnostic Taxonomy of Multi-Actor Agreement & Disagreement)
*Every pairwise interaction between actors $a, b$ over conclusion $C$ decomposes cleanly into four canonical regimes captured by $(\text{CG}_{\text{direct}}, \text{CG}_{\text{root}}^{\mathsf{Val}}, \text{CG}_{\text{root}}^{\mathsf{Emp/Rule}})$:*

| Regime | Surface Conclusion ($C$) | Normative/Value Roots ($R^{\mathsf{Val}}$) | Empirical/Causal Roots ($R^{\mathsf{Emp/Rule}}$) | Canonical Real-World Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| **I. Deep Consensus** | Agree ($C, C$) | Shared | Shared | Full alignment on both ends and means |
| **II. Overlapping / Incompletely Theorized Agreement** (Rawls; Sunstein 1995) | **Agree** ($C, C$) | **Disjoint / Opposed** | Divergent | Actors support the same policy for orthogonal or rival foundational reasons (fragile under policy perturbation!) |
| **III. Empirical Dispute under Shared Values** | **Clash** ($C, \neg C$) | **Shared ($\text{CG}_{\text{root}}^{\mathsf{Val}} \neq \emptyset$)** | **Clash ($e \text{ vs. } \neg e$)** | *Hidden Deep Common Ground!* Both actors share the exact same moral/normative axiom (e.g. *laws must be socially fair*), clashing solely on an empirical effect (resolvable by empirical evidence!) |
| **IV. Fundamental Axiomatic / Value Divergence** | **Clash** ($C, \neg C$) | **Clash / Priority Flip** ($v_1 \succ_a v_2$ vs. $v_2 \succ_b v_1$) | Shared ($\text{CG}_{\text{root}}^{\mathsf{Emp}} \neq \emptyset$) | Actors agree on empirical facts (e.g., *fuel rises 12 cents AND glaciers melt*), but prioritize competing root values (Bench-Capon VAF / Tetlock sacred trade-offs) |
