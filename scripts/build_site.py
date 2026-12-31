#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
"""Generate bilingual MkDocs sources and build the strict static site."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import yaml

import build_index
from build_index import IndexBuildError
from common import load_yaml_file, resolve_root

SITE_SRC_NAME = ".site-src"
HOME_LATEST_LIMIT = 10
HOME_TIMELINE_LIMIT = 5

STAGE_LABELS = {
    "zh": {"signal": "信号", "trend": "趋势", "revolution": "革命"},
    "en": {"signal": "Signal", "trend": "Trend", "revolution": "Revolution"},
}

VALENCE_LABELS = {
    "zh": {
        "positive": "正面",
        "negative": "负面",
        "mixed": "混合",
        "unclear": "未明",
        "contested": "有争议",
    },
    "en": {
        "positive": "Positive",
        "negative": "Negative",
        "mixed": "Mixed",
        "unclear": "Unclear",
        "contested": "Contested",
    },
}

LABELS = {
    "zh": {
        "home": "首页",
        "latest": "最新条目",
        "timeline": "时间线",
        "industries": "行业导航",
        "overview": "概览",
        "tagline": "持续记录并分析 AI 给各行各业带来的变革。",
        "empty": "暂无已发布条目。",
        "view_all": "查看全部",
        "view_timeline": "查看完整时间线",
        "date": "日期",
        "entry": "条目",
        "industry": "行业",
        "stage": "阶段",
        "valence": "方向",
        "all": "全部",
        "filter_by_valence": "按方向筛选：",
        "industry_stats": "（{entries} 条条目，{subs} 个细分）",
        "sub_stats": "（{entries} 条）",
        "placeholder_note": "本页为站点骨架占位页，尚未录入内容。",
        "placeholder_industry": "该行业目录尚未建立；待内容准备完成后，本页将展示行业概述、关键参与者、AI 变革时间线与相关条目。",
        "placeholder_subindustry": "该细分目录尚未建立；待内容准备完成后，本页将展示细分概述、关键参与者、AI 变革时间线与相关条目。",
        "entry_kind": "行业",
        "sub_kind": "细分",
    },
    "en": {
        "home": "Home",
        "latest": "Latest entries",
        "timeline": "Timeline",
        "industries": "Industries",
        "overview": "Overview",
        "tagline": "Tracking how AI is transforming real industries.",
        "empty": "No published entries yet.",
        "view_all": "View all",
        "view_timeline": "View full timeline",
        "date": "Date",
        "entry": "Entry",
        "industry": "Industry",
        "stage": "Stage",
        "valence": "Direction",
        "all": "All",
        "filter_by_valence": "Filter by direction:",
        "industry_stats": " ({entries} entries, {subs} sub-industries)",
        "sub_stats": " ({entries} entries)",
        "placeholder_note": "This is a generated site scaffold page with no content yet.",
        "placeholder_industry": "This industry directory has not been created. Once content is ready, this page will provide an industry overview, key participants, an AI transformation timeline, and related entries.",
        "placeholder_subindustry": "This sub-industry directory has not been created. Once content is ready, this page will provide a sub-industry overview, key participants, an AI transformation timeline, and related entries.",
        "entry_kind": "industry",
        "sub_kind": "sub-industry",
    },
}

LANGUAGE_LINK_LINE_RE = re.compile(
    r">\s*(?:English|中文)\s*[:：].*\]\((?:README|README\.en)\.md\)"
)
MARKDOWN_EN_LINK_RE = re.compile(r"\]\(([^)\s]+?)\.en\.md(#[^)]*)?\)")


class SiteBuildError(RuntimeError):
    """Raised when site generation or strict MkDocs build fails."""


def _inline(text: Any, *, table: bool = False) -> str:
    value = " ".join(str(text).split())
    value = value.replace("\\", "\\\\")
    value = value.replace("[", "\\[").replace("]", "\\]")
    if table:
        value = value.replace("|", "\\|")
    return value


def _prepare_markdown(text: str) -> str:
    """Remove explicit language links and use base names for local links."""
    lines: list[str] = []
    for line in text.splitlines():
        if LANGUAGE_LINK_LINE_RE.fullmatch(line.strip()):
            continue
        lines.append(line)

    def rewrite(match: re.Match[str]) -> str:
        target = match.group(1)
        if "://" in target or target.startswith("mailto:"):
            return match.group(0)
        anchor = match.group(2) or ""
        return f"]({target}.md{anchor})"

    prepared = "\n".join(lines)
    prepared = MARKDOWN_EN_LINK_RE.sub(rewrite, prepared)
    if not prepared.endswith("\n"):
        prepared += "\n"
    return prepared


def _write_markdown(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _title(entry: dict[str, Any], language: str) -> str:
    return entry["title"].get(language) or entry["title"]["zh"]


def _summary(entry: dict[str, Any], language: str) -> str:
    return entry["summary"].get(language) or entry["summary"]["zh"]


def _entry_link(entry: dict[str, Any], language: str) -> str:
    del language  # source link stays a base path; i18n localizes it
    return entry["paths"]["zh"]


def _render_entry_table(
    entries: list[dict[str, Any]],
    language: str,
    industry_names: dict[str, dict[str, str]],
    subindustry_names: dict[tuple[str, str], dict[str, str]],
) -> str:
    labels = LABELS[language]
    lines = [
        f"| {labels['date']} | {labels['entry']} | {labels['industry']} | "
        f"{labels['stage']} | {labels['valence']} |",
        "|---|---|---|---|---|",
    ]
    for entry in entries:
        title = _inline(_title(entry, language), table=True)
        path = _entry_link(entry, language)
        industry_label = _inline(
            f"{industry_names[entry['industry']][language]} / "
            f"{subindustry_names[(entry['industry'], entry['subindustry'])][language]}",
            table=True,
        )
        stage_label = STAGE_LABELS[language][entry["stage"]]
        valence = entry["valence"]
        valence_label = VALENCE_LABELS[language][valence]
        valence_cell = (
            f'<span class="valence-tag" data-valence="{valence}">'
            f"{valence_label}</span>"
        )
        lines.append(
            f"| {entry['date']} | [{title}]({path}) | {industry_label} | "
            f"{stage_label} | {valence_cell} |"
        )
    return "\n".join(lines)


def _render_valence_filter(language: str) -> str:
    labels = LABELS[language]
    buttons: list[str] = [
        f'<button type="button" class="valence-filter-button is-active" '
        f'data-valence-target="all">{labels["all"]}</button>'
    ]
    for valence in ("positive", "negative", "mixed", "unclear", "contested"):
        label = VALENCE_LABELS[language][valence]
        buttons.append(
            f'<button type="button" class="valence-filter-button" '
            f'data-valence-target="{valence}">{label}</button>'
        )
    return "\n".join(
        [
            '<div class="valence-filter" data-valence-filter>',
            f'<span class="valence-filter-label">{labels["filter_by_valence"]}</span>',
            " ".join(buttons),
            "</div>",
            "",
            "<script>",
            "(function () {",
            "  var controls = document.querySelector('[data-valence-filter]');",
            "  if (!controls) { return; }",
            "  var buttons = controls.querySelectorAll(",
            "    'button[data-valence-target]'",
            "  );",
            "  var rows = document.querySelectorAll(",
            "    'article table tbody tr'",
            "  );",
            "  Array.prototype.forEach.call(buttons, function (button) {",
            "    button.addEventListener('click', function () {",
            "      var target = button.getAttribute('data-valence-target');",
            "      Array.prototype.forEach.call(buttons, function (item) {",
            "        item.classList.toggle('is-active', item === button);",
            "      });",
            "      Array.prototype.forEach.call(rows, function (row) {",
            "        var tag = row.querySelector('.valence-tag');",
            "        var valence = tag ? tag.getAttribute('data-valence') : '';",
            "        row.style.display =",
            "          (target === 'all' || valence === target) ? '' : 'none';",
            "      });",
            "    });",
            "  });",
            "})();",
            "</script>",
        ]
    )


def _render_home(
    language: str,
    industries: list[dict[str, Any]],
    entries: list[dict[str, Any]],
    industry_names: dict[str, dict[str, str]],
    subindustry_names: dict[tuple[str, str], dict[str, str]],
) -> str:
    labels = LABELS[language]
    counts: dict[tuple[str, str], int] = {}
    for entry in entries:
        key = (entry["industry"], entry["subindustry"])
        counts[key] = counts.get(key, 0) + 1

    lines = [
        "# Project-AI-Revolution",
        "",
        f"> {labels['tagline']}",
        "",
        f"## {labels['industries']}",
    ]
    if not industries:
        lines.append("")
        lines.append(labels["empty"])
    else:
        for industry in industries:
            subs = industry["subindustries"]
            entry_count = sum(
                counts.get((industry["id"], sub["id"]), 0) for sub in subs
            )
            path = f"{industry['path']}/README.md"
            lines.append(
                f"- [{_inline(industry['name'][language])}]({path})"
                + labels["industry_stats"].format(
                    entries=entry_count, subs=len(subs)
                )
            )
            for sub in subs:
                sub_count = counts.get((industry["id"], sub["id"]), 0)
                sub_path = f"{sub['path']}/README.md"
                lines.append(
                    f"  - [{_inline(sub['name'][language])}]({sub_path})"
                    + labels["sub_stats"].format(entries=sub_count)
                )

    lines += ["", f"## {labels['latest']}", ""]
    if entries:
        lines.append(
            _render_entry_table(
                entries[:HOME_LATEST_LIMIT],
                language,
                industry_names,
                subindustry_names,
            )
        )
        lines += ["", f"[{labels['view_all']}](latest.md)"]
    else:
        lines.append(labels["empty"])

    lines += ["", f"## {labels['timeline']}", ""]
    if entries:
        for entry in entries[:HOME_TIMELINE_LIMIT]:
            lines.append(
                f"- {entry['date']} · "
                f"[{_inline(_title(entry, language))}]({_entry_link(entry, language)})"
            )
        lines += ["", f"[{labels['view_timeline']}](timeline.md)"]
    else:
        lines.append(labels["empty"])

    lines.append("")
    return "\n".join(lines)


def _render_latest(
    language: str,
    entries: list[dict[str, Any]],
    industry_names: dict[str, dict[str, str]],
    subindustry_names: dict[tuple[str, str], dict[str, str]],
) -> str:
    labels = LABELS[language]
    lines = [f"# {labels['latest']}", ""]
    if entries:
        lines.append(
            _render_entry_table(
                entries, language, industry_names, subindustry_names
            )
        )
        lines += ["", _render_valence_filter(language)]
        lines += ["", f"[{labels['timeline']}](timeline.md)"]
    else:
        lines.append(labels["empty"])
    lines.append("")
    return "\n".join(lines)


def _render_timeline(
    language: str,
    entries: list[dict[str, Any]],
) -> str:
    labels = LABELS[language]
    lines = [f"# {labels['timeline']}", ""]
    if not entries:
        lines += [labels["empty"], ""]
        return "\n".join(lines)

    months: list[str] = []
    for entry in entries:
        month = entry["date"][:7]
        if not months or months[-1] != month:
            months.append(month)

    for month in months:
        lines += [f"## {month}", ""]
        for entry in entries:
            if entry["date"][:7] != month:
                continue
            valence = entry["valence"]
            valence_label = VALENCE_LABELS[language][valence]
            lines.append(
                f"- {entry['date']} · "
                f"[{_inline(_title(entry, language))}]({_entry_link(entry, language)})"
                f" · {STAGE_LABELS[language][entry['stage']]}"
                f' · <span class="valence-tag" data-valence="{valence}">'
                f"{valence_label}</span>"
            )
        lines.append("")
    return "\n".join(lines)


def _placeholder(language: str, name: str, sub: bool) -> str:
    labels = LABELS[language]
    kind = labels["sub_kind"] if sub else labels["entry_kind"]
    body = (
        labels["placeholder_subindustry"]
        if sub
        else labels["placeholder_industry"]
    )
    return (
        f"# {name}\n\n"
        f"> {labels['placeholder_note']}\n\n"
        f"{body}\n"
    )


def _write_readme(
    root: Path,
    source_root: Path,
    relative: str,
    names: dict[str, str],
    *,
    sub: bool,
) -> None:
    source_dir = root / relative
    for filename, language in (("README.md", "zh"), ("README.en.md", "en")):
        source = source_dir / filename
        target = source_root / relative / filename
        name = names.get(language) or names.get("zh") or ""
        if source.is_file():
            _write_markdown(
                target, _prepare_markdown(source.read_text(encoding="utf-8"))
            )
        else:
            _write_markdown(target, _placeholder(language, name, sub))


def _write_industries(
    root: Path,
    source_root: Path,
    industries: list[dict[str, Any]],
) -> None:
    for industry in industries:
        _write_readme(
            root,
            source_root,
            industry["path"],
            industry["name"],
            sub=False,
        )
        for sub in industry["subindustries"]:
            _write_readme(
                root,
                source_root,
                sub["path"],
                sub["name"],
                sub=True,
            )


def _copy_entries(
    root: Path,
    source_root: Path,
    entries: list[dict[str, Any]],
) -> None:
    for entry in entries:
        for language in ("zh", "en"):
            relative = entry["paths"].get(language)
            if relative is None:
                continue
            source = root / relative
            target = source_root / relative
            _write_markdown(
                target, _prepare_markdown(source.read_text(encoding="utf-8"))
            )


def _nav_for(
    language: str,
    industries: list[dict[str, Any]],
) -> list[Any]:
    labels = LABELS[language]
    industry_nav: list[Any] = []
    for industry in industries:
        name = industry["name"][language]
        overview = {labels["overview"]: f"{industry['path']}/README.md"}
        subs = industry["subindustries"]
        if subs:
            section: list[Any] = [overview]
            for sub in subs:
                section.append(
                    {
                        sub["name"][language]: f"{sub['path']}/README.md",
                    }
                )
            industry_nav.append({name: section})
        else:
            industry_nav.append({name: overview[labels["overview"]]})
    return [
        {labels["home"]: "index.md"},
        {labels["latest"]: "latest.md"},
        {labels["timeline"]: "timeline.md"},
        {labels["industries"]: industry_nav},
    ]


def _set_language_navs(
    config: dict[str, Any],
    industries: list[dict[str, Any]],
) -> None:
    plugins = config.get("plugins", [])
    if not isinstance(plugins, list):
        raise SiteBuildError("mkdocs.yml 的 plugins 必须是列表")
    for plugin in plugins:
        if not isinstance(plugin, dict) or "i18n" not in plugin:
            continue
        i18n = plugin["i18n"]
        if not isinstance(i18n, dict):
            raise SiteBuildError("mkdocs.yml 的 i18n 插件配置必须是映射")
        languages = i18n.get("languages")
        if not isinstance(languages, list) or not languages:
            raise SiteBuildError("mkdocs.yml 缺少 i18n languages 配置")
        for language_config in languages:
            if not isinstance(language_config, dict):
                raise SiteBuildError("mkdocs.yml 的 i18n language 配置必须是映射")
            locale = str(language_config.get("locale", ""))
            key = locale.split("-", 1)[0].lower()
            if key not in ("zh", "en"):
                raise SiteBuildError(
                    f"暂只支持 zh/en 站点语言，发现不支持的 locale: {locale!r}"
                )
            language_config["nav"] = _nav_for(key, industries)
        config["nav"] = _nav_for("zh", industries)
        return
    raise SiteBuildError("mkdocs.yml 缺少 mkdocs-static-i18n 插件配置")


def _load_site_config(root: Path) -> dict[str, Any]:
    path = root / "mkdocs.yml"
    if not path.is_file():
        raise SiteBuildError("缺少 mkdocs.yml，无法构建站点")
    try:
        config = load_yaml_file(path)
    except ValueError as exc:
        raise SiteBuildError(str(exc)) from exc
    if not isinstance(config, dict):
        raise SiteBuildError("mkdocs.yml 顶层必须是映射")
    return config


def generate_site_source(
    root: Path,
    *,
    include_drafts: bool = False,
) -> dict[str, Any]:
    """Generate .site-src/ and return the generated index payloads."""
    indexes = build_index.generate_indexes(root)
    industries = [
        industry
        for industry in indexes["industries"]["industries"]
        if industry["status"] == "active"
    ]
    for industry in industries:
        industry["subindustries"] = [
            sub for sub in industry["subindustries"] if sub["status"] == "active"
        ]

    industry_names = {
        industry["id"]: industry["name"] for industry in industries
    }
    subindustry_names = {
        (industry["id"], sub["id"]): sub["name"]
        for industry in industries
        for sub in industry["subindustries"]
    }
    entries = []
    for entry in indexes["entries"]["entries"]:
        if entry["industry"] not in industry_names:
            continue
        sub = entry["subindustry"]
        key = (entry["industry"], sub)
        if key not in subindustry_names:
            continue
        if not include_drafts and entry["status"] != "published":
            continue
        entries.append(entry)

    source_root = root / SITE_SRC_NAME
    if source_root.exists():
        shutil.rmtree(source_root)
    source_root.mkdir(parents=True)

    _write_industries(root, source_root, industries)
    _copy_entries(root, source_root, entries)

    for language in ("zh", "en"):
        _write_markdown(
            source_root / "index.md"
            if language == "zh"
            else source_root / "index.en.md",
            _render_home(
                language,
                industries,
                entries,
                industry_names,
                subindustry_names,
            ),
        )
        _write_markdown(
            source_root / "latest.md"
            if language == "zh"
            else source_root / "latest.en.md",
            _render_latest(
                language, entries, industry_names, subindustry_names
            ),
        )
        _write_markdown(
            source_root / "timeline.md"
            if language == "zh"
            else source_root / "timeline.en.md",
            _render_timeline(language, entries),
        )

    return {
        "industries": industries,
        "entries": entries,
        "indexes": indexes,
        "source_root": source_root,
    }


def _write_config(
    root: Path,
    config: dict[str, Any],
    source_root: Path,
) -> Path:
    config["docs_dir"] = str(source_root)
    config["site_dir"] = str(root / "site")
    descriptor, raw_path = tempfile.mkstemp(
        prefix=".site-mkdocs-", suffix=".yml", dir=root
    )
    os.close(descriptor)
    path = Path(raw_path)
    path.write_text(
        yaml.safe_dump(config, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    return path


def _run_mkdocs(root: Path, config_path: Path) -> None:
    for module, package in (
        ("mkdocs", "mkdocs"),
        ("mkdocs_static_i18n", "mkdocs-static-i18n"),
    ):
        if importlib.util.find_spec(module) is None:
            raise SiteBuildError(
                f"缺少 {package}，请先运行 python -m pip install -r requirements.txt"
            )
    env = os.environ.copy()
    env.setdefault("NO_MKDOCS_2_WARNING", "1")
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "mkdocs",
            "build",
            "--strict",
            "--config-file",
            str(config_path),
        ],
        cwd=root,
        env=env,
    )
    if result.returncode != 0:
        raise SiteBuildError(
            f"MkDocs 严格构建失败（退出码 {result.returncode}）"
        )


def build_site(root: Path, *, include_drafts: bool = False) -> dict[str, Any]:
    generated = generate_site_source(root, include_drafts=include_drafts)
    industries = generated["industries"]
    config = _load_site_config(root)
    _set_language_navs(config, industries)
    config_path = _write_config(root, config, generated["source_root"])
    try:
        _run_mkdocs(root, config_path)
    finally:
        config_path.unlink(missing_ok=True)
    return generated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="生成 .site-src/ 并运行 MkDocs 严格模式构建双语站点。"
    )
    parser.add_argument("--root", type=Path, default=None, help="仓库根目录，默认脚本所在仓库")
    parser.add_argument(
        "--include-drafts",
        action="store_true",
        help="本地预览时同时包含 draft/review 条目（默认只含 published）",
    )
    args = parser.parse_args(argv)
    root = resolve_root(args.root)

    try:
        generated = build_site(root, include_drafts=args.include_drafts)
    except IndexBuildError as exc:
        for message in exc.messages:
            print(f"ERROR: {message}", file=sys.stderr)
        print("站点生成失败：请先修复校验错误", file=sys.stderr)
        return 1
    except SiteBuildError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    count = len(generated["entries"])
    scope = "包含 draft/review 与 published" if args.include_drafts else "仅 published"
    print(f"站点已生成：site/（{scope}，共 {count} 个条目）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
