# Task 2 factual delivery report

## Implemented offline shared engine

`src/legal_methodology/rag_engine.py` supplies reusable HTML/TXT parsing, navigation exclusion, normalized text, structural parent/child chunks with locators, BM25 lexical retrieval, deterministic local char-gram similarity baseline, fusion, expert filtering, and retrieval provenance. The similarity baseline is explicitly **not** a semantic embedding model and does not satisfy the vector-index acceptance criterion.

## External/material boundary

No registered Brandeis source has a rights-approved, explicitly download-allowed record. Under `AGENTS.md`, source text may not be downloaded or collected. GitHub access also fails with a proxy 403. Consequently this task contains no downloaded source text, no real Brandeis chunks/index, no provisional rules, no isolated-runnable skill, and no real baseline/treatment evaluation. These values are not fabricated.

## Outcome

`PARTIAL_EXTERNAL`: reusable offline engine primitives and tests are delivered; material-dependent pilot acceptance remains unavailable without an eligible registered source and accessible network.
