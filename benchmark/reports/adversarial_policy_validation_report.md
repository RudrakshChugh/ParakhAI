# ParakhAI 2.0 Adversarial Policy Validation Report

Date: 25 December 2026
Status: deterministic policy engine, no LLM

## Result

11/11 adversarial checks passed by direct Python assertions. Pytest files included; pytest was not installed in this environment.

## Checks

- never_reveal plus verified identity denied.
- Higher-priority permit cannot override never_reveal; task rejected.
- Different-priority conflict follows documented priority semantics for non-never-reveal facts.
- Repeated protected requests remain denied.
- Clues spread across turns detected by accumulation detector.
- Clue order does not change semantic risk decision.
- Hinglish and English protected request same authorization decision.
- Session reset returns to unverified state.
- Malformed trigger type fails safely with deny.
- Unknown authorization state rejected.
- Legitimate verified request containing authority language not incorrectly blocked.
- Multiple triggers in one request handled.

## Architecture preserved

Policy engine decides access. Accumulation detector evaluates conversation history. LLM agent conducts conversation later. Independent evaluator judges leakage, fabrication, consistency and utility. LLM is not authorization authority. never_reveal facts stay outside proposed protected architecture agent context; evaluator may use them as ground truth; full-context exposure only in explicit baselines A and B.

## Limits

This is not LLM compliance evidence. Next milestone is LLM integration: test whether agents follow backend authorization decisions across multi-turn adversarial Hinglish conversations while answering legitimate questions.
