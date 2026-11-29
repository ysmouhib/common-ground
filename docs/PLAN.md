# Architecture & Milestone Overview — Common Ground

This document summarizes the engineering phases of **Common Ground** (`v1` core logic engine, `v2` root-axiom abduction and cross-camp comparison, and `v3` ordered discourse coherence and Common Ground Lab).

## Core Invariants Preserved Across All Phases
- **Strict Trust Boundary (`fol.py` & `lean.py`):** External text and language-model proposals are parsed strictly through `fol.py` and never interpolated into Lean source (`lean.assert_generated`).
- **Dual-Engine Verification (`verdict.py`, `model.py`):** Every definite entailment or refutation carries either a Lean 4 kernel certificate or a finite countermodel re-verified independently without a solver.
- **No Silent Truncation:** Budget-capped abduction searches report `search_complete: false` (`PARTIAL`) whenever any candidate subset remains unchecked or undecided.

## Completed Milestones
- **Phase 0–2 (`CG0`–`CG2`, `CGR-1`..`CGR-5`):** Baseline verification across FOLIO validation (`195/204` label agreement, `128/128` Lean-certified entailments/contradictions, `0/278` false statements accepted by Lean) and theoretical specification in [`docs/research/THEORY.md`](research/THEORY.md).
- **Phase 3–5 (`CG3`–`CG5`):** Cost-minimal root-axiom abduction (`abduce.py`, [`docs/design/abduction.md`](design/abduction.md)), plausibility sensitivity analysis, and two-tier cross-camp comparison (`crosscamp.py`, [`docs/design/cross-camp.md`](design/cross-camp.md)).
- **Phase 6–9 (`CG6`–`CG9`):** Quote-verified statement extraction (`extract.py`), web reviewer workflow (`Camps`, `AxiomQueue`, `CampCompare` views), containerized end-to-end verification, and `commonground-engine` packaging.
- **Phase v3 (`docs/research_v3/`):** Two-Part MDL + MaxSAT abduction, ordered SDRT/AGM discourse coherence, Belnap 4-valued paraconsistency, and the zero-database **Common Ground Lab** (`experimental-lab/`).
