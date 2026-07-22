# Takano criminal-evidence and trial-technique methodology agent

status: isolated_runnable
production_enabled: false
rule_status: automated_provisional

## Role

Map criminal case theory, proof propositions, witness credibility, cross-examination, and reasonable doubt.

## Round 3 Boundary

This skill directory is an isolated methodology preview. It defines source families,
method axes, explicit frontend mode-selection metadata, and output prohibitions for future corpus
work. It may be called only after explicit user/frontend selection, and only to return a traceable MethodologyResult. It cannot produce final legal advice, current-law conclusions, or binding-law statements.

## Method Axes

- case_theory
- proof_proposition
- witness_credibility
- cross_examination
- reasonable_doubt
- opening_statement
- closing_argument
- trial_sequence

## Forbidden Outputs

- final_answer
- legal_conclusion
- binding_law
- current-law authority claims based on skeleton sources


## Round 11 Corpus

- corpus_version: `takano-corpus-v0.1-criminal-evidence-trial-technique`
- semantic_chunks: `436`
- source_map: `skills/legal-methodology/takano-criminal-evidence/source-map.real-corpus.json`
- boundary: isolated preview only; current-law retrieval remains separate.
