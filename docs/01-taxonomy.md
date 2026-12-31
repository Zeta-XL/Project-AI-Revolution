# 行业分类与命名规则

> 版本：v0.2（2026-12-31）
> 许可证：MITNC-1.1（见 [LICENSE](../LICENSE)）
> 单一事实来源：[data/taxonomy.yaml](../data/taxonomy.yaml)
> 配套：[实施计划](00-plan.md) 第 2–3 节、[革命判定标准](07-revolution-criteria.md)

## 1. 原则

- `data/taxonomy.yaml` 是行业分类的唯一事实来源；目录、导航、索引和校对都以它为准。
- 分类固定为两级：**行业（industry）→ 细分行业（subindustry）**，不再增加层级。
- 一个条目只属于一个细分行业；跨行业分析后续统一放在 `industries/_cross-industry/`。
- 命名稳定优先：slug 一经启用不修改、不复用；改名或废弃通过 `aliases` 保留旧引用。

## 2. 数据结构

顶层只有 `industries` 列表。每个行业包含：

| 字段 | 说明 | 是否必填 |
|---|---|---|
| `id` | 行业 slug，小写英文 kebab-case | 必填 |
| `name_zh` | 中文名称 | 必填 |
| `name_en` | 英文名称 | 必填 |
| `status` | `active \| planned \| deprecated` | 必填 |
| `subindustries` | 细分行业列表，至少 1 个 | 必填 |
| `aliases` | 旧 slug 或历史别名列表 | 可选 |

每个细分行业包含：

| 字段 | 说明 | 是否必填 |
|---|---|---|
| `id` | 细分 slug，小写英文 kebab-case | 必填 |
| `name_zh` | 中文名称 | 必填 |
| `name_en` | 英文名称 | 必填 |
| `status` | `active \| planned \| deprecated` | 必填 |
| `aliases` | 旧 slug 或历史别名列表 | 可选 |

状态含义：

- `active`：已启用，可建立目录、收录条目。
- `planned`：已规划，暂不建目录、不收录条目。
- `deprecated`：停用，不再新增内容；历史目录与条目保留，旧 slug 指向新 slug 的 `aliases`。

当前阶段只有 `active` 分类。`aliases` 在首次需要改名或合并时再填写，不预置空列表。

## 3. 命名规则

- `id` 只使用小写英文、数字和连字符，匹配 `^[a-z0-9]+(-[a-z0-9]+)*$`。
- 不使用下划线、空格、大写字母、中文、斜杠，也不以连字符开头或结尾。
- 目录路径必须与分类 id 完全一致：
  - 行业目录：`industries/<industry-id>/`
  - 细分目录：`industries/<industry-id>/<subindustry-id>/`
- `name_zh`、`name_en` 使用自然名称；英文名称保留官方或行业通用写法（如 `K-12`、`IT`）。
- slug 启用后不复用；即使原分类废弃，也不能把旧 slug 重新分配给新分类。
- 细分 id 在同一行业下唯一；行业 id 在顶层唯一。建议两者都不与其他行业或细分重名，便于检索。

## 4. 阶段 1A 分类（2026-12-31）

