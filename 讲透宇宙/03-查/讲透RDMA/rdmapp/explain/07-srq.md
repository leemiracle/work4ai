# 07 · srq——共享接收队列：一行挂接、函数指针分发与"未接线"的水位事件

> 文件：`include/rdmapp/srq.h`（35 行）+ `src/srq.cc`（41 行）；挂接消费方在 `src/qp.cc`（create/post_recv 分发）与 examples 侧 acceptor/connector 的 srq 透传参数。

## ① 角色定位

srq 是 Shared Receive Queue（共享接收队列）的 RAII 封装——全库最小的公开类，**头加实现共 76 行、零公开方法**。它解决的是 verbs 接收侧的一个资源经济学问题：默认每个 QP 自带一条接收队列（RQ），接收缓冲要按 QP 预留；连接数一大，"每 QP 一池空闲 recv 缓冲"就是纯粹的内存浪费。SRQ 把接收缓冲池从 QP 中抽出共享：N 个 QP 挂同一个 SRQ，对端发来的消息从共享池里取缓冲承接，池子按总量而非连接数预留。

但 rdmapp 对它做了极简处理：srq 类只管"创建与销毁"这一段生命周期（srq.h:15-34），**挂接、投递、分发全部交由 qp 经友元关系代管**（srq.h:18 `friend class qp`）。用户视角里 srq 几乎是"一个可传给 qp/acceptor/connector 构造函数的令牌"：传了，该 QP 的接收就走共享队列；不传（默认 `nullptr`，acceptor.h:42/connector.h:43），走自有 RQ。examples 三个示例都没传 srq——它是给多连接服务端预备的可选件。

与生态对照：Rust 侧 rust-ibverbs 把 SRQ 句柄包成 `Arc<SRQInner>`——Arc 引用计数天然表达"N 个 QP 共享一个 SRQ"，Drop 到零计数销毁 verbs 资源。rdmapp 的对应物是 `std::shared_ptr<srq>`：qp 持 `shared_ptr<srq>`（qp.h:61）、srq 持 `shared_ptr<pd>`（srq.h:17），共享与存活由引用计数链表达（ONBOARDING 决策 4 的 rust-ibverbs 对照线；本仓源码与图谱均无 rust-ibverbs 引用，grep 实证，此为生态视角非本仓锚点）。

## ② 内部结构

**头（srq.h）**：两个私有成员——裸 `struct ibv_srq *srq_`（16 行）与 `std::shared_ptr<pd> pd_`（17 行）。pd_ 的存在不是摆设：ibv_create_srq 需要 PD，且 SRQ 存活期内 PD 必须活着，shared_ptr 持有即保活（与 mr 持 pd、pd 持 device 同一条所有权链，ONBOARDING 第三节）。`friend class qp`（18 行）让 qp 直接伸手拿 `srq_->srq_` 裸指针。构造签名 `srq(std::shared_ptr<pd> pd, size_t max_wr = 1024)`（27 行），max_wr 是队列容量，默认 1024。**注意 srq 没有继承 noncopyable**（srq.h:15 无基类）——见⑥的第一个坑。

**实现（srq.cc:16-27）**：构造函数填 `ibv_srq_init_attr` 四件套——`srq_context = this`（19 行，与 cq 构造的 `cq_context=this` 预留同款，cq.cc:20，都是"句柄可反查回 C++ 对象"的预留位）、`max_sge = 1`（20 行，每个接收 WR 只许一个散布元素）、`max_wr = max_wr`（21 行）、`srq_limit = max_wr`（22 行）；随后 `ibv_create_srq(pd_->pd_, &srq_init_attr)`（24 行），失败 `check_ptr` 抛异常（25 行）。

**析构（srq.cc:29-40）**：判空后 `ibv_destroy_srq`，失败仅 `RDMAPP_LOG_ERROR` 记日志（34-36 行），**没有任何重试**。此处甄别图谱 summary："析构对 ibv_destroy_srq 做 EBUSY 重试/休眠重试直至成功，与 ~pd 同款"——与源码不符：`~srq`（srq.cc:29-40）与 `~pd`（pd.cc:31-41）、`~cq`（cq.cc:40-51）、`qp::destroy`（qp.cc:487-498）四者实为**同款"记日志即过"**，全库无任何析构重试循环（grep 实证）。图谱该系列 summary 系制作期过度概括，以源码为准。

## ③ 外部连接

- **被 qp 挂接（唯一真实消费者）**：`qp::create()` 在 `srq_ != nullptr` 时三连击（qp.cc:90-96）——`qp_init_attr.srq = srq_->srq_`（91，把 SRQ 织进 QP 创建参数）、`raw_srq_ = srq_->srq_`（92，裸指针缓存供 post 用）、`post_recv_fn = &qp::post_recv_srq`（93，**编译期二选一的函数指针在此绑定**）。else 分支绑 `post_recv_rq`（95）。
- **分发点**：`qp::post_recv` 是个三行分发器——`(this->*(post_recv_fn))(recv_wr, bad_recv_wr)`（qp.cc:197）。`post_recv_srq` 调 `ibv_post_srq_recv(raw_srq_, ...)`（qp.cc:212），`post_recv_rq` 调 `ibv_post_recv(qp_, ...)`（qp.cc:205）。成员函数指针 `post_recv_fn` 的类型声明在 qp.h:55-56。这条**构造时定轨、热路径零判断**的分发设计，让 recv_awaitable 的 `await_suspend`（qp.cc:458 经 post_recv 投递）完全无感于 RQ/SRQ 之别。
- **参数透传链**：examples 侧 acceptor 四个构造重载（acceptor.cc:28-49）与 connector 两个构造（connector.cc:36-47）都带 `shared_ptr<srq> srq = nullptr` 尾参，一路存到成员（acceptor.h:27/connector.h:24），最终在 accept/connect 建 QP 时传入（connector.cc:26、acceptor.cc:55-57 经 qp 构造）。
- **对 QP 容量的影响**：挂 SRQ 后 `max_recv_wr=128`（qp.cc:85）形同虚设——QP 自有 RQ 不再接收 WR，接收容量由 SRQ 的 max_wr 接管。

