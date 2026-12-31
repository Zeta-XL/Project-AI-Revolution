# 撰稿与评审流程

> 版本：v0.1（2026-12-31）
> 许可证：MITNC-1.1（见 [LICENSE](../LICENSE)）
> 配套：[AGENTS.md](../AGENTS.md)、[CHECKLIST.md](../CHECKLIST.md)、[实施计划](00-plan.md)

## 1. 原则

- **先读再改**：动手前确认 [AGENTS.md](../AGENTS.md)、[CHECKLIST.md](../CHECKLIST.md) 与相关规范。
- **一次改动一个主题**：一个行业、一个条目、一次脚本或文档修复分别提交，便于评审和回溯。
- **人工评审合并**：脚本只负责校验、索引、脚手架与站点构建，不自动发布或改写已发布内容。
- **透明标注**：AI 生成的草稿、摘要、翻译必须标注 `machine-draft` 或等价说明，并经人工复核后才能发布。
- **事实可追溯**：结论必须能回到来源；区分已发生事实、分析判断与预测。

## 2. 工作流程

1. **采集**：记录事件、变化、来源与时间。来源要求见 [docs/06-sources.md](06-sources.md)。
2. **分类**：按 [data/taxonomy.yaml](../data/taxonomy.yaml) 确定行业与细分行业；无法归属时先在 Issue 或 `inbox/` 讨论，不直接新增目录。
3. **撰稿**：用 `scripts/new_entry.py` 创建中英骨架；先完成中文主稿，再补英文译稿或在 frontmatter 中标记 `translation_status: pending`。
4. **革命判定**：按 [docs/07-revolution-criteria.md](07-revolution-criteria.md) 填写 `attribution`、`valence`、`evidence_checklist`、`negative_impacts` 等字段。
5. **本地校验**：运行下方“校验命令”，并确认索引与站点构建通过。
6. **提交 PR**：描述改动目的、来源、双语状态和未执行校验的原因，完成 PR 模板检查清单。
7. **评审与合并**：至少一名评审人核对事实、来源、双语状态、版权与许可；合并前 CI 必须通过。
8. **维护**：按月检查 `translation_status: pending` 与行业 README；按季度复核过期条目，更新 `updated`，保留历史。

## 3. 校验命令

首次使用先安装依赖：

```bash
python -m pip install -r requirements.txt
```

提交前在仓库根目录运行：

```bash
python scripts/validate.py --strict
python scripts/build_index.py
python scripts/build_site.py
python -m unittest discover -s tests -v
```

说明：

- `data/index/` 由 `build_index.py` 生成并提交；提交前检查 `git status --short -- data/index`，确保索引与内容一致。
- `build_site.py` 使用 `.site-src/` 与 `site/` 作为构建目录，二者均不提交；本地预览草稿可加 `--include-drafts`，提交前仍以默认构建为准。
- 外部链接可达性检查（`check_links.py`，尚未落地）按 [CHECKLIST.md](../CHECKLIST.md) 人工核对，并在 PR 中说明。

## 4. 提交与 PR 约定

- commit 信息使用中文简洁说明目的，专有名词保留原文。
- PR 标题建议使用 `内容 | 行业/主题 | 简述` 或 `脚本/文档 | 范围 | 简述`。
- 新增/修改条目时，在 PR 中列出：条目路径、来源、双语状态、革命判定结论与不确定性。
- 未执行某项校验时，必须写明原因；不得以“CI 会跑”代替本地核对。
- 不提交 `site/`、`.site-src/`、`tmp/`、虚拟环境、缓存、密钥或个人隐私数据。

## 5. AI 协作者

- AI 可以辅助检索、起草、翻译、校验和生成索引，但不得编造来源、统计数字或日期。
- AI 生成内容必须显式标注；评审人应核对关键事实、数字、日期、引文与来源链接。
- AI 不得覆盖他人人工修改；修改前先读当前文件。
- AI 不得自动发布或自动合并；发布与合并由人工完成。

## 6. CI 与合并门禁

CI 配置位于 [`.github/workflows/ci.yml`](../.github/workflows/ci.yml)，在 push 与 pull request 时运行：

1. 安装 `requirements.txt` 依赖；
2. `validate.py --strict`；
3. `build_index.py`，并检查 `data/index/` 是否已提交一致；
4. `build_site.py`（内部执行严格模式站点构建）；
5. 单元测试。

合并前应确认 CI 全部通过。站点部署在后续阶段接入，当前阶段不在 CI 中执行部署。
