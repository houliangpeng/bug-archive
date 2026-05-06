# INDEX.md 格式规范

本文件描述 `docs/bugs/INDEX.md` 的生成规则，由 `Script/update_index.py` 重建。

## 位置

`docs/bugs/INDEX.md`，与 `YYYY-MM/*.md` 同级。

## 生成规则

每次归档/编辑故障文档后，Claude 调用：

```bash
python d:/skills/bug-archive/Script/update_index.py docs/bugs/
```

脚本会：

1. 递归扫描 `docs/bugs/**/*.md`，排除 `INDEX.md` 自身。
2. 解析每个 markdown 文件的 frontmatter。
3. 按 frontmatter 字段分组：严重级别、模块、时间（近 6 个月）。
4. 覆盖写入 `docs/bugs/INDEX.md`。

## 格式示例

```markdown
# 故障索引

> 共 5 条 / 最近更新：2026-05-06

## 按严重级别

### P0

- [2026-04-21 支付网关超时导致订单重复扣款](2026-04/2026-04-21-payment-double-charge.md) — payment

### P1

- [2026-04-22 用户登录后偶发被踢出，session 在并发请求下被错误覆盖](2026-04/2026-04-22-session-race.md) — auth, session

### P2

- [2026-05-01 导出的 CSV 文件编码为 UTF-8 但 Excel 打开乱码](2026-05/2026-05-01-csv-encoding.md) — export, csv

### P3

- [2026-05-03 首页轮播图在 Safari 下偶尔闪烁](2026-05/2026-05-03-safari-flicker.md) — frontend, ui

## 按模块

### auth

- [2026-04-22 用户登录后偶发被踢出，session 在并发请求下被错误覆盖](2026-04/2026-04-22-session-race.md)

### csv

- [2026-05-01 导出的 CSV 文件编码为 UTF-8 但 Excel 打开乱码](2026-05/2026-05-01-csv-encoding.md)

### export

- [2026-05-01 导出的 CSV 文件编码为 UTF-8 但 Excel 打开乱码](2026-05/2026-05-01-csv-encoding.md)

### frontend

- [2026-05-03 首页轮播图在 Safari 下偶尔闪烁](2026-05/2026-05-03-safari-flicker.md)

### payment

- [2026-04-21 支付网关超时导致订单重复扣款](2026-04/2026-04-21-payment-double-charge.md)

### session

- [2026-04-22 用户登录后偶发被踢出，session 在并发请求下被错误覆盖](2026-04/2026-04-22-session-race.md)

### ui

- [2026-05-03 首页轮播图在 Safari 下偶尔闪烁](2026-05/2026-05-03-safari-flicker.md)

## 按时间（近 6 个月）

- 2026-05: 2 条
- 2026-04: 3 条

## 标签云

- race-condition: 2 条
- redis: 1 条
- session: 1 条
- encoding: 1 条
- ui: 1 条
```

## 格式约束

1. **表头**：必须包含 `# 故障索引` 和 `> 共 N 条 / 最近更新：YYYY-MM-DD`。
2. **严重级别分组**：必须保留 P0/P1/P2/P3 四级标题，无条目时写 `（无）` 占位，保证锚点稳定。
3. **模块分组**：按字母序排列模块名称；每条下的链接为 `[date slug](YYYY-MM/YYYY-MM-DD-slug.md)`。
4. **时间线**：列出最近 6 个月（含当前月），格式为 `YYYY-MM: N 条`。
5. **标签云**：列出出现次数 ≥1 的 `tags`，按出现次数降序，格式为 `- tag-name: N 条`。
6. **链接路径**：相对 `INDEX.md` 的路径（即 `YYYY-MM/文件名`）。
7. **文件名约定**：`YYYY-MM-DD-<kebab-case-slug>.md`，slug 不超过 50 字符。

## 手动维护时的注意事项

- 如果手动新建/重命名/删除 bug 文档，请运行 `update_index.py` 重建索引，否则索引与实际文件脱节。
- 不要手工在 `INDEX.md` 末尾追加——脚本会全量重建，手工改动会被覆盖。
- `INDEX.md` 不需要 frontmatter，也不应包含在索引统计中（脚本自动排除）。
