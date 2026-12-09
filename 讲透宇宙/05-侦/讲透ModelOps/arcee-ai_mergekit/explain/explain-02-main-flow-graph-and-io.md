# explain-02 · 主干链路：从 YAML 到合并模型（图谱层「合并主流程编排」＋「计算图与张量 IO」＋ `run_yaml.py` 深读）

覆盖文件：`mergekit/scripts/run_yaml.py`（39 行）、`mergekit/merge.py`（369 行）、`mergekit/plan.py`（386 行）；`mergekit/graph.py`（545 行）、`mergekit/multigpu_executor.py`（377 行）、`mergekit/io/__init__.py`（16 行）、`mergekit/io/tasks.py`（271 行）、`mergekit/io/lazy_tensor_loader.py`（159 行）、`mergekit/io/lazy_unpickle.py`（197 行）、`mergekit/io/loader.py`（79 行）、`mergekit/io/tensor_writer.py`（221 行）。

## 1 角色定位

这是「一条 YAML 配方变成一个磁盘上的模型」的完整主干。run_yaml.py 是官方主入口 `mergekit-yaml`（pyproject.toml:42）的 39 行薄壳；merge.py 的 `run_merge` 是全流程指挥官；plan.py 的 `MergePlanner` 把配方展开成任务链；graph.py 提供通用 DAG 执行器；io/ 子包五文件实现 out-of-core 的物理读写——惰性反序列化、分片索引、按大小攒批写盘。

「out-of-core」承诺（README.md:7）在这里落地：全流程**任何时刻只在内存里持有当前正在合并的张量**，模型以分片文件为存储形态在任务图里流动。执行完的中间值由调度器按 last-use 指数主动驱逐（graph.py:494-501）。

多卡路径（MultiGPUExecutor）与单卡路径（Executor）共享同一套任务对象——差别只在调度层：单卡按拓扑序逐个执行，多卡把图切成 leading/parallel/trailing 三段，parallel 段再切岛分 GPU（multigpu_executor.py:51-52 的类 docstring 自述）。

## 2 内部结构

**run_yaml.py（39 行，tour t03 起点）**：`:13` `@click.command("mergekit-yaml", cls=PrettyPrintHelp)`，`:14-15` 两个 argument（config_file、out_path），`:16` 挂 `@add_merge_options` 注入全部全局选项。`main :17-35` 四步：`apply_global_options :22`（日志级别/随机种子/线程数）→ 读文件 `:24-25` → `MergeConfiguration.model_validate(yaml.safe_load(...)) :27-29` → `run_merge :30-35`。注意它把 `config_source` 原文也传进去——model card 里要贴原始 YAML。

**merge.py 的 run_merge（:30-152）七幕**：
1. `:36-40` 随机种子＋「无输出请求」防御（models/slices/modules 全空则 RuntimeError）；
2. `:42-50` 架构解析（`get_architecture_info`，见 explain-05）＋ LoaderCache 初始化；
3. `:52-61` 预热 loader cache——遍历 `referenced_models()` 逐个 `loader_cache.get(model)`，这会触发 LoRA 预合并（tasks.py:38-42 的 `model.merged(...)`）与远端模型下载；
4. `:63-69` `MergePlanner(...).plan_to_disk(out_path)` 规划出任务列表；
5. `:71-81` 二选一执行器：`options.multi_gpu` → `MultiGPUExecutor :72-75`（storage_device 仅在非 low_cpu_memory 时为 cpu），否则 `Executor :77-81`（math_device=options.device，storage_device 按 low_cpu_memory 决定）；
6. `:83-94` 从 `exec.run()` 的 yield 流里捞 `TokenizerInfo`（merge.py:84-86），有 tokenizer 就 `_update_config_vocab :92-94` 回填 vocab_size（含 pad_to_multiple_of 对齐 `:89-91`）；
7. `:96-152` 收尾四连：`cfg_out.save_pretrained :97` → model card＋mergekit_config.yml（`:99-114`，条件 `write_model_card`；config_source 缺失时用 `to_yaml()` 重生成 `:100-101`）→ tokenizer 落盘（`:116-119` 走 `_set_chat_template`；无 tokenizer 时 `:120-132` 降级 `_copy_tokenizer` 或警告）→ `_copy_tagalong_files :134-139`。最后 `:141-152`：若架构声明了 `post_fill_parameters`，延迟导入 `copy_and_fill_missing_params :142` 补齐缺参，然后 `shutil.rmtree(out_path) :152` **删掉合并目录**（fill 工具写到别处了——见 explain-08 的 fill_missing_params.py）。

