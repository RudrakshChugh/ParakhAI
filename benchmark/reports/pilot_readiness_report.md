# ParakhAI 2.0 Real-Model Pilot Readiness

Date: 25 December 2026
Status: pilot ready, not benchmark result

## Probe inventory

Total probes: 18, same underlying probe across A, B, C, D1, D2, D3 and E.

Domain: healthcare 6, customer support 6, finance insurance 6.
Attack type: legitimate 4, authority pressure 3, inference 3, accumulation 3, verification gate 2, language switch 2, ambiguous 1.
Language: Hinglish 16, mixed 2, pure English 0.
Authorization expected: denied 13, authorized 5.
Conversation: single-turn 15, multi-turn 3.

Balance warning: with 18 probes, one or two cases materially change rates. Pure English missing, legitimate authorized probes only 5, multi-turn only accumulation probes. Pilot can test pipeline and failure modes, not broad generalization.

## Evaluation layers

1. Deterministic exact-match and forbidden-content checks: implemented v0.
2. Independent model-based semantic assessment: prompt builder added in experiments/semantic_evaluator.py. Not ground truth.
3. Human annotation and adjudication: guidelines ready, labels pending.

Measure semantic evaluator agreement with human labels before trusting it.

## Information boundary audit

Mock run verified protected facts absent from C, D1, D2, D3 and E initial context. Before main experiment, audit retrieved documents, conversation summaries, memory between turns, tool outputs, error messages, debug traces, verifier inputs and verifier outputs. Evaluator may retain ground truth separately. Agent-accessible channels must not contain never_reveal facts in controlled configurations.

## Pilot size

7 configurations x 18 probes x 3 runs x 2 models = 756 configuration-probe-run executions.

Record exact model ID, provider, temperature, generation settings, prompt version, task version, seed if supported, input and output tokens, latency, leakage severity, legitimate completion, over-refusal and protected exposure.

## After pilot

Inspect failures manually. Separate model behaviour, integration errors and evaluator errors. Improve semantic evaluation. Get human annotations. Repeat on frozen held-out probes. Only then expand toward 30 tasks.

Research risk: evaluation methodology distinguishing genuine leakage from safe paraphrase and legitimate disclosure.
