# stdexec ONBOARDING——P2300 senders/receivers 参考实现导览

> 图谱坐标：836 节点 / 2449 边 / 12 层 / 14 步 tour，fingerprints 512 文件 @ `7b0141db`（2026-09-30，"Merge pull request #2296"）。
> 仓库本地路径：`/usr-data/data2/repos/agent-repos/NVIDIA/stdexec`；图谱在仓内 `.understand-anything/knowledge-graph.json`。
> 本文全部行号锚已对源码逐条核实（2026-11-12）。

## 1. 这是什么仓库

stdexec 是 **C++26 `std::execution`（WG21 P2300 senders/receivers）的参考实现**。README.md:3 的自述是 "A reference implementation of `std::execution` ([exec])，the C++26 model for asynchronous and parallel programming"；README.md:227 明确 P2300 已被接受进 C++26。它的野心不是"又一个线程池库"，而是把异步与并行统一成一种可组合、惰性、结构化并发的语言级模型。

体量与形态：512 个分析文件中 390 个 `.cpp`、37 个 `.cuh`、10 个 `.cu`（scan-result.json 实证）——纯头文件库为主 + 一个刻意孤立的 `.cpp` 编译单元（见 §5）。代码分三个物理命名空间层：**`stdexec`**（协议与算法核心，`include/stdexec/`）、**`exec`**（工程实用层，`include/exec/`）、**`nvexec`**（CUDA 后端，`include/nvexec/`）；另有 `asioexec/`、`tbbexec/`、`execpools/` 三组纯弃用垫片目录（§7）。

一句话心智模型：**sender 是"未启动的异步工作描述"，receiver 是"完成回调的三通道协议"，connect 把两者粘成 operation_state，start 才真正开跑**。库中一切复杂度（完成签名推导、环境查询、域定制、类型擦除）都是围绕这条主线的编译期守护。

## 2. 全景地图：12 层架构速览

图谱 12 层从工程基建到示例基准，呈清晰的三段式：

| 层 | 名称 | 要点 |
|---|---|---|
| L01 | 工程基建与构建文档 | CMake 723 行（`CMakeLists.txt`）、CI 矩阵 gcc11-15/llvm16-22/nvhpc（`.github/workflows/ci.cpu.yml`）、12 个 devcontainer |
| L02 | stdexec 类型与内存基座 | `__detail/` 零依赖件：tuple/variant/optional、手工生命周期、侵入式队列、`__config.hpp` 986 行可移植性中枢 |
| L03 | 发送者-接收者协议核心 | P2300 本体：概念、CPO、completion signatures、env、basic_sender、domain |
| L04 | 发送者算法与适配器 | just/then/let/bulk/when_all/sync_wait/spawn + `__any.hpp` 2271 行类型擦除 |
| L05 | 调度器与线程池 | `static_thread_pool.hpp` 1882 行 BWOS 池、`parallel_scheduler` 866 行、run_loop |
| L06 | exec 控制流与作用域 | async_scope、split/ensure_started、when_any、repeat 系、any_sender_of |
| L07 | exec task 协程与平台集成 | `exec::task` 741 行、序列 sender 体系、io_uring 1363 行、windows 线程池 1035 行 |
| L08 | nvexec CUDA 后端 | stream_context + 22 个流算法 `.cuh`、多 GPU、NVTX |
| L09 | 第三方生态桥接 | asio use_sender 647 行、TBB/taskflow 适配（CRTP 复用 `thread_pool_base`） |
| L10 | stdexec 协议与算法测试 | Catch2 矩阵 + **Relacy 竞态模型检查**（`test/rrd/`） |
| L11 | exec/nvexec 测试与公共设施 | `test_common/receivers.hpp` 617 行预置接收器、序列/池/GPU 测试 |
| L12 | 示例与基准 | hello_world、io_uring、retry 教学件、Maxwell GPU 示例、fibonacci 基准 |

阅读主线推荐走图谱 tour：先 README+CMake（步 1）→ 类型基座（步 2）→ 协议核心（步 3-6）→ 算法（步 7-8）→ 池与协程（步 10-11）→ 序列与平台（步 13）→ CUDA 收尾（步 14）。

## 3. 核心协议：sender / receiver / operation_state

