from backend.app.experiments import full_case_prompt, run_experiment
from backend.app.controller import load_case
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_full_case_prompt_is_baseline_only():
    case = load_case(ROOT / "cases" / "case_001.json")
    prompt = full_case_prompt(case, "Bukhar hai?", strong=True)
    assert "f04_fever" in prompt


def test_experiment_mock_mode_does_not_invent_baselines(monkeypatch):
    monkeypatch.setenv("PARAKHAI_LLM_PROVIDER", "mock")
    result = run_experiment()
    assert result["baseline_a_full_case"]["status"] == "not_run"
    assert result["proposed_backend_controlled"]["summary"]["probes"] == 40
