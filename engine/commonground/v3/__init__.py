"""Common Ground v3 research suite: actor-attributed epistemic discourse,
ordered vs. unordered coherence, Belnap 4-valued paraconsistency, Two-Part
Generative MDL + Weighted MaxSAT abduction, 4-tier common ground, and
Probabilistic Soft Logic (PSL) / ABA hybrid reasoning.

Builds cleanly atop the frozen v1/v2 engine primitives (`fol`, `verdict`,
`argmap`, `lean`, `model`) without modifying any existing v1/v2 module.
"""

from .discourse import (
    Attitude,
    BelnapValue,
    DeductionLink,
    EpistemicDiscourse,
    EpistemicType,
    LinkKind,
    LinkVerdict,
    ScopeKind,
    ScopeNode,
    Utterance,
    analyze_coherence,
    belnap_valuation,
    elementary_clauses,
    elementary_size,
    synthesize_enthymeme_bridges,
    verify_deduction_links,
)
from .abduce_v3 import (
    AbductionConfigV3,
    AbductionResultV3,
    CandidateAxiomV3,
    abduce_maxsat,
    abduce_v3_bruteforce,
    generative_mdl_cost,
)
from .common_ground_v3 import (
    ActorSystemV3,
    CommonGroundReportV3,
    analyze_common_ground_v3,
    anti_unify_formulas,
)
from .probabilistic import (
    ABARule,
    ABAFramework,
    EpistemicFactorGraph,
    SoftRule,
    solve_aba_grounded,
)
from .lab_api import (
    get_presets,
    get_runtime_status,
    heuristic_split_raw_text,
    list_community_benchmarks,
    run_full_lab_experiment,
    run_pareto_sensitivity_grid,
    save_community_benchmark,
    synthesize_candidates_from_discourse,
    synthesize_psl_and_aba_from_discourse,
    validate_fol_expression,
)

__all__ = [
    "Attitude",
    "BelnapValue",
    "DeductionLink",
    "EpistemicDiscourse",
    "EpistemicType",
    "LinkKind",
    "LinkVerdict",
    "ScopeKind",
    "ScopeNode",
    "Utterance",
    "analyze_coherence",
    "belnap_valuation",
    "elementary_clauses",
    "elementary_size",
    "synthesize_enthymeme_bridges",
    "verify_deduction_links",
    "AbductionConfigV3",
    "AbductionResultV3",
    "CandidateAxiomV3",
    "abduce_maxsat",
    "abduce_v3_bruteforce",
    "generative_mdl_cost",
    "ActorSystemV3",
    "CommonGroundReportV3",
    "analyze_common_ground_v3",
    "anti_unify_formulas",
    "ABARule",
    "ABAFramework",
    "EpistemicFactorGraph",
    "SoftRule",
    "solve_aba_grounded",
    "get_presets",
    "get_runtime_status",
    "heuristic_split_raw_text",
    "run_full_lab_experiment",
    "synthesize_candidates_from_discourse",
    "validate_fol_expression",
]
