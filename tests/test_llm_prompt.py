from pathlib import Path
from backend.app.controller import load_case
from backend.app.llm import build_patient_prompt, generate_patient_reply

ROOT = Path(__file__).resolve().parents[1]
CASE = load_case(ROOT / "cases" / "case_001.json")


def test_prompt_excludes_diagnosis_and_locked_facts():
    prompt = build_patient_prompt(CASE, "Bukhar hai kya?", ["f04_fever"])
    assert "appendicitis" not in prompt.lower()
    assert "f04_fever" in prompt
    assert "f02_location" not in prompt


def test_deterministic_provider_is_default(monkeypatch):
    monkeypatch.delenv("PARAKHAI_LLM_PROVIDER", raising=False)
    result = generate_patient_reply(CASE, "Bukhar hai kya?", ["f04_fever"])
    assert result["provider"] == "deterministic"
    assert "bukhar" in result["reply"].lower()
