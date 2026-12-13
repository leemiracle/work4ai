# explain-04 · LoRA 核心：层矩阵、模型编排与变体工厂

> 覆盖图谱层 6 非量化部分（`src/peft/tuners/lora/` 16 文件；量化后端 9 文件见 explain-05）。

## 1. 角色定位

这是全仓的方法心脏。`layer.py`（2,852 行）实现 LoRA 的数学本体——`W' = W + BA` 在 Linear/Embedding/Conv/MultiheadAttention/MoE 参数化五类基座上的落地；`model.py`（1,374 行）是编排者，`_create_new_module` 按 13 级分发链决定每层用什么类；`config.py`（1,353 行）的 `LoraConfig`（`src/peft/tuners/lora/config.py:514`，36 个字段）是全库最大的方法配置。外围 13 个文件围绕「初始化与变体」展开：七种数据驱动初始化（pissa/gauss/eva/corda/astra/loraga/monteclora）与变体工厂（`variants.py` 15 个子类）说明这个子包早已超出原始 LoRA 论文，长成了一个低秩适配方法族。

## 2. 内部结构

**层基座（layer.py）。** `LoraLayer` 是所有层的父类；`loftq_init` 的签名带 `config: LoraConfig` 参数（`src/peft/tuners/lora/layer.py:655`），但 `Embedding.update_layer`（`src/peft/tuners/lora/layer.py:1332`）、`_ConvNd.update_layer`（`src/peft/tuners/lora/layer.py:1724`）、`ParamWrapper.update_layer`（`src/peft/tuners/lora/layer.py:2566`）三处调用都漏传 `config`——一旦 `loftq_config` 非空就 TypeError，这是三处真实 bug。`MultiheadAttention`（`src/peft/tuners/lora/layer.py:1980-2351`）面对 packed qkv 的办法是前置五连拒绝（`src/peft/tuners/lora/layer.py:2006-2020`：`_qkv_same_embed_dim=False`／DoRA／VeLoRA／KaSA／aLoRA 一律 ValueError），可行路径走 forward 前 merge 后 unmerge 的变通。`ParamWrapper`（`src/peft/tuners/lora/layer.py:2418-2807`）为 MoE 3D 权重做参数化代理：`_activate_lora` 在单适配器多专家非低精度时走 `_LoraFactorsProxy`（`torch.baddbmm` 折叠省内存），但 `_remove_parametrizations`（`src/peft/tuners/lora/layer.py:2711`）只检查 `_LoraParameterProxy` 未列 `_LoraFactorsProxy`——卸载路径的类型判断不全。变体分发在 `update_layer` 里先拒后立：`src/peft/tuners/lora/layer.py:2515` 把所有变体参数拒掉，`src/peft/tuners/lora/layer.py:2581` 的 `variant.init(self, config=config)` 又缺 `adapter_name`（好在不可达）。

**模型编排（model.py）。** `_create_new_module` 的 13 分发器是有序链（`src/peft/tuners/lora/model.py:499-564`：custom→bnb8→bnb4→eetq→aqlm→awq→gptq→hqq→inc→torchao→megatron→te→default），顺序即优先级。`add_weighted_adapter` 支持 11 种组合，非 SVD 路径允许负权重——实现上取绝对值开方、符号只加在 A 侧防抵消（`src/peft/tuners/lora/model.py:1034-1038`）。两处历史残留值得记：`_replace_module` 的设备分派条件 `("ranknum" in name)`（`src/peft/tuners/lora/model.py:484`）沿袭自某旧方法（HiRA 同款），LoRA 本无 ranknum 参数；`_check_merge_allowed` 用 `self.peft_config.get("layer_replication")`（`src/peft/tuners/lora/model.py:692`）——`peft_config` 是 `{adapter_name: LoraConfig}` 字典，get 永远拿不到字符串键。DTensor 张量并行要求 transformers>=5.17.0（`src/peft/tuners/lora/model.py:114-115`）。

**配置（config.py）。** 12 个 dataclass＝11 个子配置加主类 `LoraConfig`。`init_lora_weights` 的 Literal 有 10 个字符串值（`src/peft/tuners/lora/config.py:747-760`，含模板形 `pissa_niter_[number of iters]`）；8 个字段携带 `lora_variants` 元数据（其中 `init_lora_weights` 的元数据是 `["mica"]`，`src/peft/tuners/lora/config.py:786-788`）。`__post_init__` 118 行（`src/peft/tuners/lora/config.py:1088-1206`）：`ensure_weight_tying=True` 时清空 `modules_to_tie`（`src/peft/tuners/lora/config.py:1100-1102`）；8 个嵌套子配置经 `_get_lora_subconfig` 从 dict 还原（`src/peft/tuners/lora/config.py:1107-1114`，注释引 issue #3583）；`to_dict` 把 `runtime_config` 整体 pop 掉不落盘（`src/peft/tuners/lora/config.py:1080-1086`）——运行期状态与可序列化配置严格分离。

