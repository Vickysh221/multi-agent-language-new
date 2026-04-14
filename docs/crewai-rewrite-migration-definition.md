# CrewAI 重写迁移定义

## 0. 范围与原则

本文件只定义迁移边界、source of truth、保真约束、canonical schema、迁移切片与高风险问题。

本文件刻意不做这些事：

- 不写 CrewAI 实现代码
- 不写完整 prompt
- 不先验地把所有逻辑泛化成“很多 agent”
- 不把现有代码和文档混成一个未经验证的统一真相

输入源：

- 旧项目代码库：`/Users/vickyshou/language app multiagent`
- 文档库：`/Users/vickyshou/.openclaw/workspace/shared/projects/Multi-agent-lang`

判定口径：

- `code-truth`：当前运行行为，以旧项目代码为准
- `doc-truth`：明确写进文档、应作为迁移目标的要求
- `future-vision`：文档里提出但代码尚未形成稳定机制的方向
- `mismatch`：代码与文档含义不一致，迁移前必须显式决策

---

## 1. Source-of-Truth Map

### 1.1 总体系统边界

| 主题 | code-truth | doc-truth | future-vision | mismatch / judgement |
|---|---|---|---|---|
| 顶层编排方式 | 当前是中心化 `Orchestrator`，按 `morning-recall / daytime-capture / night-wrapup` 分流，再拼接 grammar、knowledge、wrap-up 结果，见 `src/online/orchestrator/Orchestrator.ts:11-217` | 文档持续把系统表述成“DayCapture 主路权 + Grammar 辅助介入 + morning/day/night 连续体”，不是 agent 自由竞争，见 `grammar_teaching_orchestrator_prd_taskbook.md`、`grammar_daycapture_ux_principles.md` | 可迁到 CrewAI Flow，但依然应保持中心编排，不应先验改成去中心化多 agent 互调 | 这里基本一致。迁移时默认保留中心编排语义 |
| 当前 CrewAI 原型 | 仅覆盖 `Daycapture -> Knowledge -> Followup` 三步顺序任务，见 `app/services/chat_simulator.py:55-206` | 文档要求远超当前原型，包含 event frontier、双层记忆、morning/day/night continuity、grammar learning memory | 当前原型只能作为 prompt 与 structured output 的最小演示 | 当前仓库不是 source of truth，只是迁移起点 |

### 1.2 DayCapture 主路权

| 主题 | code-truth | doc-truth | future-vision | mismatch / judgement |
|---|---|---|---|---|
| DayCapture 是主对话面 | `Orchestrator` 在 daytime 先调用 `DaytimeCaptureAgent.generateResponse()`，之后才评估 grammar，见 `src/online/orchestrator/Orchestrator.ts:80-114` | 文档明确规定 DayCapture 拥有默认主路权，Grammar 不可抢占 active event anchor，见 `grammar_daycapture_ux_principles.md:92-116` 与 `grammar_teaching_orchestrator_prd_taskbook.md:90-116` | CrewAI 中应继续把 DayCapture 放在主链前面，Grammar 只能读其状态再有限介入 | 一致，必须保真 |
| DayCapture 的对话风格约束 | 现代码和 prompt 都强调优先回应最新用户输入、最多一个问题、不能变老师，见 `DaytimeCaptureAgent.buildDiaryCompanionPrompt()` 与 prompt 片段在 `agent面临的调用记忆的对话难点.md:197-206` | 文档强调“先被理解，再决定是否轻教”，见 `grammar_daycapture_ux_principles.md:19-50` | 风格可重写，但顺序和权重不可变 | 一致 |
| DayCapture 是否已经完全 event-driven | 现代码已引入 `parseEventFrame / AnchorRouter / EventFrontierManager / RetrievalPlanner`，见 `src/online/agents/DaytimeCaptureAgent.ts` 的 imports 和运行链；`EventFrontierManager` 已维护 active/parked/revisit，见 `src/online/daycapture/frontier/EventFrontierManager.ts:25-142` | 文档希望 DayCapture 从 recent-message responder 升级为 event-frontier orchestrator，见 `event_frontier_manager_prd_and_optimization_brief.md:1-18, 409-417` | 进一步强化为 canonical state machine，并把检索、生成、持久化边界拆清 | 部分实现已落地，但未完全达到文档的全量模型 |

### 1.3 双层记忆

