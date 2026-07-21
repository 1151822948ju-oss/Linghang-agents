# Brandeis Agent Card v0.2 Report

Generated: 2026-07-21

Scope: Round 2 of the six-round legal methodology agent plan.

## Result

Round 2 converts the Brandeis pilot from an isolated runnable RAG experiment into a
schema-governed methodology agent contract. It remains disabled for production
and cannot approve methodology rules.

## Added Contract

`skills/legal-methodology/brandeis-empirical-analysis/agent-card.json` defines:

- agent identity and lifecycle status
- corpus and retrieval stack
- explicit selection policy, mode explanations, and pre-execution checks
- required and optional inputs
- MethodologyResult output contract
- forbidden fields
- boundary with the Linghang main answer chain
- negative boundaries preventing current-law and persona misuse
- evaluation gates required before further integration

## Linghang Chain Position

The Brandeis methodology agent may run only after:

- user intent and fact collection
- jurisdiction routing
- base current-law analysis
- source inventory collection

It may contribute:

- methodology observations
- evidence gaps
- counterarguments
- current-law retrieval requests
- confidence downgrade reasons

It must not modify:

- jurisdiction determination
- binding rule statements
- legal conclusions
- final answers
- production feature flags

## RAG Boundary

The agent uses Brandeis corpus v0.2:

- 30 normalized sources
- 591 semantic chunks
- BM25 manifest
- local LSA dense vector manifest
- source map with source/chunk/locator traceability

The RAG layer supports methodology observations only. Historical Brandeis sources
and curated method notes are not current-law authorities.

## Stop Conditions

The agent must stop or downgrade when:

- there is no material empirical premise
- known facts are insufficient
- locatable methodology support is unavailable
- a current-law proposition needs jurisdiction-specific retrieval first
- jurisdiction or time mismatch makes the methodology observation unsafe

## Verification

Round 2 adds tests for:

- agent card schema and lifecycle status
- explicit selection policy, mode explanations, and pre-execution checks
- Linghang chain boundaries
- forbidden output fields
- production-disabled and automated-provisional status
- methodology/template alignment with corpus v0.2
