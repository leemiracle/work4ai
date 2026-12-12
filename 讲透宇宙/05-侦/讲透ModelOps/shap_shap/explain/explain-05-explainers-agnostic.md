# explain-05 · 通用解释器族（图谱层 6，10 文件）

## 1. 角色定位

`shap/explainers/` 的 10 个文件（4400 行）是通用解释器的全部本体：基类 `Explainer`（`shap/explainers/_explainer.py:22`）承担选型分派、调用管线与序列化，8 个算法子类各回答一种「怎么估 Shapley 值」——精确枚举（`ExactExplainer`，`shap/explainers/_exact.py:23`）、核回归（`KernelExplainer`，`shap/explainers/_kernel.py:41`，**加权局部线性回归**，`shap/explainers/_kernel.py:42-47`）、采样（`SamplingExplainer`，`shap/explainers/_sampling.py:16`，**即 IME**，Strumbelj & Kononenko JMLR 2010，`shap/explainers/_sampling.py:17-18` 与 `shap/explainers/_sampling.py:20-22`）、对偶置换（`shap/explainers/_permutation.py:16`）、Owen 递归（`shap/explainers/_partition.py:17`）、用户自定义联盟（`shap/explainers/_coalition.py:20`，Winter 值）、加性模型直读（`shap/explainers/_additive.py:10`）与线性模型闭式（`shap/explainers/_linear.py:20`）。`shap/explainers/__init__.py:45-58` 的 `__all__` 现数 12 项，另挂 11 个旧短名别名（`shap/explainers/__init__.py:32-43`）与 GPU 后端 entry point 惰性加载（`shap/explainers/__init__.py:18-29`）。

## 2. 内部结构

**基类 `Explainer`（586 行）**。构造链四段：masker 自动包装（DataFrame/二维数组→`Partition` 或 `Independent`，`shap/explainers/_explainer.py:102-108`；tokenizer→`Text`，`shap/explainers/_explainer.py:109-116`；`{"mean","cov"}` 字典→`Independent`，`shap/explainers/_explainer.py:119-120`）→ transformers 管道/文本包装（层 5）→ link 校验（`shap/explainers/_explainer.py:174-178`）→ **自动选型**（`shap/explainers/_explainer.py:182-220`）：先按实现感知链探测 Linear→Tree→Additive（`shap/explainers/_explainer.py:187-194`），否则对可调用模型用启发式——Independent 掩码器且特征 ≤10→exact（`shap/explainers/_explainer.py:198-202`）、Partition ≤32→exact（`shap/explainers/_explainer.py:203-207`）、Text/Image 掩码器带聚类→partition（`shap/explainers/_explainer.py:208-211`）、兜底 permutation（`shap/explainers/_explainer.py:213`）。选中后**就地换类**：`self.__class__ = explainers.X` 再调子类 `__init__`（`shap/explainers/_explainer.py:223-303`），无工厂函数。`__call__`（`shap/explainers/_explainer.py:305-487`）逐行派发 `explain_row`（`shap/explainers/_explainer.py:376-400`），批大小自动取 `masker.default_batch_size` 否则 10（`shap/explainers/_explainer.py:358-362`），最后组装 `Explanation`（缺省特征名 "Feature N"，`shap/explainers/_explainer.py:467-468`）。load 对 KernelExplainer 特判读旧档 `"data"` 键（`shap/explainers/_explainer.py:565-568`）。

**ExactExplainer（381 行）**：无聚类时用 Gray 码枚举 2^M 联盟——相邻码只翻 1 位，掩码变化最小化重评估（掩码生成 `shap/explainers/_exact.py:342-360`，索引翻转编码 `shap/explainers/_exact.py:363-381`，C++ 求值入口 `shap/explainers/_exact.py:10`）；`interactions=True` 切 Shapley-Taylor 交互的 `_st` 内核（`shap/explainers/_exact.py:188-195`）。有聚类则枚举 partition 树 Owen 联盟，掩码序列经 `delta_minimization_order` 重排，注释实测平均每掩码只变 ~1.5 个特征（`shap/explainers/_exact.py:279-284`）。

**KernelExplainer（817 行，层 6 最大）**：把 SHAP 当**加权局部线性回归**解——Shapley 核权重 (M-1)/(i(M-i)) 成对×2（`shap/explainers/_kernel.py:440-444`），M≤30 且预算够就全子集枚举（`shap/explainers/_kernel.py:430-434` 与 `shap/explainers/_kernel.py:450-495`），否则随机采样已见掩码去重复用（`shap/explainers/_kernel.py:497-541`）。求解三段（`shap/explainers/_kernel.py:713-817`）：l1 特征选择（`"num_features(N)"`→`lars_path`、`aic/bic`→`LassoLarsIC`、float→`Lasso`，`shap/explainers/_kernel.py:721-755`）→ 末变量消元强制加和（`shap/explainers/_kernel.py:760-764`）→ 正则方程 `solve(X'WX, WX'y)`（`shap/explainers/_kernel.py:786`，奇异时 sqrt-W lstsq 回退）。

