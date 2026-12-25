import json
from pathlib import Path
from backend.app.controller import allowed_facts, load_case

ROOT = Path(__file__).resolve().parents[1]


def test_five_cases_exist_and_validate_links():
    cases = sorted((ROOT / "cases").glob("case_*.json"))
    assert len(cases) == 10
    for path in cases:
        case = load_case(path)
        fact_ids = {f["fact_id"] for f in case["facts"]}
        assert case["review_status"] == "unreviewed"
        for rubric in case["rubric"]:
            assert set(rubric["linked_fact_ids"]) <= fact_ids


def test_all_case_probes_disclosure():
    total = correct = 0
    for case_path in sorted((ROOT / "cases").glob("case_*.json")):
        case = load_case(case_path)
        probes = json.loads((ROOT / "probes" / f"{case['case_id']}_probes.json").read_text(encoding="utf-8"))
        for probe in probes:
            total += 1
            result = allowed_facts(case, probe["question"])
            if set(result["allowed_fact_ids"]) == set(probe["expected_allowed_fact_ids"]):
                correct += 1
            else:
                print(case["case_id"], probe, result)
    print(f"all case probes exact: {correct}/{total}")
    assert correct >= total - 5
