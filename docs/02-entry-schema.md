# 条目字段与模板规范

> 版本：v0.2（2026-12-31，补充结果方向与负面后果字段）
> 许可证：MITNC-1.1（见 [LICENSE](../LICENSE)）
> 配套：[实施计划](00-plan.md) 第 4 节、[分类规范](01-taxonomy.md)、[革命判定标准](07-revolution-criteria.md)、[来源规范](06-sources.md)

本文是条目 frontmatter 的详细字段规范。模板位于 [`templates/entry/`](../templates/entry/) 与 [`templates/industry/`](../templates/industry/)，字段的实际填写以本文件和 `docs/07-revolution-criteria.md` 为准。

## 1. 文件命名与双语配对

- 中文主稿：`industries/<industry-id>/<subindustry-id>/entries/<YYYY-MM-DD>-<slug>.md`
- 英文译稿：同名 `.en.md`，即 `<YYYY-MM-DD>-<slug>.en.md`
- `<slug>` 使用小写英文 kebab-case；日期使用 ISO 8601（`YYYY-MM-DD`）。
- 中英文文件共享同一个 `id`，`id` 格式固定为  
  `<industry-id>/<subindustry-id>/<YYYY-MM-DD>-<slug>`
- 英文稿可以暂时缺失，但中文稿必须显式标注 `translation_status: pending`，不得静默缺失。
- 一个条目只属于一个细分行业；`industry` 与 `subindustry` 必须来自 [data/taxonomy.yaml](../data/taxonomy.yaml) 且状态为 `active`。

## 2. Frontmatter 字段

所有字段均区分大小写，`id` 与分类 id 使用英文，其余文本按语言填写。**必填**指条目进入 `review` 或 `published` 前必须具备。

| 字段 | 类型 / 允许值 | 必填 | 说明 |
|---|---|---|---|
| `id` | 字符串 | 是 | `<industry>/<subindustry>/<YYYY-MM-DD>-<slug>`；中英文文件相同；全库唯一 |
| `title` | 字符串 | 是 | 当前语言标题；正文与索引使用 |
| `lang` | `zh-CN \| en` | 是 | 中文主稿 `zh-CN`，英文译稿 `en` |
| `translation` | `zh-en \| none` | 是 | 当前流程统一填 `zh-en`；`none` 保留，暂不使用 |
| `translation_status` | `synced \| pending \| machine-draft \| review` | 是 | 双语配对的整体翻译状态，见第 5 节 |
| `date` | `YYYY-MM-DD` | 是 | 条目日期，用于文件名与 `id` |
| `updated` | `YYYY-MM-DD` | 是 | 最近一次实质更新日期，不得早于 `date` |
| `industry` | taxonomy 行业 id | 是 | 例如 `healthcare-pharma` |
| `subindustry` | taxonomy 细分 id | 是 | 例如 `diagnostics` |
| `type` | `event \| analysis \| overview \| dataset \| tool` | 是 | 见 `docs/00-plan.md` 内容类型 |
| `status` | `draft \| review \| published` | 是 | 初始为 `draft`；发布需人工评审 |
| `impact` | 整数 1–5 | 是 | 影响程度（幅度）；不等于正面程度、结果方向或证据置信度 |
| `confidence` | `high \| medium \| low` | 是 | 证据把握度；与 `impact` 语义分离 |
| `stage` | `signal \| trend \| revolution` | 是 | 证据成熟度，定义见 `docs/07-revolution-criteria.md` |
| `scope` | `subsector \| industry \| cross_industry` | 是 | 本条主张的影响范围；`subsector` 对应项目的细分行业 |
| `attribution` | `AI-induced \| AI-enabled/accelerated \| unclear` | 是 | AI 在变化中的因果角色 |
| `valence` | `positive \| negative \| mixed \| unclear \| contested` | 是 | 结果方向；与 `attribution` 独立，定义见 `docs/07-revolution-criteria.md` |
| `revolution_dims` | 字符串列表 | 条件必填 | 取值见第 4 节；`stage: revolution` 时至少一项，其他阶段可为空列表 |
| `evidence_checklist` | 映射 | 是 | 五项门槛逐项状态与理由，见第 4 节 |
| `counterevidence` | 字符串 | 是 | 主要反证与替代解释；只记录对因果主张的挑战，无则写「目前未识别」 |
| `distribution_impact` | 字符串 | 是 | 受益方、受损方与分配影响；不清楚写「尚不清楚」 |
| `negative_impacts` | 字符串 | 是 | 已识别或已有证据的负面后果；无则写「目前未识别」 |
| `evidence_notes` | 字符串 | 是 | 机制、观察范围、时间跨度、指标口径、来源与独立性说明 |
| `tags` | 字符串列表 | 是 | 至少 1 个；小写英文 kebab-case；词表后续统一 |
| `summary` | 字符串 | 是 | 当前语言的一句话摘要 |
| `sources` | 映射列表 | 是 | 至少 1 条；子字段见第 3 节 |
| `L_level` | `L0`–`L4` | 否 | 说明性标签，不参与强制判定，见 `docs/07-revolution-criteria.md` |

