# Annotation and Distillation Guide

版本：v1.0  
文档性质：人工标注与方法蒸馏操作规范

---

## 1. 蒸馏不是摘要

摘要回答“这篇资料说了什么”。方法蒸馏回答：

> 面对什么条件时，这位实践者优先关注什么、按什么顺序判断、使用什么证据、如何检验反方、最终采取什么行动？

因此，不能把书籍摘要直接当作 Skill。

---

## 2. 标注单位

1. Source Note：单个来源说明；
2. Case Card：单个案件或任务的完整结构；
3. Pattern Candidate：多个资料中重复出现的方法候选；
4. Approved Rule：经人工确认的方法规则。

---

## 3. Source Note

```yaml
source_id:
main_question:
speaker_role:
intended_audience:
historical_context:
core_arguments:
evidence_types:
explicit_strategy:
implicit_assumptions:
limits:
important_quotes:
```

必须区分本人明确原则、研究者解释和 AI 推断。

---

## 4. Case Card标注步骤

### 第一步：还原任务

记录委托立场、法域、时代、可用法律、已知事实、对方主张、程序位置和可能目标。

### 第二步：识别约束

例如胜诉可能性低、证据有限、法院接受度低、时间紧迫、跨境执行困难或董事会控制权变化。

### 第三步：记录选择

记录为什么优先提出该观点、哪些观点没有提出、选择什么事实和证据、采用窄主张还是广主张、诉讼或谈判动作顺序。

### 第四步：记录回应

记录对方反驳、法院接受和拒绝的内容、最终结果、后续影响和方法是否成功。

### 第五步：提出候选模式

> 当出现【条件】时，该实践者倾向先【动作A】，再【动作B】，通过【证据类型】检验【关键命题】，并避免【风险】。

---

## 5. Pattern Mining

“Pattern Mining”意为从多个案例中寻找重复模式。

### 5.1 最低重复要求

一条方法候选不能只来自一个著名案例。建议至少3项不同原始来源，或至少2个案件加1项本人解释材料，并检查至少1项反例。

### 5.2 模式类型

```text
problem_framing
issue_spotting
evidence_preference
argument_sequence
adversarial_test
procedural_strategy
remedy_strategy
risk_priority
communication_structure
```

### 5.3 强度等级

```text
weak_signal
repeated_pattern
strong_pattern
core_methodology
```

只有 `strong_pattern` 和 `core_methodology` 可以进入正式 Skill。

---

## 6. 证据支持矩阵

| 来源 | 是否支持 | 支持方式 | 是否有反例 | 备注 |
|---|---|---|---|---|
| 来源A | 是 | 明确表述 | 否 | 核心 |
| 来源B | 是 | 案件行为 | 是 | 受条件限制 |
| 来源C | 部分 | 二手评价 | 否 | 仅辅助 |

---

## 7. 区分方法和时代背景

每条规则必须标注：

```yaml
historical_dependency:
jurisdiction_dependency:
institution_dependency:
current_relevance:
```

不能把历史选择误判为普遍原则。

---

## 8. 反例标注

反例包括：方法源没有采用预期策略、采用后失败、法院拒绝、事实条件不同、方法会造成不当结果、现代法律已不允许。

反例用于确定触发条件、停止条件、不适用范围和风险提示。

---

## 9. AI可以做什么

AI可以提取候选案例卡、聚类相似策略、发现重复问题、生成候选标签、寻找支持和冲突片段、生成初步评估题。

AI不能自动完成权利判断、方法规则最终批准、重要历史事实确认、模糊材料的最终解释和上线决定。

---

## 10. 人工审核清单

- 是否准确表达原文；
- 是否跨来源重复；
- 是否存在反例；
- 是否把律师策略误当法院规则；
- 是否把二手评价误当本人观点；
- 是否过度人格化；
- 是否能被步骤化执行；
- 是否有明确输出；
- 是否可测试；
- 是否会诱导违法或不当行为。

---

## 11. 六位方法源典型抽取方向

- 张思之：权力合法性、程序异议、证据不足、律师伦理。
- 高野隆：控方证明命题、案件理论、证据矛盾、证人可信度、交叉询问。
- Brandeis：隐含现实假设、社会事实、数据质量、受影响群体、法律现实差距。
- Marshall：案件选择、判例路径、法院接受窗口、反向判例、制度执行。
- Born：仲裁协议、法域和程序映射、管辖与实体分离、执行导向。
- Lipton：控制权、董事会程序、谈判杠杆、防御措施、长短期利益冲突。

---

## 12. 输出文件

```text
derived/case-cards/<expert>/*.yaml
derived/methodology-candidates/<expert>/*.yaml
derived/approved-methodologies/<expert>/*.yaml
reports/<expert>_distillation_report.md
```

蒸馏报告必须说明哪些方法已确认、仍为候选、被否决、因版权或来源不足无法判断，以及哪些需要法律专家复核。
