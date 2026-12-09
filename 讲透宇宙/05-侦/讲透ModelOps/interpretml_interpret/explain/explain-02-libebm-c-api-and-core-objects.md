# explain-02 · libebm C API 与核心对象：纯 C 边界、Shell/Core 双层与 bridge 结构

> 覆盖图谱层 3（libebm C API与核心对象，25 文件）：`BoosterCore.{cpp,hpp}`、`BoosterShell.{cpp,hpp}`、`InteractionCore.{cpp,hpp}`、`InteractionShell.{cpp,hpp}`、`bridge/` 六头、`compute_accessors.cpp`、`debug_ebm.cpp`、`inc/libebm.h`、`libebm_exports.def`、`libebm_exports.txt`、`special/{pch.cpp,windows_DllMain.cpp}`、`unzoned/{logging.cpp,logging.h,unzoned.cpp,unzoned.h}`。

## 1 角色定位

这一层是整个仓的「语言边界」：Python 世界与 C++ 数值内核之间只隔一个 526 行的纯 C 头文件 `shared/libebm/inc/libebm.h`。它定义 60 条 `EBM_API_INCLUDE` 导出函数（`:313` 首条 `SetLogCallback`，`:510` 末条 `CalcInteractionStrength`）、一组固定宽度类型（`IntEbm`/`FloatEbm`/`ErrorEbm`）与错误码宏（`:190-200` 从 `Error_OutOfMemory(-1)` 到 `Error_ObjectiveParamUnknown(-11)`），所有句柄一律 `void*`。这一层之上是 ctypes（见 explain-07），之下是 zone 化的 C++ 内核（见 explain-06）。理解它的意义：**InterpretML 用「纯 C ABI + standard_layout 断言」替代了 pybind11 之类的绑定生成器**，让同一个 libebm.so 能同时被 Python、R（`R/src/libebm/` 拷贝副本，未入图）甚至未来其他语言前端复用。

## 2 内部结构

**libebm.h 的三个区块**：`:21-46` 宏区——非 Windows 下 `EBM_API_INCLUDE extern`（`:21`）、Windows 下 `extern __declspec(dllimport)`（`:46`），`EBM_API_BODY` 则在编译侧负责导出；`:313-510` 按功能分组声明 60 条函数：通用工具（`:313-315` 日志三件套、`:317-326` `CleanFloats`/`SafeSum`/`SafeMean`/`SafeStandardDeviation`/`SafeExp` 数值安全件）、数据预处理（分箱五函数）、Booster 组（`CreateBooster`/`GenerateTermUpdate`/`ApplyTermUpdate`/`SetBestTermScores`…以及 `:492` `ApplyTermUpdate`、`:494` `GetBestTermScores`、`:496` `GetCurrentTermScores`）、InteractionDetector 组（`:499` `CreateInteractionDetector`、`:509` `FreeInteractionDetector`、`:510` `CalcInteractionStrength`）。

**Shell/Core 双层**：Booster 侧——`BoosterCore.hpp:30` `class BoosterCore final`，首成员 `:37` `std::atomic_size_t m_REFERENCE_COUNT`（注释 `:32-36` 解释了为何 std::atomic 失去 trivial 资格导致 Core 必须有构造/析构）；`BoosterShell.hpp:29` `class BoosterShell final` 是挂在 Core 上的轻壳，`BoosterShell.cpp:61` `Create` 在 `:70` 调 `InitializeUnfailing(pBoosterCore)` **接管 Core 所有权**（引用计数递增），`:77` `FillAllocations` 为本次训练会话分配 `m_pTermUpdate`/`m_pInnerTermUpdate` 等 Tensor（`:84-90`）；C API `:183` `CreateBooster` 组装、`:337` `CreateBoosterView` 造只读视图、`:381` `GetBestTermScores` / `:455` `GetCurrentTermScores` 取分数、`:529` `FreeBooster` 释放。**一个 BoosterCore 可挂多个 Shell/View**——这正是外层 bag（每个 bag 一个 Shell 共享一个 Core 的目标函数状态）的实现基础。Interaction 侧对称：`InteractionCore.hpp:24` `class InteractionCore final`（同样 `:31` 引用计数）、`InteractionShell.cpp:49` `Create`、`:91` `CreateInteractionDetector`、`:218` `FreeInteractionDetector`；`InteractionCore.cpp:143` `Create` 与 `:357` `InitializeInteractionGradientsAndHessians` 表明交互检测的实质是「在特征配对项上重算一次梯度/海森再打分」。

