# Legal Methodology Distillation Master Specification

版本：v1.0  
文档性质：总规范  
状态：待 Codex 架构审查

---

## 1. 项目定义

“法律大师方法蒸馏”是指：

> 从合法、公开、可核验的原始资料中，识别某位法律实践者在多个案件和论述中反复出现的判断方式，将其转化为结构化的方法规则、推理模板、检索策略和评估标准。

最终产品不是“某某律师本人”，而是：

> 某种经过来源支持、可解释、可测试、可关闭的方法论审视能力。

建议产品层名称：

- 中文：法律方法论委员会
- 英文：Legal Methodology Council
- 单个模块：Methodology Skill
- 用户可见名称：大师方法论视角／法律实践传统视角

---

## 2. 项目目标

### 2.1 业务目标

在领航完成基础法律分析后，允许用户选择一个或多个方法论视角，对既有分析进行二次审视，例如：

- 是否忽视程序和权利；
- 控方证据是否真正达到证明标准；
- 法律规则是否建立在错误的现实假设上；
- 当前案件是否具有战略诉讼价值；
- 跨境争议是否存在管辖、仲裁地和执行问题；
- 公司交易背后的控制权和谈判结构如何。

### 2.2 工程目标

建立可复用的：

1. Source Registry；
2. 权利和来源治理；
3. 下载与解析管线；
4. 文本标准化与切片；
5. 混合检索；
6. 方法论卡；
7. 推理模板；
8. 评估数据集；
9. 运行时接口；
10. 审计和版本管理。

### 2.3 质量目标

每个方法论 Skill 都必须满足：

- 有明确适用范围；
- 有明确不适用范围；
- 有至少两类不同来源支持；
- 重要规则能够追溯到具体原文；
- 不把方法源的观点冒充为现行法律；
- 能在反例中保持克制；
- 比基础分析产生可测量的增量价值；
- 不明显增加法律幻觉。

---

## 3. 首批六位方法源

### 3.1 张思之：权利与程序

方法定位：

- 国家权力是否合法行使；
- 程序是否正当；
- 辩护权是否获得保障；
- 证据是否达到法定证明标准；
- 即使结论不利，哪些权利和异议必须被记录。

建议核心 Skill：

- `rights_and_procedure_audit`
- `defense_rights_gap_detection`
- `state_power_legality_check`
- `procedural_record_preservation`

### 3.2 高野隆：刑事证据与法庭技术

方法定位：

- 控方必须证明什么；
- 每一项证据的来源、可靠性和证明力；
- 证人记忆、动机和叙述是否可信；
- 是否存在合理替代解释；
- 如何形成案件理论、交叉询问和合理怀疑。

建议核心 Skill：

- `criminal_case_theory`
- `evidence_chain_attack`
- `witness_credibility_analysis`
- `cross_examination_plan`
- `reasonable_doubt_generation`

### 3.3 Louis D. Brandeis：现实数据与社会事实

方法定位：

- 法律论证依赖哪些现实假设；
- 假设是否有统计、医学、经济或社会证据；
- 规则对不同群体的真实影响；
- 法律文本和社会现实之间是否存在偏差；
- 经验事实是否支持某种法律解释或公共政策。

建议核心 Skill：

- `empirical_assumption_audit`
- `social_fact_evidence_plan`
- `human_impact_analysis`
- `law_reality_gap_detection`

### 3.4 Thurgood Marshall：战略诉讼

方法定位：

- 单个案件是否属于系统性问题；
- 当前事实是否适合形成有利判例；
- 是否应先通过较窄案件建立基础；
- 法院接受度、反向判例和扩散路径；
- 诉讼、社会事实和制度变化如何配合。

建议核心 Skill：

- `impact_litigation_candidate_assessment`
- `precedent_path_design`
- `test_case_selection`
- `adverse_precedent_risk`

### 3.5 Gary B. Born：跨境仲裁

方法定位：

