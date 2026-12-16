# 08 · blocking_queue + noncopyable——detail 底座两件套：可关闭阻塞容器与最小所有权混入

> 文件：`include/rdmapp/detail/blocking_queue.h`（45 行）+ `include/rdmapp/detail/noncopyable.h`（13 行）。全库仅有的两个 detail/ 模板工具（另两个 detail 文件 serdes.h/debug.h 见 09/12 篇）。

## ① 角色定位

这对文件是 rdmapp 的"零业务"层：不含任何 verbs 调用，纯标准库组合，但支撑着两条全局纪律——

- **blocking_queue<T>**：带"关闭"语义的线程安全队列，全库唯一消费者是 executor 的工作队列（executor.h:18 `using work_queue = detail::blocking_queue<struct ibv_wc>`）。06 篇从完成链视角讲过它的角色，本篇从**容器自身的并发正确性**展开：pop 的谓词等待、close 的广播、以及"关闭后排空再退出"的微妙次序——这是多 worker 线程优雅关停的标准解，值得逐行读。
- **noncopyable**：13 行的混入基类，`=delete` 拷贝、`=default` 移动，是全库 RAII 纪律的执法者——verbs 句柄都是裸指针，浅拷贝即双重销毁，这个基类把事故消灭在编译期。

两件都在 detail/ 下：它们是实现细节而非公开 API，伞头 rdmapp.h 不直接包含（rdmapp.h:3-10 八头无 detail），但经 executor.h:9/blocking_queue.h 与 pd.h:10 等传递进入用户编译单元。

## ② 内部结构

**blocking_queue（blocking_queue.h:11-42）**：四成员（12-15 行）——`std::mutex mutex_`、`std::condition_variable cv_`、`std::queue<T> queue_`、`bool closed_`。公开面三个函数加一个空结构体异常：

- `struct queue_closed_error {}`（18 行）：无成员异常类型，抛/接都零开销，executor 把它 re-export 成 `executor::queue_closed_error`（executor.h:24），cq_poller 靠 catch 它感知 executor 已关停（cq_poller.cc:42）。
- `push(T const &item)`（19-26 行）：lock 后**先查关闭再入队**（21-23 行，关闭即抛，不静默丢数据）；入队后 `notify_one`（25 行）——只唤醒一个消费者，因为一条数据只够一个 pop 吃。
- `pop()`（27-36 行）是灵魂：`cv_.wait(lock, [this]{ return !queue_.empty() || closed_; })`（29 行）——谓词式等待，醒来只可能因"有数据"或"已关闭"；随后**再判空**（30-32 行）：走到这里仍为空，唯一解释是关闭唤醒，抛 `queue_closed_error`；非空则 front/pop 返回（33-35 行）。这一判是全文件的点睛：它区分了"数据唤醒"与"关闭唤醒"两种同源唤醒。
- `close()`（37-41 行）：置 `closed_` 后 `notify_all`（40 行）——必须广播，因为所有阻塞中的 worker 都要被叫醒去走抛异常的退出路径。

**noncopyable（noncopyable.h:5-12）**：六行类体——默认构造 `= default`（7）、移动构造/移动赋值 `= default`（8/11）、拷贝构造与拷贝赋值 `= delete`（9/10）。继承即得"不可拷贝、可移动"语义。

## ③ 外部连接

**blocking_queue 的唯一实例化点**在 executor.h:18（`blocking_queue<ibv_wc>`）。全库再无第二消费者——这解释了它为何能保持如此纯正的教科书形态：没有人为它加过业务特化。图谱将两件收录为 file+class 双节点（id 形如 `class:include/rdmapp/detail/blocking_queue.h:blocking_queue`）；模板类属于 ONBOARDING 勘误钉过的 tree-sitter 盲区家族（三类盲区之"模板显式特化/协程帧/SFINAE"，本仓批分析期手补，blocking_queue.h 的节点即手补产物），实例化关系（`blocking_queue<ibv_wc>`）在图谱中不单列节点——顺着 executor.h:18 找它的落点。

**noncopyable 的真实继承者**（grep 全量实证，九个）：库内六个——`device_list`（device.h:17）、`device`（device.h:53）、`pd`（pd.h:20）、`cq`（cq.h:22）、`qp`（qp.h:50）、`mr<tags::mr::local>`（mr.h:34）；examples 侧三个——`acceptor`（acceptor.h:22）、`connector`（connector.h:20）、`tcp_listener`（tcp_listener.h:15）。**两处"看似应该继承却没继承"**：`srq`（srq.h:15 无基类，07 篇⑥的浅拷贝雷）与 `socket::channel`（channel.h:16 只继承 enable_shared_from_this）——图谱 noncopyable 节点 summary 写"device/pd/cq/qp/srq/channel 等的公共基类"，其中 srq/channel 两处与源码不符，以 grep 清单为准。`mr<tags::mr::remote>` 不继承是**正确设计**：它是 addr/length/rkey 值三元组（mr.h:108-112），拷贝即语义拷贝，无资源可泄。

