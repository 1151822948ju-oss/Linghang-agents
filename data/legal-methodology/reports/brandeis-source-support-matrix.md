# Brandeis Candidate Source-Support Matrix

**Status:** `human_review_pending` for every support relationship and candidate. This matrix maps approved-corpus identifiers; it does not attest to a proposition until a human reviewer verifies the cited chunks.

| Candidate | Muller brief (1908) | Bunting brief (1917) | Adams brief (1917) | Counterexample record | Human-review result |
|---|---|---|---|---|---|
| `empirical_premise_register` | candidate case behavior | candidate argument structure | candidate issue framing | `metadata-only-no-rule` | pending |
| `source_quality_and_conflict_check` | candidate evidence organization | candidate case behavior | candidate argument structure | `conflicting-data-no-cherry-picking` | pending |
| `affected_group_impact_map` | candidate issue framing | candidate evidence organization | candidate case behavior | `aggregate-data-masks-subgroups` | pending |

## Traceability and limits

- All three supporting references are distinct primary-source records in `brandeis.approved.sources.jsonl`.
- This repository intentionally retains no downloadable text, quote, page, or chunk claim. A human reviewer must add locatable approved-corpus chunk IDs before approving any rule.
- The `derived/approved-methodologies/` directory is intentionally absent: no candidate is an Approved Methodology Rule.
