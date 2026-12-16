# 11 · 元数据与调度线：插件族、conductor、topology 与租约

## ① 角色定位

传输引擎与存储服务都需要一个"全局真源"：谁在线（agent/endpoint 注册）、段在哪个节点（segment 元数据）、前缀缓存在哪命中（prefix index）。本篇串起四条支撑线：

1. **transfer_metadata 插件族**：TransferEngine 的元数据访问抽象，Redis/HTTP/etcd 三实现按编译宏装填，外加一个 Socket 握手插件。
2. **mooncake-conductor**：prefix-cache 调度服务，C++ 核心 + Rust/Python 客户端双语言面。
3. **topology.h**：NIC 发现的拓扑层，含 EFA 特判。
4. **k8s-lease / etcd wrapper**：Go 侧的 cgo 桥，把租约选主与 etcd 客户端暴露给 C++ 消费者。

这条线的共同性格：都不在数据热路径上，但对一致性极其敏感——元数据错了，数据面全军覆没。

## ② 内部结构

**插件族（transfer_metadata_plugin.cpp，1639 行）**。四个插件类在条件编译里各就各位：`RedisStoragePlugin : public MetadataStoragePlugin`（L71，实现体 L70-318）、`HTTPStoragePlugin`（L321，体 L320-589）、`EtcdStoragePlugin` 双形态（L593 新版 / L666 `USE_ETCD_LEGACY` 旧版，体 L591-770）——三类都是 `MetadataStoragePlugin`。第四个容易误归类的：`SocketHandShakePlugin : public HandShakePlugin`（L865）——它**不是元数据插件**，是 P2P 握手插件，负责监听 socket（L914 `socket()`，L948 bind）完成端点交换；任务口径里"redis/http/socket 四插件"实为"三存储插件 + 一握手插件"两个族。ETCD 的双重实现根因在依赖形态：新版走 Go c-shared 库（libetcd_wrapper.h 构建期生成），旧版链接 C++ etcd 库。

**etcd Go wrapper（etcd_wrapper.go，1689 行）**。cgo 导出面：`//export` 标注的函数共 **36 个**（NewEtcdClient L314、EtcdPutWrapper L366 等——交接口径的"53 函数"是把 TLS/endpoint 解析等内部 helper 也计入的全函数数）。三个工程细节值得钉版：其一，错误经 `errMsg **C.char` 出参回传（L337 起 `*errMsg = C.CString(...)`），Go 侧错误码 + C 字符串双轨；其二，环境变量读取绕过 Go runtime——`getenvViaLibc`（L160-166）直接读 libc 的 `environ`，注释说明动机：cgo 进程里 Go 的 env 视图可能与宿主 C++ 侧不一致，统一从 libc 读保证两侧看到同一份；其三，watch 回调一律经 `call_watch_cb` 蹦床（L21）从 Go 栈跳回 C 函数指针，Go 客户端是进程级全局，TLS 变更须经 Reset 通道热切换。TLS 配置族（loadEtcdTLSConfigSpecFromEnv L176 / validateEtcdTLSFiles L201 / buildEtcdTLSConfig L221）按 spec→validate→build 三段组织。

**conductor**。C++ 核心提供 prefix 索引与 ZMQ 事件面；Rust 侧 `mooncake-conductor/rust/src/lib.rs`（51 行）是薄门面：`pub mod client/error/types` + `mod ffi`（L40-43），re-export 共 16 个名字——`ConductorClient`、`ConductorError` 两个类型 + types 里 14 个数据类型（CacheHit/ClientConfig/ContextView/GlobalView/HashProfile/HashProfileConfig/HealthStatus/PublisherKind/QueryRequest/QueryResult/RankMatch/RegisterResult/ServiceConfig/ServiceInfo，L47-51）。crate 文档（L17-20）钉版定位：prefix-cache 命中查询、服务注册、全局视图，API 镜像 Python `mooncake.conductor.ConductorClient`，错误码转 `ConductorError` 而非整数。静态链接 `libconductor_cpp_core`（L37）；`client.rs`（350 行）所有调用经 `ffi::` 裸接口并 `check()` 把错误码转 ConductorError。C++ 客户端侧 `conductor_c.h` 有错误码双枚举（通用 -1/-600/-900/-901 + conductor 专属 -2000/-2001）。注意一处悬空：`mooncake-integration/conductor/conductor_py.cpp` 引用的 `conductor/client/conductor_client.h` 在仓内无实体（上游未随仓分发），对应目标不参与默认构建。

**topology.h（177 行）**。NIC 发现接口 `discover()` 的 `exclude_efa` 参数（L83，默认 false）语义由 L79-81 注释钉死：AWS EFA NIC 也是 verbs 设备，但只暴露 SRD，RDMA transport 的 RC QP 用不了——所以 RDMA 自动发现路径设 true 剔除它们，而 EFA transport 的调用方**不得**设置该过滤（它要的就是 EFA）。配套行为（topology.cpp）：仅当 verbs 侧存在 EFA 设备才初始化 libfabric 且保 NIC 索引稳定，纯 RDMA 进程永不拉 libfabric。

