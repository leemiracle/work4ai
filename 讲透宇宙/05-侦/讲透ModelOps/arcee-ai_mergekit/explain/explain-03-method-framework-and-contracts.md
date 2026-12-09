# explain-03 · 方法框架与数值契约（图谱层「合并方法框架与 API」＋「数值契约与预处理」）

覆盖文件：`mergekit/merge_methods/__init__.py`（67 行）、`base.py`（666 行）、`easy_define.py`（153 行）、`registry.py`（134 行）、`task_adapter.py`（166 行）、`api.py`（167 行）；`batching.py`（193 行）、`buffers.py`（25 行）、`dtype.py`（32 行）、`preprocessing.py`（47 行）。

## 1 角色定位

merge_methods 子包的骨架比任何一个具体内核都重要：base.py 定义「什么是合并方法」的全部词汇（TensorGroup 输入模型、ParameterSpec 参数规格、InputContract 结构契约、MergeMethod 抽象类三层继承）；easy_define.py 的 `merge_method` 让一个带类型注解的函数**自动**成为方法对象；registry.py 在导入期把 12 个单例＋8 个 GeneralizedTaskArithmeticMerge 实例注册成 20 个方法值；task_adapter.py 与 api.py 是两座桥——前者把方法接进任务图（mergekit-yaml 主链路），后者提供内存态直调（README.md:103-106 的 `merge_tensors`/`merge_state_dicts`）。

数值契约四小文件是内核周围的胶水：dtype.py 做执行期 dtype 归约，batching.py 把同构 TensorGroup 打包成批内核输入，buffers.py 处理非浮点 buffer，preprocessing.py 提供带 UNSAFE 警告的词表截断。

PageRank 印证了这层的中心地位：base.py 0.1706、batching.py 0.0755、dtype.py 0.0755 是全图谱前三（common.py 0.0703、io/__init__.py 0.0637 随后）。

## 2 内部结构

**base.py 的词汇表**（按依赖序）：
- 参数侧：`ParameterScope :19-24` 三值（SHARED 共享标量 / INPUT 按输入 / NON_BASE 按非基座输入）；`BatchParameter :27-33`（批内核张量系数的注解标记）；`PerInputValues :38-56`（保序不可变 per-input 映射，`values_for :55-56` 按 entry 序取值）；`PerGroupValues :59-66`（按组索引的显式值，绑定期按 group_index 展开）；`PerInput`/`PerNonBase` TypeAlias `:70-71`；`ParameterSpec :77-95`（name/value_type/scope/default/`required :90-92`/`validate :94-95`——内部 `TypeAdapter` 惰性建在 `__post_init__ :87-88`）。
- 契约侧：`BasePolicy :98-102` 四值（OPTIONAL/REQUIRED/FORBIDDEN/IGNORED）；`OptionalTensorPolicy :105-111` 四值（optional 权重缺失时的图适配策略：ERROR / PASSTHROUGH_SINGLETON / PASSTHROUGH_BASE_SINGLETON / BASE_OR_SKIP）；`InputContract :114-191`（base 策略＋min/max_inputs＋min/max_non_base，构造期自检 `:124-136`，`validate_ids :138-171` 查重、查 base 在场、查数量界）；`TensorMetadata :194-207`（name＋vocabulary_axis，轴必须非负整数 `:199-203`）。
- 输入侧：`TensorEntry :210-224`（id＋tensor＋is_base，id 必须可哈希 `:216-222`）；`TensorGroup :227-307`（「贡献同一个输出张量的输入集」，entries 去重 `:236-237`、至多一个 base `:238-239`；`from_tensors :241-264` 借用式构造；`base :266-268`/`non_base :270-272`/`tensors :274-276` 三个属性；`validate_tensors :278-307` 查词表轴界内 `:283-289`、形状一致 `:290-303`（不匹配时若带词汇轴则提示 tokenizer 配置 `:293-299`）、设备一致 `:304-307`）；`BatchOptions :310-323`（max_bytes 默认 64MiB＋max_groups 默认 256）；`TensorBatch :326-353`（形状 `[output, *weight_shape]` 的批输入，形状/dtype/设备必须全同 `:344-351`）。
- 规格侧：`MergeMethodSpec :356-382`（name/parameters/contract/pretty_name/reference_url/optional_tensor_policy/uses_accelerator 默认 True；构造期查参数重名 `:368-370`、NON_BASE 参数要求 base 感知契约 `:371-374`；`shared_parameters :376-378`/`input_parameters :380-382` 按 scope 切分）。
- 执行侧三层继承：`MergeMethod(ABC) :385-564`——`validate_inputs :391-398` 转发契约；`__call__ :400-427` 是公共入口（校验＋绑参＋`_execute_resolved`）；`_execute_resolved :429-460` 检查 dtype 必须是浮点 `:446-450`、按组算提升 dtype `:455-458`（延迟导入 `promoted_dtype :444`）；`_bind_parameters :462-485` 先全组预检（**任何一个坏组在任何内核执行前失败** `:467-474`）、查未知参数名 `:476-480`、逐组绑定；`_bind_group_parameters :503-535`（NON_BASE 无非基座输入时空 dict `:514-515`、PerGroupValues 按 group_index 展开 `:523-529`）；`_bind_per_input :537-564`（Mapping 按键取 `:546-550`、Sequence 按序取 `:551-557`、标量广播 `:558-560`）。`BatchedMergeMethod :567-612`（`supports_batching=True :570`；`merge_batch :578-587` 在 `autocast(enabled=False) :580` 里调实现并检查输出形状 `:582-586`；`_execute :589-612` 走 `prepare_batches` 分批→`pack`→`merge_batch`→`unbind(0) :609` 按索引回填）；`GroupMergeMethod :615-655`（`merge_group :618-619` 抽象；`_execute :621-655` 逐组 `align_dtype :634` 后在关掉的 autocast 里执行 `:636-638`）；`FunctionalGroupMergeMethod :658-666`（`merge_group :665-666` 直接转发函数）。

