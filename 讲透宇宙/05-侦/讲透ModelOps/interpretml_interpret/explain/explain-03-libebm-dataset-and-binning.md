# explain-03 · libebm 数据集与分箱：紧凑格式、Tensor 评分表与 CutQuantile

> 覆盖图谱层 4（libebm数据集与分箱，19 文件）：`DataSetBoosting.{cpp,hpp}`、`DataSetInteraction.{cpp,hpp}`、`dataset_shared.{cpp,hpp}`、`Tensor.{cpp,hpp}`、`TensorTotalsBuild.cpp`、`TensorTotalsSum.hpp`、`Term.{cpp,hpp}`、`Feature.hpp`、`Discretize.cpp`、`CutQuantile.cpp`、`CutUniform.cpp`、`CutWinsorized.cpp`、`ConvertAddBin.cpp`、`Transpose.hpp`。

## 1 角色定位

这一层回答两个问题：**数据怎么进内核**（DataSet 家族与 dataset_shared 的序列化解析），**连续特征怎么变成可解释的分箱**（Cut* 三算法 + Discretize + ConvertAddBin），以及**模型本体长什么样**（Term/Tensor——EBM 的每个 term 就是一张多维评分表）。它是 libebm 里文件体量最大的层：`CutQuantile.cpp` 3196 行（全仓最大 C++ 文件）、`dataset_shared.cpp` 2304 行（第二大）、`DataSetBoosting.cpp` 1317 行。分箱不只是预处理：EBM 的可解释性直接来自「每个特征被压到 ≤1024 个 bin，每个 bin 一个评分」，所以分箱质量＝模型表达能力上限；同时它还是**推理路径的全部**——预测时不存在浮点特征比较，只有 bin 索引查表（`_bin.py:38` `eval_terms`），这让 EBM 的推理延迟与模型复杂度近乎解耦。

## 2 内部结构

**序列化主线（dataset_shared.cpp）**：`dataset_shared.cpp:339` `CheckDataSet`（C API 入口，校验 Python 传来的字节流）→ `:854` `AppendHeader` → `:984` `AppendFeature`（按 `countBins` 追加特征头）→ `:1452` `AppendTarget` → `:1911` `ExtractDataSetHeader`（反向：从内部格式取回特征数/箱数等元数据）。这条「把上层列数据装进内部紧凑格式」的流水线产出一段不透明字节流，Python 与 C 之间只传指针——这是跨语言边界的最小拷贝设计。`dataset_shared.hpp` 定义共享的结构布局。

**两个方向的 DataSet**：`DataSetBoosting.cpp:49` `InitGradHess`、`:98` `InitSampleScores`、`:374` `InitTermData`、`:729` `InitBags`（外层 bag 划分）、`:1095` `InitDataSetBoosting`（总装配入口，文件共 1317 行）服务 boosting 训练方向；`DataSetInteraction.cpp` 是交互检测方向的对应物——`:43` `InitGradHess`、`:89` `InitFeatureData`、`:282` `InitWeights`、`:378` `InitDataSetInteraction`、`:540` `DestructDataSetInteraction`（文件 557 行）。头文件侧 `DataSetInteraction.hpp:88` `struct DataSetInteraction final` 持有 `:23` `struct DataSubsetInteraction final`（交互检测的子集视图——外层 bag 在这个方向的等价物），`:84` 的 struct hack 断言（见 explain-02 的纪律网）。两者都从 dataset_shared 的字节流初始化，`DataSetBoosting.hpp` / `DataSetInteraction.hpp` 声明各自类。**为什么拆两份**：boosting 需要按 term 组织的样本直方图缓存与 inner bag 掩码，交互检测只需要按特征对组织的紧凑子集——同一份字节流喂两个消费者，各自持有专属加速结构，互不拖累内存。

**Term 与 Tensor**：`Term.cpp:21` `Term::Allocate`（按维数分配一个 term）、`:32` `AllocateTerms`（分配 term 指针数组）；头文件侧 `Term.hpp:28` `class Term final`、`:22` `struct TermFeature`（term 内单个特征的描述：特征索引＋bin 数）、`:62-63` 两个静态分配器的声明。特征元数据分两个方向：`Feature.hpp:19` `class FeatureBoosting final`（boosting 侧：bin 数、缺失值 bin 位、类别标志）与 `:53` `class FeatureInteraction final`（交互检测侧的精简版）——**同名概念按训练/打分双方向拆成两个类**，与 Partition 家族的签名分裂（explain-04）同构。`Tensor.cpp:25` `Allocate`、`:235` `Expand`（按 term 维度展开多维索引）、`:461` `Add`（张量相加，bag 合并用）、`:748` `IsEqual`（文件 798 行）——**张量＝每项一个多维评分表**，一维 term 的张量就是那条著名的 EBM shape function。`Tensor.hpp:43-45` 留有一段被注释掉的大端/展开位打包设计（`m_endianAndIsExpanded` 想把两个标志压进一个 UIntEbm——未启用的优化草案），`:114` `DimensionInfoStackExpand` 是无递归维度展开的显式栈结构。`TensorTotalsBuild.cpp:564` `TensorTotalsBuild` 是直方图累计入点（注意 `:570-574` DEBUG 下多两个校验参数）；`TensorTotalsSum.hpp` 提供求和侧的模板。`Transpose.hpp:20` `struct TransposeDimension`、`:30-31` `Transpose` 模板（`bCopyToIncrement` 编译期选方向）是分箱数据转置工具，对应 `debug_ebm.cpp:49` `TestTranspose` 的自检。

