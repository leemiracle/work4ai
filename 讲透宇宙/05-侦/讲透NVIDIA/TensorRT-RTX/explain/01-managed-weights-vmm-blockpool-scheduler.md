# 01 · managed_weights：VMM 块池与调度器八类

> 对象：`demo/utils/managed_weights.py`（854 行，fanOut=21 全仓最高）。这是"管线阶段间权重卸载"的完整实现。

## 角色定位

FLUX 管线四个引擎（t5/clip/transformer/vae）顺序执行，但消费级 GPU 放不下全部权重。managed_weights 的解法：引擎构建时用 `STRIP_PLAN` 剥掉权重（`demo/flux1.dev/flux_native_builder.py:135`，配 `REFIT_INDIVIDUAL:134`），运行时每个阶段只把当前引擎的权重恢复进一块有界共享池，阶段结束卸载、下一阶段增量复用。模块 docstring（`managed_weights.py:4-26`）本身就是分组架构图：主机存储 3 类、GPU 存储与恢复 4 类、状态记录 3 个 dataclass、调度器 1 个——8 个执行类 + 3 个被动记录。

## 内部结构（带行号）

**主机侧三件**：

- `_FileStreamWriter(trt.IStreamWriter)`（`managed_weights.py:77`）：把 TensorRT 序列化的托管权重块直写文件（`write` :84）。
- `_PinnedBuffer`（`managed_weights.py:93`）：cudaMallocHost 固定主机缓冲（:98）；`read` 支持范围校验+readinto（:117-126）；`copy_async` 做 H2D 异步拷贝并可选事件追踪 pending copy（:128-143）——复用/释放前必须 `cudaEventSynchronize`（`_wait` :112-115）。不带追踪时由 loader 负责同步后才释放（:150 注释）。
- `_PinnedWeightCache`（`managed_weights.py:155`）：setup 期把整个权重文件按 64MiB 分块读入 pinned（`prepare` :162-183，:173 分块循环），读取前后做**文件 identity 双重校验**（:175-178：路径+dev/inode+size+mtime/ctime ns 六元组，`_file_identity` :73-74）——文件被换即报错要求重跑 setup，此后恢复零文件读。

**GPU 侧两件（VMM 核心）**：

- `_VmmBlock`（`managed_weights.py:203`）：一次 `cuMemCreate` 物理分配（:221，PINNED 类型+device location+HANDLE_TYPE_NONE :217-220）。`map_for_write`（:223-241）三步：`cuMemAddressReserve` 预留 VA（:226）→ `cuMemMap` 映射（:231）→ `cuMemSetAccess` 授读写（:233-237）；`content` 三元组（identity, offset, size :214）记录块内缓存身份。close 走 cuMemUnmap→cuMemAddressFree→cuMemRelease（:243-255）。
- `_VmmBlockPool`（`managed_weights.py:258`）：**顺序执行引擎间的物理块共享池**。docstring 的 ASCII 图（:259-277）是全模块灵魂：权重尺寸 1/3/8GiB 三引擎时池切分为 [x][xx][xxxxx]，1GiB 引擎用 [x]，3GiB 用 [x][xx]……`configure(sizes)`（:288-296）在最大引擎的每个权重边界处切分（boundaries 去重排序 :290，块尺寸表 :295）；`acquire_block_for_write`（:303-317）按 (offset,size) 取块写、写前清 content（:316）；`acquire_cached_blocks(identity)`（:319-329）按文件身份保留未变块——**从 8GiB 引擎切回 3GiB 再切回，[xxxxx] 段免主机拷贝**；`release_blocks`（:331-335）只归还不释放物理内存。

**双加载器**：

