# 04 · 测试体系与 __detail 基座

## 角色定位

图谱 L10（stdexec 测试，76 文件）+L11（exec/nvexec 测试与公共件，107 文件）+L02（`__detail` 类型内存基座，30 文件）。前者定义"协议怎么被验证"，后者是"全库零依赖地基"——两者合起来回答：一个协议库的工程质量长什么样。

## 内部结构

**测试三轴**。①Catch2 功能矩阵：`test/stdexec/algos/adaptors/test_bulk.cpp:104`（首个 TEST_CASE "bulk returns a sender"，全文件 1393 行覆盖类型检查/异常/自定义域派发/constexpr）；`test/stdexec/types/test_task.cpp:57`（"task is a sender"，1018 行协程全量）；`test/stdexec/cpos/test_cpo_connect_awaitable.cpp:323`（ready_awaitable 连接启动，778 行协程分支）；探针框架 `test/stdexec/cpos/cpo_helpers.cuh`（130 行，按域/通道生成探测 scheduler）。②**Relacy 竞态模型检查** `test/rrd/`：`bwos_lifo_queue.cpp`（push-steal/grant-steal/takeover/two-thieves/reclaim 五场景）、`intrusive_mpsc_queue.cpp`（435 行，单/双/五生产者 FIFO）、`async_scope.cpp`、`split.cpp`、`static_thread_pool_remote_poll.cpp`、`sync_wait.cpp`——在模型检查器下穷举交错，无锁结构正确性的最强背书（使用指南 `test/rrd/README.md` 57 行）。③标准件：`test/test_common/receivers.hpp:281`（expect_stopped_receiver 等 expect_* 家族，617 行）+`test/test_common/schedulers.hpp:321`（`error_scheduler` 等 inline/错误注入调度器，530 行）；GPU 侧 `test/nvexec/common.cuh`（368 行 flags_storage_t）。

**__detail 基座**（L02）：`__config.hpp`（986 行，STDEXEC_USE_MODULES 分支 `:33/:36`、编译器探测、警告抑制 PRAGMA 族——全库可移植性心脏，fanIn=146）；模块化编译序幕/尾声对 `__prologue.hpp:22/:32`↔`__epilogue.hpp`（99 个文件配对使用）；元编程核心 `__meta.hpp`（1119 行，`__q` 引用包装 `:372`、`__mset` 集合运算 `:1019` 起）；存储件 `__tuple.hpp:89`（`__tuple`，566 行）/`__variant.hpp:109`（`__variant`）/`__optional.hpp:68`（`__optional`）/`__manual_lifetime.hpp:43`（construct/destruct 显式控制——operation_state 标准件，191 行）/`__storage.hpp`；无锁件 `__intrusive_queue.hpp`/`__intrusive_mpsc_queue.hpp:39`（110 行）/`__atomic.hpp:155`（`__atomic_shared_ptr`，275 行引用计数原子统一层）；诊断系统 `__diagnostics.hpp:44`（`_WHAT_`）`:158-175`（`_INVALID_EXPRESSION_` 等可读错误类型）；`__deprecations.hpp:25-48` 弃用别名登记（start_on_t→starts_on_t 等）；调试器 `__debug.hpp:151`（`__debug_sender`）。

## 外部连接

测试层向上消费全部产品层（L03-L09）并反哺 API 设计——expect_* 接收器与探测 scheduler 让用例可以精确断言"哪个通道被调、环境里查到了什么"；`__detail` 向下只依赖 C++ 标准库与编译器 intrinsic，向上被 99+ 头文件引用（`__config.hpp` fanIn=146 全库第二，仅次于 execution.hpp 的 194）。回归考古样本 `test/exec/sequence/test_sequence_any_sender.cpp:40`（"sequence with 3 any_senders compiles and runs"）：文件头注释记录 issue #2101 根因（`__copy_cvref_t` 引用类型致 interface 约束失败）——测试即设计史。

## 数据流

测试的标准写法：`auto snd = 测试目标管道; auto [v] = stdexec::sync_wait(std::move(snd)).value(); CHECK(v == 42);` 加 expect_value_receiver 断言通道与参数；探测 scheduler（cpo_helpers.cuh）在 connect/transform_sender 钩子上记录调用序列，验证域派发走向。Relacy 侧则把无锁结构包进 `rl::var` 包装的模型检查 harness，线程交错由检查器穷举。

## 设计决策

1. **三层验证金字塔**：类型级（static_assert/概念不满足诊断）→ 行为级（Catch2+expect_*）→ 交错级（Relacy 模型检查）——并发正确性不靠运气。
2. **自带容器而非 std::**：`__tuple/__variant/__optional` 为 noexcept/move-only/constexpr 全满足定制，std 组件在 C++20 时代达不到库的约束强度。
3. **`__prologue/__epilogue` 包夹**：99 个文件统一"开命名空间-压警告-正文-恢复"骨架，为 C++20 modules（`__config.hpp:33`）铺路。
4. **诊断也是 API**：`__diagnostics.hpp` 把"为什么编译失败"做成可读类型名（`_TYPES_ARE_MISSING_` 风格），降低概念重模板库的上手门槛。

## 新人提示

写测试先抄 `test_bulk.cpp` 的结构（探针→管道→sync_wait→CHECK）；排竞态优先怀疑自己——先跑 `test/rrd/unit_test.sh` 模式检查再人肉分析；读 `__detail` 从 `__utility.hpp`（411 行杂项）与 `__concepts.hpp`（382 行）入手，别一头扎进 `__meta.hpp` 的 1119 行类型级函数。tree-sitter 对这批重模板头零符号提取（`__meta.hpp`/`__any.hpp` 图谱语义靠 include 边锚定）——工具盲区须知。