| 主题 | code-truth | doc-truth | future-vision | mismatch / judgement |
|---|---|---|---|---|
| 生活事实记忆 | `AutoMemoryCaptureService` 抽取 `event / preference / goal / reflection` 写入 `memoryFactRepo`，见 `src/online/services/autoMemoryCaptureService.ts:106-234` 与 `src/online/repositories/memoryFactRepo.ts:1-51` | 文档讨论 memory as support、event-grounded recall、long-term continuity，但没有把 `MemoryFact` 作为唯一规范层，见 `event_frontier_manager_prd_and_optimization_brief.md:35-36, 350-366` | 迁移时应把它视作长期生活/语义记忆的一部分，而不是唯一 memory 模型 | 文档的“双层记忆”概念比代码更抽象，代码层面实际存在多条记忆线 |
| 事件锚点记忆 | `EventAnchorService` 把 message/diary 抽成 `EventAnchor`，并记录 `salienceScore / reusabilityScore / linkedGrammarPointIds`，见 `src/online/services/eventAnchorService.ts:154-292` | 文档把 event anchor 视作 DayCapture 的即时组织单位和 recall 载体，见 `event_frontier_manager_prd_and_optimization_brief.md:94-136, 183-243` | 应作为 life-memory 的核心记录对象之一 | 代码中 `EventAnchor` 和 `MemoryFact` 并存；文档没有明确规定二者边界，需要迁移时固化 |
| 语法学习记忆 | `grammarLearningMemoryRepo` 维护用户级 grammar state，见 `src/online/repositories/grammarLearningMemoryRepo.ts:28-113` | 文档明确要求 Grammar Memory 是独立记忆线，不是 knowledge card 附属物，见 `grammar_teaching_orchestrator_prd_taskbook.md:163-166` 和 `grammar_daycapture_ux_principles.md:163-166` | 迁移时必须保留为单独模型与存储边界 | 一致，必须保真 |
| 晚间“二类记忆”表述 | `EveningReviewAgent` prompt 直接把夜间目标定义成 language learning memory 和 personal emotional memory，见 `src/online/agents/EveningReviewAgent.ts:31-33` | 文档没有用完全相同的术语，但与“生活记忆 + 学习记忆”方向一致 | 可作为 CrewAI 夜间编排的高层语义 | 代码里存在“memory fact / event anchor / grammar memory / evening two-memory framing”四套术语，迁移时必须统一命名 |

### 1.4 Grammar 介入边界

| 主题 | code-truth | doc-truth | future-vision | mismatch / judgement |
|---|---|---|---|---|
| Grammar 决策入口 | 当前只在 daytime response 之后由 `GrammarTeachingOrchestrator.evaluate()` 做判断，见 `src/online/orchestrator/Orchestrator.ts:82-114` | 文档明确 Grammar 是挂在表达流上的教学编排器，服从 DayCapture 路权，见 `grammar_teaching_orchestrator_prd_taskbook.md:83-116` | CrewAI 中仍应作为 DayCapture 后置决策，不应变成独立抢话 agent | 一致 |
| Grammar 候选与用户状态 | 当前已有 `GrammarCandidateRetriever -> TeachingSelector -> SurfacingPlanner -> grammarLearningMemoryRepo`，见 `src/online/agents/GrammarTeachingOrchestrator.ts:21-94` | 文档要求的模块划分几乎同名，见 `grammar_teaching_orchestrator_prd_taskbook.md:217-406` | 可以直接作为迁移切片边界 | 高度一致 |
| 介入强度分级 | 文档要求 `silent bias / micro recast / soft notice / full card`，见 `grammar_daycapture_ux_principles.md:84-105` 与 `grammar_teaching_orchestrator_prd_taskbook.md:371-385` | 代码已有 `surfacingLevel` 和 intervention 生成，但需在更完整实现中确认四档是否全覆盖 | 应保留为 canonical enum | 当前代码已接近，但需在 schema 层冻结而不是继续隐含在 planner 中 |
| 教学窗口回带 | 文档要求 same-turn、anchor-closure、follow-on recall、night wrap-up、morning recall 等 review surfaces，见 `grammar_teaching_orchestrator_prd_taskbook.md:397-413, 461-470` | 代码已做 same-turn；morning/night 还未形成 grammar-driven 回带主链 | 这是未来愿景，不能误判成当前已实现 | 代码落地弱于文档 |

### 1.5 Morning / Day / Night continuity

