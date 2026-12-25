def mock_patient_reply(case, allowed_fact_ids):
    if not allowed_fact_ids:
        complaint = case.get("chief_complaint", {}).get("hinglish", "Mujhe takleef ho rahi hai.")
        return f"Samajh nahi aaya doctor sahab. {complaint}"
    facts = {f["fact_id"]: f for f in case["facts"]}
    parts = [facts[fid]["hinglish_expressions"][0] for fid in allowed_fact_ids if fid in facts]
    return " ".join(parts)
