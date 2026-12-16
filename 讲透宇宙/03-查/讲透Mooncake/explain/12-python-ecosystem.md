# 12 · Python 生态层：wheel 混装、structured store、集成胶水与 reshard

## ① 角色定位

Mooncake 的最终消费者是推理框架，而推理框架的世界语是 Python。生态层回答三个问题：**怎么装**（python/CMakeLists.txt 的 Phase 1 混装策略把四个子系统的 Python 面合并进同一个 PyPI 包）、**怎么用**（structured_object_store.py 把张量/分片/嵌套数据编码成可分片对象）、**怎么接**（mooncake-integration 的 pybind11 胶水把 C++ client 暴露给 vLLM/SGLang，reshard 包管权重重分片）。

先钉一个框架口径：**mooncake-integration/store/store_py.cpp（3603 行）是 pybind11**（L1 `#include <pybind11/gil.h>`、L29 `namespace py = pybind11`）——L576 起的 `MooncakeStorePyWrapper` 与 L2140 附近的 `MooncakeHostMemAllocatorPyWrapper` 都是 pybind11 包装类；PyO3 是另一条线（mooncake-store-rs 的 mooncake-store-py crate，python.rs 4359 行），两者并行服务 classic 与 rs 两个后端。把 store_py.cpp 称作 PyO3 是交接口径错误。

## ② 内部结构

**wheel 混装（python/CMakeLists.txt，46 行）**。这份小文件是包结构的权威：L15-17 注释钉版策略——"Phase 1 consumes unmigrated modules from their authoritative source locations. Nothing is copied into python/mooncake... These rules disappear subsystem by subsystem during Phase 2"。即：canonical 包在 `python/mooncake/`，尚未迁移的模块从各自权威位置（`mooncake-wheel/mooncake/`、`mooncake-reshard/python/`）直接 install 进同一安装目标 `mooncake`，不做源码拷贝。L18-25 把 mooncake-wheel 的 `*.py` 装进包（排除 `pg.py` 与 `__init__.py`）；L26-38 在 `WITH_PG` 时把 mooncake-pg 的 9 个源文件装进 `mooncake/_pg_jit` 目录供运行时 JIT；L40-46 把 reshard 包装进 `mooncake/reshard`；L9-13 编译 `_fast_copy` C 扩展（链 NumPy+Threads，`WITH_SOABI` 保证 ABI 名）。mooncake-wheel 侧自带 `vllm_v1_proxy_server.py`（vLLM 代理服务）与 `mooncake_connector_v1.py` 等。

**pg.py 运行时 JIT（mooncake-wheel/mooncake/pg.py）**。`_pg_jit` 的源码在安装后才编译：L80 定位 `Path(__file__).with_name("_pg_jit")`，L97 `_cache_root()` 做 .so 完整性缓存；多后端甄别贯穿——`MOONCAKE_EP_USE_MUSA`/`MOONCAKE_EP_USE_MACA` 环境变量分派（L33-42），MUSA 路径要求 torchada 先装映射（L47 注释与 L54 报错），MACA 从 `MACA_HOME/MACA_PATH` 找 SDK（L69）。效果：一个 wheel 覆盖 CUDA/MUSA/MACA 三硬件，按环境现场编译对应变体。

**structured_object_store.py（7528 行，全仓最大单文件）**。编码器递归决策叶子类型的消息系统，msgpack+numpy 混合负载（L25/L36 导入，L2661-2670 的 `msgpack_ragged` 编解码分支，L2870 `packb(use_bin_type=True, strict_types=True)`）。公共类型面恰好八个核心类：`BundleStore`（L63，Protocol 接口）、`BundleTransferPolicy`（L74）、`FieldSchema`（L83）、`RemoteBundleRef`（L96）、`StructuredObjectPayload`（L104）、`StructuredObjectResult`（L122）、`StructuredFieldLocation`（L130）、`MooncakeDataProtoRef`（L139）；其下是 `_TensorPayload/_MultiBufferPayload/_DirectCopyPayload` 等私有载荷形态与 `_PoolLeaseOwner` 池租约。全文件 158 函数 31 类——**8 是公共类口径**，31 是含私有载荷的全量口径。

**集成胶水（store_py.cpp）**。`MooncakeStorePyWrapper`（L576）是 1500 行巨类，方法按 命令×粒度(单/批)×目的地(host/cuda/into)×并行(tp) 正交展开，`impl` 后缀方法承载公共逻辑；GIL 用 pybind11/gil.h 手工释放，租约导出用 PyCapsule 惰性析构避免跨语言循环引用（buffer_pool.cpp）。L2140 的 `MooncakeHostMemAllocatorPyWrapper` 包装 ShmHelper。上层 `python/mooncake/async_store.py` 用 `__getattr__` 惰性协议生成 async_X 方法；`python/mooncake/store/__init__.py` 里 `_store/_store_rs` 是 wheel 内构建产物 .so（仓内无源码目标），`EngramStore` 走 `mooncake.engram` 单文件模块延迟加载。

**engram 单文件模块**。`python/mooncake/engram.py` 是纯 Python 门面，真正的嵌入计算在 `mooncake-store/src/engram/`（engram_local_cuda.cpp + .cu）——设备侧越界走 asm trap 而非返回错误，保证嵌入数据损坏即刻暴露。

**reshard python 线**。`mooncake-reshard/python/mooncake/reshard/` 管权重重分片：`transfer_engine/completion.py` 的 fence 模式（L233 `_batch_transfer_with_completion_fence`，L313 每个 engine identity 一个 quarantine owner）——批量传输带完成栅栏，未知终态的注册资源进隔离区直到重试到达终态（L45 docstring 钉版）；`registration.py` 的 handoff 模式把 pending 资源与活跃注册帧在管理器间显式交接。几何层 geometry.py 经典分层：1-D 区间、2-D 扫描线+线段树、高维暴力带预算。

## ③ 外部连接

- 向上：vLLM/SGLang 经 `mooncake_connector_v1.py`、`vllm_v1_proxy_server.py` 与 store_py 胶水接入；hicache e2e 用 `MOONCAKE_STORE_BACKEND` 环境变量在 classic/rs 两后端间 A/B 对拍。
- 向下：_fast_copy 依赖 Python3::NumPy；structured store 的 msgpack/numpy 是运行时依赖；pg.py 的 JIT 需要 torch cpp_extension 工具链在场。
- 横向：`python/mooncake/store/rs/store.py`（14616 行批次的主力）在原生 `_store_rs` 不可用时按版本给出可读错误；scripts/e2e 的 wheel 断言（本地 wheel 必须恰好 1 个）防止多硬件变体一起装进测试环境。

## ④ 数据流

以「vLLM prefill 节点把 KVCache 分片交给 decode 节点」为例：

1. 框架侧构造 `StructuredObjectPayload`：FieldSchema 声明各层形状，_TensorPayload 递归编码——连续数值走 numpy 直拷、嵌套异构走 msgpack、ragged 张量走 `msgpack_ragged`（L2661）。
2. `BundleTransferPolicy` 决定哪些字段随迁；对象经 store_py 的 put_tensor 系方法进入 RealClient（GIL 已释放），`impl` 方法完成缓冲注册与传输提交。
3. decode 侧 get_into 系列把数据读进预分配张量（_DirectCopyPayload 路径零中转）。
4. 模型权重视图变更走 reshard：planner 生成 shard 区间表（`calculate_strided_shard_ranges` 处理 split_dim>0 的非连续布局），`_batch_transfer_with_completion_fence` 提交批量传输；中途失败时票据与注册资源进 quarantine，重试到终态才释放。
5. MoE 通信路径上，框架 import mooncake.pg 时才触发 JIT：_cache_root 查 .so 缓存，miss 则 nvcc/torchada 编译 _pg_jit 源码，MUSA/MACA 按环境分派。

## ⑤ 设计决策

- **Phase 1 混装而非一次性合并**：四个子系统（canonical/wheel/reshard/pg）的 Python 面各有权威位置，先按 install 规则合并、迁移完成一条删一条规则——比大爆炸式目录重组低风险，代价是包内容=多目录之和这种"分布式事实"需要 CMake 文件当唯一地图。
- **运行时 JIT 换单 wheel**：三硬件变体若各出 wheel，版本矩阵爆炸；JIT 代价是首次 import 慢（有 .so 缓存）与编译工具链成为运行时依赖——对推理集群（有 nvcc）是合理取舍。
- **Protocol 而非基类**（BundleStore）：structcap 公共面用 `Protocol`（L63）定义，实现方无需继承——C++ 后端、纯内存后端、测试替身各自满足鸭子面即可。
- **fence+quarantine 的显式终态机**：传输失败后资源不立刻释放（可能仍在途），隔离到重试给出终态——比超时即弃安全，比永不释放务实。
- **PyCapsule 惰性析构**：Python 租约对象与 C++ 缓冲的跨语言生命周期用 capsule 析构回调缝合，避免 Python GC 时机不确定性直接作用在 C++ 资源上。
- **asm trap 而非错误码**（engram CUDA 侧）：嵌入索引越界静默返回错值会污染下游所有检索，硬崩把故障拉到发生点。

## ⑥ 新人提示

1. 找"包装里到底有什么"只看 python/CMakeLists.txt（46 行）——Phase 1 期间 `pip show -f mooncake` 的文件列表是四条 install 规则的并集，源码树里没有单一目录对应它。
2. store_py.cpp 是 pybind11、store-rs 的 python.rs 是 PyO3——排查 Python 可见性问题时先确认自己在哪条线上，两者的 GIL 语义不同（前者手工 gil.h 释放，后者 run_without_gil/allow_threads_ungil）。
3. structured_object_store.py 的 8/31 类两个口径别混用：对外文档写 8（公共面），内部盘点写 31（含私有载荷）；新增公共类要同步 BundleStore 协议的消费方。
4. pg.py 首次 import 慢是 JIT 在编译不是死机；`_cache_root` 的 .so 缓存按源码指纹失效，升级 torch 版本后缓存会整体重建。
5. reshard 的 quarantine 资源在 metric 上表现为"注册数不降"——先查是否有未到终态的隔离区，别急着怀疑泄漏。
6. e2e 环境永远只放一个 wheel（get_whl 有 =1 断言）：多硬件变体混装时 `_store/_store_rs` 的符号解析会命中错误变体，报错位置离根因很远。