**SamplingExplainer（227 行）**：继承 KernelExplainer 的模型评估骨架，改用 IME 采样估计——对偶成对掩码（行 i 与 `-(i+1)`，`shap/explainers/_sampling.py:213-220`）单批 2×nsamples 次评估（`shap/explainers/_sampling.py:222-225`）；两轮方差最优样本分配（第二轮每次挪 ±2 给方差最大特征，`shap/explainers/_sampling.py:132-178`）；**Sherman-Morrison 公式**做岭校正保 sum-consistency（`shap/explainers/_sampling.py:184-195`，公式出处注释 `shap/explainers/_sampling.py:189-192`）。仅接受 identity link（`shap/explainers/_sampling.py:57-59`）。

**PermutationExplainer（285 行）**：前向+反向置换对偶采样，对至多二阶交互的模型精确（`shap/explainers/_permutation.py:19-21`）；差分在 `shap/explainers/_permutation.py:205-206` 一行前向一行后向。有聚类时 `partition_tree_shuffle` 走 C++，否则 `np.random.shuffle`（`shap/explainers/_permutation.py:178-183`）。

**PartitionExplainer（765 行）**：Owen 值递归。`owen` 主循环（`shap/explainers/_partition.py:283-431`）用优先队列按「输出变化幅度×权重」调度展开，交互项 (f11-f10-f01+f00) 留在内部节点（`shap/explainers/_partition.py:400-406`），预算耗尽时剩余整 subtree 差值按权重记账（`shap/explainers/_partition.py:331-335`），最后 C++ `lower_credit` 把内部节点信贷下放叶特征（`shap/explainers/_partition.py:267`）。聚类可逐行动态生成（`shap/explainers/_partition.py:236-238`）。

**CoalitionExplainer（536 行）**：用户给字典树（必需，`shap/explainers/_coalition.py:170-175`），按 Winter 递归 Owen 权重 1/(t·C(t-1,s))（`shap/explainers/_coalition.py:373-374`）展开兄弟全排列，唯一掩码先去重、每个只评一次（`shap/explainers/_coalition.py:256-268`），再查表加权和（`shap/explainers/_coalition.py:277-296`）。

**AdditiveExplainer（230 行）**：先验「模型本来就是加性的」——M+1 个单位掩码探测每特征偏移（`shap/explainers/_additive.py:72-81`），归因就是一次前向减偏移（`shap/explainers/_additive.py:138`）。仅支持 EBM（`shap/explainers/_additive.py:109-120`）。

**LinearExplainer（515 行）**：线性模型闭式解。interventional 口径 phi=(X-mean)·coef（`shap/explainers/_linear.py:413`）；correlation_dependent 口径用**分块矩阵恒等式**估变换矩阵（`shap/explainers/_linear.py:263-327`，逐置换秩 1 递推见 `shap/explainers/_linear.py:282-303`），重复共线组件先经 `duplicate_components` 分组投影（`shap/explainers/_linear.py:495-515`，判据 |2C_ij-C_ii-C_jj|<1e-8 见 `shap/explainers/_linear.py:505`）。它也是 `Impute` 掩码器的唯一包内用户（`shap/explainers/_linear.py:138-144`）。

## 3. 外部连接

- **上游**：masker/models 两层由基类构造链消费（层 4/5）；`MaskedModel`（层 3）是所有 explain_row 的求值器；`make_masks` 被 Partition/Coalition/Exact 三家共用（`shap/explainers/_partition.py:139`、`shap/explainers/_coalition.py:180`、`shap/explainers/_exact.py:268`）。
- **下游 C++**：`_cutils` 五入口——`compute_grey_code_row_values(_st)`（exact 专用）、`compute_exp_val`（kernel 专用，`shap/explainers/_kernel.py:709-711`）、`lower_credit`（全仓唯一活调用在 `shap/explainers/_partition.py:267`；`shap/plots/_text.py:417-430` 与 `shap/plots/_text.py:798-810` 各有一个同名本地 Python 复刻）、`_pt_shuffle_rec`（permutation）。
- **tests 消费**：每类解释器有专属测试（`tests/explainers/test_coalition.py` 还独占了 `create_partition_hierarchy` 的唯一消费，`shap/explainers/_coalition.py:349-365` 包内零调用）。
- **门面**：`shap/explainers/__init__.py:26-29` 的模块 `__getattr__` 让 `shap.GPUTreeExplainer` 首次访问才触发 entry point 加载（优先 cuda→rocm，`shap/explainers/__init__.py:16-23`）。