**k8s-lease（k8s_lease_wrapper.go，549 行）**。cgo 双向边界：Go 侧 `C.CString` 分配出参、`//export` 五件套 K8sLeaseInit（L222）/RunElection（L231）/WaitElected（L250）/WaitLost（L286）等；C 侧回调经 `call_holder_change_cb` 蹦床（L13）调回 C++。全局 map+mutex 管理 election/watch 状态，回调内手动 `C.free` 防 C 侧泄漏。选主语义三段：Init 建客户端、RunElection 发起竞选、WaitElected 阻塞等当选（输了/超时各有明确 errMsg）。

## ③ 外部连接

- 向上：TransferEngine 初始化时按 `metadata_server` scheme 选插件；conductor 的 Python/Rust 客户端被 vLLM/SGLang 集成层消费（SGLang 的 int64 哈希在 msg_decoder 里按位重解释为 uint64 保持高位兼容）。
- 向下：Redis 插件连 hiredis/redis-plus-plus；HTTP 插件用 libcurl；etcd 经 Go clientv3；k8s-lease 经 client-go；conductor ZMQ 面（序列号协议：多帧消息首帧 topic、次帧 8 字节大端序号，恢复缓冲按消息数与字节数双上限）。
- 横向：mooncake-store 的 HA 选主复用同款 redis/k8s leader coordinator；`master.cpp` 的 gflags+DefaultConfig 双轨配置与 `run_tests.sh` 的 kv lease ttl=500 一致性约束都在这条线的消费端。

## ④ 数据流

以一次「引擎启动→段注册→prefix 查询→选主」为例：

1. TransferEngine 解析 metadata 地址，scheme 决定装哪个 StoragePlugin；etcd 路径下 NewEtcdClient 解析 endpoints、按需构建 TLS（getenvViaLibc 读的 CA/cert/key 路径）。
2. 段注册走插件写 Put；etcd watch 的事件经 call_watch_cb 蹦床回调到 C++ watch 线程。
3. topology discover() 在 NIC 枚举时剔除 EFA（RDMA 路径），NIC 索引稳定后传给 transport 层建 QP。
4. 推理侧 ConductorClient.query(QueryRequest) → ffi → C++ conductor：prefix 索引按 pickle 协议 2 手写编码器复现 Python 端字节流（与 vLLM/SGLang 上游逐位对齐是硬约束）→ 命中列表经 QueryResult 返回，`hits` 里是 instance_id → longest_matched。
5. master HA：K8sLeaseInit→RunElection 竞选 holder，当选回调 call_holder_change_cb 通知 C++ 侧接管；租约丢失走 WaitLost 分支触发降级。

## ⑤ 设计决策

- **插件接口而非统一协议**：元数据后端差异大（etcd watch vs Redis pubsub vs HTTP 轮询），统一协议必然削平到最小公分母；插件按能力各自实现，条件编译保证未启用的后端零代码进二进制。
- **Go 做 etcd/k8s 客户端再 cgo 桥回 C++**：clientv3 与 client-go 是各自生态里最成熟的客户端，C++ 重写是数月级工作；代价是双运行时（GC 线程进服务进程）与回调蹦床的全部纪律。
- **蹦床 + errMsg 出参**：cgo 不能直接持 C 函数指针跨调用，蹦床函数是唯一合法通道；错误不靠返回值嵌套传递而是出参 C 字符串，调用方 `free` 时机清晰。
- **exclude_efa 的默认关闭**：把"谁需要过滤"的决定权给调用方而非拓扑层自己判断——因为 EFA transport 的存在性拓扑层无法预知，双向误判都比显式参数贵。
- **conductor 的哈希逐位对齐**：Python 端 hash 的字节流是事实标准，C++ 侧手写 pickle 编码器复现而非引入 pickle 依赖——差一个字节就是全量 miss。
- **ZMQ 序列号 + 双上限恢复缓冲**：事件流允许短暂断连，重连后按序列号 gap 检测丢失（dropped_events/gap_count 原子计数），缓冲上限防订阅者卡死拖垮 broker。

## ⑥ 新人提示

1. 改 transfer_metadata_plugin.cpp 时注意三类存储插件在 `#ifdef` 内、tree-sitter/IDE 常给零提取假阴性——以 grep 行号为准（本篇全部锚已核实）。
2. etcd wrapper 的环境变量必须两侧一致：C++ 侧 setenv 后 Go 侧要经 getenvViaLibc 才能读到（绕过 Go runtime 缓存是特性不是 bug）。
3. conductor_py.cpp 的 conductor_client.h 悬空 include 是已知状态——本地构建请确认 conductor_cpp_core 目标来自上游分发，别在仓内找这个头。
4. EFA 环境调试：discover 报 NIC 数比预期少，先查是不是 RDMA 路径把 EFA 剔了（exclude_efa=true 是默认 RDMA 行为）；反过来 EFA transport 拿不到设备就是有人误设了过滤。
5. k8s-lease 的回调里不要做重活——蹦床在持锁状态下执行，回调慢会拖住整个 election 状态机；重活投队列异步做。
6. conductor 的 Rust/Python 客户端是同一 C++ 核心的两面皮，加 API 时三处同步改（conductor_c.h、rust types、Python mooncake.conductor），漏一处就是版本漂移的起点。
