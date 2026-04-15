# Claw Agent V1 运行时与 API 合同
版本：v0.2
状态：实现前合同基线
最近更新：2026-04-15
读者：后端实现者 / 前端实现者 / 架构评审

## 1. 文档目的

本文档把当前 V1 已经确定的运行时设计，继续下钻为更接近实现的运行时与 API 合同。

它重点回答：

- 创建任务时，请求和响应应该长什么样
- `task_type`、`RepoSource`、`TaskPlan` 三者如何配合
- 计划确认、工具审批、wiki 应用如何统一走 `ApprovalRequest`
- 任务详情页与工作台依赖的读模型是什么
- 事件回放与 SSE 流的接口、包络与续接语义是什么
- 第一批错误响应应该如何统一表达

本文档不是新的产品事实源。
产品边界仍以 `docs/specs/claw-agent-v1-spec.md` 为准，系统结构与对象合同仍以 `docs/architecture/claw-agent-v1-system-architecture.md` 为准，实施顺序仍以 `docs/plans/claw-agent-v1-implementation-plan.md` 为准。

## 2. 与其他文档的关系

当前相关文档分工如下：

- `docs/specs/claw-agent-v1-spec.md`
  - 定义产品范围、边界、主流程与验收标准
- `docs/architecture/claw-agent-v1-system-architecture.md`
  - 定义模块边界、核心对象、状态机与事件矩阵
- 本文档
  - 把运行时和 API 继续细化成接近实现的接口合同
- `docs/plans/claw-agent-v1-implementation-plan.md`
  - 定义实现顺序、工作包与验证方式

如果本文档与系统架构文档冲突，应优先修正冲突本身，不要静默偏离。

## 3. 设计目标

当前运行时与 API 合同默认追求以下目标：

- 前后端能围绕同一批对象与状态开发，而不是各自脑补
- API 负责资源读写与受控交互，不直接执行业务运行时
- worker 负责 Router、Planner、Executor 和状态推进
- 所有用户确认统一落在 `ApprovalRequest`
- 任务详情页与工作台可复用同一任务读模型与同一事件包络
- 运行时必须保留足够的可观察证据，支撑调试、回放和验收
- 默认实现优先使用 LangGraph 组织运行时状态图，优先使用 LangChain 组织模型、工具、Prompt 与结构化输出
- API、存储、事件和审批合同不得直接泄露 LangGraph / LangChain 的内部对象类型

## 4. 运行时总流程


V1 当前建议的总流程如下：

1. 前端调用 `POST /tasks` 创建任务
2. API 持久化 `Task` 记录并触发后端最小运行时推进
3. 当前 Phase 1 骨架中，最小运行时可先在进程内完成 Router 与 Planner 草案生成；后续再平滑切回独立 worker
4. Router 选择任务类型，发出 `task_type_selected`
5. 如果任务需要公开 Git URL，先规范化成 `RepoSource`
6. Planner 生成 `TaskPlan`，任务进入 `awaiting_plan_confirmation`
7. 系统创建 `ApprovalRequest(plan_confirmation)`，发出 `approval_requested`
8. 前端通过审批接口确认或拒绝计划
9. 若确认，Executor 开始执行；若拒绝，任务进入 `cancelled`
10. 执行中如遇阻塞式工具动作，创建 `ApprovalRequest(tool_action)`
11. 执行完成后，如需沉淀知识，创建 `WikiProposal` 和 `ApprovalRequest(wiki_apply)`
12. 用户处理 wiki 建议后，任务进入 `completed`

## 5. API 设计原则

### 5.1 资源与动作分离

默认采用“资源主接口 + 少量动作型接口”的方式：

- 资源读取与列表尽量走 `GET`
- 创建资源走 `POST`
- 审批处理、健康检查等显式动作走独立 `POST`

### 5.2 同步创建，异步推进

`POST /tasks` 默认负责：

- 校验请求
- 创建任务记录
- 触发最小运行时推进到计划确认前状态
- 返回任务资源

它默认不直接返回计划全文或执行结果；如需读取当前计划与阻塞审批，应通过 `GET /tasks/{task_id}` 获取统一读模型。

### 5.3 统一错误包络

所有错误响应默认采用统一结构：

```json
{
  "error": {
    "code": "task_type_input_mismatch",
    "message": "The supplied task_type does not match the input payload.",
    "details": {
      "task_type": "rag_qa"
    },
    "request_id": "req_123"
  }
}
```

