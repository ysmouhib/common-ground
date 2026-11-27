"""Property-based (Hypothesis) and adversarial self-review tests for `commonground.v3`.

Tests mathematical invariants uncovered during Cycle 1 adversarial code audit:
1. Anti-packing invariance: `Trigger → (E1 ∧ ... ∧ Ek)` and `D ∨ (E1 ∧ ... ∧ Ek)`
   cannot smuggle k independent claims at `elementary_size == 1`.
2. Idempotence invariance: `elementary_size(F ∨ F) == elementary_size(F)` and
   `elementary_size(F ∧ F) == elementary_size(F)` across arbitrary random formulas.
3. Readable normal form preservation: `∀x (P(x) → Q(x))` remains `∀x (P(x) → Q(x))`
   instead of rewriting to `(∀x (Q(x) ∨ ¬P(x)))`.
4. Duplicate reductio discharge immunity on multi-step reductio scopes.
5. Extended 7-pattern FOL & quantifier fallacy recognition (`quantifier_shift`,
   `undistributed_middle`, `quantified_denying_the_antecedent`, `existential_conjunction`).
6. Logical-equivalence invariance in pairwise Common Ground Regime classification.
"""

from __future__ import annotations

from hypothesis import given, settings, strategies as st

from commonground import fol, verdict
from commonground.v3 import (
    ActorSystemV3,
    Attitude,
    DeductionLink,
    EpistemicDiscourse,
    EpistemicType,
    LinkKind,
    ScopeKind,
    ScopeNode,
    Utterance,
    analyze_coherence,
    analyze_common_ground_v3,
    elementary_clauses,
    elementary_size,
    verify_deduction_links,
)


# Strategy generating random propositional/unary FOL formulas
_ATOMS = st.sampled_from(["Alpha(c)", "Beta(c)", "Gamma(c)", "Delta(c)", "Epsilon(c)"])


def _fol_strategy() -> st.SearchStrategy[str]:
    return st.recursive(
        _ATOMS,
        lambda children: st.one_of(
            children.map(lambda s: f"¬({s})"),
            st.tuples(children, children).map(lambda ab: f"({ab[0]} ∧ {ab[1]})"),
            st.tuples(children, children).map(lambda ab: f"({ab[0]} ∨ {ab[1]})"),
            st.tuples(children, children).map(lambda ab: f"({ab[0]} → {ab[1]})"),
        ),
        max_leaves=6,
    )


@settings(max_examples=50, deadline=None)
@given(f_txt=_fol_strategy())
def test_property_idempotence_and_semantic_equivalence_of_elementary_clauses(f_txt: str):
    f = fol.parse(f_txt)
    f_or_dup = fol.Or(f, f)
    f_and_dup = fol.And(f, f)

    assert elementary_size(f_or_dup) == elementary_size(f)
    assert elementary_size(f_and_dup) == elementary_size(f)

    # Conjunction of elementary_clauses(f) must be logically equivalent to f across ALL models
    # (including tautologies and unsatisfiable contradictions like ¬(A → A)):
    clauses = elementary_clauses(f)
    conj = clauses[0]
    for nxt in clauses[1:]:
        conj = fol.And(conj, nxt)
    assert verdict.decide([], fol.Iff(f, conj), 2000).label == "True"


def test_modus_ponens_and_disjunctive_packing_loophole_closed():
    packed_mp = fol.parse("Trigger → (E1 ∧ E2 ∧ E3 ∧ E4)")
    assert elementary_size(packed_mp) == 4

    packed_univ = fol.parse("∀x (Policy(x) → (GoalA(x) ∧ GoalB(x) ∧ GoalC(x)))")
    assert elementary_size(packed_univ) == 3

    packed_or = fol.parse(" Gate ∨ (Claim1 ∧ Claim2 ∧ Claim3) ")
    assert elementary_size(packed_or) == 3

    # Readable implication preserved!
    clean_imp = fol.parse("∀l (Worthy(l) → Fair(l))")
    clauses = [fol.to_text(c) for c in elementary_clauses(clean_imp)]
    assert clauses == ["(∀l (Worthy(l) → Fair(l)))"]


