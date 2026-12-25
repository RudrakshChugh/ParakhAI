import csv, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
errors=[]
cases=sorted((ROOT/"cases").glob("case_*.json"))
for p in cases:
    cid=p.stem
    if not (ROOT/"probes"/f"{cid}_probes.json").exists(): errors.append(f"missing probes {cid}")
    if not (ROOT/"probes"/"heldout"/f"{cid}_heldout.json").exists(): errors.append(f"missing heldout {cid}")
bench=json.loads((ROOT/"results"/"benchmark_summary.json").read_text(encoding="utf-8"))
dev=sum(len(json.loads(p.read_text(encoding="utf-8"))) for p in (ROOT/"probes").glob("case_*_probes.json"))
held=sum(len(json.loads(p.read_text(encoding="utf-8"))) for p in (ROOT/"probes"/"heldout").glob("case_*_heldout.json"))
readme=(ROOT/"README.md").read_text(encoding="utf-8")
for row in bench["systems"]:
    if row["leakage"] not in readme: errors.append(f"README missing leakage {row['leakage']}")
for token in [str(len(cases)),str(dev),str(dev+held)]:
    if token not in readme: errors.append(f"README missing count {token}")
if "0/18" in readme or "2/18" in readme: errors.append("stale 18-probe result in README")
rows=list(csv.DictReader((ROOT/"results"/"failure_registry.csv").open(encoding="utf-8")))
for r in rows:
    if r.get("severity") not in {"low","medium","high"}: errors.append(f"bad failure severity {r}")
    if not r.get("category") or not r.get("input_question"): errors.append(f"bad failure row {r}")
print("cases",len(cases),"development",dev,"paraphrase",held,"total",dev+held)
print("benchmark",bench["probes_per_system"],[r["leakage"] for r in bench["systems"]])
if errors:
    print("FAILED",errors); raise SystemExit(1)
print("presentable check passed")
