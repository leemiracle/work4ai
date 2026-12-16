# 10 · executor + error——完成回调执行器与全库错误出口：一个 64 位字段上的协议，四种检查器的分工

> 文件：`include/rdmapp/executor.h`（70 行）+ `src/executor.cc`（40 行）+ `include/rdmapp/error.h`（101 行）。executor 的完成链角色见 06 篇；本篇换两个纵深视角——executor 作为**回调生命周期协议**的细节，与 error.h 作为全库错误出口的分工矩阵。

## ① 角色定位

executor 是"完成回调执行器"：`worker_fn` 从 blocking_queue 弹出 `ibv_wc`，把 64 位 `wr_id` 解释成堆上回调指针并调用（executor.cc:17-20）。这三行承载着 rdmapp 最核心的**无类型安全协议**：wr_id 在 qp 侧塞指针（qp.cc:303/454）、在 executor 侧解指针（executor.cc:18），中间穿过 HCA、CQE、cq_poller、blocking_queue 四道手，全程无校验——协议成立依赖唯一约定：**这条 CQ 上只有本库投递的 WR**。

error.h 则是全库错误的"中央编译器"：五个 inline 工具把 verbs/系统调用的各种失败约定（errno 正值 / -1+errno / 空指针 / wc 状态码）统一翻译成带上下文的 `std::runtime_error`。两者一横一纵：executor 决定"完成事件在哪个线程落地"，error.h 决定"失败以什么面目见用户"。

## ② 内部结构

**executor（executor.h:17-68）**：三成员——`std::vector<std::thread> workers_`、`work_queue`（= `detail::blocking_queue<ibv_wc>`，executor.h:18）、`worker_fn`。类型三件套：`queue_closed_error`（re-export，executor.h:24）、`callback_fn = std::function<void(ibv_wc const&)>`、`callback_ptr = callback_fn*`（25-26）。

**回调生命周期协议（全库四处配对点）**：
- `make_callback`：静态模板工厂，`new callback_fn(cb)` 堆分配（executor.h:58-60）——任意 lambda 包成指针。两个生产点：send_awaitable（qp.cc:291-294）与 recv_awaitable（qp.cc:443-446）的 `await_suspend`，回调体都是 `wc_=wc; h.resume();` 两句。
- `destroy_callback`：就是 `delete`（executor.cc:31）。三个销毁点：executor 正常执行后（executor.cc:20）、post 失败路径（qp.cc:328/461——post 抛异常时回调永无 CQE 可配，必须当场回收否则泄漏）。
- 用户不碰此协议——两函数 public 但只被 qp 内部用，文档明言"指针生命周期由 executor 控制"（executor.h:50-57）。

**worker_fn（executor.cc:14-25）**：try-catch 包裹的无限循环——pop（17）→ 解指针（18）→ 调用（19）→ 销毁（20）；`queue_closed_error` 落入 catch 记 TRACE 退出（22-24）。**close 后的排空无泄漏**：blocking_queue::pop 在"已关闭且非空"时仍会弹出剩余元素（blocking_queue.h:30 只在空时抛），所以 `~executor` 触发 shutdown 后（executor.cc:33-38），队列里滞留的每条 wc 都会被某个 worker 取出执行+销毁，排空后才集体退出——这是 executor 与 blocking_queue 协同设计的成果（08 篇④）。

**error.h（101 行）**五个工具：
- `kErrorStringBufferSize = 1024`（12）：格式化缓冲上限。
- `throw_with` 双重载（14-23）：无参版直抛原文（15）；可变参版 `snprintf` 到 1KB 栈缓冲再抛（19-23）。`static inline` 免头文件多重定义。
- `check_rc`（25-29）：`rc != 0` 即 `strerror(rc)`——**吃 verbs"返回 errno 正值"约定**（ibv_post_send 失败直接返回 errno 数字，不碰全局 errno）。
- `check_wc_status`（31-89）：非 SUCCESS 时经立即 lambda 的 switch 把状态码映射成枚举名再抛（34-86）。
- `check_ptr`（90-94）/`check_errno`（96-100）：前者查资源创建返回 NULL、后者查系统调用返回负值（都读全局 errno）——**吃 POSIX"-1+errno"约定**。

## ③ 外部连接

**executor 的上游**：唯一投递者是 cq_poller（cq_poller.cc:36）；`process_wc` 只是 push（executor.cc:27），**executor 不知道 cq 的存在**——单向依赖使其可脱离 RDMA 复用。下游即协程：回调在 worker 线程调 `h.resume()`（qp.cc:293/445），用户协程**在 executor 线程复活**（默认 4 条，executor.h:33）——协程里的阻塞/线程不安全代码都落在这 4 条线程上。

**error.h 的消费矩阵**（grep 全量实证）：
- `check_rc`（verbs 返回码）→ cq.cc / device.cc / qp.cc / tcp_connection.cc / tcp_listener.cc；
- `check_ptr`（资源创建）→ cq.cc / device.cc / pd.cc / qp.cc / srq.cc / tcp_listener.cc；
- `check_errno`（系统调用）→ 全在 examples/socket 与 qp_transmission.cc（epoll/read/write/accept 家族）；
- `check_wc_status`（完成状态）→ **仅 qp.cc 两处**（348/472 行，send/recv 的 `await_resume`）；
- `throw_with` → device.cc（117 行 no device named）+ examples 三件（"remote closed unexpectedly while ..."，qp_transmission.cc:15/31/52）。

