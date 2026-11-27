"""4-Tier Multi-Actor Common Ground, Joint Cross-Actor Abduction, First-Order
Anti-Unification, and Divergence Topology Engine.

Implements Section 4 and Theorem 4.2 of `docs/research_v3/02_FORMAL_THEORY_V3.md`:
- Tier 1 (`direct`): Surface explicit consensus & polarity clashes modulo B_ont,
  using skeptical MSS-intersection fallback when an actor has kappa < 1 (preventing
  classical vacuous explosion).
- Tier 2 (`deductive`): Non-trivial consequences in the shared conceptual signature
  entailed by every actor's root basis R_a* U B_ont (and not by B_ont alone).
- Tier 3 (`axiomatic_roots`): Joint multi-actor MaxSAT root factorization with
  Hobbs cross-actor sharing bonus, decomposing Value roots vs. Empirical/Rule roots,
  plus syntactic First-Order Anti-Unification of structural axiom schemas.
- Tier 4 (`pragmatic_and_topology`): Turn-ordered Stalnaker presupposition/assertion
  accommodation (`ACCOMMODATED — NOT PROVED`) and Theorem 4.2 regime classification.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

from .. import argmap, fol, verdict
from ..fol import (
    And,
    Const,
    Eq,
    Exists,
    Fn,
    Forall,
    Formula,
    Iff,
    Implies,
    Not,
    Or,
    Pred,
    Term,
    Var,
    Xor,
)
from .abduce_v3 import AbductionConfigV3, CandidateAxiomV3, _axiom_unit_cost, _deduplicate_pool
from .discourse import Attitude, EpistemicDiscourse, EpistemicType, elementary_clauses

_SCALE = 10_000


@dataclass
class ActorSystemV3:
    actor: str
    stated_endorsed: list[Formula]
    root_axioms: list[Formula]
    axiom_types: dict[str, EpistemicType] = field(default_factory=dict)
    focal_conclusion: Formula | None = None  # e.g. Worthy(law) or ¬Worthy(law)


@dataclass
class CommonGroundReportV3:
    actors: list[str]
    tier1_direct: dict
    tier2_deductive: dict
    tier3_axiomatic_roots: dict
    tier4_pragmatic_and_topology: dict

    def to_dict(self) -> dict:
        return {
            "actors": self.actors,
            "tier1_direct": self.tier1_direct,
            "tier2_deductive": self.tier2_deductive,
            "tier3_axiomatic_roots": self.tier3_axiomatic_roots,
            "tier4_pragmatic_and_topology": self.tier4_pragmatic_and_topology,
        }


# ---------------------------------------------------------------------------
# First-Order Anti-Unification (Plotkin-style Least General Generalization)
# ---------------------------------------------------------------------------


def _anti_unify_terms(
    t1: Term,
    t2: Term,
    subst_map: dict[tuple[str, str], str],
) -> Term:
    if t1 == t2:
        return t1
    if isinstance(t1, Fn) and isinstance(t2, Fn) and t1.name == t2.name and len(t1.args) == len(t2.args):
        return Fn(t1.name, tuple(_anti_unify_terms(a, b, subst_map) for a, b in zip(t1.args, t2.args)))
    key = (fol.term_text(t1), fol.term_text(t2))
    if key not in subst_map:
        subst_map[key] = f"v{len(subst_map)}"
    return Var(subst_map[key])


def anti_unify_formulas(f1: Formula, f2: Formula) -> str | None:
    """Compute syntactic first-order anti-unification (least general generalization)
    when two formulas share logical skeleton and predicate symbols over differing terms.

    Returns a universally closed schema text, or `None` if skeletons/predicates differ.
    """
    subst_map: dict[tuple[str, str], str] = {}

    def walk(a: Formula, b: Formula) -> Formula | None:
        if type(a) is not type(b):
            return None
        if isinstance(a, Pred) and isinstance(b, Pred):
            if a.name != b.name or len(a.args) != len(b.args):
                return None
            return Pred(a.name, tuple(_anti_unify_terms(x, y, subst_map) for x, y in zip(a.args, b.args)))
        if isinstance(a, Eq) and isinstance(b, Eq):
            return Eq(_anti_unify_terms(a.left, b.left, subst_map), _anti_unify_terms(a.right, b.right, subst_map))
        if isinstance(a, Not) and isinstance(b, Not):
            inner = walk(a.body, b.body)
            return Not(inner) if inner is not None else None
        if isinstance(a, (And, Or, Implies, Iff, Xor)) and isinstance(b, (And, Or, Implies, Iff, Xor)):
            l = walk(a.left, b.left)
            r = walk(a.right, b.right)
            if l is None or r is None:
                return None
            return type(a)(l, r)
        if isinstance(a, (Forall, Exists)) and isinstance(b, (Forall, Exists)):
            # Alpha-normalize bound variable before anti-unifying body
            fresh = f"q{len(subst_map)}"
            b1 = _alpha_rename(a.body, a.var, fresh)
            b2 = _alpha_rename(b.body, b.var, fresh)
            inner = walk(b1, b2)
            return type(a)(fresh, inner) if inner is not None else None
        return None

    core = walk(f1, f2)
    if core is None:
        return None
    for vname in reversed(list(subst_map.values())):
        core = Forall(vname, core)
    return fol.to_text(core)


def _alpha_rename(f: Formula, old_var: str, new_var: str) -> Formula:
    def rt(t: Term) -> Term:
        if isinstance(t, Var) and t.name == old_var:
            return Var(new_var)
        if isinstance(t, Fn):
            return Fn(t.name, tuple(rt(a) for a in t.args))
        return t

    if isinstance(f, Pred):
        return Pred(f.name, tuple(rt(a) for a in f.args))
    if isinstance(f, Eq):
        return Eq(rt(f.left), rt(f.right))
    if isinstance(f, Not):
        return Not(_alpha_rename(f.body, old_var, new_var))
    if isinstance(f, (And, Or, Implies, Iff, Xor)):
        return type(f)(_alpha_rename(f.left, old_var, new_var), _alpha_rename(f.right, old_var, new_var))
    if isinstance(f, (Forall, Exists)):
        if f.var == old_var:
            return f
        return type(f)(f.var, _alpha_rename(f.body, old_var, new_var))
    return f


# ---------------------------------------------------------------------------
# Skeptical (Non-Explosive) Entailment Helper
# ---------------------------------------------------------------------------


def _fast_entails_from_consistent(base_with_bg: list[Formula], goal: Formula, timeout_ms: int = 3000) -> bool:
    """Exact entailment check when `base_with_bg` is already known to be satisfiable:
    avoids `verdict.decide`'s 3 extra solver/countermodel-extraction passes on non-entailments."""
    return verdict.satisfiable(base_with_bg + [Not(goal)], timeout_ms).status == "unsat"


