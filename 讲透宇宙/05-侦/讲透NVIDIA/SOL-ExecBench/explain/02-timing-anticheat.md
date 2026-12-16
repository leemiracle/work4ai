# 02 · bench 计时与反作弊：CUPTI 执行窗 + clock_lock 设备时钟

> 路径均在 src/sol_execbench/core/bench/ 下（timing.py / cupti_utils.py / clock_lock.py / config/device_config.py）。

## 角色定位

bench 包回答两个问题：**「这段 kernel 到底在 GPU 上跑了多久」**与**「这个数字能不能信」**。前者靠 CUPTI activity 记录（nsys 同款底层）只量 kernel 执行、剔除 CPU 启动开销与 setup 噪声；后者靠设备时钟锁定+四类 reward-hack 检测+移位内存池，把「内核发现自己在被测」与「篡改计时器」两条作弊路都堵死。模块头一句话点题：消除 GPU boost 时钟带来的 10-30% 延迟方差（clock_lock.py:16-19）。

## 内部结构（带行号）

**timing.py**：
- `bench_gpu_time_with_cupti`（timing.py:112-208）：三阶段。①prepare_iteration 做 per-iteration 清场——重置 persisting L2（timing.py:84-100 的 cudaCtxResetPersistingL2Cache）+清零 2×L2 尺寸的 buffer（timing.py:72-76，`_get_empty_cache_for_benchmark` 取 `props.L2_cache_size*2`，timing.py:44-55）+sync（timing.py:144-151）；②warmup 后跑一次**发现迭代**，在 collect_cupti_activities 里记录用户的 kernel/memcpy/memset 序列（timing.py:159-173），空序列直接 ValueError（timing.py:171-172）；③计时循环 rep 次：每次 `start_cpu=cupti.get_timestamp()`→runner→sync→`end_cpu`（timing.py:175-187），随后按 CPU 时间戳 bisect 出窗口内活动（timing.py:189-197），select_activity_sequence 挑出用户序列，`measured=(max_end-min_start)/1e6` 毫秒（timing.py:199-207）。
- `bench_time_with_cuda_events`（timing.py:211-278）：docstring 自述派生自 triton.testing.do_bench 并带 sol-bench 修复——start 事件前显式 sync、warmup 期清 L2、setup 回调不计入（timing.py:220-222）；热循环内避免 sync 保持 GPU 队列满（timing.py:266-267）。
- 入口 `time_runnable`（timing.py:281-361）：methodology 默认 "cupti"（timing.py:289）；两条路径都先建 ShiftingMemoryPoolAllocator 且其 setup 时间不计入——注释点破动机：cudaMalloc 进计时区会把 kernel 时间抬高 300%（timing.py:296-298）；cupti 路径分配 total_iterations+1 次（发现迭代多一次，timing.py:344-346）。

**cupti_utils.py**：
- CuptiKernelInfo frozen dataclass 归一化活动（cupti_utils.py:47-73），kernel 名经 ctypes 调 libstdc++ `__cxa_demangle`（lru_cache 4096，cupti_utils.py:27-44）；memcpy/memset 统一命名为 MEMCPY/MEMSET 并保留 bytes/copy_kind/value（cupti_utils.py:75-101）。
- `kernel_string()` 把 name_copykind_bytes_value_kind 拼成跨迭代稳定身份（cupti_utils.py:103-105）。
- `select_activity_sequence`（cupti_utils.py:137-182）三段式：先找与期望序列**完全相等**的连续窗（cupti_utils.py:155-159）；找不到则退化为计数相等的候选窗里挑「LCS 相对顺序分最大+span 最短」者（cupti_utils.py:160-174，打分函数 _relative_order_score 是滚动数组 LCS，cupti_utils.py:116-128）；仍无则 raise（cupti_utils.py:179-182）。
- collect_cupti_activities 上下文管理器在 finally 里 flush+disable+finalize，保证 CUPTI 状态不泄漏（cupti_utils.py:208-231）。

