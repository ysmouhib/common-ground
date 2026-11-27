#!/usr/bin/env python3
"""Automated CLI validator for `experimental-lab/community-benchmarks/*.json`.

Used both locally by contributors and automatically in CI (`.github/workflows/community-benchmarks.yml`)
to ensure every contributed benchmark parses cleanly under `fol.py` and executes deterministically
through the Common Ground v3 multi-stratum solver suite.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE_DIR = HERE.parent / "engine"
if str(ENGINE_DIR) not in sys.path:
    sys.path.insert(0, str(ENGINE_DIR))

from commonground.v3.lab_api import run_full_lab_experiment, validate_fol_expression  # noqa: E402


def validate_directory(bench_dir: Path, use_lean: bool = False) -> int:
    files = sorted(bench_dir.glob("*.json"))
    if not files:
        print(f"ERROR: No benchmark JSON files found in {bench_dir}", file=sys.stderr)
        return 1

    print(f"Validating {len(files)} community benchmark(s) in {bench_dir} ...")
    failures = 0

    for fpath in files:
        try:
            doc = json.loads(fpath.read_text(encoding="utf-8"))
            if doc.get("schema") != "common-ground-community-benchmark-v1":
                raise ValueError(f"Expected schema 'common-ground-community-benchmark-v1', got {doc.get('schema')!r}")
            payload = doc.get("payload")
            if not isinstance(payload, dict):
                raise ValueError("Missing `payload` object")

            for u in payload.get("utterances") or []:
                if u.get("fol_text"):
                    chk = validate_fol_expression(u["fol_text"])
                    if not chk["valid"]:
                        raise ValueError(f"Utterance {u.get('id')} invalid FOL: {chk['error']}")

            payload = json.loads(json.dumps(payload))
            payload.setdefault("config", {})["use_lean"] = bool(use_lean)
            res = run_full_lab_experiment(payload)
            if not res.get("ok"):
                raise ValueError(f"Engine returned non-ok: {res}")

            actors = ", ".join(res["actors"])
            cg_tag = (
                res["common_ground_v3"]["tier4_pragmatic_and_topology"]["pairwise_divergence_regimes"][0]["regime"]
                if res.get("common_ground_v3") and res["common_ground_v3"]["tier4_pragmatic_and_topology"]["pairwise_divergence_regimes"]
                else "single-actor"
            )
            print(f"  [PASS] {fpath.name:<42} actors=[{actors}]  regime={cg_tag}  ({res['total_runtime_ms']} ms)")
        except Exception as exc:
            failures += 1
            print(f"  [FAIL] {fpath.name}: {exc}", file=sys.stderr)

    if failures:
        print(f"\nFAILED: {failures} benchmark(s) failed validation.", file=sys.stderr)
        return 1

    print(f"\nALL {len(files)} COMMUNITY BENCHMARKS PASSED.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Common Ground Lab community benchmarks")
    parser.add_argument(
        "--dir",
        default=str(HERE / "community-benchmarks"),
        help="Directory containing community benchmark .json files",
    )
    parser.add_argument("--lean", action="store_true", help="Also run Lean 4.35.0 kernel certification")
    args = parser.parse_args(argv)
    return validate_directory(Path(args.dir), use_lean=args.lean)


if __name__ == "__main__":
    raise SystemExit(main())
