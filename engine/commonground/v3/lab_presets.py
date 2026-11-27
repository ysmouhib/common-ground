"""Curated scientific presets for the Common Ground v3 Open-Source Experimental Lab.

Each preset is a complete, self-contained experiment payload that visitors can run,
modify, reorder, ablate, and export in the browser.
"""

from __future__ import annotations

PRESETS: list[dict] = [
    {
        "id": "swiss-co2-2021",
        "title": "Swiss CO2 Referendum (2021) — Hidden Fairness Common Ground",
        "badge": "Flagship · Multi-Actor + Lean 4",
        "category": "Debate & Root Abduction",
        "summary": (
            "Official arguments from the 13 June 2021 Swiss CO2-Law vote (Yes vs. No). "
            "Demonstrates how v2 flat parsimony abstains (0% derived) and silos Fair(law) vs. Unjust(law), "
            "whereas v3 Two-Part MDL + MaxSAT recovers generative root axioms and proves both camps share "
            "the normative root ∀l (Worthy(l) → Fair(l)) (Regime III: Empirical Dispute under Shared Values)."
        ),
        "config": {
            "lam": 0.25,
            "mu_derived": 0.45,
            "charge_mode": "linear",
            "sharing_discount": 0.65,
            "use_lean": False,
        },
        "ontological_bridges": [
            "∀x (Unjust(x) → ¬Fair(x))",
        ],
        "scopes": [
            {"id": "root", "kind": "root", "parent": None, "head_fol": None},
        ],
        "utterances": [
            {
                "id": "yes-1",
                "actor": "yes_camp",
                "order": 1,
                "text": "The CO2 levy raises petrol and diesel prices by up to 12 Rappen per litre.",
                "fol_text": "RaisesFuelPrice(law)",
                "attitude": "endorse",
                "epistemic_type": "empirical",
                "scope": "root",
                "is_derived_claim": False,
                "is_focal_conclusion": False,
            },
            {
                "id": "yes-2",
                "actor": "yes_camp",
                "order": 2,
                "text": "Because revenue is refunded per capita via health insurers, the law is fair and social.",
                "fol_text": "Fair(law)",
                "attitude": "endorse",
                "epistemic_type": "value",
                "scope": "root",
                "is_derived_claim": True,
                "is_focal_conclusion": False,
            },
            {
                "id": "yes-3",
                "actor": "yes_camp",
                "order": 3,
                "text": "Therefore Switzerland should enact the revised CO2 law.",
                "fol_text": "Worthy(law)",
                "attitude": "endorse",
                "epistemic_type": "value",
                "scope": "root",
                "is_derived_claim": True,
                "is_focal_conclusion": True,
            },
            {
                "id": "no-1",
                "actor": "no_camp",
                "order": 4,
                "text": "Petrol and diesel become 12 Rappen per litre more expensive.",
                "fol_text": "RaisesFuelPrice(law)",
                "attitude": "endorse",
                "epistemic_type": "empirical",
                "scope": "root",
                "is_derived_claim": False,
                "is_focal_conclusion": False,
            },
            {
                "id": "no-2",
                "actor": "no_camp",
                "order": 5,
                "text": "The law disproportionately burdens low- and middle-income households.",
                "fol_text": "NetHitsLowIncome(law)",
                "attitude": "endorse",
                "epistemic_type": "empirical",
                "scope": "root",
                "is_derived_claim": True,
                "is_focal_conclusion": False,
            },
            {
                "id": "no-3",
                "actor": "no_camp",
                "order": 6,
                "text": "That burden makes the CO2 law unjust.",
                "fol_text": "Unjust(law)",
                "attitude": "endorse",
                "epistemic_type": "value",
                "scope": "root",
                "is_derived_claim": True,
                "is_focal_conclusion": False,
            },
            {
                "id": "no-4",
                "actor": "no_camp",
                "order": 7,
                "text": "Therefore the CO2 law must be rejected.",
                "fol_text": "¬Worthy(law)",
                "attitude": "endorse",
                "epistemic_type": "value",
                "scope": "root",
                "is_derived_claim": True,
                "is_focal_conclusion": True,
            },
        ],
        "links": [
            {"source_ids": ["yes-1"], "target_id": "yes-3", "kind": "deduce"},
            {"source_ids": ["yes-3"], "target_id": "yes-2", "kind": "deduce"},
            {"source_ids": ["no-1"], "target_id": "no-2", "kind": "deduce"},
            {"source_ids": ["no-2"], "target_id": "no-3", "kind": "deduce"},
            {"source_ids": ["no-3"], "target_id": "no-4", "kind": "deduce"},
        ],
        "candidates": [
            {
                "id": "N_fair",
                "actor": "*",
                "fol_text": "∀l (Worthy(l) → Fair(l))",
                "plausibility": 0.92,
                "epistemic_type": "value",
                "note": "Shared normative root: any worthy public law must be socially fair",
            },
            {
                "id": "N_unj",
                "actor": "*",
                "fol_text": "∀l (NetHitsLowIncome(l) → Unjust(l))",
                "plausibility": 0.92,
                "epistemic_type": "value",
                "note": "Shared normative root: net burden on low-income households is unjust",
            },
            {
                "id": "Y_reb",
                "actor": "yes_camp",
                "fol_text": "EcoRebateOffsets(law)",
                "plausibility": 0.86,
                "epistemic_type": "empirical",
                "note": "Empirical premise (Yes): per-capita health-insurer rebate offsets fuel levy",
            },
            {
                "id": "Y_rule",
                "actor": "yes_camp",
                "fol_text": "∀l ((RaisesFuelPrice(l) ∧ EcoRebateOffsets(l)) → Worthy(l))",
                "plausibility": 0.85,
                "epistemic_type": "rule",
                "note": "Policy rule (Yes): price signal + progressive rebate makes climate law worthy",
            },
            {
                "id": "N_noreb",
                "actor": "no_camp",
                "fol_text": "¬EcoRebateOffsets(law)",
                "plausibility": 0.85,
                "epistemic_type": "empirical",
                "note": "Empirical premise (No): rural families face net costs despite rebate",
            },
            {
                "id": "N_hit",
                "actor": "no_camp",
                "fol_text": "∀l ((RaisesFuelPrice(l) ∧ ¬EcoRebateOffsets(l)) → NetHitsLowIncome(l))",
                "plausibility": 0.88,
                "epistemic_type": "rule",
                "note": "Causal rule (No): uncompensated fuel levy hits low-income households",
            },
        ],
        "psl_model": {
            "atoms": [
                {"name": "RaisesFuelPrice", "prior": 0.95, "weight": 4.0, "latent": False},
                {"name": "EcoRebateActive", "prior": 0.50, "weight": 0.5, "latent": True},
                {"name": "NormFairnessRequired", "prior": 0.90, "weight": 3.0, "latent": True},
                {"name": "NetHitsLowIncome", "prior": None, "weight": 1.0, "latent": False},
                {"name": "FairLaw", "prior": None, "weight": 1.0, "latent": False},
                {"name": "SupportLaw", "prior": None, "weight": 1.0, "latent": False},
            ],
            "rules": [
                {"body": ["RaisesFuelPrice"], "target": "NetHitsLowIncome", "weight": 2.0, "is_attack": False, "label": "Fuel rise burdens commuters (ceteris paribus)"},
                {"body": ["EcoRebateActive"], "target": "NetHitsLowIncome", "weight": 3.5, "is_attack": True, "label": "Eco-rebate undercuts low-income burden"},
                {"body": ["NetHitsLowIncome"], "target": "FairLaw", "weight": 4.0, "is_attack": True, "label": "Low-income burden implies unfairness"},
                {"body": ["EcoRebateActive"], "target": "FairLaw", "weight": 2.5, "is_attack": False, "label": "Progressive rebate supports fairness"},
                {"body": ["SupportLaw", "NormFairnessRequired"], "target": "FairLaw", "weight": 4.0, "is_attack": False, "label": "Supporting law requires fairness"},
            ],
            "evidence": {"SupportLaw": 0.0, "FairLaw": 0.05, "NetHitsLowIncome": 0.95},
        },
    },
    {
        "id": "swiss-co2-full-golden",
        "title": "Swiss CO2 Golden Corpus (13 Claims, AUDIT-3 Benchmark)",
        "badge": "Golden Benchmark · 13 Claims",
        "category": "Debate & Root Abduction",
        "summary": (
            "Exact 13 statements and 16 candidate axioms from examples/co2-2021/golden.json. "
            "Switch Charge Mode between 'linear' (v3 Two-Part MDL) and 'v2_flat' to watch "
            "derived share δ jump from 0.0% (total abstention) to 71.4% (Yes) and 83.3% (No) in seconds."
        ),
        "config": {
            "lam": 0.30,
            "mu_derived": 0.35,
            "charge_mode": "linear",
            "sharing_discount": 0.50,
            "use_lean": False,
        },
        "ontological_bridges": [
            "∀x (Unjust(x) → ¬Fair(x))",
        ],
        "scopes": [{"id": "root", "kind": "root", "parent": None, "head_fol": None}],
        "utterances": [
            {"id": "yes-1", "actor": "yes", "order": 1, "text": "Die Schweiz ist vom Klimawandel besonders stark betroffen.", "fol_text": "StronglyAffected(switzerland, climate)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "yes-2", "actor": "yes", "order": 2, "text": "Wenn Gletscher schmelzen und Erdrutsche Häuser verschütten, führt dies zu hohen Kosten.", "fol_text": "(GlacierMelting ∨ LandslideDamage) → HighCosts(pop, econ)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "yes-4", "actor": "yes", "order": 3, "text": "Wie andere Staaten muss auch die Schweiz jetzt ihre Verantwortung wahrnehmen.", "fol_text": "Responsible(switzerland, climate)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "yes-3", "actor": "yes", "order": 4, "text": "Nichtstun ist deshalb keine Option.", "fol_text": "NotAnOption(doingNothing)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": True},
            {"id": "yes-5", "actor": "yes", "order": 5, "text": "Das Gesetz unterstützt klimafreundliche Investitionen; dadurch entstehen Arbeitsplätze.", "fol_text": "SupportsGreenInvestment(law) ∧ CreatesFutureJobs(law)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "yes-6", "actor": "yes", "order": 6, "text": "Das Gesetz ist fair und sozial.", "fol_text": "Fair(law) ∧ Social(law)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "yes-7", "actor": "yes", "order": 7, "text": "Mit dem Gesetz reduzieren wir die Abhängigkeit von ausländischen Erdölkonzernen.", "fol_text": "ReducesDependency(law, foreignOil) ∧ InvestsLocally(law)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "no-1", "actor": "no", "order": 8, "text": "Benzin und Diesel werden 12 Rappen pro Liter teurer.", "fol_text": "PriceRise(petrol) ∧ PriceRise(diesel)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "no-2", "actor": "no", "order": 9, "text": "Für eine vierköpfige Familie verteuern Abgaben den Lebensunterhalt um bis zu Fr. 1000.", "fol_text": "CostsRise(averageFamily, high)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "no-4", "actor": "no", "order": 10, "text": "Die Schweiz trägt gerade einmal 0,1% zum weltweiten CO2-Ausstoss bei.", "fol_text": "TinyShareOfEmissions(switzerland)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "no-3", "actor": "no", "order": 11, "text": "Das CO2-Gesetz hat keinerlei Einfluss auf das Klima.", "fol_text": "NoEffectOnClimate(law)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": True},
            {"id": "no-5", "actor": "no", "order": 12, "text": "Das Gesetz trifft vor allem mittlere und untere Einkommen; das ist ungerecht.", "fol_text": "MainlyHitsLowIncome(law) ∧ Unjust(law)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "no-6", "actor": "no", "order": 13, "text": "Ein radikales Gesetz, das nur auf Verbote und Vorschriften setzt.", "fol_text": "Radical(law) ∧ OnlyBansAndRules(law)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
        ],
        "links": [
            {"source_ids": ["yes-1"], "target_id": "yes-4", "kind": "deduce"},
            {"source_ids": ["yes-4"], "target_id": "yes-3", "kind": "deduce"},
            {"source_ids": ["no-4"], "target_id": "no-3", "kind": "deduce"},
        ],
        "candidates": [
            {"id": "YA3", "actor": "yes", "fol_text": "∀x (StronglyAffected(x, climate) → Responsible(x, climate))", "plausibility": 0.90, "epistemic_type": "value", "note": "Vulnerability grounds responsibility"},
            {"id": "YA4", "actor": "yes", "fol_text": "∀x (Responsible(x, climate) → NotAnOption(doingNothing))", "plausibility": 0.85, "epistemic_type": "value", "note": "Responsibility rules out inaction"},
            {"id": "YAF", "actor": "yes", "fol_text": "GreenInvestmentLaw(law)", "plausibility": 0.80, "epistemic_type": "empirical", "note": "Classification of the CO2 law"},
            {"id": "YA5", "actor": "yes", "fol_text": "∀l (GreenInvestmentLaw(l) → (SupportsGreenInvestment(l) ∧ CreatesFutureJobs(l)))", "plausibility": 0.75, "epistemic_type": "rule", "note": "Green investment creates jobs"},
            {"id": "YA6", "actor": "yes", "fol_text": "∀l (GreenInvestmentLaw(l) → (Fair(l) ∧ Social(l)))", "plausibility": 0.70, "epistemic_type": "value", "note": "Fair and social design"},
            {"id": "YA7", "actor": "yes", "fol_text": "∀l (GreenInvestmentLaw(l) → (ReducesDependency(l, foreignOil) ∧ InvestsLocally(l)))", "plausibility": 0.75, "epistemic_type": "rule", "note": "Reduces oil dependency"},
            {"id": "NA1", "actor": "no", "fol_text": "CO2Law(law) ∧ AppliesTo(law, switzerland)", "plausibility": 0.95, "epistemic_type": "empirical", "note": "Classification of the CO2 law"},
            {"id": "NA2", "actor": "no", "fol_text": "∀l (CO2Law(l) → (PriceRise(petrol) ∧ PriceRise(diesel) ∧ CostsRise(averageFamily, high)))", "plausibility": 0.80, "epistemic_type": "rule", "note": "Fuel & family cost impact"},
            {"id": "NA4", "actor": "no", "fol_text": "∀l ∀c ((CO2Law(l) ∧ AppliesTo(l, c) ∧ TinyShareOfEmissions(c)) → NoEffectOnClimate(l))", "plausibility": 0.85, "epistemic_type": "rule", "note": "0.1% emitter efficacy thesis"},
            {"id": "NA5", "actor": "no", "fol_text": "∀l (CO2Law(l) → (MainlyHitsLowIncome(l) ∧ Unjust(l)))", "plausibility": 0.75, "epistemic_type": "value", "note": "Distributional injustice"},
            {"id": "NA6", "actor": "no", "fol_text": "∀l (CO2Law(l) → (Radical(l) ∧ OnlyBansAndRules(l)))", "plausibility": 0.70, "epistemic_type": "value", "note": "Regulatory character"},
        ],
        "psl_model": None,
    },
    {
        "id": "sunstein-overlapping-consensus",
        "title": "Clean Grid Act — Overlapping Consensus (Regime II)",
        "badge": "Regime II · Disjoint Roots",
        "category": "Common Ground Taxonomy",
        "summary": (
            "Two actors (Eco-Progressive and Energy-Nationalist) both endorse Adopt(cleanGridAct), "
            "creating Tier-1 surface consensus, yet Tier-3 reveals zero shared normative root values "
            "(Sunstein's 'Incompletely Theorized Agreement') plus an anti-unified structural schema."
        ),
        "config": {
            "lam": 0.25,
            "mu_derived": 0.45,
            "charge_mode": "linear",
            "sharing_discount": 0.50,
            "use_lean": False,
        },
        "ontological_bridges": [],
        "scopes": [{"id": "root", "kind": "root", "parent": None, "head_fol": None}],
        "utterances": [
            {"id": "ep-1", "actor": "eco_progressive", "order": 1, "text": "The Clean Grid Act rapidly decarbonizes electricity generation.", "fol_text": "Achieves(cleanGridAct, decarbonization)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "ep-2", "actor": "eco_progressive", "order": 2, "text": "Therefore parliament should adopt the Clean Grid Act.", "fol_text": "Adopt(cleanGridAct)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": True},
            {"id": "en-1", "actor": "energy_nationalist", "order": 3, "text": "The Clean Grid Act eliminates dependence on foreign gas imports.", "fol_text": "Achieves(cleanGridAct, energyAutarky)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "en-2", "actor": "energy_nationalist", "order": 4, "text": "Therefore parliament should adopt the Clean Grid Act.", "fol_text": "Adopt(cleanGridAct)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": True},
        ],
        "links": [
            {"source_ids": ["ep-1"], "target_id": "ep-2", "kind": "deduce"},
            {"source_ids": ["en-1"], "target_id": "en-2", "kind": "deduce"},
        ],
        "candidates": [
            {"id": "EP_val", "actor": "eco_progressive", "fol_text": "∀p (Achieves(p, decarbonization) → Adopt(p))", "plausibility": 0.90, "epistemic_type": "value", "note": "Climate justice imperative"},
            {"id": "EN_val", "actor": "energy_nationalist", "fol_text": "∀p (Achieves(p, energyAutarky) → Adopt(p))", "plausibility": 0.90, "epistemic_type": "value", "note": "National sovereignty imperative"},
        ],
        "psl_model": None,
    },
    {
        "id": "ordered-reductio-and-revision",
        "title": "Ordered vs. Unordered Discourse — Reductio & Belief Revision",
        "badge": "Order Matters · SDRT + AGM",
        "category": "Discourse Coherence",
        "summary": (
            "Single-actor philosophical & policy reflection combining a proof by contradiction "
            "(reductio scope) and an explicit evidence-driven belief revision. Flattening into an "
            "unordered set misdiagnoses inconsistency (κ_unord = 0.67), whereas ordered trajectory "
            "analysis confirms κ_ord = 1.00! Try reordering utterances in the Studio."
        ),
        "config": {
            "lam": 0.25,
            "mu_derived": 0.40,
            "charge_mode": "linear",
            "sharing_discount": 0.50,
            "use_lean": False,
        },
        "ontological_bridges": [],
        "scopes": [
            {"id": "root", "kind": "root", "parent": None, "head_fol": None},
            {"id": "sup_zero", "kind": "reductio", "parent": "root", "head_fol": "ZeroImpact(smallState)"},
        ],
        "utterances": [
            {"id": "m1", "actor": "analyst", "order": 1, "text": "Initially I assumed flat eco-rebates miss low-income renters.", "fol_text": "¬RebateReachesRenters", "attitude": "endorse", "epistemic_type": "belief", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "m2", "actor": "analyst", "order": 2, "text": "Mandatory health-insurance registries cover 100% of residents including renters.", "fol_text": "UniversalRegistryPayout", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "m3", "actor": "analyst", "order": 3, "text": "Given the registry mechanism, I revise my earlier belief: rebates do reach renters.", "fol_text": "RebateReachesRenters", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "m4", "actor": "analyst", "order": 4, "text": "If every small state's emissions had zero impact, all small states combined would have zero impact.", "fol_text": "ZeroImpact(smallState) → ZeroAggregateImpact", "attitude": "endorse", "epistemic_type": "rule", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "m5", "actor": "analyst", "order": 5, "text": "Yet small emitters jointly account for over a third of global emissions (non-zero aggregate).", "fol_text": "¬ZeroAggregateImpact", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "m6", "actor": "analyst", "order": 6, "text": "[Suppose for reductio] Suppose a small state's action has zero impact.", "fol_text": "ZeroImpact(smallState)", "attitude": "suppose", "epistemic_type": "belief", "scope": "sup_zero", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "m7", "actor": "analyst", "order": 7, "text": "[Inside reductio] Then the aggregate impact would be zero — contradiction!", "fol_text": "ZeroAggregateImpact", "attitude": "suppose", "epistemic_type": "belief", "scope": "sup_zero", "is_derived_claim": True, "is_focal_conclusion": False},
        ],
        "links": [
            {"source_ids": ["m1"], "target_id": "m3", "kind": "revise"},
            {"source_ids": ["m2"], "target_id": "m3", "kind": "deduce"},
        ],
        "candidates": [
            {"id": "C_reg", "actor": "analyst", "fol_text": "UniversalRegistryPayout → RebateReachesRenters", "plausibility": 0.92, "epistemic_type": "rule", "note": "Universal payout covers renters"},
        ],
        "psl_model": None,
    },
    {
        "id": "converse-paraconsistent-voter",
        "title": "Converse Voter Paradox — Belnap 4-Valued Non-Explosion",
        "badge": "Paraconsistent · Belnap FOUR",
        "category": "Discourse Coherence",
        "summary": (
            "Philip Converse (1964) noted real citizens often hold locally inconsistent fiscal preferences "
            "(CutTaxes ∧ ExpandSubsidies ∧ BalancedBudget) while holding coherent views elsewhere (ProtectRivers). "
            "Classical FOL explodes (declaring the voter vacuous); Belnap FOUR isolates 'B' (Both) to the fiscal "
            "triad and still extracts valid cross-actor Common Ground on ProtectRivers!"
        ),
        "config": {
            "lam": 0.30,
            "mu_derived": 0.35,
            "charge_mode": "linear",
            "sharing_discount": 0.50,
            "use_lean": False,
        },
        "ontological_bridges": [
            "(CutTaxes ∧ ExpandSubsidies) → ¬BalancedBudget",
        ],
        "scopes": [{"id": "root", "kind": "root", "parent": None, "head_fol": None}],
        "utterances": [
            {"id": "v1", "actor": "citizen_a", "order": 1, "text": "We must slash taxes across the board.", "fol_text": "CutTaxes", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "v2", "actor": "citizen_a", "order": 2, "text": "We must expand public subsidies for healthcare and transit.", "fol_text": "ExpandSubsidies", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "v3", "actor": "citizen_a", "order": 3, "text": "And the federal budget must remain strictly balanced without borrowing.", "fol_text": "BalancedBudget", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "v4", "actor": "citizen_a", "order": 4, "text": "Above all, we must protect alpine rivers from industrial runoff.", "fol_text": "ProtectRivers", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": True},
            {"id": "c1", "actor": "conservationist_b", "order": 5, "text": "We must protect alpine rivers from industrial runoff.", "fol_text": "ProtectRivers", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": True},
            {"id": "c2", "actor": "conservationist_b", "order": 6, "text": "Industrial permits require strict filtration.", "fol_text": "StrictFiltration", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
        ],
        "links": [],
        "candidates": [],
        "psl_model": None,
    },
    {
        "id": "deduction-fallacy-clinic",
        "title": "Deduction & Enthymeme Clinic — 5-Way Link Diagnostics",
        "badge": "Diagnostics · Countermodels",
        "category": "Link Verification",
        "summary": (
            "Tests all five deduction link classes in one monologue: (1) Valid universal modus ponens, "
            "(2) Enthymematic inference with automatic Hitchcock universalized bridge synthesis, "
            "(3) Affirming the Consequent fallacy with explicit finite countermodel, and "
            "(4) Circular mutual justification."
        ),
        "config": {
            "lam": 0.30,
            "mu_derived": 0.35,
            "charge_mode": "linear",
            "sharing_discount": 0.50,
            "use_lean": False,
        },
        "ontological_bridges": [],
        "scopes": [{"id": "root", "kind": "root", "parent": None, "head_fol": None}],
        "utterances": [
            {"id": "d1", "actor": "speaker", "order": 1, "text": "All safety-critical AI systems require formal verification.", "fol_text": "∀x (SafetyCritical(x) → NeedsVerification(x))", "attitude": "endorse", "epistemic_type": "rule", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "d2", "actor": "speaker", "order": 2, "text": "SurgicalController is safety-critical.", "fol_text": "SafetyCritical(surgicalController)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "d3", "actor": "speaker", "order": 3, "text": "Therefore SurgicalController requires formal verification.", "fol_text": "NeedsVerification(surgicalController)", "attitude": "endorse", "epistemic_type": "value", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "d4", "actor": "speaker", "order": 4, "text": "GridPlanner controls national power transformers.", "fol_text": "ControlsPowerGrid(gridPlanner)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "d5", "actor": "speaker", "order": 5, "text": "So GridPlanner is safety-critical (enthymeme: missing general rule!).", "fol_text": "SafetyCritical(gridPlanner)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "d6", "actor": "speaker", "order": 6, "text": "ChessBot uses formal verification.", "fol_text": "NeedsVerification(chessBot)", "attitude": "endorse", "epistemic_type": "empirical", "scope": "root", "is_derived_claim": False, "is_focal_conclusion": False},
            {"id": "d7", "actor": "speaker", "order": 7, "text": "Therefore ChessBot must be safety-critical (fallacy: affirming consequent!).", "fol_text": "SafetyCritical(chessBot)", "attitude": "endorse", "epistemic_type": "belief", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "d8", "actor": "speaker", "order": 8, "text": "TrustworthyModel holds because CertifiedAudit holds.", "fol_text": "TrustworthyModel", "attitude": "endorse", "epistemic_type": "belief", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
            {"id": "d9", "actor": "speaker", "order": 9, "text": "And CertifiedAudit holds because TrustworthyModel holds.", "fol_text": "CertifiedAudit", "attitude": "endorse", "epistemic_type": "belief", "scope": "root", "is_derived_claim": True, "is_focal_conclusion": False},
        ],
        "links": [
            {"source_ids": ["d1", "d2"], "target_id": "d3", "kind": "deduce"},
            {"source_ids": ["d4"], "target_id": "d5", "kind": "deduce"},
            {"source_ids": ["d1", "d6"], "target_id": "d7", "kind": "deduce"},
            {"source_ids": ["d9"], "target_id": "d8", "kind": "deduce"},
            {"source_ids": ["d8"], "target_id": "d9", "kind": "deduce"},
        ],
        "candidates": [
            {"id": "W_grid", "actor": "speaker", "fol_text": "∀x (ControlsPowerGrid(x) → SafetyCritical(x))", "plausibility": 0.90, "epistemic_type": "rule", "note": "Grid-control systems are safety-critical"},
        ],
        "psl_model": None,
    },
]
