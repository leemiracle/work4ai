# 02 · device / pd / cq——verbs 资源三件套

> 文件：`include/rdmapp/device.h`（138 行）+ `src/device.cc`（182 行）、`include/rdmapp/pd.h`（61 行）+ `src/pd.cc`（43 行）、`include/rdmapp/cq.h`（71 行）+ `src/cq.cc`（52 行）。

## ① 角色定位

这三个类是 rdmapp 的"verbs 资源创建层"：**device** 打开 RDMA 网卡并缓存端口/GID/能力，**pd**（Protection Domain，保护域）在其上划出隔离域并生产内存注册，**cq**（Completion Queue，完成队列）承接所有 QP 操作的完成事件。README quick example 的前三件就是它们（README.md:19-21）：

```cpp
auto device = std::make_shared<rdmapp::device>(0, 1);  // 0 号设备、1 号端口
auto pd = std::make_shared<rdmapp::pd>(device);
auto cq = std::make_shared<rdmapp::cq>(device);        // 默认 128 CQE
```

它们自身不做 I/O——cq 只提供 poll 原语，轮询循环在 cq_poller（第 06 篇）。三件套是所有权链的根：device←pd←(mr/qp/srq)、device←cq←cq_poller，全 shared_ptr。

## ② 内部结构

**device_list（device.h:17-47）**：`ibv_get_device_list` 的 RAII 包装。构造发现 0 台设备直接抛 `runtime_error`（device.cc:20-23）；析构 `ibv_free_device_list`（device.cc:28-32）。内嵌一个 forward_iterator（device.h:22-40，实现 device.cc:34-63），让"按名字找设备"能写 range-for（device.cc:111-116）。`at(i)` 越界抛 `out_of_range`（device.cc:67-72）。

**device（device.h:53-135）**：成员六件——`ibv_device*`、`ibv_context*`（后续一切 verb 调用的第一参数）、`ibv_port_attr`、`ibv_device_attr_ex`、`ibv_gid`、`gid_index_`+`port_num_`（device.h:54-61）。核心是私有 `open_device`（device.cc:74-101）四连：`ibv_open_device`（77）→`ibv_query_port`（79）→`ibv_query_device_ex`（82）→`ibv_query_gid`（86）。**gid_index_ 硬编码 0**（device.cc:85）——多 GID 环境（RoCE 多 VLAN）想换 GID 得改这里，接口未暴露选择参数。三个构造重载分别收设备指针（device.cc:103-106）、名字（108-118）、编号（120-131）。查询：`lid()`（device.cc:135）、`gid()`（137-141）、原子能力两问（143-149，都只看 `atomic_cap != IBV_ATOMIC_NONE`，不细分两种原子）、静态 `gid_hex_string`（153-163）。析构 `ibv_close_device`（165-179）。

**pd（pd.h:20-58）**：最薄的一层。继承 `noncopyable + enable_shared_from_this`（pd.h:20），成员只有 `shared_ptr<device>` 与 `ibv_pd*`（pd.h:21-22）。构造 `ibv_alloc_pd(device_->ctx_)`（pd.cc:18），析构 `ibv_dealloc_pd`（pd.cc:35）。唯一工厂方法 `reg_mr(addr, length, flags)`（pd.cc:25-29）：`ibv_reg_mr` 后立刻包成 `local_mr(this->shared_from_this(), mr)`（pd.cc:28）——**返回值自带 pd 的 shared_ptr 引用**，MR 生命周期内 pd 必然活着。flags 默认四权全开：LOCAL_WRITE|REMOTE_WRITE|REMOTE_READ|REMOTE_ATOMIC（pd.h:50-52）。

**cq（cq.h:22-69）**：成员 `shared_ptr<device>` + `ibv_cq*`（cq.h:23-24）。构造 `ibv_create_cq(ctx, nr_cqe, this, nullptr, 0)`（cq.cc:20）——第三参把 `this` 塞进 cq_context（全库无 `ibv_get_cq_event` 消费，预留位），completion channel 传 nullptr（走轮询而非事件通知）。poll **四种重载**：单条 `poll(wc&)`（cq.cc:25-34）、`poll(vector&)`（cq.cc:36-38 转调模板）、模板 `poll(It, count)`（cq.h:58-64 直调 `ibv_poll_cq`，rc<0 抛异常）、`poll(array<N>&)`（cq.h:65-67）。析构 `ibv_destroy_cq`（cq.cc:45）。

## ③ 外部连接

