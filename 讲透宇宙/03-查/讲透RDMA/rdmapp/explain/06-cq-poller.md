# 06 · cq_poller + executor——完成事件到协程复活的搬运桥

> 文件：`include/rdmapp/cq_poller.h`（49 行）+ `src/cq_poller.cc`（50 行）、`include/rdmapp/executor.h`（70 行）+ `src/executor.cc`（40 行）、底座 `include/rdmapp/detail/blocking_queue.h`（46 行）。

## ① 角色定位

第 03 篇里 `co_await qp->write(...)` 挂起后，故事停在"HCA 在飞"。本篇补完另一半：**谁来发现 CQE、谁来执行回调、协程在哪个线程复活**。答案是两级流水线：

- **cq_poller**：每 CQ 一个的专职轮询线程，批量收割 CQE（`ibv_poll_cq`）；
- **executor**：默认 4 工作线程的消费池，把 wr_id 解回回调指针并执行——回调体只有 `wc_=wc; h.resume();` 两句（qp.cc:292-293），协程**在 executor 线程复活**。

两者串联后完成链成型：**QP 提交（wr_id=回调指针）→ cq_poller 轮询 → executor 队列 → 工作线程执行回调 → h.resume() → await_resume 取结果**——rdmapp 从回调式 verbs 到直线协程的全部秘密，没有这 100 行，qp.cc 的 awaitable 永远不会醒。

## ② 内部结构

**cq_poller（cq_poller.h:18-46）**：五成员——`shared_ptr<cq>`、`atomic<bool> stopped_`、`shared_ptr<executor>`、按 batch_size 预分配的 `wc_vec_`、轮询线程（cq_poller.h:19-23）。两个构造：一参版内部 `make_shared<executor>()` 委托二参版（cq_poller.cc:15-16），二参版在初始化列表**直接起线程** `poller_thread_(&cq_poller::worker, this)`（cq_poller.cc:21）——构造返回时轮询已在跑。析构 `stopped_=true` + join（cq_poller.cc:23-26）。

**worker 主循环（cq_poller.cc:28-47）**只有一件事：`cq_->poll(wc_vec_)` 批量拉（31 行，batch_size 默认 16，cq_poller.h:33/43）→ 逐条 `executor_->process_wc(wc)`（36 行）。两类退出：poll 抛 runtime_error（38-41 记日志停机）；catch `executor::queue_closed_error`（42-45，无波退出）。

**executor（executor.h:17-68）**：工作线程池 + `blocking_queue<ibv_wc>`（executor.h:18-20）。类型三件套：`queue_closed_error`（别名，executor.h:24）、`callback_fn = std::function<void(ibv_wc const&)>`、`callback_ptr = callback_fn*`（25-26）。`make_callback` 是静态堆分配工厂 `new callback_fn(cb)`（executor.h:58-60），`destroy_callback` 就是 delete（executor.cc:31）——**回调生命周期刻意暴露成指针协议**，qp.cc:291/303/328/461 四处配对。`worker_fn`（executor.cc:14-25）三行核心：`pop` wc → `wr_id` 转回 `callback_ptr`（18）→ `(*cb)(wc)`（19）→ 释放（20）。`process_wc` 只入队（27）；`shutdown` 关队列（29）；析构 shutdown 后逐线程 join（33-38）。

**blocking_queue（blocking_queue.h:11-42）**：mutex+condition_variable 教科书队列，带 `closed_` 位：push 遇关闭抛 `queue_closed_error`（21-23）；pop 等到"非空或关闭"（29），关闭且空则抛（30-32）；`close()` 置位并 notify_all（37-41）——关闭信号广播给所有阻塞 pop 的工作线程，即 executor 协同退出机制。

## ③ 外部连接

- **上游**：cq 的批量 poll（cq.h:58-64，02 篇）；qp awaitable 在 `await_suspend` 里 make_callback 并塞 wr_id（qp.cc:291/303）。
- **下游**：回调体 `h.resume()` 恢复用户协程（qp.cc:293）；复活后 `await_resume` 里 `check_wc_status` 校验 25 种完成状态（error.h:31-89）。
- **被持有**：用户侧 `make_shared<cq_poller>(cq)`（README.md:22、helloworld.cc:113）——它反过来持 cq 与 executor 的 shared_ptr，析构顺序由引用计数自动保证。
- **一 CQ 一 poller**：cq_poller 与 cq 一对一，多 QP 共享一个 cq 即共享同一完成流水线；要隔离延迟/吞吐，配独立 cq+poller（qp 构造 recv_cq/send_cq 双参版，qp.h:172-175）。

## ④ 数据流：CQE 的完整旅程

```
HCA 完成一次 write，CQE 入 CQE 环形队列（wr_id=回调指针, status, byte_len）

cq_poller 线程（忙轮询）
  while(!stopped_)
    nr = cq_->poll(wc_vec_)        # cq_poller.cc:31 → ibv_poll_cq(cq_, 16, wc)
    for i in [0, nr): executor_->process_wc(wc)   # cq_poller.cc:36 → push

executor 工作线程 ×4（阻塞在 pop）
  wc = work_queue_.pop()           # executor.cc:17
  cb = (callback_ptr)wc.wr_id      # executor.cc:18 ←→ qp.cc:303 塞入点
  (*cb)(wc)                        # executor.cc:19
    └─ 回调体（qp.cc:291-294）: wc_=wc; h.resume();
         └─ 用户协程在本线程复活，从 co_await 挂起点继续
  destroy_callback(cb)             # executor.cc:20

用户协程
  await_resume (qp.cc:344-350): check_wc_status(wc_.status) → return wc_.byte_len
  send_awaitable 析构 → local_mr 计数归零 → ibv_dereg_mr（mr.cc:33）
```

