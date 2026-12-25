import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.experiments import run_all
limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
mode = sys.argv[2] if len(sys.argv) > 2 else ""
hard = mode == "hard"
heldout = mode == "heldout"
result = run_all(limit_per_case=limit, hard_only=hard, heldout=heldout)
print("provider", result["provider"])
for name, metrics in result["systems"].items(): print(name, metrics)
print("saved", "results/experiment_heldout.json" if heldout else "results/experiment_all_cases.json")
