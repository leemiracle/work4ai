# 01 · 核心抽象：sender / receiver / operation_state

## 角色定位

这是 stdexec 全库的语义地基（图谱 L03 层，34 文件）。P2300 把异步工作拆成三个角色：**sender** 描述"将要发生的异步计算"（惰性、可组合、可拷贝的值），**receiver** 约定"完成时怎么通知"（恰好一次调用三通道之一），**operation_state** 是 connect 产物——拥有全部状态、只 start 一次的不可拷贝对象。用户 API 的统一入口是 96 行装配头 `include/stdexec/execution.hpp`（`:18` 先引 `__config.hpp`，`:27` 引前向声明总集，`:30-56` 排入约 50 个实现头）。

## 内部结构

- **接收侧协议** `include/stdexec/__detail/__receivers.hpp`：`set_value_t`（`:100`）、`set_error_t`（`:171`）、`set_stopped_t`（`:236`）三个 CPO 构成值/错误/停止三通道；receiver 概念要求可被 get_env 查询。
- **绑定协议** `include/stdexec/__detail/__connect.hpp:275`（`connect_t`）：sender×receiver→operation_state；`:89-109` 带 `connect_awaitable` 协程分派（awaitable 也是 sender）。
- **operation_state** 概念在 `include/stdexec/__detail/__operation_states.hpp:199`——可析毁 + start 不可拷贝，这是"结构化并发"的资源边界。
- **完成签名** `include/stdexec/__detail/__completion_signatures.hpp:284`：把"这个 sender 会以什么方式完成"编码进类型；推导引擎是 `__detail/__transform_completion_signatures.hpp`（587 行），所有组合算法签名自动传播都过它。
- **统一 sender 表示** `include/stdexec/__detail/__basic_sender.hpp:342`（`__basic_sender`）+ `:461`（`__make_sexpr_t`）：tag + 子元素元组的声明式骨架，全部算法 sender 长在其上。
- **env** `include/stdexec/__detail/__env.hpp:57-75`：不可变属性映射，`query()` 顺序匹配；停止令牌、调度器、分配器都从 env 查（`__queries.hpp` 承载公共查询 CPO）。
- **取消体系** `include/stdexec/stop_token.hpp:124`（`inplace_stop_source`）`:169`（`inplace_stop_token`）——无锁协作取消完整实现。

## 外部连接

上游被 `execution.hpp` 装配头整体暴露给一切用户代码（fanIn=194，全库第一）；下游 L02 类型基座（`__tuple`/`__variant`/`__manual_lifetime`）为 operation_state 提供存储件。`__domain.hpp:74`（`default_domain`）与 `:168`（`transform_sender`）向 L04/L08 开放算法定制——nvexec 正是靠 domain 把算法改写成 GPU 版。`__sender_introspection.hpp` 的 `__sender_for` 标签匹配让上层（如 `exec/sender_for.hpp:27` 转发）能识别"sender 由哪个算法构造"。

## 数据流

典型生命周期：`just(42) | then(f)` 构造惰性 sender 链（此时零执行）→ `connect(snd, recv)` 逐层内联展开成 operation_state 树（栈上/手动生命周期存储，`__manual_lifetime.hpp` 191 行）→ `start(op)` 自顶向下启动 → 最底层完成时沿 receiver 链回调 `set_value`，中途可被 env 里的 stop_token 取消转 `set_stopped`。同步消费端 `sync_wait`（`__sync_wait.hpp:279`）用 `__run_loop.hpp:369` 的手动事件循环驱动并阻塞收集 `optional<tuple>`。

## 设计决策

1. **三通道而非异常**：错误与停止是签名的一部分，调用方在类型层就被迫处理——`__diagnostics.hpp:44` 的 `_WHAT_` 把概念不满足转成可读类型名。
2. **惰性优先**：sender 构造零副作用，connect/start 分离使结构化并发（父作用域可等待全部子工作）成为可能（`__counting_scopes.hpp:805` counting_scope）。
3. **CPO 而非虚函数**：定制点对象支持按类型无侵入定制，`__execution_fwd.hpp`（543 行）的前向声明打破 C++ 头文件循环依赖。
4. **`on` 的语义反复**：`__on.hpp:374` 现役 `on` = "在目标调度器执行后返回起始调度器"（`:79-81` starts_on+continues_on 组合），弃用更名族见 `__deprecations.hpp:25-48`。

## 新人提示

先读 `examples/hello_world.cpp`（注意 `:38` 打印的是 "0 1 4" 而非 hello world）；用 `__detail/__debug.hpp:151` 的 `__debug_sender` 单线程逐通道打印排查；测试断言直接借 `test/test_common/receivers.hpp:281` 的 expect_* 家族。理解卡点 90% 在 completion signatures 推导——从 `__completion_signatures_of.hpp` 入口反推最省力。
