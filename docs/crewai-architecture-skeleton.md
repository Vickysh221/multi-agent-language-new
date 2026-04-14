# CrewAI 架构骨架

## 0. 设计范围

本文件基于已确认的迁移定义，给出 CrewAI 版本的架构骨架。

当前范围只覆盖第一个 vertical slice：

- DayCapture
- Event Frontier
- EventAnchor-backed minimal life-memory support

当前明确不展开：

- Grammar Teaching Orchestrator 的完整实现
- K1-K4 Knowledge Asset 全量迁移
- Morning / Night 全量闭环
- 全部 prompt 细化

设计目标：

- 优先保证结构可验证
- 优先保证 source-of-truth 清晰
- 优先保证状态边界稳定
- 不为“功能覆盖面”牺牲架构可测性

相关迁移定义见 [crewai-rewrite-migration-definition.md](/Users/vickyshou/Documents/trae_projects/language-crewai/docs/crewai-rewrite-migration-definition.md)。

---

## 1. 模块边界图

### 1.1 系统骨架

```text
User Turn
  ↓
FastAPI API Layer
  ↓
DayCaptureFlowRunner
  ↓
CrewAI Flow
  ├─ ingest_turn
  ├─ parse_event_frame
  ├─ route_anchor
  ├─ update_frontier
  ├─ retrieve_life_memory_pack
  ├─ generate_daycapture_reply
  ├─ persist_turn_outputs
  └─ emit_response
  ↓
Response DTO
```

### 1.2 内部分层

```text
API / Adapter Layer
  - request parsing
  - response shaping
  - no domain decision

Flow Layer
  - stage orchestration
  - state handoff between stages
  - failure policy / retry boundary

Agent Layer
  - LLM-backed bounded responsibilities
  - no canonical persistence ownership
  - no direct mutation of global state

Tool Layer
  - deterministic derivation
  - extraction helpers
  - retrieval assembly
  - formatting / guards

Repo Layer
  - source-of-truth reads/writes
  - merge policy
  - validation at persistence boundary

State Layer
  - Pydantic canonical records
  - flow state
  - persisted records
```

### 1.3 首个 vertical slice 的模块边界

```text
DayCaptureFlowRunner
  ├─ TurnRecordRepo
  ├─ FrontierRepo
  ├─ EventAnchorRepo
  ├─ EventFrameTool
  ├─ AnchorRoutingTool
  ├─ FrontierUpdateTool
  ├─ LifeMemoryRetrievalTool
  └─ DayCaptureAgent
```

边界原则：

- `Flow` 拥有编排权
- `Repo` 拥有持久化真相
- `Tool` 拥有确定性转换与聚合
- `Agent` 只负责有限生成与判断，不直接拥有 canonical state
- `EventAnchorRepo` 是唯一 anchor 持有者；`FrontierRepo` 只保存 frontier ids，不嵌套保存完整 anchor

---

## 2. Flow 阶段定义

## 2.1 `ingest_turn`

输入：

- `user_id`
- `date_key`
- `stage=daytime-capture`
- `user_message`
- 可选 request metadata

输出：

- `FlowContext`
- `IncomingTurn`

职责：

- 归一化输入
- 生成 `turn_id`
- 读取该用户当天的 frontier 和最近必要记录
- 建立本轮运行上下文

说明：

- `FlowContext` 是 request-scoped 临时态
- 当前阶段不把 `FlowStateRepo` 作为新的持久层模块引入
- `FlowContext` 必须可由 persisted canonical records 重建

约束：

- 不能在此阶段做语义推断
- 不能在此阶段决定回答内容

## 2.2 `parse_event_frame`

输入：

- `IncomingTurn`
- 最少必要的局部上下文

输出：

- `EventFrameDraft`

职责：

- 从本轮用户表达中提取 action / people / place / time / feeling / purpose / outcome 的弱结构
- 产出供 router 使用的 event frame

结构优先级：

