# ziplab/SN-Net 知识单元（2026-11-28，commit c2dcf30）

《Stitchable Neural Networks》（CVPR 2023 Highlight，仓内 `README.md:7` 给出 arXiv 2302.06586）官方 PyTorch 实现：把一族预训练"锚网络"按块切开、在切口插入可学习缝合层，训练后用 `reset_stitch_id` 在运行时切换缝合位置，得到一族 FLOPs/精度折中的子网络。仓内四条互相独立的实验线——`stitching_deit/`（plain ViT，DeiT-T/S/B）、`stitching_swin/`（分层 ViT，Swin-T/S/B）、`stitching_resnet_swin/`（CNN 与 CNN-ViT，带仓内 timm fork）、`stitching_levit/`（轻量 ViT，LeViT-192/256）。

| 层 | 状态 | 位置 |
|---|---|---|
| DeepWiki | —（B 阶段未收录，走 repo-docs 兜底；见上级 `../README.md`） | — |
| repo-docs | ✅ 9 文件（根 README ＋ 四条线各自 README） | `repo-docs/` |
| understand 图谱 | ✅ 348 节点 / 415 边 / 14 层 / 16 步 tour，validator 0 issues 0 warnings，fingerprints 72 文件 | 本地克隆 `/usr-data/data2/aiplus/model-ops/repos/ziplab/SN-Net/.understand-anything/knowledge-graph.json`（同目录 `NOTES-DIGEST.md` 收 19 条批阶段甄别笔记） |
| ONBOARDING | ✅ 8 节（§7 列 21 条坑） | `onboarding/ONBOARDING.md` |
| explain | ✅ 7 篇（DeiT 缝合核心 / DeiT 训练与评测 / ResNet-Swin fork 核心 / ResNet-Swin 训练 / Swin 线核心与训练 / Swin 数据·配置与 DeiT 外围 / LeViT 线） | `explain/explain-0N-*.md` |

验收：403 个行号锚全部界内（`anchor_verify.py`：ONBOARDING 125 ＋ explain 278）。因同仓有四条线、文件名大量重名（`main.py`×5、`snnet.py`×4、`README.md`×5、`build.py`×3），文档里的裸文件名锚按章节所属线归位——主会话按主题定向回源码整行核对 100 余处（ONBOARDING §7 全部 21 条 ＋ 五份 README 的全部行号锚 ＋ 各 explain 的抽样），命中全部与所述线一致；纠正 2 处：ONBOARDING §7 第 21 条原写 deit 线"`get_args_parser` 在 params.py"（实为该线全文无此定义，全仓仅 `stitching_levit/main.py:30` 定义），explain-04 的 fork 致谢锚 `README.md:88` 应为 89。最重的坑见上级 `../UNDERSTAND.md`。
