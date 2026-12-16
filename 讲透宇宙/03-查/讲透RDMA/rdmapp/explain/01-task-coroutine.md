# 01 · task.h——106 行的 eager 协程任务库

> 文件：`include/rdmapp/task.h`（全 106 行）。rdmapp 的"co_await 直线代码"体验全部建立在这个头文件上。

## ① 角色定位

task.h 是全库唯一的语言级基础设施：它实现了可 `co_await` 的任务类型 `rdmapp::task<T>`，让每个 verbs 操作、每次 TCP 建连、每个 acceptor 循环都写成同步样子的直线代码。没有它，`qp::send` 只能返回"注册了回调的挂起对象"，用户得自己管事件循环。

它不依赖任何 verbs 头（只 include `<coroutine>/<future>/<exception>`，task.h:3-7），是依赖图里被引最密的 L04 枢纽：qp.h、connector.h、acceptor.h、qp_transmission.h 四条线全吃它。README"协程式现代 C++ 接口"（README.md:7）的承诺，一半由这个文件兑现。

## ② 内部结构

五个角色，自底向上：

**1. `value_returner<T>`（task.h:11-15）**——promise 到 future 的值桥。`return_value(T&&)` 把协程 `co_return` 的值塞进 `std::promise<T>`（task.h:14）。void 特化在 task.h:17-21，改走 `return_void()`。有了它，`task<T>` 的结果既可以 `co_await` 取，也可以退化为普通对象后 `get_future().get()` 阻塞取（README.md:53 服务端写法）。

**2. `promise_base<T, CoroutineHandle>`（task.h:23-48）**——协程帧的公共底座：
- `initial_suspend()` 返回 `std::suspend_never`（task.h:25）——**eager 协程**：调用协程函数的瞬间帧就创建并开始执行，直到第一个真正的挂起点。
- `final_suspend()` 返回一个自定义 awaiter（task.h:26-44），实现**对称转移**（symmetric transfer）：`await_ready` 恒 false（task.h:29），`await_suspend` 里若 `continuation_` 非空则直接返回父协程句柄（task.h:32-33）——编译器把控制权尾调用交给父协程，不增加调用栈深度；若为空，则销毁 detached 帧（`release_detached_.destroy()`，task.h:35-37）后返回 `std::noop_coroutine()`（task.h:38）。
- 两个句柄槽：`continuation_`（task.h:46，父协程）与 `release_detached_`（task.h:47，分离帧自毁凭据）。

**3. `task<T>::promise_type`（task.h:51-65）**——继承 promise_base，构造时就把 future 从 promise 里取出来存好（task.h:59）。`unhandled_exception` 把异常塞进 future（task.h:56-58），于是异常能穿越协程边界、在 `co_await` 处或 `get()` 处重抛。`set_detached_task`（task.h:61-63）登记自毁句柄。

**4. `task_awaiter`（task.h:67-75）**——让 `co_await task` 成立的适配器：`await_ready` 看 `h_.done()`（task.h:70，子协程若已跑完就不挂起）；`await_suspend` 把当前（父）协程句柄存进子协程的 `continuation_`（task.h:71-73）；`await_resume` 用 `future_.get()` 取值（task.h:74）。注意取值走 future 而非直接读协程帧——保证值/异常的传递路径唯一。

**5. `task<T>` 本体（task.h:50-104）**——move-only（移动构造 task.h:91-93 把源置 detached）。三条生命周期出口：
- **析构默认阻塞**（task.h:81-90）：未 detach 且协程没跑完，就登记自毁句柄后 `get_future().wait()`（task.h:84-85）——RAII 语义，task 对象活到哪，协程就保证跑到哪；跑完则直接 `h_.destroy()`（task.h:87）。
- **`detach()`**（task.h:99-103）：断言未 detach（task.h:100），登记自毁句柄后标记分离——此后 task 析构不再等待，帧由 final_suspend 自己销毁。helloworld 的 `handle_qp(qp).detach()`（helloworld.cc:61）靠的就是这条出口，服务端才能在处理上一个连接的同时继续 accept 下一个。
- **`operator coroutine_handle_type()`**（task.h:97）：task 可以直接当协程句柄用。

## ③ 外部连接

