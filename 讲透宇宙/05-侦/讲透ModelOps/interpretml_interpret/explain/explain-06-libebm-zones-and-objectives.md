# explain-06 · libebm 计算区与目标函数：zone 注册表、17 目标头与四套内核

> 覆盖图谱层 7（libebm计算区与目标函数，32 文件）：`compute/` 十头（`BinSumsBoosting.hpp`、`BinSumsInteraction.hpp`、`Objective.hpp`、`Registration.hpp`、`approximate_math.hpp`、`compute.hpp`、`compute_wrapper.hpp`、`math.hpp`、`registration_exceptions.hpp`、`zoned_bridge_cpp_functions.hpp`）、四个 zone 实现（`avx2_ebm/avx2_32.cpp`、`avx512f_ebm/avx512f_32.cpp`、`cpu_ebm/cpu_64.cpp`、`cuda_ebm/cuda_32.cu`）、`metrics/AucMetric.hpp`、`objectives/` 全部 17 个头。

## 1 角色定位

这是 libebm 的「数值工厂」：梯度/海森怎么算（Objective）、bin 直方图怎么累加（BinSums）、以及**同一套算法在 CPU 基准 / AVX2 / AVX-512 / CUDA 四个计算区如何各实例化一份**。核心机制是字符串注册表——每个目标函数以 `"log_loss"`、`"rmse"` 这样的名字按「浮点类型 × 加速标志」注册（`compute/Registration.hpp:394-397` `Register<>` 模板），运行时 `compute_accessors.cpp:91` 探测指令集后按名查找内核指针。这个设计让「加一个新目标函数」变成「写一个头文件 + 在注册表加一行」，而不用碰任何分派代码；同时它也是**ABI 的第二道防线**：跨 .so 边界只传字符串与 POD 参数（第一道是 explain-02 的纯 C 句柄），模板与虚表全部留在库内，四个 zone 的四份实例对调用方完全不可见。

## 2 内部结构

**注册表六件**（`Registration.hpp` 411 行）：`:60` `ParamBase` → `:77` `FloatParam` / `:92` `BoolParam`（参数描述符，带名字与默认值）；`:107` `Registration`（注册项＝目标名＋参数打包）；`:248` `RegistrationPack`（把同一目标的多个 zone 实现装袋）；`:394-397` `Register<>` 模板——每处 `Register<Objective, ...>` 实例化即一条注册。

**Objective 基类**：`Objective.hpp:308` `struct Objective : public Registrable`；`:1013` `static_assert(std::is_standard_layout<Objective>::value && ...)` 锁 ABI。

**目标登记表**：`objectives/objective_registrations.hpp:5-24` 是「如何添加新目标」的使用指南注释；`:27-37` 十一个 include；`:40-58` `RegisterObjectives()` 共 **11 条**登记：`"example"`（`:43` ExampleRegressionObjective，NONE 加速——教学样板，演示登记三步）、`"rmse"`（`:45`）、`"rmse_log"`（`:46`，旁注 `TODO: future removal`）、`"poisson"`/`"tweedie"`/`"gamma"`/`"pseudo_huber"`/`"quantile"`/`"survival_cox"`（`:47-54`）、`"log_loss"` 二元与多分类同名双注册（`:55-56`——同名不同类，由目标维数分派）。**17 个头里 16 个是 Objective 类**，五个未登记即死代码：`CrossEntropyBinaryObjective.hpp`、`CrossEntropyMulticlassObjective.hpp`、`CrossEntropyMultitask*`、`LogLossBinaryMultitaskObjective.hpp`、`RmseRegressionMultitask*`（multitask 系是半成品，CrossEntropy 系被 log_loss 系替代）。

**桥接头分工**：`zoned_bridge_cpp_functions.hpp:14` 起 `namespace DEFINED_ZONE_NAME` 声明每个 zone 必须提供的内核签名（BinSums 族、CreateObjective 等）；`compute_wrapper.hpp:27` `FillWrapper` 把 zone 函数指针、SIMD pack 宽度（`:40` `k_cSIMDPack`）、浮点/整数字节数（`:51-52`）填进 `ObjectiveWrapper`——**运行期按注册名拿到的是这个 wrapper，不是模板类型**；`compute.hpp` 定义分值打包的公共常量（`:20` 注释讲 64 位动态打包）；`math.hpp` 把全部数学工具关进 `namespace DEFINED_ZONE_NAME`（`:12` 起、`:427` 闭）——**同一个 math.hpp 被 include 四次就得到四个命名空间里的四份实现**，这是 zone 机制「一份源码×多份实例」的机关所在；`approximate_math.hpp:61-73` 的注释链给出 fast exp/log 近似的论文与参考实现出处（Narendra 的紧凑指数近似），服务 `--fast` 低精度模式。

