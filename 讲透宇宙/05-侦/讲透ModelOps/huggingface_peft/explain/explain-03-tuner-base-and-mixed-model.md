# explain-03 · tuner 基座：BaseTuner／BaseTunerLayer 与混合适配器运行时

> 覆盖图谱层 5（`src/peft/tuners/` 顶层 6 文件：`__init__.py`、`tuners_utils.py`、`_buffer_dict.py`、`lycoris_utils.py`、`mixed/__init__.py`、`mixed/model.py`）。

## 1. 角色定位

这一层定义「所有 PEFT 方法共同遵守的契约」。`BaseTuner`（`src/peft/tuners/tuners_utils.py:258`）是 38 个层包装方法 Model 类（含经 `LoraModel`/`LycorisTuner` 间接继承者）以及 `MixedModel` 的共同父类，负责目标模块匹配、适配器注入循环、合并/卸载生命周期；其余 6 个提示学习编码器继承 `BasePromptEncoder`（`src/peft/tuners/tuners_utils.py:1654`），另有 `AdaptionPromptModel` 直接继承 `nn.Module`（合计 45 个算法子包）。`BaseTunerLayer`（`src/peft/tuners/tuners_utils.py:1850`）是所有适配器层的抽象基类，规定 `merge`／`unmerge`／`get_base_weight` 等层接口。`src/peft/tuners/__init__.py:15-78` 用 46 条导入把 45 对 Config/Model（或 Encoder）加上 `MixedModel` 汇聚成方法总目录（`__all__` 109 项，`src/peft/tuners/__init__.py:81`）。`mixed/model.py` 提供「同一模型上按层混用多种方法」的运行时。可以说：读懂这一层，新增一种 PEFT 方法需要实现什么就清楚了。

## 2. 内部结构

**BaseTuner 侧（模型级契约）。** `src/peft/tuners/tuners_utils.py` 共 2,800 行，模块级工具先行：`onload_layer`（`src/peft/tuners/tuners_utils.py:78`）处理 accelerate 离线权重回载、`_check_lora_target_modules_mamba`（`src/peft/tuners/tuners_utils.py:145`）为 Mamba 架构自动补 `in_proj`、`_get_in_out_features`（`src/peft/tuners/tuners_utils.py:167`）从任意层抽特征维。`BaseTuner.__init__` 里有一处死代码：`if peft_config != PeftType.XLORA or peft_config[adapter_name] != PeftType.XLORA:`（`src/peft/tuners/tuners_utils.py:343`）——把配置对象与枚举成员比较恒为真，短路后恒执行 `inject_adapter`，XLORA 跳过分支从未生效。注入循环内嵌目标模块清单最小化优化（`src/peft/tuners/tuners_utils.py:918-934`）：当清单足够大时用后缀匹配反推最小集合，但 IA3 被显式排除——它的 `target_modules` 与 `feedforward_modules` 必须保持子集耦合，同步改造「不划算」（源码注释引 #2429）。合并入口 `merge_adapter` 的参数序与层接口相反（`adapter_names, safe_merge` vs 层的 `safe_merge, adapter_names`），`src/peft/tuners/tuners_utils.py:1336-1341` 用五行注释钉死这是历史兼容、不改。

**BaseTunerLayer 侧（层级契约）。** 基础设施三件套 `get_base_layer`（`src/peft/tuners/tuners_utils.py:1880`）、`get_base_weight`（`src/peft/tuners/tuners_utils.py:1892`）、`set_base_weight`（`src/peft/tuners/tuners_utils.py:1901`）统一「剥壳取基权重」的路径；`weight`／`bias` 属性（`src/peft/tuners/tuners_utils.py:1949`／`src/peft/tuners/tuners_utils.py:1965`）让 tuner 层对外伪装成普通层；抽象方法 `merge`（`src/peft/tuners/tuners_utils.py:1969`）与 `unmerge`（`src/peft/tuners/tuners_utils.py:1972`）加 `merged` 属性（`src/peft/tuners/tuners_utils.py:1976`）构成合并状态机。

