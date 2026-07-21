---
name: brandeis-empirical-analysis
description: Offline, human-review-gated audit of empirical premises in a completed legal analysis. It is not a current-law engine and cannot approve methodology rules.
status: automated_pending_evidence
---

# Brandeis Empirical Analysis

Use this skill only to add an evidence-discipline review to a jurisdiction-specific base legal analysis. It distills a candidate methodology from approved-corpus references; it does not imitate Louis D. Brandeis, give legal advice, or determine current law.

## Preconditions

1. Require jurisdiction, procedural stage, user objective, known facts, source inventory, and a base legal analysis.
2. Require locatable current-law sources for every statement of law.
3. Use only approved-corpus source IDs in `source-map.json`; do not fetch source text.
4. Treat every candidate in `methodology.yaml` as `automated_pending_evidence`.

## Workflow

1. Decide whether a material conclusion depends on a real-world premise.
2. If it does, create a premise register: asserted premise, known facts, inference, required evidence, evidence quality, contrary evidence, and confidence.
3. Identify affected groups only when the record supports a defined population; do not infer individual outcomes from aggregates.
4. Separate methodology observations from current-law conclusions and from factual findings.
5. Test at least one plausible competing explanation for each material empirical conclusion.
6. Stop with `not_applicable`, `insufficient_facts`, or `insufficient_sources` when the contract requires it.

## Prohibited output

- Invented quotations, source IDs, source chunks, research findings, or current-law citations.
- A claim that a historical figure would decide a present dispute.
- A definitive causal or group-impact conclusion where evidence is absent, outdated, nonrepresentative, or cross-jurisdictionally mismatched.
- Promotion of any methodology candidate to an Approved Methodology Rule.

## Output

Return only the fields in `methodology.yaml`'s `output_contract`, including the evidence gaps and counterarguments. Say that the output is a supplemental methodology review, not current law or legal advice.
