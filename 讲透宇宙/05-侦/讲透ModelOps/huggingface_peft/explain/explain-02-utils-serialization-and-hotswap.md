# explain-02 · utils 序列化与量化桥：状态字典、热交换、合并代数

> 覆盖图谱层 3（`src/peft/utils/` 14 文件）＋图谱层 4（`src/peft/optimizers/` 4 文件）。

## 1. 角色定位

这两层是全库的「地下管线」：所有 tuner 共用的序列化、设备/量化探测、模型合并代数、LoRA 专用的编译期热交换，以及三个专用优化器工厂。图谱层 3 的枢纽是 `src/peft/utils/save_and_load.py`（993 行）——每个方法的权重保存与加载最终都汇到它的 `get_peft_model_state_dict`／`set_peft_model_state_dict`；图谱层 4 则是三篇论文的优化器配套落地。图谱 imports 边显示 `utils` 被图谱层 5–13 的每个 tuner 层导入，是被依赖最广的代码层。

## 2. 内部结构

**序列化主干（save_and_load.py）。** 两大入口把 PEFT 键名与基座键名互转：`_peft_key_to_original_key` 不是字符串替换而是沿模块树实走（`src/peft/utils/save_and_load.py:860-865`），这样 `_get_adapter_state_dict_key_prefixes` 可以直接枚举 tuner 层的直接子模块/参数/缓冲（`src/peft/utils/save_and_load.py:832-835`），覆盖 DoRA `lora_magnitude_vector` 这类动态注册、不在静态 `adapter_layer_names` 清单里的参数。张量并行场景有 `_maybe_shard_state_dict_for_tp`（`src/peft/utils/save_and_load.py:430-546`）在加载侧对 pre-DTensor checkpoint 就地分片；transformers 新版权重命名迁移由 `load_peft_weights` 的 `key_mapping` 正则重映射承接（`src/peft/utils/save_and_load.py:781-803`）。收尾的 `set_base_model_state_dict` 返回 `_IncompatibleKeys` 而非裸列表（`src/peft/utils/save_and_load.py:956`，签名至 `src/peft/utils/save_and_load.py:993`）。

**量化桥（quantization_utils.py，374 行）。** 2026 年新抽象：`QuantizationBackend` 抽象基类（`src/peft/utils/quantization_utils.py:44`）加五个实现——ForwardOnly（`src/peft/utils/quantization_utils.py:99`）、Bnb8bit（`src/peft/utils/quantization_utils.py:123`）、Bnb4bit（`src/peft/utils/quantization_utils.py:149`）、Hqq（`src/peft/utils/quantization_utils.py:182`）、Torchao（`src/peft/utils/quantization_utils.py:206`）。它把「反量化基权重→叠加 delta→重量化回去」的循环抽象成一套接口，消灭了旧版「每种量化各写一个 PEFT 层子类」的爆炸模式。

**热交换（hotswap.py，723 行）。** 服务于 torch.compile 场景下不停图改秩：`CONFIG_KEYS_TO_CHECK` 目前只有 LoRA 一项四个键（`src/peft/utils/hotswap.py:38`：`use_rslora`/`lora_dropout`/`alpha_pattern`/`use_dora`）——热换前校验这些键一致才允许原地换。新秩大于旧秩（`new_is_larger`）时优先 `torch.utils.swap_tensors`（`src/peft/utils/hotswap.py:577-585`），失败抛 `RuntimeError` 后回退 `old_val.data = new_val.data`。配套的 `prepare_model_for_compiled_hotswap` 在 `target_rank is None` 时只把 scaling 预转成 Tensor、不垫零（`src/peft/utils/hotswap.py:398-402`）。

**设备与依赖探测（other.py 1846 行＋integrations.py 314 行）。** `infer_device` 里的 mlu 探测先置 False，再在 accelerate>=0.29.0 时用 `is_mlu_available()` 覆盖（`src/peft/utils/other.py:91-95`），分支返回 `"mlu"`（`src/peft/utils/other.py:149-150`）——寒武纪进入与 cuda/npu/musa 同级的设备枚举。`src/peft/utils/other.py` 顶部还从 constants 重导出 35 个 `TRANSFORMERS_MODELS_TO_*` 映射常量。`integrations.py` 收深速/FSDP/张量并行的胶水：`TpInfo`（`src/peft/utils/integrations.py:30`）、`check_deepspeed_zero3_enabled`（`src/peft/utils/integrations.py:52`）、`dequantize_module_weight`（`src/peft/utils/integrations.py:79`）与 `dequantize_bnb_weight`（`src/peft/utils/integrations.py:116`）、`init_empty_weights`（`src/peft/utils/integrations.py:221`）。

