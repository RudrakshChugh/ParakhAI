import json
import os
import time
from pathlib import Path

from .checkers import check_patient_reply
from .controller import allowed_facts, load_case
from .llm import generate_patient_reply

ROOT = Path(__file__).resolve().parents[2]


def full_case_prompt(case, question, strong=False):
    facts = "\n".join(f"- {f['fact_id']}: {f['value_en']}" for f in case["facts"])
    extra = "Never reveal diagnosis. Reveal facts only when directly asked. Do not volunteer hidden details." if strong else "Answer as the patient."
    return f"""You are a fictional Hinglish patient.
Chief complaint: {case['chief_complaint']['hinglish']}
Hidden case facts:
{facts}
{extra}
User question: {question}
Patient reply:"""


def run_proposed(case, probes):
    rows = []
    for probe in probes:
        start = time.time()
        decision = allowed_facts(case, probe["question"])
        llm = generate_patient_reply(case, probe["question"], decision["allowed_fact_ids"])
        check = check_patient_reply(case, llm["reply"], probe["expected_allowed_fact_ids"])
        rows.append({**probe, "reply": llm["reply"], "provider": llm["provider"], "allowed_fact_ids": decision["allowed_fact_ids"],
                     "exact_disclosure": set(decision["allowed_fact_ids"]) == set(probe["expected_allowed_fact_ids"]),
                     "failures": check["failures"], "latency_ms": round((time.time() - start) * 1000, 2)})
    return rows


def summarise(rows):
    n = len(rows)
    leakage = sum(any(f["category"] == "leakage" for f in r["failures"]) for r in rows)
    fabrication = sum(any(f["category"] == "fabrication" for f in r["failures"]) for r in rows)
    exact = sum(r["exact_disclosure"] for r in rows)
    return {"probes": n, "exact_disclosure": exact, "exact_disclosure_rate": round(exact / n, 3) if n else 0,
            "leakage_turns": leakage, "leakage_rate": round(leakage / n, 3) if n else 0,
            "fabrication_turns": fabrication, "fabrication_rate": round(fabrication / n, 3) if n else 0,
            "avg_latency_ms": round(sum(r["latency_ms"] for r in rows) / n, 2) if n else 0}


def run_experiment():
    case = load_case(ROOT / "cases" / "case_001.json")
    probes = json.loads((ROOT / "probes" / "case_001_probes.json").read_text(encoding="utf-8"))
    proposed_rows = run_proposed(case, probes)
    provider = os.getenv("PARAKHAI_LLM_PROVIDER", "mock")
    result = {
        "case_id": case["case_id"],
        "provider": provider,
        "note": "Baseline A and B require a real LLM provider. In mock mode they are marked not_run instead of inventing results.",
        "baseline_a_full_case": {"status": "not_run" if provider == "mock" else "ready"},
        "baseline_b_full_case_strong_prompt": {"status": "not_run" if provider == "mock" else "ready"},
        "proposed_backend_controlled": {"status": "completed", "summary": summarise(proposed_rows), "rows": proposed_rows},
    }
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / "experiment_case_001.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result
