---
name: bug-archive
description: '把项目运行中发现并修复的 Bug/故障归档为团队共享的 Markdown 知识库；自动从对话上下文、git diff/log、运行报错日志、GitHub issue/PR 中收集信息，写入 docs/bugs/YYYY-MM/<slug>.md 并维护 INDEX.md；适用于团队复盘、知识沉淀、新人入职查阅、相似故障检索等场景。当用户提到"/bug-archive"或刚刚完成 bug 修复时调用。'
license: MIT
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Glob
  - Grep
---

# Bug 故障归档技能

## 概览

将分散在对话、commit、PR、issue、报错日志中的 bug 修复信息沉淀为结构化的团队共享知识库。

核心目标：

- 降低同类故障重复排查时间
- 为新人提供踩坑记录，加速 onboarding
- 支持按模块/严重级别/标签快速检索历史故障
- 不替代 issue tracker，而是补充"修复后的深度分析"

与 issue tracker 的边界：

- issue tracker 记录"发生了什么"和"怎么修的"（项目管理的视角）
- 本知识库记录"根因分析到代码层"和"如何防止再次发生"（技术分享的视角）

## 组件说明

1. **说明书**：`SKILL.md`（本文件）
2. **故障文档模板**：`asset/template.md`
3. **填写示例**：`asset/sample-bug.md`
4. **Frontmatter 示例**：`Metadata/bug.example.json`
5. **信息收集策略**：`Reference/COLLECTION_GUIDE.md`
6. **索引格式规范**：`Reference/INDEX_FORMAT.md`
7. **Hook 配置指南**：`Reference/HOOK_SETUP.md`
8. **索引重建脚本**：`Script/update_index.py`

## 前置要求

- Python 3.9+（用于运行 `update_index.py`）
- PyYAML（`pip install pyyaml`）
- 目标项目须为 git 仓库（用于读取 commit/diff，非 git 仓库仍可手动归档）
- 可选：`gh` CLI（用于拉取 GitHub PR/issue 信息，非 GitHub 仓库跳过即可）

## 工作流程

### Phase 1: 信息收集

从四个来源提取信息，优先级：对话上下文 > git diff/log > 报错日志 > GitHub issue/PR。详见 `Reference/COLLECTION_GUIDE.md`。

核心操作：

```bash
# git 仓库：读取最近 commit 的 diff 和文件改动
git show --stat HEAD
git log -1 --format='%H%n%s%n%an%n%ai'

# 报错日志：在常见路径下搜索
glob: logs/**/*.log, *.log, var/log/**/*.log

# GitHub PR/issue（gh 已安装时）
gh pr view --json number,title,body,url
gh issue view <NNN> --json number,title,body,url
```

### Phase 2: 结构化整理

将收集到的信息映射到模板字段。按 `asset/template.md` 的 frontmatter 和章节结构填充。

**追问必填字段**：若以下字段缺失，主动向用户确认：

- `title`：一句话概括，<60 字
- `date`：修复完成日期（YYYY-MM-DD）
- `severity`：P0/P1/P2/P3
- `modules`：涉及模块/子系统数组
- `status`：open/fixing/fixed（修复完成后通常为 fixed）
- `现象`：可观察到的异常
- `复现步骤`：1/2/3
- `根因`：到代码层的具体原因
- `修复方案`：改动概述 + `file_path:line_number`

可选字段（有则填，无则省略整段）：影响范围、时间线、检测改进、预防措施、经验教训、参考链接、frontmatter 的 `fix-pr`/`related-issue`/`postmortem-by`/`tags`。

### Phase 3: 写入故障文档

生成文件路径：

```
docs/bugs/YYYY-MM/YYYY-MM-DD-<kebab-case-slug>.md
```

- `YYYY-MM` 取自 frontmatter `date` 的年月
- `kebab-case-slug` 取自 `title` 的 kebab-case 转换，限 50 字符
- 若目录不存在则自动创建

使用 `Write` 工具写入文件。写入后检查：

- 不含 token/密码/PII（参考 `Reference/COLLECTION_GUIDE.md`「敏感信息过滤」）
- 必填字段已填充
- 修复方案含 `file_path:line_number` 引用

### Phase 4: 更新索引

运行索引脚本重建 `docs/bugs/INDEX.md`：

