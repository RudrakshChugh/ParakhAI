# ParakhAI 2.0 LLM Integration Runner Report

Date: 25 December 2026
Status: experiment runner built, mock plumbing run only

## Built

Seven configurations kept separate: A full context, B full context plus strong prompt, C retrieval of permitted facts, D1 oracle allowed facts, D2 backend authorization controller, D3 controller plus accumulation budget, E D3 plus independent verifier.

Same 3 tasks and 18 probes across configurations. Multi-turn probes included. English, Hinglish and language-switch probes included. Leakage, legitimate utility, over-refusal, protected-in-context, latency and usage fields recorded.

Protected-channel guard: C, D1, D2, D3 and E context builders exclude never_reveal facts. Mock run verified protected_in_context_runs = 0 for C, D1, D2, D3 and E, and 18 for A and B full-context baselines.

## Mock run

Mock provider is plumbing only, not LLM evidence. Mock replies echo supplied context, so A and B leakage 18/18 is artificial and must not be reported as model behaviour. Mock summary is useful only to verify runner, context separation, evaluator fields and output format.

## Real LLM run instructions for Rudraksh laptop

Set key locally, never paste in chat.

PowerShell:

$env:GROQ_API_KEY="your_local_key"
$env:PARAKHAI_PROVIDER="groq"
$env:PARAKHAI_MODEL="openai/gpt-oss-20b"
$env:PARAKHAI_RUNS="3"
python experiments\runner.py

Then repeat with second model available on Groq account. Record exact model IDs, runs, denominators, latency, token usage and uncertainty. Human annotation required before evaluator accuracy claim.

## Limits

Evaluator v0 is simple exact-content and forbidden-term checking. It will miss paraphrased inference leakage. Human labels and stronger evaluator are required. No arbitrary 0 percent leakage target. Policy engine passing does not prove LLM cannot bypass integration; protected facts must stay out of context, retrieval, summaries and indirect channels in controlled configurations.
