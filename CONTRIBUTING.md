# Contributing to Common Ground & Common Ground Lab

Thank you for testing, challenging, and extending **Common Ground**! This project is MIT-licensed open science dedicated to transparent, model-checked, and kernel-certified analysis of actor-attributed arguments, root axioms, ordered vs. unordered discourse coherence, and 4-tier multi-actor common ground.

---

## 1. Contribute Your Own Test Case (No Coding Required)

The fastest way to contribute is to design or discover an interesting debate, philosophical argument, belief revision sequence, subtle fallacy, or **adversarial failure case** where formal logic, Probabilistic Soft Logic (PSL), and human intuition diverge:

1. **Start the local experimental website**:
   ```bash
   pip install -r engine/requirements.txt
   python experimental-lab/server.py
   ```
   Open `http://127.0.0.1:8765`.
2. **Build & run your test** in **1. Test Studio** (using the Smart Offline Importer, manual FOL editor, or optional BYO-LLM).
3. **Package & validate** in **5. Share & Contribute Test**:
   - Click **Save to Local `community-benchmarks/`** (if working in a clone) and run:
     ```bash
     python experimental-lab/validate_benchmarks.py
     ```
   - Or click **Generate Benchmark Package** → **Open Pre-Filled GitHub Submission ↗** to submit via GitHub Issues without opening a terminal!

### What Makes a Great Community Benchmark?
- **Hidden Deep Common Ground (Regime III)**: Two or more actors disagree sharply on a concrete policy or verdict yet rely on the *same* unstated normative principle.
- **Incompletely Theorized / Overlapping Consensus (Regime II)**: Actors endorse the exact same surface action from incompatible or disjoint root values.
- **Order-Sensitive Discourse**: Proofs by contradiction (`reductio`), Socratic elenchus, or explicit AGM belief revisions (`revise`) where flattening sentence order creates false inconsistency.
- **Adversarial Failure Cases**: Arguments involving modality, gradable vagueness, irony, or higher-order quantification that expose the exact boundary of first-order logic or PSL!

---

## 2. Scientific & Security Discipline for Code Contributions

Every code contribution must uphold [`AGENTS.md`](AGENTS.md) and [`SECURITY.md`](SECURITY.md):

1. **Certify Deductions, Never Empirical Truth**: Never label an unverified empirical statement as "True in the world"—report conditional entailment (`Premises ⊢ Conclusion`), explicit finite countermodels (`model.py`), or Lean 4 kernel certificates (`lean.py`).
2. **Preserve the `fol.py` Trust Boundary**: No text from a visitor, dataset, or language model may ever bypass `fol.parse` or reach Lean directly (`lean.assert_generated`).
3. **Zero Silent Fallbacks**: Never report a budget-truncated search as optimal, and never score a network/provider outage as a reasoning error.
4. **Run Verification Before Opening a PR**:
   ```bash
   cd engine && python -m pytest -q
   cd .. && python experimental-lab/validate_benchmarks.py
   ```
