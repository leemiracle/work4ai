# explain-05 · libebm 随机数与内部支撑：RNG、Purify 净化与可解释数值格式化

> 覆盖图谱层 6（libebm随机数与内部支撑，16 文件）：`RandomDeterministic.{cpp,hpp}`、`RandomNondeterministic.hpp`、`GaussianDistribution.hpp`、`random.cpp`、`sampling.cpp`、`Purify.cpp`、`interpretable_numerics.cpp`、`ebm_internal.hpp`、`ebm_stats.hpp`、`pch.hpp`、`CODING_STYLE.md`、`IMPORTANT.md`、`.clang-format`、`include_ordering.txt`、`vs_python_setup.txt`。

## 1 角色定位

这一层是 libebm 的「地窖」：不参与架构分层，却装着三样关键资产——**可复现随机性**（RandomDeterministic + random.cpp 的 RNG C API，全部训练随机性的源头）、**多分类净化**（`Purify.cpp` 2191 行——把 boost 出的多分类张量重加权回单纯形，是 EBM 多分类正确性的隐形支柱）、**可解释输出的数值格式化**（`interpretable_numerics.cpp` 1905 行——图形边界、直方图切点数、安全 exp/log 全在 C 侧，保证 Python/前端拿到的数字可直接展示）。另附五份开发规范文档。这一层的共同气质：函数小而纯、以 `EBM_API_BODY` 或 `static` 呈现、被上层广泛复用但极少被改动；「随机数、净化、格式化」三件事在别的项目里常散落在 utils 或第三方库里，这里却被提升为带 C API、有自检（`debug_ebm.cpp`）、有文档（CODING_STYLE/IMPORTANT）的一等公民——因为对科学计算软件，这三件事的任何非确定性或精度漂移都会直接摧毁「可解释」承诺。

## 2 内部结构

**随机数族**：`RandomDeterministic.cpp:104` `RandomDeterministic::Initialize(const uint64_t seed)` 是确定性 RNG 的播种点（`RandomDeterministic.hpp` 里同名类，`:104` 附近注释讨论无符号溢出的合法性——C++ 定义良好行为被该实现有意利用）；种子从 Python 经 C API `CreateBooster`（`BoosterShell.cpp:183`）的 `void* rng` 透传。`random.cpp` 是 RNG 的 C API 门面五件：`:26` `InitRNG`、`:31` `CopyRNG`、`:35` `BranchRNG`（分裂子流，bagging 每袋独立随机序列的关键）、`:45` `GenerateSeed`、`:171` `Shuffle`。**门面五件与 Python 编排的对应**：`_boost.py:192` `shuffle` 消费 `Shuffle`（term 访问顺序随机化）、`:316` gainkey 决胜消费 `GenerateSeed`、DP 分支的 Gaussian 噪声由 `GaussianDistribution.hpp:349` `class GaussianDistribution final` 供样——Python 侧看到的每个「随机行为」都能在这五个入口里找到唯一对应。`RandomNondeterministic.hpp:19` `template<typename T> class RandomNondeterministic final` 是调试/DP 模式的非确定性熵源（`std::random_device` 系）。`sampling.cpp:111` `SampleWithoutReplacementStratified` 提供分层无放回采样（交互检测的子集来源）——分层保证子集的标签比例与全集一致，交互分数才不被采样偏斜污染。

**Purify 净化**（`Purify.cpp` 2191 行）：`:30` `MeasureImpurity`（C API，量化多分类分数的不纯度）、`:1075` `NormalizeClasses`（把每样本的 K 类分数归一）、`:1319` `PurifyNormalizedMulticlass`（对已归一分数做净化迭代）、`:1929` `Purify`（C API 总入口）。「净化」的实质是决策树式的**样本重加权去噪**：当 boost 出的多分类张量产生矛盾指示时，通过调低矛盾样本权重让多数样本自洽——Python 侧入口是 `utils/_purify.py:18` `purify`（对应 `_native.py:477` 绑定），并被 `CalcInteractionFlags_Purify`（`libebm.h:240`）接入交互检测。调用时机有二：交互检测前净化（让配对打分不被矛盾样本带偏）与用户显式调 `purify()` 清洗已训练模型——两条路共享同一 C 实现，行为一致。

**可解释数值**（`interpretable_numerics.cpp` 1905 行）：`:179` `FloatToFullString` / `:333` `StringToFloatWithFixup`（往返无损的 double↔字符串，图形轴标签不出现 `0.30000000000000004`）；`:854` `SuggestGraphBounds`（C API，shape function 图的显示边界建议——含 pad 与 tick 对齐）；`:1239` `Stddev` / `:1360` `Mean`；`:1773` `SafeExp` / `:1801` `SafeLog`（C API，饱和安全数学——overflow 时夹到极值而非返回 inf，避免一个坏样本污染整张直方图）；`:1833` `GetHistogramCutCount`（C API，直方图切点数建议——`utils/_histogram.py:35` `make_all_histogram_edges` 的 C 侧支撑）。这批函数的共同身份是「**给图的数字**」：Mean/Stddev 服务误差带，SuggestGraphBounds 服务坐标轴，两个字符串函数服务刻度标签——可视化层（explain-11）拿到的每个数字都在这里定稿，Python 侧不再做二次取整。

