# rjha18/vec2vec 知识单元（2026-11-28，commit 5efb3c0）

《Harnessing the Universal Geometry of Embeddings》官方代码：训练 GAN 在不同嵌入模型的潜空间之间做翻译（无监督 GTE → 有监督 GTR；另有 fMRI 被试间翻译支线）。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | ✅（上游快照） | `deepwiki/` |
| understand 图谱 | ✅ 181 节点 / 403 边 / 14 层 / 14 步 tour，validator 0 issues 0 warnings，fingerprints 41 文件 | 本地克隆 `/usr-data/data2/aiplus/model-ops/repos/rjha18/vec2vec/.understand-anything/knowledge-graph.json`（同目录 `NOTES-DIGEST.md` 收 4 条批阶段甄别笔记） |
| ONBOARDING | ✅ 8 节 | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇（翻译器家族 / GAN 引擎 / 训练主循环 / 数据与编码器 / 评测与 OT 基线 / fMRI 与外围） | `explain/explain-0N-*.md` |

验收：804 个行号锚全部界内（`anchor_verify.py`），主会话另抽 11 条源码级结论回源码整行核对全中。最重的坑见上级 `../UNDERSTAND.md`。
