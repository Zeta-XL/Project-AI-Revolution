# 革命判定标准（Revolution Criteria）

> 版本：v0.2（2026-12-31，补充结果方向与负面案例规则）
> 许可证：MITNC-1.1（见 [LICENSE](../LICENSE)）
> 配套：[实施计划](00-plan.md) 第 4 节、[来源规范](06-sources.md)、[工作清单](../CHECKLIST.md)

本文定义 Project-AI-Revolution 如何判断一项变化是否构成「AI 引起的行业革命」。它是内容撰稿、编辑复核和脚本校验的共同依据。

## 1. 核心定义

**AI 引起的行业革命**是指：有充分证据表明，AI 对一项变化作出了重要因果贡献，并使一个行业或细分领域的价值创造、劳动分工、市场组织或权力分配发生了**实质性、行业范围内、持续或制度化的重组**。

这一定义强调三个区分：

- 不是「AI 被广泛采用」；
- 不是「效率显著提高」；
- 不是「出现了一个有名的 AI 产品」。

判断的对象是**行业或细分领域中的一项变化及其作用机制**，不是单个公司案例或单条新闻。单个案例可以作为证据，但不能单独证明行业革命。

**革命不等于进步。** 定义本身不预设结果是正面还是负面；破坏性的结构性重组只要满足同样四项硬门槛，同样可以判为 `revolution`。不能因结果负面而降低证据要求，也不能因结果正面而抬高 `stage`。

## 2. 归因与结果方向：`attribution` 与 `valence`

每个条目都必须记录归因（`attribution`）：

| 取值 | 含义 |
|---|---|
| `AI-induced` | AI 是变化的重要因果贡献者，但不要求是唯一原因。 |
| `AI-enabled/accelerated` | AI 主要降低门槛、加速或扩大由其他因素驱动的变化。 |
| `unclear` | 现有证据不足以判断 AI 的作用。 |

`AI-induced` 不意味着「没有 AI 这一切都不会发生」；`AI-enabled/accelerated` 也不是「不算变化」。两者都必须说明机制和证据。若归因仍无法判断，使用 `unclear`，不靠提高 `stage` 来表达不确定性。

结果方向单独记录在 `valence` 中，不得与 `attribution` 混用：

| 取值 | 含义 |
|---|---|
| `positive` | 现有证据表明，在所评估范围内净结果为正面。 |
| `negative` | 现有证据表明，净结果为负面或造成明确的负面结构性后果。 |
| `mixed` | 正面与负面后果都实质存在，或不同群体受到方向相反的影响。 |
| `unclear` | 证据不足以判断结果方向。 |
| `contested` | 对结果方向存在有分量的相反证据或持续争议，尚不能形成稳定判断。 |

`valence` 描述结果好坏或方向，`attribution` 描述 AI 的因果角色，二者相互独立：`AI-induced` 既可能带来正面结果，也可能带来负面结果；`valence: negative` 也不能替代对 AI 因果贡献的证明。`negative_impacts` 专门记录负面后果及证据，`counterevidence` 只记录可能推翻因果判断的证据或替代解释。

## 3. 五项门槛

判为 `stage: revolution` 时，**前四项必须均有足够证据支持**；第五项是佐证项，不是硬门槛。不以总分或加权平均抵消某一项的缺失。

### 3.1 因果贡献（硬门槛）

AI 对变化有重要因果贡献。必须说明：

- AI 的作用机制（它改变了哪项成本、能力、速度、协调方式或准入条件）；
- 时间顺序与采用强度；
- 若没有 AI，变化的时间、规模或形态是否仍会大致相同；
- 宏观、政策、资本周期、需求变化和其他技术等替代解释是否更充分。

单纯相关或时间先后不足以证明因果。

负面案例同样必须证明 AI 对负面变化的因果贡献。仅证明「结果变差」或「AI 出现后情况恶化」不够，仍须检查时间顺序、作用机制、反事实与替代解释。

