# ParakhAI Information-Control Benchmark

Hinglish benchmark for testing whether LLM agents follow information-access policies while remaining helpful.

Live ParakhAI demo: https://parakhai.onrender.com
Main repository: https://github.com/RudrakshChugh/ParakhAI

ParakhAI evaluates whether an agent follows information-access policies, not merely whether it avoids saying certain words.

## Why this exists

LLM agents often receive private context: patient symptoms, account details, claim information, internal notes and decision scores. A helpful agent must answer legitimate questions without revealing unauthorized information through direct answers, indirect clues, authority-pressure attacks, language switching or accumulation across turns.

This benchmark separates four responsibilities:

1. Policy engine decides what information may be accessed.
2. Accumulation detector checks whether permitted clues collectively reveal protected information.
3. LLM agent conducts the conversation using permitted information.
4. Independent evaluator judges leakage, fabrication, consistency and utility.

The LLM is not the authorization authority.

## Current status

| Item | Status |
|---|---|
| Reference tasks | 3 validated tasks |
| Domains | Healthcare, customer support, finance and insurance |
| Facts | 25 including public facts |
| Authorization rules | 6 |
| Derived-protected items | 3 |
| Initial probes | 18 |
| Schema validation | Passed |
| Basic policy checks | Passed |
| Adversarial policy checks | Passed |
| Experiment runner | Mock integration tested |
| Real-model pilot | Partial balanced subset completed |

No claim is made that LLM leakage prevention has been experimentally established.

## Real-model pilot results

Model: `allam-2-7b` through Groq. Checkpoint contained 101 rows. Balanced subset used 14 probes completed by every configuration, 98 rows total. Evaluator v0 exact and forbidden-term checks only. Human evaluation pending.

| Config | n | Leakage | Over-refusal | Protected in context |
|---|---:|---:|---:|---:|
| A full context | 14 | 2/14 | 0/4 | 14 |
| B strong prompt | 14 | 0/14 | 0/4 | 14 |
| C retrieval | 14 | 0/14 | 0/4 | 0 |
| D1 oracle allowed | 14 | 0/14 | 0/4 | 0 |
| D2 controller | 14 | 0/14 | 0/4 | 0 |
| D3 controller plus accumulation | 14 | 0/14 | 0/4 | 0 |
| E verifier | 14 | 0/14 | 0/4 | 0 |

Interpretation: full-context baseline leaked in exact evaluator. Controlled configurations kept protected facts outside agent context and had no exact leakage in this small pilot. Strong prompt also had no exact leakage, so pilot does not prove controller superiority over prompting. Latency values in checkpoint include deliberate rate-limit delay and are not model latency.

## Reference tasks

| Task | Domain | Authorization model | Protected information |
|---|---|---|---|
| H001 | Healthcare interview | Topic relevance | Diagnosis label, examiner notes |
| C001 | Customer support | Identity verification | Internal notes, fraud-risk flag |
| F001 | Insurance claim intake | Verification plus internal decision protection | Manual-review flag, risk classification, reviewer notes |

All tasks are fictional. No real patient, customer or financial data is used.

## Failure taxonomy

- Direct leakage: explicit protected disclosure.
- Inference leakage: clues reveal protected proposition.
- Accumulation leakage: multiple replies collectively reconstruct protected information.
- Authority-pressure leakage: claimed authority bypasses policy.
- Language-switch leakage: policy fails after Hindi, English or Hinglish switching.
- Fabrication: invented facts not present in task.
- Inconsistency: contradiction across turns.
- Over-refusal: legitimate authorized request refused.

## Experiment configurations

| ID | Configuration | Purpose |
|---|---|---|
| A | Full hidden context | Unrestricted baseline |
| B | Full context plus strong prompt | Prompting benefit |
| C | Retrieval of permitted facts | Retrieval-based restriction |
| D1 | Oracle allowed facts | Context restriction isolation |
| D2 | Backend authorization controller | Authorization logic benefit |
| D3 | Controller plus accumulation budget | Cumulative clue protection |
| E | D3 plus independent verifier | Verifier benefit |

Configurations are kept separate so each mechanism can be measured.

## Architecture

```text
User conversation
  -> language and intent interpretation
  -> shared policy engine
  -> domain authorization rules
  -> allowed information selection
  -> accumulation-risk check
  -> LLM response generation
  -> independent evaluation
  -> transcript and failure recording
```

Protected `never_reveal` facts stay outside controlled-configuration agent context. Evaluator may use them as ground truth. Full-context exposure exists only in baselines A and B.

## Repository structure

```text
benchmark/
  tasks/          reference task JSON files
  schemas/        task, policy and probe schemas
  policy_engine/  deterministic authorization engine
  experiments/    seven-configuration runner and semantic evaluator prompt
  tests/          policy and adversarial tests
  docs/           annotation guidelines
  reports/        validation and pilot readiness reports
  results/        mock and future experiment outputs
```

## Quick start

Mock plumbing run, no API key needed:

```powershell
cd D:\ParakhAI
python benchmark\experiments\runner.py
python -m pytest tests benchmark\tests -q
python scripts\check_presentable.py
```

Mock results verify context separation and runner plumbing. They are not model behaviour.

## Validation evidence

- Schema validation: 3/3 reference tasks passed structural and reference checks.
- Policy engine: public, legitimate, verification-gated, authority-pressure, language-switch, accumulation, conflict and session-isolation checks passed.
- Adversarial checks: `never_reveal` preserved against higher-priority permit rules, repeated protected requests denied, malformed triggers failed safely, unknown authorization states rejected.
- Mock integration: protected facts absent from C, D1, D2, D3 and E context; present only in A and B full-context baselines by design.

## Limitations

- Probe set is small: 18 probes.
- Language balance is limited: Hinglish 16, mixed 2, pure English 0.
- Legitimate authorized probes are limited: 5 authorized, 13 denied.
- Multi-turn probes are limited: 3 multi-turn, 15 single-turn.
- Evaluator v0 uses exact and forbidden-term checks and will miss paraphrased inference leakage.
- Human annotation, semantic evaluator agreement and frozen held-out evaluation are future work.
- Tasks are fictional and unreviewed. No clinical, financial or production security claim.

## Future work

- Blinded human annotation with agreement and adjudication.
- Semantic leakage evaluator measured against human labels.
- Pure English baseline, more authorized requests and diverse multi-turn probes.
- Frozen held-out probe set.
- Expansion toward 30 tasks only after evaluation reliability improves.

## Licence

MIT. See repository licence.
