#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
"""Validate taxonomy, industry directories, and bilingual entry files."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

from common import (
    ATTRIBUTIONS,
    CONFIDENCES,
    ENTRY_FILE_RE,
    ENTRY_STATUSES,
    ENTRY_TYPES,
    EVIDENCE_GATES,
    EVIDENCE_STATUSES,
    HARD_GATES,
    L_LEVELS,
    PAIR_METADATA_FIELDS,
    PLACEHOLDER_TEXT_RE,
    REVOLUTION_DIMS,
    SCOPES,
    SOURCE_TYPES,
    STAGES,
    TAXONOMY_STATUSES,
    TRANSLATION_STATUSES,
    TRANSLATIONS,
    VALENCES,
    find_industry,
    find_subindustry,
    find_placeholders,
    is_http_url,
    is_nonempty_str,
    is_valid_date,
    is_valid_slug,
    load_yaml_file,
    parse_frontmatter,
    resolve_root,
)

REQUIRED_SECTIONS = {
    "zh-CN": (
        "## 发生了什么",
        "## 为什么重要",
        "## 谁受影响",
        "## 证据与来源",
        "## 不确定性或反方观点",
    ),
    "en": (
        "## What Happened",
        "## Why It Matters",
        "## Who Is Affected",
        "## Evidence and Sources",
        "## Uncertainty and Counterarguments",
    ),
}

PAIR_FREE_TEXT_FIELDS = (
    "counterevidence",
    "distribution_impact",
    "negative_impacts",
    "evidence_notes",
)

LINK_EXCLUDED_DIRS = {
    ".git",
    ".venv",
    "__pycache__",
    "node_modules",
    "site",
    ".site-src",
    "tmp",
}
LINK_TARGET_RE = re.compile(r"\]\(((?:[^()\n]|\([^()\n]*\))+)\)")
REFERENCE_DEF_RE = re.compile(r"^\s{0,3}(?:>\s*)*\[[^\]\n]+\]:\s*(.+?)\s*$")
BLOCKQUOTE_MARKER_RE = re.compile(r"^ {0,3}> ?")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def _strip_blockquotes(line: str, limit: int | None = None) -> tuple[int, str]:
    """Remove leading blockquote markers, optionally only up to *limit*."""
    depth = 0
    remaining = line
    while limit is None or depth < limit:
        match = BLOCKQUOTE_MARKER_RE.match(remaining)
        if match is None:
            break
        depth += 1
        remaining = remaining[match.end():]
    return depth, remaining


def _is_fence_opening(content: str) -> tuple[str, int] | None:
    match = FENCE_RE.match(content)
    if match is None:
        return None
    marker, info = match.groups()
    # A backtick fence's info string may not contain a backtick.
    if marker[0] == "`" and "`" in info:
        return None
    return marker[0], len(marker)


def _is_fence_closing(content: str, fence_char: str, fence_len: int) -> bool:
    match = FENCE_RE.match(content)
    if match is None:
        return False
    marker, tail = match.groups()
    return (
        marker[0] == fence_char
        and len(marker) >= fence_len
        and not tail.strip()
    )


def _strip_inline_code(line: str) -> str:
    """Remove backtick code spans, including multi-backtick spans."""
    result: list[str] = []
    index = 0
    length = len(line)
    while index < length:
        if line[index] != "`":
            result.append(line[index])
            index += 1
            continue
        run_start = index
        index += 1
        while index < length and line[index] == "`":
            index += 1
        run_len = index - run_start
        search = index
        closing_end = -1
        while search < length:
            if line[search] != "`":
                search += 1
                continue
            candidate_start = search
            search += 1
            while search < length and line[search] == "`":
                search += 1
            if search - candidate_start == run_len:
                closing_end = search
                break
        if closing_end == -1:
            result.append(line[run_start:index])
            continue
        index = closing_end
    return "".join(result)


def _checklist_statuses(meta: dict[str, Any]) -> dict[str, Any] | None:
    checklist = meta.get("evidence_checklist")
    if not isinstance(checklist, dict):
        return None
    result: dict[str, Any] = {}
    for gate in EVIDENCE_GATES:
        item = checklist.get(gate)
        if isinstance(item, dict):
            result[gate] = item.get("status")
        else:
            result[gate] = None
    return result


class Validator:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.id_locations: dict[str, set[str]] = {}
        self.industry_count = 0
        self.subindustry_count = 0
        self.entry_file_count = 0

    def rel(self, path: Path) -> str:
        try:
            return path.relative_to(self.root).as_posix()
        except ValueError:
            return str(path)

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warning(self, message: str) -> None:
        self.warnings.append(message)

    def error_at(self, path: Path, message: str) -> None:
        self.error(f"{self.rel(path)}: {message}")

    def warning_at(self, path: Path, message: str) -> None:
        self.warning(f"{self.rel(path)}: {message}")

    def run(self) -> None:
        taxonomy = self.validate_taxonomy()
        if taxonomy is not None:
            self.validate_industries(taxonomy)
        for entry_id, locations in self.id_locations.items():
            if len(locations) > 1:
                self.error(
                    f"条目 id 重复：{entry_id}（{', '.join(sorted(locations))}）"
                )
        self.validate_links()

    # ------------------------------------------------------------------- links
    @staticmethod
    def _link_destination(raw: str) -> str:
        destination = raw.strip()
        if destination.startswith("<"):
            end = destination.find(">")
            if end != -1:
                return destination[1:end].strip()
        if not destination:
            return ""
        return destination.split(None, 1)[0]

    def validate_link_target(
        self, source: Path, line_number: int, raw_destination: str
    ) -> None:
        destination = self._link_destination(raw_destination)
        if not destination or destination.startswith("#") or destination.startswith("//"):
            return
        parsed = urlsplit(destination)
        if parsed.scheme or parsed.netloc:
            return
        target_path = unquote(parsed.path)
        if not target_path:
            return

        root = self.root.resolve()
        if target_path.startswith("/"):
            target = (root / target_path.lstrip("/")).resolve()
        else:
            target = (source.parent / target_path).resolve()
        try:
            target.relative_to(root)
        except ValueError:
            self.error_at(
                source,
                f"第 {line_number} 行：内部链接目标超出仓库：{destination}",
            )
            return
        if not target.exists():
            self.error_at(
                source,
                f"第 {line_number} 行：内部链接目标不存在：{target_path}",
            )

    def validate_links(self) -> None:
        for path in sorted(self.root.rglob("*.md")):
            relative = path.relative_to(self.root)
            if any(part in LINK_EXCLUDED_DIRS for part in relative.parts):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as exc:
                self.error_at(path, f"无法读取 Markdown：{exc}")
                continue

            in_fence = False
            fence_char = ""
            fence_len = 0
            fence_quote_depth = 0
            for line_number, line in enumerate(text.splitlines(), 1):
                if in_fence:
                    quote_depth, content = _strip_blockquotes(
                        line, fence_quote_depth
                    )
                    if quote_depth < fence_quote_depth:
                        # The blockquote containing the fence ended.
                        in_fence = False
                    else:
                        if _is_fence_closing(content, fence_char, fence_len):
                            in_fence = False
                        continue

                _, content = _strip_blockquotes(line)
                opening = _is_fence_opening(content)
                if opening is not None:
                    fence_char, fence_len = opening
                    fence_quote_depth = _strip_blockquotes(line)[0]
                    in_fence = True
                    continue

                visible = _strip_inline_code(line)
                for match in LINK_TARGET_RE.finditer(visible):
                    self.validate_link_target(path, line_number, match.group(1))
                reference = REFERENCE_DEF_RE.match(visible)
                if reference:
                    self.validate_link_target(path, line_number, reference.group(1))

    # ------------------------------------------------------------------ taxonomy
    def _collect_aliases(
        self, value: Any, location: str, alias_locations: list[tuple[str, str]]
    ) -> None:
        if not isinstance(value, list):
            self.error(f"{location}: aliases 必须是列表")
            return
        for index, alias in enumerate(value):
            if not is_valid_slug(alias):
                self.error(f"{location}[{index}]: 不是合法 kebab-case：{alias!r}")
                continue
            alias_locations.append((alias, f"{location}[{index}]"))

    def validate_taxonomy(self) -> dict[str, Any] | None:
        path = self.root / "data" / "taxonomy.yaml"
        if not path.is_file():
            self.error_at(path, "缺少分类表")
            return None
        try:
            data = load_yaml_file(path)
        except ValueError as exc:
            self.error(str(exc))
            return None
        if not isinstance(data, dict):
            self.error_at(path, "顶层必须是映射")
            return None
        industries = data.get("industries")
        if not isinstance(industries, list):
            self.error_at(path, "顶层必须包含 industries 列表")
            return None
        if not industries:
            self.warning_at(path, "industries 为空")

        all_ids: set[str] = set()
        industry_ids: set[str] = set()
        alias_locations: list[tuple[str, str]] = []

        for index, industry in enumerate(industries):
            location = f"data/taxonomy.yaml: industries[{index}]"
            if not isinstance(industry, dict):
                self.error(f"{location}: 必须是映射")
                continue
            for field in ("id", "name_zh", "name_en", "status"):
                if field not in industry:
                    self.error(f"{location}: 缺少字段 {field}")
            industry_id = industry.get("id")
            if not is_valid_slug(industry_id):
                self.error(f"{location}: id 不是合法 kebab-case：{industry_id!r}")
            else:
                all_ids.add(industry_id)
                if industry_id in industry_ids:
                    self.error(f"{location}: 行业 id 重复：{industry_id}")
                industry_ids.add(industry_id)
            for field in ("name_zh", "name_en"):
                if field in industry and not is_nonempty_str(industry.get(field)):
                    self.error(f"{location}: {field} 必须是非空字符串")
            status = industry.get("status")
            if status is not None and status not in TAXONOMY_STATUSES:
                self.error(f"{location}: status 非法：{status!r}")
            if "aliases" in industry:
                self._collect_aliases(
                    industry["aliases"], f"{location}.aliases", alias_locations
                )

            subs = industry.get("subindustries")
            if not isinstance(subs, list):
                self.error(f"{location}: subindustries 必须是列表")
                continue
            if not subs:
                self.error(f"{location}: subindustries 至少需要 1 个细分")
                continue
            sub_ids: set[str] = set()
            for sub_index, sub in enumerate(subs):
                sub_location = f"{location}.subindustries[{sub_index}]"
                if not isinstance(sub, dict):
                    self.error(f"{sub_location}: 必须是映射")
                    continue
                for field in ("id", "name_zh", "name_en", "status"):
                    if field not in sub:
                        self.error(f"{sub_location}: 缺少字段 {field}")
                sub_id = sub.get("id")
                if not is_valid_slug(sub_id):
                    self.error(f"{sub_location}: id 不是合法 kebab-case：{sub_id!r}")
                else:
                    all_ids.add(sub_id)
                    if sub_id in sub_ids:
                        self.error(f"{sub_location}: 细分 id 在同一行业内重复：{sub_id}")
                    sub_ids.add(sub_id)
                for field in ("name_zh", "name_en"):
                    if field in sub and not is_nonempty_str(sub.get(field)):
                        self.error(f"{sub_location}: {field} 必须是非空字符串")
                sub_status = sub.get("status")
                if sub_status is not None and sub_status not in TAXONOMY_STATUSES:
                    self.error(f"{sub_location}: status 非法：{sub_status!r}")
                if "aliases" in sub:
                    self._collect_aliases(
                        sub["aliases"], f"{sub_location}.aliases", alias_locations
                    )

        aliases_by_value: dict[str, list[str]] = {}
        for alias, location in alias_locations:
            aliases_by_value.setdefault(alias, []).append(location)
        for alias, locations in aliases_by_value.items():
            if alias in all_ids:
                for location in locations:
                    self.error(f"{location}: 别名 {alias} 与现用 id 冲突")
            if len(locations) > 1:
                self.error(f"aliases 重复：{alias}（{', '.join(locations)}）")

        return data

    # ---------------------------------------------------------------- directories
    def validate_industries(self, taxonomy: dict[str, Any]) -> None:
        industries_root = self.root / "industries"
        if not industries_root.exists():
            return
        if not industries_root.is_dir():
            self.error_at(industries_root, "必须是目录")
            return

        for industry_dir in sorted(industries_root.iterdir()):
            if industry_dir.name.startswith("."):
                continue
            if not industry_dir.is_dir():
                self.error_at(industry_dir, "industries/ 下只能放行业目录")
                continue
            self.industry_count += 1
            industry_id = industry_dir.name
            if not is_valid_slug(industry_id):
                self.error_at(industry_dir, f"行业目录名不是合法 kebab-case：{industry_id}")
                continue
            industry = find_industry(taxonomy, industry_id)
            if industry is None:
                self.error_at(industry_dir, f"taxonomy 中找不到行业：{industry_id}")
                continue
            if industry.get("status") != "active":
                self.error_at(
                    industry_dir,
                    f"分类状态不是 active：{industry.get('status')!r}",
                )
                continue

            self.validate_meta(industry_dir, industry_id, industry, "行业")
            self.validate_readmes(industry_dir)
            if (industry_dir / "entries").exists():
                self.error_at(
                    industry_dir / "entries",
                    "行业目录下不应直接放 entries/，条目应位于细分目录下",
                )

            for child in sorted(industry_dir.iterdir()):
                if child.name in {"_meta.yaml", "README.md", "README.en.md", "entries"}:
                    continue
                if child.name.startswith("."):
                    continue
                if not child.is_dir():
                    self.error_at(child, "行业目录下出现意外文件")
                    continue
                self.subindustry_count += 1
                sub_id = child.name
                if not is_valid_slug(sub_id):
                    self.error_at(child, f"细分目录名不是合法 kebab-case：{sub_id}")
                    continue
                sub = find_subindustry(industry, sub_id)
                if sub is None:
                    self.error_at(child, f"taxonomy 的行业 {industry_id} 中找不到细分：{sub_id}")
                    continue
                if sub.get("status") != "active":
                    self.error_at(
                        child,
                        f"细分状态不是 active：{sub.get('status')!r}",
                    )
                    continue

                self.validate_meta(child, sub_id, sub, "细分")
                self.validate_readmes(child)
                entries_dir = child / "entries"
                if not entries_dir.is_dir():
                    self.error_at(entries_dir, "缺少 entries/ 目录")
                else:
                    self.validate_entries_dir(industry_id, sub_id, entries_dir)

    def validate_meta(
        self, directory: Path, expected_id: str, taxonomy_entry: dict[str, Any], kind: str
    ) -> None:
        meta_path = directory / "_meta.yaml"
        if not meta_path.is_file():
            self.error_at(meta_path, "缺少目录元信息文件")
            return
        try:
            text = meta_path.read_text(encoding="utf-8")
            data = load_yaml_file(meta_path)
        except (OSError, ValueError) as exc:
            self.error(str(exc))
            return
        if not isinstance(data, dict):
            self.error_at(meta_path, "顶层必须是映射")
            return
        for field in ("id", "name_zh", "name_en", "status", "updated"):
            if field not in data:
                self.error_at(meta_path, f"缺少字段 {field}")
        if data.get("id") != expected_id:
            self.error_at(
                meta_path, f"{kind} id 应为 {expected_id}，实际为 {data.get('id')!r}"
            )
        for field in ("name_zh", "name_en"):
            if data.get(field) != taxonomy_entry.get(field):
                self.error_at(
                    meta_path,
                    f"{field} 与 taxonomy 不一致（taxonomy: {taxonomy_entry.get(field)!r}）",
                )
        if data.get("status") != taxonomy_entry.get("status"):
            self.error_at(
                meta_path,
                f"status 与 taxonomy 不一致（taxonomy: {taxonomy_entry.get('status')!r}）",
            )
        if "updated" in data and not is_valid_date(data.get("updated")):
            self.error_at(meta_path, "updated 不是 YYYY-MM-DD 日期")
        if find_placeholders(text):
            self.error_at(meta_path, "仍有模板占位符")

    def validate_readmes(self, directory: Path) -> None:
        for name in ("README.md", "README.en.md"):
            path = directory / name
            if not path.is_file():
                self.error_at(path, "缺少说明文件")
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except OSError as exc:
                self.error_at(path, f"无法读取：{exc}")
                continue
            if PLACEHOLDER_TEXT_RE.search(text):
                self.error_at(path, "仍有模板占位符")

    # -------------------------------------------------------------------- entries
    def validate_entries_dir(
        self, industry_id: str, sub_id: str, entries_dir: Path
    ) -> None:
        groups: dict[str, dict[str, Path]] = {}
        for path in sorted(entries_dir.iterdir()):
            if path.name.startswith(".") or not path.is_file():
                continue
            if not path.name.endswith(".md"):
                continue
            match = ENTRY_FILE_RE.fullmatch(path.name)
            if match is None:
                self.error_at(
                    path, "文件名不符合 <YYYY-MM-DD>-<slug>[.en].md"
                )
                continue
            base = f"{match.group('date')}-{match.group('slug')}"
            language = "en" if match.group("en") else "zh"
            group = groups.setdefault(base, {})
            if language in group:
                self.error_at(path, f"同一条目存在重复 {language} 文件")
                continue
            group[language] = path

        for base, group in sorted(groups.items()):
            # base starts with YYYY-MM-DD; use fixed offsets so hyphenated
            # slugs are preserved intact.
            date_str = base[:10]
            slug = base[11:]
            self.validate_entry_pair(
                industry_id,
                sub_id,
                base,
                date_str,
                slug,
                group.get("zh"),
                group.get("en"),
            )

    def _check_entry_file(
        self,
        path: Path,
        meta: dict[str, Any],
        body: str,
        text: str,
        expected_lang: str,
        expected_id: str,
        industry_id: str,
        sub_id: str,
        date_str: str,
        pair_key: str,
    ) -> None:
        def bad(message: str) -> None:
            self.error_at(path, message)

        if meta.get("id") != expected_id:
            bad(f"id 应为 {expected_id}，实际为 {meta.get('id')!r}")
        if not is_nonempty_str(meta.get("title")):
            bad("title 必须是非空字符串")
        if meta.get("lang") != expected_lang:
            bad(f"lang 应为 {expected_lang}，实际为 {meta.get('lang')!r}")
        if meta.get("translation") not in TRANSLATIONS:
            bad(f"translation 非法：{meta.get('translation')!r}")
        if meta.get("translation_status") not in TRANSLATION_STATUSES:
            bad(f"translation_status 非法：{meta.get('translation_status')!r}")

        date_value = meta.get("date")
        if not is_valid_date(date_value):
            bad(f"date 缺失或不是 YYYY-MM-DD：{date_value!r}")
        elif date_value != date_str:
            bad(f"date 与文件名不一致（文件名 {date_str}，frontmatter {date_value}）")
        updated = meta.get("updated")
        if not is_valid_date(updated):
            bad(f"updated 缺失或不是 YYYY-MM-DD：{updated!r}")
        elif updated < date_str:
            bad(f"updated ({updated}) 不得早于 date ({date_str})")

        if meta.get("industry") != industry_id:
            bad(f"industry 应为 {industry_id}，实际为 {meta.get('industry')!r}")
        if meta.get("subindustry") != sub_id:
            bad(f"subindustry 应为 {sub_id}，实际为 {meta.get('subindustry')!r}")
        if meta.get("type") not in ENTRY_TYPES:
            bad(f"type 非法：{meta.get('type')!r}")
        if meta.get("status") not in ENTRY_STATUSES:
            bad(f"status 非法：{meta.get('status')!r}")
        impact = meta.get("impact")
        if not isinstance(impact, int) or isinstance(impact, bool) or not 1 <= impact <= 5:
            bad(f"impact 必须是 1–5 的整数：{impact!r}")
        if meta.get("confidence") not in CONFIDENCES:
            bad(f"confidence 非法：{meta.get('confidence')!r}")

        stage = meta.get("stage")
        if stage not in STAGES:
            bad(f"stage 非法：{stage!r}")
        if meta.get("scope") not in SCOPES:
            bad(f"scope 非法：{meta.get('scope')!r}")
        if meta.get("attribution") not in ATTRIBUTIONS:
            bad(f"attribution 非法：{meta.get('attribution')!r}")
        if meta.get("valence") not in VALENCES:
            bad(f"valence 非法：{meta.get('valence')!r}")

        dims = meta.get("revolution_dims")
        if not isinstance(dims, list):
            bad("revolution_dims 必须是列表")
        else:
            for dimension in dims:
                if dimension not in REVOLUTION_DIMS:
                    bad(f"revolution_dims 含未知维度：{dimension!r}")
            if len(dims) != len({x for x in dims if isinstance(x, str)}):
                bad("revolution_dims 不能重复")
            if stage == "revolution" and not dims:
                bad("stage=revolution 时 revolution_dims 至少需要一项")

        checklist = meta.get("evidence_checklist")
        if not isinstance(checklist, dict):
            bad("evidence_checklist 必须是映射")
        else:
            missing_gates = [gate for gate in EVIDENCE_GATES if gate not in checklist]
            extra_gates = [gate for gate in checklist if gate not in EVIDENCE_GATES]
            if missing_gates:
                bad(f"evidence_checklist 缺少门槛：{', '.join(missing_gates)}")
            if extra_gates:
                bad(f"evidence_checklist 含未知门槛：{', '.join(extra_gates)}")
            for gate in EVIDENCE_GATES:
                if gate not in checklist:
                    continue
                item = checklist[gate]
                if not isinstance(item, dict):
                    bad(f"evidence_checklist.{gate} 必须是包含 status/note 的映射")
                    continue
                if "status" not in item or "note" not in item:
                    bad(f"evidence_checklist.{gate} 必须包含 status 与 note")
                    continue
                if item.get("status") not in EVIDENCE_STATUSES:
                    bad(
                        f"evidence_checklist.{gate}.status 非法："
                        f"{item.get('status')!r}"
                    )
                if not isinstance(item.get("note"), str):
                    bad(f"evidence_checklist.{gate}.note 必须是字符串")
                elif item.get("status") == "not_applicable" and not item["note"].strip():
                    bad(f"evidence_checklist.{gate} 为 not_applicable 时 note 必须说明理由")
            if stage == "revolution":
                for gate in HARD_GATES:
                    item = checklist.get(gate)
                    if not isinstance(item, dict) or item.get("status") != "supported":
                        bad(f"stage=revolution 时硬门槛 {gate} 必须为 supported")

        for field in (
            "counterevidence",
            "distribution_impact",
            "negative_impacts",
            "evidence_notes",
        ):
            if not is_nonempty_str(meta.get(field)):
                bad(f"{field} 必须是非空字符串")

        tags = meta.get("tags")
        if not isinstance(tags, list) or not tags:
            bad("tags 至少需要 1 个标签")
        else:
            for tag in tags:
                if not is_valid_slug(tag):
                    bad(f"tags 含非法 kebab-case：{tag!r}")
            if len(tags) != len({tag for tag in tags if isinstance(tag, str)}):
                bad("tags 不能重复")

        sources = meta.get("sources")
        if not isinstance(sources, list) or not sources:
            bad("sources 至少需要 1 条来源")
        else:
            for source_index, source in enumerate(sources):
                prefix = f"sources[{source_index}]"
                if not isinstance(source, dict):
                    bad(f"{prefix} 必须是映射")
                    continue
                for field in (
                    "title",
                    "publisher",
                    "type",
                    "url",
                    "published",
                    "accessed",
                ):
                    if field not in source:
                        bad(f"{prefix} 缺少 {field}")
                for field in ("title", "publisher"):
                    if field in source and not is_nonempty_str(source.get(field)):
                        bad(f"{prefix}.{field} 必须是非空字符串")
                if "type" in source and source.get("type") not in SOURCE_TYPES:
                    bad(f"{prefix}.type 非法：{source.get('type')!r}")
                if "url" in source and not is_http_url(source.get("url")):
                    bad(f"{prefix}.url 必须是 http(s) URL")
                published = source.get("published")
                accessed = source.get("accessed")
                if "published" in source and not is_valid_date(published):
                    bad(f"{prefix}.published 不是 YYYY-MM-DD 日期")
                if "accessed" in source and not is_valid_date(accessed):
                    bad(f"{prefix}.accessed 不是 YYYY-MM-DD 日期")
                if is_valid_date(published) and is_valid_date(accessed) and accessed < published:
                    bad(f"{prefix}.accessed 不得早于 published")
                if "archive" in source:
                    archive = source.get("archive")
                    if not isinstance(archive, str):
                        bad(f"{prefix}.archive 必须是字符串")
                    elif archive and not is_http_url(archive):
                        bad(f"{prefix}.archive 必须是 http(s) URL 或空字符串")

        if "L_level" in meta and meta.get("L_level") not in L_LEVELS:
            bad(f"L_level 非法：{meta.get('L_level')!r}")
        if find_placeholders(text):
            bad("条目中仍有模板占位符 {{...}}")

        required_sections = REQUIRED_SECTIONS[expected_lang]
        headings = [
            line.strip()
            for line in body.splitlines()
            if line.strip().startswith("## ")
        ]
        positions: list[int] = []
        missing_sections: list[str] = []
        for section in required_sections:
            try:
                positions.append(headings.index(section))
            except ValueError:
                missing_sections.append(section)
        if missing_sections:
            bad(f"正文缺少小节：{'、'.join(missing_sections)}")
        elif positions != sorted(positions):
            bad(f"正文小节顺序不符合要求：{' → '.join(required_sections)}")

    def validate_entry_pair(
        self,
        industry_id: str,
        sub_id: str,
        base: str,
        date_str: str,
        slug: str,
        zh_path: Path | None,
        en_path: Path | None,
    ) -> None:
        pair_key = f"{industry_id}/{sub_id}/{base}"
        expected_id = pair_key
        metas: dict[str, dict[str, Any]] = {}

        for language, expected_lang, path in (
            ("zh", "zh-CN", zh_path),
            ("en", "en", en_path),
        ):
            if path is None:
                continue
            self.entry_file_count += 1
            try:
                text = path.read_text(encoding="utf-8")
                meta, body = parse_frontmatter(text, self.rel(path))
            except (OSError, ValueError) as exc:
                self.error(str(exc))
                continue
            if not isinstance(meta, dict):
                self.error_at(path, "frontmatter 必须是映射")
                continue
            metas[language] = meta
            if not is_nonempty_str(meta.get("summary")):
                self.error_at(path, "summary 必须是非空字符串")
            self._check_entry_file(
                path,
                meta,
                body,
                text,
                expected_lang,
                expected_id,
                industry_id,
                sub_id,
                date_str,
                pair_key,
            )
            if isinstance(meta.get("id"), str):
                self.id_locations.setdefault(meta["id"], set()).add(pair_key)

        zh_meta = metas.get("zh")
        en_meta = metas.get("en")
        if zh_meta is None and en_meta is not None:
            self.error(f"{pair_key}: 缺少中文主稿 {base}.md")
        if zh_meta is not None and en_meta is None:
            status = zh_meta.get("translation_status")
            if status == "pending":
                self.warning(f"{pair_key}: 英文稿缺失，translation_status=pending")
            elif status in TRANSLATION_STATUSES:
                self.error(
                    f"{pair_key}: 英文稿缺失时 translation_status 必须为 pending（当前 {status}）"
                )
        if zh_meta is not None and en_meta is not None:
            for field in PAIR_METADATA_FIELDS:
                if field == "evidence_checklist" or field in PAIR_FREE_TEXT_FIELDS:
                    continue
                if zh_meta.get(field) != en_meta.get(field):
                    self.error(f"{pair_key}: 中英核心元数据不一致：{field}")
            if _checklist_statuses(zh_meta) != _checklist_statuses(en_meta):
                self.error(
                    f"{pair_key}: 中英核心元数据不一致："
                    "evidence_checklist 的门槛状态"
                )
            if zh_meta.get("translation_status") == "pending":
                self.warning(f"{pair_key}: translation_status=pending（英文稿需要人工复核）")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="校验 Project-AI-Revolution 的分类、目录与双语条目。"
    )
    parser.add_argument("--root", type=Path, default=None, help="仓库根目录，默认脚本所在仓库")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="把告警也视为失败（用于发布前严格检查）",
    )
    args = parser.parse_args(argv)
    root = resolve_root(args.root)
    validator = Validator(root)
    validator.run()

    for message in validator.errors:
        print(f"ERROR: {message}")
    for message in validator.warnings:
        print(f"WARNING: {message}")

    failed = bool(validator.errors) or (args.strict and bool(validator.warnings))
    status = "失败" if failed else "通过"
    print(
        f"校验{status}：{len(validator.errors)} 个错误，{len(validator.warnings)} 个告警；"
        f"{validator.industry_count} 个行业目录，{validator.subindustry_count} 个细分目录，"
        f"{validator.entry_file_count} 个条目文件"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