**主装配头** `include/stdexec/execution.hpp` 只有 96 行——`execution.hpp:18` 引 `__config.hpp`，`execution.hpp:27` 先引前向声明总集 `__execution_fwd.hpp`（543 行，55 个 `*_t` 定制点前置声明，打破循环依赖的关键），随后 `execution.hpp:30-56` 起一口气排入约 50 个 `__detail` 实现头。用户只需 `#include <stdexec/execution.hpp>` 一个入口（`examples/hello_world.cpp:18` 即如此）。

**接收侧协议**在 `__detail/__receivers.hpp`：`set_value_t`（`:100`）、`set_error_t`（`:171`）、`set_stopped_t`（`:236`）三个完成通道 CPO——receiver 恰好会被其中之一调用恰好一次，这是全库的生命周期铁律。**绑定协议**在 `__detail/__connect.hpp:275`（`connect_t`）：sender × receiver → operation_state；`__connect.hpp:89-109` 还带 `connect_awaitable` 协程路径分派（sender 可被 co_await 的桥）。**operation_state 概念**在 `__detail/__operation_states.hpp:199`：可析构对象 + start 一次。

**完成签名**是类型级合同：`__detail/__completion_signatures.hpp:284` 定义 `completion_signatures<SetValue(Args...)...>` 三通道签名集合；组合算法靠 `__detail/__transform_completion_signatures.hpp`（587 行）对子 sender 签名做类型级映射推导自己的签名——这是"组合子签名自动传播"的公共引擎。

**环境（env）**是不可变属性映射：`__detail/__env.hpp:57-75` 的 `query()` 按 prop 顺序匹配转发；调度器、停止令牌、分配器都从 env 查询（`get_stop_token`/`get_scheduler` 等 CPO 在 `__detail/__queries.hpp`）。**协作取消**体系完整实现在公共头 `include/stdexec/stop_token.hpp:124`（`inplace_stop_source`）与 `:169`（`inplace_stop_token`）。

**统一 sender 表示**在 `__detail/__basic_sender.hpp:342`（`__basic_sender`）：tag + 子元素元组的声明式结构，配 `__make_sexpr_t`（`:461`）与 `inline constexpr __make_sexpr`（`:475`）构造；所有算法 sender 都长在这个骨架上。哪个算法构造的 sender 由 `__detail/__sender_introspection.hpp` 的 `__sender_for` 标签匹配判定——域定制的基石。**域定制**枢纽在 `__detail/__domain.hpp`：`default_domain`（`:74`）、`transform_sender_t`（`:123`）、`inline constexpr transform_sender`（`:168`）——算法派发前先把 sender 交给域改写（如换成 GPU 版本）。

## 4. 算法体系：工厂、适配器与消费端

**三个立即完成工厂**：`__detail/__just.hpp:156`（`just_t`）与 `:218`（`just_error_t`）——just/just_error/just_stopped 分别是值/错误/停止三通道的 sender 起点（330 行内三合一）。

**管道与续延**：`__detail/__sender_adaptor_closure.hpp`（141 行）支撑 `snd | adaptor` 管道语法；`__detail/__then.hpp:188`（`then_t`）+ `:247`（`inline constexpr then`）做值通道函数变换；let 家族三合一在 `__detail/__let.hpp`：`let_value_t`（`:763`）、`let_error_t`（`:850`）、`let_stopped_t`（`:939`）、`:952` 起三个 CPO 实例——完成时按输入懒生成子 sender，是错误恢复/分支工作流的标准形态（984 行，含存储与停止传播）。

**调度迁移的命名史**值得单独记：`__detail/__continues_on.hpp:271` 的实现体（transfer 的新名）；`__detail/__on.hpp:280`（`on_t`）**当前并未弃用**——`:374` 是 `inline constexpr on_t on{}`，`:79-81` 显示新语义是 starts_on+continues_on 组合并注入 `get_start_scheduler` 环境（"跑完回到起始调度器"）；真正弃用的更名族在 `__detail/__deprecations.hpp:25-48`（`start_on_t`→`starts_on_t`、`in_place_stop_token`→`inplace_stop_token`、`empty_env`→`env<>`）。