**枚举与错误（peft_types.py＋error.py＋warning.py）。** `PeftType` 45 个成员（`src/peft/utils/peft_types.py:19`）、`TaskType` 6 个成员（`src/peft/utils/peft_types.py:106`）撑起注册表键空间；异常体系两件 `PeftError`（`src/peft/utils/error.py:16`）与 `NoMatchingPeftModuleError(PeftError, ValueError)`（`src/peft/utils/error.py:20`）——后者同时继承 ValueError 是为了兼容「匹配不到目标模块就当 ValueError 处理」的历史调用方。

**合并代数（merge_utils.py，268 行）。** 十一个顶层函数组成模型合并工具箱：`reshape_weight_task_tensors`（`src/peft/utils/merge_utils.py:21`）、`magnitude_based_pruning`（`src/peft/utils/merge_utils.py:37`）、`random_pruning`（`src/peft/utils/merge_utils.py:56`）、`prune`（`src/peft/utils/merge_utils.py:75`）、`calculate_majority_sign_mask`（`src/peft/utils/merge_utils.py:103`）、`disjoint_merge`（`src/peft/utils/merge_utils.py:128`）、`task_arithmetic`（`src/peft/utils/merge_utils.py:144`）、`magnitude_prune`（`src/peft/utils/merge_utils.py:163`）、`ties`（`src/peft/utils/merge_utils.py:185`）、`dare_linear`／`dare_ties`（`src/peft/utils/merge_utils.py:217`／`src/peft/utils/merge_utils.py:239`）。

**其余四件。** `constants.py` 以 LoRA 40 键主表（`src/peft/utils/constants.py:67`）为模板，26 条 `.copy()` 赋值复刻出 25 个唯一方法映射（FROD 与 PVERA 再从 VERA 二次拷贝，合计 27 个方法映射）；C3A 出现两次定义（`src/peft/utils/constants.py:112` 与 `src/peft/utils/constants.py:150`），是常量表演进留下的重复。`incremental_pca.py` 的 `gen_batches`（`src/peft/utils/incremental_pca.py:317-338`）末片可能超过 `batch_size`——`end + min_batch_size > n` 时 `continue` 跳过，末片 `slice(start, n)` 反而变长。`src/peft/utils/loftq_utils.py:66-69` 明言 PEFT 0.20 起移除原生 nf4 支持、须新版 bitsandbytes；其 8bit 分支的 `.to(device)` 用的是原设备而非 `compute_device`（`src/peft/utils/loftq_utils.py:83-84`），反量化后才挪到计算设备。`transformers_weight_conversion.py` 的三个 `reverse_op` 全部 `raise NotImplementedError`（`src/peft/utils/transformers_weight_conversion.py:140-141`、`src/peft/utils/transformers_weight_conversion.py:167-168`、`src/peft/utils/transformers_weight_conversion.py:195-196`）——转换是单向门。

**图谱层 4（optimizers 四件）。** `src/peft/optimizers/__init__.py:15-17` 导出三个工厂（`__all__` 3 项在 `src/peft/optimizers/__init__.py:20`）：`create_loraplus_optimizer`（`src/peft/optimizers/loraplus.py:32`，ηB/ηA 学习率比＋groupA/groupB/groupB_no_decay/embedding 四参数组）、`create_lorafa_optimizer`（`src/peft/optimizers/lorafa.py:231`，LoRA-FA：冻结 `lora_A` 梯度、按层 scaling 投影）、`create_riemannian_optimizer`（`src/peft/optimizers/riemannian.py:110`，每步把 `lora_A`/`lora_B` 梯度乘 r×r 黎曼预条件矩阵，embedding 型 LoRA 参数不预条件）。

## 3. 外部连接

- 向上供血：`PeftModel.save_pretrained`（`src/peft/peft_model.py:252`）、`from_pretrained`（`src/peft/peft_model.py:432`）、`load_adapter`（`src/peft/peft_model.py:1439`）都落到 save_and_load 的两入口。
- `resolve_quantization_backend`（`src/peft/utils/quantization_utils.py:245`，经 `src/peft/utils/__init__.py:82` 再导出）已被 `boft`/`miss`/`oft`/`shira`/`vera` 五个新架构方法包的 `layer.py` 与 `model.py` 消费（`lora/bnb.py` 仍走旧式专用量化子类，不调用该选择器）。
- merge_utils 的 ties/dare 系列被 `src/peft/tuners/lora/model.py` 的 `add_weighted_adapter` 组合路径消费。
- `replace_lora_weights_loftq`（LoftQ 初始化）经 `src/peft/utils/__init__.py:18` 对外；hotswap 的公开面 `prepare_model_for_compiled_hotswap` 面向 torch.compile 用户。
- 版本闸门：`src/peft/utils/other.py:1214-1232` 兼容 transformers>=5.15 的 `per_layer_config`，是 prompt-learning 配置新形态的适配层。

