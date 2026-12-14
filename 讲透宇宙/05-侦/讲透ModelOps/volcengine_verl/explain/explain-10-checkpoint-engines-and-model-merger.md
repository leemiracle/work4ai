# explain-10 · 权重同步引擎与模型合并（图谱层 13，22 文件）

## 1. 角色定位

`verl/checkpoint_engine/`（权重同步）＋ `verl/model_merger/`（分片合并）共 22 文件，是「训练到推理」的权重通道下半程：上半程（图谱层 12 的 replica/vllm_async_server/delta_loader 3 条 import）负责在推理侧接收，本层负责把训练引擎导出的张量流按选定传输引擎送过去，训练结束后再把分布式分片合并回 HF 格式。层内互引 33 条，对图谱层 5 分布式基建 16 条。README（`verl/checkpoint_engine/README.md`）把契约压缩成三个流式 API：send_weights（逐张量流式发）、receive_weights（逐张量流式收）、get_weights（推理实例从本地缓存独立更新）。这一层的命题：**NCCL/HCCL/NIXL/Mooncake/Kimi/vLLM 六种传输、FSDP/Megatron/VeOmni 三种分片格式，全部收进一个注册表**——trainer 只写 backend 字符串。

## 2. 内部结构

**注册表与抽象**：`CheckpointEngineRegistry`（`verl/checkpoint_engine/base.py:51`）的 `register(backend)` 装饰器（`verl/checkpoint_engine/base.py:62`）就是 `_registry[backend] = cls` 一行赋值——**没有键冲突检测**，后注册者静默覆盖前者（这一语义在两处真实撞键，见设计决策）。`record_import_error`（`verl/checkpoint_engine/base.py:76`）给 9 个可选引擎留痕：缺依赖的引擎 import 失败不炸包，但 `get()` 报错时把失败清单附在异常里，用户能看到「为什么我的 backend 不在表里」。抽象基类 `CheckpointEngine`（`verl/checkpoint_engine/base.py:118`）定三 API；`TensorMeta`（`verl/checkpoint_engine/base.py:36`）是分块传输的元数据单元。

**协调器与票券**：trainer 侧的 `CheckpointEngineManager`（`verl/checkpoint_engine/base.py:430`）有耦合/解耦两种模式，用 `WeightUpdateTicket`（`verl/checkpoint_engine/base.py:416`）暴露两段等待——`wait_published`（`verl/checkpoint_engine/base.py:421`）等训练 worker 发完、`wait_committed`（`verl/checkpoint_engine/base.py:425`）等推理侧装完；类属性 `support_publish_weights = False`（`verl/checkpoint_engine/base.py:136`）：管理器的设计注释（`verl/checkpoint_engine/base.py:455` 起）把两种模式写死——耦合强同步（NCCL/NIXL 这类，trainer 要等 rollout commit 才能返回）保持 False；解耦发布/提交（True，注释举的例子是训练侧 D2H 快照后 rollout 异步 RDMA 读）才允许 `update_weights` 提前返回。本提交下全仓只有基类这一处定义，没有任何引擎类把它覆写成 True。推理侧的 `CheckpointEngineWorker`（`verl/checkpoint_engine/base.py:323`）与推理引擎 WorkerProc 同卡共置；`ColocatedCheckpointEngine`（`verl/checkpoint_engine/base.py:266`）是同卡直通实现。模块级 `split_weight_chunks`（`verl/checkpoint_engine/base.py:796`）与 `merge_weight_chunks`（`verl/checkpoint_engine/base.py:825`）两个分块工具被 NCCL 引擎复用：发送侧两处调 `split_weight_chunks`（`verl/checkpoint_engine/nccl_checkpoint_engine.py:364` 切块发送、`verl/checkpoint_engine/nccl_checkpoint_engine.py:435` 只取元数据），接收侧调 `merge_weight_chunks`（`verl/checkpoint_engine/nccl_checkpoint_engine.py:460`；HCCL 版在 `verl/checkpoint_engine/hccl_checkpoint_engine.py:320` 同款）。

**九个引擎类**：NCCL 版（`verl/checkpoint_engine/nccl_checkpoint_engine.py:133` 注册 "nccl"，桶式集体通信、双缓冲 2×bucket 显存）；HCCL 版（`verl/checkpoint_engine/hccl_checkpoint_engine.py:99` **注册的也是 "nccl" 键**）；NIXL（`verl/checkpoint_engine/nixl_checkpoint_engine.py:243`，RDMA 代理）；Kimi（`verl/checkpoint_engine/kimi_checkpoint_engine.py:222`，键名 `kimi_ckpt_engine`）；Mooncake（`verl/checkpoint_engine/mooncake_checkpoint_engine.py:38`，KV 存储底座）；ShardedNIXL（`verl/checkpoint_engine/sharded_nixl_checkpoint_engine.py:154`，1079 行层内最大）；稀疏增量的 DeltaSharded（`verl/checkpoint_engine/delta_checkpoint_engine.py:240`）与其昇腾子类 HCCLDeltaSharded（`verl/checkpoint_engine/delta_checkpoint_engine.py:710` **同键覆盖注册**）；vLLM 权重传输客户端（`verl/checkpoint_engine/vllm_weight_transfer.py:287`，直接类引用不经注册表）。包门面 `__init__.py` 用 9 个 try/except 逐个导入并留痕（`verl/checkpoint_engine/__init__.py:40` 起 nccl、`verl/checkpoint_engine/__init__.py:45` 记录失败）。

