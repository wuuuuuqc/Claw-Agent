# Claw Agent V1 系统架构说明
版本：v0.2
状态：实现前基线
最近更新：2026-04-15
读者：产品 / 架构 / 实现评审

## 目录

- 1. 文档目的
- 2. 与其他文档的关系
- 3. 架构原则
- 4. 代码库落点与模块边界
- 5. 运行时职责划分
- 6. 任务类型扩展合同
- 7. 核心数据与对象合同
- 8. 状态机与审批模型
- 9. 事件协议与 API 面
- 10. 已解决的实现前决策
- 11. 当前非目标

## 1. 文档目的

本文档负责把 `docs/specs/claw-agent-v1-spec.md` 中已经锁定的产品方向，桥接成可落地的系统设计基线。

它重点回答以下问题：

- 代码应优先落在哪些目录与模块
- Web、API、Runtime、Tool、Storage 各自的职责边界是什么
- `repo_insight` 与 `rag_qa` 作为任务类型扩展时，需要满足哪些最小合同
- Task、Approval、Event、Tool、Wiki 等核心对象应如何最小落模
- SSE、任务回放、审批流与 wiki 建议流如何连成一条实现链路
- 工作台创建任务时，Router、RepoSource 规范化与手动任务类型选择如何配合

本文档不改变 V1 产品范围，也不替代产品规格。
产品边界、非目标范围与验收目标仍以 `docs/specs/claw-agent-v1-spec.md` 为准。

## 2. 与其他文档的关系

当前相关文档分工如下：

- 产品事实源：`docs/specs/claw-agent-v1-spec.md`
- 仓库入口地图：`AGENTS.md`
- 仓库级 Harness 设计：`docs/architecture/repo-harness-architecture.md`
- 本文档：系统设计桥接与实现前架构基线
- 运行时与 API 合同：`docs/architecture/claw-agent-v1-runtime-and-api-contract.md`
- 配套实施顺序：`docs/plans/claw-agent-v1-implementation-plan.md`

本文档用于细化 SPEC 第 10、15、16、17、20、22 章中与实现直接相关的设计问题。
只要不改变 V1 产品边界，就允许本文档把 SPEC 中仍然开放的实现细节收敛成当前默认基线。

## 3. 架构原则

在开始实现前，默认采用以下架构原则：

- 单用户、自托管优先，不为多租户或团队协作预留复杂抽象
- 先形成一个共享后端代码库，再按入口拆 API 进程与 worker 进程
- 任务类型扩展优先于工具堆叠，工具只服务于任务链路
- 先做 `repo_insight` 纵向切片，再补 `rag_qa`
- 先定义合同，再创建目录和脚手架
- 运行时编排优先用 LangGraph 承载，但领域对象、状态机语义和 API / 事件合同保持框架无关
- 模型、工具、Prompt 与结构化输出优先复用 LangChain 抽象，而不是散落在手写适配中
- 前端只负责展示、输入、确认与回放，不直接承载规划和工具执行逻辑
- 后端以事件流而不是临时状态拼接驱动工作台与任务详情页
- 对仓库、工具、审批和 wiki 写入的边界采用显式约束，而不是依赖实现时自觉

## 4. 代码库落点与模块边界

### 4.1 顶层代码落点

V1 初始实现建议只落两个真实代码根：

- `apps/web/`
- `services/backend/`

`packages/` 目录暂不在第一阶段默认创建。
跨语言共享合同优先由后端 schema 生成或导出，而不是先发明一个额外共享包。

### 4.2 `apps/web/` 的职责

`apps/web/` 负责：

- Workspace 列表页与工作台界面
- 任务计划确认、审批交互与 wiki 建议展示
- 任务详情页中的生命周期回放
- wiki 页面浏览、编辑与历史查看
- 工具配置页与连通性测试入口
- SSE 事件消费与前端状态整合

`apps/web/` 不负责：

- 任务类型路由判断
- Planner / Executor 逻辑
- 工具调用
- 仓库快照读取
- 风险策略判断

