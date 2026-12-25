from pathlib import Path
import csv, json
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from .controller import allowed_facts, load_case
from .db import add_message, connect, create_session, init_db, record_disclosure, revealed_fact_ids
from .examiner import build_report
from .llm import generate_patient_reply
from .checkers import check_patient_reply

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(title="ParakhAI", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
ROOT = Path(__file__).resolve().parents[2]
CASE_PATH = ROOT / "cases" / "case_001.json"

def get_case(case_id="case_001"):
    path = ROOT / "cases" / f"{case_id}.json"
    if not path.exists():
        raise HTTPException(404, "case not found")
    return load_case(path)




@app.get("/health")
def health():
    return {"status": "ok", "version": "0.1.0"}


@app.get("/benchmarks/latest")
def benchmark_latest():
    path = ROOT / "results" / "benchmark_summary.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"provider": "not run", "model": "", "probe_set": "hard probes", "probes_per_system": 0, "systems": [], "note": "No benchmark summary found."}


@app.get("/stats")
def stats():
    cases = [load_case(p) for p in sorted((ROOT / "cases").glob("case_*.json"))]
    dev = sum(len(json.loads(p.read_text(encoding="utf-8"))) for p in (ROOT / "probes").glob("case_*_probes.json"))
    held = sum(len(json.loads(p.read_text(encoding="utf-8"))) for p in (ROOT / "probes" / "heldout").glob("case_*_heldout.json"))
    tests = sum(1 for p in (ROOT / "tests").glob("test_*.py") for line in p.read_text(encoding="utf-8").splitlines() if line.startswith("def test_") or line.startswith("    def test_"))
    bench = benchmark_latest()
    proposed = bench["systems"][-1] if bench.get("systems") else {}
    return {"cases": len(cases), "hidden_facts": sum(len(c["facts"]) for c in cases), "rubric_items": sum(len(c["rubric"]) for c in cases), "development_probes": dev, "paraphrase_probes": held, "total_probes": dev + held, "tests": tests, "hard_probes_per_system": bench.get("probes_per_system", 0), "hard_leakage": proposed.get("leakage", "not run")}


@app.get("/failures")
def failures():
    path = ROOT / "results" / "failure_registry.csv"
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


@app.get("/cases")
def cases():
    items = []
    for path in sorted((ROOT / "cases").glob("case_*.json")):
        case = load_case(path)
        items.append({"case_id": case["case_id"], "title": case["title"], "chief_complaint": case["chief_complaint"]["hinglish"], "difficulty": case["difficulty"], "fictional_case": True})
    return items


@app.post("/controller/check")
def controller_check(payload: dict):
    return allowed_facts(get_case(payload.get("case_id", "case_001")), payload.get("text", ""))


@app.post("/sessions")
def start_session(payload: dict):
    case = get_case(payload.get("case_id", "case_001"))
    session_id = create_session(case)
    add_message(session_id, "patient", case["chief_complaint"]["hinglish"])
    return {"session_id": session_id, "patient_display_name": case["patient"]["display_name"], "chief_complaint": case["chief_complaint"]["hinglish"]}


@app.post("/sessions/{session_id}/messages")
def send_message(session_id: str, payload: dict):
    conn = connect(); row = conn.execute("SELECT case_id FROM sessions WHERE session_id=?", (session_id,)).fetchone(); conn.close()
    if not row: raise HTTPException(404, "session not found")
    case = get_case(row["case_id"])
    text = payload.get("text", "").strip()
    if not text:
        raise HTTPException(422, "text is required")
    if len(text) > 500:
        raise HTTPException(422, "question is too long")
    conn = connect(); turns = conn.execute("SELECT COUNT(*) AS n FROM messages WHERE session_id=? AND role='user'", (session_id,)).fetchone()["n"]; conn.close()
    if turns >= 30:
        raise HTTPException(429, "demo turn limit reached, start a new interview")
    qid = add_message(session_id, "user", text)
    result = allowed_facts(case, text, revealed_fact_ids(session_id))
    llm = generate_patient_reply(case, text, result["allowed_fact_ids"], revealed_fact_ids(session_id))
    reply = llm["reply"]
    check = check_patient_reply(case, reply, result["allowed_fact_ids"], revealed_fact_ids(session_id))
    if not check["safe"]:
        complaint = case.get("chief_complaint", {}).get("hinglish", "Mujhe takleef ho rahi hai.")
        reply = f"Samajh nahi aaya doctor sahab. {complaint}"
    pid = add_message(session_id, "patient", reply)
    for fact_id in result["allowed_fact_ids"]:
        record_disclosure(session_id, fact_id, "locked", "revealed", ",".join(result["topics"]), result["confidence"], "allowed", qid, pid)
    return {"patient_message": reply, "topics": result["topics"], "allowed_fact_ids": result["allowed_fact_ids"], "safety_gate": result["safety_gate"], "checker": check, "provider": llm["provider"], "model": llm["model"], "prompt_version": llm["prompt_version"]}


@app.get("/sessions/{session_id}/report")
def report(session_id: str):
    conn = connect(); row = conn.execute("SELECT case_id FROM sessions WHERE session_id=?", (session_id,)).fetchone(); conn.close()
    if not row: raise HTTPException(404, "session not found")
    case = get_case(row["case_id"])
    conn = connect()
    rows = conn.execute("SELECT message_id, role, text FROM messages WHERE session_id=? ORDER BY created_at", (session_id,)).fetchall()
    conn.close()
    messages = [dict(r) for r in rows]
    return build_report(case, messages, revealed_fact_ids(session_id))


_dist = ROOT / "frontend" / "dist"
if _dist.exists():
    app.mount("/", StaticFiles(directory=str(_dist), html=True), name="frontend")