- 仲裁协议是否存在、有效并覆盖争议；
- 当事人和非签署方是否受约束；
- 仲裁地、准据法、机构规则和管辖；
- 程序、证据、临时措施和裁决；
- 撤销、承认和执行路径；
- 对方资产和救济可执行性。

建议核心 Skill：

- `arbitration_agreement_analysis`
- `jurisdiction_and_seat_mapping`
- `cross_border_procedure_design`
- `award_enforcement_strategy`

### 3.6 Martin Lipton：企业治理与交易战略

方法定位：

- 谁拥有董事会、投票和时间控制权；
- 董事义务、股东压力与长期价值；
- 收购、防御、激进股东和谈判力量；
- 表面合法交易背后的控制权变化；
- 不同方案如何改变各方杠杆和风险。

建议核心 Skill：

- `corporate_control_map`
- `board_duty_and_process_audit`
- `transaction_leverage_analysis`
- `takeover_defense_scenario`

---

## 4. 总体能力架构

```text
User Matter
    ↓
Matter Classification
    ↓
Jurisdiction Resolution
    ↓
Current Law Retrieval
    ↓
Base Legal Analysis
    ↓
Methodology Router
    ↓
Selected Methodology Skill
    ├── Structured Methodology
    ├── Reasoning Template
    ├── Methodology RAG
    └── Evidence Gap Detection
    ↓
Additional Legal Retrieval
    ↓
Conflict and Counterargument Check
    ↓
Synthesis
    ↓
Citation-backed Final Answer
```

---

## 5. 四个核心组成部分

### 5.1 RAG

负责“给系统找到正确材料”。包括原始资料登记、下载和解析、文本切片、向量与关键词索引、检索排序、原文定位和引用状态。

### 5.2 Structured Methodology

负责“明确该方法如何看问题”。包括第一关注点、核心原则、固定问题、证据偏好、常见反方、行动策略、适用和不适用范围。

### 5.3 Reasoning Template

负责“让系统按固定步骤工作”。模板不是隐藏思维过程，而是可审计的工作流程。

### 5.4 Evaluation Dataset

负责“证明系统是否真的学会”。包括历史案例、合成案例、反例、缺证据案例、应拒绝调用的案例、引用真实性测试，以及基础版本与方法版本对比。

---

## 6. 权威边界

### 6.1 法律权威

方法论 Skill 不得自行决定现行法。法律权威来自官方法令、法院和仲裁机构、经审核法律数据库，以及 Provider 返回并通过 Evidence Context 验证的资料。

### 6.2 方法权威

方法论 Skill只能表达：

- 公开材料中反复体现的分析偏好；
- 由项目团队归纳并经来源支持的方法规则；
- 对当前案件提出的补充问题。

### 6.3 最终回答标记

> 以下内容是根据公开资料归纳的“××方法论”对基础法律分析进行的补充审视，不代表该人士本人、继承人、机构或律所的意见，也不替代执业律师针对具体法域提供的法律意见。

---

## 7. 数据分层

```text
Layer A: Original Source
Layer B: Normalized Source
Layer C: Derived Methodology Candidate
Layer D: Approved Methodology Rule
```

不得让 Layer C 自动覆盖 Layer D。

---

## 8. 试点策略

首个试点：Brandeis。

试点完成定义：

1. 至少20项核心来源登记；
2. 至少8项高价值原始资料可合法解析；
3. 至少50个高质量 Chunk；
4. 至少10张案例卡；
5. 至少5条经人工确认的方法规则；
6. 至少20个评估案例；
7. 引用准确率达到既定门槛；
8. 与基础分析相比产生稳定增量；
9. 未接入生产，Feature Flag保持关闭。

---

## 9. 实施原则

- 先架构，后下载；
- 先登记，后采集；
- 先审权利，后保存全文；
- 先单人试点，后六人扩展；
- 先离线评估，后运行时集成；
- 先生成候选，后人工批准；
- 不修改 UI 和 Legacy Prompt；
- 所有改动都写入任务进程和工程日志。