## ④ 数据流：一次 push-pop 生命周期与关闭排空

```
生产者（cq_poller 线程，cq_poller.cc:36）      消费者 ×4（executor worker，executor.cc:17）
process_wc(wc)
  push(wc)                                    pop()
  ├ lock(mutex_)                              ├ cv_.wait(lock, !empty||closed)   :29
  ├ closed_? → 抛（不会发生在正常期）            │    ← 阻塞让出 CPU（对照 cq_poller 的忙轮询）
  ├ queue_.push(wc)                           ├ 谓词满足被唤醒
  └ notify_one ──────────────────────────────► ├ queue_.empty()? → 抛 queue_closed_error  :30-32
      （恰好唤醒一个）                          └ front/pop → 返回 wc → executor.cc:18 解 wr_id

关闭路径（~executor 触发，executor.cc:29/33-38）
  close(): closed_=true; notify_all           全部 worker 同时被唤醒
                                              逐个进入 pop：队列非空的先消费完剩余 wc
                                              （30 行只判 empty——closed 且非空照样弹出）
                                              → 队列排空后下一轮 pop 走 30-32 抛出退出
```

"关闭后先排空再退出"是次序敏感的：pop 的判空在谓词之后（29/30 行），使 close 不会吞掉已 push 进队但未消费的 wc——每条残留 wc 的回调指针都会被 executor.cc:18-20 取出、调用、销毁，无泄漏（10 篇⑤详析）。代价是 pop 返回 `T item` 值拷贝（33-35 行）+ push 的 `T const&` 一份——`ibv_wc` 是 64 字节级 POD，两份拷贝在完成链的微秒尺度里可忽略。

## ⑤ 设计决策

1. **close 广播 + 排空语义，而非丢弃式关闭**：另一种常见设计是 close 后清空队列丢弃剩余元素——对本库是灾难：队列里的 wc 携带着堆上回调指针（qp.cc:303），丢弃即泄漏。现有设计把"排空"编码进 pop 的判空次序（30 行在谓词后），关闭成为**屏障而非闸刀**。
2. **谓词式 wait 而非裸 wait**：`cv_.wait(lock, pred)`（29 行）等价于 `while(!pred) cv_.wait(lock)`，天然免疫虚假唤醒与 notify 丢失（notify 在未持锁时发生也不出错）。若写成裸 wait+醒后不复查，关闭信号与数据信号会互相踩——30 行的判空正是那次"复查"。
3. **异常作为关停信号**：`queue_closed_error` 用异常类型承载"队列寿终"信息而非返回 optional/错误码——pop 的签名保持 `T pop()` 纯净，调用方（executor.cc:22-24）用 catch 集体退出循环。在"异常=错误"的常规审美下这是非常规用法，但在多 worker 同时退出的场景里是最少代码量的做法，且异常类型为空结构体、抛接近乎免费。
4. **noncopyable 保留移动**：verbs 资源类常需移动（如 local_mr 的移动构造 mr.cc:17-18——`std::exchange` 掏空源对象后析构判空跳过）。`=default` 移动而非一并删除，让子类零成本获得可移动性；判空跳过的配合约定见 mr.cc:28-31（"This mr is moved"注释）。
5. **protected vs public 的小讲究**：noncopyable 的构造/析构是 public（noncopyable.h:7 起）而非 protected——经典建议是 protected 防止 `noncopyable` 单独实例化，这里从简不设防；代价仅是多态删除风险的理论面（无人会 delete noncopyable*，无虚析构也无碍）。

## ⑥ 新人提示

- **想复用 blocking_queue？先看 push 的关闭语义够不够**：它没有 try_push、没有 size()、没有带超时的 pop、close 后不可重开——只覆盖"生产-消费-一次性关闭"这一种形态。它也没有容量上限：上游（cq_poller）如果比下游（executor）快得离谱，队列无界增长。本库靠"轮询速度≈完成速度"的物理均衡兜底，搬到别处要先想清楚背压。
- **notify_one/notify_all 的选型不可随手改**：push 用 notify_one（一条数据一个消费者），close 用 notify_all（人人都要醒）；若未来加批量 push，记得按条数 notify 或直接 notify_all，否则会出"数据在队、无人被唤"的卡顿。
- **pop 里那个"多余的"判空不能删**：30-32 行看似与 29 行谓词重复，实则是区分唤醒原因的唯一依据（谓词只保证"曾经满足"）。
- **新 RAII 类记得继承 noncopyable**——尤其是 srq 的前车之鉴：忘继承即默认可拷贝，裸句柄浅拷贝双重销毁，编译器一声不吭。review 时把"持裸 verbs/system 句柄却无基类"当红色信号。
- **图谱/文档引用此文件时注意行号口径**：45 行的文件在 wc -l 口径下是 44（末行无换行），本系列统一按 Read 工具口径。
