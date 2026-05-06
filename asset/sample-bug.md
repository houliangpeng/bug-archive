---
title: 用户登录后偶发被踢出，session 在并发请求下被错误覆盖
date: 2026-04-22
severity: P1
modules: [auth, session]
status: fixed
fix-pr: https://github.com/example-org/example-app/pull/812
related-issue: https://github.com/example-org/example-app/issues/798
postmortem-by: 张三
tags: [race-condition, redis, session]
---

# 用户登录后偶发被踢出，session 在并发请求下被错误覆盖

## 现象

线上反馈用户登录后约 5–15 分钟内被随机踢出，需要重新登录。统计显示约 0.7% 的活跃 session 受影响，集中在页面加载较多并发请求的路径（如仪表盘首屏会同时发起 6+ 个 API 请求）。

报错栈（来自前端）：

```
SessionExpiredError: session not found
    at AuthMiddleware.verify (src/auth/middleware.ts:58)
    at handleRequest (src/api/router.ts:124)
```

后端 Redis 监控显示同一 session key 在 100ms 内被 SET 多次，且每次 TTL 都从 1800s 重新开始计时——但用户实际仍被踢出。

## 复现步骤

1. 用测试账号登录系统
2. 在仪表盘页同时触发 ≥ 6 个并发 API 请求（可用 `Promise.all` 在 DevTools console 内构造）
3. 等待约 30–60 秒后再次发起请求
4. 偶发返回 401 / SessionExpiredError（约 1/20 概率）

## 根因

`SessionStore.touch()` 在每次请求时执行：

```typescript
// 旧实现 src/auth/session.ts
async touch(sessionId: string) {
  const data = await redis.get(sessionId);     // 步骤 A
  if (!data) throw new SessionExpiredError();
  await redis.set(sessionId, data, 'EX', 1800); // 步骤 B
}
```

并发请求 R1、R2 同时进入：

- R1 在 A 步读到 `{ user: u1, lastAccess: t0 }`
- R2 在 A 步读到同样的 `{ user: u1, lastAccess: t0 }`
- 此时 R3 完成了登出操作，删除了 sessionId
- R1 在 B 步把已被删除的 session **重新写回** Redis，TTL 1800s
- R2 同样重新写回
- 用户在前端看似 session 还在，但其实是"幽灵 session"

而真正导致"踢出"的是另一条逻辑：登出操作在删除 Redis 后还会向另一个 Redis key（黑名单）写入 jti。后续请求验证 jti 时命中黑名单，直接 401。

简言之：**session 续期与删除没有原子化保护，导致已登出的 session 被并发请求复活，又被黑名单拦截。**

## 修复方案

把"读取-续期"改为单条 `EXPIRE` 命令，避免覆盖：

- [src/auth/session.ts:38-52](src/auth/session.ts#L38-L52) — `touch()` 改用 `redis.expire(sessionId, 1800)`，返回 0（key 不存在）时直接抛 `SessionExpiredError`
- [src/auth/session.ts:71](src/auth/session.ts#L71) — `destroy()` 改用 Redis Lua 脚本，在同一原子操作中删除 session + 写黑名单
- [tests/auth/session.race.test.ts](tests/auth/session.race.test.ts) — 新增并发回归测试，模拟 50 个并发 touch + 1 个 destroy

## 影响范围

- 受影响系统：Web 端 + 移动端，所有依赖 session 鉴权的 API
- 受影响用户：约 0.7% 活跃用户在 2026-04-15 至 2026-04-22 期间至少触发 1 次
- 数据影响：无数据损坏；用户重新登录后状态恢复正常

## 时间线

- 发现：2026-04-15 14:20（客服工单聚集）
- 定位：2026-04-21 11:00（通过 Redis MONITOR 抓到并发覆盖）
- 修复：2026-04-22 16:30（PR #812 合并）
- 上线：2026-04-22 22:00（灰度 100%）

## 检测改进

- Redis 监控增加"同一 key 在 200ms 内被 SET 多次"的告警
- 客服工单系统按"被踢出/session 失效"关键词聚类，达到阈值自动建 issue
- 单测套件加入 `tests/auth/*.race.test.ts` 模板，强制对 session 操作做并发测试

## 预防措施

- Code review checklist 增加一条："涉及 Redis 读-改-写的操作必须用 Lua 脚本或 WATCH/MULTI 保证原子性"
- 团队内部分享：[Redis 并发陷阱 wiki 链接]
- 引入 `redis-semaphore` 库统一处理需要分布式锁的场景

## 经验教训

- 不要假设"反正每次请求都会续期，session 自然不会过期"——并发下"续期"和"删除"必须保证顺序与原子性
- Redis MONITOR 是定位这类时序 bug 的最直接工具，下次先想到它

## 参考链接

- PR: https://github.com/example-org/example-app/pull/812
- Issue: https://github.com/example-org/example-app/issues/798
- 报错日志: `logs/api/2026-04-15-401-spike.log`
- 相关讨论: [Slack #incident-2026-04-15 频道]
- 参考文章: [Redis SET vs EXPIRE for session TTL](https://redis.io/docs/...)