wr_id 的往返即配对：qp.cc:303 塞入指针 → executor.cc:18 取回——同一 64 位字段两种身份，全靠"该 CQ 只收本库 WR"的约定维系（03 篇⑥的混用警告源于此）。每个 CQE 恰好消耗一次堆分配（make_callback）与一次释放（destroy_callback）。

**停机级联**（析构触发）：`~cq_poller` 置 stopped_ + join 轮询线程（cq_poller.cc:23-26）；`~executor` close 队列 → 四个工作线程 pop 抛 queue_closed_error 逐个退出（executor.cc:22-24）→ join。轮询线程先遇队列关闭同样优雅退出（cq_poller.cc:42-45）——两条停机路径收敛于同一异常类型，无死锁窗口。

## ⑤ 设计决策

1. **两级线程模型：1 轮询 + N 执行**。轮询线程只做搬运（poll+push，微秒级），执行线程承担回调+协程 resume（可能很重——用户协程醒来跑业务直到下一挂起点）。合二为一则慢回调阻塞 CQE 收割造成 CQ overrun；两级的代价是两次线程切换 + 一次队列操作。
2. **忙轮询的取舍**：`ibv_poll_cq` 无 CQE 立即返回 0（cq.cc:28-29），worker 循环无 sleep/yield（cq_poller.cc:29-46）——**纯自旋**。收益：完成到 resume 延迟下限，与 cq 构造不建 comp channel（cq.cc:20，02 篇）一脉相承。代价：闲置时每 poller 烧满一核——多 CQ 部署要算核数，延迟不敏感场景应改 eventfd 通知。源码无任何休眠是实证（cq_poller.cc 全文 50 行），不是猜测。
3. **回调生命周期 = WR 生命周期**：make_callback 在 post 前堆分配（qp.cc:291），destroy 在执行后（executor.cc:20）或 post 失败时（qp.cc:328）释放——配对严密。停机时未完成 WR 的回调是已知泄漏窗口（库无 drain 阶段），进程退出无碍。
4. **批量收割 amortize 系统调用**：一次 `ibv_poll_cq` 拉最多 16 个 CQE（cq_poller.h:33），高负载下 poll 调用摊薄 16 倍；wc_vec_ 固定预分配（cq_poller.h:22），运行期零堆操作。
5. **executor 默认 4 工作线程**（executor.h:33）：协程复活跑在共享线程池——**无线程亲和**，同一 QP 两次操作可能在不同线程先后执行；awaitable 状态（wc_/exception_）都在协程帧里，resume 与后续 co_await 间无跨线程共享变量，所以安全。用户协程复活后摸非协程帧共享数据需自行加锁。
6. **关闭即广播**：blocking_queue::close 的 notify_all（blocking_queue.h:40）让"关闭"沿流水线传播——poller 的 catch（cq_poller.cc:42）与 worker 的同名 catch（executor.cc:22）是同一枚硬币两面，停机无需 join 轮询。

## ⑥ 新人提示

- **五件套少一件都不亮**：没有 cq_poller，CQE 无人收割，所有 co_await 永久挂起且 CPU 空闲——新手最典型的"卡住"（README quick example，README.md:18-26）。
- **协程在 executor 线程跑**：co_await 返回后的代码不在创建协程的原线程——别跨挂起点用 thread_local；要回原线程得自己再 post。
- **别和别的 WR 共享 CQ**：executor.cc:18 对 wr_id 无脑解引用。直接 ibv_post_send 到同 CQ 的 qp，小整数 wr_id 会变野指针崩溃且难定位——独立 CQ 或全走封装。
- **闲置 CPU 100% 是特性不是 bug**：poller 线程满载先确认是忙轮询设计（cq_poller.cc:29-46 无休眠）；要省电就换事件驱动 CQ（comp channel + ibv_get_cq_event），但连着要改 cq 构造（cq.cc:20）。
- **析构顺序**：让 cq_poller（连同其 executor）先于 qp/cq 死——shared_ptr 引用计数下按 helloworld.cc:110-113 声明逆序销毁即可。
- **观测点**：开 `RDMAPP_LOG_DEBUG` 后 qp.cc:187-189（post）与 cq_poller.cc:34-35（poll）两侧 wr_id 对得上，链路即健康。
- **batch_size 调优**：默认 16 小消息高并发可放大；wc_vec_ 是预分配容量（cq_poller.cc:21），改 batch 即改内存，且单次 poll 上限受 CQE 总容量（02 篇⑤的 128 默认）约束。

至此六篇闭环：02 资源 → 04 内存 → 03 提交 → 06 完成恢复 → 01 协程底座 → 05 建链——`co_await qp->write(...)` 的每一个字节、每一次线程迁移，都有了出处。
