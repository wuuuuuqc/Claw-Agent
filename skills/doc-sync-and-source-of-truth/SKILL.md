---
name: doc-sync-and-source-of-truth
description: Use when behavior, interfaces, defaults, boundaries, or repository facts change and multiple documents may drift or conflict.
---

# Doc Sync And Source Of Truth

## Overview

任何会影响“项目事实”的改动，都必须先判断哪份文档是事实源，再同步衍生文档。

核心原则：**先更新事实源，再更新导航和实现；不要让新文档悄悄篡位。**

## Current Precedence For This Repo

当前仓库默认按以下顺序理解冲突：

1. 用户当前明确要求
2. 最新规格或设计文档
3. `AGENTS.md`
4. 旧说明或未同步文档

当前产品事实源默认为：

- `docs/specs/claw-agent-v1-spec.md`

## When To Sync

以下情况必须执行同步判断：

- 修改产品行为
- 修改接口或数据结构边界
- 修改默认策略或非目标范围
- 新增会影响导航或约束的仓库文档
- 发现两个文档描述冲突

## Workflow

1. 先定义这次改动属于：
   - 产品事实变化
   - 架构说明变化
   - 实施计划变化
   - 导航规则变化
2. 先更新对应事实源
3. 再更新受影响的派生文档：
   - `AGENTS.md`
   - 计划文档
   - 相关 skill
   - 变更日志
4. 明确写出“改了什么，为什么改”
5. 如果新文档会成为事实源，必须明确声明，而不是暗中替换旧文档

## Common Mistakes

- 代码先改了，文档事后靠记忆补
- 新增设计文档却不说明它和 SPEC 的关系
- 只更新 `AGENTS.md`，不更新真正的事实源
- 明明是产品边界变化，却只在 change log 里提一下
