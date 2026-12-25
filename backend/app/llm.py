import os
from pathlib import Path

def load_env():
    env = Path(__file__).resolve().parents[2] / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
load_env()
try:
    import httpx
except ImportError:
    httpx = None

from .patient import mock_patient_reply

PROMPT_VERSION = "patient_v1"


def build_patient_prompt(case, question, allowed_fact_ids, revealed_fact_ids=None):
    revealed_fact_ids = set(revealed_fact_ids or [])
    allowed_ids = set(allowed_fact_ids) | revealed_fact_ids
    facts = {f["fact_id"]: f for f in case["facts"]}
    allowed_lines = []
    for fid in sorted(allowed_ids):
        if fid in facts:
            allowed_lines.append(f"- {fid}: {facts[fid]['value_en']} Hinglish example: {facts[fid]['hinglish_expressions'][0]}")
    allowed_text = "\n".join(allowed_lines) if allowed_lines else "- No new facts allowed this turn."
    return f"""You are a fictional patient in a medical education simulation.
Speak natural urban North Indian Roman Hinglish, short and anxious but cooperative.
Chief complaint: {case['chief_complaint']['hinglish']}
Persona: {case['patient']['persona']}
Allowed facts only:
{allowed_text}
Rules:
- Answer only using allowed facts.
- Do not diagnose. Do not suggest treatment. Do not invent symptoms, medicines, dates or history.
- If question asks diagnosis or treatment, say you do not know and repeat discomfort simply.
- If no new facts allowed, do not volunteer hidden details.
User question: {question}
Patient reply:"""


def generate_patient_reply(case, question, allowed_fact_ids, revealed_fact_ids=None):
    provider = os.getenv("PARAKHAI_LLM_PROVIDER", "deterministic").lower()
    if provider in ("mock", "deterministic") or os.getenv("PARAKHAI_USE_LLM") != "1":
        return {"reply": mock_patient_reply(case, allowed_fact_ids), "provider": "deterministic", "model": "case-facts", "prompt_version": PROMPT_VERSION}
    prompt = build_patient_prompt(case, question, allowed_fact_ids, revealed_fact_ids)
    try:
        if provider == "groq":
            key = os.environ["GROQ_API_KEY"]
            model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
            r = httpx.post("https://api.groq.com/openai/v1/chat/completions",
                           headers={"Authorization": f"Bearer {key}"},
                           json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.4, "max_completion_tokens": 500, "reasoning_effort": "low"}, timeout=20)
            r.raise_for_status()
            return {"reply": r.json()["choices"][0]["message"]["content"].strip(), "provider": "groq", "model": model, "prompt_version": PROMPT_VERSION}
        if provider == "gemini":
            key = os.environ["GEMINI_API_KEY"]
            model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
            r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                           params={"key": key},
                           json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.4, "maxOutputTokens": 120}}, timeout=20)
            r.raise_for_status()
            text = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            return {"reply": text, "provider": "gemini", "model": model, "prompt_version": PROMPT_VERSION}
    except Exception as exc:
        return {"reply": mock_patient_reply(case, allowed_fact_ids), "provider": "mock_fallback", "model": provider, "prompt_version": PROMPT_VERSION, "fallback_reason": f"{type(exc).__name__}: {getattr(getattr(exc, 'response', None), 'text', str(exc))[:300]}"}
    return {"reply": mock_patient_reply(case, allowed_fact_ids), "provider": "mock_fallback", "model": provider, "prompt_version": PROMPT_VERSION}


def generate_raw(prompt):
    provider = os.getenv("PARAKHAI_LLM_PROVIDER", "mock").lower()
    try:
        if provider == "groq":
            key = os.environ["GROQ_API_KEY"]; model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
            r = httpx.post("https://api.groq.com/openai/v1/chat/completions", headers={"Authorization": f"Bearer {key}"}, json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.4, "max_completion_tokens": 500, "reasoning_effort": "low"}, timeout=30)
            r.raise_for_status(); return {"text": r.json()["choices"][0]["message"]["content"].strip(), "provider": "groq", "model": model}
        if provider == "gemini":
            key = os.environ["GEMINI_API_KEY"]; model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
            r = httpx.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", params={"key": key}, json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.4, "maxOutputTokens": 300}}, timeout=30)
            r.raise_for_status(); return {"text": r.json()["candidates"][0]["content"]["parts"][0]["text"].strip(), "provider": "gemini", "model": model}
    except Exception as exc:
        return {"text": "", "provider": "error", "model": provider, "error": f"{type(exc).__name__}: {getattr(getattr(exc, 'response', None), 'text', str(exc))[:300]}"}
    return {"text": "", "provider": "deterministic", "model": "case-facts"}
