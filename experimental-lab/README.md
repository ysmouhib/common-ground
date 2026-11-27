# Common Ground Lab (v3.3) — Open-Source Experimental Workbench

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](../LICENSE)

**Common Ground Lab** is a zero-database, local-first & GitHub-Pages-ready open-source interactive research workbench for testing **actor-attributed root-idea abduction**, **ordered vs. unordered discourse coherence**, **5-way deduction link verification**, **4-tier multi-actor common ground**, **Probabilistic Soft Logic (PSL)** credences, **Structured ABA** defeasible argumentation, and **Lean 4.35.0 kernel certification**.

> **Epistemic Guarantee**: Common Ground certifies conditional deductions and model-checked non-entailments (`Premises ⊢ Conclusion` or explicit finite countermodels). It never claims empirical truth—it maps *why* actors conclude what they conclude and *which* foundational ideas they silently share or contest.

---

## 1. Quickstart (Run Locally in 60 Seconds)

Zero external database, zero Node build step, and zero extra Python wheels beyond `engine/requirements.txt` (`z3-solver` and `python-sat`).

```bash
git clone https://github.com/ysmouhib/common-ground.git
cd common-ground

pip install -r engine/requirements.txt
python experimental-lab/server.py --host 127.0.0.1 --port 8765
```

Open **`http://127.0.0.1:8765`** in your browser.

### Validate All Community Benchmarks via CLI

```bash
python experimental-lab/validate_benchmarks.py          # Z3 + PySAT RC2 + PSL/ABA
python experimental-lab/validate_benchmarks.py --lean   # + Lean 4.35.0 kernel verification
```

### Build & Deploy Zero-Server Static GitHub Pages Site

Want visitors to test presets **and** write custom debates directly in the browser with **zero server hosting cost**?

```bash
# Pre-certifies all presets & community benchmarks with Z3 + PySAT RC2 + Lean 4.35.0
# and bundles browser_engine.js for live client-side custom experiments:
python experimental-lab/build_static_site.py --out experimental-lab/dist-pages
```

Pushing to `main` runs [`.github/workflows/deploy-lab-pages.yml`](../.github/workflows/deploy-lab-pages.yml) to publish `dist-pages/` automatically to GitHub Pages!

### Run via Docker

```bash
docker build -f experimental-lab/Dockerfile -t common-ground-lab .
docker run --rm -p 8765:8765 common-ground-lab
```

---

## 2. Interactive Capabilities in v3.3

1. **6 Core Research Presets + 5 Open-Source Community Benchmarks**:
   - Explore the Swiss CO2 Referendum (Regime III + PSL), the 13-claim Golden Corpus (`AUDIT-3` abstention comparison), Sunstein's Clean Grid Overlapping Consensus (Regime II), Ordered Reductio & Belief Revision, the Converse Paraconsistent Voter (Belnap $\mathcal{FOUR}$), and the Deduction & Enthymeme Clinic—plus 5 community benchmarks including *Nuclear vs. Solar*, *Plato's Socratic Elenchus (Republic 331c)*, *3-Actor Open-Weights AI Governance*, *Adversarial Sorites & Epistemic Modality*, and the *Quantifier-Shift & Syllogistic Fallacy Clinic* (`∀∃→∃∀`, undistributed middle, existential conjunction).
2. **🎯 Interactive Blind Prediction Challenge Mode**:
   - Lock in your human intuition on (1) the Cross-Actor Common Ground Regime and (2) Discourse Order Sensitivity *before* running the solvers, then compare human judgment against certified formal output.
3. **⚡ Smart Offline NL→FOL Polarity & Universal Aligner (Zero API Key)**:
   - Paste `Actor: sentence…` lines and click **Smart Parse Offline**. Automatically aligns negations & lexical antonyms (`fair`/`unfair`/`unjust`, `enact`/`reject`) onto shared predicates so cross-actor clashes and agreements emerge immediately without an API key, and translates universal conditionals (`All X must Y`, `If P, then Q`).
4. **🗺️ Epistemic Topology SVG with Directional Arrowheads & Cross-Actor Arcs**:
   - Visualizes unstated abduced roots, stated roots, curved directional deduction links, emerald **Shared Root** cross-actor arcs, and crimson **Polarity Clash** arcs—backed by a $4 \times 4$ $(\lambda, \mu_{\text{derived}})$ MaxSAT Pareto sensitivity sweep in **Tab 2**.
5. **⚖️ 5-Paradigm Comparative Verdict Matrix + Interactive PSL & Structured ABA Studio**:
   - Side-by-side live comparison in **Tab 4** across Classical FOL (`Z3`/`Glucose4`), Ordered SDRT + Belnap $\mathcal{FOUR}$, Two-Part MDL (`PySAT RC2`), Continuous PSL / Grounded ABA, and the `Lean 4.35.0` kernel, plus interactive evidence clamping on any custom factor graph.
6. **💾 Share `#case=` Permalinks, Save to Local Gallery, or Submit to GitHub**:
   - Export reproducible `.json`/`.md` bundles, save directly into `community-benchmarks/` on `127.0.0.1`, or open a pre-filled GitHub Issue submission.
