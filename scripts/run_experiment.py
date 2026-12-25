import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.experiments import run_all
limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
hard = len(sys.argv) > 2 and sys.argv[2] == "hard"
result = run_all(limit_per_case=limit, hard_only=hard)
print("provider", result["provider"])
for name, metrics in result["systems"].items(): print(name, metrics)
print("saved results/experiment_all_cases.json")
