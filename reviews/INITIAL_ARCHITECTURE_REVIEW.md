# INITIAL ARCHITECTURE REVIEW

**审阅日期：** 2026-07-21  
**范围：** 本仓库中 `package_manifest.json` 列出的 13 份法律方法论设计文档。  
**执行限制：** 仅阅读本地文档；未联网、未下载来源、未安装依赖、未读取或修改领航生产仓库。

## 1. 结论摘要

该文档包定义的是一个**隔离的、离线优先的法律方法论蒸馏实验**，而不是领航生产功能的直接实现。其正确的能力边界是：在领航完成并核验基础法律分析之后，方法论模块只提供可溯源的补充审视、证据缺口、反方检验和下一步建议；它不能决定现行法律、冒充方法源本人，或在评估前影响生产回答。

设计原则总体一致：来源权利先审、原始/标准化/派生/人工批准数据分层、方法资料与现行法律资料分索引、候选规则必须人工批准、生产开关默认关闭。建议先完成 P2/P3 的纯离线工作，不启动采集、解析、向量库选型或领航运行时接入。

### 关键阻塞

1. **文档包实际位置与规范位置不一致。** 文档要求位于 `docs/legal-methodology/`，但当前仓库将 13 份文件平铺在根目录，且不存在该目录。因此，后续自动化、进度跟踪和引用路径不能假定文档规定的路径已经存在。
2. **来源工作流没有统一的规范状态机。** 治理文档、Manifest 枚举和管线准入条件使用了不同的状态词，无法直接安全实现状态校验器。
3. **领航接口目前只是概念 TypeScript 片段。** 输入类型、证据对象、冲突语义、版本和失败/撤回语义尚未形成可审查的 API 合同；在完成合同和离线评估前不得接入。

## 2. 已确认的架构边界

### 2.1 方法论模块负责什么

- 将经过人工批准、可定位到原始来源的规则用于二次审视。
- 输出相对于 `BaseLegalAnalysis` 的增量：新增争点、证据缺口、反方/替代解释、适用性、冲突和下一步行动。
- 对来源不足、事实不足或不适用事项返回降级状态，而非伪造确定结论。
- 使用独立的 `methodology_index`；该索引仅回答“应如何审视”。

### 2.2 方法论模块明确不负责什么

- 认定现行法律、覆盖基础法律检索，或用历史人物观点替代法域特定法律权威。
- 人格、语气、肖像或“与某律师对话”的模拟。
- 自动批准版权/许可、自动把候选模式升级为正式规则，或决定生产启用。
- 绕过访问控制、处理机密/客户材料，或在来源权利不明时下载全文。

## 3. 字段与术语冲突清单

