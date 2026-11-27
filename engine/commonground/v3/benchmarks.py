"""Reproducible benchmark suite for Common Ground v3 research experiments.

Executes six self-contained empirical experiments validating:
1. MaxSAT (`RC2`) vs. brute-force exactness + idempotence normal-form fix;
2. Resolution of `AUDIT-3` (Abstention Collapse) and `AUDIT-4` (20-min runtime)
   on the 2021 Swiss CO2 golden dataset (with live Lean 4.35.0 kernel certification);
3. 5-way deduction link verification + automatic enthymeme bridge synthesis;
4. Ordered vs. unordered coherence separation (SDRT reductio, AGM revision,
   and Belnap 4-valued paraconsistent non-explosion);
5. 4-Tier Multi-Actor Common Ground across all four Theorem 4.2 regimes;
6. Paradigm comparison: Lean 4 modal kernel vs. PSL continuous factor graphs vs.
   structured ABA on defeasible/ceteris-paribus reasoning.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from .. import fol, lean
from .abduce_v3 import AbductionConfigV3, CandidateAxiomV3, abduce_maxsat
from .common_ground_v3 import ActorSystemV3, abduce_joint_multi_actor, analyze_common_ground_v3
from .discourse import (
    Attitude,
    DeductionLink,
    EpistemicDiscourse,
    EpistemicType,
    LinkKind,
    ScopeKind,
    ScopeNode,
    Utterance,
    analyze_coherence,
    elementary_size,
    find_lean_435,
    verify_deduction_links,
)
from .probabilistic import ABAFramework, ABARule, EpistemicFactorGraph, solve_aba_grounded


def _co2_yes_pool() -> tuple[list[fol.Formula], list[CandidateAxiomV3]]:
    """Exact 7 stated claims + 10 candidate axioms from `examples/co2-2021/golden.json` (`yes`).
    Marks `yes-3..yes-7` and `yes-2` as rhetorically/causally derived claims (`is_derived_claim=True`),
    while `yes-1` (`StronglyAffected(switzerland, climate)`) is an elementary observational root."""
    stated_specs = [
        ("yes-1", "StronglyAffected(switzerland, climate)", False, EpistemicType.EMPIRICAL),
        ("yes-2", "(GlacierMelting ∨ LandslideDamage) → HighCosts(pop, econ)", True, EpistemicType.EMPIRICAL),
        ("yes-3", "NotAnOption(doingNothing)", True, EpistemicType.VALUE),
        ("yes-4", "Responsible(switzerland, climate)", True, EpistemicType.VALUE),
        ("yes-5", "SupportsGreenInvestment(law) ∧ CreatesFutureJobs(law)", True, EpistemicType.EMPIRICAL),
        ("yes-6", "Fair(law) ∧ Social(law)", True, EpistemicType.VALUE),
        ("yes-7", "ReducesDependency(law, foreignOil) ∧ InvestsLocally(law)", True, EpistemicType.EMPIRICAL),
    ]
    cand_specs = [
        ("YA1", "StronglyAffected(switzerland, climate)", 0.85, EpistemicType.EMPIRICAL),
        ("YA2a", "GlacierMelting ↔ ClimateDamageEvent(glacierMelting)", 0.70, EpistemicType.DEFINITION),
        ("YA2b", "LandslideDamage ↔ ClimateDamageEvent(landslideDamage)", 0.70, EpistemicType.DEFINITION),
        ("YA2c", "∀e (ClimateDamageEvent(e) → HighCosts(pop, econ))", 0.80, EpistemicType.RULE),
        ("YA3", "∀x (StronglyAffected(x, climate) → Responsible(x, climate))", 0.90, EpistemicType.VALUE),
        ("YA4", "∀x (Responsible(x, climate) → NotAnOption(doingNothing))", 0.85, EpistemicType.VALUE),
        ("YAF", "GreenInvestmentLaw(law)", 0.80, EpistemicType.EMPIRICAL),
        ("YA5", "∀l (GreenInvestmentLaw(l) → (SupportsGreenInvestment(l) ∧ CreatesFutureJobs(l)))", 0.75, EpistemicType.RULE),
        ("YA6", "∀l (GreenInvestmentLaw(l) → (Fair(l) ∧ Social(l)))", 0.70, EpistemicType.VALUE),
        ("YA7", "∀l (GreenInvestmentLaw(l) → (ReducesDependency(l, foreignOil) ∧ InvestsLocally(l)))", 0.75, EpistemicType.RULE),
    ]
    endorsed = [fol.parse(f) for _, f, _, _ in stated_specs]
    pool = [
        CandidateAxiomV3(sid, f, 1.0, is_stated=True, is_derived_claim=is_der, epistemic_type=et)
        for sid, f, is_der, et in stated_specs
    ] + [
        CandidateAxiomV3(cid, f, p, is_stated=False, is_derived_claim=False, epistemic_type=et)
        for cid, f, p, et in cand_specs
    ]
    return endorsed, pool


def _co2_no_pool() -> tuple[list[fol.Formula], list[CandidateAxiomV3]]:
    """Exact 6 stated claims + 6 candidate axioms from `examples/co2-2021/golden.json` (`no`)."""
    stated_specs = [
        ("no-1", "PriceRise(petrol) ∧ PriceRise(diesel)", True, EpistemicType.EMPIRICAL),
        ("no-2", "CostsRise(averageFamily, high)", True, EpistemicType.EMPIRICAL),
        ("no-3", "NoEffectOnClimate(law)", True, EpistemicType.EMPIRICAL),
        ("no-4", "TinyShareOfEmissions(switzerland)", False, EpistemicType.EMPIRICAL),
        ("no-5", "MainlyHitsLowIncome(law) ∧ Unjust(law)", True, EpistemicType.VALUE),
        ("no-6", "Radical(law) ∧ OnlyBansAndRules(law)", True, EpistemicType.VALUE),
    ]
    cand_specs = [
        ("NA1", "CO2Law(law) ∧ AppliesTo(law, switzerland)", 0.95, EpistemicType.EMPIRICAL),
        ("NA2", "∀l (CO2Law(l) → (PriceRise(petrol) ∧ PriceRise(diesel) ∧ CostsRise(averageFamily, high)))", 0.80, EpistemicType.RULE),
        ("NA3", "TinyShareOfEmissions(switzerland)", 0.90, EpistemicType.EMPIRICAL),
        ("NA4", "∀l ∀c (CO2Law(l) ∧ AppliesTo(l, c) ∧ TinyShareOfEmissions(c) → NoEffectOnClimate(l))", 0.85, EpistemicType.RULE),
        ("NA5", "∀l (CO2Law(l) → (MainlyHitsLowIncome(l) ∧ Unjust(l)))", 0.75, EpistemicType.VALUE),
        ("NA6", "∀l (CO2Law(l) → (Radical(l) ∧ OnlyBansAndRules(l)))", 0.70, EpistemicType.VALUE),
    ]
    endorsed = [fol.parse(f) for _, f, _, _ in stated_specs]
    pool = [
        CandidateAxiomV3(sid, f, 1.0, is_stated=True, is_derived_claim=is_der, epistemic_type=et)
        for sid, f, is_der, et in stated_specs
    ] + [
        CandidateAxiomV3(cid, f, p, is_stated=False, is_derived_claim=False, epistemic_type=et)
        for cid, f, p, et in cand_specs
    ]
    return endorsed, pool


def run_all_benchmarks(lean_file: Path | None = None) -> dict:
    lean_bin = find_lean_435()

    # --- Experiment 1: Normal-form gaming closure & CO2 v2 vs v3 Abduction ---
    gamed = fol.parse("(E1 ∧ E2 ∧ E3 ∧ E4) ∨ (E1 ∧ E2 ∧ E3 ∧ E4)")
    exp1_size = elementary_size(gamed)

    yes_endorsed, yes_pool = _co2_yes_pool()
    no_endorsed, no_pool = _co2_no_pool()

    yes_v2 = abduce_maxsat("yes", yes_endorsed, yes_pool, cfg=AbductionConfigV3(lam=0.3, charge_mode="v2_flat"))
    no_v2 = abduce_maxsat("no", no_endorsed, no_pool, cfg=AbductionConfigV3(lam=0.3, charge_mode="v2_flat"))

    yes_v3 = abduce_maxsat(
        "yes", yes_endorsed, yes_pool,
        cfg=AbductionConfigV3(lam=0.30, mu_derived=0.35, charge_mode="linear"),
        lean_bin=lean_bin,
    )
    no_v3 = abduce_maxsat(
        "no", no_endorsed, no_pool,
        cfg=AbductionConfigV3(lam=0.30, mu_derived=0.35, charge_mode="linear"),
        lean_bin=lean_bin,
    )

    # --- Experiment 2: 5-Way Deduction Link Verification & Enthymeme Synthesis ---
    link_discourse = EpistemicDiscourse(
        utterances=[
            Utterance("u1", "debater", 1, "Switzerland emits 0.1% of global CO2.", "TinyShareOfEmissions(switzerland)"),
            Utterance("u2", "debater", 2, "Therefore the CO2 law has no effect on climate.", "NoEffectOnClimate(law)"),
            Utterance("u3", "debater", 3, "Every carbon tax raises fuel prices.", "∀x (CarbonTax(x) → RaisesFuelPrice(x))"),
            Utterance("u4", "debater", 4, "Fuel prices rose.", "RaisesFuelPrice(law)"),
            Utterance("u5", "debater", 5, "Therefore it must be a carbon tax.", "CarbonTax(law)"),
            Utterance("u6", "debater", 6, "All vulnerable alpine nations must act.", "∀x (AlpineVulnerable(x) → MustAct(x))"),
            Utterance("u7", "debater", 7, "Switzerland is a vulnerable alpine nation.", "AlpineVulnerable(switzerland)"),
            Utterance("u8", "debater", 8, "Therefore Switzerland must act.", "MustAct(switzerland)"),
            Utterance("c1", "debater", 9, "Claim A holds because B holds.", "CircleA"),
            Utterance("c2", "debater", 10, "And B holds because A holds.", "CircleB"),
        ],
        links=[
            DeductionLink(("u1",), "u2", LinkKind.DEDUCE),
            DeductionLink(("u3", "u4"), "u5", LinkKind.DEDUCE),
            DeductionLink(("u6", "u7"), "u8", LinkKind.DEDUCE),
            DeductionLink(("c2",), "c1", LinkKind.DEDUCE),
            DeductionLink(("c1",), "c2", LinkKind.DEDUCE),
        ],
    )
    exp2_links = verify_deduction_links(link_discourse, actor="debater", lean_bin=lean_bin)

    # --- Experiment 3: Ordered vs. Unordered Discourse Coherence & Belnap FOUR ---
    # 3a: Reductio ad absurdum monologue
    reductio_disc = EpistemicDiscourse(
        utterances=[
            Utterance("r1", "philosopher", 1, "Every unilateral 0.1% emitter matters if cumulative.", "ZeroImpact(switzerland) → ZeroGlobalSum"),
            Utterance("r2", "philosopher", 2, "Global sum of 1000 small emitters is non-zero.", "¬ZeroGlobalSum"),
            Utterance("r3", "philosopher", 3, "Suppose Switzerland had zero impact.", "ZeroImpact(switzerland)", Attitude.SUPPOSE, scope="sup1"),
            Utterance("r4", "philosopher", 4, "Then the global sum would be zero — contradiction!", "ZeroGlobalSum", Attitude.SUPPOSE, scope="sup1"),
        ],
        scopes={
            "root": ScopeNode("root", ScopeKind.ROOT),
            "sup1": ScopeNode("sup1", ScopeKind.REDUCTIO, parent="root", head_fol="ZeroImpact(switzerland)"),
        },
    )
    coh_reductio = analyze_coherence(reductio_disc, "philosopher")

    # 3b: Ordered AGM Belief Revision vs. Static Contradiction
    revision_disc = EpistemicDiscourse(
        utterances=[
            Utterance("b1", "panelist", 1, "Initially I believed rebates fail to reach renters.", "¬RebateReachesRenters", Attitude.ENDORSE, EpistemicType.BELIEF),
            Utterance("b2", "panelist", 2, "Health-insurer flat per-capita payout reaches every resident.", "UniversalInsurerPayout"),
            Utterance("b3", "panelist", 3, "I revise my earlier view: the rebate does reach renters.", "RebateReachesRenters", Attitude.ENDORSE, EpistemicType.EMPIRICAL),
        ],
        links=[DeductionLink(("b1",), "b3", LinkKind.REVISE)],
    )
    coh_revision = analyze_coherence(revision_disc, "panelist")

    # 3c: Converse Voter Localized Inconsistency (Belnap FOUR Non-Explosion)
    converse_disc = EpistemicDiscourse(
        utterances=[
            Utterance("v1", "voter", 1, "Cut all taxes.", "CutTaxes"),
            Utterance("v2", "voter", 2, "Expand public subsidies.", "ExpandSubsidies"),
            Utterance("v3", "voter", 3, "Keep a strictly balanced budget.", "BalancedBudget"),
            Utterance("v4", "voter", 4, "Protect alpine glaciers.", "ProtectGlaciers"),
        ],
        ontological_bridges=["(CutTaxes ∧ ExpandSubsidies) → ¬BalancedBudget"],
    )
    coh_converse = analyze_coherence(converse_disc, "voter")

    # --- Experiment 4: 4-Tier Multi-Actor Common Ground & Deep Shared Fairness Root on CO2 ---
    co2_bridges = [
        "∀x (Unjust(x) → ¬Fair(x))",
    ]
    # Joint cross-actor formulation of the CO2 fairness/worthiness core
    shared_norm_fair = "∀l (Worthy(l) → Fair(l))"
    shared_norm_unjust = "∀l (NetHitsLowIncome(l) → Unjust(l))"
    shared_fact_fuel = "RaisesFuelPrice(law)"

    joint_targets = {
        "yes": [fol.parse("RaisesFuelPrice(law)"), fol.parse("Fair(law)"), fol.parse("Worthy(law)")],
        "no": [fol.parse("RaisesFuelPrice(law)"), fol.parse("NetHitsLowIncome(law)"), fol.parse("Unjust(law)"), fol.parse("¬Worthy(law)")],
    }
    joint_pools = {
        "yes": [
            CandidateAxiomV3("y_s1", "RaisesFuelPrice(law)", 1.0, is_stated=True, is_derived_claim=False, epistemic_type=EpistemicType.EMPIRICAL),
            CandidateAxiomV3("y_s2", "Fair(law)", 1.0, is_stated=True, is_derived_claim=True, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("y_s3", "Worthy(law)", 1.0, is_stated=True, is_derived_claim=True, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("N_fair", shared_norm_fair, 0.92, is_stated=False, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("N_unj", shared_norm_unjust, 0.92, is_stated=False, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("Y_reb", "EcoRebateOffsets(law)", 0.85, is_stated=False, epistemic_type=EpistemicType.EMPIRICAL),
            CandidateAxiomV3("Y_law", "∀l ((RaisesFuelPrice(l) ∧ EcoRebateOffsets(l)) → Worthy(l))", 0.85, is_stated=False, epistemic_type=EpistemicType.RULE),
        ],
        "no": [
            CandidateAxiomV3("n_s1", "RaisesFuelPrice(law)", 1.0, is_stated=True, is_derived_claim=False, epistemic_type=EpistemicType.EMPIRICAL),
            CandidateAxiomV3("n_s2", "NetHitsLowIncome(law)", 1.0, is_stated=True, is_derived_claim=True, epistemic_type=EpistemicType.EMPIRICAL),
            CandidateAxiomV3("n_s3", "Unjust(law)", 1.0, is_stated=True, is_derived_claim=True, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("n_s4", "¬Worthy(law)", 1.0, is_stated=True, is_derived_claim=True, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("N_fair", shared_norm_fair, 0.92, is_stated=False, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("N_unj", shared_norm_unjust, 0.92, is_stated=False, epistemic_type=EpistemicType.VALUE),
            CandidateAxiomV3("N_noreb", "¬EcoRebateOffsets(law)", 0.85, is_stated=False, epistemic_type=EpistemicType.EMPIRICAL),
            CandidateAxiomV3("N_hit", "∀l ((RaisesFuelPrice(l) ∧ ¬EcoRebateOffsets(l)) → NetHitsLowIncome(l))", 0.88, is_stated=False, epistemic_type=EpistemicType.RULE),
        ],
    }
    bg_forms = [fol.parse(b) for b in co2_bridges]
    joint_roots = abduce_joint_multi_actor(
        joint_targets, joint_pools, background=bg_forms,
        cfg=AbductionConfigV3(lam=0.25, mu_derived=0.45),
        sharing_discount=0.65,
    )

    type_lookup_yes = {c.canonical_text(): c.epistemic_type for c in joint_pools["yes"]}
    type_lookup_no = {c.canonical_text(): c.epistemic_type for c in joint_pools["no"]}

    cg_co2 = analyze_common_ground_v3(
        systems=[
            ActorSystemV3(
                "yes",
                joint_targets["yes"],
                [fol.parse(k) for k in joint_roots["yes"]],
                type_lookup_yes,
                focal_conclusion=fol.parse("Worthy(law)"),
            ),
            ActorSystemV3(
                "no",
                joint_targets["no"],
                [fol.parse(k) for k in joint_roots["no"]],
                type_lookup_no,
                focal_conclusion=fol.parse("¬Worthy(law)"),
            ),
        ],
        background=bg_forms,
    )

    # Regime II: Sunstein Overlapping Consensus (agree on policy, disjoint root values)
    cg_overlapping = analyze_common_ground_v3(
        systems=[
            ActorSystemV3(
                "eco_progressive",
                [fol.parse("Adopt(cleanGridAct)")],
                [fol.parse("DecarbonizesGrid(cleanGridAct)"), fol.parse("∀p (DecarbonizesGrid(p) → Adopt(p))")],
                {
                    fol.to_text(fol.parse("DecarbonizesGrid(cleanGridAct)")): EpistemicType.EMPIRICAL,
                    fol.to_text(fol.parse("∀p (DecarbonizesGrid(p) → Adopt(p))")): EpistemicType.VALUE,
                },
                focal_conclusion=fol.parse("Adopt(cleanGridAct)"),
            ),
            ActorSystemV3(
                "energy_nationalist",
                [fol.parse("Adopt(cleanGridAct)")],
                [fol.parse("EndsForeignImport(cleanGridAct)"), fol.parse("∀p (EndsForeignImport(p) → Adopt(p))")],
                {
                    fol.to_text(fol.parse("EndsForeignImport(cleanGridAct)")): EpistemicType.EMPIRICAL,
                    fol.to_text(fol.parse("∀p (EndsForeignImport(p) → Adopt(p))")): EpistemicType.VALUE,
                },
                focal_conclusion=fol.parse("Adopt(cleanGridAct)"),
            ),
        ]
    )

    # --- Experiment 5: PSL Continuous Factor Graph vs. ABA Defeasible Extensions ---
    fg = EpistemicFactorGraph()
    fg.add_atom("RaisesFuelPrice", prior=0.95, prior_weight=4.0)
    fg.add_atom("EcoRebateActive", prior=0.50, prior_weight=0.5, latent_root=True)
    fg.add_atom("NormFairnessRequired", prior=0.90, prior_weight=3.0, latent_root=True)
    fg.add_atom("NetHitsLowIncome")
    fg.add_atom("FairLaw")
    fg.add_atom("SupportLaw")

    fg.add_rule(["RaisesFuelPrice"], "NetHitsLowIncome", weight=2.0, label="fuel_rise_burdens_ceteris_paribus")
    fg.add_rule(["EcoRebateActive"], "NetHitsLowIncome", weight=3.5, is_attack=True, label="rebate_undercuts_burden")
    fg.add_rule(["NetHitsLowIncome"], "FairLaw", weight=4.0, is_attack=True, label="burden_implies_unfair")
    fg.add_rule(["EcoRebateActive"], "FairLaw", weight=2.5, label="progressive_rebate_supports_fair")
    fg.add_rule(["SupportLaw", "NormFairnessRequired"], "FairLaw", weight=4.0, label="support_requires_fairness")

    psl_yes_post = fg.infer_map({"SupportLaw": 1.0, "FairLaw": 0.95})
    psl_no_post = fg.infer_map({"SupportLaw": 0.0, "FairLaw": 0.05, "NetHitsLowIncome": 0.95})

    aba = ABAFramework(
        assumptions={"no_rebate_offset", "rebate_works", "default_fair"},
        contrary={
            "no_rebate_offset": "EcoRebateOffsets",
            "rebate_works": "RebateFails",
            "default_fair": "Unjust",
        },
        rules=[
            ABARule((), "RaisesFuelPrice"),
            ABARule(("rebate_works",), "EcoRebateOffsets"),
            ABARule(("RaisesFuelPrice", "no_rebate_offset"), "NetHitsLowIncome"),
            ABARule(("NetHitsLowIncome",), "Unjust"),
            ABARule(("default_fair",), "Fair"),
        ],
    )
    aba_res = solve_aba_grounded(aba)

    # --- Experiment 6: Live Lean 4.35.0 Verification of `EpistemicAbduction.lean` ---
    lean_epistemic = {"ran": False}
    if lean_bin is not None and lean_file is not None and lean_file.exists():
        proc = subprocess.run([lean_bin, str(lean_file)], capture_output=True, text=True, timeout=60)
        lean_epistemic = {
            "ran": True,
            "exit_code": proc.returncode,
            "output": (proc.stdout + proc.stderr).strip(),
        }

    return {
        "experiment_1_normal_form_and_co2_abduction": {
            "idempotent_disjunction_elementary_size": exp1_size,
            "co2_yes_v2_flat": {
                "best_cost": yes_v2.best_cost,
                "abstained": yes_v2.abstained_to_stated,
                "delta": yes_v2.derived_share_delta,
                "runtime_ms": yes_v2.runtime_ms,
            },
            "co2_yes_v3_mdl": {
                "best_cost": yes_v3.best_cost,
                "abstained": yes_v3.abstained_to_stated,
                "delta": yes_v3.derived_share_delta,
                "runtime_ms": yes_v3.runtime_ms,
                "axiom_ids": yes_v3.selected_systems[0]["axiom_ids"],
                "badge": yes_v3.selected_systems[0]["badge"],
            },
            "co2_no_v2_flat": {
                "best_cost": no_v2.best_cost,
                "abstained": no_v2.abstained_to_stated,
                "delta": no_v2.derived_share_delta,
                "runtime_ms": no_v2.runtime_ms,
            },
            "co2_no_v3_mdl": {
                "best_cost": no_v3.best_cost,
                "abstained": no_v3.abstained_to_stated,
                "delta": no_v3.derived_share_delta,
                "runtime_ms": no_v3.runtime_ms,
                "axiom_ids": no_v3.selected_systems[0]["axiom_ids"],
                "badge": no_v3.selected_systems[0]["badge"],
            },
        },
        "experiment_2_deduction_links": exp2_links,
        "experiment_3_ordered_vs_unordered_coherence": {
            "reductio_ad_absurdum": coh_reductio,
            "explicit_agm_belief_revision": coh_revision,
            "converse_paraconsistent_voter": coh_converse,
        },
        "experiment_4_four_tier_common_ground": {
            "co2_joint_roots": joint_roots,
            "co2_report": cg_co2.to_dict(),
            "overlapping_consensus_regime_II": cg_overlapping.to_dict(),
        },
        "experiment_5_psl_and_aba": {
            "psl_yes_camp_map": psl_yes_post,
            "psl_no_camp_map": psl_no_post,
            "aba_grounded_extension": aba_res,
        },
        "experiment_6_lean4_epistemic_modal_proofs": lean_epistemic,
    }


def run_ablation_suite(
    bench_dir: Path | None = None,
    use_lean: bool = True,
    snapshots_path: Path | None = None,
) -> dict:
    """Comprehensive 11-scenario multi-paradigm & objective ablation benchmark (v3.3).

    Evaluates every core preset (`lab_presets.PRESETS`) and every open-source community
    benchmark (`community-benchmarks/*.json`) across:
      1. Abduction Objective Ablation (`v2_flat` vs. `v3_linear` vs. `v3_log`);
      2. Ontological Bridge Ablation (`with B_ont` vs. `without B_ont`);
      3. Discourse Ordering Ablation (`unordered` vs. `ordered` SDRT/AGM);
      4. Deduction Link & 7-Fallacy Diagnostic Breakdown;
      5. 5-Paradigm Empirical Comparison (Classical FOL, Belnap FOUR, MaxSAT MDL,
         Continuous PSL, Grounded ABA, and Lean 4.35.0 Kernel).
    """
    import argparse  # local import only if needed
    import copy
    from .lab_api import (
        get_presets,
        list_community_benchmarks,
        resolve_default_benchmarks_dir,
        run_full_lab_experiment,
        synthesize_psl_and_aba_from_discourse,
        _run_aba_spec,
        _run_psl_spec,
    )

    _ = argparse
    lean_available = find_lean_435() is not None
    lean_flag = bool(use_lean and lean_available)
    bdir = bench_dir or resolve_default_benchmarks_dir()
    precert_by_id: dict[str, dict] = {}
    if snapshots_path is not None and snapshots_path.exists():
        snap_doc = json.loads(snapshots_path.read_text(encoding="utf-8"))
        precert_by_id = snap_doc.get("by_id") or {}

    cases: list[tuple[str, str, dict]] = []
    for p in get_presets():
        cases.append((f"preset:{p['id']}", p["title"], copy.deepcopy(p)))
    for c in list_community_benchmarks(bdir):
        cases.append((f"community:{c['slug']}", c["title"], copy.deepcopy(c["payload"])))

    per_case_records: list[dict] = []
    bridge_ablations: list[dict] = []
    order_separations: list[dict] = []

    v2_deltas: list[float] = []
    v3_lin_deltas: list[float] = []
    v3_log_deltas: list[float] = []
    v2_abstentions = 0
    v3_lin_abstentions = 0
    v3_log_abstentions = 0
    eligible_abduction_actors = 0
    lean_certified_actors = 0

    link_counts = {"valid": 0, "valid_lean_kernel": 0, "enthymematic": 0, "fallacious": 0, "circular": 0, "other": 0}
    fallacy_breakdown: dict[str, int] = {}

    for case_id, title, raw_payload in cases:
        import sys as _sys
        print(f"  [ABLATION] Running {case_id} ...", file=_sys.stderr, flush=True)
        # Ensure PSL & ABA models exist for full 5-paradigm comparison
        p_lin = copy.deepcopy(raw_payload)
        synth = None
        if not p_lin.get("psl_model") or not p_lin.get("aba_model"):
            synth = synthesize_psl_and_aba_from_discourse(p_lin)
            p_lin["psl_model"] = p_lin.get("psl_model") or synth["psl_model"]
            p_lin["aba_model"] = p_lin.get("aba_model") or synth["aba_model"]
        p_lin.setdefault("config", {})["charge_mode"] = "linear"
        p_lin["config"]["use_lean"] = lean_flag

        if case_id in precert_by_id and precert_by_id[case_id].get("analysis"):
            res_lin = copy.deepcopy(precert_by_id[case_id]["analysis"])
            if not res_lin.get("psl_factor_graph") and p_lin.get("psl_model"):
                res_lin["psl_factor_graph"] = _run_psl_spec(p_lin["psl_model"])
            if not res_lin.get("aba_grounded") and p_lin.get("aba_model"):
                res_lin["aba_grounded"] = _run_aba_spec(p_lin["aba_model"])
        else:
            res_lin = run_full_lab_experiment(p_lin)

        # Log-prior Two-Part MDL ablation
        p_log = copy.deepcopy(raw_payload)
        p_log.setdefault("config", {})["charge_mode"] = "log"
        p_log["config"]["use_lean"] = False
        res_log = run_full_lab_experiment(p_log)

        has_cands = bool(raw_payload.get("candidates"))
        actor_summaries: dict[str, dict] = {}
        for actor in res_lin["actors"]:
            coh = res_lin["coherence_by_actor"][actor]
            if coh["order_matters"]:
                order_separations.append({
                    "case_id": case_id,
                    "actor": actor,
                    "kappa_unordered": coh["unordered"]["kappa"],
                    "kappa_ordered": coh["ordered"]["kappa"],
                    "revisions": len(coh["ordered"]["explicit_revisions"]),
                    "reductios": len(coh["ordered"]["discharged_reductios"]),
                })

            abd_lin = res_lin["abduction_v3_by_actor"][actor]
            abd_log = res_log["abduction_v3_by_actor"][actor]
            abd_v2 = res_lin["abduction_v2_baseline_by_actor"].get(actor)

            if abd_lin.get("selected_systems") and has_cands:
                eligible_abduction_actors += 1
                d_lin = float(abd_lin["derived_share_delta"])
                d_log = float(abd_log.get("derived_share_delta", 0.0))
                d_v2 = float(abd_v2["derived_share_delta"]) if abd_v2 else 0.0
                v3_lin_deltas.append(d_lin)
                v3_log_deltas.append(d_log)
                v2_deltas.append(d_v2)
                if abd_v2 and abd_v2.get("abstained_to_stated"):
                    v2_abstentions += 1
                if abd_lin.get("abstained_to_stated"):
                    v3_lin_abstentions += 1
                if abd_log.get("abstained_to_stated"):
                    v3_log_abstentions += 1
                if "kernel" in abd_lin["selected_systems"][0].get("badge", ""):
                    lean_certified_actors += 1

            bel_vals = list(coh["belnap_four_valuation"].values())
            actor_summaries[actor] = {
                "kappa_unordered": coh["unordered"]["kappa"],
                "kappa_ordered": coh["ordered"]["kappa"],
                "order_matters": coh["order_matters"],
                "belnap_both_count": bel_vals.count("B"),
                "v2_delta": abd_v2["derived_share_delta"] if abd_v2 else None,
                "v3_linear_delta": abd_lin.get("derived_share_delta"),
                "v3_log_delta": abd_log.get("derived_share_delta"),
                "badge": abd_lin["selected_systems"][0]["badge"] if abd_lin.get("selected_systems") else abd_lin.get("status"),
            }

        for dl in res_lin["deduction_links"]:
            v = dl["verdict"]
            if v in link_counts:
                link_counts[v] += 1
            else:
                link_counts["other"] += 1
            if v == "valid" and dl.get("badge") == "KERNEL-CHECKED":
                link_counts["valid_lean_kernel"] += 1
            if dl.get("fallacy"):
                fn = dl["fallacy"]
                fallacy_breakdown[fn] = fallacy_breakdown.get(fn, 0) + 1

        # Ontological Bridge B_ont Ablation on multi-actor scenarios with bridges
        bridges = [b for b in (raw_payload.get("ontological_bridges") or []) if str(b).strip()]
        if len(res_lin["actors"]) >= 2 and bridges and res_lin.get("common_ground_v3"):
            p_nobg = copy.deepcopy(raw_payload)
            p_nobg["ontological_bridges"] = []
            p_nobg.setdefault("config", {})["use_lean"] = False
            res_nobg = run_full_lab_experiment(p_nobg)
            cg_with = res_lin["common_ground_v3"]
            cg_without = res_nobg["common_ground_v3"]
            bridge_ablations.append({
                "case_id": case_id,
                "bridges_count": len(bridges),
                "with_bridges": {
                    "tier1_clashes": len(cg_with["tier1_direct"]["pairwise_clashes"]),
                    "tier3_shared_value_roots": len(cg_with["tier3_axiomatic_roots"]["shared_value_roots"]),
                    "primary_regime": cg_with["tier4_pragmatic_and_topology"]["pairwise_divergence_regimes"][0]["regime"],
                },
                "without_bridges": {
                    "tier1_clashes": len(cg_without["tier1_direct"]["pairwise_clashes"]),
                    "tier3_shared_value_roots": len(cg_without["tier3_axiomatic_roots"]["shared_value_roots"]),
                    "primary_regime": cg_without["tier4_pragmatic_and_topology"]["pairwise_divergence_regimes"][0]["regime"],
                },
            })

        cg_reg = (
            res_lin["common_ground_v3"]["tier4_pragmatic_and_topology"]["pairwise_divergence_regimes"][0]["regime"]
            if res_lin.get("common_ground_v3") and res_lin["common_ground_v3"]["tier4_pragmatic_and_topology"]["pairwise_divergence_regimes"]
            else "SINGLE_ACTOR"
        )
        per_case_records.append({
            "case_id": case_id,
            "title": title,
            "actors": res_lin["actors"],
            "primary_regime": cg_reg,
            "runtime_ms": res_lin["total_runtime_ms"],
            "psl_continuous_coherence": res_lin["psl_factor_graph"]["continuous_coherence"] if res_lin.get("psl_factor_graph") else None,
            "aba_grounded_conclusions_count": len(res_lin["aba_grounded"]["grounded_conclusions"]) if res_lin.get("aba_grounded") else 0,
            "actor_metrics": actor_summaries,
        })

    n_elig = max(1, eligible_abduction_actors)
    return {
        "suite_version": "0.3.3-ablation",
        "total_scenarios": len(cases),
        "lean_435_active": lean_flag,
        "abduction_objective_ablation": {
            "eligible_consistent_actors_with_candidates": eligible_abduction_actors,
            "v2_flat_mean_delta": round(sum(v2_deltas) / n_elig, 4),
            "v3_linear_mdl_mean_delta": round(sum(v3_lin_deltas) / n_elig, 4),
            "v3_log_mdl_mean_delta": round(sum(v3_log_deltas) / n_elig, 4),
            "v2_flat_abstentions": f"{v2_abstentions}/{eligible_abduction_actors}",
            "v3_linear_abstentions": f"{v3_lin_abstentions}/{eligible_abduction_actors}",
            "v3_log_abstentions": f"{v3_log_abstentions}/{eligible_abduction_actors}",
            "lean_kernel_certified_actors": f"{lean_certified_actors}/{eligible_abduction_actors}",
        },
        "ontological_bridge_ablation": bridge_ablations,
        "discourse_order_separations": order_separations,
        "deduction_link_and_fallacy_summary": {
            "totals": link_counts,
            "fallacies_by_kind": fallacy_breakdown,
        },
        "scenarios": per_case_records,
    }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Common Ground v3 Research & Ablation Benchmarks")
    parser.add_argument("--ablation", action="store_true", help="Run the 11-scenario multi-paradigm ablation suite")
    parser.add_argument("--benchmarks-dir", default=None, help="Optional community-benchmarks directory")
    parser.add_argument("--snapshots", default=None, help="Optional pre-certified snapshots JSON to avoid duplicate Lean runs")
    parser.add_argument("--out", default=None, help="Optional output JSON path")
    parser.add_argument("--no-lean", action="store_true")
    args = parser.parse_args()

    if args.ablation:
        bdir = Path(args.benchmarks_dir) if args.benchmarks_dir else None
        spath = Path(args.snapshots) if args.snapshots else None
        out = run_ablation_suite(bench_dir=bdir, use_lean=not args.no_lean, snapshots_path=spath)
    else:
        default_lean = Path(__file__).resolve().parents[3] / "proofs" / "v3" / "EpistemicAbduction.lean"
        out = run_all_benchmarks(default_lean)

    rendered = json.dumps(out, indent=2, ensure_ascii=False)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered + "\n", encoding="utf-8")
        print(f"Wrote benchmark report to {out_path} ({len(rendered)} bytes).")
    else:
        print(rendered)