矩阵即架构图：库本体 verbs 错误走 rc/ptr，socket 层走 errno，完成质量只在最后一公里（await_resume）把关——**post 成功≠传输成功**，重试耗尽、RNR、远端拒绝都以 wc 状态码形式迟到，check_wc_status 是最后一道闸。

## ④ 数据流：回调指针的完整旅程（协议视角）

```
协程线程                                  executor worker 线程 ×4
await_suspend (qp.cc:290)
  cb = make_callback([h,this]{wc_=wc;h.resume();})   qp.cc:291 → 堆上 std::function
  send_wr.wr_id = (uint64_t)cb                       qp.cc:303 ← 协议塞入点
  ibv_post_send ──失败──► destroy_callback(cb) 立即回收  qp.cc:328（无 CQE 配对）
        │ 成功
        ▼
HCA 完成 → CQE(wr_id=cb) → cq_poller 收割(cq_poller.cc:29-46) → process_wc → push
                                          pop                       executor.cc:17
                                          cb=(callback_ptr)wc.wr_id  executor.cc:18 ← 解回点
                                          (*cb)(wc)                 executor.cc:19
                                            └─ wc_=wc; h.resume();   qp.cc:292-293
                                          destroy_callback(cb)      executor.cc:20 ← 闭环
        ▼
协程复活（此刻已在 worker 线程）
  await_resume: check_wc_status(wc_.status)          qp.cc:348
    └─ 非 SUCCESS：switch 译名 → throw_with("failed to send: IBV_WC_RETRY_EXC_ERR (status=12)")
                                                                 error.h:87
```

错误的两条出口在此汇流：**post 阶段**失败（参数/资源错）同步抛、回调当场销毁、协程不挂起（qp.cc:326-330）；**完成阶段**失败（链路/对端错）异步到、经 wc 状态码在 await_resume 抛——同一句 `co_await qp->send(...)` 的异常可能来自两条时间线，catch 端无须区分。

## ⑤ 设计决策

1. **wr_id 携带裸指针：用约定换类型安全**。64 位 wr_id 本是"调用者自定义 cookie"，库当指针用获得零成本回调路由——代价是 06/07 篇强调的边界：任何非本库 WR（混用 ibv_post_* 或第三方库）落进同一 CQ，其 wr_id（通常是小整数序号）会被 executor.cc:18 当指针解引用，直接段错误。组1 抽验钉过的 executor.cc:18 即此点。
2. **make/destroy 静态化而非 RAII 化**：回调生命周期终点**物理上不可能在创建栈帧内**——创建者（协程线程）与销毁者（worker 线程）隔着队列与 HCA。裸指针协议把跨线程生命周期表达成交接仪式（塞 wr_id 即交出所有权），简单且无锁。
3. **check_rc 与 check_errno 分立是 errno 双约定的镜子**：ibverbs 返回 errno **正值**（check_rc 用 `strerror(rc)`，error.h:27），POSIX 返回 **-1 并设全局 errno**（check_errno 用 `strerror(errno)`，error.h:98）。混用会抛误导性文案（rc=-1 被当 errno 解出 "Operation not permitted"）。两检查器并存是文档级提醒。
4. **switch 译名而非 `ibv_wc_status_str()`**：verbs 提供了现成函数（本机 verbs.h:479），error.h 偏偏手写 24 个 case（error.h:36-83）——换来**编译期穷尽性**：新 verbs 给枚举加值时本 switch 因 -Wswitch 报漏 case（全库开 -Wall -Wextra -pedantic，CMakeLists.txt:66-68），调库函数永远静默。数目甄别：本机 verbs.h:453-478 枚举恰 24 值、error.h 24 case 全覆盖（含不可达的 SUCCESS 自身 36 行）——ONBOARDING/组1"25 种"口径数差一，以源码为准。
5. **`[[unlikely]]` 的属性语义**（error.h:26/33/91/97 等十余处）：C++20 属性提示分支预测，把异常路径移出热路径 icache 热区——检查器都在每 WR/每 CQE 热路径上，免成本微优化。同时 throw_with 缺 `[[noreturn]]`：check_* 实为必抛函数，无标注使静态分析器少一层路径信息（改进点而非缺陷）。

## ⑥ 新人提示

- **在协程里写的代码默认跑在 executor 线程**（qp.cc:293 resume 后到下一个 co_await 之间）；再 co_await 另一 task 会跨到 event_loop 线程（05 篇）——线程视图在 co_await 边界切换，调试先想清"我在哪条线程"。
- **worker 数是可调项但非真瓶颈**：executor(nr_worker) 可调（executor.h:33），回调执行时长才是——慢回调占满 worker，CQE 积压最终 CQ overrun（cq_poller 只搬运不背压，08 篇⑤同款）。
- **destroy 双保险次序不能反**：post 失败路径（qp.cc:328）先记异常再 destroy 再 `return false`——先 return 后 destroy 即死代码，回调泄漏。给协议加新路径照抄此序。
- **catch 到 runtime_error 不必区分来源**：post 同步错与 wc 异步错同族；要溯源看括号后缀——`(rc=N)` 是 check_rc、`(errno=N)` 是 check_ptr/check_errno、`(status=N)` 是 check_wc_status。
- **改 error.h 缓冲区注意 1KB 上限**：throw_with 的 snprintf 截断不报警，长消息（比如拼 gid 字符串）会被静默截到 1023 字符。
