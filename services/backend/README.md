# Claw Agent Backend

当前目录提供 Claw Agent V1 的后端最小工程骨架。

## 当前包含

- FastAPI API 入口
- 健康检查接口 `GET /healthz`
- 最小 worker 入口与启动日志
- SQLAlchemy 数据模型骨架与 repository 层
- 最小任务应用层、任务状态机与审批解析链路
- `POST /tasks`、`GET /tasks/{task_id}`、`GET /workspaces/{workspace_id}/tasks`
- `GET /approvals/{approval_id}`、`POST /approvals/{approval_id}/resolve`
- `GET /tasks/{task_id}/events`、`GET /tasks/{task_id}/events/stream`
- `GET /tools`、`POST /tools`、`GET /tools/{tool_id}`、`PATCH /tools/{tool_id}`
- `DELETE /tools/{tool_id}`、`POST /tools/{tool_id}/enable`、`POST /tools/{tool_id}/disable`
- `POST /tools/{tool_id}/health-check`
- `runtime` / `storage` / `events` 包级骨架与最小事件流骨架

## 默认数据库

- 默认数据库 URL 由 `CLAW_DATABASE_URL` 控制
- 未显式设置时，后端默认使用 `services/backend/claw_agent.db`

## 当前运行说明

- 当前 `P1.6` 阶段先用进程内的 LangGraph 规划图骨架跑通“任务创建 -> 计划草案 -> 等待计划确认/拒绝”的最小闭环
- 任务创建与计划审批链路会落库并暴露统一 `TaskEvent` 包络，可通过 replay API 与 SSE API 观察
- 当前 SSE 骨架会在短暂空闲后结束，后续前端可基于最近 `sequence_no` 继续订阅
- 工具定义已具备最小 CRUD、启停与健康检查骨架；当前健康检查只做配置级连通性模拟，不接真实 MCP 或外部执行
- 工具相关响应不会回显 `secret_ref`，只暴露前端可见摘要字段与健康检查结果
- 计划被批准后，任务会进入 `executing` 骨架状态；真实 Executor 与更长生命周期的事件流会在后续 `Phase 2+` 工作包中继续接上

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

4. 运行 worker 启动检查：

```powershell
.\.venv\Scripts\python -m app.worker --once
```

5. 运行后端测试：

```powershell
.\.venv\Scripts\python -m pytest tests
```
