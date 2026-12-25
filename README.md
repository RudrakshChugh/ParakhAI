# ParakhAI: Hinglish Virtual Patient Simulation and Evaluation Benchmark

ParakhAI creates fictional Hinglish patients with hidden symptoms. The backend controls which facts may be revealed, the patient model speaks naturally using only allowed facts, and the examiner scores history taking with transcript evidence.

This is a medical education and AI evaluation project. It is not a diagnostic system and does not give diagnosis or treatment advice to real patients.

## Current status
Phase 0 specification and one-case controller foundation. No clinical validation claim. First case is fictional and unreviewed.

## Structure
- specs: case schema, disclosure state machine, metrics, database and API design
- cases: fictional patient cases
- probes: controller test questions with expected topics and allowed fact IDs
- backend: FastAPI backend
- tests: controller and API tests
