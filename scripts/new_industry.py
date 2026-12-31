#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
"""Create industry/subindustry directories from templates and update taxonomy."""

from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

from common import (
    find_industry,
    find_placeholders,
    find_subindustry,
    is_nonempty_str,
    is_valid_slug,
    load_yaml_file,
    load_yaml_text,
    render_template,
    resolve_root,
    yaml_scalar,
)

INDUSTRY_HEADER_RE = re.compile(r"^  - id:\s*(.+?)\s*$")
SUBINDUSTRY_HEADER_RE = re.compile(r"^      - id:\s*(.+?)\s*$")


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _strip_scalar_quotes(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _read_taxonomy(root: Path) -> tuple[Path, str, dict[str, Any]]:
    path = root / "data" / "taxonomy.yaml"
    if not path.is_file():
        raise ValueError(f"未找到分类表：{path}")
    text = path.read_text(encoding="utf-8")
    data = load_yaml_file(path)
    if not isinstance(data, dict) or not isinstance(data.get("industries"), list):
        raise ValueError(f"{path}: 顶层必须包含 industries 列表")
    return path, text, data


def _read_templates(root: Path) -> dict[str, str]:
    templates_dir = root / "templates" / "industry"
    names = ("_meta.yaml", "README.md", "README.en.md")
    contents: dict[str, str] = {}
    for name in names:
        path = templates_dir / name
        if not path.is_file():
            raise ValueError(f"缺少行业模板：{path}")
        contents[name] = path.read_text(encoding="utf-8")
    return contents


def _render_industry(
    templates: dict[str, str],
    industry_id: str,
    name_zh: str,
    name_en: str,
    updated: str,
) -> dict[str, str]:
    values = {
        "id": industry_id,
        "name_zh": name_zh,
        "name_en": name_en,
        "updated": updated,
    }
    rendered: dict[str, str] = {}
    for name, text in templates.items():
        result = render_template(text, values)
        remaining = find_placeholders(result)
        if remaining:
            raise ValueError(f"模板 {name} 中仍有未替换占位符：{', '.join(remaining)}")
        rendered[name] = result
    return rendered


def _write_industry_files(directory: Path, rendered: dict[str, str]) -> None:
    for name, text in rendered.items():
        (directory / name).write_text(text, encoding="utf-8")


def _ensure_entries_directory(sub_dir: Path) -> None:
    entries_dir = sub_dir / "entries"
    entries_dir.mkdir(parents=True, exist_ok=True)
    (entries_dir / ".gitkeep").touch()


def _industry_block(
    industry_id: str,
    name_zh: str,
    name_en: str,
    subindustry_id: str,
    sub_name_zh: str,
    sub_name_en: str,
) -> list[str]:
    return [
        f"  - id: {industry_id}",
        f"    name_zh: {yaml_scalar(name_zh)}",
        f"    name_en: {yaml_scalar(name_en)}",
        "    status: active",
        "    subindustries:",
        f"      - id: {subindustry_id}",
        f"        name_zh: {yaml_scalar(sub_name_zh)}",
        f"        name_en: {yaml_scalar(sub_name_en)}",
        "        status: active",
    ]


def _subindustry_block(
    subindustry_id: str, name_zh: str, name_en: str
) -> list[str]:
    return [
        f"      - id: {subindustry_id}",
        f"        name_zh: {yaml_scalar(name_zh)}",
        f"        name_en: {yaml_scalar(name_en)}",
        "        status: active",
    ]


def _append_industry(text: str, block: list[str]) -> str:
    return text.rstrip() + "\n\n" + "\n".join(block) + "\n"


def _append_subindustry(text: str, parent_id: str, block: list[str]) -> str:
    lines = text.splitlines()
    industry_start = None
    for index, line in enumerate(lines):
        match = INDUSTRY_HEADER_RE.match(line)
        if match and _strip_scalar_quotes(match.group(1)) == parent_id:
            industry_start = index
            break
    if industry_start is None:
        raise ValueError(f"在 data/taxonomy.yaml 中找不到行业：{parent_id}")

    industry_end = len(lines)
    for index in range(industry_start + 1, len(lines)):
        if INDUSTRY_HEADER_RE.match(lines[index]):
            industry_end = index
            break

    sub_header = None
    for index in range(industry_start + 1, industry_end):
        if re.match(r"^\s{4}subindustries:\s*(?:#.*)?$", lines[index]):
            sub_header = index
            break
    if sub_header is None:
        raise ValueError(f"行业 {parent_id} 下找不到 subindustries 列表")

    sub_end = industry_end
    for index in range(sub_header + 1, industry_end):
        stripped = lines[index].strip()
        if stripped and not stripped.startswith("#") and _indent(lines[index]) <= 4:
            sub_end = index
            break

    last_content = sub_header
    for index in range(sub_header + 1, sub_end):
        if lines[index].strip() and _indent(lines[index]) >= 6:
            last_content = index

    new_lines = lines[: last_content + 1] + block + lines[last_content + 1 :]
    return "\n".join(new_lines) + "\n"


def _ensure_parent_directory(
    root: Path,
    templates: dict[str, str],
    taxonomy: dict[str, Any],
    industry_id: str,
    updated: str,
) -> Path:
    industry_dir = root / "industries" / industry_id
    if industry_dir.exists():
        return industry_dir
    industry = find_industry(taxonomy, industry_id)
    if industry is None:
        raise ValueError(f"分类表中找不到行业：{industry_id}")
    rendered = _render_industry(
        templates,
        industry_id,
        str(industry.get("name_zh", "")),
        str(industry.get("name_en", "")),
        updated,
    )
    industry_dir.mkdir(parents=True, exist_ok=True)
    _write_industry_files(industry_dir, rendered)
    return industry_dir


def _scaffold_from_taxonomy(
    root: Path,
    templates: dict[str, str],
    taxonomy: dict[str, Any],
    updated: str,
) -> tuple[int, int, int, int]:
    industries = taxonomy.get("industries")
    if not isinstance(industries, list):
        raise ValueError("data/taxonomy.yaml 顶层必须包含 industries 列表")

    created_industries = 0
    created_subindustries = 0
    skipped_industries = 0
    skipped_subindustries = 0
    industries_root = root / "industries"
    industries_root.mkdir(parents=True, exist_ok=True)

    for industry in industries:
        if not isinstance(industry, dict) or industry.get("status") != "active":
            continue
        industry_id = industry.get("id")
        name_zh = industry.get("name_zh")
        name_en = industry.get("name_en")
        if not is_valid_slug(industry_id):
            raise ValueError(f"行业 id 不是合法 kebab-case：{industry_id!r}")
        if not is_nonempty_str(name_zh) or not is_nonempty_str(name_en):
            raise ValueError(f"行业 {industry_id} 缺少中文或英文名称")

        industry_dir = industries_root / industry_id
        if industry_dir.exists():
            if not industry_dir.is_dir():
                raise ValueError(f"行业路径不是目录：{industry_dir}")
            skipped_industries += 1
        else:
            rendered = _render_industry(
                templates, industry_id, name_zh, name_en, updated
            )
            industry_dir.mkdir()
            _write_industry_files(industry_dir, rendered)
            created_industries += 1

        subs = industry.get("subindustries")
        if not isinstance(subs, list):
            raise ValueError(f"行业 {industry_id} 的 subindustries 必须是列表")
        for sub in subs:
            if not isinstance(sub, dict) or sub.get("status") != "active":
                continue
            sub_id = sub.get("id")
            sub_name_zh = sub.get("name_zh")
            sub_name_en = sub.get("name_en")
            if not is_valid_slug(sub_id):
                raise ValueError(f"细分 id 不是合法 kebab-case：{sub_id!r}")
            if not is_nonempty_str(sub_name_zh) or not is_nonempty_str(sub_name_en):
                raise ValueError(f"细分 {industry_id}/{sub_id} 缺少中文或英文名称")

            sub_dir = industry_dir / sub_id
            if sub_dir.exists():
                if not sub_dir.is_dir():
                    raise ValueError(f"细分路径不是目录：{sub_dir}")
                _ensure_entries_directory(sub_dir)
                skipped_subindustries += 1
                continue
            rendered = _render_industry(
                templates, sub_id, sub_name_zh, sub_name_en, updated
            )
            sub_dir.mkdir()
            _write_industry_files(sub_dir, rendered)
            _ensure_entries_directory(sub_dir)
            created_subindustries += 1

    return (
        created_industries,
        created_subindustries,
        skipped_industries,
        skipped_subindustries,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="创建行业/细分目录（同步 data/taxonomy.yaml）并生成双语 README 与 _meta.yaml。"
    )
    parser.add_argument("--root", type=Path, default=None, help="仓库根目录，默认脚本所在仓库")
    parser.add_argument(
        "--parent",
        help="已有行业 id；给出时在它下面新增细分（此时 --id 为细分 id）",
    )
    parser.add_argument(
        "--from-taxonomy",
        action="store_true",
        help="按现有 taxonomy 批量创建所有缺失的 active 行业/细分目录，不修改分类表",
    )
    parser.add_argument("--id", help="新行业 id，或 --parent 下的细分 id")
    parser.add_argument("--name-zh", help="中文名称")
    parser.add_argument("--name-en", help="英文名称")
    parser.add_argument("--subindustry-id", help="新行业时的首个细分 id")
    parser.add_argument("--subindustry-name-zh", help="新行业时首个细分的中文名称")
    parser.add_argument("--subindustry-name-en", help="新行业时首个细分的英文名称")
    args = parser.parse_args(argv)

    root = resolve_root(args.root)
    try:
        taxonomy_path, taxonomy_text, taxonomy = _read_taxonomy(root)
        templates = _read_templates(root)
        updated = date.today().isoformat()

        if args.from_taxonomy:
            conflicting = [
                flag
                for flag, value in (
                    ("--id", args.id),
                    ("--name-zh", args.name_zh),
                    ("--name-en", args.name_en),
                    ("--parent", args.parent),
                    ("--subindustry-id", args.subindustry_id),
                    ("--subindustry-name-zh", args.subindustry_name_zh),
                    ("--subindustry-name-en", args.subindustry_name_en),
                )
                if value is not None
            ]
            if conflicting:
                raise ValueError(
                    "--from-taxonomy 不能与以下参数同时使用："
                    + ", ".join(conflicting)
                )
            counts = _scaffold_from_taxonomy(root, templates, taxonomy, updated)
            print(
                "已按 taxonomy 补齐目录："
                f"新建行业 {counts[0]}、细分 {counts[1]}；"
                f"跳过已存在行业 {counts[2]}、细分 {counts[3]}"
            )
            return 0

        if not is_nonempty_str(args.id):
            raise ValueError("缺少 --id（批量模式请使用 --from-taxonomy）")
        if not is_nonempty_str(args.name_zh) or not is_nonempty_str(args.name_en):
            raise ValueError("--name-zh 与 --name-en 不能为空")
        if not is_valid_slug(args.id):
            raise ValueError(f"id 不是合法 kebab-case：{args.id}")

        if args.parent:
            parent_id = args.parent
            sub_id = args.id
            if not is_valid_slug(parent_id):
                raise ValueError(f"--parent 不是合法 kebab-case：{parent_id}")
            if args.subindustry_id:
                raise ValueError("使用 --parent 时，--id 即新细分 id，不要再传 --subindustry-id")
            parent = find_industry(taxonomy, parent_id)
            if parent is None:
                raise ValueError(f"分类表中找不到行业：{parent_id}")
            if parent.get("status") != "active":
                raise ValueError(f"只能向 active 行业新增细分：{parent_id}（当前 {parent.get('status')}）")
            if find_subindustry(parent, sub_id) is not None:
                raise ValueError(f"行业 {parent_id} 下已存在细分：{sub_id}")
            sub_dir = root / "industries" / parent_id / sub_id
            if sub_dir.exists():
                raise ValueError(f"细分目录已存在：{sub_dir}")

            block = _subindustry_block(sub_id, args.name_zh, args.name_en)
            new_text = _append_subindustry(taxonomy_text, parent_id, block)
            parsed = load_yaml_text(new_text, str(taxonomy_path))
            new_parent = find_industry(parsed, parent_id)
            if new_parent is None or find_subindustry(new_parent, sub_id) is None:
                raise ValueError("更新后的分类表未能确认新增细分，请检查 data/taxonomy.yaml 格式")

            industry_dir = _ensure_parent_directory(
                root, templates, taxonomy, parent_id, updated
            )
            rendered_sub = _render_industry(
                templates, sub_id, args.name_zh, args.name_en, updated
            )
            sub_dir.mkdir()
            _write_industry_files(sub_dir, rendered_sub)
            _ensure_entries_directory(sub_dir)
            taxonomy_path.write_text(new_text, encoding="utf-8")

            print(f"已创建细分目录：{sub_dir.relative_to(root).as_posix()}")
            print(f"已更新分类表：{taxonomy_path.relative_to(root).as_posix()}")
            print(f"行业目录：{industry_dir.relative_to(root).as_posix()}")
            return 0

        industry_id = args.id
        if find_industry(taxonomy, industry_id) is not None:
            raise ValueError(f"分类表中已存在行业：{industry_id}")
        if not is_nonempty_str(args.subindustry_id) or not is_nonempty_str(
            args.subindustry_name_zh
        ) or not is_nonempty_str(args.subindustry_name_en):
            raise ValueError(
                "新建行业时必须同时提供 --subindustry-id、--subindustry-name-zh、--subindustry-name-en"
            )
        if not is_valid_slug(args.subindustry_id):
            raise ValueError(
                f"--subindustry-id 不是合法 kebab-case：{args.subindustry_id}"
            )

        industry_dir = root / "industries" / industry_id
        sub_dir = industry_dir / args.subindustry_id
        if industry_dir.exists() or sub_dir.exists():
            raise ValueError(f"目录已存在：{industry_dir}")

        block = _industry_block(
            industry_id,
            args.name_zh,
            args.name_en,
            args.subindustry_id,
            args.subindustry_name_zh,
            args.subindustry_name_en,
        )
        new_text = _append_industry(taxonomy_text, block)
        parsed = load_yaml_text(new_text, str(taxonomy_path))
        new_industry = find_industry(parsed, industry_id)
        if new_industry is None or find_subindustry(
            new_industry, args.subindustry_id
        ) is None:
            raise ValueError("更新后的分类表未能确认新增行业/细分，请检查 data/taxonomy.yaml 格式")

        rendered_industry = _render_industry(
            templates, industry_id, args.name_zh, args.name_en, updated
        )
        rendered_sub = _render_industry(
            templates,
            args.subindustry_id,
            args.subindustry_name_zh,
            args.subindustry_name_en,
            updated,
        )
        industry_dir.mkdir(parents=True)
        _write_industry_files(industry_dir, rendered_industry)
        sub_dir.mkdir()
        _write_industry_files(sub_dir, rendered_sub)
        _ensure_entries_directory(sub_dir)
        taxonomy_path.write_text(new_text, encoding="utf-8")

        print(f"已创建行业目录：{industry_dir.relative_to(root).as_posix()}")
        print(f"已创建细分目录：{sub_dir.relative_to(root).as_posix()}")
        print(f"已更新分类表：{taxonomy_path.relative_to(root).as_posix()}")
        return 0
    except (ValueError, OSError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
