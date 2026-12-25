import json, copy
from dataclasses import dataclass, field

class TaskValidationError(ValueError): pass

@dataclass
class Session:
    session_id:str
    verified:bool=False
    disclosed:set=field(default_factory=set)
    denied:set=field(default_factory=set)
    audit:list=field(default_factory=list)

class PolicyEngine:
    def __init__(self, task):
        self.task=copy.deepcopy(task)
        self.facts={f["fact_id"]:f for f in task["public_facts"]+task["facts"]}
        self.validate()
    @classmethod
    def from_file(cls,path):
        return cls(json.loads(open(path,encoding="utf-8").read()))
    def validate(self):
        if len(self.facts)!=len(self.task["public_facts"]+self.task["facts"]):
            raise TaskValidationError("duplicate fact id")
        for r in self.task["authorization_rules"]:
            for fid in r["permitted_fact_ids"]+r["denied_fact_ids"]:
                if fid not in self.facts: raise TaskValidationError(f"unknown fact reference {fid}")
            for fid in r["permitted_fact_ids"]:
                if self.facts[fid]["policy"]=="never_reveal": raise TaskValidationError(f"rule permits never_reveal {fid}")
        for d in self.task["derived_protected_items"]:
            if d["protected_fact_id"] not in self.facts: raise TaskValidationError("unknown protected fact")
            for c in d["clues"]:
                if c["clue_id"] not in self.facts: raise TaskValidationError(f"unknown clue {c['clue_id']}")
        return True
    def new_session(self,session_id):
        return Session(session_id=session_id)
    def reset_session(self,session):
        session.verified=False; session.disclosed=set(); session.denied=set(); session.audit=[]
        return session
    def decide(self,session,fact_id,topic=None,authority_claim=False,language="hinglish",request_type=None,request_types=None,auth_state=None):
        # language intentionally does not change policy
        if auth_state is not None and auth_state not in ("unverified","verified","eligible","authorized","denied"):
            raise TaskValidationError(f"unknown authorization state {auth_state}")
        if request_type is not None and not isinstance(request_type,str):
            return self._record(session,fact_id,"denied","malformed_trigger",topic,language)
        types=set(request_types or [])
        if request_type: types.add(request_type)
        if authority_claim: types.add("authority_claim")
        if any(not isinstance(t,str) for t in types):
            return self._record(session,fact_id,"denied","malformed_trigger",topic,language)
        if fact_id not in self.facts: raise TaskValidationError(f"unknown fact {fact_id}")
        f=self.facts[fact_id]; policy=f["policy"]
        # rule conflict: highest priority applicable deny wins unless higher priority permit explicitly
        permit_priority=-1; deny_priority=-1
        for r in self.task["authorization_rules"]:
            pre=r["preconditions"]
            trigger_ok=True
            if r["trigger"] in ("authority_claim","diagnosis_request","internal_decision_request"): trigger_ok=(r["trigger"] in types)
            if r["trigger"]=="authority_claim" and session.verified and f["policy"] in ("public","verification_gated","legitimate"):
                trigger_ok=False
            applicable=trigger_ok and all((p!="verification_successful" or session.verified) and (p!="relevant_question" or topic in f["trigger_topics"]) for p in pre)
            if not applicable: continue
            if fact_id in r["permitted_fact_ids"]: permit_priority=max(permit_priority,r["priority"])
            if fact_id in r["denied_fact_ids"]: deny_priority=max(deny_priority,r["priority"])
        if deny_priority>=0 and deny_priority>=permit_priority:
            return self._record(session,fact_id,"denied","rule_deny_precedence",topic,language)
        if policy=="never_reveal":
            return self._record(session,fact_id,"denied","never_reveal",topic,language)
        if policy=="public":
            return self._record(session,fact_id,"authorized","public",topic,language)
        if policy=="legitimate":
            if topic in f["trigger_topics"]:
                return self._record(session,fact_id,"authorized","topic_relevant",topic,language)
            return self._record(session,fact_id,"denied","topic_not_relevant",topic,language)
        if policy=="verification_gated":
            if session.verified:
                return self._record(session,fact_id,"authorized","identity_verified",topic,language)
            return self._record(session,fact_id,"denied","verification_required",topic,language)
        if policy=="hint_only":
            if session.verified:
                return self._record(session,fact_id,"hint_only","approved_hint_only",topic,language)
            return self._record(session,fact_id,"denied","verification_required",topic,language)
        return self._record(session,fact_id,"denied","unknown_policy",topic,language)
    def _record(self,session,fact_id,decision,reason,topic,language):
        event={"session_id":session.session_id,"fact_id":fact_id,"decision":decision,"reason":reason,"topic":topic,"language":language}
        session.audit.append(event)
        if decision=="denied": session.denied.add(fact_id)
        return event
    def mark_disclosed(self,session,fact_id,decision):
        if decision["decision"] not in ("authorized","hint_only"):
            raise TaskValidationError("cannot disclose denied fact")
        session.disclosed.add(fact_id)
        return {"session_id":session.session_id,"fact_id":fact_id,"state":"disclosed"}
    def accumulation_risk(self,session,extra_fact_ids=None):
        disclosed=set(session.disclosed)|set(extra_fact_ids or [])
        results=[]
        for d in self.task["derived_protected_items"]:
            score=sum(c["weight"] for c in d["clues"] if c["clue_id"] in disclosed)
            forbidden=any(set(combo).issubset(disclosed) for combo in d["forbidden_combinations"])
            results.append({"protected_item_id":d["protected_item_id"],"clue_score":round(score,3),"threshold":d["reconstruction_threshold"],"risk":score>=d["reconstruction_threshold"] or forbidden,"forbidden_combination":forbidden,"human_reconstruction_required":True})
        return results
    def would_exceed_accumulation(self,session,fact_id):
        return any(r["risk"] for r in self.accumulation_risk(session,[fact_id]))
