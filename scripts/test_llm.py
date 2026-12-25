import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.controller import load_case
from backend.app.llm import generate_patient_reply

case = load_case(Path(__file__).resolve().parents[1] / "cases" / "case_001.json")
result = generate_patient_reply(case, "Bukhar hai kya?", ["f04_fever"])
print(result)
