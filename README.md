# bug-archive

一个 Claude Code 技能（skill），用于将项目运行中发现并修复的 Bug/故障归档为团队共享的 Markdown 知识库。

## 功能

- **信息自动收集**：从对话上下文、git diff/log、运行报错日志、GitHub issue/PR 中自动提取故障信息
- **结构化模板**：核心字段必填 + 可选字段灵活补充，既保证复盘深度又降低记录摩擦
- **自动索引维护**：按严重级别、模块、时间、标签四维度自动生成 `INDEX.md`，支持快速检索
- **团队共享**：产物随项目仓库 git 管理，新人 onboarding 时可直接查阅历史踩坑记录

## 适用场景

- 线上故障修复后的深度复盘（根因到代码层）
- 团队知识沉淀，避免同类故障重复排查
- 相似故障快速检索（按模块 / 标签 / 严重级别）
- 新人入职时的"踩坑记录"阅读

## 前置要求

- Python 3.9+
- PyYAML (`pip install pyyaml`)
- 目标项目须为 git 仓库（可选，用于读取 commit/diff）
- 可选：`gh` CLI（用于拉取 GitHub PR/issue 信息）

## 安装与使用

1. 将本仓库克隆到 Claude Code skills 目录：
   ```bash
   git clone https://github.com/houliangpeng/bug-archive.git ~/.claude/skills/bug-archive
   # 或 Windows: %USERPROFILE%\.claude\skills\bug-archive
   ```

2. 在 Claude Code 对话中使用：
   ```
   /bug-archive
   ```
   或在 bug 修复完成后说"归档这个 bug"。

3. 可选：配置 `PostToolUse` Hook，在 `git commit` 含修复关键词时自动提示归档（详见 `Reference/HOOK_SETUP.md`）。

## 目录结构

```
bug-archive/
├── SKILL.md                          # 主说明书
├── Script/
│   └── update_index.py               # 索引重建脚本
├── Reference/
│   ├── COLLECTION_GUIDE.md           # 信息收集策略
│   ├── INDEX_FORMAT.md               # 索引格式规范
│   └── HOOK_SETUP.md                 # Hook 配置指南
├── Metadata/
│   └── bug.example.json              # frontmatter 字段示例
└── asset/
    ├── template.md                    # 故障文档模板
    └── sample-bug.md                  # 完整填写示例
```

## 输出示例

故障文档：
```
docs/bugs/2026-05/2026-05-06-session-race.md
```

自动维护的索引：
```
docs/bugs/INDEX.md
```

## 触发方式

- **手动**：`/bug-archive` 或"归档这个 bug"
- **Hook 自动建议**：配置 `PostToolUse` Hook，在 `git commit` 含 `fix:`/`bugfix:` 等关键词时主动提示
- **软触发**：即使未配置 Hook，Claude 检测到"修好了""bug 解决了"等信号时也会主动建议归档

## 模板字段

| 字段 | 必填 | 说明 |
|---|---|---|
| `title` / `# <title>` | 是 | 一句话概括，<60 字 |
| `date` | 是 | 修复完成日期 |
| `severity` | 是 | P0 紧急 / P1 高 / P2 中 / P3 低 |
| `modules` | 是 | 涉及模块数组 |
| `status` | 是 | open / fixing / fixed |
| `现象` / `复现步骤` / `根因` / `修复方案` | 是 | 核心复盘内容 |
| `影响范围` / `时间线` / `检测改进` / `预防措施` / `经验教训` | 否 | 可选深度分析 |
| `fix-pr` / `related-issue` / `postmortem-by` / `tags` | 否 | 可选元数据 |

## 扩展建议

- CI 中增加 `update_index.py` 校验，确保提交时索引与实际文件一致
- 按模块/严重级别生成月度统计报告
- 与 Linear / Jira 双向同步

## License

MIT
