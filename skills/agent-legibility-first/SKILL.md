---
name: agent-legibility-first
description: Use when adding persistent repository structure, shared modules, docs, instructions, or navigation rules and future agents need to understand the repo quickly and correctly.
---

# Agent Legibility First

## Overview

仓库不是只给当前对话看的，它必须能被未来的人类和 agent 快速读懂。

核心原则：**优先提高未来 agent 的可发现性、可导航性和可判断性，而不是追求“看起来完整”。**

## Rules

- 稳定事实放进 `docs/`，不要只留在对话里
- `AGENTS.md` 只做入口地图，不做大而全手册
- 项目专属判断放进 repo-local `skills/`
- 不要预创建大批空目录，先创建当前任务真正需要的结构
- 新增任何长期存在的文件前，先回答：
  - 它解决什么问题
  - 谁会读它
  - 它是不是事实源
  - 新 agent 能否从 `AGENTS.md` 两跳内找到它

## Placement Guide

| 内容 | 应放位置 |
| --- | --- |
| 产品范围、行为边界 | `docs/specs/` |
| 架构边界、数据流 | `docs/architecture/` |
| 实施计划 | `docs/plans/` |
| 仓库导航与强约束入口 | `AGENTS.md` |
| 项目级判断方法 | `skills/` |

## Common Mistakes

- 把事实源拆成多个互相覆盖的短文档
- 把 repo 规则全塞进 `AGENTS.md`
- 在仓库仍很早期时就一次性建全 `apps/ services/ packages/ ...`
- 新文件创建后不从 `AGENTS.md` 或事实源文档中建立链接