**easy_define.py 的签名推导**：`_parameter_spec :29-94` 把函数参数注解翻译成 ParameterSpec——`Annotated` 元数据里找 `BatchParameter`（批内核张量系数，要求 `value_type is torch.Tensor` 且标量类型限 bool/int/float `:55-64`）或 `ParameterScope`（组内核 per-input，要求 `PerInputValues` 泛型 `:71-77`），普通注解原样保留（可带 pydantic 约束 `:84-85`）；裸 `torch.Tensor` 或裸 `PerInputValues` 都是明确报错 `:80-83`。`_method_from_function :97-136`：首参注解 TensorBatch → BatchedMergeMethod、TensorGroup → FunctionalGroupMergeMethod（`:110-114`），返回类型必须 torch.Tensor `:120-121`，其余参数逐个翻译成 spec。`merge_method :139-153` 是门面装饰器（直接调用或带 spec_options 的装饰器工厂，**只构造不注册**——docstring `:147` 明说注册要显式做）。

**registry.py 的导入期注册**：`:6-22` 导入 12 个单例（arcee_fusion_merge_method `:6`、karcher `:12`、linear_merge `:13`、model_stock `:14`、multislerp `:15`、nearswap_merge `:16`、nuslerp `:17`、passthrough `:18`、`ram_merge, ramplus_tl_merge :19`、sce_merge `:20`、slerp_merge_method `:21`＋SparsificationMethod `:22`）；`_METHODS :24` 模块级 dict；`register :27-31` 重名抛 ValueError；`get :34-38` 查无抛 RuntimeError；`registered_methods :41-43`。`:46-133` 一个大 for 循环：先 12 个单例，再 8 个 `GeneralizedTaskArithmeticMerge(...)` 实例——task_arithmetic `:65`、ties `:74`、dare_ties `:83`、dare_linear `:92`、breadcrumbs `:101`、breadcrumbs_ties `:110`、della `:119`、della_linear `:128`（每个带 consensus/sparsification/normalize/rescale 四元组与 arXiv 链接）；`:133` `register(method)`；`:134` `del method` 清循环变量防泄漏。

