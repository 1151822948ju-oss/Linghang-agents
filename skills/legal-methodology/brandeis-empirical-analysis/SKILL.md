---
name: brandeis-empirical-analysis
description: Isolated methodology agent for auditing empirical premises in a completed jurisdiction-specific legal analysis. It is not a current-law engine and cannot approve methodology rules.
status: isolated_runnable
---

# Brandeis Empirical Analysis

Use this skill only when the user or frontend explicitly selects the Brandeis empirical-premise review mode for a jurisdiction-specific base legal analysis. It distills a candidate methodology from the Brandeis corpus v0.2 RAG materials; it does not imitate Louis D. Brandeis, give legal advice, or determine current law.

The machine-readable invocation boundary is `agent-card.json`. The methodology contract is `methodology.yaml`; the auditable execution steps are `reasoning-template.yaml`.

## Preconditions

1. Require jurisdiction, procedural stage, user objective, known facts, source inventory, and a base legal analysis.
2. Require locatable current-law sources for every statement of law.
3. Use only registered corpus source IDs in `source-map.real-corpus.json`; do not fetch source text at runtime.
4. Treat every candidate in `methodology.yaml` as `automated_provisional`.
5. Keep production feature flags disabled unless a separate human-approved production integration task changes them.

## Workflow

1. Route through `router-registry.json` and `agent-card.json`; do not auto-invoke this skill from inferred intent.
2. Retrieve relevant Brandeis methodology chunks from BM25 + local LSA dense vector fusion.
3. Decide whether a material conclusion depends on a real-world premise.
4. If it does, create a premise register: asserted premise, known facts, inference, required evidence, evidence quality, contrary evidence, and confidence.
5. Identify affected groups only when the record supports a defined population; do not infer individual outcomes from aggregates.
6. Separate methodology observations from current-law conclusions and from factual findings.
7. Test at least one plausible competing explanation for each material empirical conclusion.
8. Return `not_applicable`, `insufficient_facts`, `insufficient_sources`, or `partial` when the selected mode cannot be safely executed.

## Prohibited output

- Invented quotations, source IDs, source chunks, research findings, or current-law citations.
- A claim that a historical figure would decide a present dispute.
- A definitive causal or group-impact conclusion where evidence is absent, outdated, nonrepresentative, or cross-jurisdictionally mismatched.
- Promotion of any methodology candidate to an Approved Methodology Rule.
- Any `final_answer`, `legal_conclusion`, or `binding_law` field.

## Output

Return only the fields in `methodology.yaml`'s `output_contract`, including the evidence gaps and counterarguments. Every methodology observation must include source/chunk/locator support. Say that the output is a supplemental methodology review, not current law or legal advice.