通用约束：

- 所有日期为 `YYYY-MM-DD`；`updated >= date`。
- 列表字段使用 YAML 列表语法；无内容的可选列表写 `[]`。
- `confidence`、`impact`、`stage` 三者不是同一概念：分别表示证据把握度、影响程度、证据成熟度。
- `attribution`、`valence`、`impact`、`stage` 分别表示因果角色、结果方向、影响幅度、证据成熟度，不得互相替代。
- `negative_impacts` 记录负面后果，`counterevidence` 记录反证或替代解释；二者不得混写。
- `stage: signal` 的条目可以保留为 `draft`，用于积累证据；不得为了「看起来重要」提高 `stage`。
- `translation_status`、`stage`、`scope`、`attribution`、`valence` 的中英文文件必须一致。

## 3. `sources` 子字段

`docs/06-sources.md` 规定每条来源记录包含以下字段：

| 子字段 | 类型 / 允许值 | 必填 | 说明 |
|---|---|---|---|
| `title` | 字符串 | 是 | 来源标题，保留原文 |
| `publisher` | 字符串 | 是 | 发布机构、公司、期刊或平台 |
| `type` | `official \| report \| paper \| news \| data \| legal \| community` | 是 | 来源类型，与 `docs/06-sources.md` 一致 |
| `url` | `http(s)://...` | 是 | 原始链接；优先一手来源 |
| `published` | `YYYY-MM-DD` | 是 | 发布日期；未知时按 `docs/06-sources.md` 处理并在正文说明 |
| `accessed` | `YYYY-MM-DD` | 是 | 访问日期 |
| `archive` | URL 或空字符串 | 否 | 重要来源的存档链接（如 web.archive.org） |

注意：

- 关键事实至少 1 个 A 级来源；无 A 级时至少 2 个相互独立的 B 级来源，并在正文注明「未能获取一手来源」。
- C 级来源只能作为线索，不得单独支撑事实。
- 多篇转述同一报告仍属于同一条证据链，不计作独立来源。
- 来源标题保持原文，不在译稿中翻译或改写；中英文文件使用相同的 `sources`。
- 正面与负面案例适用相同的来源门槛。负面案例仍需证明 AI 对负面变化的因果贡献，不能只凭结果恶化或时间先后。

## 4. 革命判定相关字段

详细定义见 [docs/07-revolution-criteria.md](07-revolution-criteria.md)，这里只列格式。

`revolution_dims` 允许值：

`value_creation`、`labor_division`、`business_model`、`market_structure`、`power_distribution`、`institutional_governance`。

`valence` 允许值：`positive | negative | mixed | unclear | contested`。它记录结果方向，不记录 AI 的因果角色（`attribution`）或证据成熟度（`stage`）；定义见 [docs/07-revolution-criteria.md](07-revolution-criteria.md) 第 2 节。

`evidence_checklist` 必须包含五个固定键：

| 键 | 含义 | 是否为硬门槛 |
|---|---|---|
| `causal_contribution` | 因果贡献 | 是 |
| `structural_reorganization` | 结构性重组 | 是 |
| `sector_materiality` | 行业层面实质影响 | 是 |
| `durability` | 持续性或制度化 | 是 |
| `institutional_response` | 制度与生态响应 | 否（佐证项） |

每个键的值是包含 `status` 与 `note` 的映射：

```yaml
evidence_checklist:
  causal_contribution: { status: partial, note: "说明当前证据与缺口" }
  structural_reorganization: { status: supported, note: "说明结构变化" }
  sector_materiality: { status: partial, note: "说明扩散范围与数据口径" }
  durability: { status: insufficient, note: "说明观察期与制度化证据" }
  institutional_response: { status: partial, note: "说明关联（可留空或 not_applicable）" }
```

`status` 允许值：`supported | partial | insufficient | not_applicable`。

- 不计算总分，不以加权平均抵消缺失。
- `not_applicable` 仅在门槛确实不适用于该主张时使用，并在 `note` 说明理由。
- `stage: revolution` 时四项硬门槛必须为 `supported`，`revolution_dims` 至少一项。
- 模板中的默认值只是占位，不得视为已作判断。

## 5. 状态与流转

### 5.1 条目状态 `status`

1. `draft`：草稿，允许证据不完整、英文待翻译。
2. `review`：进入人工评审，事实、来源、双语状态与版权检查。
3. `published`：人工评审通过后发布。

AI 生成的草稿、摘要或翻译不得直接标为 `published`，必须保留相应标注并经人工复核。

### 5.2 翻译状态 `translation_status`

| 值 | 含义 | 英文文件 |
|---|---|---|
| `pending` | 尚未翻译；英文文件可缺失或仅为骨架 | 可缺失或仅骨架 |
| `machine-draft` | 机器翻译草稿已生成，待人工复核 | 应存在 |
| `review` | 人工复核进行中 | 应存在 |
| `synced` | 人工复核完成，中英文同步 | 必须存在 |

`pending` 时校验脚本应给出告警而非静默放过；`machine-draft` 不得直接改为 `synced`，需经过人工复核。

