## 改动说明

<!-- 说明本次改动的内容、目的和影响范围。 -->

## 内容检查

- [ ] 已阅读 `AGENTS.md`、`CHECKLIST.md` 与对应的 `docs/` 规范
- [ ] 新增/修改的内容归属正确（行业、细分行业、taxonomy）
- [ ] 条目 frontmatter 字段完整，`sources` 可访问且附发布日期
- [ ] 双语配对正确；缺失英文稿已明确标记 `translation_status: pending`
- [ ] 革命判定字段已按 `docs/07-revolution-criteria.md` 核对
- [ ] 只包含原创摘要与短引用，未搬运第三方全文
- [ ] 未删除或改写 `LICENSE`、版权声明与来源标注
- [ ] AI 生成或辅助内容已按要求标注，且已经人工复核
- [ ] 未提交 `site/`、`.site-src/`、`tmp/`、密钥或隐私数据

## 本地校验

- [ ] `python scripts/validate.py --strict` 通过
- [ ] `python scripts/build_index.py` 通过，且 `data/index/` 已随提交更新
- [ ] `python scripts/build_site.py` 通过
- [ ] `python -m unittest discover -s tests -v` 通过

## 未执行校验及原因

<!-- 如没有未执行项，填写「无」。 -->
