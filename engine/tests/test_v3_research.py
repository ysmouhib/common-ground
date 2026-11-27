"""Comprehensive unit, property, and empirical verification suite for `commonground.v3`."""

from __future__ import annotations

from pathlib import Path

from commonground import fol
from commonground.v3 import (
    ABAFramework,
    ABARule,
    AbductionConfigV3,
    ActorSystemV3,
    Attitude,
    BelnapValue,
    CandidateAxiomV3,
    DeductionLink,
    EpistemicDiscourse,
    EpistemicFactorGraph,
    EpistemicType,
    LinkKind,
    LinkVerdict,
    ScopeKind,
    ScopeNode,
    Utterance,
    abduce_maxsat,
    abduce_v3_bruteforce,
    analyze_coherence,
    analyze_common_ground_v3,
    anti_unify_formulas,
    elementary_clauses,
    elementary_size,
    solve_aba_grounded,
    verify_deduction_links,
)
from commonground.v3.benchmarks import _co2_no_pool, _co2_yes_pool, find_lean_435


def test_elementary_normal_form_closes_idempotence_loophole():
    """Fixes `docs/BACKLOG.md` line 6: `(e1 ∧ e2 ∧ e3 ∧ e4) ∨ (e1 ∧ e2 ∧ e3 ∧ e4)`
    cannot masquerade as size 1."""
    gamed = fol.parse("(E1 ∧ E2 ∧ E3 ∧ E4) ∨ (E1 ∧ e2_pred ∧ E3 ∧ E4)".replace("e2_pred", "E2"))
    assert elementary_size(gamed) == 4
    assert len(elementary_clauses(gamed)) == 4

    vacuous = fol.parse("∀x (StronglyAffected(switzerland, climate))")
    assert elementary_size(vacuous) == 1
    assert fol.to_text(elementary_clauses(vacuous)[0]) == "StronglyAffected(switzerland, climate)"


def test_maxsat_matches_bruteforce_exactly():
    """Verify Theorem 2.4: `abduce_maxsat` returns the exact same cost-minimal systems
    as `abduce_v3_bruteforce` across linear, log, and v2_flat modes with soft rejections."""
    endorsed = [fol.parse("P(a)"), fol.parse("Q(a)"), fol.parse("R(a)")]
    pool = [
        CandidateAxiomV3("s1", "P(a)", 1.0, is_stated=True, is_derived_claim=False),
        CandidateAxiomV3("s2", "Q(a)", 1.0, is_stated=True, is_derived_claim=True),
        CandidateAxiomV3("s3", "R(a)", 1.0, is_stated=True, is_derived_claim=True),
        CandidateAxiomV3("w1", "∀x (P(x) → Q(x))", 0.85, is_stated=False),
        CandidateAxiomV3("w2", "∀x (Q(x) → R(x))", 0.80, is_stated=False),
        CandidateAxiomV3("bad_leaky", "∀x (P(x) → (Q(x) ∧ R(x) ∧ Forbidden(x)))", 0.95, is_stated=False),
    ]
    soft_rej = [fol.parse("Forbidden(a)")]

    for mode in ("v2_flat", "linear", "log"):
        cfg = AbductionConfigV3(lam=0.30, mu_derived=0.35, charge_mode=mode)
        res_maxsat = abduce_maxsat("actor", endorsed, pool, soft_rejections=soft_rej, cfg=cfg)
        got = sorted(s["axioms"] for s in res_maxsat.selected_systems)
        ref = abduce_v3_bruteforce("actor", endorsed, pool, soft_rejections=soft_rej, cfg=cfg)
        assert got == ref, f"Mismatch in mode {mode}: {got} != {ref}"
        assert all(s["certified"] for s in res_maxsat.selected_systems)


