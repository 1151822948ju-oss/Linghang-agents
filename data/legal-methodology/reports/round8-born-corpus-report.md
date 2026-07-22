# Round 8 Born Official Arbitration Corpus Report

Generated: 2026-07-22T21:00:00+00:00

## Scope

Round 8 promotes Born to an isolated preview only from the three Round 7 downloaded UNCITRAL official-public PDFs. The corpus is an official arbitration-source layer, not a mirror of Gary Born's copyrighted treatises or firm materials.

## Material Support

Each remaining candidate now has at least six Round 8 support sources in `*.sources.round8.jsonl`; only the three Born UNCITRAL PDFs are normalized, chunked, indexed, and runnable.

## Text Understanding Before Chunking

The builder extracts each PDF, normalizes the official text, maps paragraphs to arbitration-method axes, writes axis headings, and only then invokes the shared semantic chunker.

| Measure | Count |
|---|---:|
| Round 7 Born PDFs used | 3 |
| Normalized Born texts | 3 |
| Semantic Born chunks | 381 |
| Min chunk tokens | 25 |
| Max chunk tokens | 327 |

## Required Structure Axes

- arbitration agreement
- tribunal constitution
- procedure
- evidence / hearings
- interim measures
- award
- recognition / enforcement
- procedural discretion

## Source Inventory

| Source | Title | Chunks |
|---|---|---:|
| born-round7-001 | UNCITRAL Arbitration Rules 2013 | 135 |
| born-round7-002 | UNCITRAL Model Law on International Commercial Arbitration | 111 |
| born-round7-003 | UNCITRAL Notes on Organizing Arbitral Proceedings | 135 |

## Chunk Types

| Chunk type | Count |
|---|---:|
| semantic_merged_short_unit | 1 |
| semantic_paragraph_group | 380 |

## Top Section Headings

| Section | Chunks |
|---|---:|
| Tribunal Constitution | 79 |
| Procedure | 65 |
| Evidence / Hearings | 40 |
| Award | 28 |
| Arbitration Agreement | 24 |
| Procedure / Tribunal Constitution | 22 |
| Procedural Discretion | 20 |
| Recognition / Enforcement | 16 |
| Procedure / Procedural Discretion | 10 |
| Procedure / Evidence / Hearings | 7 |
| Evidence / Hearings / Tribunal Constitution | 6 |
| Interim Measures | 6 |

## Evaluation

- Recall@5: `1.0`
- MRR@10: `1.0`
- Citation traceability rate: `1.0`
- Production integration remains disabled.