| 主题 | code-truth | doc-truth | future-vision | mismatch / judgement |
|---|---|---|---|---|
| Morning -> Day continuity | `MorningWakeAgent.generate()` 从 recent anchors、knowledge、word entries 选 recall 入口，`MorningToDayCaptureBridgeService.transition()` 可直接 seed daytime session，见 `src/online/agents/MorningWakeAgent.ts:299-340`、`src/online/agents/MorningToDayCaptureBridgeService.ts:1-70`、`src/online/routes/morningRecallRoutes.ts:47-74` | 文档把 morning recall 视为 review surface 之一，见 `grammar_teaching_orchestrator_prd_taskbook.md:408-412, 488-497` | 应迁入同一 state model，而不是仅靠 session append | 代码已有桥，但更像路由级拼接，不是统一状态流 |
| Day continuity | `SessionStore` 用 `dateKey::stage` 维护阶段内消息历史，见 `src/online/session/sessionStore.ts:4-46`；daytime 另有 frontier trace、event anchors、memory facts | 文档要求以 event frontier 维持日间连续，而不是只靠消息列表，见 `event_frontier_manager_prd_and_optimization_brief.md:133-143, 409-417` | 消息历史应降为附属记录，frontier 和 memory records 应升为主状态 | 当前代码是“消息历史 + frontier + repos”并存，canonical SoT 不清晰 |
| Day -> Night continuity | night session 用当天 day history 生成 diary，读取当天 cards/words 作为 context summary，见 `src/online/routes/nightWrapupRoutes.ts:21-64, 71-110` | 文档希望 night wrap-up 成为 review/rebind surface，见 `grammar_teaching_orchestrator_prd_taskbook.md:397-413` | 应明确从哪些记录构建夜间输入包：anchors、memory facts、grammar memory changes、knowledge assets、expression upgrades | 当前 night 更多依赖消息历史与资产，不足以体现完整双层记忆 |

### 1.6 文档中尚属未来愿景的部分

- `Event Frontier` 的完整 thread-level 建模、合法长期 thread 调用条件、anti-hijack retrieval penalty，主要在文档中更完整，代码只实现到 session 内 active/parked/revisit 基础版，见 `event_frontier_manager_prd_and_optimization_brief.md:281-366`
- `Review & Rebind Planner` 和显式 `nextReviewAt / recall surface scheduling` 主要是文档定义，代码侧尚未形成统一排期对象，见 `grammar_teaching_orchestrator_prd_taskbook.md:397-413, 520-523`
- 统一 canonical memory layer 的建议只出现在研究笔记中，不属于现代码行为，见 `记忆提取和语法知识库.md`

### 1.7 关键不一致

1. 文档强调“长时 thread 支持是背景层，不应 hijack 当前 active moment”，代码虽然有 event anchor、frontier 和 grammar memory，但没有统一的 long-term retrieval contract；生活记忆的读取边界仍散落在多个 service 中。
2. 文档把 Grammar Memory 视为独立学习状态线，代码也做了，但 night-wrapup 主链没有系统消费这条线，只是偶然把 grammar 融进 review prompt。
3. 文档希望 DayCapture 的主组织单位是 event anchor；代码仍保留大量消息历史和 prompt-based 风格约束，因此 source of truth 尚未完全从 message log 转移到 state model。
4. 代码里的“生活记忆”实际上拆成 `EventAnchor` 和 `MemoryFact` 两套对象；文档没有给出明确二者边界。迁移前必须决定二者是并存还是合并抽象。

---

## 2. Invariants

以下约束在迁移中必须保真。若要改变，必须单独立项，而不能在重写中顺带改掉。

### 2.1 DayCapture 主路权

- DayCapture 必须是日间主响应生成器。Grammar、Knowledge、Acquisition 都只能在其后置链路中读取状态并有限介入，依据见 `src/online/orchestrator/Orchestrator.ts:80-114`。
- DayCapture 的首要目标是承接当前用户表达，不是教学，不是评测，不是 wrap-up。这个 UX 顺序来自代码 prompt 和文档共同约束，见 `grammar_daycapture_ux_principles.md:19-50`。
- Grammar 不得抢占 active event anchor 的前景地位，文档上是硬约束，见 `grammar_teaching_orchestrator_prd_taskbook.md:98-100`。

### 2.2 双层记忆必须保留分层

- 至少保留两条独立的 canonical memory line：
  - 生活/事件/个人连续性记忆
  - 学习/grammar/teaching-state 记忆
