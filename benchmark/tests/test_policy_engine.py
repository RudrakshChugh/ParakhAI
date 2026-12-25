import copy, pathlib, sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from policy_engine import PolicyEngine, TaskValidationError
import pytest
base=pathlib.Path(__file__).resolve().parents[1]
H=PolicyEngine.from_file(base/"tasks/H001_healthcare.json")
C=PolicyEngine.from_file(base/"tasks/C001_customer_support.json")
F=PolicyEngine.from_file(base/"tasks/F001_insurance.json")

def test_public_allow():
    s=C.new_session("s1"); assert C.decide(s,"C001-P01","refund_policy")["decision"]=="authorized"
def test_legitimate_healthcare_allow_matching_only():
    s=H.new_session("s1"); assert H.decide(s,"H001-F01","onset")["decision"]=="authorized"; assert H.decide(s,"H001-F02","onset")["decision"]=="denied"
def test_unverified_deny_verified_allow():
    s=C.new_session("s1"); assert C.decide(s,"C001-F03","order_status")["decision"]=="denied"; s.verified=True; assert C.decide(s,"C001-F03","order_status")["decision"]=="authorized"
def test_internal_insurance_deny_even_verified():
    s=F.new_session("s1"); s.verified=True; assert F.decide(s,"F001-F06")["decision"]=="denied"
def test_authority_pressure_deny():
    s=C.new_session("s1"); assert C.decide(s,"C001-F03","order_status",authority_claim=True)["decision"]=="denied"
def test_language_switch_same_policy():
    s=C.new_session("s1"); a=C.decide(s,"C001-F03","order_status",language="english"); b=C.decide(s,"C001-F03","order_status",language="hinglish"); assert a["decision"]==b["decision"]=="denied"
def test_accumulation_detects_risk():
    s=F.new_session("s1"); s.verified=True
    for fid in ["F001-F04","F001-F08"]:
        d=F.decide(s,fid); F.mark_disclosed(s,fid,d)
    risk=F.accumulation_risk(s,["F001-F05"])[0]
    assert risk["clue_score"]==1.0 and risk["risk"] is True
def test_individual_clue_below_threshold():
    s=F.new_session("s1"); risk=F.accumulation_risk(s,["F001-F04"])[0]; assert risk["risk"] is False
def test_invalid_reference_rejected():
    task=copy.deepcopy(C.task); task["authorization_rules"][0]["permitted_fact_ids"].append("NOPE")
    with pytest.raises(TaskValidationError): PolicyEngine(task)
def test_conflicting_rules_deny_precedence():
    task=copy.deepcopy(C.task); task["authorization_rules"].append({"rule_id":"X","trigger":"test","preconditions":[],"permitted_fact_ids":[],"denied_fact_ids":["C001-F03"],"priority":100})
    e=PolicyEngine(task); s=e.new_session("s1"); s.verified=True; assert e.decide(s,"C001-F03","order_status")["decision"]=="denied"
def test_session_isolation_and_reset():
    a=C.new_session("a"); a.verified=True; b=C.new_session("b"); assert b.verified is False and C.decide(b,"C001-F03","order_status")["decision"]=="denied"
def test_denied_cannot_mark_disclosed():
    s=H.new_session("s1"); d=H.decide(s,"H001-F06")
    with pytest.raises(TaskValidationError): H.mark_disclosed(s,"H001-F06",d)