### 5.4 统一时间与 ID 表达

默认约束如下：

- 所有时间字段使用 ISO 8601 UTC 时间字符串
- 所有资源 ID 统一作为字符串暴露
- 所有 API 响应中不暴露敏感 secret 内容

## 6. 第一批资源与接口概览

当前建议优先实现以下资源面：

| 资源域 | 建议接口 | 用途 |
| --- | --- | --- |
| Workspaces | `POST /workspaces` `GET /workspaces/{id}` `GET /workspaces` | 工作空间创建与导航 |
| RepoSources | `GET /workspaces/{workspace_id}/repo-sources` `POST /repo-sources` | 显式管理仓库来源 |
| Tasks | `POST /tasks` `GET /tasks/{task_id}` `POST /tasks/{task_id}/plan/regenerate` `GET /workspaces/{workspace_id}/tasks` | 任务创建、读取与确认前计划重生成 |
| Task Events | `GET /tasks/{task_id}/events` `GET /tasks/{task_id}/events/stream` | 回放与实时流 |
| Approvals | `GET /approvals/{approval_id}` `POST /approvals/{approval_id}/resolve` | 计划 / 工具 / wiki 审批 |
| Wiki Proposals | `GET /wiki-proposals/{proposal_id}` | 读取 wiki 建议内容 |
| Wiki Pages | `GET /wiki-pages/{page_id}` `GET /workspaces/{workspace_id}/wiki-pages` | wiki 浏览与后续编辑 |
| Tools | `GET /tools` `POST /tools` `GET /tools/{tool_id}` `PATCH /tools/{tool_id}` `DELETE /tools/{tool_id}` `POST /tools/{tool_id}/enable` `POST /tools/{tool_id}/disable` `POST /tools/{tool_id}/health-check` | 工具管理与健康检查 |

## 7. 任务创建合同

### 7.1 `POST /tasks`

用途：

- 创建任务记录
- 启动后台运行时链路

建议请求体：

```json
{
  "workspace_id": "ws_001",
  "goal": "请帮我解读这个开源项目的整体结构，并给出适合沉淀到 wiki 的总结。",
  "task_type": "repo_insight",
  "input_payload": {
    "git_url": "https://github.com/example/project.git",
    "focus_scope": [
      "architecture",
      "module_boundaries"
    ]
  }
}
```

字段语义：

- `workspace_id`
  - 必填
- `goal`
  - 必填，面向 Planner 的自然语言目标
- `task_type`
  - 可选；若传入则优先采用，但允许被校验拒绝
- `input_payload`
  - 可选；按任务类型承载结构化输入

建议成功响应：

```json
{
  "task": {
    "id": "task_001",
    "workspace_id": "ws_001",
    "task_type": "repo_insight",
    "goal": "请帮我解读这个开源项目的整体结构，并给出适合沉淀到 wiki 的总结。",
    "status": "awaiting_plan_confirmation",
    "repo_source_id": "repo_001",
    "blocking_approval_id": "approval_001",
    "created_at": "2026-04-14T08:00:00Z",
    "updated_at": "2026-04-14T08:00:10Z"
  },
  "accepted": true,
  "next_step": "plan_confirmation_required"
}
```

建议返回码：

- `201 Created`
  - 任务已创建并已触发后台推进
- `400 Bad Request`
  - 请求体缺字段或结构非法
- `409 Conflict`
  - 显式 `task_type` 与输入明显冲突，或创建语义冲突

### 7.2 `task_type` 处理规则

默认规则如下：

- 如果显式提供 `task_type`
  - API 接受该值并持久化到任务
  - worker 中 Router 必须再次校验其与输入是否匹配
- 如果未提供 `task_type`
  - worker 中 Router 负责推断
- 如果输入与显式 `task_type` 明显不匹配
  - 拒绝创建或在最早阶段标记为无效并返回一致错误

V1 默认不允许“静默改写用户显式 task_type”。

### 7.3 `repo_insight` 输入合同

当 `task_type = repo_insight` 时，`input_payload` 当前建议支持：

```json
{
  "git_url": "https://github.com/example/project.git",
  "repo_source_id": null,
  "focus_scope": [
    "architecture",
    "data_flow"
  ]
}
```

约束如下：

- `git_url` 与 `repo_source_id` 至少提供一个
- 若两者同时提供，必须指向同一公开仓库来源
- 若提供 `git_url`
  - 后端必须先完成 `RepoSource` 规范化
