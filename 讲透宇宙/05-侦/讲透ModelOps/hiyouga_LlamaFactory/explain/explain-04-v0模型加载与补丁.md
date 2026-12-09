# explain-04 · v0 模型加载与补丁（图谱层 4：20 文件）

> 覆盖 20 个文件级节点：`src/llamafactory/model/` 四文件（loader/patcher/adapter/__init__）＋ `model_utils/` 十六文件。这一层回答：**一个 HuggingFace checkpoint 如何被改造成本仓可训练/可推理的模型对象**。

## 1. 角色定位

模型层是 v0 管线的「装配车间」。transformers 给了 `AutoModel.from_pretrained` 这条标准产线，本层的职责是在标准产线的每个工位上加装改造：加载前改 config（RoPE/注意力/量化/KV 缓存）、加载时选 AutoClass（图-文/音频-文/纯文本三分）、加载后打运行时补丁（NPU 前向、unsloth、value head），最后由 adapter 按微调方式（full/freeze/LoRA/OFT）完成参数级初始化。它被 `train/tuner.py` 的各 workflow、`chat/chat_model.py`、`api/chat.py` 共同消费——一次装配、处处使用。

## 2. 内部结构

**主装配线三文件**：

- `src/llamafactory/model/loader.py`（255 行）：`load_tokenizer`（`src/llamafactory/model/loader.py:72`，TokenizerModule TypedDict `:51`＝tokenizer＋processor 二元组）与 `load_config`（`:126`）先行；`load_model`（`:138`）是主流程——`patch_config`（`:148`）→ `apply_liger_kernel`（`:149`，非 pt/sft 阶段要求 logits）→ unsloth 捷径（`:152-156`，有 adapter 或可训练时）→ 常规路径按 config 类型选 AutoClass（`:166-173`：`AutoModelForImageTextToText` 图文 / `AutoModelForSeq2SeqLM` 音文 / `AutoModelForTextToWaveform`（qwen omni）`/ AutoModelForCausalLM` 兜底）→ `train_from_scratch` 走 `from_config`（`:175-176`）→ qwen omni 系取 `model.thinker`（`:179-180`）→ `patch_model`＋`register_autoclass`＋`init_adapter`（`:185-188`）→ PPO 场景加 value head（`:190-202`，`AutoModelForCausalLMWithValueHead.from_pretrained` ＋ `load_valuehead_params` 从 checkpoint 恢复）。
- `src/llamafactory/model/patcher.py`（544 行）：**patch 家族五函数**——`patch_tokenizer`（`src/llamafactory/model/patcher.py:323`，pad token 修正）、`patch_processor`（`:347`，processor 参数如 trust_remote_code）、`patch_config`（`:365`，把 model_args 翻译进 config：调 configure_attn/rope/kv_cache/quantization/moe 等）、`patch_model`（`:440`，运行时 forward 补丁＋`prepare_model_for_training`）、`patch_valuehead_model`（`:508`，vhead 的 tie_weights）。设备专属补丁：`patch_qwen3_5_forward_npu`（`:88`）与 GPU 版（`:138`）、`patch_qwen3_omni_moe_thinker_text_sparse_moe_block`（`:53`）＋配套 `_check_fla_dependencies`（`:64`）、`patch_youtu_vl_model`（`:303`）。
- `src/llamafactory/model/adapter.py`（362 行）：`init_adapter`（`src/llamafactory/model/adapter.py:317`）按 `finetuning_type` 四分支——full（`_setup_full_tuning` `:38`）/freeze（`_setup_freeze_tuning` `:57`）/lora+oft（`_setup_lora_tuning` `:147`）/未知即 NotImplementedError（`:360`）。两条硬校验：量化模型只许 lora/oft（`:331-332`）、量化上禁 PiSSA 初始化（`:334-335`）；可训练参数 fp32 上抛的三条件判定在 `:337-349`（pure_bf16/BAdam 保留半精度、ZeRO3 已是 fp32、其余上抛）。kt 推理工件加载 `_load_kt_inference_adapter_artifacts`（`:141`）。

**model_utils/ 十六文件——configure_* 配置族**：

