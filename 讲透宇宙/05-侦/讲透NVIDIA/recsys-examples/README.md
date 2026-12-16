# 讲透 NVIDIA/recsys-examples

NVIDIA 生成式推荐系统示例仓的知识库产物索引：五大 GPU 库（dynamicemb/hstu/gr_decode_atten/recsys_kvcache_manager/talos）+ 三条示例线（HSTU 训推/SID-GR 训练/sid-gr-inference 连续批引擎）。

- 仓库本地路径：`/usr-data/data2/repos/agent-repos/NVIDIA/recsys-examples`
- 图谱：仓内 `.understand-anything/knowledge-graph.json`

## 产物状态表

| 产物 | 状态 | 规模/位置 | 备注 |
|---|---|---|---|
| DeepWiki | 未做 | — | 本轮图谱直达 |
| understand 图谱 | ✅ 完成 | 4759 节点 / 9369 边 / 14 层 / 15 步 tour / validator 0 issues / fingerprints 802 文件 @ `37c404d8`（2026-11-12） | commit 37c404d8ef7b238770269c9ed78b93f78cf9eba3（2026-10-27） |
| NOTES-DIGEST | ✅ 完成 | 1 条，仓内 `.understand-anything/NOTES-DIGEST.md` | docker 多阶段构建笔记 |
| ONBOARDING | ✅ 完成 | `onboarding/ONBOARDING.md`，8 节，14307 字符（不计空格），唯一验证行号锚 76 | 全锚点脚本核验（BAD=0） |
| explain 系列 | ✅ 完成 | `explain/` 5 篇（01 dynamicemb KV 表 / 02 gr_decode_atten 全架构 / 03 hstu Hopper 主循环 / 04 FlexKV 与 Talos / 05 三示例线），每篇 2400-3926 字符、六节结构、唯一行号锚 14/15/12/16/17 | 行号锚逐条对源码验证 |
| README（本文件） | ✅ 完成 | 状态表 + 勘误 12 条 | — |

## 源码级勘误与钉版（12 条，全部实证）