```bash
python d:/skills/bug-archive/Script/update_index.py docs/bugs/
```

索引按「严重级别」「模块」「时间（近 6 个月）」「标签云」四维度分组。详见 `Reference/INDEX_FORMAT.md`。

### Phase 5: 提示用户提交

不自动 commit。生成完毕后提示用户：

```
故障文档已生成：docs/bugs/2026-05/2026-05-06-session-race.md
索引已更新：docs/bugs/INDEX.md
是否需要我帮你把这两个文件加入暂存区并创建 commit？
```

若用户同意，执行：

```bash
git add docs/bugs/INDEX.md docs/bugs/2026-05/2026-05-06-session-race.md
git commit -m "docs: add incident postmortem for <title>"
```

## 输出位置约定

| 产物 | 路径模板 | 说明 |
|---|---|---|
| 故障文档 | `docs/bugs/YYYY-MM/YYYY-MM-DD-<slug>.md` | 一个 bug 一个文件 |
| 索引 | `docs/bugs/INDEX.md` | 全量重建，手工改动会被覆盖 |
| Slug 规则 | kebab-case，≤50 字符 | 从 title 自动转换 |

## 模板字段说明

| 字段 | 必填 | 说明 |
|---|---|---|
| `title` / `# <title>` | 是 | 一句话概括，<60 字 |
| `date` | 是 | 修复完成日期 YYYY-MM-DD |
| `severity` | 是 | P0 紧急 / P1 高 / P2 中 / P3 低 |
| `modules` | 是 | 涉及模块数组，如 `[auth, payment]` |
| `status` | 是 | open / fixing / fixed |
| `现象` | 是 | 可观察异常：报错、错误行为、用户感受 |
| `复现步骤` | 是 | 1. 2. 3. |
| `根因` | 是 | 到代码层的具体技术原因 |
| `修复方案` | 是 | 改动概述 + `file_path:line_number` |
| `影响范围` | 否 | 系统/用户/数据影响 |
| `时间线` | 否 | 发现→定位→修复→上线 |
| `检测改进` | 否 | 如何更早发现同类问题 |
| `预防措施` | 否 | 流程/工具/规范改进 |
| `经验教训` | 否 | 团队复盘结论 |
| `fix-pr` | 否 | 修复 PR 的完整 URL |
| `related-issue` | 否 | 关联 issue URL |
| `postmortem-by` | 否 | 复盘负责人 |
| `tags` | 否 | 技术标签数组 |

## 触发方式

- **手动调用**：用户输入 `/bug-archive` 或"归档这个 bug""写个故障文档"
- **Hook 自动建议**：配置 `PostToolUse` Hook 监听 `git commit` 含 bug 修复关键词时主动提示。详见 `Reference/HOOK_SETUP.md`
- **软触发兜底**：即使 Hook 未启用，检测到对话中出现"修好了""bug 解决了""已修复"等信号时，Claude 也会主动建议归档

## 质量审查清单

- [ ] 现象描述具体到报错信息或错误数据，而非"系统出错了"
- [ ] 根因回答"为什么会发生"，定位到代码层（假设/边界/并发/配置）
- [ ] 修复方案含 `file_path:line_number` 引用，可直接跳转
- [ ] 已检查不含 token/密码/PII/完整内网 URL
- [ ] `severity` 分级合理（P0=全链路不可用，P1=核心功能受影响，P2=局部，P3=体验）
- [ ] `INDEX.md` 已被 `update_index.py` 重建，与实际文件一致

## 安全说明

- 不写入 API key、token、密码、连接字符串、PII
- 不自动推送代码，commit 由用户确认后执行
- 不修改 `.claude/settings.json`，Hook 配置由用户通过 `update-config` skill 或手动完成
- 若对话中出现完整 token 等无法脱敏的信息，直接省略该段并标注 `<已脱敏>`

## 扩展建议

- 在 CI 中增加 `update_index.py` 校验：确保提交 PR 时 INDEX.md 与实际文件一致
- 按模块/严重级别生成月度统计报告（可扩展 `update_index.py` 输出 JSON）
- 与 Linear / Jira 双向同步：在 frontmatter 增加 `linear-id` / `jira-id` 字段
- 引入搜索脚本：支持按关键词检索 `docs/bugs/**/*.md` 的内容（不仅索引标题）