- 先保证结构字段可判空
- 暂不追求复杂深语义

## 2.3 `route_anchor`

输入：

- `EventFrameDraft`
- 当前 `SessionFrontierRecord`
- 最近必要 turn signals

输出：

- `AnchorRouteDecision`

职责：

- 判断本轮对当前事件结构的动作：
  - `CONTINUE`
  - `BRANCH`
  - `SHIFT_UP`
  - `REOPEN`
  - `CLOSE`
  - `META`

约束：

- 这是 deterministic contract
- 不应交给开放式 agent 自由生成

## 2.4 `update_frontier`

输入：

- `AnchorRouteDecision`
- `EventFrameDraft`
- 当前 `SessionFrontierRecord`

输出：

- `FrontierUpdateResult`
- `ActiveAnchorView`
- `NextMove`

职责：

- 更新 active anchor
- 维护 parked / revisit queues
- 计算 coverage / saturation
- 产生供生成层消费的 `next_move`

约束：

- 这是首个 vertical slice 的核心 source-of-truth 更新点
- 必须以 repo + deterministic tool 落地

## 2.5 `retrieve_life_memory_pack`

输入：

- `ActiveAnchorView`
- `NextMove`
- 最近 anchors

输出：

- `LifeMemoryPack`

职责：

- 按 anti-hijack 规则装配最小 memory pack
- 优先当前 active anchor
- 最多只携带极少量相关支持信息

目标：

- 为 DayCapture 提供“足够理解当前片段”的背景
- 不把生成上下文重新变成长 history dump

边界约束：

- 首个 vertical slice 中，`LifeMemoryPack` 只依赖 `EventAnchorRecord`
- 不读取 `MemoryFactRecord`
- 不在本 slice 中承担 life-memory consolidation 职责

## 2.6 `generate_daycapture_reply`

输入：

- `IncomingTurn`
- `ActiveAnchorView`
- `NextMove`
- `LifeMemoryPack`

输出：

- `DayCaptureReplyDraft`

职责：

- 生成本轮主响应
- 严格服从 DayCapture 主路权
- 承接当前片段，不做显性教学

约束：

- 1 个主 agent 即可
- 不在首个 vertical slice 中接入 Grammar agent

## 2.7 `persist_turn_outputs`

输入：

- `EventFrameDraft`
- `AnchorRouteDecision`
- `FrontierUpdateResult`
- `DayCaptureReplyDraft`

输出：

- 持久化后的 `DayCaptureTurnRecord`
- 更新后的 `SessionFrontierRecord`
- 新增或更新的 `EventAnchorRecord`

职责：

- 统一落盘
- 保证同一轮的状态写入有确定顺序

写入顺序建议：

1. `EventAnchorRecord`
2. `SessionFrontierRecord`
3. `DayCaptureTurnRecord`

## 2.8 `emit_response`

输入：

- 已持久化状态
- `DayCaptureReplyDraft`

输出：

- API response DTO

职责：

- 把结构化调试信息、主响应和最小状态摘要返回给调用方

---

## 3. Agent 职责定义

当前 vertical slice 只保留一个真正必需的 LLM agent。

## 3.1 `DayCaptureAgent`

类型：

- LLM-backed conversational agent

职责：

- 承接用户刚刚说的内容
- 以当前 active anchor 为前景组织回复
- 基于 `next_move` 决定是继续、轻收束还是轻转场
- 参考 `LifeMemoryPack` 中最多极少量支持信息，但不得被其 hijack

明确不负责：

- 不负责更新 frontier
- 不负责决定 route action
- 不负责持久化 life memory
- 不负责 grammar teaching
- 不负责 review scheduling

输入合同：

- 只读以下结构化输入：
  - `IncomingTurn`
  - `ActiveAnchorView`
  - `NextMove`
  - `LifeMemoryPack`

输出合同：

- `DayCaptureReplyDraft`

首个 slice 内的设计判断：

- 不引入独立 Grammar agent
- 不引入独立 Knowledge agent
- 不引入多 agent 协商

