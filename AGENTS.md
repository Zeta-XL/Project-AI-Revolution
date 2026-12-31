# AGENTS.md

本文件是 AI 代理与自动化协作者进入本仓库的**入口**。人类贡献者也可从这里开始；具体规范以 `docs/` 为准，执行步骤见 [CHECKLIST.md](CHECKLIST.md)。

## 项目是什么

Project-AI-Revolution 持续记录 AI 给各行各业带来的变革，按「行业 → 细分行业 → 条目」组织，文档默认中英双语，配套校验、索引与站点脚本。仓库许可为 MITNC-1.1（见 [LICENSE](LICENSE)）。

## 开始前先读

| 文档 | 用途 |
|---|---|
| [docs/00-plan.md](docs/00-plan.md) | 实施计划、目录规范、字段模型、里程碑 |
| [docs/01-taxonomy.md](docs/01-taxonomy.md) | 行业分类、命名规则与新增/改名流程 |
| [docs/02-entry-schema.md](docs/02-entry-schema.md) | 条目字段、来源子字段、状态流转与模板占位符 |
| [docs/03-contributing.md](docs/03-contributing.md) | 撰稿、校验、PR、评审与 AI 协作流程 |
| [docs/06-sources.md](docs/06-sources.md) | 信息来源分级、采集渠道与引用要求 |
| [docs/07-revolution-criteria.md](docs/07-revolution-criteria.md) | 革命判定标准、五项门槛与阶段/归因/结果方向字段 |
| [CHECKLIST.md](CHECKLIST.md) | 新增行业/条目、翻译、校验、发布的工作清单 |
| [LICENSE](LICENSE) | MITNC-1.1 许可全文 |

`docs/` 下的分类、字段、翻译、术语表等细则随阶段推进补齐；若某项细则尚未落地，以 `docs/00-plan.md` 对应章节为准。

## 目录职责

- `industries/<industry-slug>/<subindustry-slug>/`：行业内容；每个目录含 `README.md`（中）与 `README.en.md`（英），条目在 `entries/` 下。
- `data/taxonomy.yaml`：行业分类唯一事实来源（阶段 0/1 落地后生效）。
- `docs/`：项目自身规范，不放行业内容。
- `templates/`：行业与条目模板。
- `scripts/`：校验、脚手架、索引、站点构建脚本。
- `site/`：构建产物，不提交。

## 硬性规则

1. **先读再改**：动手前确认 [docs/00-plan.md](docs/00-plan.md)、[docs/03-contributing.md](docs/03-contributing.md) 与 [CHECKLIST.md](CHECKLIST.md) 的对应要求。
2. **双语配对**：中文主稿 `foo.md`，英文译稿 `foo.en.md`；英文缺失时 frontmatter 必须标 `translation_status: pending`，不得静默缺失。
3. **字段完整**：条目 frontmatter 必填字段与来源子字段见 `docs/02-entry-schema.md`；革命判定字段（含 `attribution`、`valence`、`negative_impacts`）与门槛见 `docs/07-revolution-criteria.md`；来源（`sources`）必须可访问并附发布日期。
4. **分类单一来源**：新增或调整行业/细分必须同步 `data/taxonomy.yaml`，命名一律小写英文 kebab-case，不改旧 slug（用 `aliases`）。
5. **版权红线**：只写原创摘要与短引用，注明来源；不得搬运第三方全文、付费内容或未授权数据。
6. **AI 内容透明**：AI 生成的草稿、摘要、翻译必须显式标注（如 `translation: machine-draft`），且只能作为待复核草稿，不得直接标记为已发布/已同步。
7. **不自动发布**：任何内容发布、索引重建、站点部署以人工评审合并为准。
8. **不泄密**：不提交密钥、个人隐私、内部未公开数据。
9. **保持许可**：不删除或改写 `LICENSE`、版权声明与来源标注；新增源码文件建议加 `SPDX-License-Identifier: LicenseRef-MITNC-1.1`。
10. **中文提交信息**：commit message 使用中文简洁说明改动目的（专有名词保留原文）。

## 改动后自检

脚本存在时运行（首次先安装依赖；尚未落地的脚本以人工核对代替）：

```bash
python -m pip install -r requirements.txt
python scripts/validate.py
python scripts/build_index.py
python scripts/build_site.py
python -m unittest discover -s tests -v
```

尚未落地的脚本（如 `check_links.py`）按 [CHECKLIST.md](CHECKLIST.md) 人工核对并说明未执行校验的原因。

## 提交与评审

- 一次改动聚焦一个主题（一个行业新增、或一个条目、或一次脚本修复）。
- 不提交 `site/` 构建产物、临时文件、本地环境配置。
- 修改流程本身时同步更新 `docs/` 与本文件，避免多处规则不一致。
