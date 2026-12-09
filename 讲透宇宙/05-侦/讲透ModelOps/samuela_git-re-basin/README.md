# samuela/git-re-basin 知识单元（2026-11-28，commit ef40098）

《Git Re-Basin: Merging Models modulo Permutation Symmetries》官方代码（仓内 `README.md:5` 给出 arXiv 2209.04836）：JAX 实现 weight matching / activation matching / linear mode connectivity 等模型合并基线，MNIST / CIFAR-10 / CIFAR-100 / ImageNet-ResNet50 四条实验线。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | —（B 阶段未收录，走 repo-docs 兜底；见上级 `../README.md`） | — |
| repo-docs | ✅（上游 README 拷贝） | `repo-docs/` |
| understand 图谱 | ✅ 291 节点 / 520 边 / 13 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 60 文件 | 本地克隆 `/usr-data/data2/aiplus/model-ops/repos/samuela/git-re-basin/.understand-anything/knowledge-graph.json`（同目录 `NOTES-DIGEST.md` 收 4 条批阶段甄别笔记） |
| ONBOARDING | ✅ 8 节 | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇（核心库 / MNIST 训练与匹配 / MNIST 基线与 STE / CIFAR-10 线 / CIFAR-100 与 ImageNet / 绘图·机制·环境） | `explain/explain-0N-*.md` |

验收：624 个行号锚全部界内（`anchor_verify.py`：ONBOARDING 112 ＋ explain 512），主会话另抽 24 条源码级结论回源码整行核对全中（含悬空导入 4 处、`src/resnet.py:12` 指向不存在的 `src/common.py`、CIFAR-10/100 两个 resnet20 weight matching 的 `__main__` 入口整段被注释、CIFAR-100 pkl 读写路径差一层等）。文档纠正任务书 3 处（`imagenet_resnet50_interp_plot.py:7` 非 6、`sgd_is_special.py:60-62` 非 59-61、repo-docs 在单元目录内）。最重的坑见上级 `../UNDERSTAND.md`。