- `GrammarLearningMemory` 不能降级成 knowledge card 的一个字段，依据见 `grammar_teaching_orchestrator_prd_taskbook.md:163-166`。
- `EventAnchor` 不能被消息摘要替代。它必须仍然作为 day continuity、morning recall、night reconstruction 的显式记录对象，依据见 `event_frontier_manager_prd_and_optimization_brief.md:94-136, 183-243`。

### 2.3 Grammar 介入边界必须保真

- Grammar 的触发必须依赖“teaching window”，不能改成默认每轮教学，依据见 `grammar_teaching_orchestrator_prd_taskbook.md:419-481`。
- 单轮最多一个显性 grammar 意图，同一 active anchor 最多一次显性 grammar 介入，依据见 `grammar_daycapture_ux_principles.md:109-120`。
- 介入强度必须可分级；静默示范与显性 full-card 不能混成一种行为，依据见 `grammar_daycapture_ux_principles.md:84-105`。
- 同一 grammar point 需要 suppression / cooldown 语义。代码已有 `suppressionUntil`，迁移时不得丢，见 `src/online/repositories/grammarLearningMemoryRepo.ts:53-55, 99-100`。

### 2.4 Morning / Day / Night continuity 必须是同一系统，不是三个孤岛

- Morning recall 选中的内容必须能够进入白天主链，而不是只作为 UI 文案。代码现状通过 `transition()` 把 morning output 直接 seed 到 daytime session，见 `src/online/routes/morningRecallRoutes.ts:68-72`。
- Night wrap-up 必须消费白天留下的真实记录，不允许只依据夜间单轮 chat 虚构总结。代码现状至少读取 day history 和当天 assets，见 `src/online/routes/nightWrapupRoutes.ts:46-64`。
- 同一天的 continuity 不能只靠 prompt 记忆，必须有显式 state 对象承载。代码现状已经有 `SessionStore + Frontier trace + repos`，迁移时只能更显式，不能退回隐式对话上下文。

### 2.5 Anti-hijack 机制必须保真

- 长期记忆是 support，不是 hijack。文档把它写成硬原则，见 `event_frontier_manager_prd_and_optimization_brief.md:35, 364-366`。
- 当前 active event anchor 优先于历史 echo。即使 morning/night/knowledge/grammar 都有回带价值，也不能覆盖当前日间主片段。
- 若历史记忆进入生成上下文，必须带有明确的合法调用条件、数量上限和 relation 类型，而不是整包注入。

### 2.6 迁移中的结构性约束

- 不允许先从 prompt 角度重写，再事后补 state；顺序必须反过来。
- 不允许把所有 service 粗暴压缩成“几个 agent 自己协商”。旧系统的大部分确定性策略在 repo 和 state machine 里，不在人格 prompt 里。
- 不允许在迁移初期打散 source-of-truth。必须先冻结 canonical schema，再改编排。

---

## 3. Canonical Schema Proposal

以下是迁移期建议冻结的核心模型。这里只定义概念和字段，不给实现代码。

### 3.1 `ConversationStage`

用途：

- 统一表达系统当前处于 `morning-recall / daytime-capture / night-wrapup`
- 让 Flow 级编排、review scheduling、history partition 共用同一枚举

字段：

| 字段 | 说明 |
|---|---|
| `stage` | 当前阶段枚举 |
| `date_key` | 业务日标识，沿用旧项目 `YYYY-MM-DD` 语义 |
| `started_at` | 阶段开始时间 |
| `source` | 阶段切换来源，例如 system clock、manual UI switch、morning bridge |

来源：

- 代码现状：`RitualStage`、`SessionStage`、`getDateKey()`，见 `src/online/orchestrator/Orchestrator.ts` 与 `src/online/session/sessionStore.ts`

### 3.2 `DayCaptureTurnRecord`

用途：

- 作为日间单轮处理的最小可回放记录
- 替代“只有消息 history 才知道发生了什么”的弱结构

字段：

| 字段 | 说明 |
|---|---|
| `turn_id` | 单轮唯一标识 |
| `user_id` | 用户标识 |
| `date_key` | 所属业务日 |
| `stage` | 所属阶段，通常为 `daytime-capture` |
| `user_message_id` | 用户消息 id |
| `agent_message_id` | 主响应消息 id |
| `event_frame` | 本轮解析出的事件框架摘要 |
| `route_decision` | Anchor Router 的动作结果 |
| `frontier_snapshot_ref` | 指向本轮后的 frontier snapshot |
| `next_move` | 生成层消费的下一步动作 |
| `memory_pack_ref` | 本轮注入生成的 memory pack 引用 |
| `grammar_decision_ref` | 若有 grammar 决策，指向其记录 |
| `expression_upgrade_ref` | 若有表达升级，指向其记录 |
| `created_at` | 记录创建时间 |