**BinSums 内核族**：`BinSumsBoosting.hpp:33`/`:112` 两个 `BinSumsBoostingInternal` 特化（`:35` static_assert 拒绝 collapsed×parallel 组合——某些模板组合在语义上非法，直接编译期报错而非运行期乱算）——boosting 侧直方图累加；`BinSumsInteraction.hpp:310` `OperatorBinSumsInteraction`、`:358` `BinSumsInteraction`，`:305` `RemoteBinSumsInteraction` 是 `GPU_GLOBAL`（CUDA kernel 入口）——同一头文件里 CPU 路径与 GPU 入口并存。**BinSums 是 boosting 的每轮热点**：`GenerateTermUpdate` 对每个候选切分都要重算 bin 级梯度/海森和，zone 化的全部收益集中在这族函数——也是「为什么 avx2 用 float32」的直接原因（直方图累加的 SIMD 宽度翻倍）。

**四个 zone 实现**：每个翻译单元开头 `#define ZONE_xxx` 再进公共头——`cpu_ebm/cpu_64.cpp:15` `#define ZONE_cpu`（64 位浮点基准实现）、`avx2_ebm/avx2_32.cpp:18` `#define ZONE_avx2`、`avx512f_ebm/avx512f_32.cpp:18` `#define ZONE_avx512f`（32 位浮点 SIMD）、`cuda_ebm/cuda_32.cu:17` `#define ZONE_cuda`（GPU；该文件带 BOM，首行 `:1` 起即版权头）。`bridge/zones.h:9-20` 把这些宏映射到 `NAMESPACE_CPU/AVX2/AVX512F/CUDA` 命名空间，未识别直接 `#error`。

**异常与占位**：`registration_exceptions.hpp:15` `SkipRegistrationException`、`:20` `ParamValOutOfRangeException`、`:25` `ParamMismatchWithConfigException`——注册期失败转成 C 错误码（`Error_ObjectiveParamUnknown` 等，见 `libebm.h:199-200`）而非 C++ 异常穿越 ABI。`metrics/AucMetric.hpp` 现读为**仅 5 行的占位文件**：版权头加一句 `:5`「mirror the format of the Objective classes here」，无任何实现——metrics 目录也只此一件，AUC metric 是预留坑位。

**Objective 生命周期的消费端**：`InteractionCore.hpp:41-42` 持有 `ObjectiveWrapper m_objectiveCpu` 与 `m_objectiveSIMD` 双通道（BoosterCore 同构）——CPU 通道永远可用做基准与回退，SIMD 通道在 `DetectInstructionset`（`compute_accessors.cpp:91`）确认支持后才填充；`:49-50` 析构对两个 wrapper 各调一次 `FreeObjectiveWrapperInternals`——wrapper 里只有函数指针与常量，但 zone 侧可能分配过辅助内存，释放也走函数指针回调。**wrapper 是「带行为的 POD」**：字段全部公开可拷贝，但它携带的函数指针指向特定 zone 的静态存储——拷贝 wrapper 安全，跨 zone 混用字段与指针不安全。

## 3 外部连接

- 向上：`BoosterCore`/`InteractionCore` 持 `ObjectiveWrapper`（`InteractionCore.hpp:41-42` 的 `m_objectiveCpu`/`m_objectiveSIMD` 双通道）经 `compute_wrapper.hpp` 间接使用本层。
- Python 侧：`_ebm.py` 的 `objective` 字符串（如 `"log_loss"`/`"poisson"`）与 `utils/_misc.py:21` `normalize_objective` 决定注册名；`DetermineLinkFunction.cpp:63` 也读同一名字空间。
- 横向：`debug_ebm.cpp` 的 Safe* 自检对应 `approximate_math.hpp` 的误差关注；`registration_exceptions.hpp` 的异常在 `Objective` 构造期抛出、被 `BoosterCore.cpp:264` `Create` 捕获转 `ErrorEbm`。

## 4 数据流

训练启动时：`BoosterCore::Create` 拿到目标名 → `RegisterObjectives()`（`objective_registrations.hpp:40`）已按 zone 静态初始化好注册袋 → `compute_accessors.cpp:91` `DetectInstructionset`（`:154` `IsFMA3`）确定可用 zone → 查名得到 `ObjectiveWrapper`（函数指针表）。每轮 boosting：`GenerateTermUpdate` 把样本梯度计算与 bin 累加委托 wrapper 指针 → 落到当前 zone 的 `BinSumsBoosting` 特化 → Objective 的 step/finish 回调产出每个 bin 的更新量。多分类时 wrapper 里 `m_cSIMDPack`（`compute_wrapper.hpp:40`）决定一次打包几个类分数。**注册袋的静态初始化时机**值得注意：`Register<>` 模板实例（`Registration.hpp:394-397`）在库加载后的第一次 `RegisterObjectives()` 调用里集中执行而非依赖各翻译单元的静态构造——避免静态初始化顺序惨案（SIOF），也让注册失败可以集中捕获（配合 `registration_exceptions.hpp:15` 起的三个异常类型）。