- `model_utils/attention.py`（142 行）：`configure_attn_implementation`（`src/llamafactory/model/model_utils/attention.py:32`）按 flash_attention2/sdpa/eager/FA3 选型并记录 fallback 链，`print_attn_implementation`（`:129`）打印结果。
- `model_utils/rope.py`（84 行）：`configure_rope`（`src/llamafactory/model/model_utils/rope.py:35`）处理 `rope_scaling`（linear/dynamic/yarn/longrope）与 `model_max_length` 联动。
- `model_utils/kv_cache.py`（44 行）：`configure_kv_cache`（`src/llamafactory/model/model_utils/kv_cache.py:29`）按训练/推理与 `hv_cache`（kv 头分离缓存）设置 `config.cache_implementation`。
- `model_utils/quantization.py`（227 行）：`configure_quantization`（`src/llamafactory/model/model_utils/quantization.py:86`）统筹 bitsandbytes/autogptq/autoawq/hqq/eetq，含 ktransformers 专家外量化的非专家缓存判定（`_uses_kt_non_expert_cache` `:43`）与量化校准数据集（`_get_quantization_dataset` `:47`）。
- `model_utils/moe.py`（275 行）：`configure_moe`（`src/llamafactory/model/model_utils/moe.py:164`）＋ZeRO3 leaf 注册（`add_z3_leaf_module` `:43`）＋`Qwen3OmniMoeThinkerTextSparseMoeBlock` 替身类（`:215`）。
- `model_utils/liger_kernel.py`（119 行）：`apply_liger_kernel`（`src/llamafactory/model/model_utils/liger_kernel.py:31`）挂 Liger 融合核（risky 选项开关）。
- `model_utils/longlora.py`（370 行）：三套 llama 注意力前向（`llama_attention_forward` `:56`/FA2 `:141`/SDPA `:249`）＋`configure_longlora`（`:359`）支撑 shift short attention。

**model_utils/ 其余——运行时与结构工具**：

- `model_utils/checkpointing.py`（204 行）：`prepare_model_for_training`（`src/llamafactory/model/model_utils/checkpointing.py:163`）统一梯度检查点开启（`_gradient_checkpointing_enable` `:126`，kwargs 由 `_get_gradient_checkpointing_kwargs` `:43` 决定）＋fp32 前向后置钩子（`_fp32_forward_post_hook` `:157`）；unsloth 与自定义 checkpointing func 两通道（`:63`/`:100`）。
- `model_utils/embedding.py`（361 行）：`resize_embedding_layer`（`src/llamafactory/model/model_utils/embedding.py:262`）扩词表，新 token 初始化四策略（mean noisy `:105`／description-based `:132`，总装 `_initialize_embeddings` `:220`）。
- `model_utils/visual.py`（472 行）：视觉塔治理——`CompositeModel`（`src/llamafactory/model/model_utils/visual.py:40`）＋注册器 `_register_composite_model`（`:68`）、Yi-VL projector 双实现（`:94`/`:128`，vLLM 版）、`configure_visual_model`（`:162`，视觉塔 dtype 冻结）、`get_forbidden_modules`（`:173`，LoRA 排除清单）、`autocast_projector_dtype`（`:139`）、`patch_target_modules`（`:196`）。
- `model_utils/valuehead.py`（72 行）：`prepare_valuehead_model`（`src/llamafactory/model/model_utils/valuehead.py:61`）＋`load_valuehead_params`（`:33`）服务 PPO/RM。
- `model_utils/unsloth.py`（109 行）：四个 unsloth 桥接函数（`src/llamafactory/model/model_utils/unsloth.py:30/51/68/82`）。
- `model_utils/mod.py`（42 行）：`load_mod_pretrained_model`（`src/llamafactory/model/model_utils/mod.py:26`）与 `convert_pretrained_model_to_mod`（`:32`）支撑 Mixture-of-Depths。
- `model_utils/misc.py`（86 行）：`find_all_linear_modules`（`src/llamafactory/model/model_utils/misc.py:28`，LoRA 目标自动探测、freeze_vision_tower 排除视觉塔）、`find_expanded_modules`（`:55`，num_layer_trainable 展开）、`register_autoclass`（`:80`）。
- `model_utils/packing.py`（102 行）：`get_seqlens_in_batch`（`src/llamafactory/model/model_utils/packing.py:50`）与 `get_unpad_data`（`:76`）——从 attention_mask 恢复变长序列结构，供 FA2 varlen 路径。
- `model_utils/__init__.py` 0 字节。

## 3. 外部连接

- **上游**：`train/tuner.py` 各 workflow 首步都是 `load_tokenizer`＋`load_model`；`chat/chat_model.py` 推理侧同路（`is_trainable=False`）。
- **下游**：装配完的模型交给 `train/` 六阶段（PPO 再取 value head）或 chat 三引擎；export 线（`src/llamafactory/train/tuner.py:180`）走 `init_adapter` 的合并路径。
- **横向**：configure_* 家族全由 `patch_config`（`src/llamafactory/model/patcher.py:365`）串起来——model_args 的每个「模型侧开关」（flash_attention2/rope_scaling/quantization_bit/enable_thinking...）在此翻译进 config；`hparams/model_args.py` 是字段声明处、本层是消费处。`constants.py` 的 `METHODS`（explain-02）与 `src/llamafactory/model/model_utils/adapter.py:351-355` 的四分支一一对应。
- 版本探测依赖 `extras/packages.py`（`is_torch_version_greater_than` 等）——src/llamafactory/model/loader.py:205 的 Conv3D 告警就是一个现场消费例。

