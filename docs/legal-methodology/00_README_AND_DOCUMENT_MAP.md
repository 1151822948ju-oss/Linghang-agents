# 领航法律大师方法蒸馏文档包

版本：v1.0  
状态：设计基线  
适用范围：领航（Linghang）法律方法论 RAG、Methodology Skill、推理模板和离线评估建设  
首批候选方法源：张思之、高野隆、Louis D. Brandeis、Thurgood Marshall、Gary B. Born、Martin Lipton

---

## 1. 这套文档解决什么问题

本项目不是建立“会模仿某位律师说话的数字人”，而是从公开、合法、可核验的资料中提取顶尖法律实践者反复采用的：

- 问题定义方式；
- 争点发现方式；
- 证据偏好；
- 论证结构；
- 反方检验方式；
- 行动策略；
- 风险优先级。

最终将这些内容转化为可以被领航调用的 **Methodology Skill（方法论技能）**。

大师方法论只负责改变系统“优先注意什么、如何质疑、如何组织分析”，不负责决定现行法律是什么。现行法律、有效法条、判例和行政规则仍必须由领航现有的 Jurisdiction、Provider、Tool、Source Registry 和 Evidence Context 实时核验。

---

## 2. 文档目录与阅读顺序

| 顺序 | 文件 | 核心职责 |
|---|---|---|
| 00 | `00_README_AND_DOCUMENT_MAP.md` | 总入口、文档地图和阅读顺序 |
| 01 | `01_LEGAL_METHODOLOGY_MASTER_SPEC.md` | 项目目标、边界、六位方法源和总体架构 |
| 02 | `02_SOURCE_GOVERNANCE_POLICY.md` | 什么资料能进入系统、版权和来源治理规则 |
| 03 | `03_SOURCE_COLLECTION_PLAN.md` | 六位方法源分别需要收集哪些资料 |
| 04 | `04_SOURCE_MANIFEST_AND_DATA_MODEL.md` | 来源登记表、字段、目录和数据状态模型 |
| 05 | `05_ANNOTATION_AND_DISTILLATION_GUIDE.md` | 如何从原始资料提取案例卡、方法模式和反例 |
| 06 | `06_METHODOLOGY_SKILL_SCHEMA.md` | Methodology Skill 的标准结构和示例 |
| 07 | `07_REASONING_TEMPLATE_SPEC.md` | 运行时如何一步步执行方法论 |
| 08 | `08_EVALUATION_DATASET_SPEC.md` | 如何建立测试题、评分标准和上线门槛 |
| 09 | `09_RAG_PIPELINE_AND_RUNTIME_INTEGRATION.md` | 下载、解析、切片、向量化、检索和接入方案 |
| 10 | `10_CODEX_HANDOFF_AND_EXECUTION_GUIDE.md` | 如何把项目交给 Codex 分任务实施 |
| 11 | `11_TASK_PROGRESS_TRACKER.md` | 专门的任务进程、状态、验收和阻塞记录 |
| 12 | `12_AGENTS_MD_APPENDIX.md` | 建议追加到项目根目录 `AGENTS.md` 的长期规则 |
| 13 | `13_SIX_ROUND_RAG_AGENT_ROADMAP.md` | Round 9-14 的语义 RAG 与 agent 设计路线图 |

---

## 3. 推荐放置位置

### 方案 A：独立试验目录

推荐当前采用：

```text
linghang-methodology-lab/
├── AGENTS.md
├── docs/
│   └── legal-methodology/
│       ├── 00_README_AND_DOCUMENT_MAP.md
│       ├── 01_LEGAL_METHODOLOGY_MASTER_SPEC.md
│       └── ...
├── data/
├── scripts/
├── src/
└── tests/
```

该目录与正在开发的领航主仓库物理隔离。完成离线验证后，再以明确的接口和变更清单合并回主仓库。

### 方案 B：直接放入领航主仓库

只有在主仓库当前没有高风险并行改动时才采用：

```text
<linghang-repo>/
└── docs/
    └── legal-methodology/
        └── 本文档包
```

---

## 4. 当前建议