**目标模块匹配子系统。** `check_target_module_exists`（`src/peft/tuners/tuners_utils.py:2343`）是每个方法注入的守门人：支持全名匹配、正则、`layers_to_transform`／`layers_pattern`；层号提取用惰性正则 `.*?\.[^.]*\.(?P<idx>\d+)\.`（`src/peft/tuners/tuners_utils.py:2395-2397`）防止贪婪 `.*` 错抓 MoE 专家下标。排除模块用 `_ExcludedModule` 哨兵类（`src/peft/tuners/tuners_utils.py:2334`，`__bool__` 返回 False）区分「被显式排除」与「未命中」。配套调试入口 `inspect_matched_modules`（`src/peft/tuners/tuners_utils.py:2421`）与 `target_modules="all-linear"` 的展开器（`src/peft/tuners/tuners_utils.py:2436`）。

**适配器生命周期工具。** `set_adapter`（`src/peft/tuners/tuners_utils.py:2621`）、`delete_adapter`（`src/peft/tuners/tuners_utils.py:2672`，前置检查在 `src/peft/tuners/tuners_utils.py:2657`）、`cast_adapter_dtype`（`src/peft/tuners/tuners_utils.py:2711`，对 DTensor 参数必须经容器重赋值而非 `.data=`，`src/peft/tuners/tuners_utils.py:2746-2752`）、`set_requires_grad`（`src/peft/tuners/tuners_utils.py:2772`）；结构操作有 `clone_module`（`src/peft/tuners/tuners_utils.py:2527`，支持权重共享）、`replicate_layers`（`src/peft/tuners/tuners_utils.py:2546`，层复制）与 `find_parameter_name_by_module`（`src/peft/tuners/tuners_utils.py:2598`）。序列化助手 `_get_tuner_state_dict_key_prefixes`（`src/peft/tuners/tuners_utils.py:1723`）＋过滤两件（`src/peft/tuners/tuners_utils.py:1793`／`src/peft/tuners/tuners_utils.py:1827`）。prompt-learning 共用基类 `BasePromptEncoder`（`src/peft/tuners/tuners_utils.py:1654`）。

**三件外围。** `_buffer_dict.py`（159 行）整个文件移植自 BoTorch（Meta，MIT），文件头 `src/peft/tuners/_buffer_dict.py:8` 留着 TODO「等 pytorch#37385 合并就删」——`BufferDict` 补的是 nn.ParameterDict 不收 buffer 的框架缺口。`lycoris_utils.py`（261 行）为仓内 LyCORIS 系（loha/lokr）提供共用三件 `LycorisConfig`（`src/peft/tuners/lycoris_utils.py:35`）、`LycorisLayer`（`src/peft/tuners/lycoris_utils.py:60`，`other_param_names` 六项在 `src/peft/tuners/lycoris_utils.py:66`）、`LycorisTuner`（`src/peft/tuners/lycoris_utils.py:194`）。`mixed/model.py`（319 行）：`COMPATIBLE_TUNER_TYPES` 白名单六种（`src/peft/tuners/mixed/model.py:41`：LORA/LOHA/LOKR/ADALORA/OFT/SHIRA），`PREFIXES` 列五项（`src/peft/tuners/mixed/model.py:42-48`：lora/lokr/loha/oft/shira）——因 `AdaLoraModel` 继承 `LoraModel` 且显式沿用 `prefix = "lora_"`（`src/peft/tuners/adalora/model.py:36`、`src/peft/tuners/adalora/model.py:74`），五项已完整覆盖六种兼容方法；`MixedModel(BaseTuner)` 在 `src/peft/tuners/mixed/model.py:62`，传入白名单外配置时直接 TypeError（`src/peft/tuners/mixed/model.py:90`）。

## 3. 外部连接

- 继承面：38 个层包装方法 Model 继承 `BaseTuner`（6 个提示学习编码器继承 `BasePromptEncoder`，`AdaptionPromptModel` 继承 `nn.Module`），各层包装类继承 `BaseTunerLayer`；`check_target_module_exists` 同时服务 `inject_adapter` 循环与用户侧预检。
- `PeftModel`（`src/peft/peft_model.py:134`）持有 tuner 实例并代理其 `merge_adapter`／`delete_adapter` 等方法；`PeftMixedModel`（`src/peft/mixed_model.py:67`）则直接组合 `MixedModel`。
- `_buffer_dict.BufferDict` 被全仓 20 个文件导入（覆盖 `lora`/`vera`/`pvera`/`randlora`/`frod`/`deft`/`delora`/`osf`/`psoft`/`supertuning`/`tinylora`/`trainable_tokens`/`unilora`/`adamss` 等冻结张量缓存场景）；`LycorisLayer` 与 `LycorisTuner` 被 loha/lokr 两家继承。
- 序列化：`_get_tuner_state_dict_key_prefixes` 与 `src/peft/utils/save_and_load.py:832-835` 的枚举策略互为补充（一个按层静态清单、一个按树动态枚举）。

