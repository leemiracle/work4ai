# unsloth 上手指南（ONBOARDING）

> 仓库：unslothai/unsloth @4cb7229a（Grpo compile settings update #3927）· 图谱 700 节点/1505 边/16 层/14 步导览
> 定位：LLM 高效微调库——"2-5X faster training, reinforcement learning & finetuning"，通过对 transformers/PEFT/TRL 做运行时打补丁 + 自研 Triton kernel 实现 4bit/8bit 量化微调、LoRA 加速与 RL 训练。

## 1. 一句话定位与心智模型

unsloth 不是一个"框架"，而是一套**手术式补丁系统**：用户照常写 transformers/PEFT/TRL 代码，`import unsloth` 这一行在导入期就把 HF 模型的注意力、RoPE、交叉熵、RMSNorm、SwiGLU 等热路径替换成 Triton 实现，再叠加 4bit/8bit 量化与梯度检查点改造。理解本仓的两把钥匙：

1. **双根基继承树**：语言线根在 `llama.py:2085 FastLlamaModel`，视觉/嵌入线根在 `vision.py:319 FastBaseModel`，两棵树在 `loader.py` 汇合暴露给用户。
2. **补丁即产品**：核心资产不是模型代码本身，而是"把 HF 慢代码换成快代码"的替换点集合——它们散布在 `kernels/`（算子）与 `models/_utils.py`（接线）里。

## 2. 仓库地图（16 层图谱速览）

| 区域 | 位置 | 要点 |
|---|---|---|
| 入口自举 | `unsloth/__init__.py`、`import_fixes.py`、`unsloth-cli.py` | 导入即执行五修复 + 依赖顺序检查 |
| 注册表 | `unsloth/registry/` | `registry.py:31 ModelInfo` + 六厂商文件 |
| 加载器 | `models/loader.py:121/695`、`mapper.py` | 两大入口 + 旧名映射 |
| 模型家族 | `models/llama.py`（3475 行）等 14 文件 | 九架构子类 + vision/sentence_transformer |
| Triton 算子 | `kernels/` 顶层 11 文件 | CE/RoPE/RMSNorm/SwiGLU/GEGLU/FP8/FlexAttention |
| MoE 引擎 | `kernels/moe/grouped_gemm/` | grouped GEMM 三入口 + autotuning |
| 数据分词 | `tokenizer_utils.py`、`dataprep/` | tokenizer 修复、raw_text 切块、合成数据 |
| 保存导出 | `save.py`（3100 行） | merge LoRA、GGUF、push_to_hub |
| 训练 RL | `trainer.py`、`models/rl.py` | UnslothTrainer + GRPO 循环替换 |
| 测试 | `tests/saving/` 四线 + `moe/tests` | 语言/视觉/TTS/non_peft + MoE 数值对齐 |

## 3. 核心架构：双根基继承树

**语言线**：`llama.py:2085 class FastLlamaModel` 是全仓最大类的根。图谱 28 条 inherits 边里，它直接派生 9 个子类——`mistral.py:FastMistralModel`、`gemma.py`/`gemma2.py`、`granite.py`、`cohere.py`、`falcon_h1.py`、`qwen2.py`、`qwen3.py`，以及 `loader.py:121 FastLanguageModel`（用户入口本身就是子类）。`qwen3_moe.py:176 FastQwen3MoeModel(FastQwen3Model)` 是孙辈，专门处理 MoE 专家层。`from_pretrained` 主实现在 `llama.py:2131`（子类共享），`loader.py:123/702` 只做分发。

**视觉/嵌入线**：`vision.py:319 FastBaseModel` 与语言线平行；`loader.py:695 FastModel(FastBaseModel)` 再派生 `FastVisionModel`（:1369）与 `FastTextModel`（:1373）；`sentence_transformer.py` 1853 行的 `FastSentenceTransformer(FastModel)` 让嵌入模型也能走 unsloth 加速。

**registry 平行体系**：`registry.py:6 QuantType` 枚举 + `:95 register_model`（重复注册直接抛错）+ MODEL_REGISTRY；`_deepseek.py:DeepseekV3ModelInfo/DeepseekR1ModelInfo` 等 12 个 ModelInfo 子类按厂商注册。注意约定（registry.py:29 注释）：org="unsloth" 且 QUANT_TYPE.NONE 的条目是 4bit 量化版的别名。

## 4. 关键机制深潜

**导入即手术**：`__init__.py:15` 先设 `UNSLOTH_IS_PRESENT=1`，然后检查 `trl/transformers/peft` 是否已在 sys.modules——先于 unsloth 导入会绕过优化（文件头注释明说可能导致 OOM 或变慢）；`import_fixes.py` 的五个修复（fix_message_factory_issue/check_fbgemm_gpu_version/torchvision_compatibility_check/fix_diffusers_warnings/fix_huggingface_hub）在一切模型代码前执行完再 `del` 掉自己。

**Triton 算子层**（提速的物理来源）：`cross_entropy_loss.py` 是样板——`:35 _cross_entropy_forward` 与 `:116 _chunked_cross_entropy_forward` 分块算前向，`:206 _cross_entropy_backward` 融合反向，`:423 fast_cross_entropy_loss` 是统一入口，`:458 patch_loss_functions(torch_compile=True)` 把它注入 HF 训练循环。其余算子同构：`rope_embedding.py`、`rms_layernorm.py`、`swiglu.py`、`geglu.py`、`fp8.py`、`flex_attention.py`（187 行）。`kernels/utils.py:88 calculate_settings`（自动挑 BLOCK_SIZE/num_warps）、`:230 QUANT_STATE`（取 4bit 权重的量化状态）是公用原语。

