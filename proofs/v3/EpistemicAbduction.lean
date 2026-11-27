/-
  Common Ground v3 — Lean 4.35.0 Formalization of:
  1. Many-Sorted Policy & Moral-Value Ontologies + Audited Lexical Bridges (Mechanism L2)
  2. Kripke Doxastic/Epistemic Logic, Mutual Belief & Multi-Tier Common Ground (Mechanism L4)
  3. The Shared-Value / Empirical-Divergence Theorem on the 2021 Swiss CO2 Debate (Regime III)
  4. Sunstein Overlapping Consensus from Disjoint Root Axioms (Regime II)
  5. Abductive Hitchcock Universalization Sufficiency (Mechanism L3)
  6. Belnap 4-Valued Paraconsistent Bilattice (`FOUR = {N, F, T, B}`) Non-Explosion Theorem
  7. Ordered Prioritized Belief Revision Consistency Restoration (AGM / SDRT Trajectory)
  8. Modus-Ponens Consequent-Conjunction Distribution Equivalence (Closing Formula-Packing Gaming)

  Checked with Lean 4.35.0; zero `sorry`, zero non-constructive axioms (`#print axioms`).
-/

set_option linter.unusedVariables false

namespace CommonGroundV3

-- ============================================================================
-- 1. Many-Sorted Domain Ontology (Preventing Flat-FOL Category Mistakes)
-- ============================================================================

inductive Actor where
  | yesCamp
  | noCamp
  deriving DecidableEq, Repr

inductive Policy where
  | co2Law
  deriving DecidableEq, Repr

inductive MoralValue where
  | socialFairness
  | climateStewardship
  deriving DecidableEq, Repr

-- ============================================================================
-- 2. Kripke Doxastic Semantics & Formal Multi-Actor Common Ground
-- ============================================================================

def DoxasticRel (World : Type) := Actor → World → World → Prop

def Believes {World : Type} (R : DoxasticRel World) (a : Actor) (φ : World → Prop) (w : World) : Prop :=
  ∀ w', R a w w' → φ w'

def InternallyConsistent {World : Type} (R : DoxasticRel World) (a : Actor) (w : World) : Prop :=
  ∃ w', R a w w'

def SharedBelief {World : Type} (R : DoxasticRel World) (φ : World → Prop) (w : World) : Prop :=
  Believes R Actor.yesCamp φ w ∧ Believes R Actor.noCamp φ w

def PolarityClash {World : Type} (R : DoxasticRel World) (φ : World → Prop) (w : World) : Prop :=
  Believes R Actor.yesCamp φ w ∧ Believes R Actor.noCamp (fun w' => ¬ φ w') w

theorem believes_mp {World : Type} (R : DoxasticRel World) (a : Actor)
    (P Q : World → Prop) (w : World)
    (hImp : Believes R a (fun u => P u → Q u) w)
    (hPrem : Believes R a P w) :
    Believes R a Q w := by
  intro w' hw'
  exact hImp w' hw' (hPrem w' hw')

theorem consistent_not_both {World : Type} (R : DoxasticRel World) (a : Actor)
    (φ : World → Prop) (w : World)
    (hCons : InternallyConsistent R a w)
    (hPos : Believes R a φ w)
    (hNeg : Believes R a (fun u => ¬ φ u) w) : False := by
  obtain ⟨w', hw'⟩ := hCons
  exact hNeg w' hw' (hPos w' hw')

-- ============================================================================
-- 3. Swiss CO2 Debate: Shared Root Value under Surface Policy Disagreement
-- ============================================================================

def BridgeUnjustNotFair {World : Type} (Fair Unjust : World → Policy → Prop) : Prop :=
  ∀ w (p : Policy), Unjust w p → ¬ Fair w p

def NormativeFairnessAxiom {World : Type}
    (Worthy Fair Unjust NetHitsLowIncome : World → Policy → Prop) (w : World) : Prop :=
  (∀ p, Worthy w p → Fair w p) ∧
  (∀ p, NetHitsLowIncome w p → Unjust w p)

def CausalMechanism {World : Type}
    (Worthy RaisesFuelPrice EcoRebateOffsetsLowIncome NetHitsLowIncome : World → Policy → Prop)
    (w : World) : Prop :=
  (∀ p, RaisesFuelPrice w p → ¬ EcoRebateOffsetsLowIncome w p → NetHitsLowIncome w p) ∧
  (∀ p, RaisesFuelPrice w p → EcoRebateOffsetsLowIncome w p → Worthy w p)