### 4.3 `services/backend/` 的内部模块边界

`services/backend/` 采用一个代码库、两个运行入口的结构：

- API 入口：FastAPI，负责 HTTP、SSE、资源 CRUD 和审批/确认入口
- Worker 入口：后台任务执行，负责 Router、Planner、Executor 与工具调用

后端内部至少拆成以下模块：

- `api`：HTTP/SSE 路由、请求鉴权、DTO 与 schema 暴露
- `application`：workspace、task、wiki、tool、repo_source 的应用服务
- `runtime`：Task Router、Planner、Executor、任务状态推进，以及 LangGraph graph / node 编排骨架
- `task_types`：`repo_insight` 与 `rag_qa` 的任务类型定义
- `instructions`：运行时 instruction assets，不与 repo-local skills 混名
- `tools`：Tool Registry、MCP / 本地工具适配、连通性测试，以及对 LangChain tool 抽象的封装
- `repo_read`：公开 Git 仓库只读快照与文件读取能力
- `knowledge`：wiki 建议生成、确认后写入与 revision 记录
- `risk`：动作风险 / 数据风险判断与审批决策
- `events`：任务事件持久化、排序、回放与 SSE 分发
- `storage`：数据库模型、仓储与事务边界

## 5. 运行时职责划分

### 5.1 API 入口

API 入口负责：

- 用户进入工作空间后的资源访问
- 创建任务、查询任务、确认计划、处理审批
- 返回任务详情、回放事件和 wiki 状态
- 暴露 SSE 实时流

API 入口不直接运行 Planner 或 Executor，只触发后台任务并提供受控交互面。

### 5.2 Worker / Runtime 入口

Worker 入口负责：

- 读取任务记录并推进状态机
- 运行 Task Router、Planner、Executor
- 在每个关键节点产出事件
- 进入 Risk Policy 并创建 ApprovalRequest
- 在执行结束后触发 Knowledge Sink

### 5.3 Router / Planner / Executor 的 ownership

- Task Router 只负责任务类型判定，不负责生成结果
- Planner 只负责显式计划产出，不执行工具动作
- Executor 只在计划已确认后工作，不悄悄改变任务意图
- Knowledge Sink 只在已有内部结果后决定是否生成 wiki 建议
- Risk Policy 只判断动作是否允许、审批或拒绝，不替代 Planner 和 Executor

## 6. 任务类型扩展合同

每个任务类型在实现中都必须提供一个 `TaskTypeDefinition`，至少包含：

- `key`：任务类型唯一标识
- `display_name`
- `input_schema`
- `plan_schema`
- `result_schema`
- `context_loaders`
- `allowed_tools`
- `approval_kinds`
- `knowledge_policy`
- `planner_instruction_asset`
- `executor_instruction_asset`

V1 中默认只实现两个任务类型：

- `repo_insight`
- `rag_qa`

### 6.0 任务创建与路由合同

V1 默认采用“用户可显式选择，Router 负责校验与补全”的模式。

任务创建请求至少包含：

- `goal`
- 可选的 `task_type`
- 可选的 `input_payload`

约束如下：

- 如果用户显式给出 `task_type`，Router 默认优先采用该值，只在输入与任务类型明显不匹配时拒绝创建
- 如果用户未给出 `task_type`，Router 根据输入内容与可用上下文推断任务类型
- 如果请求中带有公开 Git URL，后端必须先完成 `RepoSource` 规范化，再进入 `repo_insight` 的 Planner
- `rag_qa` 默认不要求 RepoSource，但可引用 workspace 中已有的 repo / wiki 上下文

### 6.1 `repo_insight` 最小合同

输入至少包含：

- `repo_source_id`
- `goal`
- 可选的聚焦范围，例如目录、模块或问题点

结果至少包含：

- 可读摘要
- 关键结构 / 模块职责说明
- 关键流程说明
- 结果来源摘要
- wiki 建议候选内容