**MoE grouped_gemm 引擎**：独立子项目形态，`pyproject.toml` 显式 `exclude = ["kernels/moe*"]`（不随 wheel 发布）。`interface.py` 968 行：`:86 grouped_gemm_forward`、`:289 grouped_gemm_dX`、`:449 grouped_gemm_dW` 三个入口，`:620 GroupedGemm(torch.autograd.Function)` 统一 autograd；`kernels/forward.py`+`backward.py` 是 Triton 本体，`autotuning.py`+`tuning.py` 管配置搜索。`qwen3_moe.py` 的 MoE 层走这条引擎。

## 5. 数据流：一次微调的完整旅程

1. `import unsloth` → 五修复 + 依赖检查（L02 层）；
2. `FastLanguageModel.from_pretrained`（loader.py:123，默认 `load_in_4bit=True`、`use_gradient_checkpointing="unsloth"`）→ mapper.py 解析旧名/量化别名 → 下载加载；
3. `FastLlamaModel.from_pretrained`（llama.py:2131）→ 逐层替换 Triton 算子（:2112 替换 PeftModelForCausalLM.forward）→ `get_peft_model`（llama.py:2630）注入 LoRA，量化准备在 `_utils.py:1018 prepare_model_for_kbit_training`；
4. `load_correct_tokenizer`（tokenizer_utils.py:582）修复 tokenizer；`dataprep/raw_text.py:37 RawTextDataLoader` 的 `smart_chunk_text`（:110）切继续预训练语料；
5. `UnslothTrainer`（trainer.py:182）+ `_patch_trl_trainer`（:410）monkey-patch packing；RL 场景换 `models/rl.py` 的 GRPO 循环替换；
6. `unsloth_save_model`（save.py:235）→ `unsloth_save_pretrained_merged`（:1337）合并 LoRA / `save_to_gguf`（:1070）转 GGUF / `unsloth_push_to_hub_merged`（:1378）推 Hub。

## 6. 设计决策与权衡

- **打补丁而非 fork**：全部优化在运行时替换，用户代码零改动；代价是必须抢在 transformers 导入前（__init__.py 的顺序检查）且每次 HF 改版都要追（import_fixes 的版本分支可见一斑）。
- **unsloth_zoo 分包**：通用工具（Version/dtype/llama_cpp/saving_utils）外置到 unsloth_zoo 包，本仓只留模型与 kernel；save.py 顶部（:15-18）与文件中部（:2516-2520）两批 import 都指向它——中部那批是函数内延迟导入，全仓共 12 处（图谱已补齐）。
- **grouped_gemm 不随包发布**：MoE 引擎带独立 README/requirements 与自己的 tests/benchmark，形态是"仓内子项目"；上层模型按需调用。
- **reference 拷贝式组织**：grouped_gemm 自带 HF 层参考实现（reference/layers/），测试工具再拷贝一份——正确性对照方便，但制造了同名类三份并存的维护陷阱（见下节）。

## 7. 坑与勘误（源码实证）

1. **`llama4.py` 是纯注释死代码**：全文 16 行，除 license 头只剩被注释的 `patch_llama4` 导入（:15-16）——Llama4 支持未实现；而 `grouped_gemm/reference/layers/llama4_moe.py`（437 行）却有完整 MoE 层实现，属上游实验遗留错位。
2. **`Qwen3MoeFusedGroupedGEMMBlock` 三重同名拷贝**：`reference/layers/qwen3_moe.py:216`（正本）、`reference/moe_block.py:29`、`tests/moe_utils.py:360` 三处同名类都继承 `qwen3_moe.py:50 Qwen3MoeGroupedGEMMBlock`；改名极易漏改拷贝。
3. **同名文件双处存在**：`qwen3_moe.py`/`llama4_moe.py` 在 models/ 与 reference/layers/ 下语义不同，grep 锚点必须全路径。
4. **`llama.py:2085 FastLlamaModel` 是"类即命名空间"**：3475 行里 from_pretrained/get_peft_model 等全挂一个类上，读代码先跳方法分界。
5. **`save.py:2516` 文件中部 import**：`from unsloth_zoo.saving_utils import ...` 属延迟导入；本仓此类延迟导入 12 处，静态扫描易漏（图谱已补齐）。
6. **pyproject exclude 不对称**：`exclude` 含 `kernels/moe*`（MoE 引擎不随 wheel 发布），但 kernels/ 顶层算子正常发布。

## 8. 新人上手路径（配 14 步 tour）

1. 跑通 T01-T02（入口+registry）：读懂"导入即手术"与注册表约定；
2. 沿 T03-T05 走继承树：loader.py 分发 → llama.py:2085 基类 → 九子类差异（gemma2 的软 clamp、falcon_h1 的混合架构最值得看）；
3. T13 Triton 算子层拿 cross_entropy_loss.py 当样板（最短完整闭环：forward/backward/patch 三段式）；
4. T07-T09 进 MoE 线：模型层（qwen3_moe.py）→ 引擎（interface.py）→ 三重拷贝现场；
5. T11-T14 收尾：tokenizer 修复 → trainer 补丁 → save.py 导出链；
6. 动手改代码前先看 `tests/saving/`（回归网）与 `moe/tests/test_grouped_gemm.py`（数值对齐），任何 kernel 改动跑这两处。

> 锚点口径：以上行号均 @4cb7229a 源码核实；图谱文件 `.understand-anything/knowledge-graph.json`（700n/1505e，fingerprints 139 文件基线）。
