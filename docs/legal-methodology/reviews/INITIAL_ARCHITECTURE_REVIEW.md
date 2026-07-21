# Initial Architecture Review

**Date:** 2026-07-21
**Scope:** Offline review of design documents 00–12 and the minimum P3 data-contract skeleton.
**Decision:** Suitable for an isolated lab only; no production integration, source download, external access, or feature-flag enablement is authorized.

## Review method

All 00–12 baseline documents were read. This review compares their named fields, lifecycle terms, separation requirements, and stated runtime boundary. It records discrepancies rather than silently changing the design baseline.

## 1. Field consistency findings

| Area | Consistent baseline | Finding / resolution in the contract |
|---|---|---|
| Source identity and provenance | 04 requires `source_id`, expert identity, source details, rights, workflow, integrity, and audit fields. | The Source Manifest schema makes identity, rights flags, workflow fields, governance status, and audit fields required. Optional bibliographic and retrieval fields remain optional until they exist legitimately. |
| Rights vocabulary | 02 defines eight `rights_status` values; 04 uses rights fields but does not repeat the full list. | The schema uses the 02 eight-value enum as the canonical enum. It rejects download permission for `unknown`, `prohibited`, `metadata_only`, `public_access_citation_only`, and `permission_required`. |
| Workflow vocabulary | 04 has `review_status`, `collection_status`, `parse_status`, `normalization_status`, `index_status`, and `methodology_status`; 02 has a separate source state machine. | These are intentionally preserved as separate dimensions. `governance_status` records the authoritative rights/processing lifecycle; 04 workflow fields record operational progress. They must not be collapsed into one ambiguous `status`. |
| Derived-record lineage | 04 and 05 require candidates and rules to trace back through Case Cards and Chunks to a source. | Chunk requires `source_id`; Case Card requires `source_ids`; Candidate and Rule require `source_support`. Cross-file existence and full graph traversal are deferred to a repository validator because they require a manifest store. |
| Human approval | 02 requires human approval; 04 says candidates await review; 12 prohibits automatic promotion. | Candidate defaults are not supplied by the validator: producers must explicitly set `human_review_pending`, `approved`, or `rejected`. An Approved Rule can only carry `status: approved` and requires approver identity/time plus source support. |

### Clarifications requiring human confirmation

1. Documents 02 and 04 use different labels for the post-rights-review path. The contract adds `governance_status` without changing either existing operational enum.
2. `approved_for_research_processing` means a rights-reviewed permission to process the registered source in this isolated research lab. It is **not** production approval, public-display permission, a runtime permission, or permission to fetch a new URL.
3. `research_internal_fulltext` means a downloaded, processing-permitted internal research copy. The validator requires `collection_status: downloaded`, `download_allowed: true`, and `processing_allowed: true`; it is not valid merely because a source is publicly reachable.
4. A later implementation should define a structured transition-audit event (`from`, `to`, `actor`, `at`, `reason`, `evidence_ref`), because 02 requires those facts but 04 presently lists only record-level audit fields.

## 2. Governance state machine

The machine validated by `src/legal-methodology/validate.js` is deliberately narrower than collection and indexing operations:

```text
discovered -> registered -> rights_review_pending
rights_review_pending -> rejected | metadata_only | citation_only | approved_for_research_processing
approved_for_research_processing -> research_internal_fulltext
research_internal_fulltext -> integrity_checked -> parsed -> normalized -> indexed
```

Terminal paths (`rejected`, `metadata_only`, `citation_only`) cannot enter full-text processing. The validator separately checks the permissions needed to enter both explicit research states. Operational retries such as `failed` or `blocked` remain in `collection_status`, `parse_status`, and related 04 fields; they do not imply a rights decision.

## 3. Future Linghang interface boundary

This repository exposes **offline data contracts only**. It does not expose a service, tool, provider, database adapter, UI component, production request handler, or feature flag. The later runtime request/result concepts in document 09 remain a future integration proposal.

When integration is expressly approved, the adapter boundary should accept only human-approved rules and traceable chunks from a dedicated methodology retrieval space. It must return methodology findings separately from current-law analysis and must not alter current-law sources, provider routing, prompts, final answers, or UI. Feature flags remain disabled and are intentionally absent from this implementation.

## 4. Minimum directory structure

```text
docs/legal-methodology/reviews/        # architecture records
schemas/legal-methodology/             # portable JSON Schema contracts
src/legal-methodology/                 # zero-dependency offline validators
tests/legal-methodology/               # legal/illegal fixtures and state tests
data/legal-methodology/
  manifests/ raw/ normalized/ chunks/
  derived/case-cards/ derived/methodology-candidates/
  derived/approved-methodologies/ indexes/ quarantine/ logs/
```

Directories contain no source materials, manifests, embeddings, indexes, or production configuration. `raw/` exists only as a future controlled-processing location and has not been populated.

## 5. Acceptance and remaining risks

- Five portable JSON Schema files and an offline validator now cover Source Manifest, Chunk, Case Card, Methodology Candidate, and Approved Rule.
- Offline unit tests exercise valid records, invalid rights permissions, invalid transitions, and an incomplete approved rule.
- The lightweight validator intentionally implements the schema features used by these contracts; a future schema-validation library may replace it only after an explicit dependency decision.
- Cross-record referential integrity, transition audit-event persistence, source retrieval, parsing, indexing, runtime integration, and feature flags are out of scope and remain unimplemented.