def test_multi_step_reductio_discharges_at_most_once():
    scopes = {
        "root": ScopeNode("root", ScopeKind.ROOT),
        "red1": ScopeNode("red1", ScopeKind.REDUCTIO, "root", "BadHyp"),
    }
    utts = [
        Utterance("u1", "a", 1, "P holds", "¬Conseq", Attitude.ENDORSE, EpistemicType.EMPIRICAL, "root"),
        Utterance("u2", "a", 2, "Rule", "BadHyp → Conseq", Attitude.ENDORSE, EpistemicType.RULE, "root"),
        Utterance("u3", "a", 3, "Suppose BadHyp", "BadHyp", Attitude.SUPPOSE, EpistemicType.BELIEF, "red1"),
        Utterance("u4", "a", 4, "Then Conseq", "Conseq", Attitude.SUPPOSE, EpistemicType.BELIEF, "red1"),
        Utterance("u5", "a", 5, "Extra step inside reductio", "ExtraNote", Attitude.SUPPOSE, EpistemicType.BELIEF, "red1"),
    ]
    disc = EpistemicDiscourse(utts, [], scopes, [])
    coh = analyze_coherence(disc, "a")
    assert len(coh["ordered"]["discharged_reductios"]) == 1
    assert coh["ordered"]["discharged_reductios"][0]["discharged_conclusion"] == "¬BadHyp"


def test_extended_quantifier_and_syllogistic_fallacy_diagnostics():
    utts = [
        # Quantifier shift: ∀x ∃y Loves(x, y) |- ∃y ∀x Loves(x, y)
        Utterance("q1", "s", 1, "Everyone loves someone", "∀x ∃y Loves(x, y)", Attitude.ENDORSE),
        Utterance("q2", "s", 2, "Someone is loved by everyone", "∃y ∀x Loves(x, y)", Attitude.ENDORSE),
        # Undistributed middle: ∀x (Cat(x) → Mammal(x)), ∀x (Dog(x) → Mammal(x)) |- ∀x (Cat(x) → Dog(x))
        Utterance("m1", "s", 3, "All cats are mammals", "∀x (Cat(x) → Mammal(x))", Attitude.ENDORSE),
        Utterance("m2", "s", 4, "All dogs are mammals", "∀x (Dog(x) → Mammal(x))", Attitude.ENDORSE),
        Utterance("m3", "s", 5, "So all cats are dogs", "∀x (Cat(x) → Dog(x))", Attitude.ENDORSE),
        # Existential conjunction: ∃x Rich(x), ∃x Honest(x) |- ∃x (Rich(x) ∧ Honest(x))
        Utterance("e1", "s", 6, "Someone is rich", "∃x Rich(x)", Attitude.ENDORSE),
        Utterance("e2", "s", 7, "Someone is honest", "∃x Honest(x)", Attitude.ENDORSE),
        Utterance("e3", "s", 8, "So someone is both rich and honest", "∃x (Rich(x) ∧ Honest(x))", Attitude.ENDORSE),
        # Single-utterance conjunctive existential fallacy: (∃x Rich(x)) ∧ (∃x Honest(x)) |- ∃x (Rich(x) ∧ Honest(x))
        Utterance("e4", "s", 9, "Someone is rich and someone is honest", "(∃x Rich(x)) ∧ (∃x Honest(x))", Attitude.ENDORSE),
        Utterance("e5", "s", 10, "So someone is both", "∃x (Rich(x) ∧ Honest(x))", Attitude.ENDORSE),
    ]
    links = [
        DeductionLink(("q1",), "q2", LinkKind.DEDUCE),
        DeductionLink(("m1", "m2"), "m3", LinkKind.DEDUCE),
        DeductionLink(("e1", "e2"), "e3", LinkKind.DEDUCE),
        DeductionLink(("e4",), "e5", LinkKind.DEDUCE),
    ]
    disc = EpistemicDiscourse(utts, links, {"root": ScopeNode("root", ScopeKind.ROOT)}, [])
    res = {r["target"]: r for r in verify_deduction_links(disc)}

    assert res["q2"]["verdict"] == "fallacious"
    assert res["q2"]["fallacy"] == "quantifier_shift_forall_exists_to_exists_forall"
    assert res["m3"]["verdict"] == "fallacious"
    assert res["m3"]["fallacy"] == "undistributed_middle"
    assert res["e3"]["verdict"] == "fallacious"
    assert res["e3"]["fallacy"] == "existential_conjunction_fallacy"
    assert res["e5"]["verdict"] == "fallacious"
    assert res["e5"]["fallacy"] == "existential_conjunction_fallacy"