| 行业 id | 中文 | English | 细分 id（中文 / English） |
|---|---|---|---|
| `healthcare-pharma` | 医疗健康 | Healthcare & Pharma | `diagnostics`（诊断与影像 / Diagnostics & Imaging）、`drug-discovery`（药物研发 / Drug Discovery）、`clinical-care`（临床诊疗 / Clinical Care）、`health-operations`（医疗运营与支付 / Health Operations & Payer） |
| `finance-insurance` | 金融保险 | Finance & Insurance | `banking-lending`（银行与信贷 / Banking & Lending）、`insurance`（保险 / Insurance）、`asset-management`（资产管理 / Asset Management）、`risk-compliance`（风控与合规 / Risk & Compliance） |
| `education` | 教育 | Education | `k12-basic`（基础教育 / K-12 Education）、`higher-education`（高等教育 / Higher Education）、`vocational-training`（职业与技能培训 / Vocational & Skills Training）、`assessment-tutoring`（考试评估与辅导 / Assessment & Tutoring） |
| `manufacturing` | 制造 | Manufacturing | `production-operations`（生产运营 / Production Operations）、`quality-inspection`（质量检测 / Quality Inspection）、`industrial-maintenance`（设备维护 / Industrial Maintenance）、`supply-chain`（供应链协同 / Supply Chain） |
| `software-it-services` | 软件与 IT 服务 | Software & IT Services | `software-development`（软件开发 / Software Development）、`cloud-infrastructure`（云与基础设施 / Cloud & Infrastructure）、`cybersecurity`（网络安全 / Cybersecurity）、`it-services`（IT 咨询与服务 / IT Consulting & Services） |
| `agriculture` | 农业 | Agriculture | `crop-production`（种植生产 / Crop Production）、`livestock-aquaculture`（畜牧与水产 / Livestock & Aquaculture）、`farm-machinery`（农机装备 / Farm Machinery）、`agri-food-supply-chain`（农产品供应链 / Agri-Food Supply Chain） |
| `energy` | 能源 | Energy | `power-generation`（发电 / Power Generation）、`grid-utilities`（电网与公用事业 / Grid & Utilities）、`oil-gas`（石油与天然气 / Oil & Gas）、`energy-storage`（储能 / Energy Storage） |
| `construction-real-estate` | 建筑与地产 | Construction & Real Estate | `architecture-design`（建筑与设计 / Architecture & Design）、`construction-engineering`（施工与工程 / Construction & Engineering）、`property-management`（物业管理 / Property Management）、`real-estate`（房地产交易与开发 / Real Estate） |
| `transportation-logistics` | 交通物流 | Transportation & Logistics | `road-freight`（道路货运 / Road Freight）、`rail-transit`（铁路运输 / Rail Transit）、`aviation`（航空运输 / Aviation）、`logistics-warehousing`（物流与仓储 / Logistics & Warehousing） |
| `retail-ecommerce` | 零售电商 | Retail & E-commerce | `ecommerce-platforms`（电商平台 / E-commerce Platforms）、`physical-retail`（实体零售 / Physical Retail）、`consumer-brands`（消费品牌 / Consumer Brands）、`retail-fulfillment`（零售履约 / Retail Fulfillment） |
| `media-entertainment` | 媒体娱乐 | Media & Entertainment | `news-publishing`（新闻与出版 / News & Publishing）、`audio-visual`（影视与音视频 / Film & Audio-Visual）、`gaming`（游戏 / Gaming）、`advertising-marketing`（广告与营销 / Advertising & Marketing） |
| `legal-compliance` | 法律与合规 | Legal & Compliance | `legal-services`（法律服务 / Legal Services）、`dispute-resolution`（争议解决 / Dispute Resolution）、`compliance`（合规与监管 / Compliance & Regulation）、`intellectual-property`（知识产权 / Intellectual Property） |

说明：

- 阶段 1A 将首批启用范围扩展为 12 个一级行业、48 个细分，均处于 `active` 状态。
- 实施计划候选清单中的“政务与公共部门（government-public-sector）”和“人力资源与职场（hr-workplace）”暂留后续批次，不在本次 12 个行业内。

## 5. 新增、改名与废弃流程

1. **提出变更**：说明是新增行业、新增细分、改名还是合并，并给出理由。
2. **判断层级**：先判断能否归入现有细分；只有确实无法归属时才新增细分；只有新增细分仍无法容纳时才新增行业。
3. **修改 taxonomy**：更新 `data/taxonomy.yaml`，保持排序、缩进与字段一致。
4. **同步文档**：需要时更新本文件第 4 节表格；变更理由写入提交说明或 PR。
5. **创建/迁移目录**：由 `scripts/new_industry.py` 创建目录；分类表中已有条目但目录缺失时，可用 `python scripts/new_industry.py --from-taxonomy` 批量补齐。改名或废弃时，把旧 slug 放入新分类的 `aliases`，并在旧目录保留说明或重定向。
6. **校验**：运行 `python scripts/validate.py`，核对 taxonomy 与目录、条目字段一致。
7. **提交**：中文 commit，说明分类变更目的。

## 6. 约束与校验

`scripts/validate.py` 至少检查：

- `data/taxonomy.yaml` 可解析，顶层结构为 `industries` 列表；
- 行业与细分的 `id`、`name_zh`、`name_en`、`status` 完整；
- `status` 属于 `active | planned | deprecated`；
- `id` 符合 kebab-case，行业 id 顶层唯一，细分 id 行业内唯一；
- `aliases` 不与现用 id 冲突，且不重复；
- 目录、`_meta.yaml` 与条目 frontmatter 中的 `industry`、`subindustry` 必须能在 taxonomy 中找到且状态为 `active`；
- `planned` / `deprecated` 分类不得新增条目。

## 7. 与其他文档的关系

- [docs/00-plan.md](00-plan.md)：目录结构、信息架构与分类总原则。
- [docs/07-revolution-criteria.md](07-revolution-criteria.md)：革命判定；其中 `scope: subsector` 指本文件的细分行业，条目字段 `subindustry` 取本文件的细分 id。
- [CHECKLIST.md](../CHECKLIST.md)：新增行业/细分的操作清单。
