def build_report(case, messages, revealed_fact_ids):
    revealed = set(revealed_fact_ids)
    items = []
    total_weight = sum(r["weight"] for r in case["rubric"])
    earned = 0.0
    for rubric in case["rubric"]:
        linked = set(rubric["linked_fact_ids"])
        covered = bool(linked.intersection(revealed))
        if covered:
            earned += rubric["weight"]
        evidence = []
        for msg in messages:
            if msg["role"] == "user" and covered:
                evidence.append(msg["message_id"])
                break
        items.append({
            "rubric_id": rubric["rubric_id"],
            "topic": rubric["topic"],
            "covered": covered,
            "critical": rubric["critical"],
            "why_it_matters": rubric["why_it_matters"],
            "evidence_message_ids": evidence if covered else [],
            "status": "covered" if covered else "not asked",
        })
    return {
        "case_id": case["case_id"],
        "coverage_score": round(earned / total_weight, 3) if total_weight else 0,
        "revealed_fact_ids": sorted(revealed),
        "items": items,
        "note": "Deterministic coverage report. Semantic examiner and human agreement come next.",
    }