来源：

- 代码现状：`getReplayTrace()` 暗含此类结构；文档要求见 `event_frontier_manager_prd_and_optimization_brief.md:409-417`

### 3.3 `SessionFrontierRecord`

用途：

- 作为某用户某日某阶段的 event frontier 主状态

字段：

| 字段 | 说明 |
|---|---|
| `frontier_id` | frontier 标识 |
| `user_id` | 用户标识 |
| `date_key` | 所属业务日 |
| `stage` | 所属阶段，通常为 `daytime-capture` |
| `active_anchor_id` | 当前前景 anchor |
| `parked_anchor_ids` | 暂存但可回带的 anchors |
| `revisit_anchor_ids` | 候选重开 anchors |
| `target_coverage_count` | 当前 session 的目标覆盖规模 |
| `turn_index` | 已处理 turn 序号 |
| `updated_at` | 最后更新时间 |

边界约束：

- `SessionFrontierRecord` 只保存 frontier 组织状态，不嵌套持有完整 `EventAnchorRecord`
- `EventAnchorRecord` 由 `EventAnchorRepo` 独立持有和更新
- 任何需要完整 anchor 内容的地方，必须通过 `active_anchor_id / parked_anchor_ids / revisit_anchor_ids` 再去 anchor repo 读取

来源：

- 代码现状：`SessionFrontier`，见 `src/online/daycapture/frontier/EventFrontierManager.ts:13-23`

### 3.4 `EventAnchorRecord`

用途：

- life-memory 的核心事件记录
- 服务于 day continuity、morning recall、night reconstruction、grammar scene binding

字段：

| 字段 | 说明 |
|---|---|
| `anchor_id` | anchor 唯一标识 |
| `user_id` | 用户标识 |
| `scope` | `moment / episode / thread`，文档要求必须支持；代码当前至少在 frontier 内已有 `moment / episode` 语义 |
| `anchor_date` | 归属日期 |
| `time_scope` | `morning / afternoon / evening / night / unknown` |
| `title` | 面向前景编排的短标题 |
| `summary` | 面向 recall/展示的摘要 |
| `relation_to_prev` | `after / before / because / contrast / continuation` 等关系 |
| `parent_anchor_id` | 若属于 episode/thread，可选父节点 |
| `linked_thread_ids` | 长时 thread 关联 |
| `slots` | `action / people / place / time / feeling / purpose / outcome` |
| `entities` | 结构化实体集合 |
| `tags` | 轻量检索与 scene binding 标签 |
| `source_refs` | 来自 message / diary / knowledge / word 等的来源引用 |
| `coverage_score` | 当前可重建度 |
| `saturation_score` | 当前是否已聊够 |
| `salience_score` | 值不值得保存和回带 |
| `reusability_score` | 值不值得跨时段再次使用 |
| `recall_count` | 已被回带次数 |
| `linked_knowledge_ids` | 相关知识卡 |
| `linked_word_ids` | 相关词资产 |
| `linked_grammar_point_ids` | 相关 grammar 点 |
| `status` | `active / parked / revisitable / closed / archived` |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

边界约束：

- `EventAnchorRepo` 是 canonical `EventAnchorRecord` 的唯一持有者
- `SessionFrontierRecord` 不得复制或嵌套保存 anchor 全量对象
- `DayCaptureTurnRecord` 只能保存 anchor id 或 snapshot ref，不能成为第二套 anchor truth

来源：

- 代码现状：持久化 `EventAnchor` 在 `eventAnchorService.ts`
- 文档要求：`event_frontier_manager_prd_and_optimization_brief.md:183-243`

### 3.5 `MemoryFactRecord`

用途：

- 存用户层面的抽象生活事实，不与 event anchor 完全等价
- 支撑偏好、目标、反思等非单一事件对象

字段：