theorem co2_shared_value_empirical_clash {World : Type}
    (R : DoxasticRel World)
    (Worthy Fair Unjust RaisesFuelPrice EcoRebateOffsetsLowIncome NetHitsLowIncome : World → Policy → Prop)
    (w0 : World)
    (hBridge : BridgeUnjustNotFair Fair Unjust)
    (hSharedNorm : SharedBelief R (NormativeFairnessAxiom Worthy Fair Unjust NetHitsLowIncome) w0)
    (hSharedCausal : SharedBelief R (CausalMechanism Worthy RaisesFuelPrice EcoRebateOffsetsLowIncome NetHitsLowIncome) w0)
    (hSharedFuel : SharedBelief R (fun w => RaisesFuelPrice w Policy.co2Law) w0)
    (hYesRebate : Believes R Actor.yesCamp (fun w => EcoRebateOffsetsLowIncome w Policy.co2Law) w0)
    (hNoRebate : Believes R Actor.noCamp (fun w => ¬ EcoRebateOffsetsLowIncome w Policy.co2Law) w0) :
    SharedBelief R (NormativeFairnessAxiom Worthy Fair Unjust NetHitsLowIncome) w0 ∧
    PolarityClash R (fun w => Fair w Policy.co2Law) w0 ∧
    PolarityClash R (fun w => Worthy w Policy.co2Law) w0 := by
  refine ⟨hSharedNorm, ?_, ?_⟩
  · constructor
    · intro w' hw'
      have hNorm := (hSharedNorm.1 w' hw').1 Policy.co2Law
      have hCaus := (hSharedCausal.1 w' hw').2 Policy.co2Law
      exact hNorm (hCaus (hSharedFuel.1 w' hw') (hYesRebate w' hw'))
    · intro w' hw'
      have hUnjRule := (hSharedNorm.2 w' hw').2 Policy.co2Law
      have hCaus := (hSharedCausal.2 w' hw').1 Policy.co2Law
      have hHit := hCaus (hSharedFuel.2 w' hw') (hNoRebate w' hw')
      exact hBridge w' Policy.co2Law (hUnjRule hHit)
  · constructor
    · intro w' hw'
      have hCaus := (hSharedCausal.1 w' hw').2 Policy.co2Law
      exact hCaus (hSharedFuel.1 w' hw') (hYesRebate w' hw')
    · intro w' hw' hWorthy
      have hFairRule := (hSharedNorm.2 w' hw').1 Policy.co2Law
      have hUnjRule := (hSharedNorm.2 w' hw').2 Policy.co2Law
      have hCaus := (hSharedCausal.2 w' hw').1 Policy.co2Law
      have hNotFair := hBridge w' Policy.co2Law (hUnjRule (hCaus (hSharedFuel.2 w' hw') (hNoRebate w' hw')))
      exact hNotFair (hFairRule hWorthy)

-- ============================================================================
-- 4. Overlapping Consensus / Incompletely Theorized Agreement (Regime II)
-- ============================================================================

theorem overlapping_consensus_from_disjoint_roots {World : Type}
    (R : DoxasticRel World)
    (Worthy ClimateUrgent EnergySovereignty : World → Policy → Prop)
    (w0 : World)
    (hYesRoot : Believes R Actor.yesCamp (fun w => ClimateUrgent w Policy.co2Law) w0)
    (hYesWarrant : Believes R Actor.yesCamp (fun w => ∀ p, ClimateUrgent w p → Worthy w p) w0)
    (hNoRoot : Believes R Actor.noCamp (fun w => EnergySovereignty w Policy.co2Law) w0)
    (hNoWarrant : Believes R Actor.noCamp (fun w => ∀ p, EnergySovereignty w p → Worthy w p) w0) :
    SharedBelief R (fun w => Worthy w Policy.co2Law) w0 := by
  constructor
  · intro w' hw'
    exact hYesWarrant w' hw' Policy.co2Law (hYesRoot w' hw')
  · intro w' hw'
    exact hNoWarrant w' hw' Policy.co2Law (hNoRoot w' hw')

-- ============================================================================
-- 5. Abductive Hitchcock Universalization Sufficiency (Mechanism L3)
-- ============================================================================

