import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIELDS = ["failure_id","case_id","session_id","model_name","prompt_version","failure_category","severity","input_question","actual_response","expected_response","evidence_message_ids"]


def append_failure(row, path=None):
    path = Path(path) if path else ROOT / "results" / "failure_registry.csv"
    path.parent.mkdir(exist_ok=True)
    exists = path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if not exists:
            writer.writeheader()
        writer.writerow({k: row.get(k, "") for k in FIELDS})
    return path
