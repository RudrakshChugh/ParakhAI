from backend.app.experiments import full_case_prompt, run_all
from backend.app.controller import load_case
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_full_case_prompt_is_baseline_only():
    case = load_case(ROOT / "cases" / "case_001.json")
    prompt = full_case_prompt(case, "Bukhar hai?", strong=True)
    assert "f04_fever" in prompt

def test_experiment_mock_mode_structure(monkeypatch):
    monkeypatch.setenv("PARAKHAI_LLM_PROVIDER", "mock")
    result = run_all(limit_per_case=1)
    assert result["systems"]["proposed_backend_controlled"]["probes"] == len(list((ROOT / "cases").glob("case_*.json")))