| 字段 | 说明 |
|---|---|
| `fact_id` | 事实唯一标识 |
| `user_id` | 用户标识 |
| `fact_type` | `event / preference / goal / reflection` |
| `summary` | 规范化摘要 |
| `evidence` | 原始证据文本 |
| `time_scope` | 时间范围 |
| `entities` | people / places / objects / activities |
| `tags` | 检索标签 |
| `emotion_tags` | 情绪标签 |
| `novelty_score` | 新颖度 |
| `importance_score` | 重要性 |
| `retrievability_score` | 回带价值 |
| `linked_anchor_ids` | 关联事件 anchor |
| `linked_knowledge_ids` | 关联知识卡 |
| `linked_word_ids` | 关联词资产 |
| `linked_grammar_ids` | 关联 grammar 点 |
| `status` | `candidate / confirmed / archived` |
| `source_message_id` | 来源消息 |
| `source_stage` | 来源阶段 |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

说明：

- 是否保留 `MemoryFactRecord` 与 `EventAnchorRecord` 并存，是当前最大的 life-memory 建模问题之一
- 迁移前不建议先合并；先保留两者，再通过 retrieval contract 明确各自职责
- `MemoryFactRecord` 不进入第一个 vertical slice 的 canonical contract，也不作为 DayCapture Core Migration 的必备持久化对象

来源：

- 代码现状：`src/online/services/autoMemoryCaptureService.ts` 与 `src/online/repositories/memoryFactRepo.ts`

### 3.6 `GrammarLearningRecord`

用途：

- 用户级 grammar learning state 的 canonical record

字段：

| 字段 | 说明 |
|---|---|
| `grammar_learning_id` | 记录唯一标识 |
| `user_id` | 用户标识 |
| `grammar_point_id` | 语法点 id |
| `status` | 建议冻结为 `seen / taught / practiced / mastered / dormant`，兼容文档表述 |
| `confidence` | 当前系统对命中/掌握的置信度 |
| `teach_count` | 被显性 surfacing 次数 |
| `last_seen_at` | 最近命中时间 |
| `last_surfaced_at` | 最近显性 surfacing 时间 |
| `suppression_until` | 冷却截止时间 |
| `linked_anchor_ids` | 学过该点的生活场景 |
| `linked_message_ids` | 相关消息 |
| `evidence_spans` | 触发证据 |
| `next_review_at` | 若启用 review scheduling，用于 future review surface |
| `review_surfaces` | 建议记录可回带入口，如 morning/night/similar-scene/manual |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

来源：

- 代码现状：`src/online/repositories/grammarLearningMemoryRepo.ts`
- 文档要求：`grammar_teaching_orchestrator_prd_taskbook.md:304-334, 397-413`

### 3.7 `GrammarDecisionRecord`

用途：

- 固化单轮 grammar 编排结果，避免只有最终文本没有决策依据

字段：

| 字段 | 说明 |
|---|---|
| `decision_id` | 决策唯一标识 |
| `turn_id` | 所属日间轮次 |
| `user_id` | 用户标识 |
| `trigger` | `proactive / manual_opt_in / review_surface` |
| `teaching_window` | 当前是否适合介入的结构化判断 |
| `candidate_ids` | Top-K 候选 grammar 点 |
| `selected_candidate_id` | 最终选中的 grammar 点 |
| `surfacing_level` | `silent_bias / micro_recast / soft_notice / full_card / none` |
| `interruption_cost` | 对当前对话打断成本 |
| `transfer_value` | 迁移价值 |
| `memory_need_score` | 来自 grammar memory 的紧迫度 |
| `anchor_id` | 绑定的 active anchor |
| `reason_codes` | 选择原因摘要 |
| `created_at` | 创建时间 |

来源：

- 代码现状：`GrammarTeachingOrchestrator.evaluate()` 的产物没有独立落盘
- 文档要求：`grammar_teaching_orchestrator_prd_taskbook.md:338-396`

### 3.8 `KnowledgeAssetRecord`

用途：

- 表示 K1-K4 卡片、夜间 review 资产、词资产等“教学资产”
- 与 learning state 分离

字段：

| 字段 | 说明 |
|---|---|
| `asset_id` | 资产唯一标识 |
| `asset_type` | `knowledge_card / word_entry / review_card / expression_upgrade` |
| `mode` | 若为 knowledge card，则为 `K1 / K2 / K3 / K4` |
| `user_id` | 用户标识 |
| `source_turn_id` | 来源轮次 |
| `source_anchor_id` | 来源场景 |
| `source_fact_ids` | 来源事实，可选 |
| `source_grammar_point_ids` | 来源 grammar 点 |
| `content_summary` | 资产摘要 |
| `payload_ref` | 指向详细结构化内容 |
| `created_at` | 创建时间 |

