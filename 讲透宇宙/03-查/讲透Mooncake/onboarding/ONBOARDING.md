# Mooncake 新人入门（ONBOARDING）

> 基线：图谱 9304 节点/14982 边/16 层导览 @commit 70c85c0d+467 条源码甄别笔记。路径相对仓根，缩写 te=mooncake-transfer-engine。

## 1. 项目定位与生态位

Mooncake 是月之暗面 Kimi 生产验证的 KVCache 中心化分离推理平台，FAST'25 最佳论文正主实现。核心命题：KVCache 不锁死在推理实例 HBM，而是可跨实例共享、可冷热分层的分布式存储——prefill/decode 分离（PD 分离）后高速搬运，多轮对话前缀不再重算。

生态位看 README.md 集成大事记（2024-06 起 40+ 条）：vLLM v0.31.0 官方 feature Mooncake Store、TensorRT-LLM KVCMv2 原生 connector、SGLang 用 TransferEngine 做 Kimi-K2 1T 权重 RDMA P2P 同步（53s→7.2s），LMDeploy/verl 等亦接入——三大推理引擎加 RL 生态全通，已是事实上的跨引擎 KVCache 基础设施。能力数字：RoCE 87/190 GB/s 聚合带宽、拓扑感知选路、多 NIC 聚合。

## 2. 总体架构与模块地图

- **mooncake-common**（L2 基座）：etcd/etcd_wrapper.go（1689 行 cgo 桥，元数据/HA 选主底座）；k8s-lease 同构；environment_variables.h 环境变量注册表。
- **mooncake-transfer-engine**（L3/L4，下称 TE）：L3=门面 API+multi_transport 选路+topology+transfer_metadata+shared_segment+拥塞控制；L4=20+ 传输后端。
- **tent**（L5/L6，在 te/tent/）：新一代声明式传输层（arXiv 2604.00368），见第 4 节。
- **mooncake-store**（L7-L11 C++ 线）：服务与元数据/内存分配/存储后端/HA/gflags，见第 5 节。
- **mooncake-store-rs**（L12 Rust 重写）：store-client（32 rpc）+runtime/route/metadata/core 四 crate+admin+PyO3。
- **mooncake-ep**（L13）：DeepEP 风格弹性专家并行（dispatch/combine JIT，IbgdaOps 替代 NCCL GIN）+Intel XPU 线。
- **mooncake-pg**（L13）：c10d 兼容 Process Group 集合通信（非 PostgreSQL，见第 8 节）。
- **mooncake-conductor**（L13）：PD 前缀调度——ZMQ 解码事件+前缀索引。
- **mooncake-reshard**（L15）：纯 Python 重分片（kv_cache/weight 两线）。
- **mooncake-integration**（L14）：pybind11 胶水（store_py.cpp 3603 行）；**mooncake-wheel**（L14）：PyPI 合并安装+联调代理。
- p2p-store/rl 周边；L16=scripts/CI/监控。

## 3. 核心数据流：PD 分离一次 KVCache 的搬运

1. **段注册**：te/src/shared_segment/shared_segment.cpp 两阶段 Create/Complete——mmap 后端（/dev/shm 与 hugetlbfs 2M/512M/1G）、FNV-1a 指纹、owner handle 预留窗口定长 blob（magic MCSS，上限 64TiB）。
2. **transfer_metadata 握手**：te/src/transfer_metadata.cpp（2146 行）管全局 SegmentDesc 注册表，etcd/HTTP/P2P 三后端（两个 Plugin 接口）；同版本不同内容拒绝；周期同步连续 2 轮失败判陈旧。
3. **选路与传输**：multi_transport.cpp 按 buffer 位置×协议从 20 种已装传输选路；topology.cpp 设备发现（sysfs/verbs+NUMA+HCA 亲和）；完成走 lock-free 链表+eventfd 批查。
4. **写入 Store**：real_client.cpp（9980 行）装配 TE/分配器；client_service.cpp（6167 行）PutOperation 三段状态机；对 Master 走 rpc_service.cpp 三段协商 Start→End→Revoke。
5. **Master 记账**：master_service.cpp（11763 行）副本生命周期+segment 分配（best-effort，副本跨 segment）+内存/DFS/NoF 三级驱逐。
6. **decode 取回**：BatchGet 读聚合+首选副本决策；local_hot_cache 16MB 热缓存命中免远端。

