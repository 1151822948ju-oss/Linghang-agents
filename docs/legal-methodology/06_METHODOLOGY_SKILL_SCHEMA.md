# Methodology Skill Schema

版本：v1.0  
文档性质：方法论 Skill 标准结构

---

## 1. Skill是什么

Skill不是一个“你现在扮演某律师”的提示词。

Skill是：

> 一套有触发条件、输入要求、执行步骤、证据约束、停止条件和输出合同的可复用工作能力。

---

## 2. 建议目录

```text
skills/legal-methodology/
└── brandeis-empirical-analysis/
    ├── SKILL.md
    ├── methodology.yaml
    ├── reasoning-template.yaml
    ├── retrieval-queries.yaml
    ├── source-map.json
    ├── examples/
    └── evaluations/
```

---

## 3. 标准字段

```yaml
skill_id:
display_name:
expert_id:
version:
status:
purpose:
user_value:
trigger_conditions:
non_trigger_conditions:
required_inputs:
optional_inputs:
methodology_rules:
reasoning_steps:
retrieval_plan:
evidence_requirements:
counter_checks:
stop_conditions:
output_contract:
citation_policy:
disclaimer:
evaluation_suite:
```

---

## 4. 字段解释

### `trigger_conditions`

什么情况下应调用，例如问题涉及公共政策后果、行业惯例或社会事实。

### `non_trigger_conditions`

什么情况下不应调用，例如只查明确法条、没有现实影响判断或只需要办理入口。

### `required_inputs`

没有这些信息就不能可靠执行，例如法域、争议阶段、已知事实、用户目标和证据清单。

### `methodology_rules`

经人工批准的方法规则。

### `reasoning_steps`

可审计工作步骤。

### `retrieval_plan`

需要查哪些方法源材料和现行法律材料。

### `evidence_requirements`

每个结论最低需要什么证据。

### `counter_checks`

强制寻找的反方、反例和替代解释。

### `stop_conditions`

何时停止，不继续生成强结论。

### `output_contract`

输出必须有哪些字段。

---

## 5. Brandeis示例

```yaml
skill_id: methodology.brandeis.empirical_analysis
display_name: Brandeis现实数据与社会事实审视
expert_id: brandeis
version: 0.1.0
status: experimental

purpose:
  检查基础法律分析是否依赖未经验证的现实假设，并制定社会事实补证计划。

trigger_conditions:
  - 结论依赖社会影响
  - 用户主张行业惯例
  - 涉及公共政策
  - 法律文本与实际运行可能不一致

non_trigger_conditions:
  - 单纯查找明确法条
  - 没有事实争议
  - 仅需要行政办理流程

required_inputs:
  - jurisdiction
  - matter_summary
  - known_facts
  - base_legal_analysis

methodology_rules:
  - id: brandeis.rule.hidden_assumptions
    instruction: 列出基础法律分析隐含依赖的现实假设。
  - id: brandeis.rule.empirical_support
    instruction: 对每个重要假设检查是否有统计、行业、医学、经济或社会证据。
  - id: brandeis.rule.affected_groups
    instruction: 区分不同群体受到的直接和间接影响。
  - id: brandeis.rule.data_quality
    instruction: 检查数据样本、年代、来源和反方材料。

reasoning_steps:
  - 提取基础分析中的事实性判断
  - 区分已证事实、推断和价值判断
  - 为每项推断建立证据需求
  - 检索支持和相反材料
  - 评估数据质量
  - 说明现实材料如何影响法律结论
  - 标记无法确认的部分

stop_conditions:
  - 关键数据来源不明
  - 数据明显过时
  - 方法论资料无法追溯
  - 当前问题实际只需要明确法条

output_contract:
  sections:
    - 隐含现实假设
    - 已有证据
    - 相反证据
    - 证据缺口
    - 对法律分析的影响
    - 建议补证方向
```

---

## 6. 方法规则的来源要求

```yaml
source_support:
  - source_id:
    chunk_ids:
    support_type:
    confidence:
```

`support_type`：

```text
explicit_statement
repeated_case_behavior
teaching_instruction
authoritative_secondary_analysis
```

---

## 7. Skill与现行法律分离

错误：

```text
Born认为该仲裁协议有效，所以有效。
```

正确：

```text
Born方法要求先区分仲裁协议成立、效力、范围、准据法和执行地。
随后由现行法Provider分别核验。
```

---

## 8. Skill输出状态

```text
complete
partial
insufficient_facts
insufficient_sources
not_applicable
conflict_detected
```

不得在证据不足时强行输出“像某大师”的确定结论。

---

## 9. 多方法并行

最多同时启用三个方法论视角。每个Skill独立输出新发现、与基础分析的冲突、需要补证和方法适用程度。最后由 Synthesis 统一处理，禁止多个 Agent 互相引用未核验结论。

---

## 10. 命名规则

内部：

```text
methodology.<expert>.<capability>
```

用户界面：

```text
<方法源姓名> + <简洁功能>
```

不要使用“AI张思之”“数字Brandeis”或“与Gary Born本人对话”。
