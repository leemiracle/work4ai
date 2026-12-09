# explain-04 · libebm boosting 与分区：主循环、四种 Partition 与两级 bagging

> 覆盖图谱层 5（libebm boosting与分区，20 文件）：`GenerateTermUpdate.cpp`、`ApplyTermUpdate.cpp`、`InitializeGradientsAndHessians.cpp`、`DetermineLinkFunction.cpp`、`CalcInteractionStrength.cpp`、`PartitionOneDimensionalBoosting.cpp`、`PartitionRandomBoosting.cpp`、`PartitionMultiDimensional{Corner,Full,Straight,Tree}.cpp`、`SplitPosition.hpp`、`TreeNode.hpp`、`TreeNodeMulti.hpp`、`{DataSet,Term,Subset}InnerBag.{cpp,hpp}`。

## 1 角色定位

这是 EBM 的「训练心脏」：Python 层每轮对每个 term 调一次 `GenerateTermUpdate`（找当前项的最优更新）+ `ApplyTermUpdate`（提交更新并回写验证指标），直到早停。层的名字里 "partition" 是关键词——EBM 对一维 term 做**最优切分点搜索**（本质是动态规划式的分段），对多维 term 做三种近似之一，对交互检测另有打分专用路径。区别于常规 GBM 的「每次长一棵树」，EBM 的 partition 输出的是**bin 级别的分段映射**，落回 Tensor 就是那条 shape function。

## 2 内部结构

**主循环入口**：`GenerateTermUpdate.cpp:724` `GenerateTermUpdate` 是 C API 入口，参数表即全部正则超参：`learningRate`/`minSamplesLeaf`/`minHessian`/`regAlpha`/`regLambda`/`maxDeltaStep`/类别特征四件套（`minCategorySamples`/`categoricalSmoothing`/`maxCategoricalThreshold`/`categoricalInclusionPercent`，`:734-737`）/`leavesMax`/`direction`（单调约束，`:738-739`）。这套参数表是「Python 构造器超参 → C 内核行为」的直通走廊：`_ebm.py` 构造器里每个正则参数都原样出现在这里，没有中间转换层——调参文档因此可以只写一份语义。按 term 维度分派四路：`:161` `BoostZeroDimensional`（截距项）、`:224` `BoostSingleDimensional`（一维主效应，`:258` 直接调 `PartitionOneDimensionalBoosting`）、`:290` `BoostMultiDimensional`（交互项）、`:676` `BoostRandom`（随机项，调 `PartitionRandomBoosting.cpp:715`）。`ApplyTermUpdate.cpp:34` 入口只收 handle 与 `avgValidationMetricOut`（`:47-51` 失败时预填 +inf 让上层视为无改进）；`:515` `GetTermUpdate` 取回本次更新张量。

**四个 PartitionMulti 的签名分裂（现读结论）**：`PartitionMultiDimensionalTree.cpp:1127` 与 `PartitionMultiDimensionalCorner.cpp:557` 返回 `ErrorEbm`、签名带 `Tensor* const pInnerTermUpdate` 与 `double* const pTotalGain`（`:568`/`:570`）——它们是 **boosting 用的**（产出更新张量）；而 `PartitionMultiDimensionalStraight.cpp:532` 与 `PartitionMultiDimensionalFull.cpp:132` 返回 `double` 且首参是 `InteractionCore*`——它们是**交互打分用的**（返回值即交互增益，被 `CalcInteractionStrength` 调用）。同名家族一半服务训练一半服务打分，是最容易看混的点。

**一维分区**：`PartitionOneDimensionalBoosting.cpp:479` `FindBestSplitGain`（文件 1592 行）在一维 bin 序列上搜索最优切分，含类别特征的最优子集合并与单调约束处理。**它其实是「树深度为 2 的退化树」**：每个 term 每轮只找一个最优切分点（leaves_max 控制每轮段数上限），多轮 boosting 累积成分段阶梯——这就是 EBM 的 shape function 呈阶梯状的由来；类别特征没有次序，切分退化为「最优子集划分」（哪些类别合并进左 bin），由 SPOT 贪心近似（Python 侧研究镜像在 `utils/_SPOTgreedy.py:14`）。

**链接函数与任务**：`DetermineLinkFunction.cpp:27` `DetermineTask`（objective 字符串→任务枚举）、`:63` `DetermineLinkFunction`（flags→链接枚举）、`:220` `GetLinkFunctionStr`、`:313` `GetTaskStr`——枚举↔字符串的权威对照表，Python 侧 `utils/_link.py:21` `identify_task` 与之呼应。**这个对照表为什么长在 C 侧**：样本分数的初始值（截距的逆链接）必须在 C 内核里就地写入，链接语义不能跨 ABI 每轮往返——Python 侧的镜像表（`_link.py:29` `link_func`/`:137` `inv_link`）只为解释输出服务，两表不同步的症状是「训练指标正常、explain 页面的分数尺度不对」。`InitializeGradientsAndHessians.cpp` 负责首轮把样本分数初始化成目标函数的链接常量，并在目标函数更换（如继续训练换 objective）时重置梯度缓存。

