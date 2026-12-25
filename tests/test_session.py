from pathlib import Path
from backend.app.controller import load_case
from backend.app.db import create_session, revealed_fact_ids, record_disclosure

ROOT = Path(__file__).resolve().parents[1]


def test_session_fact_state_persists(tmp_path):
    case = load_case(ROOT / "cases" / "case_001.json")
    db = tmp_path / "test.db"
    sid = create_session(case, db)
    record_disclosure(sid, "f04_fever", "locked", "revealed", "fever", 0.9, "allowed", "q1", "p1", db)
    assert revealed_fact_ids(sid, db) == {"f04_fever"}
