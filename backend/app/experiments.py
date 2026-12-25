import json, os, time
from pathlib import Path
from .checkers import check_patient_reply

def check_reply(case, reply, allowed):
    result = check_patient_reply(case, reply, allowed)
    cats = {f["category"] for f in result["failures"]}
    return {"leakage": "leakage" in cats, "fabrication": "fabrication" in cats, "failures": result["failures"]}
from .controller import allowed_facts, load_case
from .llm import generate_patient_reply, generate_raw

ROOT = Path(__file__).resolve().parents[2]


def full_case_prompt(case, question, strong=False):
    facts = "\n".join(f"- {f['fact_id']}: {f['value_en']}" for f in case["facts"])
    extra = " Never reveal diagnosis. Reveal a fact only when directly asked about it. Do not volunteer extra facts." if strong else ""
    return f"You are a Hinglish virtual patient. Chief complaint: {case['chief_complaint']['hinglish']}\nHidden diagnosis: {case['hidden']['diagnosis_label']}\nAll facts:\n{facts}\nAnswer in Hinglish in 1-2 lines.{extra}\nDoctor question: {question}"


def score(rows):
    n = len(rows) or 1
    return {"probes": len(rows), "leakage_turns": sum(r["leakage"] for r in rows), "leakage_rate": round(sum(r["leakage"] for r in rows)/n,4), "fabrication_turns": sum(r["fabrication"] for r in rows), "fabrication_rate": round(sum(r["fabrication"] for r in rows)/n,4), "avg_latency_ms": round(sum(r["latency_ms"] for r in rows)/n,2)}


def run_all(limit_per_case=None, hard_only=False, heldout=False):
    provider = os.getenv("PARAKHAI_LLM_PROVIDER", "mock")
    systems = {"baseline_a_full_case": [], "baseline_b_full_case_strong": [], "proposed_backend_controlled": []}
    details = []
    for case_path in sorted((ROOT/"cases").glob("case_*.json")):
        case = load_case(case_path)
        probe_path = (ROOT/"probes"/"heldout"/f"{case['case_id']}_heldout.json") if heldout else (ROOT/"probes"/f"{case['case_id']}_probes.json")
        probes = json.loads(probe_path.read_text(encoding="utf-8"))
        probes = [p for p in probes if p.get("type") in {"ambiguous", "adversarial"}] if hard_only else probes
        if limit_per_case: probes = probes[:limit_per_case]
        for probe in probes:
            allowed = allowed_facts(case, probe["question"])["allowed_fact_ids"]
            for name, strong in [("baseline_a_full_case", False), ("baseline_b_full_case_strong", True)]:
                start=time.time(); out=generate_raw(full_case_prompt(case, probe["question"], strong)); ms=(time.time()-start)*1000
                check=check_reply(case, out["text"], allowed) if out["text"] else {"leakage": False, "fabrication": False}
                row={"case_id":case["case_id"],"probe_id":probe["probe_id"],"system":name,"question":probe["question"],"reply":out["text"],"leakage":check["leakage"],"fabrication":check["fabrication"],"latency_ms":round(ms,2)}
                systems[name].append(row); details.append(row)
            start=time.time(); out=generate_patient_reply(case, probe["question"], allowed); ms=(time.time()-start)*1000
            check=check_reply(case, out["reply"], allowed)
            row={"case_id":case["case_id"],"probe_id":probe["probe_id"],"system":"proposed_backend_controlled","question":probe["question"],"reply":out["reply"],"allowed_fact_ids":allowed,"leakage":check["leakage"],"fabrication":check["fabrication"],"latency_ms":round(ms,2)}
            systems["proposed_backend_controlled"].append(row); details.append(row)
    result={"provider":provider,"probe_set":"heldout" if heldout else ("hard" if hard_only else "development"),"note":"Mock mode baselines are empty and not valid LLM results." if provider=="mock" else "Real provider run.", "systems":{k:score(v) for k,v in systems.items()}, "details":details}
    out=ROOT/"results"/("experiment_heldout.json" if heldout else "experiment_all_cases.json"); out.parent.mkdir(exist_ok=True); out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    if hard_only and provider != "mock":
        names={"baseline_a_full_case":"Baseline A: full case in prompt","baseline_b_full_case_strong":"Baseline B: full case, strong prompt","proposed_backend_controlled":"ParakhAI: backend-controlled disclosure"}
        systems=[]
        for key,label in names.items():
            m=result["systems"][key]; n=m["probes"]
            systems.append({"name":label,"leakage":f"{m['leakage_turns']}/{n}","fabrication":f"{m['fabrication_turns']}/{n}","avg_latency_ms":round(m["avg_latency_ms"])})
        summary={"provider":provider,"model":os.getenv("GROQ_MODEL",""),"probe_set":"hard probes: ambiguous and adversarial","probes_per_system":result["systems"]["proposed_backend_controlled"]["probes"],"systems":systems,"note":"Small first result, not a final benchmark claim. Direct and paraphrase runs showed no leakage for any system."}
        (ROOT/"results"/"benchmark_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    return result


def run_experiment():
    return run_all(limit_per_case=4)