- **上游消费者**：`qp.h` 的 send/recv awaitable 不返回 task（它们直接是 awaitable），但 connector/acceptor/qp_transmission 的接口全是 `task<...>`——`task<std::shared_ptr<qp>> connect()`（connector.h:64）、`task<std::shared_ptr<qp>> accept()`（acceptor.h:98）、`task<void> send_qp(...)`（qp_transmission.h:12）。
- **被嵌套**：`co_await acceptor.accept()` 里外层 server 协程 co_await 内层 accept 协程，靠 task_awaiter 续上父子链（详见④）。
- **无 verbs 依赖**：task.h 不 include infiniband/verbs.h，是全库最干净的编译单元；图谱把它放在 L04 基础底座层而非 verbs 层，依据即此。
- **图谱制作期注记**：promise_base/task_awaiter/promise_type 均为嵌在类体内的协程帧类，属 tree-sitter 三类盲区之一，图谱节点系批分析手工补齐。

## ④ 数据流：server() 死循环的完整时序

以 helloworld.cc:58-64 的 `server(acceptor)` 为例走一遍（这条链最能体现 eager 语义）：

```
main: server(acceptor)          # helloworld.cc:118，无 co_await！
  └─ 帧创建 → initial_suspend=suspend_never → 立即执行循环体
       └─ co_await acceptor.accept()        # 第一轮
            ├─ await_ready? accept 未 done → 挂起外层帧
            ├─ 启动内层 accept 协程（它也是 eager，创建即跑）
            │    └─ accept 内部 co_await listener->accept()
            │         → TCP 就绪 → h.resume()（event_loop 线程）
            │    → accept co_return qp
            │    → final_suspend：continuation_ 非空 → 对称转移回外层
            ├─ task_awaiter::await_resume → future_.get() 拿到 qp
       └─ handle_qp(qp).detach()  # 新协程 fire-and-forget，自毁帧
       └─ 回到 while(true) 继续 accept 下一轮
```

三个关键点：**eager 启动**使 `server(acceptor)` 无任何显式 resume 也能开跑；**对称转移**使 accept 完成后回到 server 不经中间栈帧；**detach 自毁**使 handle_qp 的帧与 server 完全解耦。值流上，`co_return` 值经 `return_value`→promise→future→`await_resume` 的 `get()`（task.h:74）到达外层，异常走 `unhandled_exception`→`set_exception`→同一 future 通道。

## ⑤ 设计决策

1. **eager 而非 lazy**。主流协程库（cppcoro、asio awaitable）多为 lazy，rdmapp 反其道（task.h:25）。收益：调用即执行的心智模型，README 的 `server()` 不需要调度器驱动；`~task()` 的阻塞等待语义（task.h:81-90）也因此自然成立——lazy task"调用了却没跑"的 bug 更隐蔽。代价：不能捏在手里延迟启动。
2. **对称转移防栈溢出**。长协程链（server→accept→tcp 读）逐层完成时，朴素嵌套 resume 会让栈深线性增长；final_awaiter 直接返回 continuation 句柄（task.h:30-40）让编译器生成尾调用——C++20 协程的标准最佳实践，很多手写 task 库会漏。
3. **future 做值的唯一通道**。promise/future 分离"生产端（协程帧）"与"消费端（task 持有者）"，detach 后 future 仍持 shared state，值不因帧销毁丢失；代价是每次 co_return 一次堆分配。
4. **detach 的异常黑洞**。detach 后无人 `get()`，`unhandled_exception` 塞进 future 的异常（task.h:56-58）被静默吞掉——不会 terminate，但也无人知晓。库把异常传播留给使用者。
5. **析构阻塞而非放弃**。默认析构 `wait()`（task.h:85）是安全侧设计：忘 detach 的 task 析构最多阻塞，不会悬空；滥用会死锁（见⑥）。

## ⑥ 新人提示

- **`server(acceptor)` 调用后协程已经在跑了**——不要找"谁来 resume 它"，eager 语义下第一个挂起点之前的部分同步执行完毕（helloworld.cc:118 直接调用后 main 继续走）。
- **detach 一时爽**：detach 的协程里抛出未捕获异常会无声消失。调试期建议先 `.get_future().get()` 等完，上线再 detach。
- **析构即 join**：在协程 A 里创建 task B 却忘了 detach/co_await，A 比 B 先析构时会阻塞等 B——若 B 又在等 A 持有的资源，死锁。循环体内创建的 task 必须当场 co_await 或 detach。
- **task 是 move-only**：存容器用 `std::vector<task<void>>`+`emplace_back(std::move(t))` 风格，send_bw.cc 多 worker 聚合即范例。
- **future 只能 get 一次**：`get_future()` 返回引用（task.h:98）可反复调，但 `std::future::get` 只能一次——co_await 过的 task 不要再 get。

读透本篇后，读 03-qp 与 05-connector 时遇到 `co_await qp->send(...)`、`co_await connector.connect()`，挂起/恢复的机制都已在手：挂起点在 awaitable 的 `await_suspend`，恢复点在完成回调里的 `h.resume()`（qp.cc:293）。