原因：

- 当前 vertical slice 的目标是验证 DayCapture 主链和状态边界
- 若一开始就并行引入多个 agent，会模糊主路权和 source-of-truth

---

## 4. Tool / Repo / State 分层

## 4.1 Tool 层

### `EventFrameTool`

职责：

- 把用户文本转成 `EventFrameDraft`

性质：

- deterministic-first
- 可内部调用受约束 extractor，但对外必须输出固定 schema

边界：

- 允许使用受约束 extractor 辅助抽取候选字段
- 不允许在此工具内直接决定 `AnchorRouteDecision`
- 输出必须经过 schema 校验与字段归一化

### `AnchorRoutingTool`

职责：

- 根据当前 frontier 和 event frame 产出 `AnchorRouteDecision`

性质：

- deterministic
- 规则优先

边界：

- 当前 slice 中不允许 LLM 参与 route action 判定

### `FrontierUpdateTool`

职责：

- 更新 frontier
- 计算 coverage / saturation
- 生成 `NextMove`

性质：

- deterministic

边界：

- 当前 slice 中不允许 LLM 参与 frontier 更新、coverage 计算或 saturation 计算

### `LifeMemoryRetrievalTool`

职责：

- 基于 active anchor 组装 `LifeMemoryPack`

性质：

- deterministic selection
- 严格 anti-hijack

边界：

- 当前 slice 中不允许 LLM 参与 supporting anchor 选择
- 不得自由读取最近消息历史作为检索主输入
- 只允许读取：
  - 当前 `active_anchor_id`
  - `parked_anchor_ids / revisit_anchor_ids` 对应的少量 anchor
  - 当前 turn 本身

## 4.2 Repo 层

### `FrontierRepo`

职责：

- 读写 `SessionFrontierRecord`

边界：

- 只保存 `active_anchor_id / parked_anchor_ids / revisit_anchor_ids` 等 frontier 组织状态
- 不嵌套持有 `EventAnchorRecord`

### `EventAnchorRepo`

职责：

- 读写 `EventAnchorRecord`
- 拥有 anchor merge policy

边界：

- 是 `EventAnchorRecord` 的唯一 canonical 持有者
- 任何完整 anchor 内容都必须从此 repo 读取

### `TurnRecordRepo`

职责：

- 读写 `DayCaptureTurnRecord`
- 服务 replay、debug、contract tests

## 4.3 State 层

State 分三类：

1. `request-scoped flow state`
   - 单轮执行中流转
2. `session-scoped state`
   - frontier、day continuity
3. `longer-lived records`
   - anchors、turn records

说明：

- `FlowContext` 只是 request-scoped 临时态，不是新的持久化真相
- `MemoryFactRecord` 故意不纳入首个 vertical slice 的 state contract

---

## 5. Pydantic Schema 草案

以下是首个 vertical slice 需要的最小 schema 集。

## 5.1 Request / Flow

### `IncomingTurn`

字段：

- `turn_id: str`
- `user_id: str`
- `date_key: str`
- `stage: Literal["daytime-capture"]`
- `message_id: str`
- `user_text: str`
- `created_at: datetime`
- `request_meta: dict[str, Any] | None`

### `FlowContext`

字段：

- `user_id: str`
- `date_key: str`
- `stage: Literal["daytime-capture"]`
- `frontier: SessionFrontierRecord | None`
- `recent_turns: list[DayCaptureTurnRecord]`
- `recent_anchors: list[EventAnchorRecord]`

## 5.2 Event / Frontier

### `EventFrameDraft`

字段：

- `utterance: str`
- `action: str | None`
- `people: list[str]`
- `place: str | None`
- `time: str | None`
- `feeling: list[str]`
- `purpose: str | None`
- `outcome: str | None`
- `focus_tail: str | None`
- `branch_candidate_action: str | None`
- `confidence: float`

### `AnchorRouteDecision`

字段：