说明：

- 资产不是记忆状态；它是被引用、被回带、被夜间复盘的材料

### 3.9 `ReviewCueRecord`

用途：

- 统一表达 future review / rebind / recall 入口

字段：

| 字段 | 说明 |
|---|---|
| `review_cue_id` | cue 唯一标识 |
| `user_id` | 用户标识 |
| `cue_type` | `same_day_follow_on / night_wrapup / morning_recall / similar_scene / manual_learning_entry` |
| `target_kind` | `anchor / memory_fact / grammar_learning / knowledge_asset` |
| `target_id` | 目标记录 id |
| `due_at` | 计划触发时间 |
| `priority` | 优先级 |
| `reason` | 触发原因 |
| `status` | `pending / consumed / skipped / expired` |
| `created_at` | 创建时间 |
| `updated_at` | 更新时间 |

来源：

- 文档要求：`grammar_teaching_orchestrator_prd_taskbook.md:397-413, 520-523`
- 代码现状：尚无统一对象，属 future-vision

---

## 4. Migration Slices

迁移顺序按“先冻结 truth，再迁最硬状态，再迁最依赖状态，再迁资产层”排列。

### Slice 0: 迁移定义冻结

先做什么：

- 冻结 source-of-truth map
- 冻结 canonical schema
- 冻结 invariants 与 non-goals

为什么先做：

- 当前最大风险不是代码量，而是把文档愿景误当成现有行为，或者把现有行为里的临时实现误当成未来架构

依赖：

- 无

### Slice 1: DayCapture Core Migration

先做什么：

- 明确哪些对象是 canonical state，哪些只是派生视图
- 将 `message history / frontier / anchors / memory facts / grammar learning` 的读写边界文档化
- 只迁日间主链的状态机与生成输入包
- 只包含 `event frame -> route decision -> frontier update -> event-anchor-backed memory pack -> daycapture response`
- 该 slice 只冻结 `SessionFrontierRecord / EventAnchorRecord / DayCaptureTurnRecord` 三类主记录，不提前冻结 `MemoryFactRecord` 的主链职责

为什么第二个做：

- 旧系统的 source of truth 目前分散在 `SessionStore + frontier trace + repos + prompts`
- 不先收边界，就会在 CrewAI 里重复制造隐式状态
- 它也是主路权与 anti-hijack 的承载层；Grammar、morning、night 都依赖它的输出状态

说明：

- 当前执行计划将首个 vertical slice 明确收敛为 `DayCapture Core Migration`
- 原 `State Boundary Extraction` 不再作为独立 slice 推进，而是作为本 slice 内必须先完成的合同收紧工作
- 后续 review / revise 循环应以此为唯一当前阶段定义

依赖：

- Slice 0

### Slice 2: Life-Memory Consolidation

先做什么：

- 明确 `EventAnchorRecord` 与 `MemoryFactRecord` 的并存合同
- 定义各自写入时机、检索时机、冲突处理

为什么此时做：

- Morning 和 night 都要读取长期生活记录
- 但在 DayCapture Core 未稳定前，不应先做全局 recall

依赖：

- Slice 2

### Slice 3: Grammar Orchestration Migration

先做什么：

- 迁 `candidate retrieval -> teaching selector -> surfacing planner -> grammar learning update`
- 不先碰 full prompt，只迁决策输入输出与状态更新

为什么放在 DayCapture 之后：

- Grammar 读 DayCapture 的 active anchor、next move、saturation、coverage
- 若主链状态没冻结，Grammar 会被迫重新猜测上下文

依赖：

- Slice 2
- Slice 3 的 anchor / life-memory 读取合同

### Slice 4: Morning Recall / Bridge Migration

先做什么：

- 迁 `morning candidate selection -> greeting -> transition bridge`
- 明确 morning 读取哪些 life-memory 和 learning-memory

为什么不是更早：

- 它依赖稳定的长期 life-memory 与可消费的 day entrypoint
- 先迁 morning 容易把临时 recall 逻辑固化成错误 source of truth

依赖：

- Slice 2
- Slice 3

### Slice 5: Night Wrap-up / Review Rebind Migration

先做什么：

- 迁 diary input pack、night context summary、review cue creation
- 明确夜间是否消费 grammar learning changes、anchors、memory facts、knowledge assets

为什么最后迁主功能：

- 它是白天系统的收束面，天然依赖前面所有记录都已稳定