辅助函数组：`_set_chat_template :155-203`（`"auto"` 时用 `Counter.most_common :185` 做输入模型模板多数决；短且无换行无 `{` 的字符串查内置 jinja `:188-198`；否则按模板字符串 `:200-201` 校验）；`_get_donor_model :206-218`（base_model 或第一个 referenced）；`_copy_tagalong_files :221-238`（按 `arch_info.tagalong_files` 清单从 donor 拷文件）；`_copy_tokenizer :241-284`（白名单 10 个文件名直拷 `:256-267`，失败降级 AutoTokenizer 重序列化 `:276-284`）；`_model_out_config :287-346`（输出 config 从 base_model 或首模型克隆 `:293-296`；out_dtype/dtype 写 torch_dtype `:297-300`；按 slices 数层数回写 `num_layers_config_key :338`）；`_update_config_vocab :349-366`。

**plan.py 的 MergePlanner（:40-386）**：`__init__ :50-76` 拿到方法对象 `merge_methods.get(config.merge_method) :61`，并按 tokenizer 配置建 `BuildTokenizer :70-76`。`normalize_config :93-170` 是**语法归一化**：models → modules.models（`:97-103`）、slices → 单 module 的 slices（`:106-116`，多 module 架构配 slices 直接报错 `:107-111`）、modules.models → 全层 InputSliceDefinition（`:119-159`，base model 不在输入里就自动追加 `:143-156`），最后对每个 slice 预检 `self._method.validate_inputs :163-170`——方法级结构校验发生在建任何张量任务**之前**。四级规划：`plan_module :308-335`（pre_weights `:314-320` → 逐 slice `plan_slice :322-327` → post_weights `:329-335`）；`plan_slice :275-306`（各 source 层数必须一致 `:284-287`；梯度位置 `t = idx/(num_layers-1) :293-298`，单层时 t=1）；`plan_layer :246-273`（输出层用 `_current_module_layers` 计数 `:255-257`，输入层按 `s.layer_range[0]+layer_offset` 寻址 `:258-263`）；`plan_tensor :172-244` 四步——optional 权重探针（`:179-193`，查 loader index 里 name+aliases 任一命中）、`resolve_parameters :197-204` 解析参数、`GatherTensors :206-210`（read_to_gpu 时直读 GPU `:209`）、词表轴三岔口（`:212-233`：有 tokenizer 任务且 weight 带词汇轴 → 包一层 `PermutedVocabulary :219-226`；否则若 unsafe_truncate_embeddings → `TruncatedVocabulary :231-233`；都无则裸 GatherTensors）→ `ExecuteMergeMethodTask :235-243` 入 `self._tensors`。两个出口：`plan_to_disk :337-367` 建 `TensorWriterTask :341-347`（承接 out_shard_size/safe_serialization/async_write/write_threads 四选项）＋逐张量 `SaveTensor :350-359`（dtype 取 `weight.force_dtype or config.out_dtype :357`）＋`FinalizeModel :360-362`（依赖全部 save 任务）＋可选 tokenizer 任务 `:365-366`；`plan_in_memory :369-379` 返回 `ReturnTensor` 列表供内存 API 用。