联调：wheel/mooncake/vllm_v1_proxy_server.py（轮询分发 prefiller/decoder 池）；conductor event_handler.cpp（1145 行）解码事件→PrefixCacheTable 变更。

## 4. 传输引擎深潜：multi_transport 选路矩阵与 tent

契约：te/include/transport/transport.h 的 Transport 抽象基类统一全部后端（Slice 密封位完成协议）。选路矩阵：multi_transport.cpp 按 buffer 位置与协议在 20 种传输中选。标准网络四件套——rdma_transport（一侧写 verbs）、rdma_twosided（两侧写，sender_credit.h 四类资源维度）、efa（AWS；仅 verbs 侧有 EFA 设备才拉 libfabric）、tcp（asio 兜底）。厂商互连后端是 TE 最有特色的部分：ascend_direct/nvlink/flagcx/kunpeng UB/MUSA/MACA 等；cuda_alike.h 十一分支把异构 GPU 统一成 CUDA 形状 API（enflame.h→燧原 tops*）。拥塞控制 adaptive_congestion_control/：无锁世代校验。

tent 新代际：33 个 tent_* 纯 C ABI；transfer_engine_impl.cpp（4235 行）为核心；transport_selector.cpp（639 行）策略匹配+探测+hint 重排；中枢 control_plane（1026 行）/qos_contract/admission_queue（535 行 QoS 准入+降级=背压核心闸门）/metastore；platform/ 七厂商抽象。transfer_engine.cpp/transfer_task.cpp 均 USE_TENT/#else 双分支（两线切换点）。

## 5. 存储引擎深潜：master 三职责/分配器族/多级后端/HA

master_service.cpp（11763 行）三职责：①元数据大脑——副本全生命周期+segment 分配；②治理——内存/DFS/NoF 三级驱逐、soft-pin（写时定期、读不续期）、租户配额 1024 分片；③HA——standby 恢复+batch OpLog+KV 事件。入口 master.cpp 90 gflags 三级装载；rpc_service.cpp 2162 行/115 方法。

分配器族：include/cachelib_memory_allocator/ 是 Meta cachelib vendored（MemoryAllocator.h L30-54 注释最佳导览）；allocator.cpp 三实现工厂选型；accelerator_registry 链接器锚点——一源码七厂商零适配接入。多级后端：storage_backend.cpp（6542 行）三族合一→NVMe-KV（io_uring/ioctl）、3FS（实验性）、S3/OSS/KVCS。

HA 热备：hot_standby_service.cpp（1378 行，快照→oplog 跟随→晋升三入口）+standby_state_machine.cpp（197 行转移矩阵）+leader coordinator 三选一（etcd/k8s lease/redis）。store-rs：redis_backend.rs 的 Lua 脚本单步原子分配 epoch；route crate 用 WRH 加权会合哈希。

## 6. 构建与开发流

CMake：根 CMakeLists（336 行）WITH_EP/PG/TE/STORE/STORE_RS 等开关+互斥校验（PG 依赖 TE、K8s Lease 与 etcd 二选一）；common.cmake 896 行函数库+option 矩阵。钉版坑：HIP dmabuf MR 定义必须放在真正编译 rdma_context.cpp 的目标上，聚合目标 PRIVATE 定义会被静默编译掉。

