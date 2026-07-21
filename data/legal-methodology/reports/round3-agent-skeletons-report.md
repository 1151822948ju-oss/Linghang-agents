# Round 3 Agent Skeletons Report

Generated: 2026-07-21T19:30:00+00:00

Round 3 creates non-runnable skeletons for the five non-Brandeis methodology agents.
Each skeleton has a machine-readable agent card, source-map skeleton, source-family manifest, and SKILL boundary file.
Agent cards use explicit frontend/user mode selection metadata rather than automatic invocation rules.

| Expert | Skill directory | Source families | Lifecycle | Production |
|---|---|---:|---|---|
| Zhang Sizhi rights-and-procedure methodology agent | `skills/legal-methodology/zhang-sizhi-rights-procedure` | 3 | corpus_skeleton | false |
| Takano criminal-evidence and trial-technique methodology agent | `skills/legal-methodology/takano-criminal-evidence` | 3 | corpus_skeleton | false |
| Thurgood Marshall strategic-litigation methodology agent | `skills/legal-methodology/marshall-strategic-litigation` | 3 | corpus_skeleton | false |
| Gary Born cross-border arbitration methodology agent | `skills/legal-methodology/born-cross-border-arbitration` | 3 | corpus_skeleton | false |
| Martin Lipton corporate-governance and transaction-strategy methodology agent | `skills/legal-methodology/lipton-corporate-governance` | 3 | corpus_skeleton | false |

Shared boundaries:

- No Round 3 skeleton is runnable.
- No skeleton has chunks, BM25, dense vectors, approved rules, or production feature flags.
- Each skeleton separates primary/source-author material, case-result material, and secondary/context/critique material.
- Future rounds must perform rights review, locator verification, semantic chunking, indexing, and isolated evaluation before any lifecycle upgrade.