1. **`.gitmodules` 不含 sid-gr-inference**。图谱摘要称"子模块定义：sid-gr-inference 等外部仓挂接"——实际 `.gitmodules:1-13` 只有四个：`third_party/cutlass`、FBGEMM（**fork `jiayus-nvidia/FBGEMM` 分支 `recsys-examples-dev`，非上游主线**）、FlexKV（taco-project）、nv-embedding-cache。`examples/sid-gr-inference/` 是仓内一手代码（167 文件进图谱）。
2. **`jenkins/L0_Test.groovy` 是 0 字节空文件**（`wc -l` 实测 0）。图谱摘要"Jenkins L0 测试管线（1 行占位）"仍高估——L0 管线在仓内实际不存在，别按"有 CI 管线"做部署假设；真正的 CI 在 `.github/workflows/blossom-ci.yml`（106 行）。
3. **README"三大 GPU 库"口径漏两库**。README.md:15-17 只列 DynamicEmb/KVCache Manager/gr_decode_atten；`corelib/` 实为五库——hstu（SM90 手写内核库）被折进 examples 表述行（README.md:9 以 `fbgemm_gpu_hstu` 字样带过）、talos 另立一节（README.md:20）。按"三库"盘点会漏掉 hstu/talos 两个 corelib。
4. **scanner 大面积失败 185+ 补扫**。图谱生成期 Python 侧 importMap 大面积为空（185+ 文件需 worker 补扫；`.understand-anything/tmp/` 下 348 个 `context-*.txt` 重扫产物在案，含 IMPORTS/NEIGHBORS/头部源码三段式）。引用图谱 imports 边密度时须知其来自手扫而非 scanner。
5. **src-layout/多导入根盲区**。各子项目导入根互不相同：`examples/hstu/training/trainer/training.py:19-31` 以 `commons.*` 导入（根=examples/）；`examples/sid-gr-inference/` 是 PEP src-layout（根=src/）；`examples/sid_gr/model/jagged_flash_attn_block.py:50-69` 运行时把 `corelib/gr_decode_atten` 注入 sys.path。scanner 单一仓库根假设下这些边全部断裂，靠补扫回填。
6. **trainer 自引用过滤**。仓内有两处同名 `training/trainer/training.py`（`examples/hstu/training/trainer/training.py:142` 与 `examples/sid_gr/training/trainer/training.py:119`，各有一个 `train_with_pipeline`），且 `examples/hstu/test/test_pipeline.py` 等跨线引用同名模块——merge 时按文件全路径消歧，按 basename 会撞车。
7. **sm120 无独立内核**。`corelib/gr_decode_atten/src/sm120/flash_fwd.py` 仅 76 行=SM80 逻辑+99KB 共显存容量适配；Blackwell 真正主力是 `src/sm100/flash_fwd.py`（3132 行）。"四代各有自研内核"是误读——sm120 是复用。
8. **decode 路径无张量核**。`src/decode/flash_fwd.py`（540 行）走 tile_m=1 标量 FMA（MmaUniversalOp 1x1x1），SM80/90/100 通用——束宽=1 的场景张量核不划算，这条路径的存在说明"GR 解码注意力全走张量核"的直觉不成立。
9. **gr_decode_atten 的 FA 血统要按注释对账**。`src/common/mask.py:15` 版权行 "Copyright (c) 2025, Tri Dao"；`interface.py:57` 注释 "ported from FA Hopper C++ heuristics.h"——heuristic 与 mask 等组件源自 FlashAttention 生态移植，追上游修复时应对 FA 仓。
10. **FBGEMM 是定制 fork**。`.gitmodules:5-8`：`jiayus-nvidia/FBGEMM` 分支 `recsys-examples-dev`——Blackwell HSTU 注意力（README.md:37 "Updates FBGEMM for Blackwell HSTU attention"）等修复在此分支，不等价于上游 facebook/FBGEMM 任意版本。
11. **Blackwell fused 路径的显式限制**。`examples/hstu/ops/fused_hstu_op.py:69-72` 两处 ValueError："Blackwell fused_hstu_op does not support contextual tokens"；`:371-374` 再约束 bfloat16/float16 与 head_dim∈{64,128}——SM100 用融合算子时上下文 token 必须走别的路径。
12. **dynamicemb 优化器是"补缺"而非重造**。`corelib/dynamicemb/dynamicemb/optimizer.py:37` 直接引 FBGEMM `EmbOptimType`，`:40-54` 的 `DynamicEmbOptimType` 只定义 FBGEMM 没有的成员且字符串值设计成可与之 `==` 互比较——存量测试 `== EmbOptimType.X` 继续成立。

## 其他钉版要点

- **体量三巨头**：`key_value_table.py` 4155 行（全仓最大 Python 文件）、`continuous.py` 3904 行（连续批调度核心，被引 154 边全仓最高）、`sm100/flash_fwd.py` 3132 行（Blackwell 注意力）。
- **测试三深水**：dynamicemb 主测试 3646 行（含 PyDictStorage 纯 Python 参照实现）、`test_continuous_scheduler.py` 1889 行（状态机全矩阵）、`test_beam_decode_generate.py` 1035 行（五测试类）。
- **Python 为壳 CUDA 为核**：802 文件中 Python 520 / cpp+cu+cuh 110——corelib 四库的 `.cu/.cuh` 全在 src/ 层被 Python 包装。
- **容器基座**：`docker/Dockerfile:1` NGC PyTorch 26.07 起步，四阶段（base_fbgemm/base_triton/devel/build）构建 Triton Server r26.07；arm64 走源码构建（`:34` 注释）。

## 产物目录

```
讲透NVIDIA/recsys-examples/
├── README.md            # 本文件
├── onboarding/
│   └── ONBOARDING.md    # 8 节导览（≥5000 字，行号锚 60+）
└── explain/             # 5 篇精讲（六节结构，每篇锚 15+）
    ├── 01-dynamicemb-KV表.md
    ├── 02-gr_decode_atten-全架构.md
    ├── 03-hstu-Hopper主循环.md
    ├── 04-FlexKV与Talos.md
    └── 05-三示例线.md
```