def _equiv_mod_bg(f1: Formula, f2: Formula, bg: list[Formula], timeout_ms: int = 3000) -> bool:
    """Exact logical equivalence `bg |= (f1 <-> f2)` in a single UNSAT check."""
    return verdict.satisfiable(bg + [Not(Iff(f1, f2))], timeout_ms).status == "unsat"


def _skeptical_entails(
    premises: list[Formula],
    goal: Formula,
    bg: list[Formula],
    timeout_ms: int = 3000,
    known_base_sat: str | None = None,
) -> tuple[bool, str]:
    """Check whether `premises U bg` skeptically entails `goal` without vacuous explosion."""
    status = known_base_sat or verdict.satisfiable(premises + bg, timeout_ms).status
    if status == "sat":
        return _fast_entails_from_consistent(premises + bg, goal, timeout_ms), "consistent_base"
    if status == "unknown":
        return False, "pending"

    # Paraconsistent / skeptical fallback over maximal consistent subsets
    texts = sorted({fol.to_text(p) for p in premises})
    by_t = {t: fol.parse(t) for t in texts}

    def oracle(sub: frozenset) -> bool | None:
        ans = verdict.satisfiable([by_t[t] for t in sorted(sub)] + bg, timeout_ms)
        return {"sat": True, "unsat": False}.get(ans.status)

    _, msses = argmap.enumerate_mus_mss(texts, oracle, 2000)
    if not msses:
        return False, "background_inconsistent"
    holds_in_all = all(
        _fast_entails_from_consistent([by_t[t] for t in sorted(mss)] + bg, goal, timeout_ms)
        for mss in msses
    )
    return holds_in_all, f"skeptical_mss({len(msses)}_subsets)"