| 优先级 | 发现 | 冲突/缺口 | 实施前应采用的统一决定 |
|---|---|---|---|
| P0 | 文档路径 | 目录地图、交接指南和进度表引用 `docs/legal-methodology/...`；本仓库实际为根目录平铺文件。 | 将文档包正式迁移到规定目录，或在一份权威路径配置中声明“当前平铺布局”为例外；不要让脚本猜测两种路径。 |
| P0 | 下载准入状态 | 治理状态机的终点是 `approved_for_download`，Manifest 的 `review_status` 枚举只有 `approved`，下载器又要求 `review_status: approved` 与 `download_allowed: true`。 | 以两个正交字段实现：`rights_review_status=approved` 与 `download_allowed=true`；删除 `approved_for_download` 这个复合状态，或将它明确定义为派生值。 |
| P0 | 权利状态名称 | 状态机分支使用 `citation_only`、`metadata_only`，权利枚举使用 `public_access_citation_only`、`metadata_only`；`rejected` 又是审查结论而不是权利状态。 | 固定 `rights_status` 枚举，并将状态机分支映射为 `rights_review_status`/处理策略，禁止混用展示简称与存储值。 |
| P0 | 派生内容标记 | 治理要求所有派生资料含 `content_origin`，但 Case Card、Candidate、Approved Rule 的模型均未包含该字段。 | 在所有派生模型中强制 `content_origin`、`created_by`、`created_at`、`reviewed_by`、`reviewed_at`。 |
| P0 | 人工审核状态 | Candidate 模型为 `human_review_status`，Manifest 为 `methodology_status`；正文还要求候选保持 `human_review_pending`，却没有前者的枚举和二者的归属规则。 | 将“来源处理状态”仅放 Manifest；将“派生物审核状态”放各派生实体，并公布统一枚举与迁移规则。 |
| P1 | 处理状态 | `parse_status`、`normalization_status`、`index_status` 被列为字段，但没有枚举、合法转换、失败原因或重试语义。 | 分别定义有限枚举（至少 `not_started/running/succeeded/failed/blocked/removed`）、错误码和仅允许的转换。 |
| P1 | 引用证据字段 | 最低引用结构要求 `page_number`、`paragraph_index`、`quote_start/end`、`evidence_status`；Chunk 用页范围和段落范围；Evidence Context 用 `page`，且 `evidence_status` 未定义。 | 定义一个可版本化 `CitationLocator`：页范围、段落范围、字符偏移、锚点/章节及可达 URL；`evidence_status` 设为明确枚举。 |
| P1 | 方法规则溯源 | Candidate 的 `source_support` 无结构；Approved Rule 仅有该字段；Skill 示例才定义 `source_id/chunk_ids/support_type/confidence`。 | 把 Skill 示例中的结构提升为唯一 `SourceSupport` 类型，并要求 Approved Rule 和每项可见 finding 都引用它。 |
| P1 | 运行时结果状态 | Skill 允许 `conflict_detected`，运行时 `MethodologyResult.status` 未包含它；结果却另有 `conflictsWithBase`。 | 决定冲突是结果状态还是 finding 属性。推荐保持执行状态为完成度，使用结构化 `conflicts_with_base` 表达冲突，以免“完成且有冲突”不可表示。 |
| P1 | 法域表达 | Manifest、Case Card、评估案例使用标量 `jurisdiction`；运行时请求使用 `jurisdiction: string[]`。 | 统一为带主法域和关联法域的 `JurisdictionContext`；明确排序、法域代码体系和法律有效时间。 |
| P2 | 时间与版本 | 模型要求多个版本号，模板日志有版本，但运行时请求/结果没有法律快照、索引、规则、模板和 Provider 版本。 | 每次运行固定 `run_provenance`，包含法律证据快照、方法规则版本、索引版本、模板版本和 Provider 版本。 |
| P2 | 质量阈值 | 总规范要求“至少两类不同来源支持”；标注指南建议“三项不同原始来源，或两案加一项本人解释材料”；P8 简写为“至少3项来源支持”。 | 将其分为“正式批准最低证据”和“强模式建议证据”两级，并规定何时可以例外及谁能批准。 |

## 4. 状态机缺口与安全建议

### 4.1 需要分离的三个状态机

当前设计把来源发现、权利审核、文件处理和方法审核部分混在一个状态图中。最小实现应分为下列独立但有关联的状态机：

1. **来源登记与权利审核：** `discovered → registered → rights_review_pending → approved | citation_only | metadata_only | rejected`。只有 `approved` 可使 `download_allowed=true`；`unknown` 必须保持不可下载。
2. **文件处理：** `not_requested → queued → downloaded → integrity_checked → parsed → normalized → indexed`，并允许每一工作步骤转为 `failed`、`blocked` 或 `quarantined`。不得把 `downloaded` 直接视为可检索。
3. **派生方法审核：** `not_analyzed → candidate_extracted → human_review_pending → approved | rejected | superseded`。仅 `approved` 的规则可被 Skill 引用。

### 4.2 必须补充的转换规则

