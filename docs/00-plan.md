# Project-AI-Revolution 实施计划

> 版本：v0.1（2026-12-31）
> 许可证：MITNC-1.1（见 [LICENSE](../LICENSE)）

## 1. 目标与边界

**使命**：持续记录、跟踪并分析 AI 给各行各业带来的变革，形成可检索、可追溯、可复用的行业知识库。

**核心产出**

1. 行业档案：每个行业的 AI 应用现状、关键玩家、变革时间线、风险与机会。
2. 事件卡片：具体 AI 事件/案例有什么变化、涉及谁，以及证据和影响。
3. 深度分析：跨事件、跨行业的趋势判断与对比。
4. 数据与工具：结构化索引、收集与校验脚本、站点与搜索。

**基本原则**

- 事实与观点分离：事实必须附来源，判断标明分析性。
- 来源可追溯：优先一手来源，保留发布日期、链接与抓取日期。
- 中英双语同步：中文为默认主稿，英文为配对译稿；未完成翻译必须显式标注状态。
- 结构化优先：目录 + frontmatter，机器可读，便于生成索引和站点。
- 人机协作透明：AI 辅助采集、翻译、摘要必须标注，人工复核后才能发布。

**非目标（首期）**

- 不做无人工筛选的自动新闻聚合。
- 不做超出“行业 × 细分”两级的无限目录嵌套。
- 不转载受版权保护的全文内容。

## 2. 信息架构与目录规范

```text
Project-AI-Revolution/
├── README.md                      # 项目说明与导航
├── LICENSE
├── AGENTS.md                      # AI 代理入口与硬性规则
├── CHECKLIST.md                   # 工作流程备忘清单
├── docs/                          # 项目自身规范（不是行业内容）
│   ├── 00-plan.md                 # 本计划
│   ├── 01-taxonomy.md             # 行业分类与命名规则
│   ├── 02-entry-schema.md         # frontmatter 字段规范
│   ├── 03-contributing.md         # 撰稿与评审流程
│   ├── 04-translation.md          # 双语与翻译规范
│   ├── 05-glossary.md             # 中英术语表
│   ├── 06-sources.md              # 信息来源与取证规范
│   └── 07-revolution-criteria.md  # 革命判定标准与字段
├── data/
│   ├── taxonomy.yaml              # 行业分类唯一事实来源
│   └── index/                     # 由脚本生成的索引（git 提交）
├── templates/
│   ├── industry/                  # 行业目录模板
│   └── entry/                     # 事件/分析条目模板
├── industries/                    # 行业内容主目录
│   └── <industry-slug>/           # 一级行业（英文 kebab-case）
│       ├── README.md              # 中文行业总览
│       ├── README.en.md           # 英文行业总览
│       ├── _meta.yaml             # 行业元信息
│       └── <subindustry-slug>/    # 二级细分
│           ├── README.md
│           ├── README.en.md
│           ├── _meta.yaml
│           └── entries/
│               ├── 2026-12-31-<slug>.md
│               └── 2026-12-31-<slug>.en.md
├── timeline/                      # 可选：自动生成的时间线视图
├── scripts/                       # 可执行脚本
├── site/                          # 站点构建产物（gitignore）
├── mkdocs.yml                     # 文档站点配置
└── .github/
    ├── workflows/ci.yml           # 校验 + 构建
    └── ISSUE_TEMPLATE/            # 条目提议模板
```

**命名规则**

- 路径与文件名只用小写英文、数字和 `-`（kebab-case），稳定后不改名；中文名放 `_meta.yaml` 与文档标题。
- 条目标题：`<YYYY-MM-DD>-<entry-slug>.md`，英文配对为同名 `.en.md`。
- 一个条目只属于一个细分行业；跨行业分析放 `industries/_cross-industry/`（后续按需启用）。
- 新增行业前必须更新 `data/taxonomy.yaml`；废弃/改名保留 `aliases`，避免旧链接失效。
- 空的 `entries/` 目录使用 `.gitkeep` 占位，确保干净克隆后目录仍然存在；校验器会忽略点文件。

## 3. 行业分类体系

`data/taxonomy.yaml` 作为唯一分类来源，示例：

