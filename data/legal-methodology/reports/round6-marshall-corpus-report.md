# Round 6 Marshall Corpus Report

Generated: 2026-07-21T22:10:00+00:00

## Scope

Round 6 promotes Marshall from a source skeleton to an isolated preview corpus. The corpus is built only from the five Round 5 public-domain U.S. Reports PDFs downloaded from the Library of Congress.

## Text Understanding Before Chunking

The builder extracts each PDF, crops adjacent reporter material when detected, identifies court-opinion structure, writes normalized text with semantic headings, and only then invokes the shared semantic chunker.

| Measure | Count |
|---|---:|
| Downloaded PDFs used | 5 |
| Normalized texts | 5 |
| Semantic chunks | 64 |
| Min chunk tokens | 25 |
| Max chunk tokens | 429 |

## Source Inventory

| Source | Title | Chunks |
|---|---|---:|
| marshall-round5-001 | Missouri ex rel. Gaines v. Canada, 305 U.S. 337 | 21 |
| marshall-round5-002 | Sipuel v. Board of Regents, 332 U.S. 631 | 3 |
| marshall-round5-003 | Sweatt v. Painter, 339 U.S. 629 | 10 |
| marshall-round5-004 | McLaurin v. Oklahoma State Regents, 339 U.S. 637 | 10 |
| marshall-round5-005 | Brown v. Board of Education, 347 U.S. 483 | 20 |

## Chunk Types

| Chunk type | Count |
|---|---:|
| semantic_merged_short_unit | 13 |
| semantic_paragraph_group | 51 |

## Evaluation

- Recall@5: `1.0`
- MRR@10: `1.0`
- Citation traceability rate: `1.0`
- Production integration remains disabled.
