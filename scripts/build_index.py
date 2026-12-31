#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
"""Build deterministic JSON indexes under data/index/."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from common import (
    ENTRY_FILE_RE,
    EVIDENCE_GATES,
    find_industry,
    find_subindustry,
    load_yaml_file,
    parse_frontmatter,
    resolve_root,
)
from validate import Validator

INDEX_SCHEMA_VERSION = 1


class IndexBuildError(RuntimeError):
    """Raised when validation prevents a trustworthy index build."""

    def __init__(self, messages: list[str]) -> None:
        super().__init__("索引生成失败")
        self.messages = messages


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _entry_url(industry: str, subindustry: str, base: str, language: str) -> str:
    prefix = "en/" if language == "en" else ""
    return f"{prefix}industries/{industry}/{subindustry}/entries/{base}/"


def _entry_record(
    root: Path,
    industry: str,
    subindustry: str,
    base: str,
    zh_path: Path,
    en_path: Path | None,
    zh_meta: dict[str, Any],
    en_meta: dict[str, Any] | None,
) -> dict[str, Any]:
    translated = en_meta is not None
    checklist = zh_meta.get("evidence_checklist", {})
    evidence_statuses: dict[str, Any] = {}
    if isinstance(checklist, dict):
        for gate in EVIDENCE_GATES:
            value = checklist.get(gate)
            evidence_statuses[gate] = value.get("status") if isinstance(value, dict) else None

    return {
        "id": zh_meta["id"],
        "date": zh_meta["date"],
        "updated": zh_meta["updated"],
        "slug": base[11:],
        "industry": industry,
        "subindustry": subindustry,
        "type": zh_meta["type"],
        "status": zh_meta["status"],
        "impact": zh_meta["impact"],
        "confidence": zh_meta["confidence"],
        "stage": zh_meta["stage"],
        "scope": zh_meta["scope"],
        "attribution": zh_meta["attribution"],
        "valence": zh_meta["valence"],
        "revolution_dims": zh_meta["revolution_dims"],
        "evidence_checklist": evidence_statuses,
        "translation": zh_meta["translation"],
        "translation_status": zh_meta["translation_status"],
        "languages": ["zh", "en"] if translated else ["zh"],
        "title": {
            "zh": zh_meta["title"],
            "en": en_meta["title"] if en_meta is not None else None,
        },
        "summary": {
            "zh": zh_meta["summary"],
            "en": en_meta["summary"] if en_meta is not None else None,
        },
        "negative_impacts": {
            "zh": zh_meta["negative_impacts"],
            "en": en_meta["negative_impacts"] if en_meta is not None else None,
        },
        "tags": zh_meta["tags"],
        "sources": zh_meta["sources"],
        "paths": {
            "zh": zh_path.relative_to(root).as_posix(),
            "en": en_path.relative_to(root).as_posix() if en_path is not None else None,
        },
        "urls": {
            "zh": _entry_url(industry, subindustry, base, "zh"),
            "en": _entry_url(industry, subindustry, base, "en"),
        },
    }


def _collect_entries(
    root: Path,
    taxonomy: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, dict[str, str]]]:
    records: list[dict[str, Any]] = []
    bodies: dict[str, dict[str, str]] = {}
    industries_dir = root / "industries"

    for industry_entry in taxonomy.get("industries", []):
        industry = industry_entry["id"]
        industry_dir = industries_dir / industry
        if not industry_dir.is_dir():
            continue
        for sub_entry in industry_entry.get("subindustries", []):
            subindustry = sub_entry["id"]
            entries_dir = industry_dir / subindustry / "entries"
            if not entries_dir.is_dir():
                continue

            groups: dict[str, dict[str, Path]] = {}
            for path in sorted(entries_dir.iterdir()):
                if not path.is_file() or not path.name.endswith(".md"):
                    continue
                match = ENTRY_FILE_RE.fullmatch(path.name)
                if match is None:
                    continue
                base = f"{match.group('date')}-{match.group('slug')}"
                language = "en" if match.group("en") else "zh"
                groups.setdefault(base, {})[language] = path

            for base in sorted(groups):
                group = groups[base]
                zh_path = group.get("zh")
                en_path = group.get("en")
                if zh_path is None:
                    # The validator reports missing Chinese primary files.
                    continue
                try:
                    zh_meta, zh_body = parse_frontmatter(
                        zh_path.read_text(encoding="utf-8"),
                        zh_path.relative_to(root).as_posix(),
                    )
                except (OSError, ValueError) as exc:
                    raise IndexBuildError([str(exc)]) from exc
                en_meta: dict[str, Any] | None = None
                en_body = ""
                if en_path is not None:
                    try:
                        en_meta, en_body = parse_frontmatter(
                            en_path.read_text(encoding="utf-8"),
                            en_path.relative_to(root).as_posix(),
                        )
                    except (OSError, ValueError) as exc:
                        raise IndexBuildError([str(exc)]) from exc

                record = _entry_record(
                    root,
                    industry,
                    subindustry,
                    base,
                    zh_path,
                    en_path,
                    zh_meta,
                    en_meta,
                )
                records.append(record)
                bodies[record["id"]] = {"zh": zh_body, "en": en_body}

    records.sort(key=lambda item: item["id"])
    records.sort(key=lambda item: item["date"], reverse=True)
    return records, bodies


def _search_documents(
    entries: list[dict[str, Any]],
    bodies: dict[str, dict[str, str]],
    language: str,
) -> list[dict[str, Any]]:
    documents: list[dict[str, Any]] = []
    for entry in entries:
        path = entry["paths"].get(language)
        if path is None:
            continue
        title = entry["title"].get(language) or entry["title"]["zh"]
        summary = entry["summary"].get(language) or entry["summary"]["zh"]
        negative = (
            entry["negative_impacts"].get(language)
            or entry["negative_impacts"]["zh"]
        )
        body = bodies[entry["id"]].get(language, "")
        text = "\n".join(
            [title, summary, negative, " ".join(entry["tags"]), body]
        )
        documents.append(
            {
                "id": entry["id"],
                "language": language,
                "title": title,
                "summary": summary,
                "tags": entry["tags"],
                "text": text,
                "industry": entry["industry"],
                "subindustry": entry["subindustry"],
                "type": entry["type"],
                "stage": entry["stage"],
                "valence": entry["valence"],
                "status": entry["status"],
                "url": entry["urls"][language],
                "path": path,
            }
        )
    return documents


def generate_indexes(root: Path) -> dict[str, Any]:
    """Validate the repository and (re)write all index artifacts."""
    validator = Validator(root)
    validator.run()
    if validator.errors:
        raise IndexBuildError(validator.errors)

    taxonomy_path = root / "data" / "taxonomy.yaml"
    taxonomy = load_yaml_file(taxonomy_path)
    entries, bodies = _collect_entries(root, taxonomy)

    counts: dict[tuple[str, str], int] = {}
    for entry in entries:
        key = (entry["industry"], entry["subindustry"])
        counts[key] = counts.get(key, 0) + 1

    industries_payload: list[dict[str, Any]] = []
    for industry_entry in taxonomy.get("industries", []):
        industry_id = industry_entry["id"]
        subs_payload: list[dict[str, Any]] = []
        for sub_entry in industry_entry.get("subindustries", []):
            sub_id = sub_entry["id"]
            subs_payload.append(
                {
                    "id": sub_id,
                    "name": {
                        "zh": sub_entry.get("name_zh", sub_id),
                        "en": sub_entry.get("name_en", sub_id),
                    },
                    "status": sub_entry.get("status", "active"),
                    "aliases": list(sub_entry.get("aliases", [])),
                    "path": f"industries/{industry_id}/{sub_id}",
                    "entry_count": counts.get((industry_id, sub_id), 0),
                }
            )
        industries_payload.append(
            {
                "id": industry_id,
                "name": {
                    "zh": industry_entry.get("name_zh", industry_id),
                    "en": industry_entry.get("name_en", industry_id),
                },
                "status": industry_entry.get("status", "active"),
                "aliases": list(industry_entry.get("aliases", [])),
                "path": f"industries/{industry_id}",
                "entry_count": sum(item["entry_count"] for item in subs_payload),
                "subindustries": subs_payload,
            }
        )

    industries_index = {
        "schema_version": INDEX_SCHEMA_VERSION,
        "industries": industries_payload,
    }
    entries_index = {
        "schema_version": INDEX_SCHEMA_VERSION,
        "entries": entries,
    }
    timeline_index = {
        "schema_version": INDEX_SCHEMA_VERSION,
        "groups": _timeline_groups(entries),
    }
    search_indexes = {
        language: {
            "schema_version": INDEX_SCHEMA_VERSION,
            "language": language,
            "documents": _search_documents(entries, bodies, language),
        }
        for language in ("zh", "en")
    }

    index_dir = root / "data" / "index"
    _write_json(index_dir / "industries.json", industries_index)
    _write_json(index_dir / "entries.json", entries_index)
    _write_json(index_dir / "timeline.json", timeline_index)
    _write_json(index_dir / "search.zh.json", search_indexes["zh"])
    _write_json(index_dir / "search.en.json", search_indexes["en"])
    return {
        "industries": industries_index,
        "entries": entries_index,
        "timeline": timeline_index,
        "search": search_indexes,
    }


def _timeline_groups(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for entry in entries:
        month = entry["date"][:7]
        grouped.setdefault(month, []).append(
            {
                "id": entry["id"],
                "date": entry["date"],
                "title": entry["title"],
                "type": entry["type"],
                "stage": entry["stage"],
                "valence": entry["valence"],
                "status": entry["status"],
                "industry": entry["industry"],
                "subindustry": entry["subindustry"],
                "urls": entry["urls"],
            }
        )
    return [
        {"month": month, "entries": grouped[month]}
        for month in sorted(grouped, reverse=True)
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="生成 Project-AI-Revolution 的行业、条目、时间线与语言搜索索引。"
    )
    parser.add_argument("--root", type=Path, default=None, help="仓库根目录，默认脚本所在仓库")
    args = parser.parse_args(argv)
    root = resolve_root(args.root)

    try:
        indexes = generate_indexes(root)
    except IndexBuildError as exc:
        for message in exc.messages:
            print(f"ERROR: {message}", file=sys.stderr)
        print("索引生成失败：请先修复校验错误，再运行 python scripts/build_index.py", file=sys.stderr)
        return 1

    print(
        "索引已生成："
        f"{len(indexes['industries']['industries'])} 个行业，"
        f"{len(indexes['entries']['entries'])} 个条目 -> data/index/"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