**稀疏增量协议**：`delta_sync/` 子包定义 delta 词汇表——`DeltaParam`（`verl/checkpoint_engine/delta_sync/encode.py:35`）、`checksum`（`verl/checkpoint_engine/delta_sync/encode.py:52`）、`DeltaFlush`（`verl/checkpoint_engine/delta_sync/encode.py:67`）；聚合侧 `shard_delta_indices`（`verl/checkpoint_engine/delta_sync/sparse_gather.py:41`）与 `gather_slot_entries_to_rank0`（`verl/checkpoint_engine/delta_sync/sparse_gather.py:62`）。每个 actor rank 只留自己分片的 pinned-CPU 快照，步间只传变化位。

**模型合并线**：`BaseModelMerger`（`verl/model_merger/base_model_merger.py:224`）统一「读分片→对齐→save_pretrained（`verl/model_merger/base_model_merger.py:482`）→tokenizer/processor 落盘」流程，`ModelMergerConfig`（`verl/model_merger/base_model_merger.py:128`）承载参数；三后端——FSDP（`verl/model_merger/fsdp_model_merger.py:53`，DTensor 分片重组、`merge_non_dtensor_shards` 在 `verl/model_merger/fsdp_model_merger.py:35`）、Megatron（`verl/model_merger/megatron_model_merger.py:37`，`merge_and_save` 在 `verl/model_merger/megatron_model_merger.py:108`）、VeOmni（`verl/model_merger/veomni_model_merger.py:164`，继承 FSDP 合并器但走流式写出——`_StreamedStateDict`（`verl/model_merger/veomni_model_merger.py:87`）＋`_SafetensorsShardWriter`（`verl/model_merger/veomni_model_merger.py:107`）不物化整只状态字典）。CLI 入口 `verl/model_merger/__main__.py:61` 按训练 backend 三分支分发；产物校验 `validate_hf_model_output`（`verl/model_merger/output_validation.py:34`）。

## 3. 外部连接

- 解耦异步训练线是最大消费方：`verl/trainer/ppo/v1/trainer_separate_async.py:25` 直接 import `CheckpointEngineManager`——分离部署的权重更新节奏由本层管理器控制。
- 图谱层 12 rollout 的三个文件（replica/vllm_async_server/delta_loader）import 本层协议接通接收端；`CheckpointEngineWorker` 与推理侧 WorkerProc 同卡共置就是两层物理交点。
- workers 配置（图谱层 9）：`CheckpointEngineConfig`（`verl/workers/config/rollout.py:131`）让 rollout 配置携带引擎参数；`verl/workers/config/rollout.py:367` 留了自定义 manager 的 FQCN 钩子。
- 分片导出契约在图谱层 10 的 `spec.py`——训练引擎按「逐参名/本地分片/规格」yield，本层引擎吃这个生成器。
- Megatron 合并器依赖图谱层 11 的 Bridge 参数映射做名字对齐；VeOmni 合并器与层 10 的 VeOmni 引擎同源。

## 4. 数据流

同步流（耦合模式）：训练步结束 → trainer 调 `CheckpointEngineManager.update_weights` → 训练引擎按 spec 契约逐参 yield → `split_weight_chunks` 按 bucket 切块 → 传输引擎发送（NCCL 集体通信 / NIXL RDMA / Mooncake 存储）→ 推理侧 `CheckpointEngineWorker` 收块 → `merge_weight_chunks` 重组 → ServerAdapter 应用到引擎 → ticket 的 `wait_committed` 返回，trainer 才继续。解耦模式（`support_publish_weights=True` 的引擎，本提交下尚无）：trainer 只等 `wait_published`，rollout 后台 commit——训练与推理的节奏解绑。稀疏 delta 流：各 rank 与上步快照 diff → 只有变化位进 `DeltaParam`（位＋值＋checksum）→ `shard_delta_indices`/`gather_slot_entries_to_rank0` 聚到 rank0 或按槽分发 → 推理侧稀疏写入。合并流：训练收官 → CLI 选后端合并器 → 读分布式分片（FSDP per-rank / Megatron 三树 / VeOmni 分片）→ 名字映射对齐 HF → 流式写 safetensors → `validate_hf_model_output` 验空文件与 shard 完整性。

## 5. 设计决策

