---
name: git-version-control
description: Use when starting meaningful repository mutations, needing rollback, creating checkpoints, or handling repository history safely in this project.
---

# Git Version Control

## Overview

本仓库的结构性改动必须同时具备两样东西：Git 可回滚状态，以及可读的变更日志。

核心原则：**每次重要改动都要能回答“怎么回滚”。**

## Mandatory Rules

- 在开始重要改动前先看 `git status --short`
- 重要改动必须记录到 `docs/logs/change-journal.md`
- 优先用检查点分支、常规提交和 `git revert` 进行回滚
- 每完成一个已验证通过的 `P*.x` 工作包，立即创建一次独立 commit 检查点
- 没有验证证据的中间态，不要宣称工作包完成，也不要随意以“工作包完成”名义提交
- 不要使用 `git reset --hard`、`git checkout --` 这类破坏性回滚方式
- 如果本机未配置 `git config user.name` 和 `git config user.email`，先配置本地身份，再尝试提交

## Suggested Workflow

1. 进入任务前检查：
   - `git status --short`
   - 当前分支
   - 是否已有 journal entry
2. 对重要工作单元，创建清晰的检查点：
   - 新分支，或
   - 一次独立提交
3. 改动过程中同步更新 `docs/logs/change-journal.md`
4. 如果该工作单元对应某个 `P*.x` 工作包，先完成验证，再立即创建独立 commit 检查点
5. 完成后记录：
   - 改动目的
   - 涉及文件
   - 当前 Git 状态
   - 推荐回滚方式

## Commit Guidance

建议提交前缀：

- `docs:`
- `feat:`
- `refactor:`
- `chore:`
- `fix:`

提交信息要能回答“这次 checkpoint 保护了什么工作单元”。
如果对应某个 `P*.x` 工作包，提交信息最好能让读者直接看出它保护的是哪个工作包。

## Safe Rollback

优先顺序：

1. `git revert <commit>`
2. 切回上一个稳定分支或检查点
3. 按 `docs/logs/change-journal.md` 的手动回滚说明恢复

## Common Mistakes

- 改了很多文件却没有 journal
- 想回滚时才发现没有 checkpoint
- `P*.x` 工作包已经验证通过，却没有立即提交独立 checkpoint
- 为了图快使用破坏性命令
- 提交信息只写 `update`、`fix stuff` 这类无法定位的内容