```yaml
industries:
  - id: healthcare-pharma
    name_zh: 医疗健康
    name_en: Healthcare & Pharma
    status: active
    subindustries:
      - id: diagnostics
        name_zh: 诊断与影像
        name_en: Diagnostics & Imaging
        status: active
      - id: drug-discovery
        name_zh: 药物研发
        name_en: Drug Discovery
        status: active
```

首期建议先跑通 8–12 个一级行业，再按月扩充（避免一开始摊大）：

农业（agriculture）、能源（energy）、制造（manufacturing）、建筑与地产（construction-real-estate）、交通物流（transportation-logistics）、零售电商（retail-ecommerce）、金融保险（finance-insurance）、医疗健康（healthcare-pharma）、教育（education）、媒体娱乐（media-entertainment）、软件与 IT 服务（software-it-services）、法律与合规（legal-compliance）、政务与公共部门（government-public-sector）、人力资源与职场（hr-workplace）。

每个一级行业首期覆盖 2–4 个细分；细分目录内只放 `entries/` 与双语 `README`。

## 4. 双语文档模型

每个文档一对文件：中文（默认）`<name>.md` + 英文 `<name>.en.md`。

**Frontmatter（条目）**

```yaml
id: healthcare/diagnostics/2026-12-31-ai-triage
title: 中文标题
lang: zh-CN
translation: zh-en            # 可选：none | zh-en
translation_status: synced    # synced | pending | machine-draft | review
date: 2026-12-31
updated: 2026-12-31
industry: healthcare-pharma
subindustry: diagnostics
type: event                   # event | analysis | overview | dataset | tool
status: published             # draft | review | published
impact: 3                     # 1-5
confidence: medium            # high | medium | low
stage: trend                  # signal | trend | revolution
scope: subsector              # subsector | industry | cross_industry
attribution: AI-induced       # AI-induced | AI-enabled/accelerated | unclear
valence: mixed                # positive | negative | mixed | unclear | contested
revolution_dims: [business_model]
evidence_checklist:
  causal_contribution: { status: partial, note: 机制可解释，但替代解释未排除 }
  structural_reorganization: { status: supported, note: 岗位分工与定价方式变化 }
  sector_materiality: { status: partial, note: 已超出试点，扩散证据仍有限 }
  durability: { status: insufficient, note: 观察期较短，制度化证据不足 }
  institutional_response: { status: partial, note: 监管讨论已出现（佐证项） }
counterevidence: 目前未识别主要反证
distribution_impact: 受益方、受损方或尚不清楚
negative_impacts: 目前未识别
evidence_notes: 机制、观察范围、时间跨度、来源与独立性说明
tags: [ai, triage]
summary: 一句话摘要
sources:
  - title: 来源标题
    publisher: 来源机构
    type: official
    url: https://example.com/source
    published: 2026-12-30
    accessed: 2026-12-31
    archive: https://web.archive.org/...
```

**写作规范**

- 事件正文固定段落：发生了什么 / 为什么重要 / 谁受影响 / 证据与来源 / 不确定性或反方观点。
- 每个事实性结论至少 1 个可访问来源；转载只做短引用并注明出处，不复制全文。
- 字段明细、`sources` 子字段、模板占位符与校验要求见 [docs/02-entry-schema.md](02-entry-schema.md)；模板位于 `templates/industry/` 与 `templates/entry/`。
- 革命判定字段（`stage`、`scope`、`attribution`、`valence`、`revolution_dims`、`evidence_checklist` 等）的含义、门槛与填写要求见 [docs/07-revolution-criteria.md](07-revolution-criteria.md)。
- 翻译前先维护 `docs/05-glossary.md`；专有名词、数字、日期、单位不得在翻译中改变含义。
- AI 生成的草稿/译文必须标注 `translation: machine-draft`，经人工确认后才可改为 `synced`。
- 允许英文稿缺失，但 frontmatter 必须 `translation_status: pending`，校验脚本给出告警而非静默放过。

## 5. 脚本与工具链

技术选型：Python 3.12（核心脚本尽量只依赖标准库 + PyYAML），站点用 MkDocs Material + `mkdocs-static-i18n`（中英双语），GitHub Actions 部署 GitHub Pages。

