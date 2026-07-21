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
frontend_mode:
selection_policy:
required_inputs:
optional_inputs:
methodology_rules:
reasoning_steps:
retrieval_plan:
evidence_requirements:
counter_checks:
pre_execution_checks:
output_contract:
citation_policy:
disclaimer:
evaluation_suite:
```

---

## 4. 字段解释

### `frontend_mode`

前端展示的模式说明，包括 mode_id、display_label、user_facing_summary、best_for、not_for 和 availability。`best_for` 与 `not_for` 是用户理解模式的说明，不是后台自动触发条件。

### `selection_policy`

调用方式。当前统一要求 `selection_mode=explicit_user_or_frontend_mode_selection`，即只有用户或前端显式选择该模式后，router 才能进入前置校验；不得根据模型推断自动调用 methodology agent。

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

### `pre_execution_checks`

显式选择后仍需检查的执行条件。检查失败时返回 `not_applicable`、`insufficient_facts`、`insufficient_sources` 或 `partial`，不继续生成强结论。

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

frontend_mode:
  mode_id: methodology.brandeis.empirical_analysis
  display_label: Brandeis现实数据与社会事实审视
  user_facing_summary: 检查法律分析是否依赖现实假设、社会事实、群体影响或证据缺口。
  best_for:
    - 结论依赖社会影响
    - 用户主张行业惯例
    - 涉及公共政策
    - 法律文本与实际运行可能不一致
  not_for:
    - 单纯查找明确法条
    - 没有事实争议
    - 仅需要行政办理流程

selection_policy:
  selection_mode: explicit_user_or_frontend_mode_selection
  automatic_invocation_allowed: false
  router_may_suggest_mode: true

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

pre_execution_checks:
  - 用户或前端已显式选择本模式
  - 关键数据来源可追溯
  - 数据年代与法域具有相关性
  - 方法论资料可追溯
  - 当前问题不只是明确法条查询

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