- **注册表无冲突检测＝两处静默撞键**：第一处 `delta_checkpoint_engine.py` 内部——`verl/checkpoint_engine/delta_checkpoint_engine.py:710` 的 HCCL 变体与 `verl/checkpoint_engine/delta_checkpoint_engine.py:240` 的基版同注册 `"delta_sharded"`，装饰器在模块顶层裸执行、无平台守卫；CUDA 环境里 import 该模块必然先执行 `verl/checkpoint_engine/delta_checkpoint_engine.py:240` 再执行 `verl/checkpoint_engine/delta_checkpoint_engine.py:710`，**NCCL 版被昇腾专属版覆盖**——包门面 `__init__.py` 里 `is_torch_npu_available` 守卫只拦住了 HCCL 类的再导出，拦不住同模块顶层装饰器。这是上游真 bug（图谱 digest 钉版），CUDA 上选 `delta_sharded` 实际拿到的是 HCCL 实现。第二处 HCCL 与 NCCL 同抢 `"nccl"` 键（`verl/checkpoint_engine/hccl_checkpoint_engine.py:99`）——这处是刻意的：包门面用 `is_torch_npu_available(check_device=False)` 守卫（`verl/checkpoint_engine/__init__.py:49`）只在昇腾环境导入 HCCL 引擎，让同一 backend 字符串在两种硬件上解析到不同实现（门面注释也写明 CUDA／NPU 引擎按构造互斥）。两处同机制、一误一故意，读注册代码时必须分开定性。
- **import 失败留痕而非失败**：9 个引擎各拖自己的重依赖（cupy/nixl/torch_npu/mooncake），门面全部 try/except＋`record_import_error`——`get()` 的报错文案会把失败模块与异常一起打出来，把「backend 不存在」从猜测变成诊断。
- **耦合/解耦用类属性声明**：`support_publish_weights` 默认 False，预留给能发布不可变快照的传输按能力覆写——NCCL/NIXL 这类端到端耦合传输没有独立快照可发布，强制走强同步；本提交下尚无引擎开启 True（解耦是预留能力，管理器在 `verl/checkpoint_engine/base.py:660` 等三处按该属性分支）；能力进类型而非配置。
- **流式贯穿全链**：从训练引擎 yield 到 safetensors 落盘全用生成器，VeOmni 合并器的 `_StreamedStateDict`＋`_SafetensorsShardWriter` 甚至在合并路径也不物化整只模型——几百 B 参数量级下「不物化」是生存约束不是优化。
- **VeOmni 原始精度导出**：DeepSeek-V4 这类基座是 FP8/FP4 布局的，重导出必须回到原始布局——缺 `--base_model_path` 直接抛错（`verl/model_merger/veomni_model_merger.py:354` 起 ValueError），因为 converter 需要基座的 safetensors index 做名字到布局的映射（`verl/model_merger/veomni_model_merger.py:292` 的 `prepare_fqn_to_index_mapping_for_model`）。
- **vLLM 传输引擎不走注册表**：`VLLMWeightTransferCheckpointEngine`（`verl/checkpoint_engine/vllm_weight_transfer.py:287`）裸类无装饰器——它绑定 vLLM 的权重同步客户端协议，与 backend 字符串选择无关，直接类引用反而清晰。

## 6. 新人提示

1. CUDA 上配 `delta_sharded` 行为异常时先想起撞键 bug：实际生效的是 `HCCLDeltaShardedCheckpointEngine`（`verl/checkpoint_engine/delta_checkpoint_engine.py:710`）——临时绕法是显式引用基版类，根治要等上游给 `verl/checkpoint_engine/delta_checkpoint_engine.py:710` 加平台守卫。
2. 排「backend not registered」先看报错后半段：`get()` 会列出全部失败模块与 ImportError 原文（`verl/checkpoint_engine/base.py:86`）——多数时候是缺传输依赖而非拼错键名（注意 kimi 的键是 `kimi_ckpt_engine` 不是 `kimi`）。
3. 选耦合还是解耦不由你配：查你用的引擎类有没有覆写 `support_publish_weights`（`verl/checkpoint_engine/base.py:136`）——NCCL/NIXL 永远强同步（本提交下所有引擎都是强同步），「为什么 trainer 卡在等」的答案在这。
4. 合并 DeepSeek-V4 系模型必须带 `--base_model_path`（CLI 示例在 `verl/model_merger/veomni_model_merger.py:187`）——不带会在转换期才报错，浪费一轮全量读分片。
5. 改桶大小记得显存代价：NCCL 引擎 docstring 钉明双缓冲、开销 2×bucket_size（`verl/checkpoint_engine/nccl_checkpoint_engine.py:133`）——bucket 调大前先算推理侧显存余量。
6. 加新传输引擎的清单：实现三 API＋注册装饰器＋门面 try/except 三处；如果它有独立存储（能 publish 快照）再覆写 `support_publish_weights`——ShardedNIXL（1079 行）是最完整的参考实现。
7. 合并产物先跑 `validate_hf_model_output`（`verl/model_merger/output_validation.py:34`）再上传——它查空文件与 shard 路径安全，能拦住最常见的「某个 rank 分片没写完」事故。
