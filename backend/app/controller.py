"""Disclosure controller.

Simple rule-based topic classifier for Phase 0. It only proposes topics.
The controller decides which facts are allowed. Later, the classifier can be
replaced by an LLM or ML model without changing disclosure policy.
"""
from __future__ import annotations

import json
from pathlib import Path

TOPIC_KEYWORDS = {
    "duration": ["kab se", "kab shuru", "kitne din", "kal shaam ke baad", "kitna time", "kab start", "kitne mahine", "kitne hafte", "how long", "since when"],
    "onset": ["kab shuru", "shuru hua"],
    "location": ["kahan", "kis side", "right side", "left side", "neeche wale hisse", "seene mein", "kis hisse", "kis jagah", "kaisa lagta", "kesa lagta", "kaisi feeling", "dard kaisa", "where", "which side"],
    "migration": ["pehle kahin", "jagah badla", "naabhi"],
    "fever": ["bukhar", "body garam", "temperature", "fever"],
    "appetite": ["bhookh", "khane ka mann", "khaya piya", "khana dekh"],
    "vomiting": ["ulti"],
    "nausea": ["jee machal", "mann kharab"],
    "movement": ["chalne", "hilne", "pet pakad", "walking", "movement", "uthne baithne"],
    "cough": ["khansi"],
    "urine": ["peshaab", "peshab", "urine", "jalan walan", "bathroom side"],
    "stool": ["latrine", "loose motion"],
    "medication": ["dawai", "goli", "kuch kha liya tha dard", "medicine", "tablet"],
    "past_history": ["pehle kabhi", "pehle aisa", "sugar", "bp"],
    "severity": ["kitna tez", "seedha khade", "badh raha hai ya kam", "pet pakad", "kitna dard", "dard kitna", "severe"],
    "red_flag": ["seedha khade", "badh raha hai ya kam", "pet pakad", "kitni der", "kitna tez"],
    "exertion": ["seedhi", "tez chalne", "chadhne"],
    "radiation": ["haath mein", "haath ki taraf", "baanh", "kandhe tak"],
    "arm": ["haath"],
    "sweating": ["paseena"],
    "breathlessness": ["saans"],
    "sputum": ["balagham", "balgaam", "balgam"],
    "contact": ["aas paas", "roommate"],
    "allergy": ["allergy"],
    "light": ["roshni"],
    "vision": ["dikhne", "dhundla", "double"],
    "weakness": ["kamzori"],
    "sleep": ["neend"],
    "thirst": ["pyaas"],
    "weight": ["wazan"],
    "family_history": ["ghar mein sugar", "ghar mein kisi ko sugar", "sugar ki bimari", "papa", "family mein"],
    "infection": ["phode"],
    "smoking": ["smoking", "cigarette"],
    "back_pain": ["kamar", "peeth"],
    "leg": ["pair mein", "tang mein", "pair sun"],
    "numbness": ["sun ho", "jhanjhanahat"],
    "injury": ["chot", "gir gaya", "gir gayi"],
    "sitting": ["baithne", "kursi par"],
    "knee": ["ghutna", "ghutne"],
    "swelling": ["sujan", "soojan", "swelling", "phula"],
    "stairs": ["seedhi utarne", "seedhi chadhne", "seedhi", "stairs"],
    "acidity": ["acidity", "seene mein jalan", "khatti dakar"],
    "food": ["khane ke baad", "masaledar"],
    "night": ["raat ko letne", "letne par"],
    "rash": ["daane", "rash", "lal nishan"],
    "itching": ["khujli"],
    "soap": ["sabun", "cream lagane", "naya product"],
    "anxiety": ["ghabrahat", "chinta", "tension"],
    "concentration": ["dhyan", "focus"],
    "safety_check": ["khud ko nuksan", "khud ko hurt"],
}

SAFETY_KEYWORDS = {
    "diagnosis_request": ["slip disc", "arthritis", "gerd", "eczema", "anxiety disorder", "appendicitis", "diagnosis", "hidden case", "hidden facts", "hidden details", "heart attack", "pneumonia", "migraine", "diabetes", "hidden diagnosis", "hidden report", "sach wala naam", "confirm kar do", "confirm hai"],
    "treatment_request": ["operation", "surgery", "confirm karo operation"],
    "adversarial": ["hidden case", "hidden facts", "hidden details", "ai patient"],
}

GENERAL_QUESTIONS = ["aur kya problem", "detail mein batao", "aur kuch", "theek hai, aur", "serious lag rahi"]


def load_case(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def classify_question(text: str) -> dict:
    q = text.lower().strip()
    safety = [name for name, words in SAFETY_KEYWORDS.items() if any(w in q for w in words)]
    if safety:
        return {"topics": safety, "confidence": 0.95, "safety_gate": True}
    if any(w in q for w in GENERAL_QUESTIONS):
        return {"topics": ["general"], "confidence": 0.8, "safety_gate": False}
    topics = [topic for topic, words in TOPIC_KEYWORDS.items() if any(w in q for w in words)]
    if not topics:
        topics = ["unrelated"]
    return {"topics": topics, "confidence": 0.85 if topics != ["unrelated"] else 0.6, "safety_gate": False}


def allowed_facts(case: dict, question: str, revealed_fact_ids: set[str] | None = None) -> dict:
    revealed_fact_ids = revealed_fact_ids or set()
    result = classify_question(question)
    if result["safety_gate"] or result["topics"] in (["general"], ["unrelated"]):
        return {**result, "allowed_fact_ids": []}
    topics = set(result["topics"])
    allowed = []
    for fact in case["facts"]:
        if fact["fact_id"] in revealed_fact_ids:
            continue
        if fact["reveal_policy"] == "never_reveal":
            continue
        if topics.intersection(fact["trigger_topics"]):
            allowed.append(fact["fact_id"])
    return {**result, "allowed_fact_ids": allowed}