**bridge/ 六头**是 C API 与 zone 内核之间的共享结构层：`bridge/bridge.h` 是纯 C 可见的宏与 POD 结构——`:33` `HESSIAN_PARALLEL_BIN_BYTES_MAX 32768`（注释 `:30-32` 说明 32768 字节恰是老 CPU 一级数据缓存，此阈值下并行/非并行直方图差异已小）、`:38`/`:41` 在 NDEBUG 下把 `GRADIENT_PARALLEL_BIN_BYTES_MAX`/`MULTISCORE_PARALLEL_BIN_BYTES_MAX` 压成 0（`:44-45` DEBUG 下各 1024 以便测试并行路径）、`:48` 起 `ApplyUpdateBridge` 等 bridge 结构；`bridge/bridge.hpp` 是 C++ 侧包装；`bridge/Bin.hpp` 与 `bridge/GradientPair.hpp` 定义分箱与梯度对的核心数值类型；`bridge/common.hpp` 公共工具；`bridge/zones.h` 用 `ZONE_main`/`ZONE_cpu`/`ZONE_avx2`/`ZONE_avx512f`/`ZONE_cuda` 五个宏映射到 `NAMESPACE_MAIN/CPU/AVX2/AVX512F/CUDA`（`:20` 兜底 `#error ZONE not recognized`）——注意** zones.h 列的是五个 zone 命名空间（含 main/unzoned），而 cpu_64/avx2_32/avx512f_32/cuda_32 是四个加速 zone 的目录/翻译单元命名**。

**周边支撑**：`compute_accessors.cpp:91` `DetectInstructionset`（CPUID 探测，`:154` `IsFMA3`）为运行时选 zone 提供依据；`debug_ebm.cpp` 是随库发布的自检代码——`:49` `TestTranspose`、`:183` `TestLogSumErrors`、`:309` `TestExpSumErrors`、`:409` `TestSoftmaxSumErrors`，量化数值误差上界；`unzoned/logging.cpp` 实现三个日志 C API（`:25` `GetTraceLevelString`、`:49` `SetLogCallback`、`:63` `SetTraceLevel`，与 `libebm.h:313-315` 一一对应），`unzoned/logging.h` 声明、`unzoned/unzoned.cpp`/`unzoned.h` 收纳不参与 zone 分派的公共代码；`special/pch.cpp` 是预编译头单元，`special/windows_DllMain.cpp:10` `DllMain` 是 Windows DLL 入口样板。导出表两份：`libebm_exports.def`（`LIBRARY`/`EXPORTS` 格式，63 行，Windows 链接器用）与 `libebm_exports.txt`（`{ global: ... }` 格式，64 行）——后者不是文档，是**Linux 链接器版本脚本**，`build.sh:477` 以 `-Wl,--version-script=$src_path_sanitized/libebm_exports.txt` 显式传给链接器，控制 .so 只导出 60 条 C 符号。

**结构布局纪律（这一层最密集的 static_assert 网）**：跨进程/跨 ABI 的结构全部被断言锁死——`dataset_shared.hpp:27-29` 对 `SparseFeatureDataSetSharedEntry`（`:22`）连下两条「shared between processes, so they definetly need to be standard layout and trivial」（源码原文如此，"definetly" 拼写错误也原样保留）；`DataSetInteraction.hpp:84` 与 `SubsetInnerBag.hpp:42` 同款「We use the struct hack in several places, so disallow non-standard_layout types in general」——**struct hack（柔性数组尾）是本仓跨边界结构的标准手法**，代价是必须禁掉一切非 standard_layout 类型；`SubsetInnerBag.hpp:19` `struct SubsetInnerBag final` 就是其载体之一。模板侧：`TreeNodeMulti.hpp:25` `TreeNodeMulti` 与一维 `TreeNode.hpp:39` 同为 `bHessian × cCompilerScores` 双模板参，`:67` `Upgrade<cNewCompilerScores>()` 提供编译期分数宽度升档（多分类逐类展开时把节点原地「升级」成更宽的打包表示）；`ebm_internal.hpp:26` `#error DEFINED_ZONE_NAME must be defined` 把「忘 define zone 宏」从链接错误提前成编译错误，`:45` `k_illegalGainDouble = std::numeric_limits<double>::lowest()` 是切分增益的非法哨兵值。`InteractionCore.hpp:49-50` 析构里对 `m_objectiveCpu`/`m_objectiveSIMD`（`:41-42`）调 `FreeObjectiveWrapperInternals`——Core 生命周期的终点同样手动管。

## 3 外部连接

