# Source Manifest and Data Model

版本：v1.0  
文档性质：来源登记、数据目录和字段标准

---

## 1. 为什么必须有 Manifest

Manifest 是“来源总账”。任何下载、解析、切片和方法抽取，都必须从 Manifest 中已登记的记录开始。它解决：文件从哪里来、是否允许下载、谁审核过、当前处理到哪一步、是否重复、哪些方法规则依赖它，以及删除后会影响什么。

---

## 2. 推荐目录

```text
data/legal-methodology/
├── manifests/
│   ├── experts.json
│   ├── zhang-sizhi.sources.jsonl
│   ├── takano.sources.jsonl
│   ├── brandeis.sources.jsonl
│   ├── marshall.sources.jsonl
│   ├── gary-born.sources.jsonl
│   └── martin-lipton.sources.jsonl
├── raw/
├── normalized/
├── chunks/
├── derived/
│   ├── case-cards/
│   ├── methodology-candidates/
│   └── approved-methodologies/
├── indexes/
├── quarantine/
└── logs/
```

---

## 3. Source Manifest字段

### 3.1 身份字段

```yaml
source_id:
expert_id:
title:
author:
publisher:
source_type:
language:
publication_date:
jurisdiction:
```

### 3.2 来源字段

```yaml
original_url:
canonical_url:
discovered_via:
official_source:
primary_or_secondary:
```

### 3.3 权利字段

```yaml
rights_status:
license_name:
license_url:
download_allowed:
processing_allowed:
commercial_use_allowed:
display_allowed:
rights_review_note:
rights_reviewed_by:
rights_reviewed_at:
```

### 3.4 价值字段

```yaml
methodology_relevance:
priority:
target_skills:
target_questions:
known_limitations:
```

### 3.5 工作流字段

```yaml
review_status:
collection_status:
parse_status:
normalization_status:
index_status:
methodology_status:
```

### 3.6 完整性字段

```yaml
retrieved_at:
http_status:
content_type:
file_size_bytes:
sha256:
parser_version:
normalizer_version:
```

### 3.7 追溯字段

```yaml
created_by:
created_at:
updated_by:
updated_at:
change_reason:
```

---

## 4. 建议枚举

### `source_type`

```text
court_opinion
brief
pleading
defense_statement
oral_argument
arbitration_rule
statute
book
book_chapter
article
speech
lecture
course
interview
letter
memo
archive_record
biography
scholarly_analysis
critique
news
```

### `review_status`

```text
candidate
rights_review_pending
approved
rejected
needs_manual_review
```

### `collection_status`

```text
not_requested
metadata_saved
download_queued
downloaded
failed
blocked
removed
```

### `methodology_status`

```text
not_analyzed
candidate_extracted
human_review_pending
approved
rejected
superseded
```

---

## 5. JSONL示例

```json
{"source_id":"brandeis-brief-001","expert_id":"brandeis","title":"Muller v. Oregon Brief","author":"Louis D. Brandeis et al.","source_type":"brief","language":"en","primary_or_secondary":"primary","rights_status":"public_domain","download_allowed":true,"processing_allowed":true,"display_allowed":true,"methodology_relevance":"core","priority":"P0","target_skills":["empirical_assumption_audit","social_fact_evidence_plan"],"review_status":"approved","collection_status":"not_requested","parse_status":"not_started","index_status":"not_started"}
```

---

## 6. Chunk数据模型

```yaml
chunk_id:
source_id:
expert_id:
text:
language:
page_start:
page_end:
paragraph_start:
paragraph_end:
section_title:
chunk_type:
token_count:
embedding_model:
embedding_version:
content_hash:
```

### `chunk_type`

```text
argument
fact
rule
evidence
strategy
counterargument
outcome
reflection
teaching_instruction
biographical_context
```

---

## 7. Case Card数据模型

```yaml
case_card_id:
expert_id:
source_ids:
case_name:
jurisdiction:
time_period:
client_or_side:
matter_type:
known_facts:
unknown_facts:
legal_issues:
opponent_theory:
expert_strategy:
evidence_used:
argument_sequence:
court_response:
outcome:
later_impact:
methodology_candidates:
limitations:
review_status:
```

---

## 8. Methodology Candidate数据模型

```yaml
candidate_id:
expert_id:
candidate_name:
candidate_description:
source_support:
recurrence_count:
supporting_cases:
contradicting_cases:
applicable_conditions:
non_applicable_conditions:
risk_of_overgeneralization:
generated_by:
generated_at:
human_review_status:
```

---

## 9. Approved Methodology Rule数据模型

```yaml
methodology_rule_id:
expert_id:
version:
name:
purpose:
applicability_notes:
required_inputs:
analysis_steps:
evidence_preferences:
counter_checks:
pre_execution_checks:
output_contract:
source_support:
approved_by:
approved_at:
status:
```

---

## 10. 数据版本

任何以下变化都应提升版本：Chunk切分算法、Embedding模型、方法规则、来源撤回、翻译修订或评估标准。

推荐记录：

```text
source_version
chunk_version
embedding_version
methodology_version
evaluation_version
```

---

## 11. 禁止结构

不得只保存：

```json
{"text":"一段内容"}
```

否则无法判断来源、作者、权利、页码、内容性质和撤回状态。

---

## 12. 最低可追溯要求

```text
最终结论
→ Methodology Rule
→ Methodology Candidate
→ Case Card / Source Chunk
→ Original Source
```
