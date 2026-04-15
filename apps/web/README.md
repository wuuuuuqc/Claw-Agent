# Claw Agent Web

当前目录提供 Claw Agent V1 的前端最小工程骨架。

## 当前包含

- React + TypeScript + Vite 工程入口
- Workspace / Workbench / Task / Wiki / Tool 的基础路由壳
- API 客户端骨架
- SSE 订阅工具与任务事件状态同步入口

## 本地启动

1. 安装依赖：

```powershell
npm.cmd install
```

2. 启动前端开发服务器：

```powershell
npm.cmd run dev -- --host 127.0.0.1 --port 5173
```

3. 构建生产包：

```powershell
npm.cmd run build
```

## 环境变量

- `VITE_API_BASE_URL`
  - 默认建议指向 `http://127.0.0.1:8000`