| 脚本 | 作用 | 首期 |
|---|---|---|
| `scripts/new_industry.py` | 按模板创建一个行业/细分目录（含双语 README、`_meta.yaml`、`taxonomy.yaml` 条目），或用 `--from-taxonomy` 补齐缺失目录 | ✅ |
| `scripts/new_entry.py` | 按日期与 slug 创建中英条目骨架并填入 frontmatter | ✅ |
| `scripts/validate.py` | 校验 frontmatter 必填字段、双语配对、slug、日期、来源 URL、id 唯一性、taxonomy 一致性与内部链接目标路径 | ✅ |
| `scripts/build_index.py` | 生成 `data/index/industries.json`、`entries.json`、按语言搜索索引与时间线 | ✅ |
| `scripts/check_links.py` | 检查外链可达性（内部相对链接已由 `validate.py` 校验；可包装 lychee） | 第 3 阶段 |
| `scripts/translate.py` | 可选：调用 LLM 生成英文草稿，只写 `*.en.md` 草稿且强制标注 machine-draft，永不覆盖人工稿 | 第 3 阶段 |
| `scripts/build_site.py` | 调用 MkDocs 构建双语站点并做严格模式检查 | ✅ |
| `scripts/tts.py` | 可选：生成中/英音频（如果“语音”指音频朗读） | 可选阶段 |

0C–0E 已落地 `scripts/new_industry.py`、`scripts/new_entry.py`、`scripts/validate.py`、`scripts/common.py`、`scripts/build_index.py`、`scripts/build_site.py`、`tests/test_scripts.py`、`mkdocs.yml`、`requirements.txt`、`.github/workflows/ci.yml` 与 PR 模板；生成的 `data/index/` 随仓库提交，命令示例见 [README.md](../README.md)。

**CI（`.github/workflows/ci.yml`）**

- 触发：push / pull_request。
- 步骤：安装依赖 → `validate.py --strict` → `build_index.py` → 检查 `data/index/` 已提交 → `build_site.py`（内部运行 `mkdocs build --strict`）→ 单元测试。
- PR 模板（`.github/pull_request_template.md`）含检查清单：双语配对、来源、许可、无全文转载、AI 标注与本地校验。

## 6. 站点与检索

- 默认语言中文，英文位于 `/en/`；路径直接映射 `industries/<industry>/<subindustry>/entries/<slug>/`。
- 首页展示：行业导航、最新条目、时间线、双语切换。
- `scripts/build_site.py` 会先校验并生成 `.site-src/`（不提交），再用 MkDocs 严格模式构建到 `site/`（不提交）；默认只纳入 `published` 条目，`--include-drafts` 用于本地预览。
- 搜索：MkDocs 内置搜索按语言分别生成索引，中文已支持分词检索；若后续内容量增大再评估 Meilisearch/Pagefind。
- 部署：GitHub Pages（Actions 构建），保证 fork/clone 后本地一条命令可构建。

## 7. 内容工作流

1. **采集**：Issue 模板或 `inbox/` 临时记录（不直接发布）。
2. **分类**：确定行业/细分，不明确则先放 `inbox` 讨论 taxonomy。
3. **撰稿**：`new_entry.py` 创建中英骨架，完成中文主稿并附来源。
4. **翻译**：人工或 `translate.py` 草稿 + 人工复核。
5. **评审**：PR 检查事实、来源、双语一致性、版权。
6. **发布**：合并即触发索引重建与站点部署。
7. **维护**：每月更新行业 README 与时间线，季度做趋势回顾；过时条目更新 `updated` 字段而非删除历史。

## 8. 里程碑

### 阶段 0：地基（0.5 天）

- 落地 `docs/` 规范、`data/taxonomy.yaml` 初稿、`templates/`、`scripts/` 最小可用版本、CI。
- 进展：0A 分类底座、0B 模板与字段规范、0C 最小脚本、0D 索引与站点骨架、0E CI 与流程文档已落地。
- 验收：干净克隆后 `validate.py`、`build_index.py`、站点构建均通过（空库也通过）。

### 阶段 1：分类与脚手架（第 1 周）

