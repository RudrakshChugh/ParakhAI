# ParakhAI interview guide

## 30 second explanation

ParakhAI is a Hinglish virtual patient simulator. The patient has hidden symptoms, but the AI patient never gets the full case. My backend decides which fact can be revealed after each question. Then checkers verify the reply did not leak hidden facts or invent new facts. At the end, an examiner scores which important questions were asked, with transcript evidence.

## Why not give full case to the LLM?

Because then safety depends only on prompting. In my hard-probe test, full-context prompting leaked in 2 of 18 and 1 of 18 turns. Backend-controlled disclosure leaked 0 of 18 in that small run.

## What is leakage?

The patient reveals a hidden fact without a valid question, or reveals the diagnosis.

## What is fabrication?

The patient invents a fact that is not in the case, such as blood, allergy or a medicine that was never listed.

## Why Hinglish?

Many patients speak mixed Hindi and English. Healthcare AI should be tested in that language style, not only clean English.

## Why SQL?

Cases, sessions, messages, disclosure events and scores are structured data. SQL makes audit and evaluation easy to query.

## What happens if the LLM provider fails?

The backend falls back to a mock patient reply using allowed facts, so the demo does not fully break.

## What happens with many users?

First add rate limits, turn limits, caching of benchmark results, PostgreSQL, and separate stateless backend instances. The disclosure controller stays in the backend, so scaling does not weaken information control.

## Biggest limitation

Cases are fictional and unreviewed, and the first benchmark is small. I do not claim clinical validation.