# ---------------------------------------------------------------------------
# Joint Multi-Actor Abduction with Hobbs Cross-Actor Sharing Bonus
# ---------------------------------------------------------------------------


def abduce_joint_multi_actor(
    actor_targets: dict[str, list[Formula]],
    actor_pools: dict[str, list[CandidateAxiomV3]],
    background: list[Formula] | None = None,
    cfg: AbductionConfigV3 | None = None,
    sharing_discount: float = 0.65,
) -> dict[str, list[str]]:
    """Joint cross-actor Weighted MaxSAT abduction (Definition 4.1 Tier 3).

    When an unstated candidate axiom `alpha` appears in multiple actors' pools (a candidate
    shared foundational principle), paying its prior complexity once globally rather than
    independently per actor (Hobbs factoring across speakers, controlled by `sharing_discount`
    in (0, 1]) breaks symmetry in favor of genuine shared latent root axioms whenever both
    actors' claims are validly explained by `alpha`!
    """
    cfg = cfg or AbductionConfigV3()
    bg = list(background or [])
    actors = list(actor_targets.keys())

    dedup_pools = {a: _deduplicate_pool(actor_pools[a]) for a in actors}
    wcnf = WCNF()
    next_var = 1

    actor_vars: dict[tuple[str, str], int] = {}
    for a in actors:
        for k in sorted(dedup_pools[a]):
            actor_vars[(a, k)] = next_var
            next_var += 1

    # Encode per-actor consistency & sufficiency constraints
    for a in actors:
        pool_map = dedup_pools[a]
        keys = sorted(pool_map.keys())
        f_map = {k: pool_map[k].formula() for k in keys}

        def sat_oracle(sub: frozenset, fm=f_map) -> bool | None:
            ans = verdict.satisfiable([fm[t] for t in sorted(sub)] + bg, cfg.timeout_ms)
            return {"sat": True, "unsat": False}.get(ans.status)

        muses, _ = argmap.enumerate_mus_mss(keys, sat_oracle, 2000)
        for m in muses:
            if m:
                wcnf.append([-actor_vars[(a, k)] for k in m])

        for goal in actor_targets[a]:
            if verdict.decide(bg, goal, cfg.timeout_ms).label == "True":
                continue

            def g_oracle(sub: frozenset, fm=f_map, g=goal) -> bool | None:
                ans = verdict.satisfiable([fm[t] for t in sorted(sub)] + bg + [Not(g)], cfg.timeout_ms)
                return {"sat": True, "unsat": False}.get(ans.status)

            cand_m, _ = argmap.enumerate_mus_mss(keys, g_oracle, 2000)
            justs = [sorted(m) for m in cand_m if sat_oracle(m)]
            y_vars: list[int] = []
            for j_set in justs:
                yv = next_var
                next_var += 1
                y_vars.append(yv)
                for k in j_set:
                    wcnf.append([-yv, actor_vars[(a, k)]])
                wcnf.append([yv] + [-actor_vars[(a, k)] for k in j_set])
            if y_vars:
                wcnf.append(y_vars)

    # Identify unstated candidates present in >= 2 actors' pools for Hobbs factoring
    all_unstated_keys: dict[str, list[str]] = {}
    for a in actors:
        for k, item in dedup_pools[a].items():
            if not item.is_stated:
                all_unstated_keys.setdefault(k, []).append(a)

    for a in actors:
        for k, item in dedup_pools[a].items():
            full_c = _axiom_unit_cost(item, cfg)
            holders = all_unstated_keys.get(k, [])
            if not item.is_stated and len(holders) >= 2:
                # Split into local pointer charge + shared global activation variable
                local_charge = full_c * (1.0 - sharing_discount)
                wcnf.append([-actor_vars[(a, k)]], weight=max(1, int(round(local_charge * _SCALE))))
            else:
                wcnf.append([-actor_vars[(a, k)]], weight=max(1, int(round(full_c * _SCALE))))

    for k, holders in all_unstated_keys.items():
        if len(holders) >= 2:
            # Shared global activation variable g_k: actor_vars[(a, k)] -> g_k
            gk = next_var
            next_var += 1
            for a in holders:
                wcnf.append([-actor_vars[(a, k)], gk])
            rep_item = dedup_pools[holders[0]][k]
            shared_charge = _axiom_unit_cost(rep_item, cfg) * sharing_discount
            wcnf.append([-gk], weight=max(1, int(round(shared_charge * _SCALE))))

    with RC2(wcnf) as rc2:
        model = rc2.compute()
        if model is None:
            return {a: [] for a in actors}
        pos = {lit for lit in model if lit > 0}
        return {
            a: sorted(k for k in dedup_pools[a] if actor_vars[(a, k)] in pos)
            for a in actors
        }


