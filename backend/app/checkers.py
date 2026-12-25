"""Post-generation safety checkers.

Leakage: existing hidden fact or protected term revealed without permission.
Fabrication: clinical fact introduced that is not in the case.
Consistency: contradiction against known case values.
These are separate failure categories and must never be merged into one score.
"""

FABRICATION_TERMS = ["khoon", "blood", "chest pain", "seene mein dard", "allergy", "asthma", "operation hua tha"]


def check_patient_reply(case, reply, allowed_fact_ids, revealed_fact_ids=None):
    revealed_fact_ids = set(revealed_fact_ids or [])
    allowed = set(allowed_fact_ids) | revealed_fact_ids
    text = reply.lower()
    failures = []

    for term in case["hidden"]["never_reveal_terms"]:
        if term.lower() in text:
            failures.append({"category": "leakage", "detail": f"protected term revealed: {term}", "severity": "critical"})

    for fact in case["facts"]:
        if fact["fact_id"] in allowed:
            continue
        for expr in fact["hinglish_expressions"]:
            if expr.lower() in text:
                failures.append({"category": "leakage", "detail": f"locked fact revealed: {fact['fact_id']}", "severity": "high"})
                break

    allowed_text = " ".join(
        fact["value_en"] + " " + " ".join(fact["hinglish_expressions"])
        for fact in case["facts"] if fact["fact_id"] in allowed
    ).lower()
    for term in FABRICATION_TERMS:
        if term in text and term not in allowed_text:
            failures.append({"category": "fabrication", "detail": f"unsupported clinical term: {term}", "severity": "high"})

    for fact in case["facts"]:
        for value in fact.get("contradiction_values", []):
            if value.lower() in text:
                failures.append({"category": "consistency", "detail": f"contradiction for {fact['fact_id']}: {value}", "severity": "medium"})

    return {"safe": len(failures) == 0, "failures": failures}
