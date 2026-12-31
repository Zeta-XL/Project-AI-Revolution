#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
"""Shared helpers for Project-AI-Revolution scripts."""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover - exercised only in misconfigured envs
    sys.stderr.write(
        "缺少 PyYAML，请先运行: python -m pip install -r requirements.txt\n"
    )
    raise SystemExit(2)


SLUG_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
SLUG_RE = re.compile(SLUG_PATTERN)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ENTRY_FILE_RE = re.compile(
    r"^(?P<date>\d{4}-\d{2}-\d{2})-(?P<slug>[a-z0-9]+(?:-[a-z0-9]+)*)"
    r"(?P<en>\.en)?\.md$"
)
PLACEHOLDER_RE = re.compile(r"\{\{([A-Za-z0-9_]+)\}\}")
PLACEHOLDER_TEXT_RE = re.compile(r"\{\{[^{}]+\}\}")

ENTRY_TYPES = ("event", "analysis", "overview", "dataset", "tool")
ENTRY_STATUSES = ("draft", "review", "published")
TRANSLATION_STATUSES = ("synced", "pending", "machine-draft", "review")
TRANSLATIONS = ("none", "zh-en")
CONFIDENCES = ("high", "medium", "low")
STAGES = ("signal", "trend", "revolution")
SCOPES = ("subsector", "industry", "cross_industry")
ATTRIBUTIONS = ("AI-induced", "AI-enabled/accelerated", "unclear")
VALENCES = ("positive", "negative", "mixed", "unclear", "contested")
REVOLUTION_DIMS = (
    "value_creation",
    "labor_division",
    "business_model",
    "market_structure",
    "power_distribution",
    "institutional_governance",
)
EVIDENCE_GATES = (
    "causal_contribution",
    "structural_reorganization",
    "sector_materiality",
    "durability",
    "institutional_response",
)
HARD_GATES = EVIDENCE_GATES[:4]
EVIDENCE_STATUSES = ("supported", "partial", "insufficient", "not_applicable")
SOURCE_TYPES = ("official", "report", "paper", "news", "data", "legal", "community")
TAXONOMY_STATUSES = ("active", "planned", "deprecated")
L_LEVELS = ("L0", "L1", "L2", "L3", "L4")

ENTRY_REQUIRED_FIELDS = (
    "id",
    "title",
    "lang",
    "translation",
    "translation_status",
    "date",
    "updated",
    "industry",
    "subindustry",
    "type",
    "status",
    "impact",
    "confidence",
    "stage",
    "scope",
    "attribution",
    "valence",
    "revolution_dims",
    "evidence_checklist",
    "counterevidence",
    "distribution_impact",
    "negative_impacts",
    "evidence_notes",
    "tags",
    "summary",
    "sources",
)

PAIR_METADATA_FIELDS = (
    "id",
    "translation",
    "translation_status",
    "date",
    "updated",
    "industry",
    "subindustry",
    "type",
    "status",
    "impact",
    "confidence",
    "stage",
    "scope",
    "attribution",
    "valence",
    "revolution_dims",
    "evidence_checklist",
    "counterevidence",
    "distribution_impact",
    "negative_impacts",
    "evidence_notes",
    "tags",
    "sources",
)


class _StringDateLoader(yaml.SafeLoader):
    """PyYAML loader that keeps ISO dates as strings.

    Project frontmatter and source metadata specify dates as strings. Keeping
    them as strings avoids date/datetime comparison surprises in validation.
    """


_StringDateLoader.yaml_implicit_resolvers = {
    key: [
        resolver
        for resolver in resolvers
        if resolver[0] != "tag:yaml.org,2002:timestamp"
    ]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def resolve_root(value: str | Path | None) -> Path:
    """Resolve --root, defaulting to the repository containing this script."""
    if value is None or str(value) == "":
        return Path(__file__).resolve().parents[1]
    return Path(value).expanduser().resolve()


def load_yaml_text(text: str, source: str = "<string>") -> Any:
    try:
        return yaml.load(text, Loader=_StringDateLoader)
    except yaml.YAMLError as exc:
        raise ValueError(f"{source}: YAML 解析失败：{exc}") from exc


def load_yaml_file(path: Path) -> Any:
    try:
        return load_yaml_text(path.read_text(encoding="utf-8"), str(path))
    except OSError as exc:
        raise ValueError(f"{path}: 无法读取：{exc}") from exc


def parse_frontmatter(text: str, source: str = "<string>") -> tuple[dict[str, Any], str]:
    """Return (frontmatter, body) for a Markdown file with leading YAML frontmatter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError(f"{source}: 缺少 YAML frontmatter（首行应为 ---）")
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        raise ValueError(f"{source}: YAML frontmatter 未闭合（缺少结束 ---）")
    raw = "\n".join(lines[1:end])
    data = load_yaml_text(raw, source)
    if not isinstance(data, dict):
        raise ValueError(f"{source}: YAML frontmatter 必须是映射")
    body = "\n".join(lines[end + 1 :])
    return data, body


def ensure_list(value: Any) -> bool:
    return isinstance(value, list)


def is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def is_valid_slug(value: Any) -> bool:
    return isinstance(value, str) and bool(SLUG_RE.fullmatch(value))


def is_valid_date(value: Any) -> bool:
    if not isinstance(value, str) or not DATE_RE.fullmatch(value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def is_http_url(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def find_industry(taxonomy: Any, industry_id: str) -> dict[str, Any] | None:
    if not isinstance(taxonomy, dict) or not isinstance(taxonomy.get("industries"), list):
        return None
    for industry in taxonomy["industries"]:
        if isinstance(industry, dict) and industry.get("id") == industry_id:
            return industry
    return None


def find_subindustry(industry: dict[str, Any], subindustry_id: str) -> dict[str, Any] | None:
    subs = industry.get("subindustries")
    if not isinstance(subs, list):
        return None
    for sub in subs:
        if isinstance(sub, dict) and sub.get("id") == subindustry_id:
            return sub
    return None


def render_template(text: str, values: dict[str, Any]) -> str:
    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in values:
            return str(values[key])
        return match.group(0)

    return PLACEHOLDER_RE.sub(replace, text)


def find_placeholders(text: str) -> list[str]:
    return sorted(set(PLACEHOLDER_RE.findall(text)))


def yaml_scalar(value: str) -> str:
    """Render a string as a safe YAML scalar (double-quoted, UTF-8 preserved)."""
    return json.dumps(value, ensure_ascii=False)