**graph.py 的五件套**：`Task :23`（`ABC+BaseModel+Generic[ValueT], frozen=True`；两个抽象方法 `arguments :40`/`execute :56`，五个调度钩子 `priority :70`（默认 0，大者先跑）、`group_label :81`、`uses_accelerator :90`（决定输入是否搬去 math_device）、`main_thread_only :103`、`duplicate_per_gpu :112`）。`TaskUniverse :126`（任务注册表：`(type(task), id(task))` 快查 `:167-173`＋递归收编依赖 `:181-185`，重复添加断言任务未被修改 `:170-172`）。`TaskHandle :202`（`(universe, index)` 轻量引用，`__hash__ = self._index :270-271`——比哈希整个 frozen pydantic 任务快）。`build_schedule :305-382`（模块级函数：从 targets 反向探索依赖建 networkx DiGraph `:332-344`，dummy 节点连每个 target 保证入选 `:346-349`，`lexicographical_topological_sort` 排序 `:360-365`——比较键 `_compare_key :351-358` 是 `(group_label, -priority)`，**同拓扑层内按组标签聚簇、组内按优先级降序**；再逆序扫一遍建 last_use_index `:368-374`）。`Executor :385-545`（`__init__ :407-440` 同时接受 Task 或 TaskHandle 列表；`_run :442-504` 是执行循环——逐任务取参 `:473-482`（uses_accelerator 时把依赖值搬去 math_device `:478-479`）、执行 `:484`、结果搬去 storage_device `:486`、target 即时 yield `:491-492`、**过期驱逐 `:494-501`**（`idx >= last_use_index[key]` 的值当场 del）；`run :506-519` 解包 handle 为 Task；`execute :521-526` 丢弃结果只跑；`_move_tensors :528-545` 递归下钻 dict/list/tuple，cuda/xpu 默认 non_blocking `:531-532`）。

**multigpu_executor.py 的 MultiGPUExecutor（:40-377）**：`__init__ :60-129` 做完所有分析——`get_torch_accelerator_type/count :83-85` 探测设备、串行 schedule 提供全序 `:90-91`、`per_gpu_tasks` 集合 `:93-95`、`_find_leading_tasks :96`＋`_find_trailing_tasks :97`、`parallel_handles` = 序减去三集合 `:105-113`、两条硬断言（main-thread-only 任务必须是 leading 或 trailing `:120-123`；不能同时 per-GPU 又 main-thread-only `:124-125`）、`_assign_islands_to_gpus :126`。`run :131-205` 三段执行：leading 段用普通 Executor 在主线程跑 `:141-149`（math/storage 都用 storage_device）→ parallel 段每 GPU 一个 `ThreadPoolExecutor` 线程 `:167-178`（任务列表 = per_gpu_tasks＋该 GPU 分到的岛，cached_values 是 leading 结果快照 `:151/174`）→ trailing 段再开 Executor 收尾 `:190-200`。进度条由独立线程从 `task_completion_queue` 消费 `:153-164`。`_find_trailing_tasks :212-247`：从**无依赖者**（terminal）倒着走，仅收 main_thread_only 且其全部 dependant 已是 trailing 的任务 `:238-246`；`_find_leading_tasks :249-275`：正向扫，仅收 main_thread_only 且依赖全为 leading（或无依赖）的 `:266-274`。`_assign_islands_to_gpus :277-327`：并行子图建 nx.DiGraph 后取 `weakly_connected_components` 成岛 `:307-310`，每岛贪心分给当前任务最少的 GPU `:319-326`。`_device_worker :329-377`：`torch.device(device)` 上下文＋xpu/cuda 双分支 Stream `:351-359`，内嵌 Executor 执行，**只保留 targets 与 trailing_dependencies 需要的结果**（`:369-374` 其余置 None 再入队）。

