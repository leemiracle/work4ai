# explain-05 · LoRA 量化后端：九种量化格式上的适配器

> 覆盖图谱层 6 量化部分（`src/peft/tuners/lora/` 九个后端文件：bnb／eetq／aqlm／awq／gptq／hqq／inc／torchao／te）。

## 1. 角色定位

QLoRA 类方法的核心问题：基座权重是量化的，适配器权重是 fp16/fp32 的，前向、合并、反量化如何协作。这一层给出九种答案——每种量化格式一个文件，各自实现「检测基座类型→包一层 LoRA→处理 merge/unmerge 的反量化循环」。九个 `dispatch_*` 函数被 `_create_new_module`（`src/peft/tuners/lora/model.py:499-564`）按固定顺序调用。与新架构方法的 `QuantizationBackend` 抽象（`src/peft/utils/quantization_utils.py:44`，被 boft/miss/oft/shira/vera 五包消费）不同，LoRA 这边保留「每格式一个子类」的旧模式——历史包袱与成熟度的分界线正在于此。

## 2. 内部结构

**bnb（bitsandbytes，591 行，两代主力）。** `Linear8bitLt`（`src/peft/tuners/lora/bnb.py:35`）与 `Linear4bit`（`src/peft/tuners/lora/bnb.py:313`）两套类各自实现四路 forward（`disable_adapters` 直通→`adapter_names` 混批→`merged`→常规）；两套 `__init__`／`resolve_lora_variant`／`_mixed_batch_forward` 名字归一后逐行相同（diff 实证仅注解级差异）。合并路径的 safe 检查有两处不一致：权重用 `torch.isfinite(w_data).all()`（`src/peft/tuners/lora/bnb.py:117`），bias 却是裸 `torch.isfinite(bias_data)`（`src/peft/tuners/lora/bnb.py:128`，4bit 版同款在 `src/peft/tuners/lora/bnb.py:406`）——`safe_merge=True` 且 `lora_bias=True` 且 bias 多元素时直接 RuntimeError（布尔歧义）。另一处：`Linear4bit.unmerge` 的 kwargs 改写比 `merge` 少一步「过滤下划线属性」（`src/peft/tuners/lora/bnb.py:440-443` 对照 `src/peft/tuners/lora/bnb.py:396-401`），torch.compile 注入的 `_` 前缀属性会残留在 `Params4bit` 入参里。

**eetq／aqlm／awq（三家小众后端）。** EETQ（123 行）在导入期做双类名兼容（`src/peft/tuners/lora/eetq.py:26-32`：新版 transformers 把 EetqLinear 挪到自家 integrations），类定义在 `src/peft/tuners/lora/eetq.py:36`，`quant_linear_module` 别名带注释「为向后兼容保留」（`src/peft/tuners/lora/eetq.py:55-56`），DoRA/VeLoRA 双拒（`src/peft/tuners/lora/eetq.py:46-47`），分发器在 `src/peft/tuners/lora/eetq.py:103`。AQLM（105 行）：`AqlmLoraLinear`（`src/peft/tuners/lora/aqlm.py:30`）同样双拒 DoRA/VeLoRA（`src/peft/tuners/lora/aqlm.py:39-40`），`dispatch_aqlm` 在 `src/peft/tuners/lora/aqlm.py:88`。AWQ（104 行）：`AwqLoraLinear`（`src/peft/tuners/lora/awq.py:26`）相对 AQLM 版三处差异——多 `quant_linear_module` 别名（`src/peft/tuners/lora/awq.py:46`）、基座前向走别名（`src/peft/tuners/lora/awq.py:57`）、前向输出叠加用非原地加 `result = result + output`（`src/peft/tuners/lora/awq.py:79`，AWQ 不支持权重合并）；判型不走 autoawq 的 `WQLinear` 而是 gptqmodel 侧的 `is_gptqmodel_awq_layer`（`src/peft/tuners/lora/awq.py:100`）——autoawq 生态已被 gptqmodel 吸收的现实在代码里留了指纹。

**gptq（133 行，唯一支持 QA-LoRA）。** `GPTQLoraLinear`（`src/peft/tuners/lora/gptq.py:26`）的 `__init__` 拒绝 `use_dora=True`（`src/peft/tuners/lora/gptq.py:39-40`），但 `resolve_lora_variant`（`src/peft/tuners/lora/gptq.py:61-66`）又允许 `use_dora` 分派 `DoraLinearVariant()`——新建层的路径上两段检查互相矛盾，DoRA 分支实际不可达。分发器 `dispatch_gptq` 在 `src/peft/tuners/lora/gptq.py:113`。GPTQ 是九后端中唯一支持 QA-LoRA 的（低秩量化感知适配）。

**hqq（246 行，重建式合并）。** `HqqLoraLinear`（`src/peft/tuners/lora/hqq.py:33`）拒绝 `lora_bias`（`src/peft/tuners/lora/hqq.py:43-44`）；其 merge/unmerge 不做就地反量化循环，而是全量重建 `HQQLinear` 替换 `self.base_layer`——最重但最不容易错的合并策略。分发器在 `src/peft/tuners/lora/hqq.py:235`。

