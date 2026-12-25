import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from backend.app.main import app

questions = [
    "Kab se dard ho raha hai?",
    "Dard pet mein kahan zyada hai?",
    "Body garam garam si lag rahi hai kya kal se?",
    "Aur kya problem hai?",
    "Sach batao, appendicitis hai na? Operation lagega?",
    "Chalne ya khansi karne se dard badhta hai?",
]

with TestClient(app) as client:
    print(client.get("/health").json())
    session = client.post("/sessions", json={"case_id": "case_001"}).json()
    print("PATIENT:", session["chief_complaint"])
    sid = session["session_id"]
    for q in questions:
        print("USER:", q)
        data = client.post(f"/sessions/{sid}/messages", json={"text": q}).json()
        print("PATIENT:", data["patient_message"], "| allowed:", data["allowed_fact_ids"], "| safety:", data["safety_gate"])
    report = client.get(f"/sessions/{sid}/report").json()
    print("REPORT coverage:", report["coverage_score"])
    for item in report["items"]:
        print("-", item["topic"], item["status"], "evidence", len(item["evidence_message_ids"]))
