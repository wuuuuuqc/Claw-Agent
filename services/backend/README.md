# Claw Agent Backend

当前目录提供 Claw Agent V1 的后端最小工程骨架。

## 当前包含

- FastAPI API 入口
- 健康检查接口 `GET /healthz`
- 最小 worker 入口与启动日志
- SQLAlchemy 数据模型骨架与 repository 层
- `runtime` / `storage` / `events` 包级骨架

## 默认数据库

- 默认数据库 URL 由 `CLAW_DATABASE_URL` 控制
- 未显式设置时，后端默认使用 `services/backend/claw_agent.db`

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