## 4. 数据流

注入主循环（`BaseTuner.inject_adapter`）：遍历 `model.named_modules()` → `check_target_module_exists`（`src/peft/tuners/tuners_utils.py:2343`）过滤 → 对每个命中键调方法自己的 `_create_new_module`（LoRA 版在 `src/peft/tuners/lora/model.py:499-564`）→ `set_requires_grad` 冻结基座。推理合并：用户调 `merge_adapter` → `check_adapters_to_merge`（`src/peft/tuners/tuners_utils.py:2499`）收集可合并适配器 → 各层 `merge(safe_merge, adapter_names)`（`src/peft/tuners/tuners_utils.py:1969`）把 delta 写进 `set_base_weight`（`src/peft/tuners/tuners_utils.py:1901`）的目标。MixedModel 流程不同：`_create_and_replace`（`src/peft/tuners/mixed/model.py:95`）按配置类型路由到对应 tuner 创建新层，`_replace_module`（`src/peft/tuners/mixed/model.py:116`）按 `PREFIXES` 把新注入适配器子模块搬到对应权重设备（`src/peft/tuners/mixed/model.py:143-156`），`_mark_only_adapters_as_trainable`（`src/peft/tuners/mixed/model.py:158-161`）只冻结不含 `PREFIXES` 的基座参数，卸载时再按 `not any(prefix in key for prefix in PREFIXES)`（`src/peft/tuners/mixed/model.py:250`）递归合并，从而支持同一模型上分层混配多种方法。

## 5. 设计决策

- **两级契约（Model 级＋层级）**：`BaseTuner` 管模块树与多适配器账本，`BaseTunerLayer` 管单层张量操作。方法作者只需填两层各自的抽象点，注入/序列化/合并编排全部复用。
- **参数序的历史债显式化**：不悄悄改签名破坏调用方，而是用注释钉住（`src/peft/tuners/tuners_utils.py:1336-1341`）——上游对向后兼容的优先级高于接口整洁。
- **哨兵优于布尔**：`_ExcludedModule`（`src/peft/tuners/tuners_utils.py:2334`）让「排除」和「未命中」在 if 判断里自然分岔，避免到处传 flags。
- **典型源码缺陷**：XLORA 死分支（`src/peft/tuners/tuners_utils.py:343`，配置对象与枚举比较恒真，短路后永远进入 `inject_adapter`）。
- **移植代码的宿命**：`_buffer_dict.py` 顶着上游 TODO（`src/peft/tuners/_buffer_dict.py:8`）活了多年，pytorch#37385 未合并一天，这段 BoTorch 移植就得维护一天。

## 6. 新人提示

新增一种适配器方法的最小清单：写 Config（继承 `PeftConfig`，`src/peft/config.py:355`）、写 Layer（继承 `BaseTunerLayer`，实现 `update_layer`/`get_delta_weight`/`merge`）、写 Model（继承 `BaseTuner`，实现 `_create_new_module` 与 `inject_adapter` 所需钩子）、在 `src/peft/tuners/__init__.py:15-78` 加导入、在 `PeftType`（`src/peft/utils/peft_types.py:19`）注册枚举。调试「为什么没注入到我的层」时，先跑 `inspect_matched_modules`（`src/peft/tuners/tuners_utils.py:2421`）看匹配结果，再查 `layers_to_transform` 的层号正则是否抓错（MoE 模型尤其注意 `src/peft/tuners/tuners_utils.py:2395-2397` 的惰性匹配）。想混用多种方法直接看 `MixedModel`（`src/peft/tuners/mixed/model.py:62`）的 `_create_and_replace`／`_replace_module` 序列；注意 `src/peft/mixed_model.py:395` 的 `save_pretrained` 会抛 NotImplementedError——混合模型不支持整体保存，各适配器要分别存。读 `tuners_utils.py` 时按「模块级工具 → BaseTuner → 状态字典助手 → BaseTunerLayer → 匹配器 → 生命周期」六段切读，2,800 行不会迷路。