**内部头与规范**：`ebm_internal.hpp`（内部公共宏/类型——`:26` `#error DEFINED_ZONE_NAME must be defined` 强制每个翻译单元先定 zone 宏，`:45` `k_illegalGainDouble` 是切分增益的非法哨兵）、`ebm_stats.hpp`（统计工具，`:86` 起三个 `template<bool bCheckHessian>` 特化把「是否校验海森」做成编译期开关——与 TreeNode 家族的 bHessian 同一手法）、`pch.hpp`（预编译头）。五份开发文档：`CODING_STYLE.md:1`「InterpretML C++ Coding Style」——`:5` 用 clang-format 保格式一致、`:6` 禁 tab 用 3 空格、`:7` 每行最多 120 字符、`:11` 常量放比较左侧（`if(1 == number)` 防 `=` 手滑）；`IMPORTANT.md:1`「InterpretML Important notes」——`:3` 讲 compute 文件的 include 规矩（Directory.Build.targets 通配 include）、`:8` 起讲 ODR（One Definition Rule）考量、`:10` 交代为何把 SIMD/GPU 编译拆成「独立库 + 命名空间隔离」；`.clang-format:2` `Language: Cpp`（BasedOnStyle: LLVM）；`include_ordering.txt:1-3` 说明头文件应能单独 include 自检的纪律；`vs_python_setup.txt:1` 给 Visual Studio 里配 Python 环境的步骤。

**这一层与 zone 机制的关系**：本层文件全部「unzoned」——不参与 `cpu_64/avx2_32/avx512f_32/cuda_32` 的多份实例化，每个算法只有一份实现。判定标准是「算法是否需要按浮点宽度/SIMD 特化」：RNG、Purify、字符串格式化都不需要（或收益小于维护四份的代价），于是留在单份世界；需要特化的直方图累加与目标函数在 `compute/`（explain-06）。`ebm_internal.hpp:26` 的 `#error` 反而是双向闸：zoned 文件必须声明 zone，unzoned 文件不得误入 DEFINED_ZONE_NAME 的命名空间。

## 3 外部连接

- RNG 出口：`CreateBooster`（`BoosterShell.cpp:183`）/`GenerateTermUpdate`（`GenerateTermUpdate.cpp:724`）的 `void* rng`、`InitBags` 的 inner bag 采样（`DataSetBoosting.cpp:753` 栈上 `RandomDeterministic cpuRng`——注释指出编译器可把它的状态驻留寄存器）、`SampleWithoutReplacementStratified` 供交互检测。
- Purify 出口：Python `utils/_purify.py:18`、`CalcInteractionStrength` 的 Purify flag（`libebm.h:240`）。
- 数值出口：`SafeExp`/`SafeLog`/`SafeSum` 等 C API 同时暴露给上层（`libebm.h:317-326` 的数值安全族）；`SuggestGraphBounds`/`GetHistogramCutCount` 服务可视化的轴与切点。
- `IMPORTANT.md` 是读懂 explain-06 zone include 机制的钥匙文档。

## 4 数据流

随机流：Python `normalize_seed`（`utils/_seed.py:7`）→ `InitRNG`（`random.cpp:26`）→ 宿主把 rng 指针交给 `CreateBooster` → `BranchRNG`（`:35`）派生每个 inner bag 的子流 → 采样/Shuffle 消耗。**子流派生的意义**：bag 1 与 bag 2 的随机序列互不重叠也不互相牵制，增删一个 bag 不改变其他 bag 的内部序列——「只改 outer_bags 数、其余不动」的实验因此可比；种子推进在 Python 侧由 `increment_seed`（`utils/_seed.py:40`）按 bag 序号显式完成，两侧合力保证「同 seed+同配置⇒位级同模型」。DP 模式：rng 置空 → `InitBags` 改用 `RandomNondeterministic` 取种子（`DataSetBoosting.cpp:761`）。

净化流：多分类训练中期上层调 `Purify`（`Purify.cpp:1929`）→ `NormalizeClasses`（`:1075`）先归一 → `PurifyNormalizedMulticlass`（`:1319`）迭代重加权 → `MeasureImpurity`（`:30`）返回净化后残差不纯度，上层据此决定是否再 boost。