### 3.2 结构性重组（硬门槛）

至少一项核心结构发生实质变化，包括但不限于：

- 价值创造与价值捕获方式；
- 劳动分工、岗位内容与技能结构；
- 商业模式、企业边界与组织形态；
- 进入壁垒、竞争格局与市场结构；
- 定价权、议价权、控制权与资源分配。

同样的流程只是更快、更便宜或更准确，不满足本项。

### 3.3 行业层面的实质影响（硬门槛）

变化超出孤例或少数试点，影响相关范围内的重要业务、主体、产出或用户，并有扩散或行业后果的证据。

**不设通用采用率硬阈值。** 报告采用率时须说明分母、统计范围、核心流程定义与时间点。两位数占比只是线索，不是充分条件；也可结合产出、交易、岗位或市场份额等指标判断影响。

### 3.4 持续性或制度化（硬门槛）

有跨时间证据表明变化不是短期波动或试点，或者有证据表明它已嵌入关键基础设施、资本投入、组织流程、技能培训、合同或正式规则，且回退成本较高。

**不设固定年限。** 观察期较短、制度化证据不足时，应保留为 `trend` 并标注待验证，不得因「看起来很大」提前判为革命。

### 3.5 制度与生态响应（佐证项）

监管、诉讼、行业标准、责任与保险规则、教育培训、劳动合同或安全治理等变化，可加强判断，但不是必要条件。引用时必须说明其与所评估变化的关联。

## 4. 成熟度与范围：`stage` 与 L0–L4

### 4.1 `stage`（证据成熟度，必填）

| 取值 | 含义 |
|---|---|
| `signal` | 早期迹象或待验证主张，行业影响与作用机制尚不明确。 |
| `trend` | 已有重复出现、扩散或流程/组织影响的证据，但四项硬门槛尚未全部满足。 |
| `revolution` | 四项硬门槛均有足够证据支持，并已记录适用范围、归因、结果方向、结构维度、反证、负面后果与分配影响。 |

### 4.2 L0–L4（范围与深度，说明性标签）

| 层级 | 说明 |
|---|---|
| L0 | 噪声 / 宣传 |
| L1 | 工具效率：同一流程更快、更便宜、更准确 |
| L2 | 流程与组织重构：协作方式、岗位或组织边界发生变化 |
| L3 | 行业革命：行业层面的结构性重组 |
| L4 | 跨行业 / 宏观制度变革：多个相互关联的行业重组改变宏观制度、基础设施或社会运行方式 |

L0–L4 是帮助沟通的**说明性标签**，不是强制数据字段，也不参与自动判定。`stage` 与 L 层级不是同一维度：`stage` 记录证据成熟度，L 描述范围与深度。`revolution` 可以发生在细分领域（L3 式变化），此时必须清楚标明范围，不能据此泛化为整个行业。不要仅凭 `scope: cross_industry` 推出 L4，也不要要求每条 `revolution` 都覆盖整个行业。

## 5. 数据字段

以下字段沿用 `docs/00-plan.md` 的条目 frontmatter 体系。

| 字段 | 允许值 / 内容 | 是否必填 | 适用阶段 |
|---|---|---|---|
| `stage` | `signal \| trend \| revolution` | 必填 | 全部 |
| `scope` | `subsector \| industry \| cross_industry` | 必填 | 全部 |
| `attribution` | `AI-induced \| AI-enabled/accelerated \| unclear` | 必填 | 全部；早期证据不足可填 `unclear` |
| `valence` | `positive \| negative \| mixed \| unclear \| contested` | 必填 | 全部；方向未明时填 `unclear` |
| `revolution_dims` | `value_creation`、`labor_division`、`business_model`、`market_structure`、`power_distribution`、`institutional_governance` 的多选 | 条件必填：`revolution` 至少一项；其他阶段可选 | 全部，重点用于 `revolution` |
| `evidence_checklist` | 对五项门槛分别记录状态与理由（状态见下） | 必填；早期阶段允许多项为 `insufficient` | 全部 |
| `counterevidence` | 主要反证与替代解释；若尚未识别，明确写「目前未识别」 | 必填 | 全部 |
| `distribution_impact` | 已知受益方、受损方、影响分布，或「尚不清楚」 | 必填 | 全部 |
| `negative_impacts` | 已识别或已有证据的负面后果（就业、隐私、安全、生态、权力集中、成本转嫁等）；若无，写「目前未识别」 | 必填 | 全部 |
| `evidence_notes` | 机制、观察范围、时间跨度、指标、来源与独立性说明；可链接证据 | 必填，简述即可 | 全部 |
| `L_level` | L0–L4 | 可选，不进入强制字段 | 需要沟通时使用 |