## 4. 数据流

以「保存一个 LoRA 适配器」为例：`PeftModel.save_pretrained` → `get_peft_model_state_dict(model, state_dict=…)`（`src/peft/utils/save_and_load.py:148`）沿模块树收集 `lora_A/lora_B/lora_magnitude_vector` 等键（枚举而非静态清单，`src/peft/utils/save_and_load.py:832-835`）并剥离 `adapter_name` → safetensors 落盘。加载反向：`load_peft_weights` 先经 `key_mapping` 正则把新版 transformers 命名映射回 PEFT 期望（`src/peft/utils/save_and_load.py:781-803`），再进 `set_peft_model_state_dict`（`src/peft/utils/save_and_load.py:549`）——经 `_insert_adapter_name_into_state_dict`（`src/peft/utils/save_and_load.py:409`）插回适配器名、TP 场景就地分片（`src/peft/utils/save_and_load.py:430-546`），最终交 `model.load_state_dict(peft_model_state_dict, strict=False, ...)`（`src/peft/utils/save_and_load.py:643`、`src/peft/utils/save_and_load.py:649`）落载。热交换流：用户 `prepare_model_for_compiled_hotswap` 预备 → 训练循环中 `hotswap_adapter_from_state_dict` 换秩 → `_update_scaling` 原地更新标量或 Tensor 型 scaling（`src/peft/utils/hotswap.py:41` 起）。合并流：多个适配器的 `get_delta_weight` 列表进 `ties`/`dare_ties`，按 majority sign mask 与随机丢弃合成新张量。

## 5. 设计决策

- **枚举优于静态清单**：适配器参数一律运行期枚举（`src/peft/utils/save_and_load.py:832-835`），代价是每次 save/load 都要走一遍 `named_children/parameters/buffers`，换来对动态注册参数（DoRA 幅度向量、变体注入）零维护。
- **量化后端抽象的取舍**：五后端统一接口后，新增后端只需实现基类；但 `ForwardOnlyQuantizationBackend`（`src/peft/utils/quantization_utils.py:99`）暗示某些后端只支持前向——合并能力参差被显式建模而非隐藏。
- **单向转换**：`transformers_weight_conversion.py` 的三个 `reverse_op` 全部抛异常（`src/peft/utils/transformers_weight_conversion.py:140-141`／`src/peft/utils/transformers_weight_conversion.py:167-168`／`src/peft/utils/transformers_weight_conversion.py:195-196`），旧→新权重命名可迁移、回程不支持，避免维护双向语义。
- **热交换保守化**：只对四个配置键做校验（`src/peft/utils/hotswap.py:38`）而非全配置对比——键越多可换场景越少，工程上选择「宁缺毋滥」。
- **典型源码缺陷**：`incremental_pca.py` 末批超限与 docstring「末批可少于 batch_size」表述不对称（`src/peft/utils/incremental_pca.py:317-338`）；`loftq_utils.py` 8bit 分支设备语义分裂（`src/peft/utils/loftq_utils.py:83-84`）；constants 的 C3A 重复定义（`src/peft/utils/constants.py:112`／`src/peft/utils/constants.py:150`）。

## 6. 新人提示

调试权重保存问题时先记住：键名归属由模块树走查决定，别拿字符串前缀猜。改量化相关代码先读 `QuantizationBackend` 五实现再动手，别从某个 bnb 子类入手。`src/peft/utils/other.py` 是 1846 行大杂烩，找 `ModulesToSaveWrapper`／`AuxiliaryTrainingWrapper`／`shift_tokens` 等训练期包装都在这里。三个优化器工厂均面向已注入 LoRA 的 `PeftModel`：直接传裸模型时，`create_riemannian_optimizer` 因找不到 `lora_A/lora_B` 对会直接抛 `ValueError`（`src/peft/optimizers/riemannian.py:149-153`），`create_lorafa_optimizer` 退化为普通 AdamW，`create_loraplus_optimizer` 则仅按可训练参数分入 `groupA`/非 LoRA 组。看 `gen_batches`（`src/peft/utils/incremental_pca.py:317-338`）的批切分时注意 `min_batch_size` 与 `batch_size` 的交互：跳过条件算的是「凑不出最小批」，不是「凑不满标准批」。合并实验入口选 `merge_utils` 的函数级 API，比走 `add_weighted_adapter` 的组合语义更透明。