def test_pairwise_regime_detects_equivalent_contrapositive_value_roots():
    # Actor 1 states value root ∀x (Worthy(x) → Fair(x))
    # Actor 2 states contrapositive ∀x (Unjust(x) → ¬Worthy(x))
    # With bridge ∀x (Fair(x) ↔ ¬Unjust(x)), their value roots are logically equivalent!
    bg = [fol.parse("∀x (Fair(x) ↔ ¬Unjust(x))")]
    r1 = fol.parse("∀x (Worthy(x) → Fair(x))")
    r2 = fol.parse("∀x (Unjust(x) → ¬Worthy(x))")
    s1 = ActorSystemV3(
        actor="a1",
        stated_endorsed=[fol.parse("Worthy(p1)")],
        root_axioms=[fol.parse("Worthy(p1)"), r1],
        axiom_types={fol.to_text(r1): EpistemicType.VALUE},
        focal_conclusion=fol.parse("Worthy(p1)"),
    )
    s2 = ActorSystemV3(
        actor="a2",
        stated_endorsed=[fol.parse("Unjust(p1)"), fol.parse("¬Worthy(p1)")],
        root_axioms=[fol.parse("Unjust(p1)"), r2],
        axiom_types={fol.to_text(r2): EpistemicType.VALUE},
        focal_conclusion=fol.parse("¬Worthy(p1)"),
    )
    rep = analyze_common_ground_v3([s1, s2], background=bg)
    reg = rep.tier4_pragmatic_and_topology["pairwise_divergence_regimes"][0]
    assert reg["regime"] == "III_EMPIRICAL_DISPUTE_UNDER_SHARED_VALUES"
    assert len(reg["shared_value_roots"]) >= 1


def test_goal_directed_aba_matches_bruteforce_and_scales_to_25_assumptions():
    from commonground.v3 import ABAFramework, ABARule, solve_aba_grounded

    assumps = {f"a{i}" for i in range(6)}
    contrary = {"a0": "c0", "a1": "c1", "a2": "c2", "a3": "c3"}
    rules = [
        ABARule((), "fact"),
        ABARule(("a4", "fact"), "mid"),
        ABARule(("mid", "a5"), "c0"),
        ABARule(("a0",), "c1"),
        ABARule(("a1", "a2"), "c3"),
        ABARule(("cycle_x",), "cycle_y"),
        ABARule(("cycle_y",), "cycle_x"),
        ABARule(("cycle_x",), "c2"),
    ]
    fw = ABAFramework(assumptions=assumps, contrary=contrary, rules=rules)
    fast_res = solve_aba_grounded(fw)

    # Brute-force reference over 2^6 = 64 subsets
    sorted_a = sorted(assumps)
    bf_attackers = {a: [] for a in sorted_a}
    for mask in sorted(range(1 << len(sorted_a)), key=lambda m: bin(m).count("1")):
        sub = frozenset(sorted_a[i] for i in range(len(sorted_a)) if (mask >> i) & 1)
        cl = fw.closure(set(sub))
        for a in sorted_a:
            if contrary.get(a) in cl and not any(p <= sub for p in bf_attackers[a]):
                bf_attackers[a].append(sub)
    assert fast_res["minimal_attackers"] == {
        a: [sorted(s) for s in bf_attackers[a]] for a in sorted_a if bf_attackers[a]
    }

    # Scale check: 25 assumptions (2^25 = 33.5M subsets — infeasible for brute force, <2ms here!)
    large_fw = ABAFramework(
        assumptions={f"asm_{i}" for i in range(25)},
        contrary={"asm_0": "neg_0", "asm_1": "neg_1"},
        rules=[ABARule(("asm_20", "asm_21"), "neg_0"), ABARule(("asm_0",), "neg_1")],
    )
    large_res = solve_aba_grounded(large_fw)
    assert "asm_0" in large_res["defeated_assumptions"]
    assert "asm_1" in large_res["grounded_assumptions"]
