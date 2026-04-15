# Claw Agent Backend

当前目录提供 Claw Agent V1 的后端最小工程骨架。

## 当前包含

- FastAPI API 入口
- 健康检查接口 `GET /healthz`
- 最小 worker 入口与启动日志
- SQLAlchemy 数据模型骨架与 repository 层
- 最小任务应用层、任务状态机与审批解析链路
- `POST /repo-sources`、`GET /workspaces/{workspace_id}/repo-sources`
- `POST /tasks`、`GET /tasks/{task_id}`、`GET /workspaces/{workspace_id}/tasks`
- `POST /tasks/{task_id}/plan/regenerate`
- `GET /approvals/{approval_id}`、`POST /approvals/{approval_id}/resolve`
- `GET /wiki-proposals/{proposal_id}`
- `GET /wiki-pages/{page_id}`、`GET /workspaces/{workspace_id}/wiki-pages`
- `GET /tasks/{task_id}/events`、`GET /tasks/{task_id}/events/stream`
- `GET /tools`、`POST /tools`、`GET /tools/{tool_id}`、`PATCH /tools/{tool_id}`
- `DELETE /tools/{tool_id}`、`POST /tools/{tool_id}/enable`、`POST /tools/{tool_id}/disable`
- `POST /tools/{tool_id}/health-check`
- `repo_read` 包级骨架与只读快照 / 文件读取能力
- `runtime` / `storage` / `events` 包级骨架与最小事件流骨架

## 默认数据库

- 默认数据库 URL 由 `CLAW_DATABASE_URL` 控制
- 未显式设置时，后端默认使用 `services/backend/claw_agent.db`

## 当前运行说明

- 当前已进入 `Phase 2 / P2.5`，公开仓库 URL 会先被规范化为持久化 `RepoSource`，再作为 `repo_insight` 后续链路的输入起点
- `POST /repo-sources` 与 `POST /tasks` 共用同一套公开仓库校验与 `canonical_git_url` 去重逻辑
- 当前只接受公开 HTTP(S) Git 仓库 URL；SSH、带凭据 URL 与本地地址会被拒绝
- 当前 `P2.2` 已补上 repo-read 层，能读取只读仓库快照、目录与文件内容，并把快照元数据回写到 `RepoSource`
- 当前 repo-read provider 先以 GitHub 托管的公开仓库为默认实现；其他公开 Git host 后续继续补 provider
- 仓库脚本执行、依赖安装与写回仓库路径会在 repo-read 层被显式拒绝
- 当前 `P2.3` 已补上 `repo_insight` 专属 Planner，会结合 repo snapshot、顶层目录条目和 `focus_scope` 生成显式计划草案
- Planner 当前通过 LangChain 的结构化输出抽象生成 `TaskPlan`，同时仍保持 API / 存储合同是仓库自有对象
- `POST /tasks/{task_id}/plan/regenerate` 允许在计划确认前重生成当前草案，并同步刷新 `TaskPlan.version` 与计划确认审批快照中的计划版本
- 当前 `P2.4` 已补上 `repo_insight` 专属 Executor，会读取 repo snapshot、根目录与代表性文件，并产出结构化 `TaskResult` 和可读 Markdown
- `TaskResultApplicationService` 会把执行结果落库、补齐执行期 `TaskEvent`，并把任务从 `executing` 推进到 `completed` 或 `failed`
- 当前 `P2.5` 已补上 wiki proposal 流：worker 执行后会创建 `WikiProposal` 和 `wiki_apply` 审批，把任务推进到 `awaiting_wiki_confirmation`
- 批准 wiki proposal 会写入或更新 `WikiPage` 并追加 `WikiRevision`；拒绝或跳过 proposal 不会导致任务失败，任务仍会进入 `completed`
- 任务创建与计划审批链路会落库并暴露统一 `TaskEvent` 包络，可通过 replay API 与 SSE API 观察
- 当前 SSE 骨架会在短暂空闲后结束，后续前端可基于最近 `sequence_no` 继续订阅
- 工具定义已具备最小 CRUD、启停与健康检查骨架；当前健康检查只做配置级连通性模拟，不接真实 MCP 或外部执行
- 工具相关响应不会回显 `secret_ref`，只暴露前端可见摘要字段与健康检查结果
- 计划被批准后，任务会进入 `executing`，由 worker 处理并写出分析结果；如结果具有沉淀价值，会继续进入 wiki proposal 确认流

## 本地启动

1. 创建虚拟环境：

```powershell
py -3.11 -m venv .venv
```

2. 安装依赖：

```powershell
.\.venv\Scripts\python -m pip install -e ".[dev]"
```

3. 启动 API：

```powershell
.\.venv\Scripts\python -m uvicorn app.api.main:app --reload
```

4. 运行 worker，一次性处理当前 ready 任务：

```powershell
.\.venv\Scripts\python -m app.worker --once
```

5. 运行后端测试：

```powershell
.\.venv\Scripts\python -m pytest tests
```
