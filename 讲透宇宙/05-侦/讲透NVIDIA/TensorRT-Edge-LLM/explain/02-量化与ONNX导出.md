# 02 · 量化与 ONNX 导出

## 角色定位

`tensorrt_edgellm/quantization/` 与 `tensorrt_edgellm/onnx/` 构成 Python 前端的两条变换线：前者把 FP16 checkpoint 校准成低精度（八种格式：fp16/fp8/nvfp4/int4_awq/int4_awq_modelopt/int4_gptq/int8_sq/mixed_precision），后者把 PyTorch 模型翻成 EdgeLLM 编译器唯一接受的 ONNX builtin+custom ops。两条线在 CLI 上分别对应 `tensorrt-edgellm-quantize` 与 `tensorrt-edgellm-export`（`tensorrt_edgellm/scripts/` 注册于 pyproject.toml）。

## 内部结构

**量化线**：`quantize.py`（1366 行）编排 ModelOpt 校准全流程；`quantization_configs.py`（400 行）构造 ModelOpt quant cfg——方法/权重/输入三路条目；`datasets/__init__.py` 注册表（register/get_dataset/resolve_dataset，未注册抛 UnknownCalibrationDataset）；`models/` 是草稿校准（mtp/eagle3/dflash_draft+attention_scale）与 gemma4/nemotron_h/qwen3 系 patch，`models/layers.py` 提供 RMSNorm/SwiGLUMLP/RotaryEmbedding 校准共享层。

**导出线三件套**：`export.py`（1188 行）——`export_onnx()`（:76）主入口走 `torch.onnx.export(dynamo=True)`（:1146），后处理包括 nvfp4 dtype 修复、插件可选输入剥离、零体积 initializer 清理、共享 scalar 提升；`dynamo_translations.py`（1858 行 51 函数）——custom op→ONNX 翻译规则层，覆盖 attention/QSA 插件、fp8/nvfp4 量化 QDQ、MoE，另有 export_encoder 视觉编码器导出；`onnx_custom_schemas.py`——全部自定义算子 schema 字典。

## 外部连接

上游：PyTorch 模型（来自 01 篇的模型库）+ ModelOpt 量化库 + 校准数据集。下游：`experimental/builder/`（Python 构建核心）与 `cpp/builder/`（llmBuilder）都消费这份 ONNX；`lora/lora.py` 在量化链上处理 fp8 DQ 链。

## 数据流

典型顺序是先量化后导出：checkpoint → `quantize.py` 按量化配置跑校准（datasets 提供样本，草稿模型有专用校准路径）→ 产出带 QDQ/低精度权重的量化 checkpoint → `export.py` 动态导出 → `dynamo_translations.py` 把每个 custom op 翻成带插件属性的 ONNX 节点 → schema 校验 → 落盘 ONNX 交 builder。

## 设计决策

- **dynamo 路线**：`torch.onnx.export(dynamo=True)`（export.py:1146）而非 legacy trace——新 torch 的官方路线，配合手写翻译层保证 custom op 语义精确。
- **nvfp4Moe 布局陷阱在 schema 层就有标注**：`onnx_custom_schemas.py:1629` 注明 SM100/101/110 的 split FC1/FC2 与 64-row up/gate interleave；`:1872` 的 Geforce schema 注明 "share the 11-input ONNX surface as Nvfp4MoePlugin; FC1 packing convention..."——双插件同面异布局，重排代码靠 `use_geforce_nvfp4_moe()` 选边。
- **量化格式矩阵宽**：八种格式不是并列营销词——int4_awq 与 int4_awq_modelopt 是两条来源线（自校准 vs ModelOpt 产出），mixed_precision 允许逐层选精度，全部反映在 QuantConfig 解析（config.py 2825 行）与 linear.py 的 15 类线性实现里。
- **导出后处理是必经工序**：nvfp4 dtype 修复等步骤说明 dynamo 原始输出不可直接用，须清洗。

## 新人提示

模型验收的官方形状是 export→build→inference 全链（AGENTS.md 钉版），export-only 只是下游管线的冒烟。排查量化精度问题先看 `quantization_configs.py` 的三路条目构造，再看 linear.py 对应实现类。加新校准数据集走 `datasets/__init__.py` 注册表而非硬编码。改 `dynamo_translations.py` 时注意每个翻译规则与 `onnx_custom_schemas.py` 的 schema 必须同步——一边改了另一边忘了是经典事故。

---
*基线 commit 1231d641；锚 14 处。*
