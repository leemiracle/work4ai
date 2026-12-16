# 08 Device/Context/Gid：设备发现、verbs 上下文与 128 位寻址

> 对象：`src/device.rs`（245 行，设备枚举与 node GUID）、`src/context.rs`（240 行，verbs 上下文）、`src/gid.rs`（122 行，port 级 GID 封装）。三者构成"找到设备→打开设备→拿到地址"的资源栈底座。

## ① 角色定位

这三个文件是 async-rdma 与内核 verbs 的第一接触面。`DeviceList::available()`（device.rs:54）是全库唯一暴露设备枚举的 pub API（examples/devices.rs 演示用法），`Context::open`（context.rs:58）把选中的设备升级为 verbs 上下文并一次性抓全 port 属性、GID、设备能力三份元数据，`Gid` 则是被 serde 化塞进 `QueuePairEndpoint` 走带外握手的核心寻址字段。它们与 07 篇的 PD 同属"建链层"：每条 Rdma 连接有且只有一次 `Context::open`（经 `RdmaBuilder` → `Rdma::new`，lib.rs:1273 一带），之后所有 CQ/PD/QP 都是 Context 的派生。

命名陷阱先行澄清：**`Device::guid`（device.rs:140，64 位 `__be64`）是整张网卡（node）的 GUID，`Gid`（gid.rs:13，128 位）是 port 级、含子网前缀的 RoCE 寻址标识，两者只是名字像，语义与用途完全不同**——前者仅用于展示/识别设备，后者才参与建链。

## ② 内部结构

**device.rs** 三件套。`DeviceList`（device.rs:19）持 `NonNull<Device>` 数组头与长度，`available()` 调 `ibv_get_device_list` 后立刻用 `guard_on_unwind`（device.rs:66）挂上 `ibv_free_device_list` 兜底——若后续代码 panic 也不泄漏设备列表；`Deref for [Device]`（device.rs:96）让它能直接迭代/索引。`Device` 是 `#[repr(transparent)]` 指针包装（device.rs:34），提供 `c_name()`（CStr，device.rs:121）、`name()`（&str，non-utf8 直接 panic，device.rs:132-135）、`guid()`（device.rs:140）。`Guid` 的 hex 格式化经自由函数 `guid_to_hex`（device.rs:183-200），其中两处 `unwrap_unchecked` 各带一段 SAFETY 论证（hex 输出必为 ASCII 故必是合法 UTF-8）——库内少见的"为零成本格式化写 unsafe 证明"的例子。device.rs:70-73 还有一段 `size_of::<c_int>() >= size_of::<usize>()` 的溢出防御断言，在主流 64 位平台（c_int=4 < usize=8）是死分支，属可移植性保险。

**context.rs** 的 `Context` 四字段（context.rs:21-32）：`inner_ctx`（ibv_context 指针）、`inner_port_attr`（lid/active_mtu 等端口属性）、`gid` 与 `dev_attr`（getset 派生 pub getter，context.rs:27-31）。核心 `open()`（context.rs:58-115）是五连 FFI：① `DeviceList::available`，失败时 `log_ret` 附注 "check if the module ib_uverbs is loaded"（context.rs:61）——这是无 RDMA 硬件/驱动未装时最常见的报错出口；② 选设备——按名 `find`，或 None 时取列表**最后一个**（context.rs:67，注释 "choose the most recently added rdma device as default"：多网卡机器上"最新插入的"优先，与直觉的"第一个"相反）；找不到统一映射 `ErrorKind::NotFound`（context.rs:69）；③ `ibv_open_device`；④ `ibv_query_gid` 查指定 port+gid_index 的 GID（context.rs:83）；⑤ `___ibv_query_port` 与 `ibv_query_device` 抓端口与设备能力（context.rs:95/103，注意前者是 rdma_sys 里带三下划线的内部符号名）。`get_async_fd()`（context.rs:149-164）直接解引用 `(*self.as_ptr()).async_fd` 读设备异步事件 fd，fcntl 置 O_NONBLOCK 后包进 tokio `AsyncFd<RawFd>`——ibv_event_listener（09 篇）的事件循环靠它驱动。`get_active_mtu`（context.rs:143-146）被 `#[allow(dead_code)]` 压住，TODO 自供认："provide related pub API to choose mtu"——MTU 选择是尚未兑现的接口。

**gid.rs** 的 `Gid` 是 `#[repr(transparent)] ibv_gid`（gid.rs:13），核心访问器 `subnet_prefix()`（gid.rs:34）与 `interface_id()`（gid.rs:40）各返回 u64，经 `u64::from_be` 转主机序。**勘误**：两处文档注释写 "First 32 bits"/"Last 32 bits"（gid.rs:31-32/39-40），实际各为 64 位（GID 128 = 前缀 64 + 接口 64，注释把位数抄错）。`Serialize` 走 `[u8;16]` 裸字节（gid.rs:102），源码留 FIXME "bytes format or struct format?"（gid.rs:101）——这是带外握手 wire format 的稳定性隐患：未来若改成 struct 格式将破坏新旧版本互操作。文件尾部 `repr_check` 测试（gid.rs:116-121）断言与 ibv_gid 的 size/align 全等，是 transparent 保证的回归锚。