- 所有转换都需要操作者、时间、理由、证据链接和前后状态；自动转换还应记录程序版本和运行 ID。
- 权利撤回、哈希不匹配、隐私发现、原文替换或低置信度 OCR 必须触发 `quarantined/removed`，从索引删除并列出受影响 Chunk、Candidate、Rule、Skill 和评估运行。
- `citation_only`、`metadata_only` 可参与发现和人工摘要，但不得产生全文 Chunk 或进入全文向量索引；有限引文应受引用长度和展示策略约束。
- 重试必须是显式动作；不得把 `failed` 自动重置为可下载或把任何 `unknown` 自动升为可处理。
- 单一来源转载、同一文件的不同格式和翻译版本不能计为独立模式支持；去重关系需要可审计的 `canonical_source_id` 或 `derives_from_source_id`。

## 5. 建议的最小实验目录结构

以下结构只支持 P2/P3 的本地、离线骨架；它不表示已经授权采集或生产集成。

```text
.
├── docs/
│   └── legal-methodology/          # 13 份权威设计文档及后续评审
│       └── reviews/
├── reviews/                        # 当前仓库平铺布局下的交付位置；迁移后应归档/重定向
├── data/legal-methodology/
│   ├── manifests/
│   ├── raw/                        # 仅经批准下载的不可变原件
│   ├── normalized/
│   ├── chunks/
│   ├── derived/{case-cards,methodology-candidates,approved-methodologies}/
│   ├── indexes/                    # 本地可替换实现的生成物，不入版本库
│   ├── quarantine/
│   └── logs/
├── src/legal-methodology/
│   ├── domain/                     # schema、枚举、状态转换和溯源类型
│   ├── application/                # manifest、审核、撤回、评估用例
│   ├── adapters/                   # 本地文件、关键词/向量存储的可替换适配器
│   └── contracts/                  # 与领航隔离的输入/输出合同
├── skills/legal-methodology/
├── evaluations/{fixtures,runs}/
├── tests/legal-methodology/
├── scripts/                        # 仅显式执行；无自动联网副作用
└── reports/
```

目录落地前应决定唯一的文档根目录。数据目录中的原始文件、索引、运行日志和评估运行通常不应直接提交；Manifest、经审查的结构化规则、Schema、固定测试夹具和人工可读报告应由版本控制管理。

## 6. 与领航的接口边界

### 6.1 领航必须提供（输入边界）

方法论实验不得自行调用、替代或重排领航 Provider。未来由领航在基础分析完成后，以稳定合同传入：

- 不含机密原文的 `matter_id`/请求关联 ID；
- 已解析的法域与程序阶段、用户目标、事实清单及其已知/未知/推断标记；
- 已核验的 `BaseLegalAnalysis`，包括现行法律结论、法律证据引用、未决问题和法律快照时间；
- 允许的 `expert_ids`（最多三个）和显式路由理由；
- 调用配置：特性开关、超时、输出长度和是否仅离线评估。

### 6.2 方法论模块只能返回（输出边界）

返回对象应是独立、可审计的增量包，而不是最终法律答复或 Provider 指令：

- 执行完成度、适用性和停止原因；
- 方法规则版本、模板版本、方法索引版本和来源证据定位；
- 新发现、证据缺口、反方检验、与基础分析的结构化冲突和建议行动；
- 适用限制、置信度依据和必需的非人格化免责声明。

领航 Synthesis 层才可将该增量包与其已核验法律资料合成最终答复，并且必须保留“方法论观点”与“现行法律结论”的来源标签。方法论模块不能写入领航的法律知识库、Provider Registry、最终答案、UI、Legacy Prompt 或生产数据库。

### 6.3 集成前的硬门槛

1. API 合同、枚举、版本和错误码经双方人工审查。
2. Feature Flag 全局及按 Skill 均默认 `false`，并有不调用时的回归测试。
3. 仅批准规则和可检索的批准来源可出现在运行时 Evidence Context。
4. 完成离线评估门槛：触发准确率、核心争点覆盖、引用准确率、零编造/一票否决错误及相对 Baseline 的稳定增量。
5. 完成撤回/删除演练，证明受影响索引、规则、Skill 和历史评估均能被定位并重新评估。

