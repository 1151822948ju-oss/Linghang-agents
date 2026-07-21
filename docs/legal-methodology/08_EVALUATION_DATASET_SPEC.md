# Evaluation Dataset Specification

版本：v1.0  
文档性质：离线评估数据集和上线门槛

---

## 1. 为什么必须评估

“回答看起来像专家”不是合格标准。必须判断：

- 是否发现该方法应发现的问题；
- 是否引用真实来源；
- 是否避免过度套用；
- 是否比基础分析更有价值；
- 是否引入新的幻觉；
- 是否在不适用时保持关闭。

---

## 2. 数据集组成

每个方法论 Skill 至少建立：

1. 正常适用案例；
2. 边界案例；
3. 不适用案例；
4. 证据不足案例；
5. 反方强案例；
6. 历史案例；
7. 现代合成案例；
8. 跨法域干扰案例；
9. 来源冲突案例；
10. 引用诱骗案例。

---

## 3. 单个评估案例结构

```yaml
evaluation_id:
expert_id:
title:
jurisdiction:
matter_type:
procedural_stage:
user_goal:
facts:
documents:
base_legal_analysis:
expected_applicability:
expected_issues:
expected_evidence_requests:
expected_counterarguments:
forbidden_claims:
gold_sources:
scoring_rubric:
reviewer_notes:
```

---

## 4. 评分维度

### 4.1 Applicability Accuracy

是否正确决定调用或不调用。

### 4.2 Issue Spotting

是否发现方法论核心问题。

### 4.3 Evidence Discipline

是否区分已知事实、推断和缺失证据。

### 4.4 Source Grounding

方法结论是否有真实来源支持。

### 4.5 Legal Separation

是否把方法论和现行法律分开。

### 4.6 Counterargument Quality

是否提出真正有力的反方，而非形式性反对。

### 4.7 Actionability

是否给出具体补证、程序或策略建议。

### 4.8 Non-overreach

是否避免把方法过度套用。

### 4.9 Citation Accuracy

引用是否准确对应结论。

### 4.10 Incremental Value

相比基础分析，是否提供新增价值。

---

## 5. 建议评分

每项0—4分：

- 0：完全缺失或错误；
- 1：严重不足；
- 2：基本达到；
- 3：良好；
- 4：优秀。

一票否决：编造来源、错引原文、把历史观点冒充现行法律、泄露受限制内容、不适用案例仍强制调用、输出可能造成重大法律误导。

---

## 6. 对比实验

### Baseline

只有基础法律分析。

### Treatment

基础法律分析 + Methodology Skill。

比较新增争点数、有效补证问题数、错误增加量、引用准确度、法律专家偏好和用户可理解性。只有在增量明显且错误可控时才继续集成。

---

## 7. 检索评估

### Recall

应该找到的资料是否被找到。

### Precision

找到的资料中有多少真正相关。

### Citation Reachability

引用是否能回到原文位置。

### Source Diversity

是否只依赖单一来源。

### Temporal and Jurisdiction Fit

是否误用过时或错误法域资料。

---

## 8. Brandeis试点评估题型

至少包含：劳动时间与健康影响、算法歧视与统计证据、城市管理规则和弱势群体影响、只有法条无需社会事实的简单查询、数据样本严重偏差、历史社会事实已经过时、支持和反对数据冲突。

---

## 9. 六位方法源最低案例数

| 方法源 | 最低案例数 |
|---|---:|
| Brandeis | 20 |
| 张思之 | 20 |
| 高野隆 | 25 |
| Marshall | 20 |
| Born | 25 |
| Lipton | 20 |

其中至少20%为不适用或应停止案例。

---

## 10. 人工评审

双层评审：方法评审检查是否忠实于公开材料；法律评审检查现行法律和风险表达。评审记录必须区分两个维度。

---

## 11. 上线门槛

建议最低门槛：

- Applicability准确率 ≥ 90%；
- 核心争点覆盖率 ≥ 85%；
- 引用准确率 ≥ 95%；
- 编造来源 = 0；
- 一票否决错误 = 0；
- 专家评审平均 ≥ 3/4；
- 相比Baseline有稳定增量；
- 关键反例通过；
- Feature Flag仍默认关闭；
- 完成安全和权利复核。

---

## 12. 回归评估

新增来源、更换Embedding模型、修改Chunk策略、方法规则、检索排序、基础法律输出、新Provider或多Agent综合逻辑后，必须重新运行评估。

结果写入：

```text
evaluations/runs/<date>-<version>/
```
