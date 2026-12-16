# 讲透 NVIDIA/trt-samples-for-hackathon-cn

NVIDIA TensorRT 中文黑客松配套样例仓（cookbook 教学主线 + Hackathon2021/2022/2023 三届实战存档）的知识库产物索引。

- 仓库本地路径：`/usr-data/data2/repos/agent-repos/NVIDIA/trt-samples-for-hackathon-cn`
- 图谱：仓内 `.understand-anything/knowledge-graph.json`

## 产物状态表

| 产物 | 状态 | 规模/位置 | 备注 |
|---|---|---|---|
| DeepWiki | 未做 | — | 本轮未走 deepwiki 步骤，图谱直达 |
| understand 图谱 | ✅ 完成 | 4605 节点 / 7090 边 / 16 层 / 16 步 tour / validator 0 issues / fingerprints 1912 文件 @ a7d5daee（2026-11-11） | commit a7d5daeef6549ee0fe731b7fe0d944e4f5da20a3 |
| NOTES-DIGEST | ✅ 完成 | 47 条甄别笔记，仓内 `.understand-anything/NOTES-DIGEST.md` | 批阶段 worker 甄别收割 |
| ONBOARDING | ✅ 完成 | `onboarding/ONBOARDING.md`，8 节，≥11000 字符（不计空格），锚 80+（行号锚 82） | 全锚点源码核实 |
| explain 系列 | ✅ 完成 | `explain/` 6 篇（01 数据模型与 Layer / 02 Plugin 与 QDQ / 03 TorchTRT 与六框架 / 04 工具链 Polygraphy+trex / 05 ControlNet 与 vendored / 06 历史插件与 pyi），每篇六节结构、锚 12+ | 行号锚逐条对源码验证 |
| README（本文件） | ✅ 完成 | 状态表 + 勘误 15 条 | — |

## 源码级勘误与钉版（15 条，全部源码实证）

