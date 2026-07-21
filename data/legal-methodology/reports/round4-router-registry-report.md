# Round 4 Methodology Router Registry Report

Generated: 2026-07-21T20:15:00+00:00

Round 4 replaces automatic invocation-style routing with explicit user or frontend mode selection.
The registry is the shared contract for frontend mode cards and backend routing guards.

## Router Policy

- The router must not auto-invoke a methodology agent from inferred intent.
- The frontend may show method modes and their explanations.
- The user or frontend selection is required before any methodology agent run.
- Current-law retrieval and base legal analysis must happen before methodology execution.
- The Linghang main chain remains the only final-answer composer.

## Agent Availability

| Expert | Frontend availability | Lifecycle | Retrieval | Route action |
|---|---|---|---|---|
| brandeis | isolated_preview_only | isolated_runnable | true | execute_isolated_only_after_explicit_selection |
| zhang_sizhi | visible_disabled_until_corpus_ready | corpus_skeleton | false | show_mode_explanation_and_block_execution |
| takano | visible_disabled_until_corpus_ready | corpus_skeleton | false | show_mode_explanation_and_block_execution |
| marshall | visible_disabled_until_corpus_ready | corpus_skeleton | false | show_mode_explanation_and_block_execution |
| born | visible_disabled_until_corpus_ready | corpus_skeleton | false | show_mode_explanation_and_block_execution |
| lipton | visible_disabled_until_corpus_ready | corpus_skeleton | false | show_mode_explanation_and_block_execution |

## Important Boundary

The five non-Brandeis modes have not downloaded or ingested large text corpora. They are visible only as disabled explanatory modes until rights review, ingestion, semantic chunking, indexing, and isolated evaluation pass.
