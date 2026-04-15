---
name: agent-observable-validation
description: Use when validating UI, API, worker, tool-calling, or runtime flows and correctness cannot be trusted from code changes alone.
---

# Agent Observable Validation

## Overview

当一个改动的成败不能只靠读 diff 判断时，agent 必须找到可观察的证据。

核心原则：**没有证据的“应该可以”不算验证。**

## Use This Skill For

- UI 交互验证
- API / SSE / worker 流程验证
- 工具调用链路验证
- 任务状态流转验证
- 任何需要日志、输出、截图或运行结果支撑的判断

## Workflow

1. 在修改前先定义“成功信号”：
   - 哪个接口应该返回什么
   - 哪条日志应该出现
   - 哪个状态应该切换
   - 哪个页面应该展示什么
2. 选择最直接的观察面：
   - 测试输出
   - 终端日志
   - HTTP 返回
   - SSE 事件
   - 页面截图或可见状态
3. 如果没有观察面，先补最小观测能力，再继续开发
4. 完成后把验证证据写进最终汇报，不要只说“已完成”
5. 与 `superpowers:verification-before-completion` 配合使用

## Common Mistakes

- 把“代码看起来对”当作验证
- 运行了命令但没看输出
- 没有事先定义成功信号，导致验证随意
- 明明缺日志或状态可见性，还硬做结论