**task_adapter.py**：`TensorDictWrapper :31-48`（raw-PyTorch 命令的图适配，ModelReference 以 JSON 串做参数名 `:37-42`）。`MergeTensorInput :51-53` 四union（GatherTensors/PermutedVocabulary/TruncatedVocabulary/TensorDictWrapper）。`ExecuteMergeMethodTask :56-166` 是核心：`validate_configured_inputs :69-76`（model_validator after，**延迟导入** `from mergekit import merge_methods :71`——pydantic 校验发生在任务构造期）；`arguments :78-79`（唯一依赖是 tensor 输入任务）；`uses_accelerator :84-87`（同样延迟导入，转发 spec.uses_accelerator）；`execute :89-155` 六步——按 model_order 建 TensorEntry（None 张量剔除 `:94-98`）、建 TensorGroup `:99-102`、optional 缺输入时按 OptionalTensorPolicy 分流（singleton passthrough `:106-113`、BASE_OR_SKIP 不足最少输入时跳过或警告 `:114-124`）、`validate_inputs :128-132`（注释 `:125-127` 点明「缺 base 的 optional 权重」≠「无基座算法」这个语义区分）、非浮点 buffer 走 `copy_non_floating_buffer :133-135`、`validate_tensors :136`、为已加载输入绑定 PerInputValues `:139-148`、调 `method._execute_resolved :149-155`。`_passthrough :157-166`（非浮点直返 `:159-160`，浮点走 passthrough 方法带 dtype）。

**api.py**：`merge_tensors :23-50`（单组直调：字符串方法名延迟导入解析 `:42-45`，`TensorGroup.from_tensors :46` 后调方法）；`merge_state_dicts :53-155`（多模型 state_dict：Mapping 或 Sequence 都收 `:83-86`、ID 去重 `:91-92`、strict 模式查键集一致 `:97-103`、非 strict 只取交集 `:107-110`、逐名分流 buffer/merge `:116-123`、PerGroupValues 按保留索引重排 `:126-133`、建组批量调 `:137-152`、结果按原名序重组 `:153-155`）；`_as_state_dict :158-167`（nn.Module 用 `state_dict(keep_vars=True) :160` 保留 autograd 连接）。

**数值契约四件**：`dtype.py` 的 `promoted_dtype :14-18`（组内 `torch.promote_types` 链式提升）、`align_dtype :21-32`（全组转 dtype 后 `dataclasses.replace` 重建组）。`buffers.py` 的 `copy_non_floating_buffer :11-25`（全浮点返回 None 走正常合并；有非浮点时要求逐位相等 `:18-24`，不等抛 ValueError——buffer 没有合并语义，只有一致才拷贝）。`preprocessing.py` 的 `truncate_vocabulary :13-47`（vocabulary_axis 为 None 或空组直返 `:22-23`；经 `vocabulary_views` 取各输入的最小行数 `:24-26`，已一致直返 `:27-28`；否则 `narrow(axis, 0, rows) :44` 借用视图截断＋UNSAFE 警告 `:31-40`）。`batching.py` 的 `_coefficient_dtype :23-32`（bool→torch.bool、int→int64、float→float64 仅当输入 float64 否则 float32）；`PreparedBatch.pack :56-94`（逐位 zip 输入张量：单输入借用+unsqueeze `:60-62`、同 dtype 直接 stack `:63-64`、异 dtype `empty+copy_` 一步到位 `:65-73`；batch_tensor 参数聚成张量系数 `:80-93`）；`prepare_batches :97-193`（每组建 `_PreparedGroup`：base 感知方法重排成 base-first 规范序 `:116-118`、算 packed_bytes `:126`、int64 系数查界 `:138-145`、非张量参数查可哈希进桶键 `:148-154`；singleton 短路 `:166-167`；桶键 = `(shape, dtype, device, 输入数, base_index, execution_options)` `:168-175`；桶内按 max_bytes/max_groups 贪心切块 `:178-192`）。

## 3 外部连接

