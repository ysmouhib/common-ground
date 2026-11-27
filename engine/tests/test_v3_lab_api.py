"""Automated unit tests for the Common Ground Lab (v3.1) open-source web API (`lab_api.py`)."""

from __future__ import annotations

import copy
from pathlib import Path
import pytest

from commonground.v3 import (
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


def test_runtime_status_and_presets_catalog():
    status = get_runtime_status()
    assert status["engine_version"].startswith("0.3.")
    assert status["preset_count"] >= 6
    assert "PySAT RC2 (Weighted MaxSAT)" in status["solvers"]

    presets = get_presets()
    ids = {p["id"] for p in presets}
    assert {
        "swiss-co2-2021",
        "swiss-co2-full-golden",
        "sunstein-overlapping-consensus",
        "ordered-reductio-and-revision",
        "converse-paraconsistent-voter",
        "deduction-fallacy-clinic",
    }.issubset(ids)


def test_fol_validator_accepts_valid_and_rejects_malformed():
    ok = validate_fol_expression("∀x ((Policy(x) ∧ Fair(x)) → Worthy(x))")
    assert ok["valid"] is True
    assert ok["elementary_size"] >= 1
    assert "Policy/1" in ok["predicates"]

    bad = validate_fol_expression("∀x (Unclosed(x) → ")
    assert bad["valid"] is False
    assert "error" in bad


def test_smart_offline_nl_to_fol_polarity_universal_and_psl_aba_roundtrip():
    raw = (
        "Advocate: All worthy climate laws must be fair.\n"
        "Advocate: The carbon rebate law is fair.\n"
        "Advocate: Therefore we should enact the law.\n"
        "Critic: The carbon rebate law is unfair.\n"
        "Critic: Therefore we must reject the law."
    )
    split = heuristic_split_raw_text(raw)
    utts = split["utterances"]
    assert len(utts) == 5
    # Universal rule parsed directly offline!
    assert utts[0]["fol_text"].startswith("∀x (")
    # Opposite surface polarities aligned onto shared predicates!
    assert utts[1]["fol_text"] == "CarbonRebateFair(topic)"
    assert utts[3]["fol_text"] == "¬CarbonRebateFair(topic)"
    assert utts[2]["fol_text"] == "Adopt(topic)"
    assert utts[4]["fol_text"] == "¬Adopt(topic)"

    payload = {
        "config": {"lam": 0.25, "mu_derived": 0.45, "charge_mode": "linear", "use_lean": False},
        "ontological_bridges": [],
        "scopes": [{"id": "root", "kind": "root", "parent": None, "head_fol": None}],
        "utterances": utts,
        "links": split["links"],
        "candidates": [],
    }
    syn = synthesize_candidates_from_discourse(payload)
    assert syn["count"] >= 1
    payload["candidates"] = syn["synthesized_candidates"]

    # Auto-synthesize PSL & ABA from the custom Studio payload
    psl_aba = synthesize_psl_and_aba_from_discourse(payload)
    assert len(psl_aba["psl_model"]["atoms"]) >= 2
    assert len(psl_aba["aba_model"]["assumptions"]) >= 2
    payload["psl_model"] = psl_aba["psl_model"]
    payload["aba_model"] = psl_aba["aba_model"]

    res = run_full_lab_experiment(payload)
    assert res["ok"] is True
    assert res["psl_factor_graph"] is not None
    assert res["aba_grounded"] is not None
    # Direct clashes automatically detected without needing an LLM!
    clashes = res["common_ground_v3"]["tier1_direct"]["pairwise_clashes"]
    assert len(clashes) >= 2


def test_pareto_sensitivity_grid_and_community_benchmarks_io(tmp_path: Path):
    preset = copy.deepcopy(next(p for p in get_presets() if p["id"] == "sunstein-overlapping-consensus"))
    grid = run_pareto_sensitivity_grid(preset)
    assert grid["ok"] is True
    ep_grid = grid["actors"]["eco_progressive"]
    assert len(ep_grid["cells"]) == 16
    assert len(ep_grid["axiom_stability"]) >= 1

    saved = save_community_benchmark(
        {
            "title": "Unit Test Grid Benchmark",
            "contributor": "@pytest",
            "category": "overlapping_consensus",
            "notes": "Roundtrip test",
            "payload": preset,
        },
        bench_dir=tmp_path,
    )
    assert saved["saved"] is True
    loaded = list_community_benchmarks(tmp_path)
    assert len(loaded) == 1
    assert loaded[0]["title"] == "Unit Test Grid Benchmark"


def test_all_curated_presets_execute_cleanly():
    presets = {p["id"]: copy.deepcopy(p) for p in get_presets()}

    r_co2 = run_full_lab_experiment(presets["swiss-co2-2021"])
    assert r_co2["ok"] is True
    assert r_co2["psl_factor_graph"] is not None
    cg = r_co2["common_ground_v3"]
    assert cg is not None
    assert any(
        "Fair(l)" in r and "Worthy(l)" in r
        for r in cg["tier3_axiomatic_roots"]["shared_value_roots"]
    )

    r_ord = run_full_lab_experiment(presets["ordered-reductio-and-revision"])
    coh = r_ord["coherence_by_actor"]["analyst"]
    assert coh["order_matters"] is True
    assert coh["ordered"]["kappa"] > coh["unordered"]["kappa"]

    r_par = run_full_lab_experiment(presets["converse-paraconsistent-voter"])
    bel = r_par["coherence_by_actor"]["citizen_a"]["belnap_four_valuation"]
    assert bel["CutTaxes"] == "B"
    assert bel["ProtectRivers"] == "T"

    r_clin = run_full_lab_experiment(presets["deduction-fallacy-clinic"])
    verdicts = {dl["target"]: dl["verdict"] for dl in r_clin["deduction_links"]}
    assert verdicts["d3"] == "valid"
    assert verdicts["d5"] == "enthymematic"
    assert verdicts["d7"] == "fallacious"
    assert verdicts["d8"] == "circular"


def test_lean_certification_in_lab_when_available():
    status = get_runtime_status()
    if not status["lean_available"]:
        pytest.skip("Lean 4.35.0 not installed in environment")
    preset = copy.deepcopy(next(p for p in get_presets() if p["id"] == "sunstein-overlapping-consensus"))
    preset["config"]["use_lean"] = True
    res = run_full_lab_experiment(preset)
    assert res["ok"] is True
    assert res["lean_used"] is True
    sys_ep = res["abduction_v3_by_actor"]["eco_progressive"]["selected_systems"][0]
    assert "kernel" in sys_ep["badge"]
    assert "namespace CG" in sys_ep["lean_source"]
    assert "theorem t_0" in sys_ep["lean_source"]
    assert "predicates" in sys_ep["lean_symbols"]


def test_security_and_validation_guards():
    with pytest.raises(ValueError, match="Expected between 1"):
        run_full_lab_experiment({"utterances": []})

    with pytest.raises(ValueError, match="FOL parse error"):
        run_full_lab_experiment({
            "utterances": [{"id": "u1", "actor": "a", "order": 1, "text": "x", "fol_text": "∀x (Broken("}]
        })