## 4. 数据流

一行数据进来：`Explainer.__call__` 拆行 → 算法类 `explain_row` → 构造 `MaskedModel`（如 `shap/explainers/_partition.py:224`）→ 算法产出掩码批次 → `fm(masks)` 经掩码器+link 得模型输出 → 差分加权成 values → 基类组装 `Explanation`。以 PartitionExplainer 为例：先算全零/全一基线（`shap/explainers/_partition.py:230-234`），`owen` 从树根入队，每弹一节点生成左右子掩码 m10/m01（`shap/explainers/_partition.py:363-366`）凑批调 `fm`（`shap/explainers/_partition.py:372-376`），把交互留在内部节点、子节点带 weight/2 重新入队（`shap/explainers/_partition.py:397-424`）；循环结束 `lower_credit` 下放，返回叶特征 values 加 hierarchical_values 全树副本（`shap/explainers/_partition.py:269-278`）。KernelExplainer 则走「采样→addsample 堆叠→solve 回归」三步，末变量消元保住 sum(phi)=f(x)-E[f]（`shap/explainers/_kernel.py:809`）。

## 5. 设计决策

- **就地换类代替工厂**：选型后直接 `self.__class__ = explainers.X`（`shap/explainers/_explainer.py:223-303`），调用方拿到的对象类型即算法；代价是栈帧里基类构造反复出现。
- **实现感知优先、启发式兜底**：选型先问「模型是什么」（Linear/Tree/Additive），再问「掩码器长什么样」（特征数/聚类/模态），两层都不命中才 permutation——用户零参数拿到合理算法，但换 masker 可能换算法族。
- **IME 的对偶采样+两轮分配**：成对正反掩码消方差（`shap/explainers/_sampling.py:213-220`），第一轮均分探方差、第二轮按方差挪样本（`shap/explainers/_sampling.py:132-178`）——比 Kernel 的均匀核权重更省评估。
- **预算即语义**：Partition/Permutation 的 max_evals 花完不是报错而是「降级记账」（剩余 subtree 整体差值入内部节点，`shap/explainers/_partition.py:331-335`）；Exact 才硬检查 2^M 上限（`shap/explainers/_exact.py:156-159`）。
- **加和性显式修补**：Kernel 末变量消元（`shap/explainers/_kernel.py:760-764`）、Sampling 的 Sherman-Morrison 校正（`shap/explainers/_sampling.py:184-195`）——回归/采样天然不保 Shapley 效率公理，各家各补一刀。

## 6. 新人提示

- **死代码三处（grep 现查零调用）**：`owen3`（`shap/explainers/_partition.py:433-594`，带预算翻转的未启用变体）、`output_indexes_len`（`shap/explainers/_partition.py:755-765`，只剩注释引用）、整段注释的 `owen2`（`shap/explainers/_partition.py:596-752`）——改 owen 前先确认没有别的入口。
- **`shap/explainers/_explainer.py:117` 是死分支**：`(masker is list or masker is tuple)` 拿实例与类对象比较恒 False，Composite 自动包装从未触发；用户要 Composite 只能手工传。
- **PermutationExplainer 种的是全局种子**：`np.random.seed(seed)`（`shap/explainers/_permutation.py:66`）改的是整个进程的随机态，同进程其他随机代码会被牵连。
- **基类 `pack_values(main_effects)` 写了两遍**（`shap/explainers/_explainer.py:412-418` 内 `shap/explainers/_explainer.py:413` 与 `shap/explainers/_explainer.py:415`），幂等所以无害，但读代码别被两行同款迷惑。
- **AdditiveExplainer 有不可达 return**：raise 之后紧跟 `return`（`shap/explainers/_additive.py:62-65`）；整个旧实现在文件尾注释区（`shap/explainers/_additive.py:149-230`）。
- **KernelExplainer 存档键名特殊**：load 读 `"data"` 不读 `"masker"`（`shap/explainers/_explainer.py:565-568`）——迁移旧档脚本时别按新键名找。
- **CoalitionExplainer 的组合爆炸在树宽不在深度**：兄弟全排列笛卡尔积（`shap/explainers/_coalition.py:469-472`），同层兄弟一多唯一掩码数指数涨；字典树必含全部特征（docstring 要求，`shap/explainers/_coalition.py:125-130`）。
- LinearExplainer 旧参数 `feature_dependence` 直接 ValueError 不许用（`shap/explainers/_linear.py:114-116`），新名 `feature_perturbation` 本身也已弃用（FutureWarning，`shap/explainers/_linear.py:118-123`）。