**交互检测**：`CalcInteractionStrength.cpp:119` `CalcInteractionStrength` 参数表（`:119-129`）：`featureIndexes` 数组＋`CalcInteractionFlags flags`＋`maxCardinality`/`minSamplesLeaf`/`minHessian`/`regAlpha`/`regLambda`/`maxDeltaStep`＋输出 `avgInteractionStrengthOut`。现读 `libebm.h:239-242`：flags 实为四个标志位 `Default`/`Purify`/`DisableNewton`/`Full`——**C API 层没有 "Fast 模式" 开关**；所谓 fast 路径是内部优化（`CalcInteractionStrength.cpp:287` 的 `cAuxillaryBinsForBuildFastTotals`，即 FastTotals 直方图构建），由 `Full` 标志与张量规模共同决定走哪条。

**树结构节点**：`TreeNode.hpp:39` `template<bool bHessian, size_t cCompilerScores = 1> struct TreeNode final`（bHessian 是编译期开关，实例化两份）＋`:246` standard_layout 断言；`SplitPosition.hpp:25` 同模板的切分位置结构（`:58` trivial 断言）；`TreeNodeMulti.hpp:25` `struct TreeNodeMulti final` 是多维树专用节点，与一维版同款双模板参，另带 `:67` `Upgrade<cNewCompilerScores>()`——多分类逐类展开时把已分配的节点缓冲原地升档成更宽的编译期打包表示，避免重分配。**节点结构体的设计张力**：既要 standard_layout（`TreeNode.hpp:246` 断言）又要模板宽度可升档——所以打包数是模板参数而非运行时字段，宽度变化＝新类型。切分增益的非法哨兵是 `ebm_internal.hpp:45` `k_illegalGainDouble`（double 最低值），一维搜索里「没有任何合法切分」就返回它，上层以此区分「无改进」与「增益为零」。

**两级 bagging**：外层 bag 在 `DataSetBoosting.cpp:729` `InitBags` 切分（参数 `cInnerBags`，`:745` `DataSetInnerBag::AllocateDataSetInnerBags`），内层三组结构各司其职：`DataSetInnerBag.hpp:22`（样本级重采样掩码）、`TermInnerBag.hpp:21`（term 级张量缓存）、`SubsetInnerBag.hpp:19`（交互检测的子集采样，`:42` 同款 struct hack 断言），各自 `.cpp` 实现分配与析构。注释 `:757` 透露一个冷知识：**差分隐私模式下不用 inner bags**，此时 rng 为空则改用非确定性种子（`:761` `RandomNondeterministic`）。三组 inner bag 的分工逻辑：DataSetInnerBag 持有「哪些样本进本次袋」的位图（重采样语义），TermInnerBag 持有「本次袋算出的更新张量」（缓冲语义），SubsetInnerBag 服务交互检测的特征子集（采样语义）——名字都叫 inner bag，但一个管数据、一个管结果、一个管特征，读代码时按「管什么」归类比按名字归类清晰。

## 3 外部连接

- 向上：Python `glassbox/_ebm_core/_boost.py:29` `boost()` 是这两个 C API 的唯一编排者（explain-09）；`_measure_interactions.py:34` / `_rank_interactions.py:21` 消费 `CalcInteractionStrength`。
- 向内：所有 Partition 最终把 bin 求和委托给 zone 内核 `BinSumsBoosting.hpp` / `BinSumsInteraction.hpp`（explain-06）；TreeNode/SplitPosition 被 Partition 文件按 `bHessian` 模板实例化。
- 向外：`DetermineLinkFunction` 的字符串表被 Python `_link.py` 镜像，两边必须同步改。

## 4 数据流