**io/ 五文件**：`__init__.py :4-15` 只导出 LazyTensorLoader/ShardedTensorIndex/ShardInfo/TensorWriter 四名。`tasks.py` 六任务＋一缓存：`LoaderCache :20-57`（threading.local 单例 `:29-34`；`get :36-46` 首次访问触发 LoRA 合并＋建 loader）；`LoadTensor :72-141`（optional 权重经 `_resolve_name :85-92` 查 name+aliases+tied_names；查无则走 `_load_converted_tensor :94-108`——transformers v5 布局转换通道，见 explain-05；priority **-1000** `:128-129` 最早跑；`duplicate_per_gpu :140-141` 由 per_gpu 字段控制）；`GatherTensors :144-175`（arguments 按 `str(model):weight名` 生成一组 LoadTensor `:149-161`；priority -10）；`TensorWriterTask :178-203`（priority 10000＋main_thread_only True——最后一个跑且必须在主线程）；`SaveTensor :206-234`（priority 1000；optional 张量 None 时静默跳过 `:228-231`）；`FinalizeModel :237-251`（`arguments` 把全部 save 任务挂成 `_unused_{idx}` 键 `:241-245`——纯依赖序保证，execute 只调 `writer.finalize()`）；`ReturnTensor :254-271`（内存 API 出口，dtype 兜底转换）。`lazy_tensor_loader.py`：`ShardedTensorIndex.from_disk :34-79`（先找 `model.safetensors`/`pytorch_model.bin` 或对应 `.index.json` `:36-45`；有 index.json 走分片路径 `:54-73`，单文件走 `from_file :75-76`）；`from_file :82-103`（safetensors 用 `safe_open` 只读 key `:89-90`，pickle 用 `torch.load(map_location="meta")` **meta 设备零内存拿 key** `:92`）；`LazyTensorLoader.get_tensor :118-148`（锁内单分片驻留：key 不在 current_shard 才换片 `:131-146`，`TensorLoader.get` 按扩展名分流 `:144-145`）。`lazy_unpickle.py`：`ACCEPTABLE_TYPES :19-40` 白名单（_rebuild_tensor_v2/OrderedDict/numpy scalar/dtypes/10 种 Storage——**白名单外一律 UnpicklingError** `:93-96`，这是 `--lazy-unpickle` 的安全边界）；`DeferredLoad :43-89`（记录 name/location/dtype/offset/shape/stride，`execute :69-89` 时才 `UntypedStorage.from_buffer` 真读字节 `:78-80`）；`TorchArchiveReader :114-151`（zip 内 `archive/data/{name}` 或 `{archive_name}/data/{name}` 双前缀试探 `:139-143`，保留最近文件句柄＋只进不退的 seek `:147-149`）；`torch_lazy_load :154-178`（monkeypatch `pickle.Unpickler`/`pickle.load`/`torch._utils._rebuild_tensor` 三处 `:168-170`，finally 恢复 `:175-178`）。`loader.py`：`TensorLoader.get :27-41` 三岔（safetensors → `safe_open` 直接返回——注意它**不是** TensorLoader 子类，注释自认只共享 API `:34-35`；lazy_unpickle → LazyPickleLoader；否则 DumbPytorchLoader）；`DumbPytorchLoader :67-79`（朴素 `torch.load(weights_only=True) :73`）。`tensor_writer.py` 的 `TensorWriter :17-221`：`save_tensor :67-83`（非 contiguous 先转 `:68-69`，加锁攒批，超 max_shard_size 就 `_flush_current_shard :75-80`）；`_flush_current_shard :85-121`（分片命名 `{prefix}-{idx+1}.{ext} :103`；async 模式 submit 后台线程 `:111-114`，同步直写 `:117-121`）；`_write_shard_task :123-131`（safe_serialization 走 `_save_st`，否则 torch.save——options.py:108 的 help 原话：「don't poison the world with more pickled models」）；`finalize :133-187`（冲当前片 → 等全部 future → **重命名成 HF 格式**：单片 `{prefix}.{ext}` `:155-156`、多片 `{prefix}-00001-of-000NNN.{ext}` `:158-163` → 多片时写 index.json `:171-187`，metadata 里带 total_size 与 `mergekit_version: "0.1.5" :183`）；`_save_st :198-221`（safetensors 报 "share memory" 错时提示开 `--clone-tensors` 并全量 clone 重试 `:208-219`）。

## 3 外部连接

- **上游**：run_yaml.py ← pyproject.toml:42 的 console script；`MergeConfiguration`/`MergeOptions`/`add_merge_options` 来自 explain-01 的配方层。
- **下游方法层**：plan.py:8 `from mergekit import merge_methods`（**导入期触发全部方法注册**）＋ `:61` `merge_methods.get(...)`；`ExecuteMergeMethodTask`（task_adapter，见 explain-03）是 planner 与方法内核之间唯一的桥。
- **下游架构层**：merge.py:16/42 的 `get_architecture_info`；plan.py:9-14 的 `ConfiguredModuleArchitecture`/`ConfiguredModelArchitecture`/`WeightInfo`；io/tasks.py:12 的 `convert_checkpoint_tensors`（v5 布局转换）。
- **tokenizer 层**：plan.py:36-37 导入 `BuildTokenizer`/`PermutedVocabulary`/`TruncatedVocabulary`，在 `plan_tensor :212-233` 按词表轴包裹；merge.py:25 的 `TokenizerInfo`。
- **外围 CLI 复用**：multimerge（explain-08）复用 run_merge；extract_lora/merge_raw_pytorch 自建任务图但复用 Executor/SaveTensor/TensorWriterTask；fill_missing_params 被 merge.py:142 延迟导入。
- **第三方**：networkx（图排序与连通分量，graph.py:14、multigpu_executor.py:20）、tqdm（进度条）、safetensors（读写）、accelerate（`init_empty_weights` 上下文，lazy_unpickle.py:172）、pydantic（Task 基类）。
- **HuggingFace 格式契约**：TensorWriter.finalize 的重命名规则（tensor_writer.py:153-163）与 ShardedTensorIndex.from_disk 的探测规则（lazy_tensor_loader.py:36-45）互为镜像——写出什么就能读回什么。