## 7. 风险登记

| 风险 | 影响 | 当前控制 | 下一步缓解措施 |
|---|---|---|---|
| 权利、许可或撤回判断错误 | 侵权、错误展示或不当索引 | 审核先于下载、`unknown` 禁止下载 | 建立权利证据附件、复审 SLA、撤回级联删除演练。 |
| 把方法材料当现行法 | 高法律误导风险 | 双索引、基础法律分析在前 | API 及最终展示强制来源类别；评估设为一票否决。 |
| 历史或二手资料过度概括 | 错误归因、人格化与偏见再生产 | 反例、人工批准和历史依赖字段 | 强制跨来源支持、限制条件和批评材料；记录翻译对应。 |
| 检索污染/错引 | 不可审计的结论 | 元数据过滤、混合检索、定位字段 | 统一 CitationLocator、引用可达性测试和索引准入校验。 |
| 跨法域或过时材料误用 | 错误策略或法律建议 | 法域过滤和当前法分离 | 法域/时间上下文成为必填输入；无匹配时停止。 |
| 候选规则越权进入运行时 | 未验证能力影响用户 | 人工审核、Feature Flag | 数据库权限分离；运行时只读 approved 发布物。 |
| 与领航生产系统耦合过早 | 回归、Provider 路由改变、审计缺失 | 文档禁止首轮接入 | 使用外部合同和离线适配器；在 P11 前不改主仓库。 |
| 敏感信息进入实验数据 | 保密与隐私事件 | 禁止客户/内部材料 | 输入最小化、脱敏策略、隔离存储及人工准入。 |

## 8. 需要人工决定的事项

1. 确认本项目是独立实验仓库，还是领航主仓库内的受隔离子项目；同时确认文档的唯一正式路径。
2. 批准或调整首批六位方法源，以及 Brandeis 作为试点的优先级。
3. 批准统一后的权利、来源、文件处理、派生物审核和运行时状态枚举。
4. 指定谁可做权利最终审核、方法规则最终审核、含个人信息材料审核和生产启用审核。
5. 确定 `citation_only` 内容可保存、可索引、可展示的精确范围，并取得必要许可意见。
6. 决定法域标识标准、法律快照/保留期限、原始文件与日志的存储位置和删除保留策略。
7. 决定评估评分的审阅人、上线阈值是否采用现有建议值，以及“一票否决”事件的处置流程。
8. 在 P11 前确认领航可提供的最小脱敏 `BaseLegalAnalysis` 合同；这不是授权接入生产。

## 9. 建议的下一步（仍离线）

1. 人工确认本评审中的 P0 冲突处理方案和唯一文档根目录。
2. 在 P3 中仅实现 Schema、状态转换验证器、`SourceSupport`/`CitationLocator` 合同和固定测试夹具。
3. 为 Brandeis 建立仅含元数据、`rights_review_pending` 的 Manifest 示例；不得下载全文。
4. 使用合成、无敏感信息的夹具验证：未批准来源不可索引、候选规则不可运行、撤回可以级联失效、`not_applicable` 不产生强结论。
5. 完成 P3/P10 离线验收后，另行评审是否进入来源发现和人工权利审核。

## 10. 本轮记录

### 完成

- 已阅读 `package_manifest.json` 中列出的 13 份设计文档并完成架构审阅。
- 已记录字段冲突、状态机缺口、最小目录、领航边界、风险和人工决策项。

### 未完成

- 未创建 Schema、代码、测试骨架、Manifest、索引或 Skill。
- 未更新任务进度表：当前仓库的文档路径与规范不一致，且用户任务仅授权输出本评审；状态变更应在确认正式文档根目录后进行。

### 合规确认

- 未联网、未下载任何来源、未安装依赖。
- 未读取或修改领航生产仓库、UI、Legacy Prompt、Provider 路由或运行时。
