# 01 · unsloth/models/llama.py —— FastLlamaModel 基座：全仓心脏

## 角色定位
llama.py（3475 行，全仓最大文件）承载语言线的根类 `FastLlamaModel`（llama.py:2085）。它不是"LLaMA 模型实现"，而是一台**模型改造机床**：接收任意 HF Llama 系模型，把注意力、RoPE、CE 损失、梯度检查点逐层换成 unsloth 的 Triton 实现，再挂上 LoRA。九个架构子类（mistral/gemma/gemma2/granite/cohere/falcon_h1/qwen2/qwen3 + loader.py:121 的 FastLanguageModel）全部继承它，图谱 28 条 inherits 边中 10 条指向此类。

## 内部结构
- **RoPE 家族**：文件前部定义 `LlamaRotaryEmbedding`/`LlamaLinearScalingRotaryEmbedding`/`LlamaExtendedRotaryEmbedding`/`LongRopeRotaryEmbedding`（图图谱 class 节点按序可见），为不同位置编码方案提供快速路径。
- **`PeftModel_fast_forward`（llama.py:1517）**：重写 PEFT 的前向，消除 adapter 路径的冗余拷贝；llama.py:2112 处直接 `PeftModelForCausalLM.forward = PeftModel_fast_forward` 完成猴子补丁（顶部 llama.py:105 import peft 符号即为此用）。
- **`FastLlamaModel.from_pretrained`（llama.py:2131）**：子类共享的加载主流程——设备映射、量化加载（4bit/8bit/16bit 分支）、算子替换、tokenizer 修复全在此。
- **`get_peft_model`（llama.py:2630）**：LoRA 注入入口，:2669 处把非语言模型委托给 `FastBaseModel.get_peft_model`（vision.py:319）。

## 外部连接
- 被依赖：loader.py 的两个入口类直接/间接调用它；qwen3_moe.py:176 `FastQwen3MoeModel(FastQwen3Model)` 是孙辈。
- 子类差异举例：gemma2.py:580 `FastGemma2Model(FastLlamaModel)` 处理 Gemma2 的对数软钳制与双向滑动注意力；falcon_h1.py（764 行）是最大的单架构适配。
- 依赖：models/_utils.py 的通用补丁原语（`prepare_model_for_kbit_training` _utils.py:1018、`patch_tokenizer` _utils.py:1827）、kernels/ 的全部算子、unsloth_zoo 的工具函数。
- registry/registry.py 提供模型名→加载参数的查表支持。

## 数据流
`FastLanguageModel.from_pretrained`（loader.py:123，签名默认 `load_in_4bit=True`、`use_gradient_checkpointing="unsloth"`——后者是字符串枚举而非 bool，unsloth 自有梯度检查点实现）→ 委托 llama.py:2131 → 逐层 patch → 返回的 model 再经 get_peft_model（llama.py:2630）注入 LoRA（:2706 处 isinstance(PeftModelForCausalLM) 判断防止二次包装）。训练态与推理态由方法对切换：`for_inference`（llama.py:3385，关闭梯度、启用推理优化）与 `for_training`（llama.py:3426，按 use_gradient_checkpointing 重开检查点缓冲）——rl.py:263 的 wrapper 正是围绕这对方法保存/恢复状态。

## 设计决策
1. **"类即命名空间"**：3475 行全挂一个类，牺牲可读性换取补丁集中管理——所有替换点在一处可审计。
2. **共享 from_pretrained**：九个子类不重复实现加载，只在类属性上声明架构差异（如 gemma2 的软 clamp），符合"补丁集合"的产品定位。
3. **直接替换 PEFT 内部方法**（llama.py:2112）：比子类化 PeftModel 更激进，保证任意用户代码路径都被加速。

## 新人提示
读此文件先跳 `class FastLlamaModel`（llama.py:2085）的方法分界，再按 from_pretrained(:2131) → get_peft_model(:2630) 两条主线走；文件前 1500 行是 RoPE 与 PEFT fast_forward 的辅助定义。注意 llama4.py 是 16 行纯注释死代码（:15-16），Llama4 支持从未落地——别在继承树里找它。锚点均 @4cb7229a。
