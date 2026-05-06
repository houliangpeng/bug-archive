# 信息收集策略

本文件描述 `bug-archive` skill 在生成故障文档时，如何从四个来源收集信息并映射到模板字段。

## 收集原则

- **语义整合而非机械堆砌**：从来源拿到的原始信息（diff、log、PR 正文）不要直接粘贴整段；Claude 应当读取后用自己的话归纳到对应字段。
- **优先级从高到低**：对话上下文 > git diff/log > 报错日志 > issue/PR。当字段冲突时以前者为准（对话中的最新结论最权威）。
- **失败可降级**：任何来源失败都不应阻塞文档生成，跳过即可，必填字段缺失则向用户追问。
- **敏感信息过滤**：见末尾「敏感信息过滤」段。

## 来源 1：当前对话上下文（必有）

**作用**：填充「现象」「复现步骤」「根因」「修复方案」「经验教训」。

**操作**：Claude 直接从最近的对话内容中提取——这是最重要、信息密度最高的来源。

**关键提示**：
- 「现象」不要用"系统出现 bug"这种空话，要写出具体表象（报错信息、错误数据、用户感受）。
- 「根因」必须回答"为什么会发生"，到代码层（哪个假设错了、哪个边界没考虑、哪个并发场景没保护）。
- 「修复方案」必须包含 `file_path:line_number` 形式的代码引用。

## 来源 2：git diff / log（git 仓库内可用）

**作用**：辅助填充「修复方案」段（改动文件清单）、frontmatter 的 `date`、`fix-pr`（如能解析出 PR 编号）。

**命令**：

```bash
# 最近一次 commit 的 metadata
git log -1 --format='%H%n%s%n%an%n%ai'

# 最近一次 commit 的 diff 概要（按文件）
git show --stat HEAD

# 完整 diff（按需，控制规模）
git show HEAD

# 如果修复跨多个 commit，分析最近 N 个
git log -N --oneline
```

**字段映射**：

| 提取内容 | 写入字段 |
|---|---|
| commit 中改动的文件路径 | 修复方案 段 — 文件清单 |
| 改动行号区间（diff hunks） | 修复方案 段 — `file_path:line_number` |
| commit author date | frontmatter `date` |
| commit message 中的 `(#NNN)` 或 `Closes #NNN` | frontmatter `fix-pr` / `related-issue` |

**失败回退**：非 git 仓库（`git rev-parse --git-dir` 失败）时跳过此来源，由 Claude 从对话中估算修复涉及的文件。

## 来源 3：运行报错日志（按需）

**作用**：填充「现象」段附录，附上原始堆栈或日志片段（10–30 行即可，不要整文件粘贴）。

**操作**：

```bash
# 常见日志路径
ls -la logs/ log/ var/log/ 2>/dev/null

# 找到最近修改的日志
find logs/ -name '*.log' -mtime -7 2>/dev/null | head
```

用 `Glob` 找候选文件（`**/*.log`、`logs/**`、`*.err`），用 `Read` 读取最近的报错段落。**只截取与该 bug 直接相关的报错堆栈**，不要附整个日志文件。

**字段映射**：原始堆栈 → 「现象」段末尾的代码块。

**失败回退**：找不到日志文件或日志过大时，向用户询问"有没有相关报错日志路径？"，无回应则跳过。

## 来源 4：GitHub issue/PR（GitHub 仓库且 `gh` 可用时）

**作用**：填充「参考链接」「时间线」，以及 frontmatter 的 `fix-pr`、`related-issue`、`postmortem-by`（PR 作者）。

**前置检测**：

```bash
gh --version >/dev/null 2>&1 || echo "gh-not-installed"
git remote get-url origin | grep -q github.com || echo "not-github"
```

**操作**：

```bash
# 当前分支关联的 PR（若已开 PR）
gh pr view --json number,title,body,author,createdAt,mergedAt,url

# 通过 commit message 中的 #NNN 拉取关联 issue
gh issue view <NNN> --json number,title,body,createdAt,closedAt,url

# 列出最近 merged 的 PR（fallback：从 commit hash 反查）
gh pr list --search '<commit-hash>' --state merged --json number,title,url
```

**字段映射**：

| 提取内容 | 写入字段 |
|---|---|
| PR url | frontmatter `fix-pr` + 「参考链接」 |
| PR author | frontmatter `postmortem-by`（仅在用户未指定时） |
| issue url | frontmatter `related-issue` + 「参考链接」 |
| issue createdAt | 「时间线」— 发现 |
| PR mergedAt | 「时间线」— 修复 |
| PR body 中的 "Resolves" / "Closes" | 关联 issue 编号 |

**失败回退**：`gh` 未安装或非 GitHub 仓库时跳过；不要尝试用 web fetch 替代（避免认证问题）。

## 字段优先级冲突示例

如果对话上下文说"是张三修的"，但 PR 作者是 lisi-bot：以**对话**为准，写"张三"，因为人比 bot 账号更准确。

如果对话上下文给出修复 PR #810，但 git log 显示最近 merge 是 #812：以 **git log** 为准并向用户确认（人在对话中可能记错编号）。

## 敏感信息过滤

写入故障文档前，Claude 必须检查并**剔除**以下内容：

- API key、token、密码、连接字符串（即使 mask 部分也不要写）
- 完整的内网 URL / IP（保留 `*.internal.example` 形式即可）
- 用户 PII（邮箱、手机号、身份证、姓名——除非是团队成员的可公开身份）
- 客户/合作方专有名称（除非用户明确允许）

替代写法：
- `API key sk-...truncated` 改写为 `API key`
- `https://prod-db.internal.acme.com` 改写为 `<生产数据库内网地址>`
- 用户邮箱 `alice@customer.com` 改写为 `<用户邮箱>` 或 `alice@<customer-domain>`

如果对话中有敏感信息无法清洗（例如完整 token 出现在堆栈），直接省略该段，并在该段写一行 `<已脱敏：原始堆栈含 token>` 提示读者。
