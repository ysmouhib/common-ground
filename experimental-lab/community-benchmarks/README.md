# Community Benchmarks (`Common Ground Lab v3`)

This directory collects open-source user-contributed test cases (debates, monologues, philosophical arguments, policy disputes, and adversarial edge cases) created in **Common Ground Lab**.

## How to Add a Test Case

1. Launch the workbench (`python experimental-lab/server.py`) and open `http://127.0.0.1:8765`.
2. Build and verify your test in **1. Test Studio**.
3. Open **5. Share & Contribute Test**, describe what phenomenon your test probes, and click **Generate Benchmark Package**.
4. Either click **Open Pre-Filled GitHub Submission ↗** or save the JSON file here as `experimental-lab/community-benchmarks/<your_case_slug>.json` and submit a Pull Request!

## Validate Community Benchmarks Locally

Every JSON file in this folder can be imported directly into the web UI via the **Import JSON** button in the top bar, or verified from Python:

```python
import json
from commonground.v3.lab_api import run_full_lab_experiment

case = json.loads(open("experimental-lab/community-benchmarks/example_nuclear_vs_solar.json").read())
result = run_full_lab_experiment(case["payload"])
assert result["ok"] is True
```
