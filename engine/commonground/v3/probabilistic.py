"""Probabilistic Soft Logic (PSL) / Epistemic Factor Graph and Structured
Assumption-Based Argumentation (ABA) Engines.

Implements the non-classical and continuous reasoning strata of the Stratified
Neuro-Symbolic Epistemic Architecture (`docs/research_v3/03_PARADIGM_EVALUATION_AND_LEAN4.md`):

1. `EpistemicFactorGraph` (PSL / Hinge-Loss Markov Random Field, Bach et al. 2017;
   Hunter, Polberg & Thimm 2020):
   - Pure-Python (`math`) convex solver with zero external numerical wheel dependencies,
     keeping `engine/requirements.txt` lightweight and CI-reproducible;
   - Relaxes truth values to continuous credences `I(p) in [0, 1]` using Lukasiewicz
     t-norm potentials;
   - Solves exact convex MAP inference over soft support rules, attack constraints,
     and prior credences without classical explosion;
   - Measures interventional contrastive lift `Delta I(c | Gamma)` and infers MAP
     posterior credences over latent unstated root hypotheses.

2. `ABAFramework` & `solve_aba_grounded` (Bondarenko, Dung, Kowalski & Toni 1997):
   - Models structured defeasible reasoning via strict/assumption-backed inference
     rules and assumption contraries, computing minimal argument trees, undercutting/
     rebutting attacks, and Dung's grounded skeptical extension.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math


def _clip01(val: float) -> float:
    if val <= 0.0:
        return 0.0
    if val >= 1.0:
        return 1.0
    return float(val)


@dataclass(frozen=True)
class SoftRule:
    """Weighted Lukasiewicz soft rule:
    - If `is_attack=False`: `(b_1 ∧ ... ∧ b_k) => target`
      distance `d(I) = max(0, sum(I(b_i)) - (k - 1) - I(target))`
    - If `is_attack=True`: `(b_1 ∧ ... ∧ b_k) => ¬target`
      distance `d(I) = max(0, sum(I(b_i)) - (k - 1) - (1 - I(target)))`
    """

    body: tuple[str, ...]
    target: str
    weight: float = 1.0
    is_attack: bool = False
    squared: bool = True
    label: str = ""


class EpistemicFactorGraph:
    """Convex Hinge-Loss MRF / Probabilistic Soft Logic (PSL) epistemic network."""

    def __init__(self) -> None:
        self.atoms: list[str] = []
        self._idx: dict[str, int] = {}
        self.priors: dict[str, tuple[float, float]] = {}  # atom -> (target_credence, weight)
        self.rules: list[SoftRule] = []
        self.latent_roots: set[str] = set()

    def add_atom(
        self,
        name: str,
        prior: float | None = None,
        prior_weight: float = 1.0,
        latent_root: bool = False,
    ) -> None:
        if name not in self._idx:
            self._idx[name] = len(self.atoms)
            self.atoms.append(name)
        if prior is not None:
            if not 0.0 <= prior <= 1.0:
                raise ValueError(f"prior credence must be in [0, 1], got {prior}")
            self.priors[name] = (float(prior), float(prior_weight))
        if latent_root:
            self.latent_roots.add(name)

    def add_rule(
        self,
        body: list[str] | tuple[str, ...],
        target: str,
        weight: float = 1.0,
        is_attack: bool = False,
        squared: bool = True,
        label: str = "",
    ) -> None:
        for b in body:
            self.add_atom(b)
        self.add_atom(target)
        self.rules.append(SoftRule(tuple(body), target, float(weight), is_attack, squared, label))

    def energy_and_grad(self, x: list[float], clamp: dict[int, float]) -> tuple[float, list[float]]:
        grad = [0.0] * len(x)
        energy = 0.0

        # Prior quadratic potentials: w * (x_i - p_i)^2
        for name, (p_val, w) in self.priors.items():
            idx = self._idx[name]
            if idx in clamp:
                continue
            diff = x[idx] - p_val
            energy += w * (diff * diff)
            grad[idx] += 2.0 * w * diff

        # Lukasiewicz hinge-loss rule potentials
        for r in self.rules:
            k = len(r.body)
            b_idxs = [self._idx[b] for b in r.body]
            t_idx = self._idx[r.target]
            body_sum = sum(x[i] for i in b_idxs) - (k - 1)
            if not r.is_attack:
                viol = body_sum - x[t_idx]
                t_sign = -1.0
            else:
                viol = body_sum + x[t_idx] - 1.0
                t_sign = 1.0

            if viol > 0.0:
                if r.squared:
                    energy += r.weight * (viol * viol)
                    scale = 2.0 * r.weight * viol
                else:
                    energy += r.weight * viol
                    scale = r.weight
                for i in b_idxs:
                    if i not in clamp:
                        grad[i] += scale
                if t_idx not in clamp:
                    grad[t_idx] += scale * t_sign

        return float(energy), grad

    def infer_map(
        self,
        evidence: dict[str, float] | None = None,
        max_iters: int = 800,
        tol: float = 1e-8,
    ) -> dict:
        """Exact global MAP optimization over `[0, 1]^n` via Nesterov-accelerated
        projected gradient descent with adaptive backtracking line search."""
        if not self.atoms and not evidence:
            return {
                "credences": {},
                "latent_root_posteriors": {},
                "total_energy": 0.0,
                "continuous_coherence": 1.0,
                "rule_tensions": [],
            }

        clamp: dict[int, float] = {}
        for name, val in (evidence or {}).items():
            self.add_atom(name)
            clamp[self._idx[name]] = _clip01(float(val))

        n = len(self.atoms)
        x = [0.5] * n
        for name, (p_val, _) in self.priors.items():
            x[self._idx[name]] = p_val
        for idx, val in clamp.items():
            x[idx] = val

        y = list(x)
        lr = 0.05
        prev_e, _ = self.energy_and_grad(x, clamp)

        for step in range(1, max_iters + 1):
            e_y, g = self.energy_and_grad(y, clamp)
            norm_g = math.sqrt(sum(gi * gi for gi in g))
            if norm_g < tol:
                break

            step_lr = lr
            x_next = x
            for _ in range(12):
                cand = [_clip01(y[i] - step_lr * g[i]) for i in range(n)]
                for idx, val in clamp.items():
                    cand[idx] = val
                e_cand, _ = self.energy_and_grad(cand, clamp)
                if e_cand <= e_y + 1e-12:
                    x_next = cand
                    break
                step_lr *= 0.5
            else:
                x_next = [_clip01(x[i] - 1e-4 * g[i]) for i in range(n)]
                for idx, val in clamp.items():
                    x_next[idx] = val

            momentum = (step - 1.0) / (step + 2.0)
            y = [_clip01(x_next[i] + momentum * (x_next[i] - x[i])) for i in range(n)]
            for idx, val in clamp.items():
                y[idx] = val

            cur_e, _ = self.energy_and_grad(x_next, clamp)
            if abs(prev_e - cur_e) < tol and step > 20:
                x = x_next
                prev_e = cur_e
                break
            x = x_next
            prev_e = cur_e

        credences = {name: round(float(x[self._idx[name]]), 4) for name in self.atoms}
        tensions: list[dict] = []
        for r in self.rules:
            k = len(r.body)
            body_sum = sum(x[self._idx[b]] for b in r.body) - (k - 1)
            raw_v = body_sum - x[self._idx[r.target]] if not r.is_attack else body_sum + x[self._idx[r.target]] - 1.0
            viol = max(0.0, raw_v)
            penalty = r.weight * (viol * viol if r.squared else viol)
            tensions.append({
                "rule": r.label or f"{' & '.join(r.body)} => {'~' if r.is_attack else ''}{r.target}",
                "violation": round(float(viol), 4),
                "weighted_energy": round(float(penalty), 5),
            })
        tensions.sort(key=lambda d: -d["weighted_energy"])

        coherence_score = float(math.exp(-prev_e / max(1, len(self.rules))))
        latent_posteriors = {k: credences[k] for k in sorted(self.latent_roots)}

        return {
            "credences": credences,
            "latent_root_posteriors": latent_posteriors,
            "total_energy": round(prev_e, 6),
            "continuous_coherence": round(coherence_score, 4),
            "rule_tensions": tensions,
        }

    def inductive_lift(
        self,
        premises: list[str],
        conclusion: str,
        base_evidence: dict[str, float] | None = None,
    ) -> float:
        """Compute interventional contrastive support lift:
        `I*(conclusion | premises=1, base) - I*(conclusion | premises=0, base)`."""
        base = dict(base_evidence or {})
        neg_ev = {**base, **{p: 0.0 for p in premises}}
        pos_ev = {**base, **{p: 1.0 for p in premises}}
        neg_res = self.infer_map(neg_ev)
        pos_res = self.infer_map(pos_ev)
        return round(pos_res["credences"][conclusion] - neg_res["credences"][conclusion], 4)


# ---------------------------------------------------------------------------
# Structured Assumption-Based Argumentation (ABA, Bondarenko et al. 1997)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ABARule:
    antecedents: tuple[str, ...]
    consequent: str


@dataclass
class ABAFramework:
    """Flat Assumption-Based Argumentation framework `<L, R, A, contrary>`."""

    assumptions: set[str] = field(default_factory=set)
    contrary: dict[str, str] = field(default_factory=dict)   # assumption a -> its contrary c(a)
    rules: list[ABARule] = field(default_factory=list)

    def closure(self, active_assumptions: set[str]) -> set[str]:
        """Forward-chaining deductive closure from `active_assumptions` under `self.rules`."""
        derived = set(active_assumptions)
        changed = True
        while changed:
            changed = False
            for r in self.rules:
                if r.consequent not in derived and all(ant in derived for ant in r.antecedents):
                    derived.add(r.consequent)
                    changed = True
        return derived


def _prune_supersets(sets: list[frozenset[str]]) -> list[frozenset[str]]:
    unique = sorted(set(sets), key=lambda s: (len(s), sorted(s)))
    minimal: list[frozenset[str]] = []
    for cand in unique:
        if not any(prior <= cand for prior in minimal):
            minimal.append(cand)
    return minimal


def solve_aba_grounded(framework: ABAFramework) -> dict:
    """Compute Dung's skeptical Grounded Extension over `framework` (flat Horn ABA)
    via exact goal-directed backward-chaining minimal-support trees."""
    assumps = sorted(framework.assumptions)
    assump_set = set(assumps)
    rules_by_head: dict[str, list[ABARule]] = {}
    for r in framework.rules:
        rules_by_head.setdefault(r.consequent, []).append(r)

    def min_supports(goal: str, visiting: frozenset[str]) -> list[frozenset[str]]:
        found: list[frozenset[str]] = []
        if goal in assump_set:
            found.append(frozenset([goal]))
        next_vis = visiting | {goal}
        for r in rules_by_head.get(goal, ()):
            if any(ant in next_vis for ant in r.antecedents):
                continue
            if not r.antecedents:
                return [frozenset()]
            acc: list[frozenset[str]] = [frozenset()]
            possible = True
            for ant in r.antecedents:
                ant_sups = min_supports(ant, next_vis)
                if not ant_sups:
                    possible = False
                    break
                acc = _prune_supersets([s1 | s2 for s1 in acc for s2 in ant_sups])
            if possible:
                found.extend(acc)
        return _prune_supersets(found)

    attackers_of: dict[str, list[frozenset[str]]] = {}
    for a in assumps:
        c_a = framework.contrary.get(a)
        attackers_of[a] = min_supports(c_a, frozenset()) if c_a else []

    accepted: set[str] = set()
    while True:
        cl_e = framework.closure(accepted)
        defeated_assumps = {b for b in assumps if framework.contrary.get(b) in cl_e}
        newly_defended = {
            a for a in assumps
            if all(bool(att & defeated_assumps) for att in attackers_of[a])
        }
        if newly_defended == accepted:
            break
        accepted = newly_defended

    grounded_claims = sorted(framework.closure(accepted))
    defeated = sorted(b for b in assumps if framework.contrary.get(b) in grounded_claims)
    undecided = sorted(set(assumps) - accepted - set(defeated))

    return {
        "grounded_assumptions": sorted(accepted),
        "defeated_assumptions": defeated,
        "undecided_assumptions": undecided,
        "grounded_conclusions": grounded_claims,
        "minimal_attackers": {a: [sorted(s) for s in attackers_of[a]] for a in assumps if attackers_of[a]},
    }