- **__init__.py 的再导出面**：`:4` api 两函数、`:5-24` base 18 个名字（注意任务书说 20，实际数得 18）、`:25` merge_method 装饰器、`:26-34` 六个内核直接导入＋registry 三函数，`__all__ :36-67` 共 30 个名字。外部一律 `from mergekit.merge_methods import X`，几乎无人深层导入本包子模块。
- **上游消费**：plan.py:8 `from mergekit import merge_methods`（触发注册）＋ `:61` get；task_adapter 被 plan.py:33 导入；api 被 README.md:109 示范。
- **延迟导入环**：task_adapter.py:71/85/92 与 api.py:43/79 四处函数体内 `from mergekit import merge_methods`——因为 registry→各内核→base，而 task_adapter 本身被 merge_methods/__init__ 链条上的 plan.py 导入，模块顶层 import 会成环。
- **内核依赖**：task_adapter.py:26 导入 passthrough_merge_method 做 singleton 分流；generalized_task_arithmetic 消费 sparsify.py 的 SparsificationMethod（registry.py:22）与 ConsensusMethod（registry.py:9）。
- **tokenizer 层接口**：task_adapter 的输入 union 收 PermutedVocabulary/TruncatedVocabulary（`:27-28` 导入），词表对齐后张量才进方法。
- **vocabulary 层**：preprocessing.py:10 依赖 `mergekit/vocabulary.py` 的 `vocabulary_views`（见 explain-05）。
- **测试面**：tests/ 未入图，但 test_merge_method_interface.py / test_merge_method_regressions.py 的存在（.understandignore 清单）说明这层契约有回归护栏。

## 4 数据流

方法侧的两条执行通道汇于同一组内核：

**图通道**（mergekit-yaml）：plan.py 在规划期构造 `ExecuteMergeMethodTask`（构造即触发 `validate_configured_inputs :69-76` 的契约校验）→ 执行期 `execute` 收到 `{ModelReference: Tensor}` 字典 → 组装 TensorGroup（optional 剔除＋policy 分流）→ buffer 检查 → `_execute_resolved`。**注意图通道不做逻辑绑参**（`_execute_resolved` docstring :440-442 明说 adapters 自己解析配置、不得重复绑定）——参数在规划期已由 parameter_resolver 解析成 ImmutableMap 存进任务字段。

**内存通道**（api.py）：`merge_tensors`/`merge_state_dicts` → `__call__ :400-427` → `_bind_parameters :462-485`（全组预检＋未知参数名拒绝＋逐组绑定）→ `_execute_resolved`。

两条通道在 `_execute_resolved` 之后合流，按方法类型二分：BatchedMergeMethod → `prepare_batches` 分桶切块 → 每块 `pack` 成 `[output, *shape]` 张量＋系数张量 → `merge_batch`（autocast 关闭）→ `unbind` 回填；GroupMergeMethod → 逐组 `align_dtype` → `merge_group`（autocast 关闭）→ 形状检查＋out_dtype 转换。dtype 流：组内 promote（未显式给 dtype 时）→ 打包/对齐时转换 → 输出 out_dtype。

数值保证链：`validate_tensors`（形状/设备/词表轴）→ `_coefficient_dtype`（系数精度与输入精度联动，float64 输入才有 float64 系数）→ autocast 全关（内核精度完全自管，README.md:158-160 的「Methods control their intermediate precision independently of PyTorch autocast」落在这两处 `enabled=False`）。

## 5 设计决策