- 若提供 `repo_source_id`
  - 后端必须验证它属于当前 workspace

### 7.4 `rag_qa` 输入合同

当 `task_type = rag_qa` 时，`input_payload` 当前建议支持：

```json
{
  "question": "这个 workspace 里关于 Planner 和 Executor 的职责边界是什么？",
  "wiki_page_ids": [
    "wiki_001"
  ],
  "repo_source_ids": [
    "repo_001"
  ]
}
```

约束如下：

- `question` 可选；若缺省，则默认使用 `goal`
- `repo_source_ids` 与 `wiki_page_ids` 都是可选上下文选择
- `rag_qa` 不要求 `RepoSource` 必填

## 8. 任务读模型合同

### 8.1 `GET /tasks/{task_id}`

用途：

- 给工作台和任务详情页提供统一主读模型

建议响应：

```json
{
  "task": {
    "id": "task_001",
    "workspace_id": "ws_001",
    "task_type": "repo_insight",
    "goal": "请帮我解读这个开源项目的整体结构，并给出适合沉淀到 wiki 的总结。",
    "status": "awaiting_plan_confirmation",
    "repo_source_id": "repo_001",
    "blocking_approval_id": "approval_001",
    "created_at": "2026-04-14T08:00:00Z",
    "updated_at": "2026-04-14T08:00:10Z"
  },
  "current_plan": {
    "id": "plan_001",
    "version": 1,
    "status": "pending_confirmation",
    "summary": "先读取仓库结构，再聚焦关键模块，最后产出可沉淀总结。",
    "steps": [
      "规范化 RepoSource",
      "读取目录结构",
      "分析关键模块",
      "生成结果与 wiki 建议"
    ],
    "required_tools": [
      "repo_read"
    ],
    "approval_points": [
      "plan_confirmation"
    ],
    "confirmed_at": null
  },
  "blocking_approval": {
    "id": "approval_001",
    "approval_kind": "plan_confirmation",
    "status": "pending"
  },
  "latest_result": null,
  "latest_wiki_proposal": null
}
```

### 8.2 读模型约束

默认约束如下：

- `current_plan` 只返回当前有效计划
- `current_plan.version` 在计划确认前允许递增，用于表达同一任务当前草案的重生成历史
- 已确认的 `TaskPlan` 必须进入不可静默覆盖的快照语义
- `blocking_approval` 只返回当前阻塞任务推进的审批
- `latest_result` 只在任务已有结果时返回
- `latest_wiki_proposal` 只在任务已生成建议时返回

### 8.3 `POST /tasks/{task_id}/plan/regenerate`

用途：

- 在用户确认前，允许重新生成当前 `repo_insight` 计划草案

建议成功响应：

```json
{
  "task": {
    "id": "task_001",
    "status": "awaiting_plan_confirmation"
  },
  "current_plan": {
    "id": "plan_001",
    "version": 2,
    "status": "pending_confirmation",
    "summary": "基于仓库快照重新生成的解读计划。"
  },
  "blocking_approval": {
    "id": "approval_001",
    "approval_kind": "plan_confirmation",
    "status": "pending",
    "snapshot_payload": {
      "plan_id": "plan_001",
      "plan_version": 2
    }
  }
}
```

约束如下：

- 只允许在任务当前状态为 `awaiting_plan_confirmation` 时调用
- 只允许在当前 `TaskPlan.status = pending_confirmation` 时调用
- 当前阻塞审批必须仍是 `plan_confirmation` 且状态为 `pending`
- 成功重生成时保留同一个 `TaskPlan.id`，递增 `version`
- 成功重生成时必须同步刷新阻塞审批中的 `snapshot_payload.plan_version`
- 一旦计划已确认或任务已离开确认前阶段，不允许再静默覆盖当前计划

## 9. 审批合同

### 9.1 审批统一模型

当前三类用户确认统一进入 `ApprovalRequest`：

- `plan_confirmation`
- `tool_action`
- `wiki_apply`

这意味着前端默认不需要分别设计三套提交接口。

### 9.2 `POST /approvals/{approval_id}/resolve`

建议请求体：

```json
{
  "resolution": "approved",
  "resolution_note": "计划范围明确，可以开始执行。"
}
```

建议支持的 `resolution`：

- `approved`
- `rejected`
- `skipped`

约束如下：