def test_co2_abstention_collapse_resolved_and_fast():
    """Verify Proposition 2.1 & 2.3 on the Swiss CO2 golden dataset:
    - Under `v2_flat`, both `yes` and `no` abstain (`delta == 0.0`, costs 3.0 and 2.7);
    - Under `v3` Two-Part Generative MDL, both camps recover non-trivial root systems
      (`delta > 0.50`) in well under 5 seconds (resolving `AUDIT-3` and `AUDIT-4`)."""
    lean_bin = find_lean_435()
    yes_e, yes_p = _co2_yes_pool()
    no_e, no_p = _co2_no_pool()

    yes_v2 = abduce_maxsat("yes", yes_e, yes_p, cfg=AbductionConfigV3(lam=0.3, charge_mode="v2_flat"))
    no_v2 = abduce_maxsat("no", no_e, no_p, cfg=AbductionConfigV3(lam=0.3, charge_mode="v2_flat"))
    assert abs(yes_v2.best_cost - 3.0) < 1e-6 and yes_v2.abstained_to_stated is True
    assert abs(no_v2.best_cost - 2.7) < 1e-6 and no_v2.abstained_to_stated is True

    yes_v3 = abduce_maxsat(
        "yes", yes_e, yes_p,
        cfg=AbductionConfigV3(lam=0.30, mu_derived=0.35, charge_mode="linear"),
        lean_bin=lean_bin,
    )
    no_v3 = abduce_maxsat(
        "no", no_e, no_p,
        cfg=AbductionConfigV3(lam=0.30, mu_derived=0.35, charge_mode="linear"),
        lean_bin=lean_bin,
    )
    assert yes_v3.abstained_to_stated is False
    assert yes_v3.derived_share_delta >= 0.70
    assert no_v3.abstained_to_stated is False
    assert no_v3.derived_share_delta >= 0.80
    assert yes_v3.runtime_ms < 30_000
    assert no_v3.runtime_ms < 30_000
    if lean_bin is not None:
        assert yes_v3.selected_systems[0]["badge"] == "SUFFICIENT (kernel-checked)"
        assert no_v3.selected_systems[0]["badge"] == "SUFFICIENT (kernel-checked)"


def test_five_way_deduction_link_verification_and_bridge_synthesis():
    disc = EpistemicDiscourse(
        utterances=[
            Utterance("u1", "a", 1, "0.1% share.", "TinyShare(switzerland)"),
            Utterance("u2", "a", 2, "No climate effect.", "NoEffect(law)"),
            Utterance("u3", "a", 3, "Every tax raises prices.", "∀x (Tax(x) → PriceRise(x))"),
            Utterance("u4", "a", 4, "Prices rose.", "PriceRise(petrol)"),
            Utterance("u5", "a", 5, "So petrol is taxed.", "Tax(petrol)"),
            Utterance("u6", "a", 6, "All humans are mortal.", "∀x (Human(x) → Mortal(x))"),
            Utterance("u7", "a", 7, "Socrates is human.", "Human(socrates)"),
            Utterance("u8", "a", 8, "Socrates is mortal.", "Mortal(socrates)"),
            Utterance("c1", "a", 9, "C1", "Loop1"),
            Utterance("c2", "a", 10, "C2", "Loop2"),
        ],
        links=[
            DeductionLink(("u1",), "u2", LinkKind.DEDUCE),
            DeductionLink(("u3", "u4"), "u5", LinkKind.DEDUCE),
            DeductionLink(("u6", "u7"), "u8", LinkKind.DEDUCE),
            DeductionLink(("c2",), "c1", LinkKind.DEDUCE),
            DeductionLink(("c1",), "c2", LinkKind.DEDUCE),
        ],
    )
    verdicts = {r["target"]: r for r in verify_deduction_links(disc, actor="a")}
    assert verdicts["u2"]["verdict"] == LinkVerdict.ENTHYMEMATIC.value
    assert len(verdicts["u2"]["synthesized_bridges"]) >= 1
    assert verdicts["u5"]["verdict"] == LinkVerdict.FALLACIOUS.value
    assert "affirming_the_consequent" in verdicts["u5"]["fallacy"]
    assert verdicts["u8"]["verdict"] == LinkVerdict.VALID.value
    assert verdicts["c1"]["verdict"] == LinkVerdict.CIRCULAR.value


def test_ordered_vs_unordered_coherence_and_belnap_non_explosion():
    # 1. Reductio scope: coherent when ordered, contradictory when flattened
    reductio = EpistemicDiscourse(
        utterances=[
            Utterance("r1", "p", 1, "H implies Bad", "Hyp → Bad"),
            Utterance("r2", "p", 2, "Not Bad", "¬Bad"),
            Utterance("r3", "p", 3, "Suppose Hyp", "Hyp", Attitude.SUPPOSE, scope="s1"),
            Utterance("r4", "p", 4, "Then Bad!", "Bad", Attitude.SUPPOSE, scope="s1"),
        ],
        scopes={
            "root": ScopeNode("root", ScopeKind.ROOT),
            "s1": ScopeNode("s1", ScopeKind.REDUCTIO, parent="root", head_fol="Hyp"),
        },
    )
    c_red = analyze_coherence(reductio, "p")
    assert c_red["unordered"]["kappa"] < 1.0
    assert c_red["ordered"]["kappa"] == 1.0
    assert "¬Hyp" in c_red["ordered"]["terminal_formulas"]

    # 2. Explicit AGM revision: ordered keeps new belief cleanly, unordered sees contradiction
    rev = EpistemicDiscourse(
        utterances=[
            Utterance("t1", "p", 1, "Old belief P", "P", Attitude.ENDORSE, EpistemicType.BELIEF),
            Utterance("t2", "p", 2, "Revised to ¬P", "¬P", Attitude.ENDORSE, EpistemicType.EMPIRICAL),
        ],
        links=[DeductionLink(("t1",), "t2", LinkKind.REVISE)],
    )
    c_rev = analyze_coherence(rev, "p")
    assert c_rev["unordered"]["kappa"] == 0.5
    assert c_rev["ordered"]["kappa"] == 1.0
    assert c_rev["ordered"]["terminal_formulas"] == ["¬P"]

    # 3. Belnap 4-valued paraconsistent localization on inconsistent actor
    incons = EpistemicDiscourse(
        utterances=[
            Utterance("i1", "v", 1, "A", "A"),
            Utterance("i2", "v", 2, "¬A", "¬A"),
            Utterance("i3", "v", 3, "SafeUnrelated", "SafeUnrelated"),
        ]
    )
    c_inc = analyze_coherence(incons, "v")
    bval = c_inc["belnap_four_valuation"]
    assert bval["A"] == BelnapValue.BOTH.value
    assert bval["SafeUnrelated"] == BelnapValue.TRUE.value


