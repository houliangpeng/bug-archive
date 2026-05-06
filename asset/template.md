---
# === 必填字段 ===
title: <一句话概括 bug，建议 < 60 字>
date: YYYY-MM-DD
severity: P2          # P0 紧急 / P1 高 / P2 中 / P3 低
modules: []           # 涉及模块/子系统，例如 [auth, payment]
status: fixed         # open / fixing / fixed

# === 可选字段（无则删除整行） ===
# fix-pr: https://github.com/org/repo/pull/123
# related-issue: https://github.com/org/repo/issues/456
# postmortem-by: <复盘人>
# tags: [regression, race-condition]
---

# <与 frontmatter title 同步>

## 现象

<可观察到的异常表现：报错信息、错误行为、用户感受。
原始报错栈、截图链接、监控告警截图等放这里。>

## 复现步骤

1. ...
2. ...
3. ...

## 根因

<具体技术原因，定位到代码层。回答"为什么会发生"，
不要只写"代码写错了"——要写清楚是哪个假设/边界/竞争/配置错了。>

## 修复方案

<改动概述 + 代码位置 file_path:line_number。
例：在 [src/auth/session.ts:42](src/auth/session.ts#L42) 增加 token 过期检查。>

<!--
======================================================================
以下为可选段，按需保留；不适用的整段删除即可。
======================================================================
-->

## 影响范围

- 受影响系统：
- 受影响用户：
- 数据影响：

## 时间线

- 发现：YYYY-MM-DD HH:MM
- 定位：YYYY-MM-DD HH:MM
- 修复：YYYY-MM-DD HH:MM
- 上线：YYYY-MM-DD HH:MM

## 检测改进

<如何更早发现这类问题：监控告警、日志埋点、单测、E2E。>

## 预防措施

<如何避免再次发生：流程、工具、代码规范、code review checklist。>

## 经验教训

<复盘结论，对团队的提醒。>

## 参考链接

- PR: #
- Issue: #
- 报错日志: <文件路径或片段>
- 相关讨论:
