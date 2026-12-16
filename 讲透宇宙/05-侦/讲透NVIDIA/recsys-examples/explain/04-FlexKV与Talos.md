# 04 · recsys_kvcache_manager 与 Talos：KV 分层 + 调优 Agent

## 角色定位

两个互补的"推理期基础设施"库：**recsys_kvcache_manager**（L06，50 文件）解决生成式推荐推理的**用户级 KV 缓存复用**——KV 放 GPU、主机 pinned 还是 FlexKV 分层存储（README.md:16）；**talos**（L07，52 文件）是**agent 驱动的 PyTorch 端到端自动优化框架**（README.md:20：DIN/DIEN/HSTU/OneRec 实测 2.22×–3.29× 加速）。一个管运行时的数据驻留，一个管开发时的性能迭代。

## 内部结构

**KV 分层四层**：用户门面 `kvcache_manager.py:27`（`KVCacheManager` 17 方法，纯委托）；后端契约 `kvcache_backend.py`（87 行）与默认实现 `default_kvcache_backend.py:21`（GPU/主机协调，FlexKV/native 惰性加载，370 行）；三存储后端——GPU 池 `gpu_kvcache_manager.py:25`（`DeviceKVCache` 槽位分配）+ C++ 实现 `src/gpu_kvcache_manager_impl.cpp`（645 行，allocate 175 行/offload 页获取/释放/撤销与逐出三路，`:125` evict）、原生主机 `native_host_kvcache_manager.py:32`（pinned 内存 `NativeHostKVStorage`，257 行）、**FlexKV `flex_kvcache_manager.py:99`（`FlexKVStorage`，690 行）`:75` 定义运行时布局 [layer, block, kv, token, head, dim] 与 onload/offload 句柄**；C++ 侧 `src/torch_binding/`（flexkv_cpp_client.h 双协议说明：同 socket 上 Python KVDPClient 仍用 pickle）。**torch.export 兼容层** `fake_kvcache_manager_ops.py`（328 行 shape-only shim：`_register_fake`/`:61` `_new_dynamic_size`）——保算子 schema 供 AOTI 导出。配置 `kvcache_config.py:65`（页数/页大小/offload 块尺寸）+ YAML 装载 `kvcache_runtime_config.py`。

**talos 三件**：优化循环（`README.md:6-12`："profiles the real run, reads the traces, rewrites the hot spots, and verifies every change end to end……Nothing is guessed. Every kept change has a profiler-off before/after number"）；技能族（`README.md:55-58`：`torch-optimize` 主循环/nsys 时间线/ncu 单内核/profile-query CLI，共 34 技能件）；**veloq 观测器**——`corelib/talos/setup.py:16-32`（`BuildWithVeloq` 构建钩子从 veloq GitHub Releases 下载二进制+技能 tarball，`:26` 明言与 veloq 官方 install.sh 同源，sha256 锁定）+ `skills/compile_observer.py`（38 行装包即预编译 C++ observer）+ `skills/__init__.py`（219 行 `python -m talos` 入口）。分析器 `torch_perf_analysis/python/profiler.py`（464 行模块钩子+NVTX）与 `correlate.py`（863 行 parquet 每流 GPU 时间线：分桶利用率/内核分类/融合候选/暴露空闲）。被测负载内置：`examples/hstu/`（model.py 148 行紧凑 HSTU）与 `examples/onerec/`（model.py 274 行带价值头 SID 生成器 + KuaiRand 数据 440 行）。

## 外部连接

KV 侧：上游 HSTU 推理线（`inference/benchmark/inference_benchmark_flexkv.py` 742 行三缓存层命中基准，`:187` SSD 场景；AOTI 线 `inference_aoti/kvcache_runtime_config.py` 的 IPC socket 与 FlexKV 附加配置）；子模块 FlexKV（`third_party/FlexKV`，.gitmodules:9-11）。talos 侧：输出面向任意 coding agent（README.md:20 明文 Claude Code/Codex），安装期 `install_skills.py`（86 行）把技能符号链到 `.<agent>/skills/` 支持多 agent；测试设施 `test/breakdown_1/test_flexkv_profiler.py`（581 行 NVTX 三步剖析测量台）。

## 数据流

KV 层一次 offload：GPU 池页被逐出候选（`gpu_kvcache_manager_impl.cpp` 的 evict/页三路）→ gather_scatter 内核搬运到主机（native pinned 或 FlexKV 客户端）→ FlexKV 按 [layer,block,kv,token,head,dim] 布局写分层介质 → 用户重访时 onboard 反向搬运；AOTI 导出期间 fake 算子以 dynamic size 走 shape 推导，运行时真算子接管。talos 循环：用户给"怎么跑"（train.py）→ profiler 采 nsys/ncu → correlate 定位热点与融合候选 → agent 重写代码 → 数值正确性+前后 profiler 数字验证 → 保留或回滚，迭代至收益耗尽。

## 设计决策

1. **门面-后端-存储三级解耦**：KVCacheManager 零逻辑纯转发，后端可换（FlexKV/native 惰性加载），存储布局显式声明在 Python（flex_kvcache_manager.py:75）而非藏在 C++。
2. **export 兼容靠 fake 层而非条件分支**：fake_kvcache_manager_ops 独立文件维护 schema，真实实现零污染（README.md:30）。
3. **talos 的"无猜测"原则**：每个保留的变更都要有 profiler-off 的前后数字（README.md:12）——把性能工程变成可审计的 agent 工作流。
4. **观测器二进制外置**：veloq 二进制不进仓、构建期下载+sha256 锁定（corelib/talos/setup.py:26）——仓体瘦身且版本可钉。

## 新人提示

KV 层从 `kvcache_manager.py` 门面方法名读 API 面，再进 default backend 看协调逻辑；FlexKV 行为验证跑 `test/test_flexkv.py`（798 行五阶段）。talos 用法读 `README.md` 的循环图与 hstu 示例 `user_guide.md`（48 行：工作目录/启停/聚焦方向）；想看 agent 实际怎么优化就读 `skills/torch_optimize/SKILL.md`（138 行技能卡：大局/角色/工作流/流程/目标）。