- **为什么注册发生在导入期**：`mergekit/merge_methods/__init__.py` 的 import 链末端是 registry.py，模块体执行到 `:46-133` 的 for 循环即完成全部注册——之后任何 `merge_methods.get(name)` 零开销。代价是**导入即全量加载 12 个内核模块**（连带 scipy/torch 依赖）；换来的是 `merge_method:` YAML 字段到方法对象的映射永远就绪、无需插件发现机制。task_adapter/api 的延迟导入（函数体内）则是为了打破「plan.py → merge_methods/__init__ → ... → task_adapter」的环——plan 顶层导入 merge_methods，若 task_adapter 顶层也导入就会循环。
- **契约前置到规划期**：`plan.py:163-170` 在建任何张量任务前对每个 slice 调 `validate_inputs`，`ExecuteMergeMethodTask` 的 model_validator（task_adapter.py:69-76）再校验一次——错误在**写盘前数分钟**就爆，而不是合并到一半。InputContract 的 min/max_non_base 让「Model Stock 要 ≥3 个非基座输入」这类约束成为声明式数据。
- **borrow 语义贯穿输入模型**：TensorBatch docstring `:330-333` 与 PreparedBatch.pack 的 singleton 分支 `:60-62` 反复强调「借用不拷贝」——内核不得修改输入、需要可写就 clone、需要连续就 contiguous。配合 out-of-core 的 last-use 驱逐（explain-02），内存峰值只由当前批决定。
- **base-first 规范序**：`prepare_batches :116-118` 把 base 重排到 entries[0]——批内核可以假定 base_index=0 或 None，系数映射同步重排。这让 8 个 task-arithmetic 变体共享同一份「base 在前」的内核代码。
- **非浮点 buffer 没有合并语义**：`copy_non_floating_buffer :18-24` 只在逐位相等时拷贝——数值缓冲（如 RotaryEmbedding 的 inv_freq）在模型间应完全一致，不一致说明输入有问题，硬抛错比静默取第一个诚实。graph 通道与内存通道共用这一个函数（task_adapter.py:133 与 api.py:118 两处调用）。
- **coefficient dtype 与输入联动**：`_coefficient_dtype :31`（batching.py）只在 float64 输入时给 float64 系数——避免 float32 合并被系数精度拖慢，又保住 float64 的精度承诺（README.md:152「Float64 inputs retain float64 precision」的机制落点之一）。
- **UNSAFE 选项独立成显式预处理**：truncate_vocabulary 是**输入变换**而非方法行为，放 preprocessing.py 而非任何内核——module docstring `:4` 自述「Explicit input transformations, separate from numerical merge contracts」。README.md:294-314 对应的正是这个函数，警告文案直接写进日志 `:31-40`。
- **`del method`（registry.py:134）**：清掉 for 循环泄漏的最后一个对象引用，防止 `from mergekit.merge_methods.registry import method` 这种意外可用——小卫生习惯。

## 6 新人提示

1. **写新方法的模板**：一个函数（首参 TensorBatch 或 TensorGroup、返回 torch.Tensor、其余参数带注解）＋ `@merge_method(name=..., contract=..., reference_url=...)` ＋ 在 registry.py 的 for 元组里加一项。BatchParameter 用于「每输入一个系数」的张量化参数（如 slerp 的 t）；PerInput[T]/PerNonBase[T] 用于组内核的逻辑 per-input 参数。
2. **排错先看报错时机**：规划期报错（InputContract）→ 检查 YAML 的模型数与 base_model；执行期 `Tensor size mismatch`（base.py:300-303）→ 词表没对齐（按提示配 `tokenizer: {source: ...}`）；`Non-floating buffer differs`（buffers.py:22-24）→ 输入 checkpoint 本身不一致。
3. **参数 scope 决定 YAML 写法**：SHARED 参数一个值管整组；INPUT 参数可写列表（按模型序）或映射（按模型名）；NON_BASE 自动排除基座。`resolve_parameters`（explain-01）在 base model 上跳过非 INPUT 参数（parameter_resolver.py:64）——基座不需要自己的 weight。
4. **`merge_tensors` 直调最小例**（README.md:111-112）：`merge_tensors([a, b], "linear", parameters={"weight": [0.25, 0.75]})`。per-input 参数按输入序传列表；要 autograd 就别包 no_grad，模块参数保留梯度连接（api.py:73-75 docstring）。
5. **batching 的桶键五元组**（batching.py:168-175）：形状/dtype/设备/输入数/base_index 任一不同就不同桶——自定义批内核拿到的 batch 保证同构，不必防御性检查（TensorBatch 构造器已查，base.py:344-351）。
6. **不要绕过 `__call__` 直调 `_execute`**：公共入口做全组预检＋未知参数拒绝（base.py:462-485），内部方法假定输入已验证。图通道走 `_execute_resolved` 是因为规划期已做逻辑绑参——自己写适配器时要么完整复刻绑参，要么走公共入口。
7. **optional 权重的四种 policy**（base.py:105-111）只在图通道生效（task_adapter.py:104-124）：passthrough 系适合「有就合并、只剩一个就直拷」的权重（如 MoE gate）；BASE_OR_SKIP 适合「输入不足宁可跳过」；默认 ERROR 最严格。
8. **图谱对应**：本篇＝图谱层「合并方法框架与 API」（6 文件）＋「数值契约与预处理」（4 文件）；12 个内核文件在 explain-04，GeneralizedTaskArithmeticMerge 的数值细节也在那里。
