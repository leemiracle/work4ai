# 04 · kernels/ 顶层 —— Triton 基础算子层：提速的物理来源

## 角色定位
kernels/ 顶层 11 个文件（图谱 L11 层 85 节点）是 unsloth "2-5X faster" 的物理兑现处：每个文件对应一类 HF 慢算子的 Triton 替换。它们被 llama.py 基类在加载期逐层注入，用户无感知。

## 内部结构
- **cross_entropy_loss.py（样板，最短完整闭环）**：`:35 _cross_entropy_forward` + `:116 _chunked_cross_entropy_forward`（长序列分块省显存）+ `:206 _cross_entropy_backward`（融合反向）→ `:423 fast_cross_entropy_loss` 统一入口（内部 `Fast_CrossEntropyLoss.apply`，n_items 按 `labels != -100` 计数，支持 logit_softcapping/scaling 兼容 Gemma 系）→ `:458 patch_loss_functions(torch_compile=True)` 注入 HF。:448 处 `torch._disable_dynamo` 只在 torch<2.4.0 时包裹——版本分支直接写在模块级。
- **逐算子替换**：rope_embedding.py（`:185 Fast_RoPE_Embedding`/`:305 Fast_RoPE_Embedding_QK`/`:428 Slow_RoPE_Embedding` 三档 autograd.Function + `:461 inplace_rope_embedding`）、rms_layernorm.py、layernorm.py、swiglu.py（`:59 swiglu_fg_kernel`/`:130 swiglu_DWf_DW_dfg_kernel` 前反向 kernel）、geglu.py（Gemma 系 FFN）、fp8.py（块量化）、fast_lora.py（`:235 apply_lora_mlp_swiglu`/`:267 apply_lora_mlp_geglu_exact`/`:535 apply_lora_qkv`/`:641 apply_lora_o`，把 LoRA 乘法融进 MLP 前向）、flex_attention.py（187 行，xformers/FlexAttention 调度）。
- **utils.py 公用原语**：`:88 calculate_settings`（自动挑 BLOCK_SIZE/num_warps）、`:230 QUANT_STATE`（取 4bit 权重的量化状态对象）、`:80 is_cdna`（AMD CDNA GPU 判定，分流 kernel 变体）、`:75 triton_cast`、`:142 _get_tensor_stream`（拿 CUDA stream 指针做事件同步）。
- **测试锚**：tests/utils/test_qat.py（量化感知训练）、tests/utils/test_attention_masks.py 与算子行为直接挂钩。

## 外部连接
- 上游消费者：llama.py:2131 from_pretrained 的逐层 patch 循环、_utils.py 的接线函数。
- 横向依赖：unsloth_zoo 的 patching_utils/loss_utils（cross_entropy_loss.py:20/29 import）；fp8.py 与 torchao 生态（_utils.py:2095 TorchAOConfig 配套）。
- kernels/__init__.py 汇聚导出，是图谱里 L11 层的枢纽节点。

## 数据流
以 CE 损失为例：HF Trainer 计 loss → 已被替换的 fast_cross_entropy_loss（cross_entropy_loss.py:423）→ logits 展平成 (batch*seq, vocab) → Fast_CrossEntropyLoss.apply → 前向分块（:116）避免整块 softmax 物化 → 反向（:206）一次 Triton kernel 同时产出 logits 梯度 → loss.sum()/n_items 归一化。patch_loss_functions（:458）在模型加载时把这条链焊进 transformers 的 loss 计算。

## 设计决策
1. **替换而非新增**：所有算子保持与 HF 相同的函数签名/语义（含 -100 掩码、softcapping），保证零侵入。
2. **chunked 前向优先于大 kernel**：长上下文下分块（:116）比巨型融合 kernel 更稳，显存峰值可控。
3. **autotune 集中在 utils.calculate_settings（:88）**：块大小选择逻辑全仓复用，避免每个 kernel 各写一套启发式。
4. **版本防御写在模块级**（:448）：torch<2.4 的 dynamo 兼容在 import 时即决定包裹与否，运行时零开销。

## 新人提示
学 unsloth kernel 写法从 cross_entropy_loss.py 起步（三段式：forward/backward/patch）；调试用 tests/utils/test_attention_masks.py 与 qlora 回归；改任何算子后务必跑 patch_loss_functions 注入路径的端到端训练（tests/saving/language_models/ 有现成脚本）。锚点均 @4cb7229a。
