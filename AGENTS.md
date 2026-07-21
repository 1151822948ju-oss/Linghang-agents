# Linghang Legal Methodology Lab Instructions

This repository is an isolated research and engineering lab, not the Linghang
production repository.

## Non-negotiable boundaries

- Distill methodology only; never impersonate Brandeis or present historical
  methodology as current law.
- Keep original sources, derived candidates, and human-approved rules separate.
- Every AI-derived candidate must use `human_review_pending` until an authorized
  human reviewer approves it. Never write an AI-derived candidate into
  `derived/approved-methodologies/`.
- Do not download, scrape, or otherwise collect source text unless the source is
  registered, rights-reviewed as approved, and explicitly allowed for download.
- Do not modify any Linghang production system, UI, prompts, provider routing,
  or feature-flag configuration. Production flags remain disabled by default.
- Do not read `.env` files or modify paths outside this repository.
- Update `11_TASK_PROGRESS_TRACKER.md` for every completed task and state all
  remaining acceptance criteria and human-review decisions.

## Quality requirements

- Methodology conclusions must cite registered source IDs/chunks and must remain
  distinct from jurisdiction-specific current-law analysis.
- A candidate needs at least three independent approved-source supports and a
  recorded counterexample before human review can consider it.
- Offline evaluation is a release gate: trigger accuracy >= 90%, issue coverage
  >= 85%, citation accuracy >= 95%, fabricated sources = 0, and veto errors = 0.
- An unsigned or synthetic evaluation run cannot pass the release gate.

## Delivery boundary

Until a separately authorized production task exists, deliver integration
proposals, API contracts, migration plans, rollback plans, and offline evidence
only. Do not integrate them.