- `_BufferWeightLoader`（`managed_weights.py:368`）：pinned 命中则直灌，否则 np.memmap 文件映射（`_prepare_restore` :395）；`manager.restore_from_buffer` 带 HOST 位置（:406-411），随后必须 `cudaStreamSynchronize`（:423）。`release_blocks` 对非空列表直接 raise（:444-447）——buffer 模式不拥有 VMM 块。
- `_VmmWeightLoader`（`managed_weights.py:456`）：构造期查 `cuMemGetAllocationGranularity` MINIMUM（:467-473）、建池（:475）、备 2 块轮转 staging（:481-488，仅非 pinned_host 时）。核心 `_load_blocks_async`（:517-563）：先 `acquire_cached_blocks`（:529），再对缺失范围逐块 `acquire_block_for_write`+`map_for_write`（:534-536），pinned 命中走整段 copy_async（:548），否则双 staging 边读边拷轮转（:550-553）；拷完写 content 三元组（:555），结尾再验文件身份（:558）。`_restore`（:565-588）把每块交给 `manager.restore_from_vmm_allocation`（:574）——**映射本身不拷贝内容，推理与拷贝同流排序**（同流强校验 :504-505）。

**调度器**：`ManagedWeightsScheduler`（`managed_weights.py:641`）。mode 只许 buffer/vmm（:653-654），按 mode 选 loader（:658-662）。`register_engine`（:665-700）从 engine 拿 `create_weights_manager`（:678）与权重尺寸（:681）、算 plan 的 sha256（:696）。`configure_memory_pool`（:702-713）VMM 模式用池切分、buffer 模式取 max 尺寸，pinned_host 时打日志报 RAM 占用（:710-713）。`initialize_weights`（:750-776）双路径：备份有效→直接恢复（:755-762）；无效→必须注册过 refit 回调（:765-767），refit 后 `_save_backup`（:778-806，临时文件+os.replace 原子替换 :801-802）。`use_weights` contextmanager（:837-847）：恢复→running→finally 卸载，是 FluxPipeline 每阶段的进出口。

## 外部连接

上游被 `demo/flux1.dev/pipelines/flux_pipeline.py:350` 构造（`_initialize_weight_offloading`）；`flux_pipeline.py:363-372` 逐引擎 register（backup=engine_path.with_suffix(".weights.bin") :368，manifest=.weights.json :369）；`flux_pipeline.py:989-1032` 四段 use_weights。测试防线：`demo/tests/test_managed_weights.py` 用 _FakeManager/_FakeEngine/_FakeLoader 假件全覆盖（含二十轮恢复/卸载循环不留驻权重），`demo/tests/test_managed_weights_runtime.py` 打真 GPU（STRIP_PLAN+REFIT_INDIVIDUAL 四组合），共享假件在 `demo/tests/weight_test_utils.py`（MemoryBlock 用 ctypes 字符串缓冲模拟 VMM 块）。

## 数据流

首跑：refit(引擎, stream) → save_to_stream 写 backup+manifest →（可选）pinned 预读。复跑：manifest 七字段比对（`_backup_is_valid` :727-748，identity_fields :733-741 含 trt 版本/plan sha256/尺寸/来源身份）→ 命中则恢复。恢复（VMM）：文件或 pinned →（staging）→ 池中物理块 → restore_from_vmm_allocation 挂进引擎权重地址区间；推理同流；卸载=release_blocks 归还池。一个 engine 换下一个时只有内容不同的块需要重拷。

## 设计决策

1. **VMM 而非整块 cudaMalloc**：物理块按引擎边界切分共享，切换引擎只补差异范围；块内容身份留在池里跨阶段复用。
2. **同流约束**（:504）：拷贝与推理共用一条 execution stream，天然排序免锁。
3. **identity 六元组而非哈希**：stat 级校验零读取大文件；HF snapshot 路径本身即不可变 revision 标识。
4. **备份 manifest 的防御性**：七字段任一不符即判陈旧（:746-747 warning），宁可重 refit 也不错恢复。
5. 错误路径全链路回滚：`_cancel_restore`/`_release_pending_blocks`（:590-606）保证失败不留驻块或 mapping。

## 新人提示

先读 docstring 分组（:4-26）再读 `_VmmBlockPool` 的 ASCII 图（:259-277），这两个是理解钥匙。调试期盯 `[WEIGHTS]` 前缀日志（:711/:770）。坑：pinned 缓存一旦在 setup 期建立，文件被外部替换后所有 get 都会 raise（:192-193），这是故意的防错不是 bug；VMM 模式 close 池时若有块未归还会 raise（:338-339），说明 use_weights 没成对退出。