**变体工厂（variants.py，1594 行）。** 15 个 `LoraVariant` 子类：Arrow、DoRA 四型、QALoRA、aLoRA、VeLoRA、BD-LoRA、Monteclora、MiCA 两型、KaSA。`DoraLinearVariant.init`（`src/peft/tuners/lora/variants.py:140-142`）与 `DoraEmbeddingVariant`（`src/peft/tuners/lora/variants.py:261`）里「首层注册 `lora_magnitude_vector`」是历史冗余——该名已在 `LoraLayer` 类属性里。KaSA 一次性破坏性 SVD 截断基座权重（支持 meta 设备推迟到首 forward）；MiCA（arXiv 2604.01694）冻结最小奇异向量侧 `lora_B` 只训 `lora_A`。

**初始化与转换六件＋外围六件。** `conversion.py`（LoRA↔基座转换）：`_find_cutoff_index` 按能量累积 `cumsum(S**2)` 找截断秩（`src/peft/tuners/lora/conversion.py:37-45`），Conv1D 基座返回转置对（`src/peft/tuners/lora/conversion.py:139-141`）。CorDA 与 Astra 是镜像结构：前者协方差取 input 侧（`src/peft/tuners/lora/corda.py:175`）、白化 SVD 加阻尼循环（`src/peft/tuners/lora/corda.py:274-289`，`inv_error<0.05` 否则 damp 翻倍）、`V=(Vh@cov_inv).T`（`src/peft/tuners/lora/corda.py:293`）；后者协方差取 output 侧（`src/peft/tuners/lora/astra.py:171`）、用 `torch.linalg.eigh`（`src/peft/tuners/lora/astra.py:257`）、只保留 V 尾部 rank 列（`src/peft/tuners/lora/astra.py:297` 附近，`crop_astra_eigens` 入口在 `src/peft/tuners/lora/astra.py:281`）。EVA（734 行）靠 SVDHook／HashHook（`src/peft/tuners/lora/eva.py:106`／`src/peft/tuners/lora/eva.py:173`）在校准数据上抓各层输入做谱分析，Embedding/MHA/Conv 明确不支持（`src/peft/tuners/lora/eva.py:38`）。LoRA-GA（`src/peft/tuners/lora/loraga.py:47` `preprocess_loraga`）用 `train_step` 回调跑梯度估计（`src/peft/tuners/lora/loraga.py:118` `estimate_gradients`）。Monteclora（238 行）是贝叶斯采样初始化：调 PyTorch 私有 API `_bartlett_sampling`（`src/peft/tuners/lora/monteclora.py:64-65`，先 fp32 算再 cast），multivariate 路径有 `nan_to_num`（`src/peft/tuners/lora/monteclora.py:149`）而 dirichlet 路径靠 `LinAlgError` 时 `+1e-4*I` 抖动重试（`src/peft/tuners/lora/monteclora.py:168-171`）；`get_variational_loss` 在 eval 下返回零（`src/peft/tuners/lora/monteclora.py:209`）但 `forward`（`src/peft/tuners/lora/monteclora.py:211-238`）无 `self.training` 分支——eval 每步仍采样写 buffer。DoRA 缓存三短路在 `src/peft/tuners/lora/dora.py:44-46`；Conv 版 forward 现算 base_result 时先减 bias（`src/peft/tuners/lora/dora.py:247-262`）。VeLoRA（112 行）用自定义 autograd（`src/peft/tuners/lora/velora.py:60` `VeloraFunction`）做激活分组压缩（`src/peft/tuners/lora/velora.py:35`）。Arrow（476 行）支持「任务适配器＋梯度知识结构适配器」双前缀（`src/peft/tuners/lora/arrow.py:26`／`src/peft/tuners/lora/arrow.py:27`），加载前有兼容检查与 linear-only 断言（`src/peft/tuners/lora/arrow.py:283`／`src/peft/tuners/lora/arrow.py:326`）。Intruders（165 行）做适配器降维缓解灾难性遗忘（`src/peft/tuners/lora/intruders.py:20`，`top_k=10`/`threshold_epsilon=0.5`/`mitigation_lambda=0.75` 三默认参）。`tp_layer.py` 承载 Megatron 张量并行层（见第 4 节）。懒导入收口在 `src/peft/tuners/lora/__init__.py:73` 的 `__getattr__`（bnb/eetq 按可用性延迟，`src/peft/tuners/lora/__init__.py:89` raise AttributeError）。

## 3. 外部连接

