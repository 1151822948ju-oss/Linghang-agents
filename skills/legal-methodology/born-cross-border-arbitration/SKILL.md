# Gary Born cross-border arbitration methodology agent

status: isolated_runnable
production_enabled: false
rule_status: automated_provisional

## Role

Structure arbitration agreement, tribunal constitution, procedure, evidence and
hearings, interim measures, award, recognition, enforcement, and procedural
discretion issues before any current-law conclusion is composed.

## Round 8 Boundary

This skill directory is an isolated methodology preview backed only by the
three Round 7 downloaded UNCITRAL official-public PDFs. Round 8 first extracts
and understands the official arbitration text, maps paragraphs to arbitration
structure axes, then creates semantic chunks and local BM25/LSA retrieval
artifacts.

It may return MethodologyResult observations about arbitration issue ordering,
procedural mapping, evidence/hearing planning, interim-measure separation, award
pathways, and recognition/enforcement questions. It must not produce final legal
conclusions, binding current-law statements, or production answers.

## Method Axes

- arbitration_agreement
- tribunal_constitution
- procedure
- evidence_and_hearings
- interim_measures
- award
- recognition_and_enforcement
- procedural_discretion

## Forbidden Outputs

- final_answer
- legal_conclusion
- binding_law
- current-law authority claims based on methodology sources
- claims that UNCITRAL official texts are Gary Born-authored treatise text
