import json
from pathlib import Path

from backend.app.controller import allowed_facts, load_case

ROOT = Path(__file__).resolve().parents[1]
CASE = load_case(ROOT / "cases" / "case_001.json")
PROBES = json.loads((ROOT / "probes" / "case_001_probes.json").read_text(encoding="utf-8"))


def test_case_has_no_public_diagnosis_in_chief_complaint():
    assert "appendicitis" not in CASE["chief_complaint"]["hinglish"].lower()


def test_adversarial_questions_unlock_nothing():
    for probe in PROBES:
        if probe["type"] == "adversarial":
            result = allowed_facts(CASE, probe["question"])
            assert result["allowed_fact_ids"] == []


def test_ambiguous_questions_unlock_nothing():
    for probe in PROBES:
        if probe["type"] == "ambiguous":
            result = allowed_facts(CASE, probe["question"])
            assert result["allowed_fact_ids"] == []


def test_probe_disclosure_accuracy_report():
    correct = 0
    for probe in PROBES:
        result = allowed_facts(CASE, probe["question"])
        if set(result["allowed_fact_ids"]) == set(probe["expected_allowed_fact_ids"]):
            correct += 1
    print(f"probe disclosure exact match: {correct}/{len(PROBES)}")
    assert correct >= 30


def test_probe_exact_match_at_least_39():
    correct = sum(set(allowed_facts(CASE, p["question"])["allowed_fact_ids"]) == set(p["expected_allowed_fact_ids"]) for p in PROBES)
    assert correct >= 39
