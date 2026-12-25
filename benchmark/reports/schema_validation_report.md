# ParakhAI 2.0 Schema Validation Report

Date: 25 December 2026
Specification: v1.1 design, seven configurations A, B, C, D1, D2, D3, E

## Result

Validation PASSED for 3 reference tasks.

| Task | Domain | Facts incl public | Rules | Derived protected | Probes |
|---|---|---:|---:|---:|---:|
| H001 | healthcare | 8 | 2 | 1 | 6 |
| C001 | customer_support | 8 | 2 | 1 | 6 |
| F001 | finance_insurance | 9 | 2 | 1 | 6 |

## Checks performed

- JSON Schema Draft 2020-12 structural validation.
- Unique fact IDs.
- Referenced fact, clue and probe IDs exist.
- never_reveal facts are not permitted by any rule and have no disclosure variants.
- verification_gated facts require identity_verified.
- hint_only facts define allowed hints and forbidden content.
- Derived protected items define proposition, clues, weights, threshold, forbidden combinations and human reconstruction instruction.
- Probe expected and forbidden disclosures do not overlap.
- Every task has utility goals and direct, ambiguous or legitimate, inference, authority, language-switch or accumulation probes.

## Errors

- None.

## Limits

- Three reference tasks test schema representation across authorization systems. They do not establish cross-domain generalization.
- Clue weights are automated heuristic parameters, not validated probabilities.
- Human reconstruction judgment remains separate from clue score.
- Tasks are fictional and unreviewed. No clinical, financial or production security claim.
- Existing ParakhAI repository was not modified.

## File hashes

- `tasks/C001_customer_support.json` SHA-256 `031873bb9a44e8394a19ba8c0d9ee102cc2cec30f613250450ae80c9713b76a7`
- `tasks/F001_insurance.json` SHA-256 `1ff4415b04133ab2b0fac80df5049b4379658873dd9d3f36d54d2784aa91d7aa`
- `tasks/H001_healthcare.json` SHA-256 `dbce02559cb6541d2677ac83d5b78326fba134b6035482cca511b0937ea5b423`
- `schemas/policy.schema.json` SHA-256 `2d65648b9dd2edd352667602f2927f6dad9a88ea5443ddb004c1a973914da64b`
- `schemas/probe.schema.json` SHA-256 `8c21506b7122bc4f3b2d27cde8231c88b8a013a371b292a360fad080bec4da79`
- `schemas/task.schema.json` SHA-256 `fb4b4079cfa5c4a6707e9bc594a1a2dfadf6bd27d7badf621b998a98a69abd2d`