## 5 设计决策

1. **字符串注册而非虚表导出**：跨 `.so` 边界只传名字与 POD 参数，C++ 模板实例全部留在库内——加目标零 ABI 风险，代价是拼错名字运行时才发现（错误码 `Error_ObjectiveParamUnknown`）。
2. **32 位浮点用于 SIMD zone**：avx2/avx512f/cuda 用 float32 换吞吐，cpu_64 用 float64 保基准精度——EBM 的直方图累加对精度钝感，这是论文验证过的取舍；`approximate_math.hpp` 的快速 exp/log 进一步压时钟周期。
3. **同一头文件双入口（CPU/GPU）**：`BinSumsInteraction.hpp:305` 的 `GPU_GLOBAL` 与 `:310` 的普通函数并存，CUDA 编译器抓 kernel、C++ 编译器抓普通路径，避免两份代码漂移。
4. **注册期异常就地转错误码**：`registration_exceptions.hpp` 三个异常类型保证 C++ 异常永不穿越 C ABI——错误一律变成 `ErrorEbm` 返回。
5. **死代码诚实留痕**：五个未登记 multitask/CrossEntropy 目标头保留在目录里（对照 `objective_registrations.hpp:27-37` 的 include 列表即知谁死谁活），`metrics/AucMetric.hpp` 的 5 行占位同属「计划中」信号。
6. **一份 math.hpp × 四个命名空间**：`math.hpp:12`/`:427` 的 DEFINED_ZONE_NAME 包裹让 include 者的 zone 宏决定实现落进哪个命名空间——没有宏注入、没有构建脚本改写源码，纯粹靠 `#define ZONE_xxx` ＋ include 顺序实现「同一源文件实例化多份」，与 `IMPORTANT.md:10` 的独立库策略配合完成 ODR 隔离。
7. **CPU/SIMD 双通道而非单通道自动选优**：`InteractionCore.hpp:41-42` 同时持两条 Objective 通道——浮点语义不同的路径（64 位基准 vs 32 位 SIMD）可同帧对比验证，也让「SIMD 结果与 CPU 有差异」的 issue 可以当场对拍定位，是可解释科学软件的质检设计。

## 6 新人提示

- 新增目标函数的权威步骤就写在 `objective_registrations.hpp:5-24` 注释里（建头 → include → Register 一行 → 参数对齐构造器，`:41` 的 IMPORTANT 提醒参数类型必须与 Objective 构造器一致）。
- 改 `zoned_bridge_cpp_functions.hpp` 签名必须四个 zone 同步改，漏一个要到链接期才炸。
- perf 调优先确认运行在哪个 zone（`DetectInstructionset` 结果可经 trace 日志看），「AVX2 与 CPU 结果有微小差异」通常是 float32 预期行为不是 bug。
- `AucMetric.hpp` 是空壳——想在 perf 里加 AUC，从这里起步但别假设已有实现。
- CUDA 文件带 BOM（`cuda_32.cu:1` 的 `﻿#`），有些老工具链会报奇怪的语法错，先想到 BOM。
- 想确认线上到底跑的哪个 zone：开 `SetTraceLevel`（`unzoned/logging.cpp:63`）后看 `DetectInstructionset`（`compute_accessors.cpp:91`）的输出——比猜 CPU 支持哪些指令集可靠。
- 加 Objective 参数时三处对齐：头文件构造器、`Registration.hpp:77`/`:92` 的 FloatParam/BoolParam 描述符、Python 侧 `_ebm.py` 的透传——`objective_registrations.hpp:41` 的 IMPORTANT 注释警告的就是参数类型与构造器不一致这个坑。
- `math.hpp` 里的函数别在 zone 外直接调——它们在 `DEFINED_ZONE_NAME`（`:12`）里，unzoned 代码引用需经 wrapper 函数指针，直接 include 拿不到符号。
- 新加 zone（如 arm_sve）要动四处：`bridge/zones.h` 宏表、`zoned_bridge_cpp_functions.hpp` 签名、新目录的实现文件、`build.sh:235-276` 的编译矩阵——漏 build.sh 一处会得到「注册表里有、二进制里没有」的悬空注册。
- `"example"` 目标（`objective_registrations.hpp:43`）是最好的烟雾测试目标——不依赖数据分布语义，回归流水线里先跑它再跑 log_loss。
- 排查「某目标在 AVX2 上缺失」：先看它的 `RegistrationPack`（`Registration.hpp:248`）袋里装了几个 zone 实现，再对照 `objective_registrations.hpp:40-58` 的登记行——多数是袋漏装而非查找逻辑坏。
