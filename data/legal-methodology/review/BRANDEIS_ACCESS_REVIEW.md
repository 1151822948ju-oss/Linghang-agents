# Brandeis Candidate Access Review Register

This is the P5 human-only decision sheet for every P4 candidate. The manifest deliberately preserves metadata and URLs only: all records remain `rights_review_pending`, `rights_status: unknown`, `download_allowed: false`, and `processing_allowed: false`.

## Required decision for every source

For each `source_id` in `../manifests/brandeis.sources.jsonl`, a qualified human reviewer must record in that JSONL record:

1. source-site access terms and the date/version inspected;
2. teaching/research processing basis, including any copyright or licence rationale;
3. permitted scope for access, copying, parsing, indexing, quotation, internal use, and display;
4. a retention period plus deletion/review trigger;
5. robots and rate-limit conclusion; and
6. reviewer identity, review timestamp, supporting URL or evidence, and a reasoned decision.

Do **not** make a source eligible merely because it is publicly reachable. Set `review_status: approved` and `download_allowed: true` only after this review, or use `rights_status: research_internal_fulltext` only after an explicit recorded internal authorization. The queue builder accepts no other status.

## Current coverage

All 22 registered candidates have the seven review fields in `access_review`, populated as explicit `PENDING` placeholders. This is a review-worklist, not a completed rights determination.
