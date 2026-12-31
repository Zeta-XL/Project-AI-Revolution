#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
"""Create a bilingual entry skeleton from templates."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

from common import (
    ATTRIBUTIONS,
    CONFIDENCES,
    ENTRY_TYPES,
    SCOPES,
    SOURCE_TYPES,
    STAGES,
    VALENCES,
    find_industry,
    find_placeholders,
    find_subindustry,
    is_nonempty_str,
    is_valid_date,
    is_valid_slug,
    load_yaml_file,
    render_template,
    resolve_root,
)


def _replace_line(text: str, key: str, value: str) -> str:
    pattern = re.compile(rf"^{re.escape(key)}:.*$", re.M)
    if not pattern.search(text):
        raise ValueError(f"模板缺少字段行：{key}")
    return pattern.sub(f"{key}: {value}", text, count=1)


def _replace_tags(text: str, tags: list[str]) -> str:
    pattern = re.compile(r"^tags:\s*\[\]\s*$", re.M)
    if not pattern.search(text):
        raise ValueError("模板缺少空 tags 行")
    replacement = "tags: " + json.dumps(tags, ensure_ascii=False)
    return pattern.sub(replacement, text, count=1)


def _render(
    template: str,
    values: dict[str, str],
    args: argparse.Namespace,
    tags: list[str],
) -> str:
    text = render_template(template, values)
    text = _replace_line(text, "impact", str(args.impact))
    text = _replace_line(text, "confidence", args.confidence)
    text = _replace_line(text, "stage", args.stage)
    text = _replace_line(text, "scope", args.scope)
    text = _replace_line(text, "attribution", args.attribution)
    text = _replace_line(text, "valence", args.valence)
    text = _replace_tags(text, tags)
    return text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="在指定行业/细分下创建中英条目文件骨架（默认 draft + pending）。"
    )
    parser.add_argument("--root", type=Path, default=None, help="仓库根目录，默认脚本所在仓库")
    parser.add_argument("--industry", required=True, help="行业 id")
    parser.add_argument("--subindustry", required=True, help="细分 id")
    parser.add_argument("--slug", required=True, help="条目 slug（kebab-case）")
    parser.add_argument("--date", default=date.today().isoformat(), help="条目日期 YYYY-MM-DD")
    parser.add_argument("--type", dest="entry_type", choices=ENTRY_TYPES, default="event")
    parser.add_argument("--title", default=None, help="中文标题；未提供则保留占位符")
    parser.add_argument("--title-en", default=None, help="英文标题；未提供则保留占位符")
    parser.add_argument("--summary", default=None, help="中文摘要；未提供则保留占位符")
    parser.add_argument("--summary-en", default=None, help="英文摘要；未提供则保留占位符")
    parser.add_argument("--tag", action="append", dest="tags", default=None, help="标签，可重复")
    parser.add_argument("--impact", type=int, choices=range(1, 6), default=3)
    parser.add_argument("--confidence", choices=CONFIDENCES, default="low")
    parser.add_argument("--stage", choices=STAGES, default="signal")
    parser.add_argument("--scope", choices=SCOPES, default="subsector")
    parser.add_argument("--attribution", choices=ATTRIBUTIONS, default="unclear")
    parser.add_argument("--valence", choices=VALENCES, default="unclear")
    parser.add_argument("--source-title", default=None)
    parser.add_argument("--source-publisher", default=None)
    parser.add_argument("--source-type", choices=SOURCE_TYPES, default=None)
    parser.add_argument("--source-url", default=None)
    parser.add_argument("--source-published", default=None, help="来源发布日期 YYYY-MM-DD")
    parser.add_argument("--source-accessed", default=None, help="来源访问日期 YYYY-MM-DD")
    args = parser.parse_args(argv)

    root = resolve_root(args.root)
    try:
        if not is_valid_date(args.date):
            raise ValueError(f"--date 不是合法日期：{args.date}")
        if not is_valid_slug(args.slug):
            raise ValueError(f"--slug 不是合法 kebab-case：{args.slug}")
        if args.source_published is not None and not is_valid_date(args.source_published):
            raise ValueError(f"--source-published 不是合法日期：{args.source_published}")
        if args.source_accessed is not None and not is_valid_date(args.source_accessed):
            raise ValueError(f"--source-accessed 不是合法日期：{args.source_accessed}")
        tags = args.tags or ["ai"]
        for tag in tags:
            if not is_valid_slug(tag):
                raise ValueError(f"标签不是合法 kebab-case：{tag}")
        if any(not is_nonempty_str(tag) for tag in tags):
            raise ValueError("标签不能为空")
        if args.source_url is not None and not (
            args.source_url.startswith("http://") or args.source_url.startswith("https://")
        ):
            raise ValueError("--source-url 必须是 http(s) URL")

        taxonomy_path = root / "data" / "taxonomy.yaml"
        if not taxonomy_path.is_file():
            raise ValueError(f"未找到分类表：{taxonomy_path}")
        taxonomy = load_yaml_file(taxonomy_path)
        industry = find_industry(taxonomy, args.industry)
        if industry is None:
            raise ValueError(f"分类表中找不到行业：{args.industry}")
        subindustry = find_subindustry(industry, args.subindustry)
        if subindustry is None:
            raise ValueError(
                f"行业 {args.industry} 下找不到细分：{args.subindustry}"
            )
        if industry.get("status") != "active" or subindustry.get("status") != "active":
            raise ValueError(
                f"只能为 active 分类新增条目：{args.industry}/{args.subindustry} "
                f"（当前 {industry.get('status')}/{subindustry.get('status')}）"
            )

        industry_dir = root / "industries" / args.industry / args.subindustry
        if not industry_dir.is_dir():
            raise ValueError(
                f"内容目录不存在：{industry_dir}；请先运行 scripts/new_industry.py 创建行业/细分目录"
            )
        entries_dir = industry_dir / "entries"
        entries_dir.mkdir(exist_ok=True)

        base = f"{args.date}-{args.slug}"
        zh_path = entries_dir / f"{base}.md"
        en_path = entries_dir / f"{base}.en.md"
        if zh_path.exists() or en_path.exists():
            raise ValueError(f"条目文件已存在：{zh_path.name} 或 {en_path.name}")

        template_dir = root / "templates" / "entry"
        zh_template_path = template_dir / "entry.md"
        en_template_path = template_dir / "entry.en.md"
        if not zh_template_path.is_file() or not en_template_path.is_file():
            raise ValueError(f"缺少条目模板：{template_dir}")
        zh_template = zh_template_path.read_text(encoding="utf-8")
        en_template = en_template_path.read_text(encoding="utf-8")

        entry_id = f"{args.industry}/{args.subindustry}/{base}"
        values: dict[str, str] = {
            "id": entry_id,
            "date": args.date,
            "updated": date.today().isoformat(),
            "industry": args.industry,
            "subindustry": args.subindustry,
            "type": args.entry_type,
            "title": args.title if args.title is not None else "{{title}}",
            "title_en": args.title_en if args.title_en is not None else "{{title_en}}",
            "summary": args.summary if args.summary is not None else "{{summary}}",
            "summary_en": args.summary_en if args.summary_en is not None else "{{summary_en}}",
        }
        optional_sources = {
            "source_title": args.source_title,
            "source_publisher": args.source_publisher,
            "source_type": args.source_type,
            "source_url": args.source_url,
            "source_published": args.source_published,
            "source_accessed": args.source_accessed,
        }
        values.update(
            {key: value for key, value in optional_sources.items() if value is not None}
        )

        zh_text = _render(zh_template, values, args, tags)
        en_text = _render(en_template, values, args, tags)
        zh_path.write_text(zh_text, encoding="utf-8")
        en_path.write_text(en_text, encoding="utf-8")

        remaining = sorted(set(find_placeholders(zh_text) + find_placeholders(en_text)))
        print(f"已创建条目：{zh_path.relative_to(root).as_posix()}")
        print(f"已创建英文骨架：{en_path.relative_to(root).as_posix()}")
        print(f"id：{entry_id}")
        print("状态：status=draft，translation_status=pending")
        if remaining:
            print(f"仍需替换的占位符：{', '.join('{{' + key + '}}' for key in remaining)}")
        else:
            print("frontmatter 占位符已全部替换。")
        return 0
    except (ValueError, OSError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