数值流：`explain_global` 生成图形时，轴边界走 `SuggestGraphBounds`（`:854`）、切点数走 `GetHistogramCutCount`（`:1833`）、标签经 `FloatToFullString`（`:179`）保证往返无损——**前端看到的每个数字都被 C 侧消毒过**。

## 5 设计决策

1. **确定性 RNG 自研而非 std::mt19937**：`RandomDeterministic` 跨平台/跨编译器位级一致（配合 `BranchRNG` 的子流设计），同一 seed 在 Windows/Linux 出完全相同的模型——对「可复现的可解释模型」是硬需求，std 实现不保证这点。
2. **净化放 C 侧**：Purify 是 O(样本×类别) 的迭代重加权，且需与 boost 循环共享张量布局；Python 只留 `purify()` 一个入口（`_purify.py:18`），逻辑全下沉。
3. **数值格式化放 C 侧**：`FloatToFullString`/`StringToFloatWithFixup` 的往返保证让 JSON 导出（`_json.py`）与 Excel 导出（`_excel.py`）不丢精度——Python `repr` 的最短表示策略与该实现不同，混用会破坏 round-trip 测试。
4. **规范文档就地带**：`.clang-format`/`include_ordering.txt`/`IMPORTANT.md` 放在 `shared/libebm/` 而非仓根，因为 zone 化 include 陷阱只属于这个目录——`include_ordering.txt:1` 的「每个头都能单独 include」纪律正是防 zone 宏泄漏的土法护栏。
5. **代码风格里埋着防 bug 招式**：`CODING_STYLE.md:11` 的常量左置（Yoda 条件）直接消灭 `=`/`==` 手滑；`:10` 要求单行语句也写全大括号——为的是 diff 语义清晰（改一行不会误并相邻语句）。这些规矩配合 3 空格缩进（`:6`）与 120 列上限（`:7`），让这个手工编译矩阵（`build.sh` 无 cmake）的仓保持可审性。
6. **ODR 用「独立库＋命名空间」解决而非弱符号**：`IMPORTANT.md:8-10` 记录了决策——同一算法的四个 zone 实现各自编译进独立库、靠非匿名命名空间隔离，链接期不冲突；这是 zones.h 五命名空间（explain-02）的动机文档。

## 6 新人提示

- 改 `RandomDeterministic` 任何一行都会破坏既有模型的 seed 复现——除非有 CVE 级理由，别动。
- 排查多分类概率和≠1 或 NaN，入口 `Purify.cpp:1929` 的 `tolerance` 参数与 `:1319` 的迭代上限，先看 `MeasureImpurity` 返回值趋势再怀疑别处。
- 复现 DP 训练做对比测试时注意：DP 模式的 rng 语义与常规不同（`RandomNondeterministic.hpp:19` 参与播种），「同 seed 同结果」的保证只覆盖非 DP 路径。
- `FloatToFullString`（`interpretable_numerics.cpp:179`）产出的字符串格式是导出 JSON 的契约一部分——Python 侧若用 `json.dumps` 的默认 float 表示重新序列化，round-trip 测试可能假失败。
- `IMPORTANT.md` 只有一屏长但浓缩了最多血泪——zone 相关编译错误的第一个动作应是重读它。
- `vs_python_setup.txt:1` 是 Windows 开发者的救星：VS 里配好 Python 环境后才能用 VS 调试器单步进 libebm 的 Python 调用栈，否则只能靠 `SetLogCallback` 打点。
- `include_ordering.txt` 的「每个头单独 include 可编译」检查没有 CI 强制——新头引入后手动跑一次「只 include 它」的翻译单元编译，比等 zone 矩阵全量构建快得多。
- `interpretable_numerics.cpp` 的 `static` 函数（`FloatToFullString` 等）与 C API 导出函数（`SafeExp` 等）混在一个文件，别把 static 的当可跨翻译单元调用。
- 行数口径：本文按 `nl -ba` 写 `Purify.cpp` 2191 行、`interpretable_numerics.cpp` 1905 行（若见 2192/1906 为多算 1）。
- 写 C++ 前先过一遍 `CODING_STYLE.md`（一屏可读完）——PR 审查者对 3 空格/120 列/大括号全写的执念比功能本身更硬。
- `ebm_stats.hpp:86` 起的 `bCheckHessian` 模板与 boosting 层是同一开关族——统计工具的行为随「有无海森」编译期分岔，调试时先确认自己实例化的是哪份。
- 「为什么我的直方图切点数是 64 不是 32」：`GetHistogramCutCount`（`interpretable_numerics.cpp:1833`）的输入含样本数与特征基数，别按经验值硬猜，直接调它。
- DP 的 Gaussian 噪声源是 `GaussianDistribution.hpp:349` 的自研正态供样（消费 `RandomDeterministic` 流）而非 `std::normal_distribution`——动机仍是跨平台位级一致；动它之前先跑一遍 DP 回归用例。