- **向下**：三件套是 verbs 动态库（CMakeLists.txt:56 链 ibverbs）的入口层，所有 `ibv_*` 调用在这三个 .cc 与 qp/srq/mr 的 .cc 里。
- **所有权链**：pd/cq 构造收 `shared_ptr<device>` 存成员（pd.cc:17、cq.cc:18-19），qp 持 pd/recv_cq/send_cq/srq（qp.h:58-61），local_mr 持 pd（mr.h:36）——一根 shared_ptr 链保证"verb 在飞时整条资源都活着"。
- **friend 私有通道**：device 给 pd/cq/qp/srq 开 friend（device.h:62-65），pd 给 qp/srq 开（pd.h:23-24），cq 给 qp 开（cq.h:25）。qp.cc 直接摸 `pd_->pd_`、`recv_cq_->cq_`、`pd_->device_->gid_index_`（qp.cc:81-82/139）等裸句柄——内部零开销，外部不可见。
- **被消费**：cq 的批量 poll 被 cq_poller::worker 每轮调用（cq_poller.cc:31）；device 的 lid()/gid() 被 qp::serialize 用于建链（qp.cc:68/72）；原子能力两问被 qp 的 assert 前置校验（qp.cc:377/385）。

## ④ 数据流

**初始化流**（每进程一次）：`ibv_get_device_list` → 选设备 → `ibv_open_device` 得 ctx → query_port/query_device_ex/query_gid 缓存静态属性 → 按需 `ibv_alloc_pd`、`ibv_create_cq`。此后 device 只读。

**内存注册流**（每次裸 buffer 操作）：`pd::reg_mr`（pd.cc:26）→ 内核 pin 页 + 生成 lkey/rkey → 返回 local_mr；反向在析构 `ibv_dereg_mr`（mr.cc:33）。

**完成事件流**（持续）：WR 完成进入 CQE 环形队列 → cq_poller 批量 `poll(wc_vec_)`（cq_poller.cc:31，底层 cq.h:58-64）→ 逐条交 executor。cq 本身无锁无阻塞——`ibv_poll_cq` 无 CQE 立即返回 0（cq.cc:28-29），决定消费端必须自旋或外部驱动。

## ⑤ 设计决策

1. **RAII + shared_ptr 双保险**。verbs 句柄的释放全部收在析构（device.cc:165-179、pd.cc:31-41、cq.cc:40-51），且资源间用 shared_ptr 持有链锁死销毁顺序——pd 活着 device 就活着，不可能出现悬空 ctx。对照原生 ibverbs 编程里手工 destroy 的顺序陷阱（必须先 QP 后 CQ 后 PD 后 device），这里靠类型系统消灭了一类错误。
2. **friend 裸访问替代公开 getter**。库内部路径（如 qp 填 sge 取 lkey）零间接，API 表面却只暴露最小查询集。代价是这些类事实上强耦合，单独复用 cq 类意义不大。
3. **轮询式 CQ（channel=nullptr）**。cq.cc:20 不创建 comp channel，意味着设计上就不打算用 `ibv_get_cq_event` 阻塞等完成，而是 cq_poller 专职线程自旋 poll（第 06 篇详述）——与"每 WR 必签名"（qp.cc:304）配套，构成低延迟优先的完成模型。
4. **gid_index 钉死 0**（device.cc:85）。单端口 soft-roce/单子网环境正确；复杂 RoCE 部署（VLAN PFC 场景常用 gid_index>0）需要使用者自行改造。这是"最保守可移植路径"哲学（不用 ODP、不用事件通道）的一部分。
5. **CQE 容量与 WR 深度的搭配**。cq 默认 128 CQE（cq.h:34），而单 qp 创建时 max_send_wr/max_recv_wr 各 128（qp.cc:85-86）——单 QP 双向理论在飞 256 WR，poll 不及时可 CQ overrun。库的答案是专职 poller 持续批量收割（cq_poller.h:33），实践不积压；多 QP 共享一个 cq 时 128 默认值偏小，宜按 QP 数放大。

## ⑥ 新人提示

- **先跑 device_list 探路**：没装 RDMA 网卡/soft-roce 时，`device_list` 构造直接抛 "no Infiniband devices found"（device.cc:22）——环境问题第一报错点。回环测试装 soft-roce（README.md:21）。
- **device 编号是枚举序不是 PCI 序**：`device(0,1)` 的 0 是 `ibv_get_device_list` 数组下标（device.cc:130），多卡换卡要么数个数要么用名字构造（device.cc:108）。
- **lid 只在 IB 链路层有意义**：RoCE 下 port_attr.lid 为 0；建链真正干活的是 gid（qp.cc:72，rtr 的 is_global=1 路径 qp.cc:137）。看 helloworld 打印 lid=0 不要慌。
- **reg_mr 默认 flags 全开**：包括 REMOTE_ATOMIC（pd.h:50-52）。内存不给远端原子写就显式收窄；漏加 REMOTE_WRITE 则远端 write 收 REMOTE_ACCESS_ERR（error.h:57）。
- **cq 可收发分离也可共用**：qp 构造有 recv_cq/send_cq 双参版（qp.h:172-175）与单 cq 版（qp.h:153-156，内部转双参传同一个）。收发配不同 poller/线程池时用前者。
- **错误统一走 check_* 家族**：check_ptr/check_rc/check_errno（error.h:25-100）把 verbs 返回码翻译成带 strerror 的 runtime_error——error.h 全文 101 行是理解全库错误路径的前置课。

三件套就位后，下一站 qp（第 03 篇）把 pd+cq 组装成能收发的队列对。