**分箱四件**：`Discretize.cpp:223` `Discretize`、`CutQuantile.cpp:2415` `CutQuantile`、`CutUniform.cpp:368` `CutUniform`、`CutWinsorized.cpp:39` `CutWinsorized` 都是 `EBM_API_BODY` 导出的 C 函数——**分箱算法独立于 boosting，可脱离训练单独调用**。`CutQuantile.cpp` 的 3196 行里，`:383` `BuildNeighbourhoodPlan` 构造相邻 bin 关系图、`:1494` `TreeSearchCutSegment` 用树搜索做分位数聚类合并，是「优先保持分布形状」的加权分箱核心。`ConvertAddBin.cpp:24` `ConvertAddBin` 是内部函数（`extern void`，非 C API 导出），把离散化后的分箱数据转成内部索引表示并按 `bUInt64Src`/`bDoubleSrc`/`bCountSrc`/`bWeightSrc`（`:27-30`）四种源格式累加进 Bin 结构。

**三种 Cut 算法的选型语义**：`CutQuantile`（分位数切）是默认——保形状，对偏态分布友好，代价是最贵（树搜索合并）；`CutUniform`（`CutUniform.cpp:368`）等宽切——快而稳，适合已经近似均匀的特征与 DP 模式（`_dpebm.py` 的分箱预算走均匀切更可控）；`CutWinsorized`（`CutWinsorized.cpp:39`）缩尾切——两端极值并入边缘 bin，抗离群点。Python 侧 `EBMPreprocessor`（`_preprocessor.py:73`）按特征的 `max_bins`/`min_samples_bin` 与特征类型在这三者间选择，用户一般感知不到切换——但调参失效时（「为什么这个特征分箱这么粗」）答案几乎总在 `CutQuantile` 的合并阈值与样本量下限的交互里。`Discretize`（`Discretize.cpp:223`）则与三者不同：它不产生切分点，而是**消费**切分点把原始值映射成 bin 索引（训练与推理共用同一条路径，保证一致性）。

## 3 外部连接

- 向上：Python 侧 `utils/_native.py:559` `cut_uniform` / `:573` `cut_quantile` / `:593` `cut_winsorized` / `:643` `discretize` 是这四个 C API 的 ctypes 直绑；`glassbox/_ebm_core/_preprocessor.py:556` `construct_bins` 编排调用。
- 向内：`DataSetBoosting` 被 `BoosterCore` 持有（explain-02）；`TensorTotalsBuild`/`ConvertAddBin` 被 boosting 主循环与 zone 内核调用（explain-04/06）；`Term` 由 `GenerateTermUpdate` 逐个处理。
- 横向：`debug_ebm.cpp` 的 `TestTranspose` 直接消费 `Transpose.hpp` 的行为契约。

## 4 数据流

训练前的数据装配：Python `construct_bins`（`_preprocessor.py:556`）先调 `Cut*` 拿切分点 → `Discretize` 把训练/验证样本映射成 bin 索引 → Python 侧序列化成紧凑字节流 → C 侧 `CheckDataSet`（`dataset_shared.cpp:339`）校验并 `Append*` 三连（`:854` `AppendHeader`、`:984` `AppendFeature`、`:1452` `AppendTarget`）装入内部格式 → `BoosterCore::Create` 触发 `InitDataSetBoosting`（`DataSetBoosting.cpp:1095`）：先 `InitSampleScores`（`:98`）清零分数，再 `InitBags`（`:729`）划分外层 bag，`InitTermData`（`:374`）为每个 term 预留张量空间，`InitGradHess`（`:49`）按是否需要海森分配梯度数组。反向取元数据走 `ExtractDataSetHeader`（`dataset_shared.cpp:1911`）——Rust/其他语言的未来绑定可以从这里读回特征数与 bin 布局而不必理解全部格式。训练后 `Tensor::Expand`/`Add` 支撑「inner bag 张量累加回主张量」的合并路径。**字节流的三段布局**（头部/特征表/目标区，由三个 Append 分别构建）使「按特征追加」可以流式进行：Python 侧逐列产出、C 侧逐段校验，任何一段失败都能定位到具体特征——错误信息也因此能报出特征序号而不是笼统的「数据集损坏」。

## 5 设计决策