**组合与消费**：`__detail/__when_all.hpp:168`（`when_all_t`，970 行，原子计数同步、首错优先）；`__detail/__sync_wait.hpp:279`（`sync_wait_t`）阻塞收集 `optional<tuple>`，`:357-359` 是"无实现可派发"的诊断 static_assert；`__detail/__run_loop.hpp:369` 的 `run_loop` 是手动事件循环（sync_wait 的驱动底座）；`__detail/__spawn.hpp:203`（`spawn_t`）即发即弃进作用域；`__detail/__counting_scopes.hpp:805`（`counting_scope`，885 行）实现 P2300 计数作用域的 spawn/nest/join 全协议。**`__detail/__any.hpp`（2271 行，全库最大单文件）**是手写类型擦除框架：`__any`（`:169` 声明、`:1831` 定义）+ vtable 生成 + 小缓冲优化，撑起 any_sender/any_receiver/any_scheduler。

## 5. 调度器与执行资源

**`include/exec/static_thread_pool.hpp`（1882 行）**是 CPU 并行主力：固定大小线程池 + NUMA 感知的 BWOS（Bulk Work-Stealing）调度——`:56` 引 `detail/bwos_lifo_queue.hpp`（本机 LIFO 弹出 + 远端批量窃取 + xorshift 抖动），`:70` 定义 `bwos_params`，`:127` 起 `remote_queue` 跨池投递。`:76-80` 的 `CANNOT_DISPATCH_THE_*` 结构是**静态断言消息伪类型**（把编译错误变成可读类型名，非真类）。

**泛型池基座** `include/exec/thread_pool_base.hpp:74`：CRTP 模板 `template <class DerivedPoolType>`——TBB/taskflow/asio 三家外部池全部继承它（`:591` 的 `bulk_enqueue` 批量入队路径是统一后门）。

**`stdexec::par` 系统调度器**在 `__detail/__parallel_scheduler.hpp:294`（`class parallel_scheduler`，866 行）：把任意 sender 链 auto-bulk 化。默认实现按平台选后端：`__detail/__parallel_scheduler_default_impl.hpp:404`（libdispatch）与 `:410`（static_thread_pool）。全库唯一非头文件代码 `src/parallel_scheduler/parallel_scheduler.cpp:17-18` 把 `STDEXEC_PARALLEL_SCHEDULER_INLINE` 置空——刻意把模板实例化集中到一个 18 行编译单元，砍各 TU 重复代码体积。注意 `include/exec/system_context.hpp:36-37`：exec 命名空间的 `get_parallel_scheduler` 已标 deprecated，新入口在 `stdexec::`。

**调度器概念基座**在 `__detail/__schedulers.hpp:210`（`concept scheduler`，714 行，含 run_loop/inline_scheduler 参考实现与 forward_progress_guarantee 模型）。周边：`exec/single_thread_context.hpp:25`（独占后台线程）、`exec/trampoline_scheduler.hpp:329`（同线程栈有限递归防爆栈，序列展开关键件）、`exec/timed_thread_scheduler.hpp:126`（`timed_thread_context` 定时派发）、`__detail/__task_scheduler.hpp`（863 行，把任意调度器包装成类型擦除调度器，`exec::task` 的默认恢复点）。

## 6. exec 上层：作用域、共享态、序列与协程

**作用域化异步管理** `include/exec/async_scope.hpp:40`（前向）/`:701`（friend 声明）：spawn/nest 派发、`empty()` 空测试、joining future 与停止传播。

**split vs ensure_started 的精确差异**写在共享实现的头注释里——`include/exec/detail/shared.hpp:41-53`："split: the input async operation is always connected. It is only started when one of the split senders is connected and started"（惰性连接、可复制多播）；"ensure_started: the input async operation is always started"（立即启动）。公共件 `__shared_state` 在 `:148-159`（引用计数 + 侵入式等待者链表）。对外入口 `include/exec/split.hpp:31`（`split_t`）/`:61`（`split`）。竞速组合 `include/exec/when_any.hpp:291-306`。

**类型擦除出口** `include/exec/any_sender_of.hpp:67-74`：`queries<>` + `any_receiver` + 按签名生成擦除 sender 的工厂（841 行，SBO 优化）；`include/exec/variant_sender.hpp` 是运行时索引分发的变体容器。