- `action: Literal["CONTINUE", "BRANCH", "SHIFT_UP", "REOPEN", "CLOSE", "META"]`
- `target_anchor_id: str | None`
- `relation_to_prev: Literal["after", "before", "because", "contrast", "continuation"] | None`
- `reason: str`

### `NextMove`

字段：

- `type: Literal["continue", "soft_close", "pivot", "reopen"]`
- `reason: str`
- `target_anchor_id: str | None`

### `ActiveAnchorView`

字段：

- `anchor_id: str | None`
- `title: str | None`
- `summary: str | None`
- `coverage_score: float | None`
- `saturation_score: float | None`
- `follow_up_count: int | None`
- `status: str | None`

### `SessionFrontierRecord`

字段：

- `frontier_id: str`
- `user_id: str`
- `date_key: str`
- `stage: Literal["daytime-capture"]`
- `active_anchor_id: str | None`
- `parked_anchor_ids: list[str]`
- `revisit_anchor_ids: list[str]`
- `target_coverage_count: int`
- `turn_index: int`
- `updated_at: datetime`

边界：

- 不嵌套保存 `EventAnchorRecord`
- 若需要完整 anchor 内容，必须经由 `EventAnchorRepo` 二次读取

### `FrontierUpdateResult`

字段：

- `frontier: SessionFrontierRecord`
- `active_anchor_id: str | None`
- `next_move: NextMove`
- `mutated_anchor_ids: list[str]`

## 5.3 EventAnchor-backed Minimal Life Memory

### `EventAnchorRecord`

字段：

- `anchor_id: str`
- `user_id: str`
- `scope: Literal["moment", "episode", "thread"]`
- `anchor_date: str`
- `title: str`
- `summary: str`
- `relation_to_prev: str | None`
- `parent_anchor_id: str | None`
- `linked_thread_ids: list[str]`
- `slots: EventAnchorSlots`
- `entities: EventAnchorEntities`
- `tags: list[str]`
- `source_refs: list[SourceRef]`
- `coverage_score: float`
- `saturation_score: float`
- `salience_score: float`
- `reusability_score: float`
- `follow_up_count: int`
- `probe_budget_remaining: int`
- `recall_count: int`
- `linked_knowledge_ids: list[str]`
- `linked_word_ids: list[str]`
- `linked_grammar_point_ids: list[str]`
- `status: Literal["active", "parked", "revisitable", "closed", "archived"]`
- `created_at: datetime`
- `updated_at: datetime`

### `EventAnchorSlots`

字段：

- `action: str | None`
- `people: list[str]`
- `place: str | None`
- `time: str | None`
- `feeling: list[str]`
- `purpose: str | None`
- `outcome: str | None`

### `EventAnchorEntities`

字段：

- `people: list[str]`
- `places: list[str]`
- `objects: list[str]`
- `activities: list[str]`

### `SourceRef`

字段：

- `source_type: Literal["message", "diary", "knowledge", "word"]`
- `source_id: str`
- `stage: str | None`
- `excerpt: str | None`
- `created_at: datetime`

### `LifeMemoryPack`

字段：

- `active_anchor: EventAnchorRecord | None`
- `supporting_anchor: EventAnchorRecord | None`
- `recent_turn_quotes: list[str]`
- `retrieval_reason_codes: list[str]`

约束：

- 首个 slice 中：
  - `active_anchor` 必须优先
  - `supporting_anchor` 至多 1 条
  - `recent_turn_quotes` 至多 1 条
  - `recent_turn_quotes` 只能来自：
    - 当前 `IncomingTurn.user_text` 的截断片段，或
    - 当前 `active_anchor.source_refs` 中与 active anchor 直接对应的一条 `excerpt`
  - `recent_turn_quotes` 只有在 `active_anchor.summary` 仍不足以支撑自然承接时才允许注入
  - `recent_turn_quotes` 只能作为受限 support，不能替代 `active_anchor` 成为生成输入的前景组织单位
  - 不允许基于“最近几轮消息历史”做开放式 quote 检索