## 4. 数据流

以 `qwen3_lora_sft.yaml` 为例：`load_model`（`src/llamafactory/model/loader.py:138`）→ `_get_init_kwargs`（`:56`，trust_remote_code/cache_dir）→ `load_config`（`:126`）→ `patch_config`（`src/llamafactory/model/patcher.py:365`）依次调 `configure_attn_implementation`（FA2）→ `configure_rope`（如声明）→ `configure_kv_cache`（推理态）→ `apply_liger_kernel`（`:149`，sft 不要求 logits）→ `AutoModelForCausalLM.from_pretrained`（`src/llamafactory/model/loader.py:178`）→ `patch_model`（`src/llamafactory/model/patcher.py:440`，NPU/GPU 前向补丁按设备命中）→ `prepare_model_for_training`（`src/llamafactory/model/model_utils/checkpointing.py:163`，梯度检查点＋`output_hidden_states` 清理）→ `init_adapter`（`src/llamafactory/model/model_utils/adapter.py:317`）量化校验（`:330-335`）→ fp32 判定（`:337-349`）→ `_setup_lora_tuning`（`:147`，目标模块来自 `find_all_linear_modules`）→ 模型就绪。整条链上 config 是唯一 mutable 载体——所有 configure_* 都是改它。

## 5. 设计决策

- **「加载前后」双补丁点**：加载前改 config（静态属性，from_pretrained 就会生效）vs 加载后打 forward 补丁（运行时行为）——`patch_config`（`src/llamafactory/model/patcher.py:365`）与 `patch_model`（`:440`）的分界就在这里，混用会失效。
- **AutoClass 四选一而非手工映射**（`src/llamafactory/model/loader.py:166-173`）：靠 `_model_mapping` 动态判型，新模型只要 transformers 注册了就能被吃到，本仓零改动——与 `constants.py` 的 SUPPORTED_MODELS 注册表（模型名→路径改写）互补，两层各管一事。
- **configure_* 一事一文件**：attention/rope/kv_cache/quantization/moe/longlora 各自独立，`patch_config` 是唯一编排点——加一种 config 级改造＝加一个文件＋一行编排。
- **量化模型只许 LoRA/OFT** 是硬约束不是文档约定（`src/llamafactory/model/model_utils/adapter.py:331-332` 直接 ValueError）——QLoRA 之外的组合在装配期就被拦下。
- **NPU/GPU 前向补丁分家**（`src/llamafactory/model/patcher.py:88/138`）：qwen3.5 在 NPU 上需要替换前向实现，两套补丁互不污染——国产芯片适配不靠 fork 而靠运行时打丁。
- 勘误钉版：任务书提示「valuehead 在 loader 加载」——准确说是 `src/llamafactory/model/loader.py:190-202`（AutoModelForCausalLMWithValueHead 包装）＋`valuehead.py`（参数恢复），两处合起来才是完整的 vhead 线。

## 6. 新人提示

- 调「模型行为不对」先打 `print_attn_implementation`（`src/llamafactory/model/model_utils/attention.py:129`）的输出——九成是注意力实现被静默 fallback（FA2 不可用退 SDPA）而你不知道。
- LoRA 没挂在预期层：查 `find_all_linear_modules`（`src/llamafactory/model/model_utils/misc.py:28`）的排除表（vision tower/language model 仅训最后 N 层的 `find_expanded_modules` `:55`），再看 `get_forbidden_modules`（`src/llamafactory/model/model_utils/visual.py:173`）。
- 新词表训练崩：`resize_embedding_layer`（`src/llamafactory/model/model_utils/embedding.py:262`）的初始化策略默认是 noisy mean（`:105`），description-based（`:132`）需要额外文本。
- 读 `src/llamafactory/model/patcher.py` 别顺着读：先看 `patch_config`（`:365`）与 `patch_model`（`:440`）两个编排函数的调用列表，再按需跳到单个 `configure_*`；文件头部那些 `patch_qwen3_5_forward_*`（`:88`/`:138`）是设备特例，与主流程无关。
- `model_utils/__init__.py` 是 0 字节——`from .model_utils import ...` 走的是包内模块直引，别在这找 re-export 表。
