# RAG Pipeline and Runtime Integration

版本：v1.0  
文档性质：数据管线、检索和领航运行时接入规范

---

## 1. 总体流程

```text
Manifest
→ Rights Review
→ Fetch
→ Integrity Check
→ Parse
→ Normalize
→ Deduplicate
→ Chunk
→ Enrich Metadata
→ Embed
→ Keyword Index
→ Vector Index
→ Hybrid Retrieve
→ Rerank
→ Evidence Context
→ Methodology Skill
→ Evaluation
```

---

## 2. Fetch：下载

下载器只处理：

```yaml
review_status: approved
download_allowed: true
```

必须支持域名白名单、请求数量限制、断点续传、文件类型检查、超时和失败日志、内容哈希、重复识别和不覆盖原文件。不得默认开启无限互联网访问。

---

## 3. Parse：解析

支持HTML正文、文本型PDF、DOCX/TXT和官方字幕或转录文本。

OCR仅在没有文本层时使用，并记录：

```yaml
ocr_used: true
ocr_engine:
ocr_confidence:
```

低置信度OCR不得直接进入方法规则。

---

## 4. Normalize：标准化

处理导航、广告、页眉页脚、重复空行、断词、OCR乱码、编码和标题层级。

必须保留页码、段落、章节、原始文本映射和原文语言。

---

## 5. Deduplicate：去重

### 文件级

使用 `sha256`。

### 内容级

使用规范化文本哈希、相似度，以及标题、作者和日期组合。转载不能被误认为独立支持来源。

---

## 6. Chunk：切片

法律和方法材料不能只按固定字数硬切。优先按章节、论点、事实、证据、反方、结论、问答和判决理由。

建议同时保留：

- 小Chunk：精确引用；
- 中Chunk：完整论证；
- 父级Section：上下文。

---

## 7. Embedding

Embedding把文字含义转换为向量。必须记录模型、版本、维度、生成时间和输入哈希。更换模型后必须重新建索引并回归测试。

---

## 8. 为什么采用混合检索

向量检索擅长语义相近；关键词检索擅长案号、法条编号和固定术语。

推荐：

```text
Vector Search
+
BM25 / Full-text Search
+
Metadata Filter
+
Reranker
```

---

## 9. Metadata Filter

检索前先限制 expert_id、source_type、language、jurisdiction、date、primary_or_secondary、rights_status 和 review_status，避免错误方法源或未批准资料进入结果。

---

## 10. Rerank

排序考虑：与当前问题的相关性、来源等级、是否原始来源、是否支持具体规则、能否定位原文、是否过时、是否重复转载。

---

## 11. Evidence Context

```yaml
evidence_id:
source_id:
chunk_id:
expert_id:
title:
source_type:
primary_or_secondary:
text:
page:
url:
rights_status:
evidence_status:
relevance_score:
methodology_rule_ids:
```

---

## 12. 方法RAG与现行法律RAG分离

至少建立两个检索空间：

```text
methodology_index
current_law_index
```

方法资料回答“应该如何审视”，现行法律资料回答“现在的规则是什么”。二者不得混成一个来源池。

---

## 13. 运行时接口建议

```ts
type MethodologyRequest = {
  matterId: string;
  expertIds: string[];
  jurisdiction: string[];
  userGoal: string;
  knownFacts: FactItem[];
  baseAnalysis: BaseLegalAnalysis;
};

type MethodologyResult = {
  expertId: string;
  status:
    | "complete"
    | "partial"
    | "not_applicable"
    | "insufficient_facts"
    | "insufficient_sources";
  findings: MethodologyFinding[];
  evidenceGaps: EvidenceGap[];
  retrievalEvidence: EvidenceRef[];
  conflictsWithBase: ConflictItem[];
  recommendedNextSteps: ActionItem[];
};
```

---

## 14. 路由

Methodology Router根据任务类型、法域、用户目标、争议阶段、用户选择和输入完整度决定是否调用。用户主动选择不意味着强制运行；不适用时应解释原因。

---

## 15. Feature Flag

```text
LEGAL_METHODOLOGY_ENABLED=false
LEGAL_METHODOLOGY_BRANDEIS_ENABLED=false
```

离线阶段全部关闭。

---

## 16. 不得修改的现有系统

首轮不得修改现有UI、Legacy Prompt、Provider优先级、最终答案，不得自动启用方法源或把候选方法写入生产数据库。

---

## 17. 技术选择原则

首轮不必决定最终云向量数据库。先采用可替换接口：

```ts
interface MethodologyVectorStore {
  upsert(chunks: EmbeddedChunk[]): Promise<void>;
  search(query: SearchQuery): Promise<SearchResult[]>;
  deleteBySource(sourceId: string): Promise<void>;
  healthCheck(): Promise<HealthStatus>;
}
```

先用轻量本地方案验证闭环，再决定生产数据库。

---

## 18. 离线交付

必须输出来源清单、下载日志、解析报告、Chunk统计、索引版本、检索测试、方法规则、评估报告、失败案例、接入接口建议，以及未修改生产系统的证明。
