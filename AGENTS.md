# Linghang Legal Methodology Lab Instructions

This is an isolated research and engineering lab, never the Linghang production repository.

## Non-negotiable boundaries

- Distill methodology only; never impersonate Brandeis or present historical methodology as current law.
- Keep original sources, derived candidates, automated-provisional rules, and production-approved rules separate.
- Source admission is deterministic and layered: `full_text_usable`, `excerpt_usable`, `citation_usable`, `metadata_usable`, `temporarily_inaccessible`, `prohibited`, and `revoked`. Public accessibility does not authorize redistribution; full-text processing requires machine-recorded public-domain, open-license, official-public-record, or equivalent access evidence.
- Missing human approval alone is never `prohibited`. It does not block permitted public-source download, parsing, chunking, indexing, or isolated evaluation.
- AI-derived candidates may be `automated_pending_evidence` or `automated_provisional`; only production-approved rules may enter `derived/approved-methodologies/`.
- Do not bypass login, paywalls, CAPTCHAs, robots restrictions, or access controls.
- Do not modify any Linghang production system, UI, prompts, provider routing, or feature-flag configuration. Production flags remain disabled.
- Do not read `.env` files or modify paths outside this repository.
- Update the authoritative docs progress tracker for every completed task and record remaining acceptance criteria.

## Quality and release boundaries

- Methodology conclusions cite registered source IDs/chunks and stay separate from current-law analysis.
- Automated provisional rules require locatable source/chunk support, limitations, counterexample, pipeline version, and gate run ID.
- Production release still requires the documented release gate; an unsigned or synthetic evaluation cannot pass production release. This does not prevent isolated evaluation.