- 目标：完成 8–12 个一级行业 + 各自 2–4 个细分目录与双语 README，并补齐内部坏链校验。
- 进展：1A–1D 已完成（12 个一级行业、48 个细分及目录骨架、内部链接校验、验收收尾）。
- 分步：
  - ✅ **1A 分类清单定稿**：已确定 12 个一级行业与 48 个细分，更新 `data/taxonomy.yaml` 与 `docs/01-taxonomy.md`，命名与 alias 规则已复核。
  - ✅ **1B 批量脚手架**：已用 `new_industry.py --from-taxonomy` 生成 12 个行业与 48 个细分目录、双语 README、`_meta.yaml` 与 `entries/`，占位符已全部替换，`validate.py` 通过。
  - ✅ **1C 内部链接目标路径校验**：`validate.py` 已校验仓库内 Markdown 相对链接、图片及引用式定义的目标路径存在性；跳过外部链接、页内锚点、行内代码与 fenced code（含引用块及长度不小于开围栏的闭围栏）；已补边界测试。仅校验目标路径存在，不校验 `#anchor` 是否存在；外部链接可达性仍留给阶段 3 的 `check_links.py`。
  - ✅ **1D 验收与收尾**：全量运行校验、索引、站点构建与测试，并完成干净克隆验证；已同步 README、CHECKLIST 与本计划进度，提交后确认 CI 通过。
- 完成 8–12 个一级行业 + 各自 2–4 个细分目录与双语 README。
- 完成 `new_industry.py`、`new_entry.py`、`validate.py`、`build_index.py`。
- 验收：一条命令可新建行业/条目；校验器能拦截缺失翻译状态、内部坏链接、重复 id；12 个行业目录与细分 README 齐全；CI 通过。

### 阶段 2：种子内容与站点（第 2 周）

- 每行业至少 1 篇行业总览，全库累计 20–30 条事件卡片（中英齐全率 ≥ 70%，其余明确 pending）。
- 上线双语站点与行业/最新/时间线页面。
- 验收：`python scripts/build_site.py` 通过；搜索中英文均可命中。

### 阶段 3：自动化与治理（第 3–4 周）

- 增加 `check_links.py`、Issue 模板、月度回顾流程；评估 `translate.py`。
- 完善贡献指南与术语表；发布内容质量指标（双语同步率、来源覆盖率、过时条目数）。

### 阶段 4：持续运营（第 2 个月起）

- 每月新增 1–2 个行业、若干细分；固定发布月度 AI 行业变革简报。
- 可选：如果明确需要“语音”，增加 TTS 脚本与音频目录（`audio/`），为总览与重点条目生成中英音频并嵌入站点。

## 9. 验收标准（Definition of Done）

- 任意新增条目：`validate.py` 通过，必填 frontmatter 完整，来源可访问。
- 每个已发布条目有中文稿；英文稿存在或明确 `translation_status: pending` 且 CI 告警可见。
- `python scripts/build_site.py` 无错误；站点导航按行业/细分正确分组。
- 新行业、新条目均由脚本生成，不手工复制目录。
- 不包含未授权全文转载；来源与许可合规。

## 10. 风险与治理

| 风险 | 应对 |
|---|---|
| 分类膨胀/频繁改名 | 固定两级分类，`taxonomy.yaml` 单一来源，保留别名映射 |
| 翻译质量参差 | 术语表 + 人工复核 + 机器草稿显式标注 |
| 内容失实或偏颇 | 一手指源优先、保留反方观点与不确定性字段、定期复审 |
| 版权与许可 | 只写原创摘要与短引用；仓库 MITNC-1.1 不改变第三方内容原有版权 |
| 自动化过载 | 脚本只做校验/索引/草稿，不自动发布；合并需人工评审 |

## 11. 待确认项（未确认时采用默认值）

1. **“语音”含义**：默认按“语言（中英双语文档）”执行；若指音频朗读，按阶段 4 加入 TTS。默认：仅语言。
2. **首个优先行业**：默认从医疗、金融、教育、制造、软件 5 个开始；可调整。
3. **部署目标**：默认 GitHub Pages 公开站点；若需私有部署可改。
4. **主稿语言**：默认中文为主稿、英文为译稿；如需英文主稿可反转。