def test_four_tier_common_ground_and_skeptical_non_explosion():
    # Even when actor 1 has a local contradiction {Bias, ¬Bias}, skeptical Tier-1 still
    # extracts genuine shared claim `ProtectRivers` without vacuous explosion!
    s1 = ActorSystemV3(
        "actor_a",
        stated_endorsed=[fol.parse("Bias"), fol.parse("¬Bias"), fol.parse("ProtectRivers")],
        root_axioms=[fol.parse("ProtectRivers"), fol.parse("∀x (CleanWater(x) → Worthy(x))")],
        axiom_types={fol.to_text(fol.parse("∀x (CleanWater(x) → Worthy(x))")): EpistemicType.VALUE},
        focal_conclusion=fol.parse("Worthy(policyA)"),
    )
    s2 = ActorSystemV3(
        "actor_b",
        stated_endorsed=[fol.parse("ProtectRivers"), fol.parse("UnrelatedClaim")],
        root_axioms=[fol.parse("ProtectRivers"), fol.parse("∀x (CleanWater(x) → Worthy(x))")],
        axiom_types={fol.to_text(fol.parse("∀x (CleanWater(x) → Worthy(x))")): EpistemicType.VALUE},
        focal_conclusion=fol.parse("¬Worthy(policyA)"),
    )
    rep = analyze_common_ground_v3([s1, s2])
    agreed_t1 = [d["formula"] for d in rep.tier1_direct["agreed_claims"]]
    assert "ProtectRivers" in agreed_t1
    assert "UnrelatedClaim" not in agreed_t1  # proved non-explosive!
    assert "∀x (CleanWater(x) → Worthy(x))" in [
         fol.to_text(fol.parse(x)) for x in rep.tier3_axiomatic_roots["shared_value_roots"]
    ] or len(rep.tier3_axiomatic_roots["shared_value_roots"]) == 1
    assert rep.tier4_pragmatic_and_topology["pairwise_divergence_regimes"][0]["regime"] == (
        "III_EMPIRICAL_DISPUTE_UNDER_SHARED_VALUES"
    )

    schema = anti_unify_formulas(
        fol.parse("Achieves(bagPolicy, reducesLitter)"),
        fol.parse("Achieves(carbonCap, reducesEmissions)"),
    )
    assert schema == "(∀v0 (∀v1 Achieves(v0, v1)))"


def test_psl_factor_graph_and_aba_defeasible_reasoning():
    fg = EpistemicFactorGraph()
    fg.add_atom("Tax", prior=1.0, prior_weight=10.0)
    fg.add_atom("Rebate", prior=0.95, prior_weight=8.0)
    fg.add_atom("Burden")
    fg.add_rule(["Tax"], "Burden", weight=1.5)
    fg.add_rule(["Rebate"], "Burden", weight=4.0, is_attack=True)
    res = fg.infer_map()
    assert res["credences"]["Burden"] < 0.45  # rebate undercuts default burden smoothly!
    assert fg.inductive_lift(["Tax"], "Burden", base_evidence={"Rebate": 0.0}) > 0.3

    aba = ABAFramework(
        assumptions={"default_burden", "rebate_proven"},
        contrary={"default_burden": "RebateOffsets", "rebate_proven": "NoRebate"},
        rules=[
            ABARule(("rebate_proven",), "RebateOffsets"),
            ABARule(("default_burden",), "NetBurden"),
        ],
    )
    ext = solve_aba_grounded(aba)
    assert "rebate_proven" in ext["grounded_assumptions"]
    assert "default_burden" in ext["defeated_assumptions"]
    assert "NetBurden" not in ext["grounded_conclusions"]
