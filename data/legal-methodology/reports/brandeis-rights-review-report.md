# Brandeis Rights Review Report

**Status:** awaiting human review.  
**Automatic rights determinations:** none.

## Required individual review fields

For every `source_id` in `../manifests/brandeis.sources.jsonl`, the reviewer must add one object to `../manifests/brandeis.rights-review.jsonl` containing:

```json
{
  "source_id": "brandeis-001",
  "review_status": "approved | rejected | needs_manual_review",
  "rights_status": "public_domain | research_internal_fulltext | public_access_citation_only | metadata_only | permission_required | prohibited | unknown",
  "allowing_basis": "specific statute, licence, repository terms, written permission, or other verifiable basis",
  "access_scope": "metadata_only | citation_only | internal_teaching_research_fulltext",
  "teaching_research_processing_allowed": false,
  "retention_period": "e.g. review-only; 2027-07-21; or policy reference",
  "reviewed_by": "human reviewer name or role",
  "reviewed_at": "ISO-8601 timestamp",
  "review_evidence_url": "URL to terms, licence, permission, or rights statement",
  "review_note": "item-specific restrictions, attribution, display, deletion, and re-review conditions"
}
```

## Gate rule

A source is eligible for the controlled local pipeline **only** when all conditions are met:

1. Its candidate manifest entry remains present.
2. A human review record sets `review_status` to `approved`.
3. `teaching_research_processing_allowed` is `true`.
4. `access_scope` is `internal_teaching_research_fulltext`.
5. `rights_status` is `public_domain` or `research_internal_fulltext`.

`public_access_citation_only`, `metadata_only`, `permission_required`, `prohibited`, and `unknown` are never fetch-eligible. The pipeline also declines entries with a missing reviewer, basis, retention period, or evidence URL.

## Current disposition

| Disposition | Count |
|---|---:|
| Human-approved | 0 |
| Rejected | 0 |
| Pending / not entered | 24 |
| Fetch-eligible | 0 |

The review register is deliberately a human-owned, blank template; this run did not assign any rights status or authorize access.