**clock_lock.py**：probe 用 `sudo -n nvidia-smi -lgc 1` 试锁再立即 -rgc（clock_lock.py:50-67）；lock_clocks 查预设表（B200 1500/3996、H100 1410/1593、A100 1065/1215 MHz，device_config.py:23-27，子串匹配 device_config.py:44-46），可用 SOL_EXECBENCH_GPU_CLK_MHZ/DRAM_CLK_MHZ 覆盖（clock_lock.py:88-96）；-lgc 后 -lmc，DRAM 失败先 -rgc 回滚保证不留半锁（clock_lock.py:121-132）；锁后睡 VERIFY_DELAY_S=3s 再 verify_clocks 查 `clocks.current.graphics/memory`，容差 ±50MHz（clock_lock.py:47、clock_lock.py:145-216）；are_clocks_locked 读 SOL_EXECBENCH_CLOCKS_LOCKED 环境变量（clock_lock.py:234-240），该变量由 Docker entrypoint 在启动锁频成功后置 1。

## 外部连接

- time_runnable 被 eval_driver 模板的计时段调用（eval_driver.py:584-597 用户解、eval_driver.py:625-633 reference）；lock_clocks=True 而环境变量未置位时整批 RUNTIME_ERROR 拒跑（eval_driver.py:354-372）。
- io.ShiftingMemoryPoolAllocator 是 time_runnable 的 setup 供给方（timing.py:330-346）；reward_hack 的检查在计时前后各卡一道（eval_driver.py:580-582、eval_driver.py:614-618）。
- CUDA runtime 绑定来自 `cuda.bindings`（timing.py:24），CUPTI 来自独立 `cupti` 包（timing.py:25）。

## 数据流

用户 fn + inputs/outputs → ShiftingMemoryPoolAllocator 预拷贝 → warmup（含 JIT 编译吸收）→ 发现迭代采集期望序列 → rep 次计时（每次：移位拷贝→CPU 时间戳→执行→sync→时间戳）→ 全部活动按 start 排序 → 每迭代窗口内匹配期望序列 → 每迭代一个毫秒数 → return_mode=median 汇总。CUPTI 归属窗以同步后时间戳为界，延迟流/非默认流工作仍被计入（timing.py:122-126 docstring 明示）。

## 设计决策

1. **量 GPU 时间而非墙钟**：排除 CPU 启动/Python 开销，这是「内核级基准」的本义；代价是必须解决「窗口内哪些活动属于用户」的归属问题——LCS+span 双指标是务实解。
2. **发现迭代模式**：不靠白名单/黑名单识别用户 kernel，而是「warmup 后看用户到底发了什么」——对任意方言/JIT 组合零先验。
3. **回滚不留半锁**：GPU 锁了 DRAM 没锁是最危险的中间态（时序漂移且难排查），失败路径显式 -rgc（clock_lock.py:130-131）。
4. **环境变量而非返回值传递锁状态**：锁发生在容器 entrypoint（root），消费在评测子进程（可能不同用户），env 是唯一稳定通道。
5. cuda_events 保留为 fallback：CUPTI 缓冲/句柄偶发不可用时仍有可对比的第二口径。

## 新人提示

- 调试计时先看 stderr：CUPTI 序列匹配失败会 raise「Expected kernel activity sequence not found at iteration N」（cupti_utils.py:179-182），九成是内核行为随迭代变化（如条件 launch）。
- 测前自检三件：`are_clocks_locked()`、`nvidia-smi --query-gpu=clocks.current.*`、allocator 是否被正确预热；timing_serial 标记的测试默认跳过，要 `-m timing_serial -n 0` 显式跑（tests/conftest.py:33-60）。
- 想换计迭代数：BenchmarkConfig 的 warmup_runs/iterations（benchmark_config.py:22-32）或 bench_config.json，不要改 timing.py 默认参。
- ShiftingMemoryPoolAllocator 有调用次数上限（io.py:683-687），cupti 路径 +1 就是给发现迭代预留的。