1. **字节流而非结构体数组跨边界**：dataset_shared 把整个数据集压成一段连续字节（`CheckDataSet` 只收 `countBytesAllocated` + 指针），避免在 ABI 上暴露 C++ 容器布局；Python 侧一次 `np.ascontiguousarray` 即可交接。
2. **分箱与 boosting 解耦成同级 C API**：四个 Cut*/Discretize 都独立导出，意味着「换分箱策略不动训练器」是架构承诺而非巧合；`CutWinsorized.cpp` 仅 39 行起就是完整实现，说明算法复杂度集中在 `CutQuantile.cpp` 一家。
3. **Term/Tensor 分离**：`Term` 只存维数与特征索引（元数据，`Term.hpp:28` 的类与 `:22` 的 `TermFeature`），分数本体在 `Tensor`——`Tensor::Allocate`（`Tensor.cpp:25`）与 `Term::Allocate`（`Term.cpp:21`，声明在 `Term.hpp:62-63`）是两个独立分配器，`Expand`（`:235`）负责把 term 的稀疏维度描述映射到稠密张量下标。分离的红利在**交互项**：两个一维 term 与一个二维 term 共享同一套特征元数据（`Feature.hpp:19` 的 bin 数与缺失值位），多维张量只是「按各维 bin 数的笛卡尔积开表」，没有任何特征级重复存储。
4. **DEBUG 参数尾部追加**：`TensorTotalsBuild.cpp:570-574` 用 `#ifndef NDEBUG` 在签名尾部追加调试指针，Release ABI 不变——仓内多处沿用此模式（`bridge.h:34-46` 同理）。
5. **未启用优化留注释尸**：`Tensor.hpp:43-45` 的 `m_endianAndIsExpanded` 位打包草案整段注释保留——后来者能看见「作者考虑过把 endian 标志与 expanded 标志压进一个字段」的设计意图，以及为何当时放弃；这类「设计考古层」在本仓很常见，读注释比读代码更能理解约束。
6. **元数据类按方向分裂而非继承**：`FeatureBoosting`（`Feature.hpp:19`）与 `FeatureInteraction`（`:53`）没有共同基类——两个方向的字段差异大（boosting 要缺失值 bin 位与直方图缓存索引，interaction 只要 bin 数），强行抽象公共基类反而引入耦合。

## 6 新人提示

- 读 `CutQuantile.cpp` 别按行号顺序啃：先 `:2415` 的 C API 入口（参数语义全在签名），再跳 `:383` 与 `:1494` 两个核心，中间两千行是模板化的 SIMD 分支。
- `DataSetBoosting.cpp:729` `InitBags` 与 `DataSetInnerBag`（explain-04）是两级 bagging 的外层/内层，别混——外层 bag 在这里切数据集，内层 inner bag 在 boosting 循环里采样。
- 调「为什么我的特征只有 3 个 bin」类问题，入口在 Python `_preprocessor.py` 的 `min_samples_bin` 与 C 侧 `CutQuantile` 的合并阈值，与本层 `Term`/`Tensor` 无关。
- 序列化字节流的版本兼容性由 `CheckDataSet`（`dataset_shared.cpp:339`）的头部校验兜底——跨版本传数据集（如 pickle 旧模型再 fit 新数据）报「格式错」时先对比两版 `dataset_shared.hpp:22` 起的结构布局。
- `Tensor::IsEqual`（`Tensor.cpp:748`）是数值回归测试的利器：两轮训练的模型逐张量比对，seed 一致必过、不一致时第一个报错的 term 就是漂移源头。
- 新写语言绑定时先实现 `CheckDataSet`（`dataset_shared.cpp:339`）的校验语义再谈训练——字节流契约一旦两侧不一致，症状是随机位置的内存错读而非清晰报错。
- `ConvertAddBin` 的四个 `b*Src` 布尔（`:27-30`）是运行时类型分派，编译期会实例化多条路径——改它时注意测试矩阵要覆盖 count/weight 组合。
- 行数口径提醒：本仓文档若写 `CutQuantile.cpp` 3197 行、`dataset_shared.cpp` 2305 行，均多算 1；按 `nl -ba` 末行号实为 3196 / 2304。
- 想理解「term 到底长什么样」：读 `Term.hpp:22-28`（TermFeature + Term，总共几十行）比读任何文档都快——维数数组＋每维特征索引就是全部元数据，分数本体在 Tensor。
- 转置调优先看 `Transpose.hpp:30-31` 的模板参数（`bCopyToIncrement` 决定增量的方向性），它被 bin 累加内核的 AoS↔SoA 布局变换热路径调用，改错方向会得到「看起来对但系统性偏差」的直方图。
- `DataSetInteraction.hpp:23` 的 DataSubset 与 `SubsetInnerBag.hpp:19` 的 SubsetInnerBag 名字相近但分属两层——前者是数据集视图（本层），后者是采样包装（boosting 层，explain-04），grep 时注意区分。