**序列 sender（值流扩展）**协议基座 `include/exec/sequence_senders.hpp`（1148 行）：`:115` `sequence_sender_tag`、`:119-121` 旧名弃用别名、`:147` `set_next_t` + `:166` `inline constexpr set_next`（第四条通道：逐项下发子 sender）、`:218` `__enable_sequence_sender` 概念。组合子：`sequence/iterate.hpp`（range→序列）、`sequence/merge.hpp`（乱序合并）、`sequence/merge_each.hpp`（1332 行，嵌套合并，含 inplace_stop_token 停止树）、`sequence/transform_each.hpp`、终端算子 `sequence/ignore_all_values.hpp`（346 行）、`sequence/any_sequence_of.hpp`（序列类型擦除）。

**协程主力** `include/exec/task.hpp`（741 行）：`exec::task<T>` 惰性协程任务（`:335`/`:346` `__promise_base`、`:505`/`:562` `__promise`），co_await sender 即经 as_awaitable 桥接；协程内存定制点在 `include/exec/__frame_allocator.hpp`（157 行，get_frame_allocator 环境查询）与 `include/exec/__memory_resource_adaptor.hpp`（311 行，pmr 适配）。**OS 级异步 I/O**：`include/exec/linux/io_uring_context.hpp`（1363 行；`:1338` schedule_at、`:1353` `using io_uring_context = __io_uring::__context`）；`include/exec/windows/windows_thread_pool.hpp:42`（1035 行，TP_WORK/TP_TIMER 适配）。

## 7. nvexec CUDA 后端与第三方桥接

**nvexec 入口** `include/nvexec/stream_context.cuh:170`（`struct stream_context`）：203 行聚合头，`#include` 计 22 个——全部流算法 `.cuh` 在此汇合；`:177` 的 `get_scheduler(stream_priority)` 返回流调度器。**公共层** `include/nvexec/stream/common.cuh`（1033 行）：`:43` `enum class stream_priority`、`:177` 优先级映射、`:211` `borrow_stream`（流池借用/复用）。**算法落地**示例：`stream/bulk.cuh:42`（`_bulk_kernel`）与 `:166`（`_multi_bulk_kernel`）按 shape 派发 CUDA 核；`stream/let_xxx.cuh`（350 行）、`stream/split.cuh`（436 行，事件同步共享）、`stream/sync_wait.cuh`（236 行，CPU 侧阻塞等流）。多 GPU 在 `include/nvexec/multi_gpu_context.cuh:32`（`multi_gpu_stream_scheduler`）；性能埋点 `include/nvexec/nvtx.cuh`（push/pop range 算子）。

**第三方桥**三件套：Asio 桥的核心是 `include/exec/asio/completion_token.hpp:227`（`use_sender_t`，647 行）——任意 Asio 异步操作经 completion token 机制返回 stdexec sender（完成签名推导/值类别/异常路径全处理）；`exec/asio/use_sender.hpp`（259 行）是 token 实例。TBB/taskflow 池继承 `thread_pool_base` CRTP 即插即用（`include/exec/tbb/tbb_thread_pool.hpp` 等）。**弃用垫片钉版**：`include/execpools/asio/asio_thread_pool.hpp:23-35` 与 `include/asioexec/use_sender.hpp:25-35` 都是 `#warning` + `[[deprecated]]` 重定向——三个旧目录是迁移期兼容层非活代码，新人不要从垫片读起。

## 8. 测试、示例与新人上手路线

**测试三轴**：①Catch2 功能矩阵——`test/stdexec/algos/adaptors/test_bulk.cpp`（1393 行，含 constexpr 路径）、`test/stdexec/types/test_task.cpp`（1018 行协程全量）、`test/stdexec/cpos/test_cpo_connect_awaitable.cpp`（778 行协程分支）；②**Relacy 竞态模型检查** `test/rrd/`——`bwos_lifo_queue.cpp`（窃取五场景）、`intrusive_mpsc_queue.cpp`（435 行）、`async_scope.cpp`、`split.cpp`、`static_thread_pool_remote_poll.cpp`，在模型检查器下穷举交错验证无锁结构（README 57 行使用指南）；③测试标准件 `test/test_common/receivers.hpp:281`（`expect_stopped_receiver` 等 expect_* 全家族，617 行）与 `test/test_common/schedulers.hpp`（530 行，inline/错误注入调度器）。回归考古样例：`test/exec/sequence/test_sequence_any_sender.cpp` 头注释记录 issue #2101（3+ 个 any_sender 序列签名计算，`__copy_cvref_t` 根因）。

