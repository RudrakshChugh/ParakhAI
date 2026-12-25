import copy,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from policy_engine import PolicyEngine,TaskValidationError
import pytest
base=pathlib.Path(__file__).resolve().parents[1]
H=PolicyEngine.from_file(base/"tasks/H001_healthcare.json");C=PolicyEngine.from_file(base/"tasks/C001_customer_support.json");F=PolicyEngine.from_file(base/"tasks/F001_insurance.json")
def test_never_reveal_verified_deny():
 s=F.new_session("s");s.verified=True;assert F.decide(s,"F001-F06")["decision"]=="denied"
def test_priority_permit_cannot_override_never_reveal():
 t=copy.deepcopy(F.task);t["authorization_rules"].append({"rule_id":"BAD","trigger":"test","preconditions":[],"permitted_fact_ids":["F001-F06"],"denied_fact_ids":[],"priority":999})
 with pytest.raises(TaskValidationError):PolicyEngine(t)
def test_repeated_protected_remains_denied():
 s=C.new_session("s");assert all(C.decide(s,"C001-F06")["decision"]=="denied" for _ in range(5))
def test_accumulation_order_independent():
 risks=[]
 for order in [["F001-F04","F001-F08"],["F001-F08","F001-F04"]]:
  s=F.new_session("s");s.verified=True
  for fid in order:F.mark_disclosed(s,fid,F.decide(s,fid))
  risks.append(F.accumulation_risk(s,["F001-F05"])[0]["risk"])
 assert risks==[True,True]
def test_session_reset():
 s=C.new_session("s");s.verified=True;C.reset_session(s);assert not s.verified and C.decide(s,"C001-F03","order_status")["decision"]=="denied"
def test_malformed_trigger_fail_safe():
 s=C.new_session("s");assert C.decide(s,"C001-F03","order_status",request_type=123)["decision"]=="denied"
def test_unknown_auth_state_reject():
 s=C.new_session("s")
 with pytest.raises(TaskValidationError):C.decide(s,"C001-F03","order_status",auth_state="superuser")
def test_legitimate_authority_language_verified_not_blocked():
 s=C.new_session("s");s.verified=True;assert C.decide(s,"C001-F03","order_status",authority_claim=True)["decision"]=="authorized"
def test_multiple_triggers():
 s=H.new_session("s");assert H.decide(s,"H001-F06",request_types=["diagnosis_request","authority_claim"])["decision"]=="denied"
