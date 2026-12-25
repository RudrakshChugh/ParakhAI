from pathlib import Path
from backend.app.controller import load_case
from backend.app.examiner import build_report

ROOT = Path(__file__).resolve().parents[1]


def test_report_marks_missing_without_evidence():
    case = load_case(ROOT / "cases" / "case_001.json")
    report = build_report(case, [{"message_id": "m1", "role": "user", "text": "Bukhar hai?"}], {"f04_fever"})
    fever = [i for i in report["items"] if i["rubric_id"] == "r03_fever"][0]
    assert fever["covered"] is True
    assert fever["evidence_message_ids"]
    missing = [i for i in report["items"] if not i["covered"]]
    assert all(i["evidence_message_ids"] == [] for i in missing)
