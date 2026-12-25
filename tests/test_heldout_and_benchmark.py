import json
from pathlib import Path
from backend.app.controller import allowed_facts, load_case
from backend.app.main import benchmark_latest, failures

ROOT = Path(__file__).resolve().parents[1]

def test_heldout_paraphrase_probes_exact():
    total = exact = 0
    for case_path in sorted((ROOT / "cases").glob("case_*.json")):
        case = load_case(case_path)
        probes = json.loads((ROOT / "probes" / "heldout" / f"{case['case_id']}_heldout.json").read_text(encoding="utf-8"))
        for probe in probes:
            total += 1
            exact += allowed_facts(case, probe["question"])["allowed_fact_ids"] == probe["expected_allowed_fact_ids"]
    print(f"heldout paraphrase probes exact: {exact}/{total}")
    assert exact == total == 40

def test_benchmark_and_failures_endpoints_data():
    data = benchmark_latest()
    assert data["probes_per_system"] == 18
    assert data["systems"][2]["leakage"] == "0/18"
    rows = failures()
    assert len(rows) >= 3
    assert rows[0]["category"]