- `plan_confirmation`
  - 只允许 `approved` 或 `rejected`
- `tool_action`
  - 只允许 `approved` 或 `rejected`
- `wiki_apply`
  - 允许 `approved`、`rejected`、`skipped`

建议成功响应：

```json
{
  "approval": {
    "id": "approval_001",
    "approval_kind": "plan_confirmation",
    "status": "approved",
    "resolved_at": "2026-04-14T08:01:00Z"
  },
  "task_status_after_resolution": "executing",
  "next_step": "worker_resume"
}
```

### 9.3 审批结果语义

默认语义如下：

- 批准 `wiki_apply`
  - wiki proposal 记为 `applied`
  - 写入或更新 `WikiPage`
  - 追加 `WikiRevision`
  - 任务进入 `completed`
- 拒绝 `plan_confirmation`
  - 任务进入 `cancelled`
- 拒绝 `tool_action`
  - 任务进入 `cancelled`
- 拒绝 `wiki_apply`
  - 任务仍可进入 `completed`
  - wiki proposal 记为 `rejected`
- 跳过 `wiki_apply`
  - 任务仍可进入 `completed`
  - wiki proposal 记为 `skipped`

### 9.4 幂等与重复处理

当前建议如下：

- 同一个 `approval_id` 只能被首次有效解析一次
- 重复提交相同解析结果时，可返回当前审批状态
- 对已解决审批提交冲突解析时，应返回冲突错误

## 10. RepoSource 合同

### 10.1 显式管理

V1 允许显式管理 RepoSource：

- `POST /repo-sources`
- `GET /workspaces/{workspace_id}/repo-sources`

当前阶段最小建议请求：

```json
{
  "workspace_id": "ws_001",
  "git_url": "https://github.com/example/project"
}
```

当前阶段最小响应：

```json
{
  "repo_source": {
    "id": "repo_001",
    "workspace_id": "ws_001",
    "canonical_git_url": "https://github.com/example/project.git",
    "display_git_url": "https://github.com/example/project",
    "default_branch": null,
    "last_snapshot_at": null,
    "last_snapshot_commit": null,
    "last_snapshot_status": "pending"
  }
}
```

### 10.2 隐式创建

V1 也允许在 `POST /tasks` 时通过 `git_url` 隐式触发 RepoSource 规范化。

无论显式还是隐式，默认都遵守以下约束：

- 仅允许公开 Git 仓库
- 当前实现阶段仅接受公开 HTTP(S) Git 仓库 URL
- SSH、带凭据 URL 与本地地址直接拒绝
- 以 `workspace_id + canonical_git_url` 去重
- 规范化必须先于 `repo_insight` Planner

## 11. 工具合同

### 11.1 `POST /tools`

用途：

- 创建工具定义

当前阶段最小约束：

- 可以写入 `name`、`tool_kind`、`transport`、`command_or_url`
- 可以写入非敏感 `connection_config`
- 可以写入 `secret_ref`，但后续响应不回显该字段
- 响应中仅返回前端可见摘要字段

### 11.2 `PATCH /tools/{tool_id}` / `POST /tools/{tool_id}/enable` / `POST /tools/{tool_id}/disable`

用途：

- 更新工具定义
- 显式启用或禁用工具

当前阶段最小约束：

- 工具启停状态必须可持久化
- `GET /tools` 与 `GET /tools/{tool_id}` 读取到的始终是非敏感字段

### 11.3 `POST /tools/{tool_id}/health-check`

用途：

- 执行工具连通性测试
- 给工具配置页提供健康检查反馈

建议成功响应：

```json
{
  "health_check": {
    "tool_id": "tool_001",
    "health_status": "healthy",
    "checked_at": "2026-04-14T08:05:00Z",
    "message": "Connection succeeded.",
    "tool": {
      "id": "tool_001",
      "name": "Workspace RAG MCP",
      "tool_kind": "mcp",
      "transport": "http",
      "command_or_url": "https://mcp.example.local/health",
      "enabled": true,
      "connection_config": {
        "mode": "rag"
      },
      "last_health_status": "healthy",
      "last_checked_at": "2026-04-14T08:05:00Z"
    }
  }
}
```

约束如下：

- 响应中不得暴露 secret 原文
- 仅暴露非敏感配置摘要和健康结果

## 12. 事件回放与 SSE 合同

### 12.1 `GET /tasks/{task_id}/events`

建议查询参数：

