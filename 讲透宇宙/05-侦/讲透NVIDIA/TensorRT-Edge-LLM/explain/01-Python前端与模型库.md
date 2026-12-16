# 01 · Python 前端与模型库

## 角色定位

`tensorrt_edgellm/` 是全链管线的第一段：把 HuggingFace checkpoint 变成量化后、可被 EdgeLLM 编译器接受的 ONNX。它的独特哲学是**从零实现而非 trace**——不依赖不稳定的 HuggingFace FX 图，而是用 ONNX builtin+custom ops 重新实现每个 LLM 架构，直接读稳定的 safetensors 权重。这让它成为"30 模型族口径"（27 个族目录）的结构库：qwen3 全家、gemma4 文本/视觉/音频、internvl3(_5)、nemotron_h/_omni/3_5_asr、phi4mm、cosmos3(_reasoner)、pi05 机器人策略、diffusion_gemma、dflash(_2)、dspark、eagle3 等。

## 内部结构

四层漏斗：

1. **门面层**：`__init__.py` 用 `__getattr__` 惰性导出（重量级依赖不在 import 期加载）；`config.py`（2825 行 54 函数 7 类）解析 HF config.json 成 ModelConfig/QuantConfig，含 gemma4/muse/diffusion 等模型类型特判；`model.py:227` 的 `AutoModel.from_pretrained()`（:231）注册表分发工厂。
2. **checkpoint 层**：`checkpoint/checkpoint_utils.py`（1235 行）做 RoPE scaling 归一、dtype 映射、LLM 子配置提升；`_native/load.py`（195 行）定位 native 扩展+sha256 校验；`repacking.py` 权重重排。
3. **模型层**：基座 `models/default/modeling_default.py`（1351 行 7 类，Attention 256 行）；共享算子 `models/ops.py`（2344 行 99 函数）；量化线性全家桶 `models/linear.py`（955 行 15 类，LinearBase/Method 体系+FP16/FP8/NVFP4/INT4 实现）。
4. **CLI 层**：`scripts/` 六入口（quantize/export/insert-lora/process-lora/merge-lora/reduce-vocab）。

## 外部连接

上游对接 HF checkpoint 与 `nvidia-modelopt`（量化），下游对接 ONNX 消费者（experimental/builder 与 cpp/builder）。`lora/lora.py`（718 行 24 函数）向 ONNX 图内 MatMul 定位做权重合并（含 fp8 DQ 链处理）；`dflash.py` 的 DFlashContract 向运行时投机解码层（cpp/runtime/decoding/dflashDecoder）提供版本契约。

## 数据流

以导出一个 qwen3_moe 为例：`AutoModel.from_pretrained` 按 config 分发到 `models/qwen3_moe/modeling_qwen3_moe.py`（1015 行）的 Qwen3SparseMoeBlock（485 行 8 方法）→ 各 Linear 经 `linear.py` 的 make_linear 按 QuantConfig 选精度实现 → attention/MoE 调 `ops.py` 的插件 custom op → 权重经 checkpoint 层装载与重排 → 交给 `onnx/export.py` 导出（见 02 篇）。

## 设计决策

- **重建而非 trace**：牺牲实现工作量换取对 ONNX 面的完全控制（custom op 精确到插件属性）。
- **nvfp4Moe 双插件分派前置在 Python**：`ops.py:41-56` 注释块钉版——Nvfp4MoePlugin（SM100/101/110，FC1=64-row up/gate interleave）与 NvFP4MoEPluginGeforce（SM12x，FC1=plain concat）共享 11 输入 ONNX 面但权重布局不同，`use_geforce_nvfp4_moe()`（ops.py:89）按 `EDGELLM_NVFP4_MOE_TARGET`（默认 sm110）分派，custom op 注册在 ops.py:1761/:1904。
- **混合架构一等公民**：qwen3_5 的 GdnMixer（modeling_qwen3_5_text.py，1687 行，GdnMixer 312 行）与 gemma4 的滑窗/k=v/局部注意力分派（modeling_gemma4_text.py 2433 行 13 类，Gemma4Attention 333 行）说明 GDN/Mamba/滑窗已是基线能力而非特例。

## 新人提示

改模型先查双份：Python 算子级在 `tensorrt_edgellm/models/`，引擎侧组件级在 `experimental/builder/models/`（同名族两套）。HF checkpoint 张量名兼容是硬约束（AGENTS.md）。transformers/onnx/torch 版本钉死在 pyproject.toml，升级前必查。`config.py` 的 2825 行里模型类型识别逻辑是"新模型进线"的第一改动点。

---
*基线 commit 1231d641；锚 18 处。*