## ④ 数据流：一次走 SRQ 的 recv

```
用户协程                        qp 构造期（一次性）
co_await qp->recv(local_mr)     if (srq_ != nullptr)          qp.cc:90
  │                               qp_init_attr.srq = srq_->srq_  :91
  ▼                               raw_srq_ = ...                 :92
recv_awaitable::await_suspend    post_recv_fn = &post_recv_srq  :93
  post_recv(recv_wr, bad)        qp.cc:458
    (this->*post_recv_fn)(...)   qp.cc:197 ← 函数指针命中 SRQ 分支
      ibv_post_srq_recv(raw_srq_) qp.cc:212 ← WR 进共享池而非 QP 私有 RQ
  挂起（wr_id=回调指针，qp.cc:454）
  ▼
对端消息到达 → HCA 从共享池取一条 recv WR 承接
  ▼
CQE 进 QP 挂接的 recv_cq（SRQ 不产生自己的 CQE）
  ▼
cq_poller 忙轮询收割（cq_poller.cc:29-46）→ executor → h.resume()
  ▼
await_resume 返回 (byte_len, optional<imm>)   qp.cc:467-477
```

两个要点：其一，**CQE 仍走 QP 的 recv_cq**——SRQ 只共享"接收缓冲的供给"，完成事件的归属不变，所以 cq_poller/executor 全链（06 篇）无需任何改动。其二，SRQ 模式下 rdmapp 的 `recv()` 仍是**按需 post**（每次 co_await recv 才投一条 WR），"预 post 一池缓冲等待不速之客"的经典 SRQ 用法要用户自己驱动——对同一 SRQ 挂着的多个 QP 各自循环调 recv，效果即共享池兜底。

## ⑤ 设计决策

1. **函数指针分发而非虚函数/运行时 if**：post_recv 是每消息一次的热路径，构造时绑定成员函数指针（qp.cc:93/95）让分发成本固定为一次间接调用，且 QP 一生不改轨。代价是 raw_srq_ 与 srq_ 双份持有（shared_ptr 管生命周期、裸指针管使用）——库内 friend+裸指针的通行做法（pd.h:22-23/cq.h:24-25 同款）。
2. **srq_limit 设了却没人听**：srq.cc:22 把水位线设为 `srq_limit = max_wr`（即"只要有消耗就到水位"），但全库**没有 `ibv_get_async_event` 调用**（grep 实证），`IBV_EVENT_SRQ_LIMIT_REACHED` 异步事件根本无人消费，也没有 `ibv_modify_srq` 去补水。这是半成品接口：正确的 SRQ 姿势应是水位事件触发后补 post 一批 WR，rdmapp 把这份责任原样留给用户。设 `srq_limit=max_wr` 而非留 0（0=不产生事件）更像"占位待实现"。
3. **max_sge=1 的自我设限**：与 QP 侧 `max_recv_sge=1`（qp.cc:83）对齐——整个库的 WR 都按"单散布元素"构造（send 侧 num_sge=1，qp.cc:302；recv 侧同），SRQ 顺势取 1，简单一致但堵死了多段 IO 聚合的可能。
4. **析构不重试**：destroy 失败（典型 EBUSY：还有 QP 挂着）只记日志不重试不抛——析构抛异常是 C++ 大忌，库选择"尽力而为+日志留痕"。用户要保证销毁顺序：先析构所有挂接的 qp，再析构 srq（shared_ptr 链其实已自动保证——qp 持 srq 的 shared_ptr，srq 不可能先死，除非用户额外持裸引用）。

## ⑥ 新人提示

- **srq 可拷贝是颗雷**：srq 没继承 noncopyable（srq.h:15），默认拷贝是浅拷贝——两个 srq 对象持同一 `ibv_srq*`，析构时双重 `ibv_destroy_srq`。用 `shared_ptr<srq>` 一处构造、处处传递（acceptor/connector 的签名就是这么设计的），别按值传递 srq 对象。同理 srq 也没有移动构造，让它老老实实待在 shared_ptr 里。
- **水位线不等于自动补水**：以为设了 srq_limit 库就会在缓冲耗尽前补 WR——不会，事件无人消费（⑤.2）。缓冲耗尽的直接后果是 RNR（receiver not ready），对端如果 rnr_retry 耗尽（qp.cc:167 设 7 次）连接报 `IBV_WC_RNR_RETRY_EXC_ERR`（error.h:62）。
- **挂 SRQ 的 QP 别再惦记 RQ 深度**：`max_recv_wr=128`（qp.cc:85）在 SRQ 模式下无意义，容量看 srq 构造的 max_wr（默认 1024）。
- **srq_context=this 与 cq_context=this（cq.cc:20）都是预留**：库内没有任何代码从 verbs 句柄反查 C++ 对象，这是给未来异步事件处理留的口（若接 ibv_get_async_event，事件里的 context 指针即可还原对象）——读代码时别误以为已有回查逻辑。
- **多连接收益测算**：只有"连接多、每连接收得少"的负载（如消息网关）值得上 SRQ；点对点大流量（send_bw 场景）里 RQ/SRQ 无差别，examples 三示例均未传 srq 即是明示。