- `after_sequence_no`
- `limit`

建议响应：

```json
{
  "task_id": "task_001",
  "events": [
    {
      "event_id": "evt_001",
      "task_id": "task_001",
      "sequence_no": 1,
      "event_type": "task_started",
      "phase": "runtime",
      "created_at": "2026-04-14T08:00:01Z",
      "summary": "Task entered runtime.",
      "payload": {
        "goal": "请帮我解读这个开源项目的整体结构，并给出适合沉淀到 wiki 的总结。",
        "requested_task_type": "repo_insight"
      },
      "correlation_id": "task:task_001"
    }
  ]
}
```

### 12.2 `GET /tasks/{task_id}/events/stream`

建议查询参数：

- `after_sequence_no`

建议 SSE 约定：

- `id:` 使用 `sequence_no`
- `event:` 固定为 `task_event`
- `data:` 使用与 replay 接口相同的 `TaskEvent` JSON 包络

建议示例：

```text
id: 3
event: task_event
data: {"event_id":"evt_003","task_id":"task_001","sequence_no":3,"event_type":"plan_created","phase":"planning","created_at":"2026-04-14T08:00:05Z","summary":"Plan draft created.","payload":{"plan_id":"plan_001","plan_version":1,"summary":"先读取仓库结构，再聚焦关键模块，最后产出可沉淀总结。","step_count":4},"correlation_id":"plan:plan_001"}
```

### 12.3 第一批关键事件 payload 示例

`plan_created` 示例：

```json
{
  "plan_id": "plan_001",
  "plan_version": 1,
  "summary": "先读取仓库结构，再聚焦关键模块，最后产出可沉淀总结。",
  "step_count": 4
}
```

`approval_requested` 示例：

```json
{
  "approval_id": "approval_001",
  "approval_kind": "plan_confirmation",
  "target_type": "task_plan",
  "target_id": "plan_001"
}
```

`task_cancelled` 示例：

```json
{
  "final_status": "cancelled",
  "cancel_reason": "plan_rejected",
  "triggering_approval_id": "approval_001"
}
```

`task_completed` 示例：

```json
{
  "result_id": "result_001",
  "final_status": "completed"
}
```

## 13. 错误合同

### 13.1 建议错误码

当前建议优先统一以下错误码：

- `task_type_input_mismatch`
- `workspace_not_found`
- `task_not_found`
- `approval_not_found`
- `approval_already_resolved`
- `approval_resolution_invalid`
- `repo_source_not_public`
- `repo_source_not_found`
- `repo_source_workspace_mismatch`
- `plan_not_confirmable`
- `plan_regeneration_not_allowed`
- `task_not_streamable`
- `tool_health_check_failed`

### 13.2 错误码语义示例

- `task_type_input_mismatch`
  - 显式 `task_type` 与输入 payload 明显不匹配
- `repo_source_not_public`
  - URL 指向私有仓库或不可公开访问的仓库
- `approval_resolution_invalid`
  - 当前审批种类不允许给定解析结果
- `plan_not_confirmable`
  - 当前任务并不处于 `awaiting_plan_confirmation`
- `plan_regeneration_not_allowed`
  - 当前任务或审批状态不允许再次重生成计划

## 14. 运行时实现护栏

当前运行时默认必须保持以下约束：

- API 负责创建资源和处理受控交互，不直接执行业务运行时
- worker 负责 Router、Planner、Executor 与状态推进
- 运行时实现默认优先使用 LangGraph 编排节点与状态，但对外仍以仓库自有对象合同为准
- 模型、工具、Prompt 与结构化输出默认优先使用 LangChain 抽象
- `repo_insight` 若带 `git_url`，必须先完成 `RepoSource` 规范化
- 每个任务只保留一个当前有效 `TaskPlan`
- 所有用户确认统一落在 `ApprovalRequest`
- replay 与 SSE 必须共享同一 `TaskEvent` 包络
- 终态任务必须产出显式终态事件
- secret 不得出现在任何前端可见字段或 API 响应中

## 15. 当前不在本文档中继续收敛的内容

为了避免过早过细化，以下内容暂不在本文档进一步锁死：

- 具体 ORM 框架选型与数据库迁移工具
- 后台任务队列的具体实现库
- API 鉴权细节
- 前端状态管理库选型
- 监控、日志聚合与分布式追踪系统选型

这些问题仍可以在不改变当前合同的前提下，于实现阶段继续细化。
