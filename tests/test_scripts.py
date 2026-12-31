#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-MITNC-1.1
"""Smoke and regression tests for the 0C scripts."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"
TODAY = date.today().isoformat()


class ScriptTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self._temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self._temp_dir.name)
        shutil.copytree(REPO_ROOT / "data", self.root / "data")
        shutil.copytree(REPO_ROOT / "templates", self.root / "templates")

    def tearDown(self) -> None:
        self._temp_dir.cleanup()

    def run_script(
        self, script: str, *args: str, expect: int = 0
    ) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(SCRIPTS / script), "--root", str(self.root), *args]
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode != expect:
            self.fail(
                f"{script} 返回 {result.returncode}（期望 {expect}）\n"
                f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
            )
        return result

    def create_robotics(self) -> None:
        self.run_script(
            "new_industry.py",
            "--id",
            "robotics",
            "--name-zh",
            "机器人",
            "--name-en",
            "Robotics",
            "--subindustry-id",
            "industrial-robots",
            "--subindustry-name-zh",
            "工业机器人",
            "--subindustry-name-en",
            "Industrial Robotics",
        )

    def add_service_robots(self) -> None:
        self.run_script(
            "new_industry.py",
            "--parent",
            "robotics",
            "--id",
            "service-robots",
            "--name-zh",
            "服务机器人",
            "--name-en",
            "Service Robotics",
        )

    def create_entry(self, overrides: dict[str, str] | None = None) -> tuple[Path, Path]:
        base = f"{TODAY}-example-event"
        zh = (
            self.root
            / "industries"
            / "robotics"
            / "industrial-robots"
            / "entries"
            / f"{base}.md"
        )
        en = zh.with_name(f"{base}.en.md")
        args = {
            "industry": "robotics",
            "subindustry": "industrial-robots",
            "slug": "example-event",
            "date": TODAY,
            "title": "测试条目",
            "title-en": "Test Entry",
            "summary": "一句话摘要。",
            "summary-en": "One-sentence summary.",
            "source-title": "Example Report",
            "source-publisher": "Example Org",
            "source-type": "report",
            "source-url": "https://example.com/report",
            "source-published": TODAY,
            "source-accessed": TODAY,
        }
        if overrides:
            args.update(overrides)
        cli_args: list[str] = []
        for key, value in args.items():
            cli_args.extend([f"--{key}", value])
        self.run_script("new_entry.py", *cli_args)
        return zh, en


class TestScaffoldAndEntry(ScriptTestCase):
    def test_scaffold_all_from_existing_taxonomy(self) -> None:
        taxonomy_path = self.root / "data" / "taxonomy.yaml"
        taxonomy_before = taxonomy_path.read_text(encoding="utf-8")
        taxonomy = yaml.safe_load(taxonomy_before)
        expected_industries = 0
        expected_subindustries = 0

        result = self.run_script("new_industry.py", "--from-taxonomy")
        self.assertEqual(taxonomy_path.read_text(encoding="utf-8"), taxonomy_before)

        for industry in taxonomy["industries"]:
            if industry.get("status") != "active":
                continue
            expected_industries += 1
            industry_dir = self.root / "industries" / industry["id"]
            for name in ("_meta.yaml", "README.md", "README.en.md"):
                text = (industry_dir / name).read_text(encoding="utf-8")
                self.assertNotIn("{{", text)
            for sub in industry["subindustries"]:
                if sub.get("status") != "active":
                    continue
                expected_subindustries += 1
                sub_dir = industry_dir / sub["id"]
                self.assertTrue((sub_dir / "entries").is_dir())
                self.assertTrue((sub_dir / "entries" / ".gitkeep").is_file())
                for name in ("_meta.yaml", "README.md", "README.en.md"):
                    text = (sub_dir / name).read_text(encoding="utf-8")
                    self.assertNotIn("{{", text)

        self.assertIn(
            f"新建行业 {expected_industries}、细分 {expected_subindustries}",
            result.stdout,
        )

        readme = self.root / "industries" / "manufacturing" / "README.md"
        readme.write_text(
            readme.read_text(encoding="utf-8") + "\n本地修改\n",
            encoding="utf-8",
        )
        result = self.run_script("new_industry.py", "--from-taxonomy")
        self.assertIn(
            f"跳过已存在行业 {expected_industries}、细分 {expected_subindustries}",
            result.stdout,
        )
        self.assertIn("本地修改", readme.read_text(encoding="utf-8"))

    def test_from_taxonomy_rejects_extra_arguments(self) -> None:
        result = self.run_script(
            "new_industry.py",
            "--from-taxonomy",
            "--id",
            "extra",
            expect=1,
        )
        self.assertIn("--from-taxonomy 不能与以下参数同时使用", result.stderr)
        self.assertFalse((self.root / "industries").exists())

    def test_full_workflow(self) -> None:
        self.create_robotics()
        self.add_service_robots()

        taxonomy = yaml.safe_load(
            (self.root / "data" / "taxonomy.yaml").read_text(encoding="utf-8")
        )
        robotics = next(
            item for item in taxonomy["industries"] if item["id"] == "robotics"
        )
        self.assertEqual(
            [item["id"] for item in robotics["subindustries"]],
            ["industrial-robots", "service-robots"],
        )

        for directory in (
            self.root / "industries" / "robotics",
            self.root / "industries" / "robotics" / "industrial-robots",
            self.root / "industries" / "robotics" / "service-robots",
        ):
            for name in ("_meta.yaml", "README.md", "README.en.md"):
                text = (directory / name).read_text(encoding="utf-8")
                self.assertNotIn("{{", text)

        zh, en = self.create_entry({"tag": "ai"})
        self.assertTrue(zh.is_file())
        self.assertTrue(en.is_file())
        zh_text = zh.read_text(encoding="utf-8")
        self.assertIn("title: \"测试条目\"", zh_text)
        self.assertIn("tags: [\"ai\"]", zh_text)
        self.assertIn("status: draft", zh_text)
        self.assertIn("valence: unclear", zh_text)
        self.assertIn("negative_impacts:", zh_text)

        result = self.run_script("validate.py")
        self.assertIn("校验通过", result.stdout)
        self.assertIn("WARNING", result.stdout)

        for path in (zh, en):
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    "translation_status: pending", "translation_status: synced"
                ),
                encoding="utf-8",
            )
        result = self.run_script("validate.py", "--strict")
        self.assertIn("0 个错误，0 个告警", result.stdout)

    def test_duplicate_industry_is_rejected(self) -> None:
        before = (self.root / "data" / "taxonomy.yaml").read_text(encoding="utf-8")
        result = self.run_script(
            "new_industry.py",
            "--id",
            "healthcare-pharma",
            "--name-zh",
            "重复行业",
            "--name-en",
            "Duplicate",
            "--subindustry-id",
            "duplicate-sub",
            "--subindustry-name-zh",
            "重复细分",
            "--subindustry-name-en",
            "Duplicate Sub",
            expect=1,
        )
        self.assertIn("已存在行业", result.stderr)
        after = (self.root / "data" / "taxonomy.yaml").read_text(encoding="utf-8")
        self.assertEqual(before, after)

    def test_new_entry_requires_scaffolded_directory(self) -> None:
        self.create_robotics()
        shutil.rmtree(self.root / "industries" / "robotics" / "industrial-robots")
        result = self.run_script(
            "new_entry.py",
            "--industry",
            "robotics",
            "--subindustry",
            "industrial-robots",
            "--slug",
            "example-event",
            expect=1,
        )
        self.assertIn("内容目录不存在", result.stderr)


class TestValidationFailures(ScriptTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.create_robotics()

    def test_missing_english_requires_pending(self) -> None:
        zh, en = self.create_entry()
        en.unlink()
        text = zh.read_text(encoding="utf-8")
        zh.write_text(
            text.replace("translation_status: pending", "translation_status: synced"),
            encoding="utf-8",
        )
        result = self.run_script("validate.py", expect=1)
        self.assertIn("英文稿缺失时 translation_status 必须为 pending", result.stdout)

    def test_placeholder_is_rejected(self) -> None:
        # Create without title args so template placeholders remain.
        self.run_script(
            "new_entry.py",
            "--industry",
            "robotics",
            "--subindustry",
            "industrial-robots",
            "--slug",
            "example-event",
            "--date",
            TODAY,
            "--summary",
            "摘要",
            "--summary-en",
            "Summary",
            "--source-title",
            "Example Report",
            "--source-publisher",
            "Example Org",
            "--source-type",
            "report",
            "--source-url",
            "https://example.com/report",
            "--source-published",
            TODAY,
            "--source-accessed",
            TODAY,
        )
        result = self.run_script("validate.py", expect=1)
        self.assertIn("模板占位符", result.stdout)

    def test_revolution_requires_supported_hard_gates(self) -> None:
        zh, en = self.create_entry()
        for path in (zh, en):
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("stage: signal", "stage: revolution"),
                encoding="utf-8",
            )
        result = self.run_script("validate.py", expect=1)
        self.assertIn("stage=revolution 时 revolution_dims 至少需要一项", result.stdout)
        self.assertIn("硬门槛", result.stdout)

    def test_pair_core_metadata_must_match(self) -> None:
        zh, en = self.create_entry()
        text = en.read_text(encoding="utf-8")
        en.write_text(text.replace("impact: 3", "impact: 5"), encoding="utf-8")
        result = self.run_script("validate.py", expect=1)
        self.assertIn("中英核心元数据不一致：impact", result.stdout)

    def test_invalid_valence_is_rejected(self) -> None:
        zh, en = self.create_entry()
        for path in (zh, en):
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace("valence: unclear", "valence: catastrophic"),
                encoding="utf-8",
            )
        result = self.run_script("validate.py", expect=1)
        self.assertIn("valence 非法", result.stdout)

    def test_pair_valence_must_match(self) -> None:
        zh, en = self.create_entry()
        text = en.read_text(encoding="utf-8")
        en.write_text(
            text.replace("valence: unclear", "valence: positive"),
            encoding="utf-8",
        )
        result = self.run_script("validate.py", expect=1)
        self.assertIn("中英核心元数据不一致：valence", result.stdout)

    def test_negative_impacts_cannot_be_empty(self) -> None:
        zh, en = self.create_entry()
        for path in (zh, en):
            text = path.read_text(encoding="utf-8")
            path.write_text(
                text.replace(
                    'negative_impacts: "待补充；若未识别明确负面后果，填写「目前未识别」"',
                    'negative_impacts: ""',
                ),
                encoding="utf-8",
            )
        result = self.run_script("validate.py", expect=1)
        self.assertIn("negative_impacts 必须是非空字符串", result.stdout)

    def test_broken_internal_link_is_rejected(self) -> None:
        (self.root / "README.md").write_text(
            "# 项目\n\n[缺失文档](docs/missing.md)\n",
            encoding="utf-8",
        )
        result = self.run_script("validate.py", expect=1)
        self.assertIn("内部链接目标不存在", result.stdout)
        self.assertIn("docs/missing.md", result.stdout)
        self.assertIn("README.md", result.stdout)

    def test_internal_links_ignore_external_anchors_and_code_blocks(self) -> None:
        docs_dir = self.root / "docs"
        docs_dir.mkdir()
        (docs_dir / "guide.md").write_text("# 指南\n", encoding="utf-8")
        (self.root / "README.md").write_text(
            "# 项目\n\n"
            "[指南](docs/guide.md#section)\n"
            "[参考链接][guide]\n"
            "[外部链接](https://example.com/docs)\n"
            "[页内锚点](#项目)\n\n"
            "[guide]: docs/guide.md\n\n"
            "```md\n"
            "[代码块中的坏链接](missing.md)\n"
            "```\n",
            encoding="utf-8",
        )
        result = self.run_script("validate.py")
        self.assertIn("校验通过", result.stdout)

    def test_internal_links_ignore_blockquote_fenced_code(self) -> None:
        (self.root / "README.md").write_text(
            "# 项目\n\n"
            "> ```\n"
            "> [引用块代码中的链接](blockquote-missing.md)\n"
            "> ````\n\n"
            "[真实坏链接](real-missing.md)\n",
            encoding="utf-8",
        )
        result = self.run_script("validate.py", expect=1)
        self.assertNotIn("blockquote-missing.md", result.stdout)
        self.assertIn("real-missing.md", result.stdout)

    def test_internal_links_ignore_fence_shorter_than_opening(self) -> None:
        (self.root / "README.md").write_text(
            "# 项目\n\n"
            "````markdown\n"
            "```\n"
            "[代码示例中的链接](fence-missing.md)\n"
            "```\n"
            "````\n\n"
            "[真实坏链接](real-missing.md)\n",
            encoding="utf-8",
        )
        result = self.run_script("validate.py", expect=1)
        self.assertNotIn("fence-missing.md", result.stdout)
        self.assertIn("real-missing.md", result.stdout)

    def test_internal_links_ignore_multi_backtick_inline_code(self) -> None:
        (self.root / "README.md").write_text(
            "# 项目\n\n"
            "``[行内代码中的链接](inline-missing.md)``\n\n"
            "[真实坏链接](real-missing.md)\n",
            encoding="utf-8",
        )
        result = self.run_script("validate.py", expect=1)
        self.assertNotIn("inline-missing.md", result.stdout)
        self.assertIn("real-missing.md", result.stdout)


class TestIndexAndSite(ScriptTestCase):
    def setUp(self) -> None:
        super().setUp()
        shutil.copy2(REPO_ROOT / "mkdocs.yml", self.root / "mkdocs.yml")

    def _publish(self, zh: Path, en: Path) -> None:
        for path in (zh, en):
            text = path.read_text(encoding="utf-8")
            text = text.replace("status: draft", "status: published")
            text = text.replace(
                "translation_status: pending", "translation_status: synced"
            )
            path.write_text(text, encoding="utf-8")

    def test_empty_repository_builds_bilingual_site(self) -> None:
        self.run_script("build_index.py")
        industries = json.loads(
            (self.root / "data" / "index" / "industries.json").read_text(
                encoding="utf-8"
            )
        )
        entries = json.loads(
            (self.root / "data" / "index" / "entries.json").read_text(
                encoding="utf-8"
            )
        )
        taxonomy = yaml.safe_load(
            (self.root / "data" / "taxonomy.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(entries["entries"], [])
        self.assertEqual(
            len(industries["industries"]),
            len(taxonomy["industries"]),
        )
        self.assertTrue(
            (self.root / "data" / "index" / "search.zh.json").is_file()
        )

        self.run_script("build_site.py")
        zh_home = (self.root / "site" / "index.html").read_text(encoding="utf-8")
        en_home = (self.root / "site" / "en" / "index.html").read_text(
            encoding="utf-8"
        )
        self.assertIn("行业导航", zh_home)
        self.assertIn("Industries", en_home)
        self.assertIn("lang=\"zh\"", zh_home)
        self.assertIn("lang=\"en\"", en_home)
        en_placeholder = (
            self.root / ".site-src" / "industries" / "manufacturing" / "README.en.md"
        ).read_text(encoding="utf-8")
        zh_placeholder = (
            self.root / ".site-src" / "industries" / "manufacturing" / "README.md"
        ).read_text(encoding="utf-8")
        self.assertIn("# Manufacturing", en_placeholder)
        self.assertIn("# 制造", zh_placeholder)

    def test_index_and_site_filter_unpublished_entries(self) -> None:
        self.create_robotics()
        published_zh, published_en = self.create_entry(
            {"title": "已发布条目", "title-en": "Published Entry"}
        )
        self._publish(published_zh, published_en)
        self.create_entry(
            {
                "slug": "draft-event",
                "title": "草稿条目",
                "title-en": "Draft Entry",
                "summary": "草稿摘要。",
                "summary-en": "Draft summary.",
            }
        )

        self.run_script("build_index.py")
        entries = json.loads(
            (self.root / "data" / "index" / "entries.json").read_text(
                encoding="utf-8"
            )
        )["entries"]
        self.assertEqual(len(entries), 2)
        published = next(
            entry for entry in entries if entry["status"] == "published"
        )
        self.assertEqual(published["title"]["zh"], "已发布条目")
        self.assertEqual(published["title"]["en"], "Published Entry")
        self.assertEqual(published["languages"], ["zh", "en"])
        self.assertEqual(published["urls"]["en"].split("/")[0], "en")
        self.assertEqual(published["valence"], "unclear")
        self.assertIn("zh", published["negative_impacts"])
        self.assertEqual(
            published["paths"]["zh"],
            f"industries/robotics/industrial-robots/entries/{TODAY}-example-event.md",
        )

        self.run_script("build_site.py")
        zh_home = (self.root / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn("已发布条目", zh_home)
        self.assertNotIn("草稿条目", zh_home)
        zh_latest = (self.root / "site" / "latest" / "index.html").read_text(
            encoding="utf-8"
        )
        self.assertIn("data-valence-filter", zh_latest)
        self.assertIn('data-valence="unclear"', zh_latest)
        self.assertIn("valence-filter-button", zh_latest)
        zh_timeline = (self.root / "site" / "timeline" / "index.html").read_text(
            encoding="utf-8"
        )
        self.assertIn('data-valence="unclear"', zh_timeline)
        site_readme = (
            self.root / ".site-src" / "industries" / "robotics" / "README.en.md"
        ).read_text(encoding="utf-8")
        self.assertNotIn(".en.md", site_readme)
        self.assertNotIn("English version", site_readme)
        self.assertTrue(
            (
                self.root
                / "site"
                / "industries"
                / "robotics"
                / "industrial-robots"
                / "entries"
                / f"{TODAY}-example-event"
                / "index.html"
            ).is_file()
        )
        self.assertTrue(
            (
                self.root
                / "site"
                / "en"
                / "industries"
                / "robotics"
                / "industrial-robots"
                / "entries"
                / f"{TODAY}-example-event"
                / "index.html"
            ).is_file()
        )

        self.run_script("build_site.py", "--include-drafts")
        zh_home = (self.root / "site" / "index.html").read_text(encoding="utf-8")
        self.assertIn("草稿条目", zh_home)


if __name__ == "__main__":
    unittest.main()
