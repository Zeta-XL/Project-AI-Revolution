# CHECKLIST — 工作流程备忘

> 配套说明：[AGENTS.md](AGENTS.md)（入口与硬性规则）、[docs/00-plan.md](docs/00-plan.md)（详细规范）、[docs/02-entry-schema.md](docs/02-entry-schema.md)（字段与模板）、[docs/03-contributing.md](docs/03-contributing.md)（流程与评审）。
> 脚本已提供时优先用 `python scripts/...` 自动校验；未提供或尚未落地的部分按本清单人工核对。

## 当前进度

> 更新日期：2026-12-31

- [x] **阶段 0（地基）已完成**：0A 分类表、0B 字段规范与模板、0C 最小脚本、0D 索引与站点骨架、0E CI 与贡献流程均已落地；真实 CI 已通过。
- [x] **阶段 1（分类与脚手架）已完成**（目标 12 个一级行业）：
  - [x] 1A 分类清单定稿
  - [x] 1B 目录与双语 README 脚手架
  - [x] 1C 内部链接目标路径校验
  - [x] 1D 验收与文档收尾

## 0. 开始前

- [ ] 已读 `docs/00-plan.md`、`docs/01-taxonomy.md`、`docs/02-entry-schema.md`、`docs/03-contributing.md`、`docs/07-revolution-criteria.md` 与 `AGENTS.md`
- [ ] 已确认本次改动属于哪个行业/细分（查 `data/taxonomy.yaml`）
- [ ] 已确认内容类型：`overview | event | analysis | dataset | tool`
- [ ] 已确认不会搬运第三方全文或未授权数据

## 1. 新增行业 / 细分

- [ ] 在 `data/taxonomy.yaml` 增加 `id`（kebab-case）、`name_zh`、`name_en`、`status`
- [ ] 运行 `python scripts/new_industry.py --id ... --name-zh ... --name-en ...`
- [ ] 分类表中已有行业/细分时，可用 `python scripts/new_industry.py --from-taxonomy` 补齐缺失目录（不修改 taxonomy）
- [ ] 生成 `industries/<industry>/_meta.yaml`、`README.md`、`README.en.md`
- [ ] 如新增细分：同时生成 `<subindustry>/` 与 `entries/`
- [ ] 确认未与已有 slug 冲突；改名只走 `aliases`，不改旧目录

## 2. 新增条目（中文主稿）

- [ ] 先定条目 slug：`<YYYY-MM-DD>-<slug>.md`，小写 kebab-case
- [ ] 使用 `python scripts/new_entry.py ...` 或复制 `templates/entry/`
- [ ] 字段明细、来源子字段与模板占位符按 `docs/02-entry-schema.md` 核对
- [ ] frontmatter 必填：`id / title / lang / translation / translation_status / date / updated / industry / subindustry / type / status / impact / confidence / stage / scope / attribution / valence / evidence_checklist / counterevidence / distribution_impact / negative_impacts / evidence_notes / tags / summary / sources`
- [ ] `stage: revolution` 时 `revolution_dims` 至少一项
- [ ] 正文段落齐全：发生了什么 / 为什么重要 / 谁受影响 / 证据与来源 / 不确定性或反方观点
- [ ] 每个事实性结论至少 1 个可访问来源，附 `published` 与 `accessed`
- [ ] 初始 `status: draft`，评审通过后再改 `published`

## 3. 英文译稿

- [ ] 新建同名 `foo.en.md`（中文主稿 `foo.md`）
- [ ] 标题、字段、日期、数字、单位与中文稿一致，不改变原意
- [ ] 专有名词按术语表处理（`docs/05-glossary.md`）
- [ ] 人工翻译：中文稿与英文稿均标 `translation: zh-en`、`translation_status: synced`
- [ ] 机器翻译：标 `machine-draft`，待人工复核后才能改 `synced`
- [ ] 暂不翻译：中文稿标 `translation_status: pending`，并在 PR 中说明

## 4. 来源与版权

- [ ] 来源链接可访问，优先一手来源
- [ ] 引用为短引用并注明出处，不复制全文
- [ ] 图片/数据/图表有授权说明
- [ ] 未删除或改写已有版权与许可声明

## 5. 革命判定

- [ ] 明确被评估的变化、主张范围与 `scope`（`subsector | industry | cross_industry`）
- [ ] 填写 `attribution`（`AI-induced | AI-enabled/accelerated | unclear`），说明 AI 作用机制与替代解释
- [ ] 独立填写 `valence`（`positive | negative | mixed | unclear | contested`），不把结果方向与 `attribution` 混用
- [ ] 逐项填写 `evidence_checklist`：`revolution` 的前四项硬门槛须为 `supported`，第五项 `institutional_response` 仅为佐证
- [ ] `revolution` 至少记录一项有证据支持的 `revolution_dims`
- [ ] `counterevidence`、`distribution_impact`、`negative_impacts`、`evidence_notes` 必填；无主要反证或未识别负面后果时写「目前未识别」
- [ ] 负面案例与正面案例适用相同的因果证明和来源门槛；结果恶化或时间先后不能替代 AI 因果贡献
- [ ] `negative_impacts` 与 `counterevidence` 分开：前者记负面后果，后者记反证或替代解释
- [ ] 核查证据独立性：多篇转述同一报告算同一条证据链；关键判断仅依赖单一来源时降低 `confidence` 或暂缓 `revolution`
- [ ] `stage` 是可更新判断，出现新反证或扩散停滞时重新评估并可下调
- [ ] 判定细节见 [`docs/07-revolution-criteria.md`](docs/07-revolution-criteria.md)

## 6. 校验与提交

- [ ] `python scripts/validate.py` 通过（内部相对链接已校验；外链可达性尚需人工核对）
- [ ] `python scripts/build_index.py` 更新 `data/index/` 并提交生成结果
- [ ] `python scripts/build_site.py` 严格构建双语站点（默认只含 `published`；本地预览可加 `--include-drafts`）
- [ ] `python -m unittest discover -s tests -v` 通过
- [ ] 未提交 `site/`、临时文件、密钥、隐私数据
- [ ] commit 信息用中文说明改动目的
- [ ] 使用 `.github/pull_request_template.md` 完成 PR 检查清单
- [ ] PR 描述中列出：改动条目、来源、双语状态、未执行校验的原因（如有）
- [ ] 确认 CI（`.github/workflows/ci.yml`）全部通过后再合并

## 7. 评审 / 合并

- [ ] 事实与来源核对通过
- [ ] 双语状态标注正确（`synced / pending / machine-draft`）
- [ ] 分类归属正确，未破坏 taxonomy
- [ ] AI 生成内容已复核并保留标注
- [ ] 合并后确认站点/索引更新成功

## 8. 周期维护

- [ ] 每月：检查 `translation_status: pending` 清单，补齐或保持标注
- [ ] 每月：更新活跃行业 `README.md` 与 `README.en.md`
- [ ] 每季度：复核过期条目，更新 `updated` 字段（保留历史，不直接删除）
- [ ] 每季度：检查 taxonomy 是否需要新增细分或合并重复项

## 9. 给 AI 协作者的额外提醒

- [ ] 不臆造来源、统计数字或日期；不确定就标 `confidence: low` 并写清不确定性
- [ ] 不覆盖他人人工修改；修改前先读当前文件
- [ ] 不擅自发布、不擅自翻译覆盖人工稿
- [ ] 只在任务范围内改动，流程性改动同步更新 `docs/` 与 `AGENTS.md`
