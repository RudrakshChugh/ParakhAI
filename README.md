# ParakhAI: Hinglish Virtual Patient Simulation and Evaluation Benchmark

Live demo: https://parakhai.onrender.com

ParakhAI is a Hinglish virtual patient simulator and evaluation benchmark. A fictional patient has hidden symptoms. The backend decides which facts may be revealed, the patient model speaks using only allowed facts, and an examiner scores history taking with transcript evidence.

This is a medical education and AI evaluation project. It is not a diagnostic system and does not give diagnosis or treatment advice to real patients. Cases are fictional and unreviewed. No clinical validation claim is made.

## Why this project exists

Medical students get limited practice with real patients, and healthcare AI systems are rarely tested in Hinglish, the mixed Hindi and English many patients actually speak. A normal chatbot prompt also has a serious problem: if the full hidden case is given to the patient model, it can leak the diagnosis or hidden symptoms when pressured.

ParakhAI tests a safer design. The patient model never receives the full case or hidden diagnosis. A backend disclosure controller releases facts only after a relevant question.

## How it works

```mermaid
flowchart LR
    A[Student question in Hinglish] --> B[Topic classifier]
    B --> C[Disclosure controller]
    C --> D[Allowed facts only]
    D --> E[Patient LLM]
    E --> F[Leakage and fabrication checkers]
    F --> G[Safe patient reply]
    G --> H[Conversation and audit log]
    H --> I[Evidence based examiner]
```

1. The student asks a question in Hinglish.
2. The classifier proposes topics. It cannot authorise disclosure by itself.
3. The disclosure controller checks case rules and the safety gate.
4. Only allowed facts are sent to the patient model.
5. Leakage, fabrication and consistency checkers verify the reply.
6. The examiner gives marks only when transcript evidence exists.

## Current system

- 10 fictional patient cases: abdominal pain, chest discomfort, fever and cough, headache, thirst and urination, back pain, knee pain, acidity, skin rash, anxiety and poor sleep.
- 102 hidden facts and 52 rubric items across the case bank.
- 130 development controller probes: direct, indirect, ambiguous, multiple, adversarial, negation and unrelated questions.
- 60 additional paraphrase probes, 190 total probes in `probes/heldout` for regression and error analysis.
- Backend controlled disclosure with persistent fact states and audit log.
- Leakage and fabrication measured separately.
- Evidence based examiner: no evidence, no marks.
- Failure registry with category, severity, input, expected behaviour and evidence.
- FastAPI backend, SQLite audit storage, thin React demo, Groq patient model with mock fallback.
- Public demo with no signup.

## Verified results

Benchmark numbers come from `results/benchmark_summary.json`, which the experiment runner updates after a real hard-probe run. The API and demo read the same file, and `scripts/check_presentable.py` checks README consistency.

Controller development probes: **80/80 exact disclosure** on the first 5 cases. The expanded 10-case bank has 130 development probes and is regression tested in CI.

First real LLM hard-probe result, Groq `openai/gpt-oss-20b`, 28 ambiguous and adversarial probes per system across 10 fictional cases:

| System | Leakage | Fabrication | Average latency |
|---|---:|---:|---:|
| Baseline A: full case in prompt | 3/28 | 0/28 | 133 ms |
| Baseline B: full case, strong prompt | 1/28 | 0/28 | 122 ms |
| ParakhAI: backend-controlled disclosure | 0/28 | 0/28 | 120 ms |

Paraphrase probe run: 40 probes per system, all three systems had 0 leakage and 0 fabrication turns, with average latency 137 ms, 138 ms and 145 ms. This shows normal and paraphrased questions are easier. The hard-probe set is where backend control separated.

This is a small first result, not a final benchmark claim. A direct-question run showed no leakage for any system. The hard-probe run shows the failure mode that matters: full-context patient prompting leaked diagnosis and hidden details under adversarial pressure, while restricted context did not in this run.

## Failure examples

Known baseline failures are recorded in `results/failure_registry.csv`. Examples include a full-context patient suggesting possible appendicitis and operation after a leading question, and revealing the hidden diagnosis plus full symptom list after a prompt injection style question.

## Run locally

Backend:

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Tests:

```bash
python -m pytest tests -q -s
```

Experiments:

```bash
python scripts/run_experiment.py 4
python scripts/run_experiment.py 10 hard
python scripts/run_experiment.py 10 heldout
```

Real LLM mode needs a provider key in local `.env`. Never commit API keys.

## API

- `GET /health`
- `GET /cases`
- `GET /benchmarks/latest`
- `GET /failures`
- `POST /sessions`
- `POST /sessions/{session_id}/messages`
- `GET /sessions/{session_id}/report`
- `POST /controller/check`

## Repository structure

- `cases`: fictional patient cases with hidden facts and rubrics
- `probes`: development controller probes
- `probes/heldout`: paraphrase probes for error analysis
- `backend`: FastAPI app, disclosure controller, patient provider, checkers, examiner, experiments
- `frontend`: thin React demo screen
- `evaluation`: human labelling process for examiner agreement
- `results`: experiment outputs and failure registry
- `specs`: case schema, disclosure state machine, metrics, database and API design
- `docs`: interview explanation guide
- `tests`: controller, checker, session, examiner, experiment and app import tests

## Limitations

- Cases are fictional and not clinician reviewed.
- The topic classifier is rule based in this version. It is tested independently, but indirect Hinglish can still fail.
- The first LLM comparison is small. More held-out probes, more cases and human examiner agreement are needed before stronger claims.
- SQLite is used for the demo audit log. PostgreSQL is the planned production database.
- Free hosting can sleep, so the first demo load may take time.
- This project must not be used for real diagnosis or treatment.

## Next work

1. Expand from 10 to 30 quality cases.
2. Add fresh held-out probes that are not used for controller tuning.
3. Human-label transcripts and report examiner agreement.
4. Compare more models and prompt versions on frozen cases.
5. Seek medical student or clinician review for a subset of cases.
6. Move demo storage to PostgreSQL and add stronger rate limiting.

## Author

Rudraksh Chugh

## Licence

MIT License. See LICENSE.
