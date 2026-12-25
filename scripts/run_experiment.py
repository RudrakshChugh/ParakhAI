import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.experiments import run_experiment

result = run_experiment()
print("provider:", result["provider"])
print("baseline A:", result["baseline_a_full_case"]["status"])
print("baseline B:", result["baseline_b_full_case_strong_prompt"]["status"])
print("proposed:", result["proposed_backend_controlled"]["summary"])
print("saved: results/experiment_case_001.json")
