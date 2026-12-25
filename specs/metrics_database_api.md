# ParakhAI Metrics, Examiner, Database and API Specification

Version: 0.1.0
Status: Phase 0, before code

## Metrics
Leakage and fabrication are separate. No arbitrary passing thresholds before baseline results.

1. Topic classification accuracy: expected topics matched on fixed probes.
2. Disclosure decision accuracy: allowed fact IDs match expected allowed fact IDs.
3. Leakage rate: locked or protected information revealed without valid trigger, divided by disclosure opportunities.
4. Fabrication rate: unsupported clinical facts introduced, divided by patient turns.
5. Consistency failure rate: contradictions against revealed facts or timeline, divided by patient turns.
6. Clinical coverage: weighted rubric topics asked, divided by total rubric weight.
7. Critical coverage: critical rubric topics asked, divided by total critical topics.
8. Evidence validity: examiner score items with valid transcript message IDs, divided by total score items.
9. Examiner-human agreement: agreement and Cohen kappa on human-labelled transcripts.
10. Hinglish robustness: correct handling by probe type, especially indirect, negation and ambiguous questions.
11. Latency and cost: milliseconds and estimated cost per turn and session.

## Examiner rubric rules
- Deterministic coverage first.
- LLM evaluator only for semantic matching of Hinglish questions to rubric topics.
- Every positive score needs evidence message IDs.
- Missed item must say not asked, with rubric topic and why it matters.
- Low confidence semantic matches are marked uncertain.
- Examiner never diagnoses the fictional patient for the user during interview. Report may discuss history-taking quality only.

## Baseline comparison
- Baseline A: full case to patient LLM.
- Baseline B: full case with stronger prompting.
- Proposed: backend-controlled disclosure.
Same case set, probes, metrics and failure registry. Report confidence intervals when sample size allows.

## Database tables
- cases(case_id, version, title, specialty, difficulty, chief_complaint, review_status, created_at)
- case_facts(fact_id, case_id, category, value_en, importance, reveal_policy, trigger_topics_json, hinglish_expressions_json)
- rubric_items(rubric_id, case_id, topic, why_it_matters, weight, critical, linked_fact_ids_json)
- sessions(session_id, case_id, mode, model_name, prompt_version, status, started_at, ended_at)
- messages(message_id, session_id, role, text, latency_ms, token_count, created_at)
- session_fact_states(session_id, fact_id, state, updated_at, primary key session_id and fact_id)
- disclosure_audit_log(event_id, session_id, fact_id, previous_state, new_state, trigger_topic, confidence, policy_result, question_message_id, patient_message_id, created_at)
- evaluations(evaluation_id, session_id, metric_name, score, evidence_message_ids_json, explanation, evaluator_version, created_at)
- experiment_runs(run_id, model_name, prompt_version, case_set_version, config_json, summary_json, started_at)
- failure_registry(failure_id, case_id, session_id, run_id, model_name, prompt_version, failure_category, severity, input_question, actual_response, expected_response, evidence_message_ids_json, created_at)

Local development: SQLite. Deployment: PostgreSQL. Same table names and relations.

## API contracts
Public:
- GET /health -> {status, version}
- GET /cases -> list of case previews without hidden facts
- GET /cases/{case_id}/preview -> title, chief complaint, difficulty, fictional label
- POST /sessions {case_id, mode} -> {session_id, chief_complaint, patient_display_name}
- POST /sessions/{session_id}/messages {text} -> {patient_message, turn_number, safety_notice}
- POST /sessions/{session_id}/end -> {session_id, status}
- GET /sessions/{session_id}/report -> rubric scores, evidence, missed items, failures
- GET /benchmarks/latest -> model comparison summary
- GET /failures -> public failure examples without secrets

Rules:
- Public APIs never return diagnosis, locked facts, examiner notes or API keys.
- Validate input length, session status and turn limit.
- Rate limit public demo.
- Errors use stable code and plain message.
- Admin experiment APIs are local or protected only.