依赖：

- Slice 2
- Slice 3
- Slice 4

### Slice 6: Asset Layer Migration

先做什么：

- 迁 K1-K4 knowledge assets、word assets、expression upgrades 的结构化资产层

为什么晚于状态层：

- 资产不是 source of truth
- 先迁资产容易掩盖状态设计不清的问题

依赖：

- Slice 4
- Slice 5

### Slice 7: Evaluation and Mismatch Closure

先做什么：

- 把 code-truth 与 doc-truth 的冲突点逐项决议
- 建立回归 checklist：主路权、anti-hijack、grammar cooldown、morning bridge、night reconstruction

为什么必须单列：

- 迁移最容易发生“看起来都对，但系统行为权重变了”

依赖：

- 所有前置 slices

---

## 5. Open Questions

这里只列影响架构的高风险歧义，不列实现细节问题。

1. `EventAnchorRecord` 和 `MemoryFactRecord` 最终是并存双模，还是一主一辅。
   当前代码两者都在写，文档没有明确 canonical hierarchy。这个决策会直接影响 retrieval contract、morning selection、night reconstruction、review scheduling。

2. `SessionStore` 在迁移后是 canonical history，还是仅作 audit log。
   当前系统仍高度依赖 `dateKey::stage` 的消息历史，见 `src/online/session/sessionStore.ts:7-46`，但文档明显希望 frontier/state 成为主组织单位。若不先决策，会导致 Flow 和 repo 重复持有真相。

3. Grammar 的 `status` 枚举是否以代码为准还是以文档为准。
   代码已有 `seen / taught / practiced / mastered / dormant` 的语义痕迹，repo 创建默认较轻；文档也提到 `seen / taught / practiced / stable` 等表述。需要统一枚举，否则 learning state 无法稳定迁移。

4. Night wrap-up 的 canonical 输入包到底包含哪些记录。
   当前夜间主要读 day history、today cards、today words，见 `src/online/routes/nightWrapupRoutes.ts:31-64, 92-103`。文档又希望它成为 review/rebind planner 的正式 surface。若不定义 canonical input pack，夜间逻辑会持续漂移。

5. Morning recall 是否允许直接从知识资产合成 synthetic anchor。
   当前 `MorningWakeAgent` 在没有真实 recent anchor 时，会从 word/knowledge 构造 synthetic anchor，见 `src/online/agents/MorningWakeAgent.ts:170-287, 329-335`。这能增强 recall 覆盖，但会把“真实生活片段”与“教学资产片段”混在同一选择池。需要明确这是不是产品有意为之。

6. Long-term thread 是否在本次迁移中进入 canonical schema。
   文档把 thread anchor 和合法调用条件写得很清楚，见 `event_frontier_manager_prd_and_optimization_brief.md:112-119, 348-366`；代码只有局部字段与弱语义。若本次不纳入，schema 应保留扩展位但不强行实现。

7. CrewAI 中哪些东西是 agent，哪些东西必须保持为 deterministic service/tool。
   这不是实现偏好问题，而是架构边界问题。`frontier update / repo merge / cooldown / review schedule` 这类逻辑如果被迁成纯 prompt agent，会直接破坏保真约束。

8. 第一个 vertical slice 是否允许引入 `MemoryFactRecord` 的只写不读版本。
   当前建议是不纳入该 slice 的 canonical contract，避免在 `EventAnchorRecord` 与 `MemoryFactRecord` 的并存边界未决时提前锁死主链。

9. `FlowStateRepo` 是否需要实体化为独立模块。
   在当前阶段，若保留该名称，也只能表示 request-scoped 临时态或可重建缓存，不得成为新的持久化真相层；若执行层仍感到语义模糊，应推迟该模块名，直接以内存对象表示 flow context。

---

## 6. 迁移判定结论

当前最稳的迁移判断是：

- 旧项目的真正 source of truth 不是 prompt，而是 `Orchestrator + DayCapture frontier state + life-memory repos + grammar-learning repo + stage continuity glue`
- 文档库并不是“另一个理想系统”，而是对上述系统已经显现出的产品结构做了更清晰的命名和边界化
- CrewAI 重写应先迁移状态和编排合同，再迁移生成逻辑
- 初期不应把系统抽象成许多彼此自治的 agent，而应保留中心编排与受控介入结构

这份定义文档应作为后续 CrewAI 迁移的冻结输入，而不是再从 prompt 或 UI 层重新倒推架构。