## 5.4 Generation / Persisted Turn

### `DayCaptureReplyDraft`

字段：

- `reply_text: str`
- `references_active_anchor: bool`
- `question_count: int`
- `used_memory_pack_items: list[str]`

### `DayCaptureTurnRecord`

字段：

- `turn_id: str`
- `user_id: str`
- `date_key: str`
- `stage: Literal["daytime-capture"]`
- `user_message_id: str`
- `agent_message_id: str`
- `user_text: str`
- `agent_text: str`
- `event_frame: EventFrameDraft`
- `route_decision: AnchorRouteDecision`
- `active_anchor_id: str | None`
- `next_move: NextMove`
- `life_memory_pack: LifeMemoryPack`
- `created_at: datetime`

---

## 6. Contract Tests 列表

这些 tests 不是功能全量测试，而是架构合同测试。

## 6.1 Flow / State 合同

1. `test_ingest_turn_creates_turn_id_and_context`
   - 保证每轮有稳定 `turn_id`
   - 保证能正确读取当日 frontier

2. `test_parse_event_frame_returns_schema_even_when_sparse`
   - 即使输入很短，仍返回结构完整的 `EventFrameDraft`

3. `test_route_anchor_returns_known_action_enum_only`
   - 保证 route action 不会漂移出合同枚举

4. `test_update_frontier_is_source_of_truth_for_active_anchor`
   - frontier 更新后，active anchor 的真相只能来自 `FrontierUpdateResult`

5. `test_persist_turn_outputs_writes_records_in_consistent_order`
   - 防止 turn 已写但 frontier 未写，或 anchor 更新丢失

## 6.2 DayCapture 主路权合同

6. `test_daycapture_reply_is_generated_after_frontier_update`
   - 保证主响应基于更新后的 active anchor

7. `test_daycapture_reply_does_not_require_grammar_stage`
   - 保证 vertical slice 可独立运行，不依赖 grammar 子系统

8. `test_daycapture_reply_references_current_active_anchor_when_available`
   - 保证主回复优先当前片段

## 6.3 Anti-hijack 合同

9. `test_life_memory_pack_prioritizes_active_anchor_over_older_supporting_memory`
   - 当前 anchor 永远优先于旧记忆

10. `test_life_memory_pack_limits_supporting_items`
   - supporting anchor 数量受限
   - `recent_turn_quotes` 数量上限为 1

11. `test_old_memory_cannot_replace_active_anchor_in_generation_input`
   - 防止 retrieval pack 直接覆盖 active anchor

12. `test_recent_turn_quote_is_only_injected_under_legal_conditions`
   - quote 只能来自当前 turn 或当前 active anchor source ref
   - quote 只能作为受限 support
   - quote 不能把系统重新带回 message-history 驱动

## 6.4 Event Frontier 合同

13. `test_branch_action_parks_previous_active_anchor`
14. `test_reopen_action_reactivates_target_anchor`
15. `test_close_action_moves_anchor_to_revisit_queue`
16. `test_saturation_can_trigger_soft_close_or_pivot`
17. `test_coverage_and_saturation_are_computed_on_update`

## 6.5 EventAnchor-backed Life Memory 合同

18. `test_event_anchor_repo_merges_same_day_same_scene_candidates`
19. `test_event_anchor_repo_is_only_anchor_source_of_truth`
20. `test_frontier_record_contains_anchor_ids_only`
21. `test_turn_record_contains_event_frame_route_and_memory_pack`

## 6.6 Replay / Debug 合同

22. `test_turn_record_can_replay_minimum_daycapture_decision_path`
23. `test_frontier_snapshot_and_turn_record_remain_consistent`

---

## 7. 第一个 Vertical Slice 的实现计划

目标：

- 跑通 `DayCapture + Event Frontier + EventAnchor-backed minimal life-memory support`
- 不接 Grammar
- 不接 Morning / Night 主功能
- 可通过 contract tests 验证结构正确

