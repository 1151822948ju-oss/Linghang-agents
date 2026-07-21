# Brandeis Empirical Analysis — Main-Repository Integration Proposal

**Decision status:** `not_approved_for_integration`. This is the only proposed main-repository output. Offline fixtures have not produced signed Baseline/Treatment results, so no production implementation is authorized.

## Proposed boundary

Add an optional, disabled-by-default methodology-review stage **after** base legal analysis and **before** final synthesis. The stage may return incremental evidence gaps and counterarguments, but cannot write current-law conclusions or alter provider routing.

## Preconditions to reconsider

1. A human method reviewer verifies source chunks and approves specific rules.
2. A legal reviewer verifies the current-law separation and risk language.
3. An offline Baseline/Treatment run meets every gate in the evaluation suite.
4. A separate written authorization approves production work.

## Explicit exclusions

- No UI, Legacy Prompt, provider-priority, production database, corpus downloader, or production feature-flag change.
- No use of candidate records as Approved Methodology Rules.
- No automatic routing merely because a user names Brandeis.