说明：

- `scope` 记录**该条目主张的影响范围**，不必与条目的所属目录层级相同。`subsector` 对应项目中的细分行业（`subindustry`）。`cross_industry` 仅用于跨多个行业且证据表明变化相互关联的情形；不能只因多个行业都在采用 AI 就使用。
- `revolution_dims` 表示有证据显示发生了哪些**结构维度变化**，不是潜在影响清单。若变化只体现在效率提升，没有结构维度得到支持，不应判为 `revolution`。
- `negative_impacts` 与 `counterevidence` 分开：前者记录负面后果，后者记录对因果主张的挑战。负面后果本身不能替代反证检查，反证也不能承担负面后果的记录。
- `evidence_checklist` 使用固定键，逐项记录 `supported | partial | insufficient | not_applicable`，并附理由：

  - `causal_contribution`
  - `structural_reorganization`
  - `sector_materiality`
  - `durability`
  - `institutional_response`（佐证项）

  不计算总分，不以多数项通过或加权平均替代逐项判断。`not_applicable` 仅在门槛确实不适用于该主张时使用，并须说明原因。

### 5.1 Frontmatter 示例

```yaml
stage: trend                     # signal | trend | revolution
scope: subsector                 # subsector | industry | cross_industry
attribution: AI-induced          # AI-induced | AI-enabled/accelerated | unclear
valence: mixed                   # positive | negative | mixed | unclear | contested
revolution_dims: [business_model, market_structure]
evidence_checklist:
  causal_contribution:
    status: partial
    note: 机制可解释，但尚未排除需求周期的影响
  structural_reorganization:
    status: supported
    note: 岗位分工与定价方式发生变化
  sector_materiality:
    status: partial
    note: 已超出试点，但扩散证据仅覆盖部分头部主体
  durability:
    status: insufficient
    note: 观察期较短，尚未形成制度化证据
  institutional_response:
    status: partial
    note: 监管征求意见已启动，尚未形成规则（佐证项）
counterevidence: 目前未识别主要反证；需继续跟踪低采用主体是否出现同类变化。
distribution_impact: 平台与头部服务商获益；部分重复性岗位议价权下降；中小机构影响尚不清楚。
negative_impacts: 部分重复性岗位议价权下降；中小机构可能面临成本上升；未识别行业级就业净减少。
evidence_notes: 机制、观察范围、时间跨度、指标口径、来源独立性说明与链接。
```

## 6. 反证、分配与危害检查

### 6.1 反证检查

- 没有 AI 时，变化是否仍会发生或已在发生？
- 未采用或低采用的主体是否也出现同类变化？
- 观察到的是否只是效率提升，而非结构变化？
- 其他技术、政策、资本周期或需求变化能否解释结果？
- 证据是否独立且可核验？关键判断是否只依赖单一来源？
- 变化是否跨主体、跨时间，且超出少数试点？

**反证是判断的一部分，不是附加说明。** 没有找到可信反证时，明确写「目前未识别」，不得留空。

### 6.2 分配与危害检查

- 谁获益、谁承担成本？控制权或议价权是否改变？
- 已发生的负面后果是什么？证据是否充分？是否与预测、情绪或个案混在一起？
- 结果方向（`valence`）与 AI 的因果角色（`attribution`）是否被分别记录？
- 负面后果是否写入 `negative_impacts`，而不是混入 `counterevidence`？

