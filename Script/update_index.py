#!/usr/bin/env python3
"""
重建故障知识库索引 INDEX.md。

用法:
    python update_index.py docs/bugs/

依赖:
    PyYAML (pip install pyyaml)
"""

import argparse
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import yaml


def parse_args():
    parser = argparse.ArgumentParser(description="重建故障知识库索引 INDEX.md")
    parser.add_argument("dir", type=Path, help="docs/bugs/ 目录路径")
    return parser.parse_args()


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.MULTILINE)
    if len(parts) < 3:
        return {}
    try:
        return yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        return {}


def extract_date_from_path(path: Path) -> str:
    name = path.stem
    m = re.match(r"^(\d{4}-\d{2}-\d{2})-", name)
    if m:
        return m.group(1)
    return ""


def normalize_modules(modules_raw):
    if isinstance(modules_raw, str):
        return [m.strip() for m in modules_raw.split(",") if m.strip()]
    if isinstance(modules_raw, list):
        return [str(m).strip() for m in modules_raw if str(m).strip()]
    return []


def normalize_tags(tags_raw):
    if isinstance(tags_raw, str):
        return [t.strip() for t in tags_raw.split(",") if t.strip()]
    if isinstance(tags_raw, list):
        return [str(t).strip() for t in tags_raw if str(t).strip()]
    return []


def main():
    args = parse_args()
    bugs_dir = args.dir.resolve()
    index_path = bugs_dir / "INDEX.md"

    if not bugs_dir.is_dir():
        print(f"错误: 目录不存在: {bugs_dir}", file=sys.stderr)
        sys.exit(1)

    docs = []

    for md_path in bugs_dir.rglob("*.md"):
        if md_path.name == "INDEX.md":
            continue

        try:
            content = md_path.read_text(encoding="utf-8")
        except Exception as e:
            print(
                f"警告: 读取失败: {md_path.relative_to(bugs_dir)} ({e})",
                file=sys.stderr,
            )
            continue

        fm = parse_frontmatter(content)
        if not fm:
            print(
                f"警告: 跳过无 frontmatter 的文件: {md_path.relative_to(bugs_dir)}",
                file=sys.stderr,
            )
            continue

        rel_path = md_path.relative_to(bugs_dir).as_posix()

        date_str = str(fm.get("date", ""))
        if not date_str:
            date_str = extract_date_from_path(md_path)

        try:
            doc_date = datetime.strptime(date_str, "%Y-%m-%d")
        except (ValueError, TypeError):
            doc_date = datetime.fromtimestamp(md_path.stat().st_mtime)

        title = str(fm.get("title", md_path.stem))

        severity = str(fm.get("severity", "P3")).strip().upper()
        if severity not in ("P0", "P1", "P2", "P3"):
            severity = "P3"

        modules = normalize_modules(fm.get("modules", []))
        tags = normalize_tags(fm.get("tags", []))

        docs.append(
            {
                "path": rel_path,
                "date": doc_date,
                "date_str": doc_date.strftime("%Y-%m-%d"),
                "title": title,
                "severity": severity,
                "modules": modules,
                "tags": tags,
            }
        )

    docs.sort(key=lambda x: x["date"], reverse=True)

    severity_groups = {"P0": [], "P1": [], "P2": [], "P3": []}
    module_groups = defaultdict(list)
    tag_counter = Counter()
    time_counter = Counter()

    now = datetime.now()
    six_months_ago = now - timedelta(days=180)

    for d in docs:
        severity_groups[d["severity"]].append(d)
        for m in d["modules"]:
            module_groups[m].append(d)
        for t in d["tags"]:
            tag_counter[t] += 1
        if d["date"] >= six_months_ago:
            ym = d["date"].strftime("%Y-%m")
            time_counter[ym] += 1

    lines = [
        "# 故障索引",
        "",
        f"> 共 {len(docs)} 条 / 最近更新：{now.strftime('%Y-%m-%d')}",
        "",
    ]

    lines.append("## 按严重级别")
    lines.append("")
    for sev in ("P0", "P1", "P2", "P3"):
        lines.append(f"### {sev}")
        lines.append("")
        items = severity_groups[sev]
        if not items:
            lines.append("（无）")
        else:
            for d in items:
                mod_str = ", ".join(d["modules"]) if d["modules"] else "—"
                lines.append(
                    f"- [{d['date_str']} {d['title']}]({d['path']}) — {mod_str}"
                )
        lines.append("")

    lines.append("## 按模块")
    lines.append("")
    for mod in sorted(module_groups.keys(), key=str.lower):
        lines.append(f"### {mod}")
        lines.append("")
        for d in module_groups[mod]:
            lines.append(f"- [{d['date_str']} {d['title']}]({d['path']})")
        lines.append("")

    lines.append("## 按时间（近 6 个月）")
    lines.append("")
    months = []
    current = now.replace(day=1)
    for _ in range(6):
        months.append(current.strftime("%Y-%m"))
        if current.month == 1:
            current = current.replace(year=current.year - 1, month=12)
        else:
            current = current.replace(month=current.month - 1)
    for ym in months:
        count = time_counter.get(ym, 0)
        lines.append(f"- {ym}: {count} 条")
    lines.append("")

    if tag_counter:
        lines.append("## 标签云")
        lines.append("")
        for tag, count in tag_counter.most_common():
            lines.append(f"- {tag}: {count} 条")
        lines.append("")

    try:
        index_path.write_text("\n".join(lines), encoding="utf-8")
        print(f"已重建索引: {index_path}")
    except Exception as e:
        print(f"错误: 写入索引失败: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