### 6.2 `rag_qa` 最小合同

输入至少包含：

- `question`
- `workspace_id`
- 可选的 wiki / repo / tool 上下文选择

结果至少包含：

- 结构化回答
- 引用或来源摘要
- 限制与不确定性说明
- 在有长期价值时生成的 wiki 建议候选内容

## 7. 核心数据与对象合同

### 7.1 Task

`Task` 在 SPEC 的最小字段之外，当前实现基线增加：

- `input_payload`
- `repo_source_id`
- `blocking_approval_id`
- `completed_at`
- `failed_at`

约束如下：

- `repo_insight` 必须最终绑定到一个持久化 `RepoSource`
- 用户可以在创建任务时直接粘贴公开 Git URL，但后端必须先规范化并落成 `RepoSource`，再开始执行
- `rag_qa` 不要求 `repo_source_id` 必填

### 7.1A TaskPlan

`TaskPlan` 在 SPEC 基础上补充：

- `version`
- `status`
- `confirmed_at`

约束如下：

- V1 每个任务只保留一个当前有效的 `TaskPlan`
- 在计划确认前允许重生成，但旧草稿应被替换而不是并存
- 一旦计划被确认，`TaskPlan` 视为不可变快照，Executor 只能基于该快照推进

### 7.1B RepoSource

`RepoSource` 在 SPEC 基础上补充：

- `canonical_git_url`
- `display_git_url`
- `last_snapshot_commit`
- `last_snapshot_status`
- `created_at`
- `updated_at`

约束如下：

- `RepoSource` 以 `workspace_id + canonical_git_url` 去重
- 一个 workspace 内，同一公开仓库 URL 只保留一个持久化 `RepoSource`
- 每次 `repo_insight` 执行都使用只读快照，但 V1 第一阶段不单独建 `RepoSnapshot` 实体
- 当前任务实际使用的快照提交信息，应落在 `TaskResult` 与 `TaskEvent` 的结构化结果中

### 7.2 TaskType

`TaskType` 至少包含：

- `key`
- `display_name`
- `description`
- `input_schema_name`
- `result_schema_name`
- `supports_wiki_suggestion`

### 7.3 TaskResult

`TaskResult` 至少包含：

- `id`
- `task_id`
- `summary`
- `result_payload`
- `rendered_markdown`
- `created_at`

### 7.4 Session

`Session` 至少包含：

- `id`
- `user_id`
- `status`
- `created_at`
- `expires_at`

### 7.5 ToolDefinition

`ToolDefinition` 在 SPEC 基础上补充：

- `connection_config`：仅非敏感配置
- `secret_ref`：敏感凭据引用，不向前端暴露
- `capability_tags`
- `last_health_status`
- `last_checked_at`

前端只能读取非敏感摘要字段，不能直接读取 `secret_ref` 指向的内容。

### 7.6 ApprovalRequest

`ApprovalRequest` 在 SPEC 基础上补充：

- `approval_kind`
- `target_type`
- `target_id`
- `risk_level`
- `snapshot_payload`
- `resolved_by`
- `resolution_note`

V1 中，以下三类用户确认都统一落为 `ApprovalRequest`：

- `plan_confirmation`
- `tool_action`
- `wiki_apply`

### 7.7 WikiPage 与 WikiRevision

V1 采用轻量但显式的历史模型：

- `WikiPage` 保存当前最新内容
- `WikiRevision` 记录每次内容变更的追加快照

`WikiRevision` 至少包含：

- `id`
- `page_id`
- `content`
- `source_task_id`
- `editor_kind`
- `created_at`

这足以支撑“查看页面来源”和“查看最近更新记录”，不需要先引入复杂 diff 系统。

### 7.8 WikiProposal

wiki 建议流采用显式 proposal 对象，而不是只把建议塞进事件 payload。

`WikiProposal` 至少包含：

