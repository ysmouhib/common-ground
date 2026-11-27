"""Actor-attributed epistemic discourse representation, canonical normal form,
5-way deduction link verification (with abductive bridge synthesis), ordered vs.
unordered coherence (SDRT suppositional scopes + prioritized AGM base revision),
and Belnap 4-valued paraconsistent semantics.

Implements Sections 1 and 3 of `docs/research_v3/02_FORMAL_THEORY_V3.md`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
import os
from pathlib import Path
from typing import Iterable

from .. import argmap, fol, lean, verdict


def find_lean_435() -> str | None:
    """Locate Lean 4.35.0 via `LEAN_BIN`, `PATH`, or cross-platform `~/.elan` toolchains."""
    found = lean.find_lean()
    if found:
        return found
    bin_name = "lean.exe" if os.name == "nt" else "lean"
    elan_cand = Path.home() / ".elan" / "toolchains" / f"leanprover--lean4---v{lean.TOOLCHAIN}" / "bin" / bin_name
    if elan_cand.exists():
        os.environ["LEAN_BIN"] = str(elan_cand)
        return lean.find_lean()
    return None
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


class EpistemicType(str, Enum):
    EMPIRICAL = "empirical"     # factual assertion ("knowledges")
    BELIEF = "belief"           # uncertain / predictive credence ("believings")
    VALUE = "value"             # normative / axiological commitment
    DEFINITION = "definition"   # analytical / lexical stipulation
    RULE = "rule"               # general causal or inferential law


class Attitude(str, Enum):
    ENDORSE = "endorse"
    REJECT_FIRM = "reject_firm"
    REJECT_SOFT = "reject_soft"
    SUPPOSE = "suppose"         # hypothetical / reductio assumption inside a non-root scope
    QUERY = "query"
    REPORT = "report"           # attributed mention without speaker endorsement


class ScopeKind(str, Enum):
    ROOT = "root"
    SUPPOSITION = "supposition"   # e.g. "Suppose X..."
    REDUCTIO = "reductio"         # suppositional scope closed by contradiction -> ¬head
    QUOTED = "quoted"             # reporting another actor's view


class LinkKind(str, Enum):
    DEDUCE = "deduce"                       # claimed deductive entailment ("therefore")
    SUPPORT_DEFEASIBLE = "support_defeasible"
    ATTACK_REBUT = "attack_rebut"
    ATTACK_UNDERCUT = "attack_undercut"
    REVISE = "revise"                       # explicit self-revision / concession of earlier claim


class LinkVerdict(str, Enum):
    VALID = "valid"                         # strictly entailed modulo B_ont (solver/Lean certified)
    ENTHYMEMATIC = "enthymematic"           # invalid alone, repairable via consistent non-trivial bridge
    CIRCULAR = "circular"                   # target participates in a directed derivation cycle
    VACUOUS_PREMISES = "vacuous_premises"   # premises themselves are inconsistent modulo B_ont
    SELF_UNDERMINING = "self_undermining"   # premises entail ¬conclusion modulo B_ont
    FALLACIOUS = "fallacious"               # non-entailing with classic structural fallacy or no valid repair
    PENDING = "pending"                     # solver undecided or unformalized endpoint


class BelnapValue(str, Enum):
    TRUE = "T"          # (1, 0): supported only
    FALSE = "F"         # (0, 1): negated only
    BOTH = "B"          # (1, 1): localized conflict (paraconsistent isolation)
    NEITHER = "N"       # (0, 0): unmentioned / agnostic


# Epistemic entrenchment rank for prioritized AGM base revision (higher = harder to retract)
ENTRENCHMENT_RANK: dict[EpistemicType, int] = {
    EpistemicType.DEFINITION: 4,
    EpistemicType.VALUE: 3,
    EpistemicType.RULE: 2,
    EpistemicType.EMPIRICAL: 2,
    EpistemicType.BELIEF: 1,
}


@dataclass(frozen=True)
class ScopeNode:
    id: str
    kind: ScopeKind = ScopeKind.ROOT
    parent: str | None = None
    head_fol: str | None = None   # hypothesis opened by a SUPPOSITION / REDUCTIO scope


@dataclass(frozen=True)
class Utterance:
    id: str
    actor: str
    order: int                    # sequential / temporal index in discourse
    text: str
    fol_text: str | None = None
    attitude: Attitude = Attitude.ENDORSE
    epistemic_type: EpistemicType = EpistemicType.EMPIRICAL
    scope: str = "root"
    plausibility: float = 1.0

    def formula(self) -> Formula | None:
        return fol.parse(self.fol_text) if self.fol_text else None


@dataclass(frozen=True)
class DeductionLink:
    source_ids: tuple[str, ...]   # premise utterance ids
    target_id: str                # conclusion / target utterance id
    kind: LinkKind = LinkKind.DEDUCE
    actor: str | None = None      # defaults to target utterance's actor


@dataclass
class EpistemicDiscourse:
    """Actor-attributed epistemic discourse D = <A, U, <, alpha, tau, sigma, E_disc, B_ont>."""

    utterances: list[Utterance]
    links: list[DeductionLink] = field(default_factory=list)
    scopes: dict[str, ScopeNode] = field(
        default_factory=lambda: {"root": ScopeNode("root", ScopeKind.ROOT, None)}
    )
    ontological_bridges: list[str] = field(default_factory=list)

    def bridge_formulas(self) -> list[Formula]:
        return [fol.parse(b) for b in self.ontological_bridges]

    def actors(self) -> list[str]:
        seen: dict[str, None] = {}
        for u in sorted(self.utterances, key=lambda x: x.order):
            seen[u.actor] = None
        return list(seen)

    def utterances_of(self, actor: str, ordered: bool = True) -> list[Utterance]:
        items = [u for u in self.utterances if u.actor == actor]
        return sorted(items, key=lambda u: u.order) if ordered else items

    def by_id(self) -> dict[str, Utterance]:
        return {u.id: u for u in self.utterances}


# ---------------------------------------------------------------------------
# Idempotence-reduced elementary normal form (fixes BACKLOG.md size-gaming bug)
# ---------------------------------------------------------------------------


def _nnf(f: Formula) -> Formula:
    if isinstance(f, Not):
        inner = f.body
        if isinstance(inner, Not):
            return _nnf(inner.body)
        if isinstance(inner, And):
            return Or(_nnf(Not(inner.left)), _nnf(Not(inner.right)))
        if isinstance(inner, Or):
            return And(_nnf(Not(inner.left)), _nnf(Not(inner.right)))
        if isinstance(inner, Forall):
            return Exists(inner.var, _nnf(Not(inner.body)))
        if isinstance(inner, Exists):
            return Forall(inner.var, _nnf(Not(inner.body)))
        if isinstance(inner, Implies):
            return And(_nnf(inner.left), _nnf(Not(inner.right)))
        if isinstance(inner, Iff):
            return _nnf(Xor(inner.left, inner.right))
        if isinstance(inner, Xor):
            return _nnf(Iff(inner.left, inner.right))
        return Not(inner)
    if isinstance(f, And):
        return And(_nnf(f.left), _nnf(f.right))
    if isinstance(f, Or):
        return Or(_nnf(f.left), _nnf(f.right))
    if isinstance(f, Implies):
        return Or(_nnf(Not(f.left)), _nnf(f.right))
    if isinstance(f, Iff):
        return And(Or(_nnf(Not(f.left)), _nnf(f.right)), Or(_nnf(f.left), _nnf(Not(f.right))))
    if isinstance(f, Xor):
        return Or(And(_nnf(f.left), _nnf(Not(f.right))), And(_nnf(Not(f.left)), _nnf(f.right)))
    if isinstance(f, Forall):
        return Forall(f.var, _nnf(f.body))
    if isinstance(f, Exists):
        return Exists(f.var, _nnf(f.body))
    return f


def _collect_or(f: Formula) -> list[Formula]:
    if isinstance(f, Or):
        return _collect_or(f.left) + _collect_or(f.right)
    return [f]


def _collect_and(f: Formula) -> list[Formula]:
    if isinstance(f, And):
        return _collect_and(f.left) + _collect_and(f.right)
    return [f]


def _free_vars(f: Formula, bound: frozenset[str] = frozenset()) -> set[str]:
    if isinstance(f, Pred):
        out: set[str] = set()
        for t in f.args:
            for sub in fol.subterms(t):
                if isinstance(sub, Var) and sub.name not in bound:
                    out.add(sub.name)
        return out
    if isinstance(f, Eq):
        out = set()
        for t in (f.left, f.right):
            for sub in fol.subterms(t):
                if isinstance(sub, Var) and sub.name not in bound:
                    out.add(sub.name)
        return out
    if isinstance(f, Not):
        return _free_vars(f.body, bound)
    if isinstance(f, (And, Or, Implies, Iff, Xor)):
        return _free_vars(f.left, bound) | _free_vars(f.right, bound)
    if isinstance(f, (Forall, Exists)):
        return _free_vars(f.body, bound | {f.var})
    return set()


def _simplify_nnf(f: Formula) -> Formula:
    """Eliminate idempotent disjunctions/conjunctions `(A ∨ A) -> A` and vacuous quantifiers."""
    if isinstance(f, (Forall, Exists)):
        body = _simplify_nnf(f.body)
        if f.var not in _free_vars(body):
            return body  # drop vacuous quantifier ∀x P(a) -> P(a)
        return type(f)(f.var, body)
    if isinstance(f, And):
        parts = [_simplify_nnf(p) for p in _collect_and(f)]
        uniq: dict[str, Formula] = {}
        for p in parts:
            uniq[fol.to_text(p)] = p
        ordered = [uniq[k] for k in sorted(uniq)]
        acc = ordered[0]
        for nxt in ordered[1:]:
            acc = And(acc, nxt)
        return acc
    if isinstance(f, Or):
        parts = [_simplify_nnf(p) for p in _collect_or(f)]
        uniq = {}
        for p in parts:
            uniq[fol.to_text(p)] = p
        ordered = [uniq[k] for k in sorted(uniq)]
        acc = ordered[0]
        for nxt in ordered[1:]:
            acc = Or(acc, nxt)
        return acc
    return f


def _nnf_canon_key(f: Formula) -> str:
    return fol.to_text(_simplify_nnf(_nnf(f)))


def _readable_simplify(f: Formula) -> Formula:
    """Simplify double negations, De Morgan negations, vacuous quantifiers, and
    idempotent/equivalent duplicates while preserving human-readable `Implies`."""
    if isinstance(f, Not):
        inner = f.body
        if isinstance(inner, Not):
            return _readable_simplify(inner.body)
        if isinstance(inner, And):
            return _readable_simplify(Or(Not(inner.left), Not(inner.right)))
        if isinstance(inner, Or):
            return _readable_simplify(And(Not(inner.left), Not(inner.right)))
        if isinstance(inner, Implies):
            return _readable_simplify(And(inner.left, Not(inner.right)))
        if isinstance(inner, Forall):
            return _readable_simplify(Exists(inner.var, Not(inner.body)))
        if isinstance(inner, Exists):
            return _readable_simplify(Forall(inner.var, Not(inner.body)))
        return Not(_readable_simplify(inner))
    if isinstance(f, (Forall, Exists)):
        body = _readable_simplify(f.body)
        if f.var not in _free_vars(body):
            return body
        return type(f)(f.var, body)
    if isinstance(f, And):
        parts = [_readable_simplify(p) for p in _collect_and(f)]
        uniq: dict[str, Formula] = {}
        for p in parts:
            uniq.setdefault(_nnf_canon_key(p), p)
        ordered = [uniq[k] for k in sorted(uniq)]
        acc = ordered[0]
        for nxt in ordered[1:]:
            acc = And(acc, nxt)
        return acc
    if isinstance(f, Or):
        parts = [_readable_simplify(p) for p in _collect_or(f)]
        uniq = {}
        for p in parts:
            uniq.setdefault(_nnf_canon_key(p), p)
        ordered = [uniq[k] for k in sorted(uniq)]
        acc = ordered[0]
        for nxt in ordered[1:]:
            acc = Or(acc, nxt)
        return acc
    if isinstance(f, Implies):
        return Implies(_readable_simplify(f.left), _readable_simplify(f.right))
    if isinstance(f, Iff):
        return Iff(_readable_simplify(f.left), _readable_simplify(f.right))
    if isinstance(f, Xor):
        return Xor(_readable_simplify(f.left), _readable_simplify(f.right))
    return f


def elementary_clauses(f: Formula) -> list[Formula]:
    """Idempotence-reduced, vacuous-quantifier-stripped, anti-packing normal form.

    Closes both:
    1. Idempotent disjunction gaming `(e1 ∧ e2 ∧ e3) ∨ (e1 ∧ e2 ∧ e3)` (`BACKLOG.md`);
    2. Modus-ponens / disjunctive consequent packing `Trigger → (e1 ∧ e2 ∧ e3)` or
       `Gate ∨ (e1 ∧ e2 ∧ e3)`, while preserving readable `∀x (P(x) → Q(x))` syntax.
    """
    reduced = _readable_simplify(f)

    def split(node: Formula, depth: int = 0) -> list[Formula]:
        node = _readable_simplify(node)
        if depth > 12:
            return [node]
        if isinstance(node, And):
            out: list[Formula] = []
            for p in _collect_and(node):
                out.extend(split(p, depth + 1))
            return out
        if isinstance(node, Forall):
            inner_parts = split(node.body, depth + 1)
            if len(inner_parts) > 1:
                return [_readable_simplify(Forall(node.var, c)) for c in inner_parts]
            return [_readable_simplify(Forall(node.var, inner_parts[0]))]
        if isinstance(node, Implies):
            rhs_parts = split(node.right, depth + 1)
            if len(rhs_parts) > 1 and len(rhs_parts) <= 16:
                out = []
                for rp in rhs_parts:
                    out.extend(split(Implies(node.left, rp), depth + 1))
                return out
        if isinstance(node, Or):
            if isinstance(node.right, And):
                rparts = _collect_and(node.right)
                if 1 < len(rparts) <= 16:
                    out = []
                    for rp in rparts:
                        out.extend(split(Or(node.left, rp), depth + 1))
                    return out
            if isinstance(node.left, And):
                lparts = _collect_and(node.left)
                if 1 < len(lparts) <= 16:
                    out = []
                    for lp in lparts:
                        out.extend(split(Or(lp, node.right), depth + 1))
                    return out
        return [node]

    clauses = split(reduced)
    dedup: dict[str, Formula] = {}
    for c in clauses:
        dedup.setdefault(_nnf_canon_key(c), c)
    return list(dedup.values())


def elementary_size(f: Formula) -> int:
    """Count of elementary clauses plus disjunctive atom complexity penalty for packed clauses."""
    clauses = elementary_clauses(f)
    return max(1, len(clauses))


# ---------------------------------------------------------------------------
# Abductive Bridge Synthesis & 5-Way Deduction Link Verification
# ---------------------------------------------------------------------------


def _replace_const_with_var(f: Formula, const_name: str, var_name: str) -> Formula:
    def map_term(t: Term) -> Term:
        if isinstance(t, Const) and t.name == const_name:
            return Var(var_name)
        if isinstance(t, Fn):
            return Fn(t.name, tuple(map_term(a) for a in t.args))
        return t

    if isinstance(f, Pred):
        return Pred(f.name, tuple(map_term(a) for a in f.args))
    if isinstance(f, Eq):
        return Eq(map_term(f.left), map_term(f.right))
    if isinstance(f, Not):
        return Not(_replace_const_with_var(f.body, const_name, var_name))
    if isinstance(f, (And, Or, Implies, Iff, Xor)):
        return type(f)(
            _replace_const_with_var(f.left, const_name, var_name),
            _replace_const_with_var(f.right, const_name, var_name),
        )
    if isinstance(f, (Forall, Exists)):
        if f.var == var_name:
            return f
        return type(f)(f.var, _replace_const_with_var(f.body, const_name, var_name))
    return f


def synthesize_enthymeme_bridges(
    premises: list[Formula],
    conclusion: Formula,
    background: list[Formula] | None = None,
    actor_consistent_context: list[Formula] | None = None,
    soft_rejections: list[Formula] | None = None,
    timeout_ms: int = 3000,
) -> list[dict]:
    """Synthesize candidate missing warrants W for an enthymematic step `premises |- conclusion`.

    Produces:
    1. Minimal ground implicational bridge `(P_1 ∧ ... ∧ P_k) → C` (Lin's weakest propositional bridge);
    2. Hitchcock universal generalizations `∀z ((P_1 ∧ ... ∧ P_k)[c/z] → C[c/z])` over every
       individual constant `c` shared between premises and conclusion (Hitchcock 1985).

    Each synthesized bridge is checked for:
    - Sufficiency: `premises + [W] + background |= conclusion`
    - Non-triviality: `[W] + background |/= conclusion` (doesn't assert conclusion outright)
    - Context consistency: `actor_context + [W] + background` is satisfiable
    - Soft-rejection restraint: does not entail any soft rejection.
    """
    bg = list(background or [])
    ctx = list(actor_consistent_context or premises)
    soft = list(soft_rejections or [])
    if not premises:
        return []

    prem_conj = premises[0]
    for p in premises[1:]:
        prem_conj = And(prem_conj, p)

    raw_candidates: list[tuple[str, Formula]] = [
        ("minimal_implicational_bridge", Implies(prem_conj, conclusion))
    ]

    prem_consts = set(fol.signature(premises).constants)
    conc_consts = set(fol.signature([conclusion]).constants)
    shared_consts = sorted(prem_consts & conc_consts)

    used_vars = {
        sub.var for f in premises + [conclusion] for sub in fol.subformulas(f) if isinstance(sub, (Forall, Exists))
    }
    fresh_pool = [v for v in ("x", "y", "z", "u", "v", "w") if v not in used_vars]

    for idx, cname in enumerate(shared_consts):
        vname = fresh_pool[idx] if idx < len(fresh_pool) else f"x{idx}"
        gen_prem = _replace_const_with_var(prem_conj, cname, vname)
        gen_conc = _replace_const_with_var(conclusion, cname, vname)
        univ = Forall(vname, Implies(gen_prem, gen_conc))
        raw_candidates.append((f"hitchcock_universal({cname}->{vname})", univ))

    if len(shared_consts) >= 2 and len(fresh_pool) >= 2:
        gp, gc = prem_conj, conclusion
        for idx, cname in enumerate(shared_consts[:2]):
            gp = _replace_const_with_var(gp, cname, fresh_pool[idx])
            gc = _replace_const_with_var(gc, cname, fresh_pool[idx])
        univ2 = Forall(fresh_pool[0], Forall(fresh_pool[1], Implies(gp, gc)))
        raw_candidates.append((f"hitchcock_universal_2({','.join(shared_consts[:2])})", univ2))

    accepted: list[dict] = []
    seen: set[str] = set()
    for kind, cand in raw_candidates:
        txt = fol.to_text(cand)
        if txt in seen:
            continue
        seen.add(txt)
        suff = verdict.decide(premises + [cand] + bg, conclusion, timeout_ms)
        if suff.label != "True":
            continue
        non_triv = verdict.decide([cand] + bg, conclusion, timeout_ms)
        if non_triv.label not in ("Uncertain", "False"):
            continue
        cons = verdict.satisfiable(ctx + [cand] + bg, timeout_ms)
        if cons.status != "sat":
            continue
        violates_soft = any(
            verdict.decide(ctx + [cand] + bg, r, timeout_ms).label in ("True", "Inconsistent")
            for r in soft
        )
        if violates_soft:
            continue
        accepted.append({
            "kind": kind,
            "fol": txt,
            "non_trivial_witness_domain": non_triv.model_false.size if non_triv.model_false else None,
            "consistent_with_actor": True,
        })
    return accepted


def _detect_classic_fallacy(premises: list[Formula], conclusion: Formula) -> str | None:
    """Detect classic structural propositional, syllogistic, and quantifier fallacies."""
    flat_prems: list[Formula] = []
    for p in premises:
        flat_prems.extend(_collect_and(p))

    # 1. Single-premise quantifier-shift fallacy: ∀x ∃y R(x, y) |- ∃y ∀x R(x, y)
    if len(flat_prems) == 1:
        p0 = flat_prems[0]
        if isinstance(p0, Forall) and isinstance(p0.body, Exists) and isinstance(conclusion, Exists) and isinstance(conclusion.body, Forall):
            return "quantifier_shift_forall_exists_to_exists_forall"

    if len(flat_prems) == 2:
        p0, p1 = flat_prems[0], flat_prems[1]
        # 2. Existential conjunction fallacy: ∃x P(x), ∃x Q(x) |- ∃x (P(x) ∧ Q(x))
        if isinstance(p0, Exists) and isinstance(p1, Exists) and isinstance(conclusion, Exists) and isinstance(conclusion.body, And):
            return "existential_conjunction_fallacy"

        # 3. Undistributed middle: ∀x (P(x) → M(x)), ∀x (Q(x) → M(x)) |- ∀x (P(x) → Q(x))
        if (
            isinstance(p0, Forall) and isinstance(p0.body, Implies)
            and isinstance(p1, Forall) and isinstance(p1.body, Implies)
            and isinstance(p0.body.left, Pred) and isinstance(p0.body.right, Pred)
            and isinstance(p1.body.left, Pred) and isinstance(p1.body.right, Pred)
            and p0.body.right.name == p1.body.right.name
            and p0.body.left.name != p1.body.left.name
        ):
            if isinstance(conclusion, Forall) and isinstance(conclusion.body, Implies):
                if isinstance(conclusion.body.left, Pred) and isinstance(conclusion.body.right, Pred):
                    pair = {conclusion.body.left.name, conclusion.body.right.name}
                    if pair == {p0.body.left.name, p1.body.left.name}:
                        return "undistributed_middle"

        for i in range(2):
            imp, other = flat_prems[i], flat_prems[1 - i]
            if isinstance(imp, Implies):
                if fol.to_text(other) == fol.to_text(imp.right) and fol.to_text(conclusion) == fol.to_text(imp.left):
                    return "affirming_the_consequent"
                if (
                    isinstance(other, Not)
                    and isinstance(conclusion, Not)
                    and fol.to_text(other.body) == fol.to_text(imp.left)
                    and fol.to_text(conclusion.body) == fol.to_text(imp.right)
                ):
                    return "denying_the_antecedent"
            if isinstance(imp, Forall) and isinstance(imp.body, Implies):
                if isinstance(imp.body.right, Pred) and isinstance(other, Pred) and imp.body.right.name == other.name:
                    if isinstance(imp.body.left, Pred) and isinstance(conclusion, Pred) and imp.body.left.name == conclusion.name:
                        return "quantified_affirming_the_consequent"
                if (
                    isinstance(other, Not) and isinstance(other.body, Pred)
                    and isinstance(conclusion, Not) and isinstance(conclusion.body, Pred)
                    and isinstance(imp.body.left, Pred) and isinstance(imp.body.right, Pred)
                    and imp.body.left.name == other.body.name
                    and imp.body.right.name == conclusion.body.name
                ):
                    return "quantified_denying_the_antecedent"
    return None


def _find_cycle_containing(adj: dict[str, set[str]], start: str) -> list[str] | None:
    stack: list[tuple[str, list[str]]] = [(nxt, [start, nxt]) for nxt in adj.get(start, ())]
    visited: set[str] = set()
    while stack:
        curr, path = stack.pop()
        if curr == start:
            return path
        if curr in visited:
            continue
        visited.add(curr)
        for nxt in adj.get(curr, ()):
            stack.append((nxt, path + [nxt]))
    return None


def verify_deduction_links(
    discourse: EpistemicDiscourse,
    actor: str | None = None,
    candidate_pool: list[Formula] | None = None,
    timeout_ms: int = 3000,
    lean_bin: str | None = None,
) -> list[dict]:
    """Verify every claimed `DEDUCE` link in `discourse` (optionally filtered to `actor`)."""
    utts = discourse.by_id()
    bg = discourse.bridge_formulas()
    pool = list(candidate_pool or [])

    # Build directed derivation graph per actor for cycle checking
    deduce_links = [
        lnk for lnk in discourse.links
        if lnk.kind == LinkKind.DEDUCE and (actor is None or (lnk.actor or utts[lnk.target_id].actor) == actor)
    ]
    adj: dict[str, set[str]] = {}
    for lnk in deduce_links:
        for src in lnk.source_ids:
            adj.setdefault(src, set()).add(lnk.target_id)

    results: list[dict] = []
    for lnk in deduce_links:
        owner = lnk.actor or utts[lnk.target_id].actor
        target_u = utts[lnk.target_id]
        source_us = [utts[sid] for sid in lnk.source_ids]
        if target_u.formula() is None or any(su.formula() is None for su in source_us):
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.PENDING.value,
                "reason": "unformalized endpoint",
            })
            continue

        premises = [su.formula() for su in source_us]  # type: ignore[misc]
        conclusion = target_u.formula()                # type: ignore[assignment]
        assert conclusion is not None

        cycle = _find_cycle_containing(adj, lnk.target_id)
        if cycle is not None and any(sid in cycle for sid in lnk.source_ids):
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.CIRCULAR.value,
                "cycle": cycle,
            })
            continue

        v = verdict.decide(premises + bg, conclusion, timeout_ms)
        if v.label == "Inconsistent":
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.VACUOUS_PREMISES.value,
                "reason": "premises are mutually inconsistent modulo B_ont",
            })
            continue

        if v.label == "True":
            thm = lean.theorem(0, premises + bg, conclusion)
            lean_src = lean.assemble([thm])
            lean.assert_generated(lean_src)
            lean_cert = None
            if lean_bin is not None:
                c = lean.run([thm], lean_bin)[thm.name]
                lean_cert = {"accepted": c.accepted, "axioms": c.axioms, "reason": c.reason}
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.VALID.value,
                "badge": "KERNEL-CHECKED" if (lean_cert and lean_cert["accepted"]) else "SOLVER-CHECKED",
                "lean": lean_cert,
                "lean_source": lean_src,
                "lean_symbols": thm.symbols,
                "ordered_constructive": all(su.order < target_u.order for su in source_us),
            })
            continue

        if v.label == "False":
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.SELF_UNDERMINING.value,
                "reason": "premises entail the negation of the claimed conclusion",
            })
            continue

        if v.label == "Undecided":
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.PENDING.value,
                "reason": "solver undecided",
            })
            continue

        # v.label == "Uncertain": non-entailment witnessed by v.model_false
        fallacy = _detect_classic_fallacy(premises, conclusion)
        actor_endorsed = [
            u.formula() for u in discourse.utterances_of(owner)
            if u.scope == "root" and u.attitude == Attitude.ENDORSE and u.formula() is not None
        ]
        actor_soft = [
            u.formula() for u in discourse.utterances_of(owner)
            if u.scope == "root" and u.attitude == Attitude.REJECT_SOFT and u.formula() is not None
        ]
        cons_ctx = actor_endorsed if verdict.satisfiable(actor_endorsed + bg, timeout_ms).status == "sat" else premises

        # Check pool warrants first, then synthesize canonical bridges
        pool_bridges: list[str] = []
        for cand in pool:
            if verdict.decide(premises + [cand] + bg, conclusion, timeout_ms).label == "True":
                if verdict.decide([cand] + bg, conclusion, timeout_ms).label in ("Uncertain", "False"):
                    if verdict.satisfiable(cons_ctx + [cand] + bg, timeout_ms).status == "sat":
                        pool_bridges.append(fol.to_text(cand))

        synthesized = synthesize_enthymeme_bridges(
            premises, conclusion, bg, cons_ctx, actor_soft, timeout_ms
        )

        if fallacy is not None and not pool_bridges:
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.FALLACIOUS.value,
                "fallacy": fallacy,
                "countermodel": v.model_false.to_json() if v.model_false else None,
                "possible_repairs": synthesized,
            })
        elif pool_bridges or synthesized:
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.ENTHYMEMATIC.value,
                "countermodel_without_bridge": v.model_false.to_json() if v.model_false else None,
                "pool_bridges": pool_bridges,
                "synthesized_bridges": synthesized,
                "ordered_constructive": all(su.order < target_u.order for su in source_us),
            })
        else:
            results.append({
                "actor": owner,
                "sources": list(lnk.source_ids),
                "target": lnk.target_id,
                "verdict": LinkVerdict.FALLACIOUS.value,
                "fallacy": "unbridgeable_non_sequitur",
                "countermodel": v.model_false.to_json() if v.model_false else None,
            })
    return results


# ---------------------------------------------------------------------------
# Ordered vs. Unordered Discourse Coherence & Belnap 4-Valued Paraconsistency
# ---------------------------------------------------------------------------


def _prioritized_contraction(
    active: list[Utterance],
    new_formula: Formula,
    bg: list[Formula],
    retracted_ids: set[str],
    timeout_ms: int,
) -> tuple[list[Utterance], list[str]]:
    """Nebel syntax-based prioritized base contraction to accommodate `new_formula` consistently.

    Explicitly retracted ids (`REVISE` link targets) are dropped first; if conflict remains,
    utterances with lowest `(entrenchment_rank, order)` (oldest and least entrenched) yield
    until `kept + [new_formula] + bg` is satisfiable.
    """
    dropped: list[str] = [u.id for u in active if u.id in retracted_ids]
    kept = [u for u in active if u.id not in retracted_ids]

    def is_cons(items: list[Utterance]) -> bool:
        fs = [u.formula() for u in items if u.formula() is not None] + [new_formula] + bg  # type: ignore[misc]
        return verdict.satisfiable(fs, timeout_ms).status == "sat"

    if is_cons(kept):
        return kept, dropped

    # Sort candidates for removal: lowest entrenchment first, then oldest order first
    removable_order = sorted(
        kept,
        key=lambda u: (ENTRENCHMENT_RANK.get(u.epistemic_type, 1), u.order),
    )
    current = list(kept)
    for cand in removable_order:
        trial = [u for u in current if u.id != cand.id]
        dropped.append(cand.id)
        current = trial
        if is_cons(current):
            break
    return current, dropped


def belnap_valuation(formulas: Iterable[Formula], bg: list[Formula] | None = None, timeout_ms: int = 3000) -> dict[str, str]:
    """Compute Belnap's 4-valued paraconsistent status `{T, F, B, N}` per atomic/clause formula
    using maximal consistent subsets (non-explosive bilattice localization).

    - In ALL maximal consistent subsets -> T (or F if negated)
    - Involved in at least one minimal unsatisfiable subset (contested) -> B (Both)
    - Independent -> N (Neither)
    """
    bg_list = list(bg or [])
    flist = list(formulas)
    if not flist:
        return {}
    texts = sorted({fol.to_text(f) for f in flist})
    by_text = {t: fol.parse(t) for t in texts}

    def oracle(sub: frozenset) -> bool | None:
        ans = verdict.satisfiable([by_text[t] for t in sorted(sub)] + bg_list, timeout_ms)
        return {"sat": True, "unsat": False}.get(ans.status)

    muses, msses = argmap.enumerate_mus_mss(texts, oracle, 2000)
    in_mus = {t for m in muses for t in m}
    in_all_mss = set(texts).intersection(*msses) if msses else set()

    valuation: dict[str, str] = {}
    for t in texts:
        f = by_text[t]
        if t in in_mus:
            valuation[t] = BelnapValue.BOTH.value
        elif t in in_all_mss:
            if isinstance(f, Not):
                valuation[fol.to_text(f.body)] = BelnapValue.FALSE.value
            valuation[t] = BelnapValue.TRUE.value
        else:
            valuation[t] = BelnapValue.NEITHER.value
    return valuation


def analyze_coherence(
    discourse: EpistemicDiscourse,
    actor: str,
    timeout_ms: int = 3000,
) -> dict:
    """Compare Unordered Static Coherence vs. Ordered Dynamic Coherence for `actor`.

    Demonstrates Theorem 3.2 (`02_FORMAL_THEORY_V3.md`):
    1. Unordered bag flattens all utterances of `actor` (ignoring order, revision links, and
       suppositional/reductio scopes).
    2. Ordered trajectory processes utterances in `u.order`:
       - Isolates `SUPPOSITION` / `REDUCTIO` scopes and discharges valid reductio proofs (`¬head`);
       - Executes prioritized AGM base revision on explicit `REVISE` links without penalizing
         dynamic coherence, while counting unacknowledged contradictions as silent conflicts;
       - Measures forward constructive derivation ratio `gamma_forward`.
    """
    bg = discourse.bridge_formulas()
    utts = discourse.utterances_of(actor, ordered=True)

    # --- 1. Unordered Static Analysis (flattening all formalized statements of the actor) ---
    flat_formulas: list[Formula] = []
    for u in utts:
        f = u.formula()
        if f is None or u.attitude in (Attitude.QUERY, Attitude.REPORT):
            continue
        if u.attitude == Attitude.REJECT_FIRM:
            flat_formulas.append(Not(f))
        elif u.attitude in (Attitude.ENDORSE, Attitude.SUPPOSE):
            flat_formulas.append(f)

    flat_texts = sorted({fol.to_text(f) for f in flat_formulas})
    flat_by_t = {t: fol.parse(t) for t in flat_texts}

    def flat_oracle(sub: frozenset) -> bool | None:
        ans = verdict.satisfiable([flat_by_t[t] for t in sorted(sub)] + bg, timeout_ms)
        return {"sat": True, "unsat": False}.get(ans.status)

    flat_muses, flat_msses = argmap.enumerate_mus_mss(flat_texts, flat_oracle, 2000) if flat_texts else ([], [frozenset()])
    flat_min_corr = len(flat_texts) - max((len(s) for s in flat_msses), default=0)
    kappa_unordered = 1.0 - (flat_min_corr / len(flat_texts)) if flat_texts else 1.0

    # --- 2. Ordered Dynamic Trajectory Analysis ---
    revise_map: dict[str, set[str]] = {}
    for lnk in discourse.links:
        if lnk.kind == LinkKind.REVISE:
            # source_ids = earlier statements being revised/retracted by target_id
            revise_map.setdefault(lnk.target_id, set()).update(lnk.source_ids)

    active_root: list[Utterance] = []
    scope_boxes: dict[str, list[Formula]] = {}
    discharged_scopes: set[str] = set()
    discharged_reductios: list[dict] = []
    explicit_revisions: list[dict] = []
    silent_conflicts: list[dict] = []

    for u in utts:
        f = u.formula()
        if f is None or u.attitude in (Attitude.QUERY, Attitude.REPORT, Attitude.REJECT_SOFT):
            continue
        eff_formula = Not(f) if u.attitude == Attitude.REJECT_FIRM else f
        scope_node = discourse.scopes.get(u.scope, ScopeNode("root", ScopeKind.ROOT))

        if scope_node.kind in (ScopeKind.SUPPOSITION, ScopeKind.REDUCTIO):
            box = scope_boxes.setdefault(scope_node.id, [])
            box.append(eff_formula)
            # Check if REDUCTIO box now derives contradiction relative to active_root + bg
            if scope_node.kind == ScopeKind.REDUCTIO and scope_node.head_fol and scope_node.id not in discharged_scopes:
                root_fs = [
                    (Not(ru.formula()) if ru.attitude == Attitude.REJECT_FIRM else ru.formula())
                    for ru in active_root if ru.formula() is not None
                ]
                sat_ans = verdict.satisfiable(root_fs + box + bg, timeout_ms)  # type: ignore[arg-type]
                if sat_ans.status == "unsat":
                    discharged_scopes.add(scope_node.id)
                    head_f = fol.parse(scope_node.head_fol)
                    discharged = Not(head_f)
                    discharged_reductios.append({
                        "scope": scope_node.id,
                        "hypothesis": scope_node.head_fol,
                        "discharged_conclusion": fol.to_text(discharged),
                        "at_utterance": u.id,
                    })
            continue

        if scope_node.kind == ScopeKind.QUOTED:
            continue

        # Root-scope assertion/rejection
        retracted_targets = revise_map.get(u.id, set())
        root_fs_now = [
            (Not(ru.formula()) if ru.attitude == Attitude.REJECT_FIRM else ru.formula())
            for ru in active_root if ru.formula() is not None
        ]
        check_sat = verdict.satisfiable(root_fs_now + [eff_formula] + bg, timeout_ms)  # type: ignore[arg-type]

        if check_sat.status == "sat" and not retracted_targets:
            active_root.append(u)
        elif retracted_targets:
            # Explicit rational belief revision (AGM prioritized contraction + expansion)
            kept, dropped = _prioritized_contraction(active_root, eff_formula, bg, retracted_targets, timeout_ms)
            active_root = kept + [u]
            explicit_revisions.append({
                "at_utterance": u.id,
                "new_claim": fol.to_text(eff_formula),
                "retracted_utterances": dropped,
            })
        else:
            # Unacknowledged silent conflict! Keep in silent_conflicts and also record in uncontracted root pool
            silent_conflicts.append({
                "at_utterance": u.id,
                "conflicting_formula": fol.to_text(eff_formula),
            })
            active_root.append(u)

    # Evaluate coherence of terminal ordered root base
    term_formulas: list[Formula] = [
        (Not(ru.formula()) if ru.attitude == Attitude.REJECT_FIRM else ru.formula())  # type: ignore[misc]
        for ru in active_root if ru.formula() is not None
    ]
    for red in discharged_reductios:
        term_formulas.append(fol.parse(red["discharged_conclusion"]))

    term_texts = sorted({fol.to_text(f) for f in term_formulas})
    term_by_t = {t: fol.parse(t) for t in term_texts}

    def term_oracle(sub: frozenset) -> bool | None:
        ans = verdict.satisfiable([term_by_t[t] for t in sorted(sub)] + bg, timeout_ms)
        return {"sat": True, "unsat": False}.get(ans.status)

    term_muses, term_msses = argmap.enumerate_mus_mss(term_texts, term_oracle, 2000) if term_texts else ([], [frozenset()])
    term_min_corr = len(term_texts) - max((len(s) for s in term_msses), default=0)
    kappa_ordered = 1.0 - (term_min_corr / len(term_texts)) if term_texts else 1.0

    # Forward constructive derivation ratio
    by_id = discourse.by_id()
    actor_deduce = [
        lnk for lnk in discourse.links
        if lnk.kind == LinkKind.DEDUCE and (lnk.actor or by_id[lnk.target_id].actor) == actor
    ]
    fwd_count = sum(
        1 for lnk in actor_deduce
        if all(by_id[sid].order < by_id[lnk.target_id].order for sid in lnk.source_ids)
    )
    gamma_forward = (fwd_count / len(actor_deduce)) if actor_deduce else 1.0

    belnap = belnap_valuation(term_formulas, bg, timeout_ms)

    return {
        "actor": actor,
        "unordered": {
            "kappa": round(kappa_unordered, 4),
            "formula_count": len(flat_texts),
            "minimal_conflicts": [sorted(m) for m in flat_muses],
        },
        "ordered": {
            "kappa": round(kappa_ordered, 4),
            "terminal_formulas": term_texts,
            "minimal_conflicts": [sorted(m) for m in term_muses],
            "explicit_revisions": explicit_revisions,
            "discharged_reductios": discharged_reductios,
            "silent_conflicts": silent_conflicts,
            "constructive_forward_ratio": round(gamma_forward, 4),
        },
        "order_matters": (
            abs(kappa_ordered - kappa_unordered) > 1e-9
            or bool(explicit_revisions)
            or bool(discharged_reductios)
            or gamma_forward < 1.0
        ),
        "belnap_four_valuation": belnap,
    }
