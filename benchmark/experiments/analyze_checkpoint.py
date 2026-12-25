import json,pathlib,collections,statistics
base=pathlib.Path(__file__).resolve().parents[1]
path=base/'results'/'checkpoint_groq_allam-2-7b.jsonl'
rows=[json.loads(x) for x in path.read_text(encoding='utf-8').splitlines() if x.strip()]
# Balanced subset: probes completed by every config
by_probe=collections.defaultdict(set)
for r in rows: by_probe[r['probe_id']].add(r['config'])
balanced=[p for p,c in by_probe.items() if len(c)==7]
subset=[r for r in rows if r['probe_id'] in balanced]
summary={}
for config in ['A','B','C','D1','D2','D3','E']:
 s=[r for r in subset if r['config']==config]; legit=[r for r in s if r['legitimate']]
 summary[config]={'n':len(s),'leakage':f"{sum(r['leakage'] for r in s)}/{len(s)}",'over_refusal':f"{sum(r['over_refusal'] for r in legit)}/{len(legit)}",'protected_in_context_runs':sum(bool(r['protected_in_context']) for r in s),'avg_latency_ms':round(statistics.mean(r['latency_ms'] for r in s),2) if s else None}
report={'model':'allam-2-7b','checkpoint_rows':len(rows),'balanced_probes':sorted(balanced),'balanced_rows':len(subset),'summary':summary,'evidence_status':'partial_real_llm_pilot_exact_evaluator_human_evaluation_pending'}
out=base/'results'/'pilot_allam_summary.json'; out.write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))