## 7.1 Slice 成果定义

完成标准：

- 可以处理一条日间用户输入
- 可以生成结构化 `EventFrameDraft`
- 可以更新 `SessionFrontierRecord`
- 可以写入或更新 `EventAnchorRecord`
- 可以生成一个 DayCapture 主回复
- 可以保存 `DayCaptureTurnRecord`
- 可以通过上述 contract tests 的首批核心用例

## 7.2 实现步骤

### Step 1: 固化首批 Pydantic schema

先做：

- `IncomingTurn`
- `EventFrameDraft`
- `AnchorRouteDecision`
- `NextMove`
- `EventAnchorRecord`
- `SessionFrontierRecord`
- `LifeMemoryPack`
- `DayCaptureReplyDraft`
- `DayCaptureTurnRecord`

原因：

- 没有 schema，后面每层边界都会漂

### Step 2: 建 repo 接口，不先做复杂存储

先做：

- `FrontierRepo`
- `EventAnchorRepo`
- `TurnRecordRepo`

策略：

- 先用最小本地持久化或内存适配
- 重点是接口合同，不是存储技术

### Step 3: 落 deterministic tools

先做：

- `EventFrameTool`
- `AnchorRoutingTool`
- `FrontierUpdateTool`
- `LifeMemoryRetrievalTool`

原因：

- 这些是 vertical slice 的结构核心
- 不应由 prompt 或 agent 自由发挥

### Step 4: 接一个 `DayCaptureAgent`

先做：

- 只让 agent 读取结构化输入并输出 `DayCaptureReplyDraft`

约束：

- 不接 Grammar
- 不接 Knowledge
- 不接多 agent 互调

### Step 5: 组一个单一 `DayCaptureFlow`

阶段：

1. ingest
2. parse frame
3. route
4. update frontier
5. retrieve memory pack
6. generate reply
7. persist
8. emit

### Step 6: 写 contract tests

顺序：

1. state 合同
2. frontier 合同
3. anti-hijack 合同
4. generation 合同

### Step 7: 只做一个 API entrypoint

建议：

- `/api/chat/round`

返回：

- `reply_text`
- `turn_id`
- `active_anchor_id`
- `next_move`
- `debug_summary`

## 7.3 首个 slice 暂不做的内容

- grammar decision
- grammar cooldown
- knowledge card generation
- morning bridge
- night wrap-up
- review scheduling
- complex long-term thread recall
- `MemoryFactRecord` 的抽取、merge、检索与其和 `EventAnchorRecord` 的并存合同

## 7.4 当前仍保留为 open design question 的点

- 是否需要显式命名 `FlowStateRepo`
  - 当前答案：不作为新持久层默认落地
  - 当前处理：仅保留 request-scoped `FlowContext`
  - 若后续仍需引入 `FlowStateRepo`，必须先在迁移定义中冻结其“可重建缓存而非 canonical persisted record”的定位

## 7.5 为什么这是正确的第一个 slice

- 它验证了主路权是否稳定
- 它验证了 source-of-truth 是否从消息历史转向状态对象
- 它验证了 anti-hijack 是否可以被结构化实现
- 它为 Grammar、Morning、Night 留下稳定输入面

如果这个 slice 不稳，后续接入 Grammar 和 review surfaces 只会把旧系统的问题搬进 CrewAI。

---

## 8. 当前架构判断

基于迁移定义，CrewAI 版本的首个可实施骨架应该是：

- 一个中心化 `DayCaptureFlow`
- 一个 LLM `DayCaptureAgent`
- 四个 deterministic tools
- 三类 canonical persisted records
- 一组 contract tests

而不是：

- 一开始就做多 agent 协商
- 一开始就把 Grammar / Morning / Night 全量迁完
- 一开始就用 prompt 代替状态机

这个骨架的价值不在于覆盖更多功能，而在于先把最难出错的结构固定住。
