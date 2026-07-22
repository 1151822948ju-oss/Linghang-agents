# Round 15 methodology retrieval optimization report

**Generated:** 2026-07-23T02:30:00+00:00
**Scope:** isolated preview RAG retrieval optimization only; production integration remains disabled.

## What changed

- Hybrid BM25 now indexes `text`, `title`, `section_title`, `structure_axis`, `source_family`, and `retrieval_terms`.
- Chinese/Japanese lexical terms now include CJK characters and overlapping bigrams instead of English tokens only.
- Brandeis raw section titles are preserved as `raw_structure_axis`, while `structure_axis` is normalized to a controlled methodology vocabulary.
- Each corpus has query-level retrieval cases that check method-axis and source-family hits.

## Corpus summary

| Corpus | Chunks | Axes | Dense vocab | Eval cases | Axis hit@5 | Family hit@5 | Nonzero lexical@5 |
|---|---:|---:|---:|---:|---:|---:|---:|
| brandeis | 904 | 8 | 7428 | 2 | 1.0 | 1.0 | 1.0 |
| marshall | 64 | 11 | 1140 | 2 | 1.0 | 1.0 | 1.0 |
| born | 381 | 48 | 1697 | 2 | 1.0 | 1.0 | 1.0 |
| born_icsid_bridge | 336 | 6 | 1458 | 1 | 1.0 | 1.0 | 1.0 |
| lipton | 675 | 8 | 6051 | 2 | 1.0 | 1.0 | 1.0 |
| takano | 705 | 6 | 7337 | 2 | 1.0 | 1.0 | 1.0 |
| zhang_sizhi | 240 | 8 | 7224 | 2 | 1.0 | 1.0 | 1.0 |

## Actual chunk examples

### brandeis

- Query: `The user gives a legal claim based on economic harm data; identify empirical premise and affected groups`
- Top chunk: `brandeis-023-s3-c1`
- Axis / family: `empirical_social_facts` / `curated_method_note`
- Excerpt: social science evidence; education harm; methodological analogy. The source is useful for Problem Framing because it helps identify the institutional setting and the affected public. It is useful for Issue Spotting because it points to facts that a purely doct

### takano

- Query: `証人 反対尋問 testimony credibility cross examination`
- Top chunk: `takano-round11-001-s1-c3p1`
- Axis / family: `witness credibility` / `official_procedure_context`
- Excerpt: 106 of 1958） Last Version： Act No.

### zhang_sizhi

- Query: `辩护权 会见 阅卷 证据 材料 程序异议`
- Top chunk: `zhang-sizhi-round12-002-s1-c11`
- Axis / family: `record preservation` / `official_lawyer_rights_context`
- Excerpt: 第十四条 辩护律师自人民检察院对案件审查起诉之日起，可以查阅、摘抄、复制本案的案卷材料，人民检察院检察委员会的讨论记录、人民法院合议庭、审判委员会的讨论记录以及其他依法不能公开的材料除外。人民检察院、人民法院应当为辩护律师查阅、摘抄、复制案卷材料提供便利，有条件的地方可以推行电子化阅卷，允许刻录、下载材料。侦查机关应当在案件移送审查起诉后三日以内，人民检察院应当在提起公诉后三日以内，将案件移送情况告知辩护律师。案件提起公诉后，人民检察院对案卷所附证据材料有调整或者补充的，应当及时告知辩护律师。辩护律师对调整或者补充