双后端 link-dlopen：mooncake-store/rust/src/store.rs 以 #[cfg] 二选一（OUT_DIR bindgen 产物或 ffi_dlopen，同名条目零改动）；shims! 宏签名互检。wheel 合并安装：python/CMakeLists.txt 混装策略；EP_PG_STAGING_DIR 先清空防陈旧产物泄入；wheel/mooncake/pg.py 的 _pg_jit 运行时 JIT。scripts e2e：scripts/e2e/scripts/controller.sh 用例插件化；MOONCAKE_STORE_BACKEND 切双后端共用 pytest 对拍；test_installation.sh 装前必败断言。

## 7. 源码导读路线（16 步 tour 精编）

- t01-t02 全景：README.md→根 CMakeLists→docker/mooncake.Dockerfile→common 的 etcd_wrapper.go/default_config.h。
- t03-t06 TE：transfer_engine.h/.cpp→multi_transport→topology→shared_segment+transfer_metadata+拥塞控制→标准后端四件套→厂商后端。读透一个后端的 endpoint/context 状态机，其余皆同骨架变体。
- t07-t09 tent：tent C ABI→transfer_engine_impl.cpp→selector/loader→运行时五件（segment_manager/control_plane/qos_contract/admission_queue/metastore）→rdma/endpoint.cpp（1471 行）+platform 分配器。
- t10-t14 store：master_service→rpc_service→store_c（30+ extern C）→real_client→client_service→allocator/cachelib→storage_backend→nvme_kv/hf3fs→HA 四件。
- t15-t16 生态：control_plane.proto→client/mod.rs→admin→store_py.cpp→vllm_v1_proxy_server.py→engine.pyi→三入口：mooncake_pg.h（版本化 config）、mooncake_ep_api.cuh（dispatch/combine 五入口带 active_ranks 掩码）、event_handler.cpp。

## 8. 新人陷阱与勘误清单（源码实证精选）

1. mooncake-pg 的 PG=Process Group（c10d 兼容集合通信库）非 PostgreSQL——望文生义第一坑。
2. .claude/skills/mooncake-ci-local/SKILL.md 的入口 scripts/run_ci_test.sh 全仓无匹配——文档领先代码；同目录 mooncake-api/SKILL.md 反而是最精确的符号级索引。
3. integration/conductor/conductor_py.cpp 引用的 conductor_client.h 仓内无实体（上游未分发）。
4. Rust include!() 架构：store-rs 的 builder.rs/cold_tier_state.rs 等被并入宿主模块共用作用域（import 由宿主提供）——找 use 必扑空；bindings.rs 为 OUT_DIR 生成物。
5. 条件编译是最大阅读陷阱：整文件 #ifdef（如 store/src/uring_file.cpp 整文件 USE_URING）；transfer_engine.cpp/transfer_task.cpp 均 USE_TENT/#else 双分支——grep 到的函数可能属你没编的臂。
6. cachelib_memory_allocator 是 Meta vendored（facebook 命名空间、fake_include/ 是 shim）——勿当原生代码改。
7. Lua 单槽前提：store-rs Redis 后端 keyspace.rs 所有键嵌 {prefix} hash-tag 锁同一 Cluster 槽——Lua 多键原子性硬前提。
8. te 的 transfer_metadata.h 的 mr_key_t 按 USE_EFA/USE_CXi 取 64/32 位；SegmentDesc 变更 buffers 后必须 rebuild 再发布。
9. topology 的 exclude_efa 剔除 AWS EFA NIC（SRD 用不了 RC QP），EFA 调用方不得设此过滤。
10. hugetlbfs SIGKILL 残留无清扫器需手动清；embedded_master.cpp 绑 port 0 由内核原子持有，先探测再绑定会竞态。
11. zcopy≠端到端零拷贝（store_kv_bench.md：Python 侧仍有一次拷贝）。
12. tent TPU README：设备指针是稳定 token 不可解引用；适配器只匹配基地址会把 HBM 误判宿主内存且 memcpy「成功」返回无关字节。
