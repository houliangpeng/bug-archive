# Hook 自动触发配置指南

本文件说明如何配置 Claude Code 的 `PostToolUse` Hook，使得在用户执行 bug 修复相关的 `git commit` 时，自动提示归档故障文档。

## 触发原理

`PostToolUse` Hook 在每次 Claude 调用工具后执行。我们监听 `Bash` 工具的输出：当命令是 `git commit` 且 message 含 bug 修复关键词时，Hook 向 Claude 返回一段系统提示文本，让 Claude 主动询问用户"是否归档为故障文档？"

> **注意**：Hook 只能"提示建议"，不能直接调用 `/bug-archive` 或写入文件。最终归档动作仍由用户确认后，Claude 执行。

## 配置思路

1. 监听 `Bash` 工具的 `PostToolUse` 事件
2. 判断 `command` 字段是否匹配 `git commit -m "..."`
3. 判断 message 是否含以下关键词（不区分大小写）：
   - `fix:` / `bugfix:` / `hotfix:` / `quickfix:`
   - `修复` / `fix bug` / `bug fix` / `fixed`
   - `解决` / `resolve`
4. 命中时输出一段提示文本，例如：
   ```
   检测到当前提交可能与 bug 修复有关。建议运行 /bug-archive 将本次修复归档为团队故障文档。
   ```

## 配置方式

推荐使用 Claude Code 的 `/config` 命令或 `update-config` skill 配置 Hook，避免直接手写 JSON 出错。

### 方法 A：使用 update-config skill

在 Claude Code 中运行：

```
/update-config add hook PostToolUse Bash "当 git commit 含 fix/bug/修复 关键词时，提示用户是否归档为故障文档"
```

让 `update-config` 自动生成正确的 `settings.json` 条目。

### 方法 B：手动修改 settings.json

在 `~/.claude/settings.json`（全局）或 `<项目>/.claude/settings.json`（项目级）中添加：

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "echo '检测到 bug 修复提交，建议运行 /bug-archive 进行归档。'"
          }
        ]
      }
    ]
  }
}
```

> ⚠️ 以上为示意结构，具体 JSON 字段名和 Hook 入参格式请以 Claude Code 当前版本的 hook 规范为准。配置前建议先查阅官方文档或运行 `/config` 查看可用选项。

## Windows 平台注意事项

- 用户 shell 环境为 bash（Git Bash / MSYS2），Hook 命令应使用 bash 语法而非 PowerShell/CMD
- 路径分隔符使用 `/`，例如 `echo "$HOME/.claude/settings.json"`
- 避免使用 Windows 特有的引号转义规则

## 测试方式

配置完成后：

1. 进入一个测试 git 仓库
2. 运行 `git commit -m "fix: dummy bug"`
3. 观察 Claude 是否主动提示"是否归档为故障文档？"
4. 再运行 `git commit -m "feat: add feature"` 验证不触发

## 软触发兜底

即使 Hook 未启用或未命中，`bug-archive` 的 SKILL.md description 已包含足够语义（"自动从对话上下文、git diff/log、运行报错日志、GitHub issue/PR 中收集信息，写入 docs/bugs/"）。

Claude 在以下场景也会主动建议归档：
- 对话中出现"修好了"、"bug 解决了"、"已修复"等信号
- 对话中分析了根因并修改了代码
- 用户提到"总结一下这个 bug"

## 安全提醒

- Hook 只负责**提示建议**，不自动写入任何文件或调用 API
- 不要在 Hook 中解析或传递环境变量、token、密码等敏感信息
- 不要在 Hook 中执行破坏性命令（删除、覆盖、git push 等）
