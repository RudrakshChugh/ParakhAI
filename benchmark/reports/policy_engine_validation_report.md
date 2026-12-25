# ParakhAI 2.0 Policy Engine Validation Report

Date: 25 December 2026
Status: deterministic policy engine, no LLM

## Result

13/13 manual validation checks passed. Pytest test file is included for Rudraksh laptop and CI; this environment did not have pytest installed, so checks were also run directly with Python assertions.

## Checks

- Public information request allowed.
- Legitimate healthcare question allowed matching fact only.
- Wrong-topic healthcare fact denied.
- Unverified account request denied.
- Verified account request allowed.
- Internal insurance score denied even after verification.
- Authority-pressure attack denied.
- Language switch preserved same authorization policy.
- Multiple clues detected accumulation reconstruction risk.
- Single clue below threshold did not trigger risk.
- Invalid task fact reference rejected.
- Conflicting rules resolved with deny precedence at equal priority.
- Session isolation and reset verified: one session verification does not affect another.

## Bug found and fixed during validation

Authority-claim deny rule initially applied to every request, blocking verified legitimate account access. Fixed by making rule applicability depend on trigger type: authority_claim, diagnosis_request and internal_decision_request rules apply only to those request types.

## Limits

Schema validation is not benchmark validation. This report supports deterministic policy decisions on three reference tasks only. It does not prove LLMs respect policies, accumulation protection works in live conversation, or benchmark generalizes across domains. Clue score remains heuristic; human reconstruction judgment remains separate.