- `id`
- `task_id`
- `target_page_id`
- `proposed_title`
- `proposed_content`
- `change_kind`
- `status`
- `preview_summary`
- `created_at`
- `resolved_at`

约束如下：

- `awaiting_wiki_confirmation` 状态总是绑定一个可读取的 `WikiProposal`
- 用户批准、拒绝或跳过时，都应写回 `WikiProposal.status`
- `WikiProposal` 与 `ApprovalRequest.snapshot_payload` 保持一致，前者是主记录，后者是审批快照

## 8. 状态机与审批模型

实现阶段采用细化后的任务状态：

- `pending`
- `planning`
- `awaiting_plan_confirmation`
- `awaiting_runtime_approval`
- `executing`
- `awaiting_wiki_confirmation`
- `completed`
- `failed`
- `cancelled`

这组状态是对 SPEC 中最小状态集合的细化，不改变其边界含义。

### 8.1 状态推进规则

- `pending -> planning`：任务已创建并进入规划
- `planning -> awaiting_plan_confirmation`：计划已生成并等待用户确认
- `awaiting_plan_confirmation -> executing`：计划确认通过
- `awaiting_plan_confirmation -> cancelled`：用户拒绝计划
- `executing -> awaiting_runtime_approval`：执行中遇到阻塞式审批动作
- `awaiting_runtime_approval -> executing`：审批通过
- `awaiting_runtime_approval -> cancelled`：审批拒绝
- `executing -> awaiting_wiki_confirmation`：执行已完成且产生 wiki 建议
- `awaiting_wiki_confirmation -> completed`：用户批准、拒绝或跳过 wiki 建议处理
- `executing -> completed`：无 wiki 建议或无需 wiki 处理
- `cancelled` 为显式终态，必须产出终态事件
- 任一运行中状态 -> failed：发生不可恢复错误或超时

### 8.2 审批种类

V1 的审批类型固定为：

- `plan_confirmation`
- `tool_action`
- `wiki_apply`

语义约束如下：

- 拒绝 `plan_confirmation` 直接取消任务
- 拒绝 `tool_action` 直接取消当前任务，不做隐式绕过
- 拒绝 `wiki_apply` 不视为任务失败，任务仍可完成，但 wiki 结果记为 `rejected`
- 三类确认统一通过 `ApprovalRequest` 持久化，并走相同的“请求 -> 解析 -> 处理 -> 记录结果”模型

## 9. 事件协议与 API 面

### 9.1 TaskEvent 包络

每个任务事件都必须采用统一包络，至少包含：

- `event_id`
- `task_id`
- `sequence_no`
- `event_type`
- `phase`
- `created_at`
- `summary`
- `payload`
- `correlation_id`

约束如下：

- `sequence_no` 在单个任务内严格单调递增
- SSE 实时流与回放接口使用同一事件包络
- `correlation_id` 用于关联 tool call、approval 和 wiki suggestion

### 9.1A 第一批事件矩阵

V1 第一批必须实现的事件矩阵如下：

- `task_started`
  - 触发时机：任务进入运行时
  - 最小 payload：`goal`, `requested_task_type`
  - `correlation_id`：`task:<task_id>`
- `task_type_selected`
  - 触发时机：Router 完成任务类型判定
  - 最小 payload：`selected_task_type`, `selection_source`
  - `correlation_id`：`task:<task_id>`
- `plan_created`
  - 触发时机：Planner 产出当前有效计划
  - 最小 payload：`plan_id`, `plan_version`, `summary`, `step_count`
  - `correlation_id`：`plan:<plan_id>`
- `plan_confirmed`
  - 触发时机：计划确认通过
  - 最小 payload：`plan_id`, `confirmed_by`
  - `correlation_id`：`plan:<plan_id>`
- `tool_call_requested`
  - 触发时机：Executor 准备调用工具
  - 最小 payload：`tool_call_id`, `tool_id`, `action`
  - `correlation_id`：`tool_call:<tool_call_id>`