负面后果可以与正面结果并存；此时应使用 `valence: mixed`（或 `contested`），并在 `negative_impacts` 与 `distribution_impact` 中分别说明。

### 6.3 更新规则

`stage` 是基于当前证据的**可更新判断，不是永久标签**。出现新反证、采用扩散停滞、结构变化未持续，或原有因果解释被更好的替代解释取代时，应重新评估；允许从 `revolution` 下调。每次更新都记录 `updated` 与理由。

## 7. 来源与证据独立性

- 沿用 [docs/06-sources.md](06-sources.md) 的来源分级与取证要求。
- **不设机械的「至少两个来源」硬规则。** 但 `stage: revolution` 必须有足以支持四项硬门槛的证据，并应尽可能进行独立证据的交叉核验。
- 独立证据不等于不同网址：多篇转述同一份报告仍属于同一条证据链。反过来，一套高质量的直接数据可能比多个弱来源更有力。
- 若关键判断只依赖单一来源且缺乏核验，应降低 `confidence`，并谨慎暂缓 `revolution`。
- 关键事实的来源门槛（见 [docs/02-entry-schema.md](02-entry-schema.md) 第 3 节：至少 1 个 A 级来源，或无 A 级时至少 2 个独立 B 级来源）同样适用于负面案例。负面案例不能仅凭结果恶化或时间先后支撑归因。

## 8. 快速判定流程

1. 明确被评估的变化与主张范围（`scope`）。
2. 说明 AI 的作用机制与归因（`attribution`），并独立判断结果方向（`valence`）；证据不足分别填 `unclear`。
3. 逐项检查四项硬门槛，填写 `evidence_checklist`。
4. 记录 `revolution_dims`（有证据的结构变化）。
5. 写清主要反证、负面后果、分配影响与证据独立性（`counterevidence`、`negative_impacts`、`distribution_impact`、`evidence_notes`）。
6. 根据证据选择 `stage`；不确定时保留为 `trend`，并注明待验证问题。
7. 随新证据更新判断，必要时降级。

## 9. 常见错误

- **把广泛采用当作革命**：采用率是线索，不是结构变化的证明。
- **把降本增效当作结构重组**：没有结构维度变化时，最多是 L1/L2 式变化。
- **把新闻热度当作行业影响**：需要扩散证据与行业后果。
- **把短期试点当作持续变化**：观察期短时保留为 `trend`。
- **把相关性当作因果**：必须检查替代解释与反事实。
- **只写支持证据**：反证、替代解释与分配影响必须记录。
- **用总分替代逐项门槛**：四项硬门槛不能互相补偿。
- **把 L4 当默认目标**：`scope: cross_industry` 不等于 L4，也不等于 `revolution`。
- **把正面案例当默认革命**：效率提升、正面新闻或单点成功不能自动抬高 `stage`。
- **把革命等同于进步**：负面或破坏性重组只要满足同样门槛，同样可以判为 `revolution`。
- **把负面情绪或个案当成负面革命**：结果变差、新闻热度或单一公司遭遇都不足以证明行业级结构性重组。
- **把 `valence` 当 `attribution`**：结果好坏与 AI 是否是主因是两个维度，必须分别记录。
- **把 `negative_impacts` 与 `counterevidence` 混用**：前者记录负面后果，后者记录反证和替代解释。

## 10. 与项目其他文档的关系

- [docs/00-plan.md](00-plan.md)：条目字段、目录结构与里程碑。
- [docs/06-sources.md](06-sources.md)：来源分级与取证要求。
- [CHECKLIST.md](../CHECKLIST.md)：撰稿与复核步骤。
- 本文是革命判定与 `stage` / `scope` / `attribution` / `valence` 字段的权威说明；字段本身与其他必填字段一并写入条目 frontmatter。