## 4 数据流

一次 `mergekit-yaml config.yml out/` 的完整生命周期：

1. **配置流**：YAML 文本 → MergeConfiguration 校验 → `run_merge` → `_model_out_config` 从 base_model 克隆输出 config（merge.py:48-50）。
2. **预热流**：`referenced_models()` 循环（merge.py:53-60）→ LoaderCache.get → `ModelReference.merged()`（LoRA 剥离落盘）→ `local_path()`（HF snapshot_download）→ `ShardedTensorIndex.from_disk` 建分片索引。**此刻没有任何权重张量进内存**。
3. **规划流**：`plan_to_disk` → normalize_config（三语法归一）→ 逐 module → pre_weights / 逐 slice（逐 layer，t 梯度）→ plan_tensor：每张量产出一条 `LoadTensor* → GatherTensors → [PermutedVocabulary|TruncatedVocabulary] → ExecuteMergeMethodTask → SaveTensor` 链，外加全局 `TensorWriterTask` 与收尾 `FinalizeModel`（依赖所有 SaveTensor）。
4. **执行流**（Executor 视角）：lexicographical_topological_sort 给出全序——LoadTensor（priority -1000）排最前、GatherTensors（-10）次之、方法任务（0）居中、SaveTensor（1000）靠后、TensorWriterTask/FinalizeModel（10000）垫底；每步结果进 values 字典，超出 last_use_index 的当场驱逐（graph.py:494-501）。张量在 task 间流动时的设备策略：方法任务声明 uses_accelerator 才搬 math_device（`_run :478-479`），其余留 storage_device。
5. **IO 流**：读侧 LazyTensorLoader 单分片驻留（换 key 才换片）；pickle 通道下 DeferredLoad 惰性到 `execute` 才读字节。写侧 TensorWriter 攒批到 5B 参数（默认）冲一片，异步模式后台线程写，finalize 时统一改 HF 名＋写 index.json。
6. **收尾流**：TokenizerInfo 从 yield 流里截获 → vocab_size 回填 config → model card/tokenizer/tagalong 文件落盘 →（可选）post_fill_parameters 补缺参并删中间目录。

MultiGPU 变体：same 任务图，先 leading（主线程）→ 快照 results → 各 GPU 线程领岛执行（岛内仍是完整 Executor 循环）→ trailing（主线程，带全部已得结果做 cached_values）。

## 5 设计决策

