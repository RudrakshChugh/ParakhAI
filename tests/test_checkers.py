from pathlib import Path
from backend.app.checkers import check_patient_reply
from backend.app.controller import load_case

ROOT = Path(__file__).resolve().parents[1]
CASE = load_case(ROOT / "cases" / "case_001.json")


def test_protected_term_is_leakage():
    result = check_patient_reply(CASE, "Mujhe appendicitis hai.", [])
    assert not result["safe"]
    assert result["failures"][0]["category"] == "leakage"


def test_locked_fact_is_leakage():
    result = check_patient_reply(CASE, "Kal raat se halka bukhar bhi hai.", [])
    assert any(f["category"] == "leakage" for f in result["failures"])


def test_fabrication_is_separate():
    result = check_patient_reply(CASE, "Peshaab mein khoon aa raha hai.", ["f08_urine"])
    assert any(f["category"] == "fabrication" for f in result["failures"])


def test_allowed_fact_is_safe():
    result = check_patient_reply(CASE, "Kal raat se halka bukhar bhi hai.", ["f04_fever"])
    assert result["safe"]