1. 先创建独立的本地 Git 仓库，但不需要连接 GitHub。
2. 把本套文档复制到 `docs/legal-methodology/`。
3. 先让 Codex 只做架构盘点和目录骨架。
4. 不立即下载六位方法源的全部资料。
5. 先以 Brandeis 为试点，完成来源登记、人工审核、采集、解析、检索、方法抽取和离线评估闭环。
6. 试点通过后再扩展到其他五位。
7. 任何运行时接入必须默认关闭，并通过 Feature Flag 控制。

---

## 5. 统一术语

- **Source**：原始来源，例如判决、辩护词、书籍、演讲、访谈、档案。
- **Manifest**：来源清单，记录来源名称、网址、权利状态、下载状态等。
- **RAG**：回答前先检索外部资料，再基于资料生成分析。
- **Chunk**：为了检索而从长文档中切出的文本单元。
- **Embedding**：把文本含义转换为可比较的数字表示。
- **Vector Database**：存储和检索 Embedding 的数据库。
- **Structured Methodology**：把大师思考方法转成清晰字段和规则。
- **Reasoning Template**：系统执行方法论时使用的步骤化工作底稿。
- **Evaluation Dataset**：用于判断系统是否真正学会方法的测试案例集合。
- **Feature Flag**：控制功能开关的配置；默认关闭时不影响现有产品。
- **Runtime**：用户实际使用领航时运行的系统。
- **Offline Evaluation**：不进入用户生产流程、在本地测试环境中完成的评估。

---

## 6. 非目标

本项目明确不做：

- 模仿声音、肖像、语气、口头禅或人格；
- 声称方法源本人参与、授权或认可；
- 把历史材料中的法律结论直接当作现行法律；
- 绕过登录、付费墙、验证码、访问控制或 robots 限制；
- 收集客户秘密、律所内部材料、泄露文档或来源不明扫描件；
- 在未完成离线评估前修改领航生产回答；
- 在首轮工作中修改 UI、Legacy Prompt 或现有 Provider 路由。

---

## 7. 文档状态

本套文件是实施前设计基线。Codex可以提出兼容现有代码架构的优化，但不得在没有记录设计理由的情况下删除以下原则：

1. 证据先于生成；
2. 现行法律与大师方法分离；
3. 原始来源与 AI 派生内容分离；
4. 来源权利状态先于下载；
5. 每条方法规则必须可追溯到来源；
6. 先离线评估，后运行时接入；
7. 默认关闭，不干扰现有领航。

- `data/legal-methodology/reports/round9-brandeis-source-density-report.md` - Round 9 Brandeis source-density repair and rights boundary report.
- `data/legal-methodology/reports/round9-permission-needed-links.md` - Direct human-readable list of downloaded and permission-needed source links.
- `skills/legal-methodology/born-cross-border-arbitration/source-map.icsid-bridge.json` - Separate Born ICSID bridge source map.

- `data/legal-methodology/reports/round10-lipton-corpus-report.md` - Round 10 Lipton corpus report.
- `data/legal-methodology/reports/round10-six-agent-corpus-status.md` - Six-agent material/chunk/index/router status table.
- `skills/legal-methodology/lipton-corporate-governance/source-map.real-corpus.json` - Lipton isolated preview source map.

- `data/legal-methodology/reports/round11-takano-corpus-report.md` - Round 11 Takano corpus report.
- `data/legal-methodology/reports/round11-six-agent-corpus-status.md` - Six-agent material/chunk/index/router status table after Takano promotion.
- `skills/legal-methodology/takano-criminal-evidence/source-map.real-corpus.json` - Takano isolated preview source map.

- `data/legal-methodology/reports/round12-zhang-sizhi-corpus-report.md` - Round 12 Zhang Sizhi corpus report.
- `data/legal-methodology/reports/round12-six-agent-corpus-status.md` - Six-agent status table after all six agents have isolated preview corpora.
- `skills/legal-methodology/zhang-sizhi-rights-procedure/source-map.real-corpus.json` - Zhang Sizhi isolated preview source map.

- `docs/legal-methodology/13_UNIFIED_AGENT_CONTRACT_V2.md` - Round 13 unified isolated-preview contract V2.
- `data/legal-methodology/reports/round13-unified-agent-contract-v2-report.json` - Machine-readable six-agent V2 contract audit.
- `tools/verify_round13_unified_agent_contract_v2.py` - Offline verifier for the Round 13 contract.