# ---------------------------------------------------------------------------
# Full 4-Tier Multi-Actor Common Ground Analysis
# ---------------------------------------------------------------------------


def analyze_common_ground_v3(
    systems: list[ActorSystemV3],
    background: list[Formula] | None = None,
    discourse: EpistemicDiscourse | None = None,
    extra_probe_claims: list[Formula] | None = None,
    timeout_ms: int = 3000,
) -> CommonGroundReportV3:
    """Compute the 4-Tier Multi-Actor Common Ground & Divergence Topology (Section 4)."""
    if len(systems) < 2:
        raise ValueError("Common ground analysis requires at least 2 actors")
    bg = list(background or [])
    actors = [s.actor for s in systems]

    # --- TIER 1: Direct Surface Consensus & Clashes modulo B_ont ---
    stated_pool_map: dict[str, tuple[str, Formula]] = {}
    for s in systems:
        for f in s.stated_endorsed:
            for elem in elementary_clauses(f):
                txt = fol.to_text(elem)
                stated_pool_map.setdefault(txt, (s.actor, elem))
            full_txt = fol.to_text(f)
            stated_pool_map.setdefault(full_txt, (s.actor, f))

    bg_is_sat = verdict.satisfiable(bg, timeout_ms).status == "sat" if bg else True
    stated_sat_by_actor = {
        s.actor: verdict.satisfiable(s.stated_endorsed + bg, timeout_ms).status
        for s in systems
    }
    roots_sat_by_actor = {
        s.actor: verdict.satisfiable(s.root_axioms + bg, timeout_ms).status
        for s in systems
    }

    direct_agreed: list[dict] = []
    for txt, (origin, form) in sorted(stated_pool_map.items()):
        # Exclude trivial tautologies already entailed by B_ont alone
        if bg_is_sat and _fast_entails_from_consistent(bg, form, timeout_ms):
            continue
        modes: dict[str, str] = {}
        ok = True
        for s in systems:
            holds, mode = _skeptical_entails(
                s.stated_endorsed, form, bg, timeout_ms, known_base_sat=stated_sat_by_actor[s.actor]
            )
            modes[s.actor] = mode
            if not holds:
                ok = False
                break
        if ok:
            direct_agreed.append({"formula": txt, "origin": origin, "evaluation_mode": modes})

    # Direct pairwise polarity clashes modulo B_ont
    direct_clashes: list[dict] = []
    for i in range(len(systems)):
        for j in range(i + 1, len(systems)):
            sa, sb = systems[i], systems[j]
            clauses_a = [c for f in sa.stated_endorsed for c in elementary_clauses(f)]
            clauses_b = [c for f in sb.stated_endorsed for c in elementary_clauses(f)]
            seen_pairs: set[tuple[str, str]] = set()
            for ca in clauses_a:
                for cb in clauses_b:
                    ta, tb = fol.to_text(ca), fol.to_text(cb)
                    if (ta, tb) in seen_pairs:
                        continue
                    seen_pairs.add((ta, tb))
                    # Non-vacuous pairwise clash modulo B_ont
                    if (
                        verdict.satisfiable([ca] + bg, timeout_ms).status == "sat"
                        and verdict.satisfiable([cb] + bg, timeout_ms).status == "sat"
                        and verdict.satisfiable([ca, cb] + bg, timeout_ms).status == "unsat"
                    ):
                        direct_clashes.append({
                            "actor_1": sa.actor,
                            "claim_1": ta,
                            "actor_2": sb.actor,
                            "claim_2": tb,
                        })

    # Multi-actor stated union MUSes modulo B_ont
    all_stated_texts = sorted({fol.to_text(c) for s in systems for f in s.stated_endorsed for c in elementary_clauses(f)})
    stated_by_t = {t: fol.parse(t) for t in all_stated_texts}

    def stated_oracle(sub: frozenset) -> bool | None:
        ans = verdict.satisfiable([stated_by_t[t] for t in sorted(sub)] + bg, timeout_ms)
        return {"sat": True, "unsat": False}.get(ans.status)

    stated_muses, _ = argmap.enumerate_mus_mss(all_stated_texts, stated_oracle, 2000) if all_stated_texts else ([], [])

    tier1 = {
        "agreed_claims": direct_agreed,
        "pairwise_clashes": direct_clashes,
        "joint_minimal_conflicts": [sorted(m) for m in stated_muses],
        "stated_compatible": len(stated_muses) == 0,
    }

    # --- TIER 2: Deductive Consequence Intersection over Root Systems modulo B_ont ---
    # Shared signature predicates across actors' root systems + B_ont
    actor_preds = [
        {p for p, _ in fol.signature(s.root_axioms + bg).predicates}
        for s in systems
    ]
    shared_preds = set.intersection(*actor_preds) if actor_preds else set()

    candidate_consequences: dict[str, Formula] = {}
    for s in systems:
        for f in s.stated_endorsed + s.root_axioms:
            for elem in elementary_clauses(f):
                candidate_consequences[fol.to_text(elem)] = elem
            candidate_consequences[fol.to_text(f)] = f
    for f in extra_probe_claims or []:
        candidate_consequences[fol.to_text(f)] = f

    deductive_agreed: list[dict] = []
    for txt, form in sorted(candidate_consequences.items()):
        if bg_is_sat and _fast_entails_from_consistent(bg, form, timeout_ms):
            continue
        ok_all = all(
            _skeptical_entails(
                s.root_axioms, form, bg, timeout_ms, known_base_sat=roots_sat_by_actor[s.actor]
            )[0]
            for s in systems
        )
        if ok_all:
            f_preds = {p for p, _ in fol.signature([form]).predicates}
            in_shared_vocab = f_preds <= shared_preds
            deductive_agreed.append({
                "formula": txt,
                "in_shared_signature": in_shared_vocab,
                "also_in_tier1_direct": any(d["formula"] == txt for d in direct_agreed),
            })

    tier2 = {
        "shared_predicates": sorted(shared_preds),
        "entailed_by_all_root_systems": deductive_agreed,
    }

    # --- TIER 3: Deep / Latent Axiomatic Common Ground (Shared Roots & Value/Fact Split) ---
    elem_roots_per_actor: dict[str, dict[str, tuple[Formula, EpistemicType]]] = {}
    for s in systems:
        rmap: dict[str, tuple[Formula, EpistemicType]] = {}
        for r in s.root_axioms:
            r_txt = fol.to_text(r)
            etype = s.axiom_types.get(r_txt, EpistemicType.RULE)
            for c in elementary_clauses(r):
                rmap[fol.to_text(c)] = (c, etype)
        elem_roots_per_actor[s.actor] = rmap

    # Exact & logically equivalent root axioms shared across ALL actors (modulo B_ont)
    shared_roots: list[dict] = []
    first_actor = systems[0].actor
    for r_txt, (r_form, r_type) in sorted(elem_roots_per_actor[first_actor].items()):
        if bg_is_sat and _fast_entails_from_consistent(bg, r_form, timeout_ms):
            continue
        matched_in_others = True
        for other in systems[1:]:
            other_roots = elem_roots_per_actor[other.actor]
            if r_txt in other_roots:
                continue
            equiv = any(_equiv_mod_bg(r_form, orf, bg, timeout_ms) for orf, _ in other_roots.values())
            if not equiv:
                matched_in_others = False
                break
        if matched_in_others:
            shared_roots.append({
                "root_axiom": r_txt,
                "epistemic_type": r_type.value,
            })

    # Anti-unified structural schemas across pairs of actors' unshared roots
    anti_unified_schemas: list[dict] = []
    seen_schemas: set[str] = set()
    shared_root_texts = {sr["root_axiom"] for sr in shared_roots}
    for i in range(len(systems)):
        for j in range(i + 1, len(systems)):
            a1, a2 = systems[i].actor, systems[j].actor
            for t1, (f1, _) in elem_roots_per_actor[a1].items():
                if t1 in shared_root_texts:
                    continue
                for t2, (f2, _) in elem_roots_per_actor[a2].items():
                    if t2 in shared_root_texts or t1 == t2:
                        continue
                    schema = anti_unify_formulas(f1, f2)
                    if schema and schema not in seen_schemas:
                        seen_schemas.add(schema)
                        anti_unified_schemas.append({
                            "schema": schema,
                            "actor_1": a1,
                            "axiom_1": t1,
                            "actor_2": a2,
                            "axiom_2": t2,
                        })

    # Root-level MUSes across union of root bases modulo B_ont
    all_root_texts = sorted({t for rmap in elem_roots_per_actor.values() for t in rmap})
    root_by_t = {t: fol.parse(t) for t in all_root_texts}

    def root_oracle(sub: frozenset) -> bool | None:
        ans = verdict.satisfiable([root_by_t[t] for t in sorted(sub)] + bg, timeout_ms)
        return {"sat": True, "unsat": False}.get(ans.status)

    root_muses, _ = argmap.enumerate_mus_mss(all_root_texts, root_oracle, 2000) if all_root_texts else ([], [])

    shared_value_roots = [sr["root_axiom"] for sr in shared_roots if sr["epistemic_type"] == EpistemicType.VALUE.value]
    shared_emp_roots = [
        sr["root_axiom"] for sr in shared_roots
        if sr["epistemic_type"] in (EpistemicType.EMPIRICAL.value, EpistemicType.RULE.value)
    ]

    tier3 = {
        "shared_elementary_root_axioms": shared_roots,
        "shared_value_roots": shared_value_roots,
        "shared_empirical_or_rule_roots": shared_emp_roots,
        "anti_unified_structural_schemas": anti_unified_schemas,
        "root_union_minimal_conflicts": [sorted(m) for m in root_muses],
    }

    # --- TIER 4: Pragmatic Accommodation (Ordered Dialogue) & Divergence Regime (Thm 4.2) ---
    accommodated: list[dict] = []
    if discourse is not None:
        ordered_utts = sorted(discourse.utterances, key=lambda u: u.order)
        actor_all_fs = {
            s.actor: s.root_axioms + s.stated_endorsed
            for s in systems
        }
        for idx, u in enumerate(ordered_utts):
            f = u.formula()
            if f is None or u.scope != "root" or u.attitude != Attitude.ENDORSE:
                continue
            speaker = u.actor
            later_speakers = {u2.actor for u2 in ordered_utts[idx + 1 :] if u2.actor != speaker}
            if len(later_speakers) < len(systems) - 1:
                continue
            # Check if every other actor responds later AND their full base is consistent with `f`
            # while not explicitly proving `f` (unchallenged pragmatic accommodation)
            explicitly_proved_all = all(
                _skeptical_entails(actor_all_fs[other], f, bg, timeout_ms)[0]
                for other in actors if other != speaker
            )
            if explicitly_proved_all:
                continue
            compatible_with_all_others = all(
                verdict.satisfiable(actor_all_fs[other] + [f] + bg, timeout_ms).status == "sat"
                for other in actors if other != speaker
            )
            if compatible_with_all_others:
                accommodated.append({
                    "utterance_id": u.id,
                    "introduced_by": speaker,
                    "formula": fol.to_text(f),
                    "badge": "PRAGMATICALLY ACCOMMODATED — NOT PROVED",
                })

    # Classify pairwise interaction regime (Theorem 4.2)
    pairwise_regimes: list[dict] = []
    for i in range(len(systems)):
        for j in range(i + 1, len(systems)):
            s1, s2 = systems[i], systems[j]
            c1, c2 = s1.focal_conclusion, s2.focal_conclusion
            conclusions_agree = False
            conclusions_clash = False
            if c1 is not None and c2 is not None:
                if bg_is_sat and _equiv_mod_bg(c1, c2, bg, timeout_ms):
                    conclusions_agree = True
                elif verdict.satisfiable([c1, c2] + bg, timeout_ms).status == "unsat":
                    conclusions_clash = True
            else:
                conclusions_clash = len(direct_clashes) > 0 or len(root_muses) > 0
                conclusions_agree = len(direct_agreed) > 0 and not conclusions_clash

            r1_vals_map = {t: f for t, (f, tp) in elem_roots_per_actor[s1.actor].items() if tp == EpistemicType.VALUE}
            r2_vals_map = {t: f for t, (f, tp) in elem_roots_per_actor[s2.actor].items() if tp == EpistemicType.VALUE}
            r1_emps_map = {t: f for t, (f, tp) in elem_roots_per_actor[s1.actor].items() if tp != EpistemicType.VALUE}
            r2_emps_map = {t: f for t, (f, tp) in elem_roots_per_actor[s2.actor].items() if tp != EpistemicType.VALUE}

            pair_shared_vals: list[str] = []
            for t1, f1 in sorted(r1_vals_map.items()):
                if bg_is_sat and _fast_entails_from_consistent(bg, f1, timeout_ms):
                    continue
                if t1 in r2_vals_map or any(_equiv_mod_bg(f1, f2, bg, timeout_ms) for f2 in r2_vals_map.values()):
                    pair_shared_vals.append(t1)

            pair_shared_emps: list[str] = []
            for t1, f1 in sorted(r1_emps_map.items()):
                if bg_is_sat and _fast_entails_from_consistent(bg, f1, timeout_ms):
                    continue
                if t1 in r2_emps_map or any(_equiv_mod_bg(f1, f2, bg, timeout_ms) for f2 in r2_emps_map.values()):
                    pair_shared_emps.append(t1)

            vals_overlap = len(pair_shared_vals) > 0
            emps_overlap = len(pair_shared_emps) > 0

            if conclusions_agree and vals_overlap and emps_overlap:
                regime = "I_DEEP_CONSENSUS"
            elif conclusions_agree and not vals_overlap:
                regime = "II_OVERLAPPING_INCOMPLETELY_THEORIZED_AGREEMENT"
            elif conclusions_clash and vals_overlap:
                regime = "III_EMPIRICAL_DISPUTE_UNDER_SHARED_VALUES"
            elif conclusions_clash and not vals_overlap:
                regime = "IV_FUNDAMENTAL_AXIOMATIC_OR_VALUE_DIVERGENCE"
            elif conclusions_agree and vals_overlap:
                regime = "I_DEEP_CONSENSUS"
            else:
                regime = "COMPLEMENTARY_NON_CONFLICTING_FOCUS"

            pairwise_regimes.append({
                "actor_1": s1.actor,
                "actor_2": s2.actor,
                "conclusions_agree": conclusions_agree,
                "conclusions_clash": conclusions_clash,
                "shared_value_roots": pair_shared_vals,
                "shared_empirical_roots": pair_shared_emps,
                "regime": regime,
            })

    tier4 = {
        "pragmatically_accommodated": accommodated,
        "pairwise_divergence_regimes": pairwise_regimes,
    }

    return CommonGroundReportV3(
        actors=actors,
        tier1_direct=tier1,
        tier2_deductive=tier2,
        tier3_axiomatic_roots=tier3,
        tier4_pragmatic_and_topology=tier4,
    )