- `tool_call_started`
  - 触发时机：工具调用开始
  - 最小 payload：`tool_call_id`, `tool_id`
  - `correlation_id`：`tool_call:<tool_call_id>`
- `tool_call_finished`
  - 触发时机：工具调用结束
  - 最小 payload：`tool_call_id`, `tool_id`, `status`, `duration_ms`
  - `correlation_id`：`tool_call:<tool_call_id>`
- `approval_requested`
  - 触发时机：创建审批请求
  - 最小 payload：`approval_id`, `approval_kind`, `target_type`, `target_id`
  - `correlation_id`：`approval:<approval_id>`
- `approval_resolved`
  - 触发时机：审批被批准、拒绝或跳过
  - 最小 payload：`approval_id`, `approval_kind`, `resolution`
  - `correlation_id`：`approval:<approval_id>`
- `wiki_update_suggested`
  - 触发时机：生成 wiki 建议
  - 最小 payload：`wiki_proposal_id`, `target_page_id`, `change_kind`
  - `correlation_id`：`wiki_proposal:<wiki_proposal_id>`
- `wiki_update_applied`
  - 触发时机：wiki 建议被应用、拒绝或跳过
  - 最小 payload：`wiki_proposal_id`, `resolution`, `page_id`, `revision_id`
  - `correlation_id`：`wiki_proposal:<wiki_proposal_id>`
- `task_cancelled`
  - 触发时机：任务进入 `cancelled` 终态
  - 最小 payload：`final_status`, `cancel_reason`, `triggering_approval_id`
  - `correlation_id`：`task:<task_id>`
- `task_completed`
  - 触发时机：任务进入 `completed` 终态
  - 最小 payload：`result_id`, `final_status`
  - `correlation_id`：`task:<task_id>`
- `task_failed`
  - 触发时机：任务失败
  - 最小 payload：`error_code`, `message`, `retryable`
  - `correlation_id`：`task:<task_id>`

### 9.2 事件读取方式

后端至少暴露两类读取面：

- `GET /tasks/{task_id}/events`：任务事件回放
- `GET /tasks/{task_id}/events/stream`：任务实时 SSE 流

回放接口按 `sequence_no` 返回有序结果。
SSE 接口支持从最近已知序号续接。
Phase 1 起就必须证明：

- 回放接口能够按序返回事件
- SSE 接口能够从最近已知 `sequence_no` 继续订阅

### 9.3 第一批关键 API 面

V1 第一批实现至少需要以下资源面：

- `workspaces`
- `repo_sources`
- `tasks`
- `task plans`
- `approvals`
- `task events`
- `wiki pages`
- `wiki revisions`
- `tool definitions`

关键动作型接口至少包括：

- 创建任务
- 处理审批
- 测试工具连通性
- 应用或拒绝 wiki 建议

## 10. 已解决的实现前决策

当前默认决定如下：

- `repo_insight` 允许用户直接粘贴 URL，但运行时必须规范化为持久化 `RepoSource`
- 运行时相关资产在实现中统一称为 `instruction assets`，避免与 repo-local harness skills 混名
- Runtime 编排默认采用 LangGraph-first 方向，但状态机、事件与 API 合同不直接暴露 LangGraph 内部类型
- 模型调用、工具接入、Prompt 组织与结构化输出默认优先复用 LangChain 抽象
- wiki 历史采用最小 `WikiRevision` 追加模型
- `WikiProposal` 作为 wiki 建议流的主记录对象
- V1 不单独持久化 `ToolCallRecord` 实体，任务详情页中的工具调用区块由事件流按 `tool_call:<id>` 聚合得到
- 第一阶段不先创建 `packages/`，共享合同优先从后端 schema 导出
- API 与 worker 采用一个后端代码库、两个运行入口，而不是一开始就拆成多个独立服务

## 11. 当前非目标

本文档不引入以下能力：

- 私有仓库支持
- 仓库写回
- Shell 执行
- 远程执行节点
- 原生插件市场
- 企业级账号体系
- 复杂长期记忆系统