1. **ListAPIs 的 38 份 .pyi 是工具产物非手写源码**。`cookbook/07-Tool/ListAPIs/main.py:22` 调 `list_api("tensorrt", output_path="output/")`（生成器在 `tensorrt_cookbook/utils_cookbook.py:299`）反射导出库 API。对账口径：**pyi 文件总数 38**（tensorrt 27 个版本目录 32 份 + tensorrt_rtx 1.4/1.5/1.6 三份 + polygraphy 0.49.26 两份 + cuda 一份）；"27"只是 tensorrt 版本目录数。10.16/11.1 期起版本目录含 `__init__.pyi`+`tensorrt.pyi` 双件。
2. **2022 赛题是 WeNet ASR，不是 GPT**。`Hackathon2022/README.md:27` 明文"利用 TensorRT 加速 ASR 模型 WeNet（包含 encoder 和 decoder 两个部分）"；图谱导览的"GPT encoder/decoder TRT 化"口径有误。
3. **onnx_outliner 双拷贝同源钉版**。`cookbook/07-Tool/OnnxVisualization/standalone/onnx_outliner/` 与 `cookbook/tensorrt_cookbook/onnx_outliner/` 各 13 文件，`graph_ir.py` 逐字节一致（diff -q 零差异）；包入口 `tensorrt_cookbook/__init__.py:39` 从内嵌拷贝 import `OutlineConfig/outline`——改任何一边都要评估另一边。
4. **MiDaS 第二份拷贝**。`Hackathon2023/controlnet/annotator/midas/` 与 `Hackathon2023/controlnet/ldm/modules/midas/` 同构（api.py/utils.py/midas/），后者缺 LICENSE——仓内共两份 MiDaS，同步成本与 onnx_outliner 同型。
5. **vendored 三方块 = 327 件冻结孤岛**。`annotator/uniformer/` 下 mmcv（170 个 .py）+ mmseg（100 个 .py）+ mmcv_custom/configs/exp；`uniformer/mmcv/__init__.py` 近空壳（仅版权声明，刻意不挂 torch）；`mmcv/utils/ext_loader.py` 是全部 mmcv-ops 动态库入口。import 边基本封闭在岛内，不随上游演化。
6. **测试类名模板复制残留**。`cookbook/tests/NetworkSerialization/test_matrixmultiply.py:22` 与 `test_scale.py:22` 的类名都是 `TestActivationLayer`（复制自 test_activation.py 忘改）；pytest 按文件收集故不影响运行，但按类名过滤会踩坑。
7. **`.skip_unit_test` 语义**：`cookbook/tests/run_tests.py:139` 目录含该文件即整目录禁用发现——与 `skip_tests.yaml` 构成双排除通道；91-OldStuff 大量目录被禁用属预期。
8. **TRT 10.14→10.16 回归孤本记录**。`cookbook/tests/NetworkSerialization/test_qdqstructure.py:23` `@pytest.mark.skip(reason="Pass on TensorRT-<内网地址>, regression on TensorRT-<内网地址>")`——全仓唯一一处版本回归实证，升级 TRT 小版本时的必读资料。
9. **Layer 算子子目录实测 62 个**（`find cookbook/02-API/Layer -maxdepth 1 -type d`）；图谱层摘要的"65 个"为旧口径。
10. **trex 目录编号跳过 02**：00/01/03/04/…/15 共 15 个子目录，不存在 02-*，非缺件。
11. **gradio 演示入口 11 个**（`ls Hackathon2023/controlnet/gradio_*.py`）；图谱层摘要写 12。
12. **OnnxGraphSurgeon 步进教程编号 01-14**（`01_create_model.py`…`14_fold_exporter_subgraphs.py`）；图谱口径"01-19"偏大。
13. **utils_onnx.py 零 import tensorrt**（grep 实证 0 条）——CLAUDE.md 声明的依赖方向铁律（"utils_onnx may not import tensorrt"）有源码实证；同理 `utils_private` 有意不入库（`__init__.py:24-29` try/except，依赖 TRT 非公开 plan 序列化布局）。
14. **01-SimpleDemo 实为四入口**：`main.cpp`/`main-numpy.py`/`main-pytorch.py`/`main-cookbook.py`——不止"裸 API 与 cookbook 封装"两分法，pytorch 入口常被漏数。
15. **全仓唯一 LFS 二进制来自 2022 赛道**：`.gitattributes:1-2` 仅 `Hackathon2022/code/encoder.onnx`/`decoder.onnx` 走 LFS；cookbook 侧 .onnx 一律代码现场生成（如 `90-Research/04-APIChoice/prepare_input.py` 明示不提交 .onnx）。浅克隆需 `git lfs pull`。

## 其他钉版要点

- **六框架迁移线**（`cookbook/03-Workflow`）：PyTorch/TF2/Paddle/OneFlow/MindSpore/JAX；JAX 样例文件头带 numpy StringDType 兼容补丁（`JAX-ONNX-TensorRT/main.py:23-24`）。
- **优雅退出范式**：缺依赖一律 `[SKIP]`+`SystemExit(0)`（`05-Plugin/CuteDSLPlugin/main.py:46`、`10-TensorRT-RTX/00-AllInOne/main.py:21-22`），不炸整章 runner。
- **PyTorch-KVCache 专线**：`pyTorch-KVCache-ONNX-TensorRT/main.py:22` 记录 gpt2-medium 解码图 99 个 I/O 张量的爆炸问题，技术源自 `99-Todo/chatglm-6b.md` 手写管线。
- **2023 决赛四模块拆分**：`export_onnx.py` 的 CLIPNet/GuidedHintNet/ControlNet/Decoder（`:25/:53/:66/:156`）；`cldm/hack.py` 用 monkeypatch 铺路（`:16` CrossAttention.forward、`:23` FrozenCLIPEmbedder.forward）。

## 产物目录

```
讲透NVIDIA/trt-samples-for-hackathon-cn/
├── README.md            # 本文件
├── onboarding/
│   └── ONBOARDING.md    # 8 节导览（≥5000 字，锚 80+）
└── explain/             # 6 篇精讲（六节结构，每篇锚 12+）
    ├── 01-cookbook数据模型与Layer算子.md
    ├── 02-Plugin三件套与QDQ插件.md
    ├── 03-TorchTRT与六框架迁移.md
    ├── 04-工具链Polygraphy与trex.md
    ├── 05-ControlNet与vendored孤岛.md
    └── 06-历史插件与pyi快照.md
```