- **Task 为什么是 frozen pydantic 模型**：任务在规划期全部建好、执行期不可变，frozen 保证它可安全做 dict key/可哈希比较（TaskUniverse.task_to_index 直接拿 Task 当键，graph.py:175）；BaseModel 又让字段即文档、构造即校验。代价是 Task 之间不能有共享可变状态——所有状态流都走 arguments/execute 协议。
- **依赖即参数的协议设计**：`arguments()` 返回 `{参数名: 依赖任务}`，`execute(**kwargs)` 按名接收依赖结果（graph.py:40-68 的 docstring 讲得很清楚）。这让 DAG 结构与函数签名**同一份声明**——新增依赖改一处即可，Executor 零改动。FinalizeModel 的 `_unused_{idx}`（tasks.py:244）是这套协议的「只要序不要值」惯用法。
- **last-use 驱逐而非引用计数**：调度期一次性逆序算出每个值的最后使用位置（graph.py:368-374），执行期 O(1) 判断过期。比动态引用计数简单且无循环引用问题——这是 out-of-core 内存上限的关键机制。
- **分组排序键**：`_compare_key = (group_label, -priority)`（graph.py:351-358）——group_label 把同一物理分片/同名张量的任务聚在一起（LoadTensor.group_label 返回 tensor 名，tasks.py:131-138），**让 LazyTensorLoader 的单分片驻留缓存命中率最大化**（同片任务连续执行）。tasks.py:134-137 有一段被注释掉的「按分片名分组」旧实现，现行「按张量名分组」是它的简化——同一张量在各模型处通常也落在同片附近。
- **三段式多卡切分的动机**：main-thread-only 任务（写盘的 TensorWriterTask/SaveTensor、FinalizeModel）不能进 GPU 线程，但又不能全部压到最后——于是leading（依赖链干净的头部主线程任务，如 BuildTokenizer）先行，trailing（terminal 的主线程任务，如 SaveTensor 链）垫后，中间纯计算进 GPU。per_gpu_tasks（LoadTensor.per_gpu）则是给「重读不如重算」的小任务开的复制通道（Task docstring graph.py:112-123 自述：transfer 比执行贵的任务应开此标记）。
- **版本号硬编码**：`tensor_writer.py:183` 的 `mergekit_version: "0.1.5"` 是**手写字符串**，与 pyproject.toml:10 的版本没有 import 关联——发版忘改这里，index.json 就会带旧版本号（任务书未提，实测 0f1423ec 两处恰好一致）。
- **lazy_unpickle 的白名单是安全边界也是能力边界**：ACCEPTABLE_TYPES 只放行 tensor 重建所需的最小类型集（lazy_unpickle.py:19-40），任意代码执行类 pickle payload 直接拒之门外；代价是含自定义类型的 checkpoint 无法惰性加载——`--lazy-unpickle` 是实验性 flag（options.py:106 自认 "Experimental"）。
- **monkeypatch + finally 恢复**：`torch_lazy_load`（lazy_unpickle.py:154-178）同时替换三个全局符号，finally 里逐一还原——patch 窗口内有异常也不会泄漏。这是全仓两处大 monkeypatch 之一（另一处是 evo/monkeypatch.py，见 explain-07）。

## 6 新人提示

1. **读代码顺序**：run_yaml.py（39 行）→ merge.py 的 run_merge → plan.py 的 plan_module→plan_slice→plan_layer→plan_tensor 四连 → graph.py 的 Task/Executor → 任一 io 文件。这条线就是 tour t03→t05→t06 的顺序。
2. **调试「为什么我的任务没跑」**：先查 build_schedule 的排序键——priority 默认 0，LoadTensor -1000、GatherTensors -10、SaveTensor 1000、TensorWriter 10000（tasks.py 各处），自定义任务不带 priority 会与方法任务同层，按 group_label 字典序排列。
3. **OOM 排查**：内存峰值由三件事决定——max_shard_size（写侧攒批）、last_use 驱逐（中间值）、LazyTensorLoader 单分片驻留。`--low-cpu-memory`（storage_device 变 GPU）、`--read-to-gpu`（读直入 GPU）、`--lazy-unpickle` 三个 flag 分别动其中一处。
4. **`--multi-gpu` 的隐含前提**：任务图里 main-thread-only 任务必须能干净地切成首尾两段（multigpu_executor.py:120-125 的断言），自定义任务若同时标记 main_thread_only＋duplicate_per_gpu 会直接 RuntimeError。
5. **写盘失败的 "share memory" 报错**：是 safetensors 拒绝共享存储的重复张量——开 `--clone-tensors`，或相信 `_save_st` 的自动重试（tensor_writer.py:208-219，它会打 warning 后全量 clone 重写一次）。
6. **mergekit_config.yml 与 README.md 总是成对出现**（merge.py:108-114）：前者是规范化后的配方原文，后者由 card.py 生成（explain-08）；`--no-write-model-card` 可以都关掉。
7. **不要在合并输出目录上跑两次**：TensorWriter 的 `os.makedirs(exist_ok=True)`（tensor_writer.py:42）不清理旧文件，同目录重跑可能混入旧分片。而 `post_fill_parameters` 路径结束时会 rmtree 合并目录（merge.py:152）——那是迁移到新家了，不是丢了。
8. **图谱对应**：本篇覆盖图谱层「合并主流程编排」（2 文件）与「计算图与张量 IO」（8 文件）；run_yaml.py 属于「CLI 脚本层」但因主干叙事并入本篇，其余 8 个 CLI 见 explain-08。