## ③ 外部连接

- **DeviceList**：pub API，examples/devices.rs 全量枚举打印；Context::open 是库内唯一消费者。
- **Context** 派生四类资源：`create_event_channel`（context.rs:118）、`create_completion_queue`（context.rs:123）、`create_protection_domain`（context.rs:133），加 `get_async_fd` 喂给 IbvEventListener（agent.rs:113 创建）。`dev_attr` getter 被 `check_dev_qp_cap` 消费（07 篇，QP 能力前置校验）；`get_lid()`（context.rs:138）进 endpoint 握手。
- **Gid**：serde 化进 `QueuePairEndpoint`（queue_pair.rs，TCP/cm 交换的正是它）；`set_gid_index`（lib.rs 默认建议显式设，gid 0=ipv6、1=ipv4）决定 `ibv_query_gid` 查哪条表项。`check_dev_cap`（context.rs:168-184）是给 QP cap 与 GID 无关的通用能力校验函数，任何"请求值 vs 设备上限"场景可复用。
- **Context 的 Send/Sync**（context.rs:197-199）是 unsafe 手写断言——ibv_context 的线程安全性由 verbs 库契约保证。

## ④ 数据流

建链期的元数据流是单向扇出：

```
ibv_get_device_list ──→ DeviceList ──选一个──→ Device
                                            │ ibv_open_device
                                            ▼
                              Context ──┬─ ibv_query_gid ──→ Gid ──→ endpoint 握手
                                        ├─ ibv_query_port ──→ port_attr ──→ get_lid() ──→ endpoint
                                        └─ ibv_query_device ─→ dev_attr ──→ QP cap 校验
```

运行期 Context 只读不写（元数据在 open 时一次性抓全），唯一的动态出口是 `get_async_fd`——每次 Agent 启动时读一次 fd（context.rs:151），之后的异步事件轮询不再过 Context。注意 `dev_attr` 的消费链是"校验期"一次性：QP 深度、max_sge 等在 `create_qp` 时对照（protection_domain.rs:53），运行期 post 撞上限不会再查它。

测试侧（context.rs:201-239）有个有趣的测试工具：`rdma_dev()`（context.rs:207-223）用 `sh -c "rdma link"` 拿系统第一个 RDMA 设备名——测试 test1/test2/test3（context.rs:225-238）分别验证指定设备成功、空名 NotFound、默认设备成功，依赖真实硬件，CI 无 RDMA 环境时跳不过（是 `#[test]` 不是 `#[ignore]`）。

## ⑤ 设计决策

- **元数据一次性抓全 vs 按需查询**：open 时连发 query_port/query_device，把 FFI 结果缓存在结构体内。verbs 的 query 调用有用户态-内核态拷贝成本，缓存换来了 `get_lid()`/cap 校验的零开销——代价是 SM 改 LID 等动态变化感知不到（好在 IbvEventListener 的 IBV_EVENT_LID_CHANGE 事件可提示，09 篇）。
- **默认设备取最后一个而非第一个**（context.rs:67）：注释明示"most recently added"。容器/热插拔场景下后加入的设备更可能是用户想用的，但这也意味着多 RoCE 网卡机器上不设 `set_dev` 的行为依赖枚举顺序——**生产环境永远显式指定设备名**。
- **Gid 手写 PartialEq 而非 derive**（gid.rs:56-61）：ibv_gid 是 union（raw/global 两种视图），derive 会比较 padding，手写经 as_raw 保证 16 字节全等。
- **Guid 的 from_bytes 用 native 序**（device.rs:163）：`u64::from_ne_bytes` 配合 `__be64` 的 transparent 表示，as_bytes 再 cast 回去（device.rs:171）保持往返一致——对外永远以 hex 字符串展示（`Guid({:x})`，device.rs:178），回避端序解释权。
- **错误信息带运维提示**：context.rs:61 的 "check if the module ib_uverbs is loaded" 是全库唯一一条主动教用户排障的 errno 附加说明。

## ⑥ 新人提示

1. 跑 examples 前先 `rdma link` 或 `ibv_devices` 确认设备名；`DeviceList::available()` 返回空列表（len=0）时 `Context::open` 的 `.get(len-1)` 经 `saturating_sub` 安全返回 None→NotFound，不会 panic（context.rs:67-69）。
2. gid_index 选错是最常见的静默故障：SoftRoCE 上 index 1（ipv4）与物理卡的默认 index 不一致，握手两端 gid 类型不匹配会卡在 RTR——组1 已钉"永远显式 set_port_num+set_gid_index"。
3. `Gid` 的 Debug 输出是 16 字节数组视图（gid.rs:52），要人读形式用 `format!("{:x}", dev.guid())` 那样的 hex；写日志时注意区分 Gid（port）与 Guid（node）。
4. Context 没有公开构造"共享同一 ctx 的多 QP"的入口——克隆路径 `clone_attr` 直接复用 `Arc<Context>`，新设备必须新建整个 Rdma 栈。
5. serde 化 Gid 的 wire format（16 字节小端）目前无版本协商，跨版本部署若报握手解析失败，先查两端的 gid.rs Serialize 是否同版（FIXME 悬而未决）。