一轮 boosting：`GenerateTermUpdate`（`:724`）取 Shell 的当前 term → 初始化 inner bag 张量 → 按维度进 `Boost*` → 一维路径 `PartitionOneDimensionalBoosting` 在「bin 梯度和直方图」上搜最优切分（`FindBestSplitGain :479` 反复调用）→ 得到分段更新写入 `m_pInnerTermUpdate`（多个 inner bag 平均）→ 返回 gain。Python 决定接受后调 `ApplyTermUpdate`（`:34`）：把更新按 learning rate 加进主张量、更新样本分数、在外层验证 bag 上算 metric 写 `avgValidationMetricOut`。**「Generate 后由上层裁决再 Apply」是刻意的两段式**：Python 侧在两调用之间可以看 gain（`GetTermUpdateSplits`）、注入 DP 噪声（`_boost.py:340-366`）、做回调观察——把「策略决定」留给 Python、把「重计算」留在 C，是这条主循环最重要的职责切分。交互检测是平行通道：`CalcInteractionStrength`（`:119`）对每对特征组合调 `PartitionMultiDimensionalStraight`（3+ 维时）或直接张量打分，产出 `avgInteractionStrength` 供 FAST 搜索排序。

## 5 设计决策

1. **训练/打分共用 Partition 家族但签名分裂**：boosting 版返回 `ErrorEbm`+输出参数（可失败、要张量），打分版返回 `double`（纯函数、只算增益）——用返回类型编码语义差异，代价是读代码时容易误解家族归属。
2. **bHessian 编译期开关**（`TreeNode.hpp:39`）：回归用梯度-only 路径省一半内存，分类用 Newton 路径——模板实例化而非运行时分支，SIMD 友好。
3. **inner bag 在 C 侧而非 Python 侧**：两级 bagging 的内层完全下沉到 libebm（`InitBags :729`），避免每轮跨 ABI 传采样掩码；外层 bag 仍由 Python 的 `_utils.py:354` `make_bag` 控制（训练/验证划分语义归上层）。
4. **+inf 作为「无改进」哨兵**（`ApplyTermUpdate.cpp:48-50`）：注释明说这是给「错误被忽略」场景兜底——若干轮 +inf 后早停逻辑自然回退到最后一个好模型。
5. **差分隐私砍 inner bags**（`DataSetBoosting.cpp:757`）：DP 的噪声预算不容 inner bag 放大采样随机性，架构上直接短路。
6. **「无合法切分」用哨兵值而非异常**：`ebm_internal.hpp:45` 的 `k_illegalGainDouble` 让一维搜索的失败路径与正常零增益路径在类型上不可区分、在数值上可区分——C ABI 上不抛异常的纪律（见 explain-06 的注册期异常转错误码）在算法内核里同样执行。
7. **多维节点升档零拷贝**：`TreeNodeMulti.hpp:67` 的 `Upgrade` 把节点按更宽的 `cCompilerScores` 重解释——多分类的类别数在训练早期才确定，先按窄表示分配、需要时原地升档，是「分配一次、中途变宽」的少见手法。

## 6 新人提示

- 看多维交互增益不收敛时，先确认调用的是 Straight/Full（返回 double）还是 Tree/Corner（ErrorEbm）——调错家族会以为「模型坏了」。
- `GenerateTermUpdate` 参数巨多且全部超参透传，调试时用 `SetTraceLevel`（`unzoned/logging.cpp:63`）开 Verbose，`LOG_COUNTED_N`（`:743`）会限流打印防刷屏。
- 单调约束（`direction` 参数）只在一维路径生效，多维 term 上传了会被忽略——别在交互项上期待单调。
- `TreeNode.hpp` 的模板第二参 `cCompilerScores` 默认 1，多分类时编译期展开——改分数字节数要重评估二进制体积。
- 想复现训练：rng 从 Python 侧 `normalize_seed`（`utils/_seed.py:7`）一路传到 `CreateBooster` 的 `void* rng`，任何一层的 inner bag 数变化都会改变消耗序列。
- 「两个 EBM 同 seed 不同平台结果微差」大概率不是 bug：SIMD zone 的 float32 路径（explain-06）在 Windows/Linux 的编译器差异下允许最后几位浮点差；位级一致只在同 zone 同编译器下承诺。
- `ApplyTermUpdate` 的 `avgValidationMetricOut` 是「外层验证 bag 上的指标」不是训练损失——早停判断读它，调「为什么早停这么早」先看验证 bag 的划分（`make_bag`，`_utils.py:354`）。
- 调增益异常先 grep `k_illegalGainDouble`（`ebm_internal.hpp:45`）的赋值点——它出现说明切分搜索全灭，通常是最小叶样本数（`minSamplesLeaf`）设得比有效样本还大。
- `GenerateTermUpdate.cpp:734-737` 的类别四件套参数在 C API 层是裸数字，Python 侧的校验在 `_ebm.py` 构造器——跨层调参时先确认 Python 校验过再传 C，绕过校验的值行为未定义。
- 多分类内存暴涨先想到 `TreeNodeMulti.hpp:25` 的 `cCompilerScores` 展开：类别数×节点数的乘积在编译期翻倍，`estimate_mem`（`_ebm.py:1778`）的估算含此项。