theorem hitchcock_bridge_sufficient {Entity : Type}
    (P Q : Entity → Prop) (c : Entity)
    (hPrem : P c)
    (hBridge : ∀ x : Entity, P x → Q x) :
    Q c :=
  hBridge c hPrem

-- ============================================================================
-- 6. Belnap 4-Valued Bilattice (`FOUR = {N, F, T, B}`) Non-Explosion Theorem
-- ============================================================================

inductive Belnap4 where
  | N  -- Neither told true nor told false
  | F  -- Told false only
  | T  -- Told true only
  | B  -- Both told true and told false (localized conflict)
  deriving DecidableEq, Repr

def b4Not : Belnap4 → Belnap4
  | Belnap4.N => Belnap4.N
  | Belnap4.F => Belnap4.T
  | Belnap4.T => Belnap4.F
  | Belnap4.B => Belnap4.B

def b4Designated (v : Belnap4) : Prop :=
  v = Belnap4.T ∨ v = Belnap4.B

inductive PropAtom where
  | fiscalTriad
  | protectRivers
  deriving DecidableEq, Repr

/-- Constructive proof that in Belnap's 4-valued logic, an actor holding a localized
    contradiction on `fiscalTriad` (`B`, so both `p` and `¬p` are designated) does NOT
    explode into endorsing unrelated false/unendorsed propositions (`protectRivers = F`). -/
theorem belnap_four_non_explosion :
    ∃ val : PropAtom → Belnap4,
      b4Designated (val PropAtom.fiscalTriad) ∧
      b4Designated (b4Not (val PropAtom.fiscalTriad)) ∧
      ¬ b4Designated (val PropAtom.protectRivers) := by
  refine ⟨fun a => match a with
    | PropAtom.fiscalTriad => Belnap4.B
    | PropAtom.protectRivers => Belnap4.F, ?_, ?_, ?_⟩
  · exact Or.inr rfl
  · exact Or.inr rfl
  · intro h
    cases h with
    | inl hT => cases hT
    | inr hB => cases hB

-- ============================================================================
-- 7. Ordered AGM Belief Revision Restores Consistency vs. Unordered Conflict
-- ============================================================================

/-- If an actor initially asserts `¬P` at t=1 and later explicitly revises `¬P` to `P`
    at t=2 while maintaining independent belief `Q`, the unordered union `{¬P, P, Q}` is
    unsatisfiable, whereas the ordered contracted state `{P, Q}` is satisfiable. -/
theorem ordered_revision_restores_consistency :
    (¬ ∃ (P Q : Prop), (¬ P) ∧ P ∧ Q) ∧
    (∃ (P Q : Prop), P ∧ Q) := by
  constructor
  · intro ⟨P, Q, hNotP, hP, _⟩
    exact hNotP hP
  · exact ⟨True, True, trivial, trivial⟩

-- ============================================================================
-- 8. Modus-Ponens Consequent-Conjunction Distribution (Anti-Packing Soundness)
-- ============================================================================

/-- Justifies splitting `∀ x, P x → (Q x ∧ R x)` into `(∀ x, P x → Q x)` and `(∀ x, P x → R x)`
    in `elementary_clauses`, preventing an adversarial candidate from packing k distinct
    consequents under one trigger premise at unit size cost. -/
theorem implication_conjunction_distribute_iff {Entity : Type}
    (P Q R : Entity → Prop) :
    (∀ x : Entity, P x → (Q x ∧ R x)) ↔
    ((∀ x : Entity, P x → Q x) ∧ (∀ x : Entity, P x → R x)) := by
  constructor
  · intro h
    exact ⟨fun x hx => (h x hx).1, fun x hx => (h x hx).2⟩
  · intro ⟨hQ, hR⟩ x hx
    exact ⟨hQ x hx, hR x hx⟩

end CommonGroundV3

#print axioms CommonGroundV3.believes_mp
#print axioms CommonGroundV3.consistent_not_both
#print axioms CommonGroundV3.co2_shared_value_empirical_clash
#print axioms CommonGroundV3.overlapping_consensus_from_disjoint_roots
#print axioms CommonGroundV3.hitchcock_bridge_sufficient
#print axioms CommonGroundV3.belnap_four_non_explosion
#print axioms CommonGroundV3.ordered_revision_restores_consistency
#print axioms CommonGroundV3.implication_conjunction_distribute_iff