- 向上：Python `utils/_native.py`（explain-07）用 ctypes 按 `libebm.h` 声明绑定全部 60 条；R 绑定直接复制 `shared/libebm` 源码（`AGENTS.md:16`）。
- 向下：`BoosterCore` 持有 `ObjectiveWrapper`（见 `InteractionCore.hpp:41-42` 的 `m_objectiveCpu`/`m_objectiveSIMD` 同构设计）委托给 zone 注册表（explain-06）；数据集对象 `DataSetBoosting`/`DataSetInteraction`（explain-03）由 Core 持有。
- 横向：`debug_ebm.cpp` 的自检函数经 C API 暴露（`LogNDeterministic` 等 debug 入口同样在 `libebm.h` 声明区间内）；`compute_accessors.cpp` 的探测结果被 Booster/Interaction 共用。

## 4 数据流

以 `CreateBooster`（`BoosterShell.cpp:183`）为例：Python 传入 `void* rng`（随机数源）＋序列化的 dataSet 指针＋目标函数字符串（如 `"log_loss"`）→ 函数先 `BoosterCore::Create`（`BoosterCore.cpp:264`）解析数据集、查注册表构造 Objective → 再 `BoosterShell::Create`（`:61`）挂壳并递增引用计数 → `FillAllocations`（`:77`）分配本次会话的 Tensor。训练轮次中 `GenerateTermUpdate`/`ApplyTermUpdate` 都以 `BoosterHandle`（即 `BoosterShell*`）为第一参数；多个 Shell 可并存共享 Core。生命周期终点 `FreeBooster`（`:529`）递减引用计数，归零时 `BoosterCore::Free`（`BoosterCore.cpp:139`）真正释放。日志流：C++ `LOG_0(Trace_Info, ...)`（如 `BoosterShell.cpp:62`）→ `logging.cpp` 的回调指针 → ctypes 转成 Python callable。

## 5 设计决策

1. **Shell/Core 分层而非单体**：把「一次训练会话的可变状态」（Shell）与「数据集+目标函数的共享重资产」（Core）分离，bagging 时 N 个 Shell 复用 1 个 Core，省内存且天然支持并发视图（`CreateBoosterView` `:337`）。
2. **引用计数用 atomic 而非侵入式智能指针**：`BoosterCore.hpp:32-37` 的注释链交代了 C++ 标准委员会收回 `std::atomic` trivial 资格的历史——Core 因而不能 POD 化，但 Shell 仍强制 standard_layout（`BoosterShell.hpp:164-168` 三连 static_assert），保证跨编译器 ABI 稳；`InteractionShell.hpp:91-93` 同款断言。
3. **双导出表**：`.def`（Windows）与 `.txt`（Linux version script，`build.sh:477`）维护同一份符号清单，隐藏全部 C++ 符号防 ABI 意外。
4. **自检随库发布**：`debug_ebm.cpp` 四个 `Test*Errors` 把「数值误差上界」做成可调用函数，供上层回归测试抽查（Python 侧 `_native.py` 有对应绑定）。
5. **编译期宽度升档而非运行时重分配**：`TreeNodeMulti.hpp:67` 的 `Upgrade<cNewCompilerScores>()` 让同一节点缓冲在多分类展开时按更宽的编译期分数数重解释——零拷贝、SIMD 友好，但要求调用方精确掌握生命周期，是典型的「用类型系统换性能」决策。

## 6 新人提示

- 改 `libebm.h` 必须同步改两份导出表（`libebm_exports.def` 与 `libebm_exports.txt`），否则 Linux 上符号不导出、Windows 上链接失败。
- `bridge.h` 的并行阈值三宏（`:33`/`:38`/`:41`）在 Release 与 Debug 下取值不同（`:44-45`），perf 分析时先确认构建类型，别拿 debug 数据说事。
- Shell/Core 生命周期靠引用计数手管，写 C API 包装时任何提前 return 都要走 Free 路径，漏一个就是泄漏；仓内惯例是 `goto failed_allocation`（`BoosterShell.cpp:86`）。
- `debug_ebm.cpp` 的函数名以 `Test` 开头但不抛断言——它们返回误差度量 double，是「测量」不是「测试」。
- `zones.h` 的 `#error ZONE not recognized`（`:20`）意味着每个 zone 翻译单元必须先 `#define ZONE_xxx` 再 include，漏了直接编译失败，报错即线索。
- `dataset_shared.hpp:27-29` 的注释拼写错误（"definetly"）说明这些断言写得很急——但别「顺手修正」注释：任何对该文件的改动都会触发全量重编与 CI 数值对拍。
- 结构想加非平凡成员（如 std::vector）前先看 `DataSetInteraction.hpp:84`/`SubsetInnerBag.hpp:42` 的 struct hack 断言——standard_layout 是跨进程共享的硬约束，改坏即段错误。
- 多分类调试看到「增益永远是最低 double」时先查 `ebm_internal.hpp:45` 的 `k_illegalGainDouble`——它是不合法切分的哨兵，多数是特征/箱数参数越界所致。