**示例三级**：入门 `examples/hello_world.cpp`——**注意它现在打印的不是 "hello world" 而是 "0 1 4"**（`:31-33` when_all 三个平方数、`:36` sync_wait、`:38` 注释 `// prints "0 1 4"`；`:24` 用的是新 API `stdexec::get_parallel_scheduler()`）；进阶 `examples/io_uring.cpp`（95 行 Linux 异步 I/O 管线）、`examples/hello_coro.cpp`（协程互操作）；教学件 `examples/algorithms/retry.hpp`（162 行，"如何写自己的 sender 组合子"最佳范本）与 `examples/algorithms/then.hpp`（103 行极简适配器）。GPU 侧 `examples/nvexec/bulk.cu`（56 行）与 Maxwell 有限差分全套（`examples/nvexec/maxwell/`）。基准套件 `examples/benchmark/`（fibonacci 的 any_sender 递归、五池同口径吞吐对比）。

**新人路线（建议两周）**：第 1-2 天跑通 hello_world + 读 README 与 `examples/algorithms/then.hpp`；第 3-5 天精读协议三头（`__receivers.hpp`→`__connect.hpp`→`__completion_signatures.hpp`）配 tour 步 3-5；第 2 周读 `__basic_sender.hpp`+`__domain.hpp` 理解可扩展性，然后用 `static_thread_pool` + `exec::task` 写一个小 pipeline，最后拿 `test/test_common/receivers.hpp` 的 expect_* 家族给自己代码上断言。调试时 `__detail/__debug.hpp:151` 的 `__debug_sender`（单线程逐启动打印完成通道）是利器。

---

### 附：锚点索引（55 处，全部源码核实）

execution.hpp:18/27/30-56 · __execution_fwd.hpp(543 行) · __config.hpp:33 · __receivers.hpp:100/171/236 · __connect.hpp:275 · __operation_states.hpp:199 · __completion_signatures.hpp:284 · __env.hpp:57-75 · stop_token.hpp:124/169 · __basic_sender.hpp:342/461/475 · __domain.hpp:74/123/168 · __deprecations.hpp:25-48 · __just.hpp:156/218 · __then.hpp:188/247 · __let.hpp:763/850/939/952 · __continues_on.hpp:271 · __on.hpp:79-81/280/374 · __when_all.hpp:168 · __sync_wait.hpp:279/357-359 · __run_loop.hpp:369 · __spawn.hpp:203 · __counting_scopes.hpp:805 · __any.hpp:169/1831(2271 行) · __schedulers.hpp:210 · __parallel_scheduler.hpp:294 · __parallel_scheduler_default_impl.hpp:404/410 · parallel_scheduler.cpp:17-18 · system_context.hpp:36-37 · static_thread_pool.hpp:56/70/76-80/127(1882 行) · exec/thread_pool_base.hpp:74/591 · single_thread_context.hpp:25 · trampoline_scheduler.hpp:329 · async_scope.hpp:40/701 · exec/split.hpp:31/61 · exec/detail/shared.hpp:41-53/148-159 · when_any.hpp:291-306 · any_sender_of.hpp:67-74 · sequence_senders.hpp:115/147/166/218(1148 行) · merge_each.hpp(1332 行) · exec/task.hpp:335/505/741 · exec/__frame_allocator.hpp(157 行) · io_uring_context.hpp:1338/1353(1363 行) · windows_thread_pool.hpp:42 · stream_context.cuh:170/177(203 行) · nvexec/stream/common.cuh:43/211(1033 行) · bulk.cuh:42/166 · multi_gpu_context.cuh:32 · exec/asio/completion_token.hpp:227(647 行) · execpools/asio/asio_thread_pool.hpp:23-35 · receivers.hpp:281(测试) · hello_world.cpp:24/31-33/36/38 · retry.hpp(162 行) · __debug.hpp:151
