# Project-AI-Revolution

**中文** | [English](#english)

> 持续记录并分析 AI 给各行各业带来的变革 —— 可检索、可追溯、可复用的行业知识库。

[![License: MITNC-1.1](https://img.shields.io/badge/License-MITNC--1.1-red.svg)](https://github.com/the-shop/mitnc/blob/v1.1/LICENSE)

## 项目简介

Project-AI-Revolution 按「行业 → 细分行业 → 条目」组织内容，跟踪 AI 在真实行业中引发的产品、流程、就业、组织结构与监管变化，并保留证据链。

- **结构化**：每个条目包含固定字段（时间、行业、类型、影响、置信度、革命阶段、结果方向等），可被脚本索引与检索。
- **双语**：默认中文主稿，配英文译稿；未完成翻译显式标注 `translation_status: pending`。
- **可追溯**：关键事实要求一手来源（企业公告、监管文件、论文、统计数据）或两个独立高质量来源，并记录访问时间与存档链接。
- **人机协作透明**：AI 辅助生成的草稿、摘要、翻译必须标注，经人工复核后才可发布。

**阶段 0（地基）已完成**：分类表、模板、校验与索引脚本、双语站点骨架、CI 与贡献流程（0A–0E）已落地。**阶段 1（分类与脚手架）已完成**：分类清单、行业目录骨架、内部链接目标路径校验与验收收尾（1A–1D）均已落地。

## 内容类型

| 类型 | 说明 |
|---|---|
| `overview` | 行业/细分总览：现状、关键玩家、趋势、风险 |
| `event` | 事件卡片：发生了什么、为什么重要、谁受影响、证据 |
| `analysis` | 深度分析：跨事件、跨行业的趋势判断 |
| `dataset` | 可复用的数据、统计口径与来源 |
| `tool` | 脚本、工具与自动化能力 |

## 目录结构

```text
Project-AI-Revolution/
├── README.md                 # 项目说明（本文件）
├── AGENTS.md                 # AI 代理入口与硬性规则
├── CHECKLIST.md              # 工作流程备忘清单
├── LICENSE                   # MITNC-1.1 许可
├── docs/                     # 项目规范：计划、分类、字段、翻译、来源
├── industries/               # 行业内容：<行业>/<细分>/entries/
├── data/                     # taxonomy.yaml 与生成的索引
├── templates/                # 行业与条目模板
├── scripts/                  # 校验、脚手架、索引、站点脚本
├── mkdocs.yml                # 双语站点配置
└── site/                     # 生成站点（不提交）
```

## 快速开始

1. 先读 [AGENTS.md](AGENTS.md)（规则）与 [CHECKLIST.md](CHECKLIST.md)（流程）。
2. 了解数据模型与字段：[docs/00-plan.md](docs/00-plan.md) 与 [docs/02-entry-schema.md](docs/02-entry-schema.md)。
3. 了解撰稿、校验与评审流程：[docs/03-contributing.md](docs/03-contributing.md)。
4. 收集与核实来源：[docs/06-sources.md](docs/06-sources.md)。
5. 判断一项变化是否构成革命：[docs/07-revolution-criteria.md](docs/07-revolution-criteria.md)。
6. 安装依赖后使用脚手架脚本创建条目并校验：

```bash
python -m pip install -r requirements.txt
python scripts/new_industry.py --id robotics --name-zh 机器人 --name-en Robotics \
  --subindustry-id industrial-robots --subindustry-name-zh 工业机器人 --subindustry-name-en "Industrial Robotics"
# 若分类表中已有行业/细分，可批量补齐缺失目录：
python scripts/new_industry.py --from-taxonomy
python scripts/new_entry.py --industry robotics --subindustry industrial-robots \
  --slug example-event --date 2026-12-31 --title 示例条目 --title-en "Example Entry" \
  --summary "一句话摘要。" --summary-en "One-sentence summary." \
  --source-title "Example Report" --source-publisher "Example Org" --source-type report \
  --source-url https://example.com/report --source-published 2026-12-01 --source-accessed 2026-12-31
python scripts/validate.py
python scripts/build_index.py
python scripts/build_site.py
python -m unittest discover -s tests -v
```

## 文档导航

| 文档 | 内容 |
|---|---|
| [AGENTS.md](AGENTS.md) | AI 代理与自动化协作者入口、硬性规则 |
| [CHECKLIST.md](CHECKLIST.md) | 新增行业/条目、翻译、评审、发布的工作清单 |
| [docs/00-plan.md](docs/00-plan.md) | 实施计划、目录规范、字段模型、里程碑 |
| [docs/01-taxonomy.md](docs/01-taxonomy.md) | 行业分类、命名规则与新增/改名流程 |
| [docs/02-entry-schema.md](docs/02-entry-schema.md) | 条目 frontmatter 字段、来源子字段、状态与模板占位符 |
| [docs/03-contributing.md](docs/03-contributing.md) | 撰稿、校验、PR、评审与 AI 协作流程 |
| [docs/06-sources.md](docs/06-sources.md) | 信息来源分级、采集渠道与取证规范 |
| [docs/07-revolution-criteria.md](docs/07-revolution-criteria.md) | 革命判定标准、五项门槛与阶段/归因/结果方向字段 |
| [LICENSE](LICENSE) | MITNC-1.1 许可全文 |

## 路线图

- **阶段 0（地基，0A–0E 已落地）**：规范文档、模板、分类表、校验/索引脚本、双语站点骨架、CI 与贡献流程。
- **阶段 1（脚手架，1A–1D 已完成）**：12 个一级行业与 48 个细分目录、双语 README、内部链接目标路径校验与行业/条目生成脚本。
- **阶段 2（种子内容）**：行业总览与 20–30 条中英事件卡片，双语站点上线。
- **阶段 3（自动化）**：外链检查、Issue 模板、翻译草稿与术语表；完善贡献指南。
- **阶段 4（持续运营）**：月度行业简报，可选 TTS 音频。

详见 [docs/00-plan.md](docs/00-plan.md)。

## 许可证

本项目采用 MITNC-1.1 许可，详见 [LICENSE](LICENSE)。

## English

Project-AI-Revolution tracks how AI is transforming real industries. Content is organized as **industry → sub-industry → entries**, written in **Chinese (primary) and English**, and backed by traceable sources.

- **Structured**: fixed metadata for every entry (date, industry, type, impact, confidence, stage, valence, sources).
- **Bilingual**: Chinese primary draft paired with an English translation; missing translations are marked `translation_status: pending`.
- **Evidence-based**: key claims require primary sources (official announcements, regulations, papers, statistics) or two independent high-quality sources.
- **Transparent AI assistance**: AI-generated drafts/translations are labeled and reviewed by humans before publishing.

Start with [AGENTS.md](AGENTS.md), [CHECKLIST.md](CHECKLIST.md), [docs/00-plan.md](docs/00-plan.md), [docs/02-entry-schema.md](docs/02-entry-schema.md), [docs/03-contributing.md](docs/03-contributing.md), [docs/06-sources.md](docs/06-sources.md), and [docs/07-revolution-criteria.md](docs/07-revolution-criteria.md).

Licensed under MITNC-1.1. See [LICENSE](LICENSE).