中英文文件存在时，以下核心元数据应一致：`id`、`translation`、`date`、`updated`、`industry`、`subindustry`、`type`、`status`、`impact`、`confidence`、`stage`、`scope`、`attribution`、`valence`、`revolution_dims`、`tags`、`sources`；`evidence_checklist` 的五个门槛 `status` 必须一致，`note` 按语言填写。`counterevidence`、`distribution_impact`、`negative_impacts`、`evidence_notes` 属自由文本，要求语义一致但不要求逐字相同，由人工评审核对。`lang`、`title`、`summary` 与正文按语言本地化。

## 6. 正文结构

每条目正文至少包含以下五节，顺序固定；可增加附录或延伸阅读，但不得省略：

| 中文标题 | English heading |
|---|---|
| `## 发生了什么` | `## What Happened` |
| `## 为什么重要` | `## Why It Matters` |
| `## 谁受影响` | `## Who Is Affected` |
| `## 证据与来源` | `## Evidence and Sources` |
| `## 不确定性或反方观点` | `## Uncertainty and Counterarguments` |

写作要求：

- 只写原创摘要与短引用；不得搬运第三方全文。
- 事实性结论必须能对应到 `sources` 中的来源。
- 区分事实与判断；不确定的内容明确标注。
- 革命判定字段中的 `counterevidence` 与正文「不确定性或反方观点」应相互呼应。
- 负面后果写入 `negative_impacts` 与正文「谁受影响」；不要把负面后果当作反证，也不要把反证当作负面后果。

## 7. 模板与占位符

模板：

- 行业/细分元信息：[`templates/industry/_meta.yaml`](../templates/industry/_meta.yaml)
- 行业/细分说明：[`templates/industry/README.md`](../templates/industry/README.md)、[`README.en.md`](../templates/industry/README.en.md)
- 条目主稿：[`templates/entry/entry.md`](../templates/entry/entry.md)
- 条目译稿：[`templates/entry/entry.en.md`](../templates/entry/entry.en.md)

占位符使用双花括号，例如 `{{title}}`、`{{date}}`。复制或生成条目时必须替换全部占位符，不得把 `{{...}}` 留在正式条目中。

条目模板中的默认值（`draft`、`pending`、`signal`、`subsector`、`unclear`、`impact: 3`、`confidence: low` 等）只是待判断的初始占位，不是对事实、影响力、结果方向或革命阶段的结论。

行业/细分目录可由 `python scripts/new_industry.py --from-taxonomy` 按现有 `data/taxonomy.yaml` 批量补齐；该模式只创建缺失目录，不修改分类表，也不覆盖已有目录内容。

行业模板占位符：

| 占位符 | 含义 |
|---|---|
| `{{id}}` | 行业或细分 id |
| `{{name_zh}}` | 中文名称 |
| `{{name_en}}` | 英文名称 |
| `{{updated}}` | 更新日期 |

条目模板占位符：

| 占位符 | 含义 |
|---|---|
| `{{id}}` | 条目完整 id |
| `{{title}}` / `{{title_en}}` | 中文 / 英文标题 |
| `{{date}}` | 条目日期 |
| `{{updated}}` | 更新日期 |
| `{{industry}}` / `{{subindustry}}` | 行业 / 细分 id |
| `{{type}}` | 条目类型 |
| `{{summary}}` / `{{summary_en}}` | 中文 / 英文一句话摘要 |
| `{{source_title}}` | 来源标题 |
| `{{source_publisher}}` | 来源发布方 |
| `{{source_type}}` | 来源类型 |
| `{{source_url}}` | 来源 URL |
| `{{source_published}}` / `{{source_accessed}}` | 来源发布 / 访问日期 |

## 8. 校验与完成标准

`scripts/validate.py` 至少检查：

- 文件名、`id`、日期格式与 `industry`/`subindustry` 合法且来自 taxonomy；
- 必填字段完整、枚举值合法、`updated >= date`；
- `valence` 属于允许值；`negative_impacts` 与 `counterevidence` 均为非空字符串；
- `sources` 非空，子字段完整，URL 为 http(s)；
- `evidence_checklist` 含五个固定键，状态值合法；
- `stage: revolution` 时 `revolution_dims` 至少一项，四项硬门槛为 `supported`；
- 负面案例与正面案例适用同一四项硬门槛和来源要求；
- 中英文配对存在时核心元数据一致（`evidence_checklist` 比较门槛 `status`，自由文本比较语义）；英文缺失时 `translation_status` 必须为 `pending`；
- `translation_status: synced` 时英文文件存在；不允许多个条目共用相同 `id`（同一配对除外）；
- 仓库内 Markdown 的相对链接、图片与引用式链接定义目标路径存在，且不得跳出仓库；外部 URL、页内锚点、行内代码与 fenced code（含引用块）跳过；仅校验目标路径，不校验 `#anchor` 是否存在；外链可达性由后续 `check_links.py` 负责；
- 模板占位符 `{{...}}` 残留在正式条目中时报错。

脚本尚未覆盖的检查项或脚本不存在时，按本文件与 [CHECKLIST.md](../CHECKLIST.md) 人工核对。
