# Initial Architecture Review — P2

## Scope and result

Read the baseline Markdown specifications in the repository before adding the lab skeleton. The proposed implementation is deliberately dependency-free Node.js: JSONL manifest validation, a local review register, an empty controlled queue, and a fetcher. No production runtime, vector database, UI, provider registry, or external directory is used.

## Boundaries confirmed

- The project distills auditable methodology rather than impersonating Brandeis or determining current law.
- Original, normalized, derived, and approved layers remain separate under `data/legal-methodology/`.
- Rights approval is human-controlled; an `unknown` source cannot be queued, fetched, parsed, or indexed.
- Network fetching is off unless the generated queue has an eligible item.

## Documentation findings and minimal resolutions

1. The baseline schema example makes a source approved, while governance prohibits automatic approval. The executable schema and P4 records treat the example as illustrative and enforce an approval gate.
2. The baseline rights-status list does not include `research_internal_fulltext`, but the current task explicitly requires it. The executable schema supports it as an explicitly authorized internal-fulltext status; the queue still requires recorded reviewer identity and time.
3. The handoff guide names a `docs/legal-methodology/` layout while this isolated repository keeps baseline documents at its root. The lab data layout follows the documented `data/legal-methodology/` path and root `AGENTS.md` points to the actual tracker.

## Remaining review items

Human reviewers must verify every candidate's terms, processing basis, scope, retention period, and robots/rate limits. The P6 fetcher implementation has no approved work and therefore must make no requests until that review is complete.
