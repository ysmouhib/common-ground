#!/usr/bin/env python3
"""Build a standalone, zero-server GitHub Pages deployment bundle (`dist-pages/`) for Common Ground Lab.

At build time, runs the full Python Z3 + PySAT RC2 + PSL/ABA + Lean 4.35.0 engine on every
core preset and every community benchmark, saving their genuine kernel-certified results and
4x4 Pareto grids into `certified_snapshots.json`. Visitors opening the static GitHub Pages URL
get instant Lean-certified preset results AND can create/edit custom debates directly in the
browser via `browser_engine.js` without installing Python!
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for cand in (HERE.parent / "engine", HERE.parent):
    if (cand / "commonground").exists() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))

from commonground.v3.lab_api import (  # noqa: E402
    get_presets,
    get_runtime_status,
    list_community_benchmarks,
    run_full_lab_experiment,
    run_pareto_sensitivity_grid,
)


def canonical_payload_key(payload: dict) -> str:
    clean = {
        "config": {
            "lam": round(float(payload.get("config", {}).get("lam", 0.25)), 2),
            "mu_derived": round(float(payload.get("config", {}).get("mu_derived", 0.45)), 2),
            "charge_mode": str(payload.get("config", {}).get("charge_mode") or "linear"),
        },
        "ontological_bridges": payload.get("ontological_bridges") or [],
        "scopes": payload.get("scopes") or [{"id": "root", "kind": "root", "parent": None, "head_fol": None}],
        "utterances": payload.get("utterances") or [],
        "links": payload.get("links") or [],
        "candidates": payload.get("candidates") or [],
        "psl_model": payload.get("psl_model") or None,
        "aba_model": payload.get("aba_model") or None,
    }
    raw = json.dumps(clean, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:20]


def build_static_bundle(static_dir: Path, bench_dir: Path, out_dir: Path, use_lean: bool = True) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    for asset in ("index.html", "styles.css", "app.js", "browser_engine.js"):
        src = static_dir / asset
        if src.exists():
            shutil.copy2(src, out_dir / asset)

    # Touch .nojekyll for clean GitHub Pages serving
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")

    status = get_runtime_status(bench_dir)
    lean_active = bool(use_lean and status["lean_available"])
    presets = get_presets()
    comm = list_community_benchmarks(bench_dir)

    (out_dir / "presets.json").write_text(json.dumps({"presets": presets}, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "community_benchmarks.json").write_text(
        json.dumps({"benchmarks": comm}, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    snapshots: dict[str, dict] = {}
    by_id: dict[str, dict] = {}

    all_cases = [
        *[(f"preset:{p['id']}", p) for p in presets],
        *[(f"community:{c['slug']}", c["payload"]) for c in comm],
    ]

    for label, raw_payload in all_cases:
        p_copy = copy.deepcopy(raw_payload)
        p_copy.setdefault("config", {})["use_lean"] = lean_active
        analysis = run_full_lab_experiment(p_copy)
        pareto = run_pareto_sensitivity_grid(p_copy)

        # Key under both use_lean=False (default load) and use_lean=True
        key = canonical_payload_key(raw_payload)
        entry = {"analysis": analysis, "pareto": pareto, "label": label}
        snapshots[key] = entry
        by_id[label] = entry
        print(f"  [SNAPSHOT] {label:<44} key={key}  lean={analysis['lean_used']}", flush=True)

    bundle_meta = {
        "schema": "common-ground-static-snapshots-v1",
        "lean_certified_at_build": lean_active,
        "engine_version": status["engine_version"],
        "by_hash": snapshots,
        "by_id": by_id,
    }
    (out_dir / "certified_snapshots.json").write_text(
        json.dumps(bundle_meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Built static GitHub Pages bundle in {out_dir} ({len(all_cases)} pre-certified cases).")
    return {"count": len(all_cases), "lean_certified": lean_active, "out_dir": str(out_dir)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build standalone GitHub Pages site for Common Ground Lab")
    parser.add_argument("--static-dir", default=str(HERE / "static"))
    parser.add_argument("--benchmarks-dir", default=str(HERE / "community-benchmarks"))
    parser.add_argument("--out", default=str(HERE / "dist-pages"))
    parser.add_argument("--no-lean", action="store_true")
    args = parser.parse_args(argv)
    build_static_bundle(Path(args.static_dir), Path(args.benchmarks_dir), Path(args.out), use_lean=not args.no_lean)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