- `LoraModel` 继承 `BaseTuner`（`src/peft/tuners/tuners_utils.py:258`），`Linear` 等层继承 `BaseTunerLayer`（`src/peft/tuners/tuners_utils.py:1850`）；多适配器合并走 `src/peft/utils/merge_utils.py` 的 ties/dare。
- 量化分发器（explain-05 的九文件）全部被 `_create_new_module`（`src/peft/tuners/lora/model.py:499-564`）按序调用。
- `LoraConfig` 的 40 键目标模块默认表在 `src/peft/utils/constants.py:67`；DoRA 幅度向量的序列化靠 `src/peft/utils/save_and_load.py:832-835` 的动态枚举。
- helpers 侧 `DoraCaching`（`src/peft/helpers.py:345`）与 `MontecloraTrainerMixin`（`src/peft/helpers.py:262`）分别服务 dora.py 与 monteclora.py。

## 4. 数据流

注入：`LoraModel.inject_adapter` → 每个命中模块进 `_create_new_module`（`src/peft/tuners/lora/model.py:499-564`）→ 按基座类型与后端可用性选类 → `update_layer` 建 `lora_A/lora_B/scaling` 三账本（per-adapter dict）→ 可选初始化钩子（pissa 在 config 内、eva/corda/astra/loraga 是预处理函数、monteclora 是训练期采样器）。前向：`x @ A.T @ B.T * scaling + base(x)`；DoRA 变体追加幅度向量归一化；VeLoRA 变体先压缩激活再过低秩分支。合并：各层 `get_delta_weight` 算 `BA`（MHA 版的 dtype 语义见 `src/peft/tuners/lora/layer.py:2264-2266`，TP 版在 `src/peft/tuners/lora/tp_layer.py:305-307`），经 `set_base_weight` 写回。组合：`add_weighted_adapter` 对多个适配器的 A/B 分别加权（负权重规则见 `src/peft/tuners/lora/model.py:1034-1038`），SVD 模式走 `svd_clamp_mode` 接 merge_utils。

## 5. 设计决策

- **变体外置**：15 个变体从层实现剥离成 `variants.py` 的初始化/前向插件，`update_layer` 只在入口拒非法组合——层类数量不随变体爆炸，代价是组合矩阵的正确性靠 `resolve_lora_variant` 维护。
- **配置即版本化的兼容层**：`__post_init__` 里嵌套 dict 还原（`src/peft/tuners/lora/config.py:1107-1114`）让旧 checkpoint 的子配置以 dict 形式存活；`runtime_config` 永不落盘（`src/peft/tuners/lora/config.py:1080-1086`）保证加载幂等。
- **私有 API 换精度**：Monteclora 直接调 `_bartlett_sampling`（`src/peft/tuners/lora/monteclora.py:64-65`）并在 fp32 完成采样——上游没给公开接口就借内部实现，注释写明理由。
- **已知源码缺陷清单**（除上述外）：三处 `loftq_init` 缺参（`src/peft/tuners/lora/layer.py:1332`／`src/peft/tuners/lora/layer.py:1724`／`src/peft/tuners/lora/layer.py:2566`）；`_remove_parametrizations` 类型清单不全（`src/peft/tuners/lora/layer.py:2711`）；DoRA 变体的冗余首层注册（`src/peft/tuners/lora/variants.py:140-142`／`src/peft/tuners/lora/variants.py:261`）；monteclora eval 仍采样（`src/peft/tuners/lora/monteclora.py:211-238`）。
- **镜像双实现的成本**：CorDA／Astra 两文件结构镜像（input vs output 侧协方差），diff 核心差异仅三处——好处是对照阅读快，坏处是改一处忘另一处的风险常驻。

## 6. 新人提示

读码顺序建议：`config.py` 的 `LoraConfig` 字段表 → `layer.py` 的 `Linear.update_layer`（最简路径）→ `model.py` 的 `_create_new_module` 分发链 → 回头看 `variants.py` 任一变体如何改写前向。调试注入失败先看 `inspect_matched_modules`（`src/peft/tuners/tuners_utils.py:2421`）；用 `loftq_config` 前记住三处 TypeError 雷区（`src/peft/tuners/lora/layer.py:1332` 等）——除 Linear 外的基座类型配 LoftQ 必炸，须改用 `src/peft/utils/loftq_utils.py` 的 `replace_lora_weights_loftq` 全局路径。做 MoE 模型（Mixtral 类）重点读 `ParamWrapper`（`src/peft/tuners/lora/layer.py:2418`），注意它的参数化卸载分支没覆盖 factors 代理。合并多个适配器时先确认各 `adapter_name` 存在且 `rank_pattern` 一致，负权重组合的语义看 `src/peft/tuners/lora/model.py:1034-1038` 再用。挑初始化方法的速查：要谱信息选 EVA/CorDA/Astra（三者的协方差口径不同），要梯度信息选 LoRA-GA，要不确定性量化选 Monteclora（记得 eval 的采样行为）。