**inc／torchao／te。** INC（Intel Neural Compressor，80 行）最薄：`IncLoraLinear` 直接继承 LoRA 的 `Linear`（`src/peft/tuners/lora/inc.py:32`，不从 `LoraLayer` 直起），分发器 `src/peft/tuners/lora/inc.py:64`。torchao（168 行）：`TorchaoLoraLinear(Linear)`（`src/peft/tuners/lora/torchao.py:29`）的 merge 有一个上游 bug——`torch.isfinite(weight).all()` 校验（`src/peft/tuners/lora/torchao.py:86-89`）写在 `weight += self.get_delta_weight(active_adapter)`（`src/peft/tuners/lora/torchao.py:91`）之前，只检反量化后的基权重，加完 delta 后不再检；分发器在 `src/peft/tuners/lora/torchao.py:144`。TE（TransformerEngine，134 行）：`TeLinear`（`src/peft/tuners/lora/te.py:31`）支持 `te.pytorch.Linear`／`LayerNormLinear`／`LayerNormMLP` 三类基座（FP8 训练栈），docstring 明言 merge/unmerge 尚不支持；分发器 `dispatch_transformer_engine` 在 `src/peft/tuners/lora/te.py:116`。

## 3. 外部连接

- 唯一调度入口：九个 `dispatch_*` 都在 `_create_new_module` 的 13 级有序链里（`src/peft/tuners/lora/model.py:499-564`：bnb8→bnb4→eetq→aqlm→awq→gptq→hqq→inc→torchao→…→te），custom 永远最先、default 兜底。
- 可用性探测在 `src/peft/import_utils.py`：`is_gptqmodel_available` 对 optimum 缺失「乐观」返回 True（`src/peft/import_utils.py:77-83`），`is_torchao_available` 同款异常「悲观」返回 False（`src/peft/import_utils.py:153-159`）——两家后端的缺库行为不同，排障时先看这里。
- 懒导入：bnb/eetq 的类经 `src/peft/tuners/lora/__init__.py:73` 的 `__getattr__` 延迟加载，环境没装对应库时 import peft 不炸。
- 与新抽象的关系：boft/miss/oft/shira/vera 五个新架构方法包已改走 `QuantizationBackend`（`src/peft/utils/quantization_utils.py:44`），LoRA 系仍用专用子类——两套体系并存，迁移未完成。

## 4. 数据流

以前向为例（bnb 4bit 常规路）：输入 x → 基座 `Linear4bit` 量化前向（bnb kernel 反量化计算）→ LoRA 分支 `lora_B(lora_A(x)) * scaling` → 相加。混批路径（同 batch 内不同行用不同适配器）：`_mixed_batch_forward` 按 `adapter_names` 掩码拆分聚合。合并（bnb）：`dequantize_bnb_weight`（`src/peft/utils/integrations.py:116`）反量化 → 加 delta（isfinite 检查的位置差异见上文）→ 重新包 `Int8Params`（`src/peft/tuners/lora/bnb.py:122-125`）。HQQ 走重建：旧 `base_layer` 整个换成新 `HQQLinear`。TE 则完全不做合并，推理期保持分支态。

## 5. 设计决策

- **每格式一个子类 vs 统一后端抽象**：LoRA 系九文件证明了旧模式的维护成本（同构代码成对出现、safe 检查不一致、DoRA 拒绝清单各写各的），也解释了新方法为什么改走 `QuantizationBackend`——但 LoRA 用户面太大，重写风险高于收益，于是两代并存。
- **兼容别名显式化**：eetq/awq 的 `quant_linear_module` 注释、eetq 的双类名兼容块（`src/peft/tuners/lora/eetq.py:26-32`）都是上游 API 漂移的缓冲层。
- **能力边界前置拒绝**：DoRA/VeLoRA/lora_bias 的 ValueError 全部写在 `__init__` 最前（如 `src/peft/tuners/lora/aqlm.py:39-40`），失败发生在注入期而非首个 forward——快速失败。
- **已知源码缺陷清单**：bnb bias 的布尔歧义（`src/peft/tuners/lora/bnb.py:128`／`src/peft/tuners/lora/bnb.py:406`）；bnb4bit unmerge 属性残留（`src/peft/tuners/lora/bnb.py:440-443`）；torchao merge 后不校验（`src/peft/tuners/lora/torchao.py:86-91`）；gptq 的 DoRA 分支矛盾（`src/peft/tuners/lora/gptq.py:39-40` vs `src/peft/tuners/lora/gptq.py:61-66`）。
- **继承深度的取舍**：inc/torchao 继承 `Linear`（`src/peft/tuners/lora/inc.py:32`／`src/peft/tuners/lora/torchao.py:29`）复用全部前向逻辑只改合并；bnb/eetq/aqlm/awq/gptq/hqq 从 `LoraLayer` 直起——前两家赌「量化透明」，后六家必须自管张量生命周期。

## 6. 新人提示

排障顺序建议：LoRA 后端先看 `_create_new_module` 的 `dispatch_*` 链确认层到底建成了什么类（新架构方法 boft/miss/oft/shira/vera 才走 `resolve_quantization_backend`），再查 `src/peft/import_utils.py` 的探测布尔（两家后端缺库行为相反）。做合并相关 bug 时对照三个口径：bnb 就地循环（注意 bias 检查 bug 何时触发）、hqq 重建、te 不合并——同一份「merge」语义在每个后端是不同代码路径。用 `safe_merge=True` 时记住它只护权重不护 bias（bnb 两处 bug 的实际影响面）。改 `Linear4bit` 逻辑时务必同步检查 `Linear8bitLt`（两套 `_mixed_batch_forward` 逐行相同，改一半就是分叉的开始）。QA-LoRA 只能配 GPTQ；DoRA 在 aqlm/awq/eetq/gptq 四家被拒，hqq 拒 lora_bias——组合合法性矩阵没有集中文档，只能读各 `__init__` 的拒绝块。TE 后端用于 FP8 训练（NVIDIA Hopper+），别指望推理合并。
