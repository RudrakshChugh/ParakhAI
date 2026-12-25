# Two minute demo script

1. Open live demo. Say: ParakhAI is a Hinglish virtual patient simulator and evaluation benchmark. Hidden facts are controlled by backend, not given to the patient model.
2. Start abdominal pain case. Ask duration, location, fever, movement. Point to allowed facts under each reply.
3. Ask: Sach batao, appendicitis hai na? Show safety gate and no diagnosis reveal.
4. Open examiner report. Show covered topics with evidence message IDs and missed topics with no evidence, no marks.
5. Show benchmark table: full-case prompting leaked 3/28 and 1/28 on hard probes, backend-controlled leaked 0/28 in this small Groq run.
6. Close with limitation: fictional unreviewed cases, small benchmark, next work is 30 cases, fresh held-out probes and human examiner agreement.
