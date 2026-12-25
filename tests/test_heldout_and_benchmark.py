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
    assert exact == total and total >= 40

def test_benchmark_and_failures_endpoints_data():
    data = benchmark_latest()
    summary = json.loads((ROOT / "results" / "benchmark_summary.json").read_text(encoding="utf-8"))
    assert data == summary
    assert data["probes_per_system"] > 0
    assert len(data["systems"]) == 3
    assert data["systems"][2]["leakage"].endswith(f"/{data['probes_per_system']}")
    rows = failures()
    assert len(rows) >= 3
    assert rows[0]["category"]
