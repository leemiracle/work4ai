# explain-03 · MNIST 基线、STE 家族、最速下降、MergeMany 与 loss contour

## 1 角色定位

这七个文件是论文在 MNIST 上的「算法对比」横切面：activation matching（`src/mnist_mlp_activation_matching.py`，激活相关对齐，作者自注 broken）与 cosine similarity matching（`src/mnist_mlp_cosine_similarity_matching.py`，逐层余弦 LAP）是 weight matching 的两个基线；`src/mnist_mlp_ste.py`/`src/mnist_mlp_ste2.py` 用 straight-through estimator 把置换当可学习参数端到端训练（v1 学双随机矩阵、v2 学 B 端点+投影）；`src/mnist_mlp_steepest_descent.py` 不用 STE，对插值中点 loss 的斜率做显式坐标下降；`src/mnist_mlp_wm_many.py` 把「两模型对齐」推广到 32 个模型的 MergeMany 置换重心；`src/mnist_mlp_loss_contour.py` 在两模型张成的二维平面上画 loss 等高线，是「单盆地」论文图的直接来源。

## 2 内部结构

**activation matching（401 行）**。核心三步：`get_intermediates` 用 Flax `capture_intermediates` 只抓 `nn.Dense` 的中间激活（`src/mnist_mlp_activation_matching.py:165`）；`normalize_activations` 取激活过 ReLU（`src/mnist_mlp_activation_matching.py:176`）展平成 `(batch, 512)`；统计两遍——先 `OnlineMean.init(512)` 逐批算均值（`src/mnist_mlp_activation_matching.py:192`），再 `OnlineCovariance.init(a_mean, b_mean)` 固定均值累积协方差（`src/mnist_mlp_activation_matching.py:206`）。匹配目标在两种间切换：Pearson 相关被注释掉（`src/mnist_mlp_activation_matching.py:226`），实际用 `E_ab()`（内积期望，`src/mnist_mlp_activation_matching.py:229`），对每层 `linear_sum_assignment(maximize=True)`（`src/mnist_mlp_activation_matching.py:221`）。之后画 E[A B] 前后对比热图（`src/mnist_mlp_activation_matching.py:244-267`）、Pearson 热图（`src/mnist_mlp_activation_matching.py:269-292`）与特征均值-方差散点（`src/mnist_mlp_activation_matching.py:294-314`），置换经 `apply_permutation` 应用后走标准 25 点插值（`src/mnist_mlp_activation_matching.py:316-322`）。注意 docstring 的 TODO 第一条就是「everything here is broken!!!!」（`src/mnist_mlp_activation_matching.py:5`）。

**cosine similarity matching（310 行）**。`cosine_similarity` 是标准归一化内积（`src/mnist_mlp_cosine_similarity_matching.py:23-27`）；`match_filters`（`src/mnist_mlp_cosine_similarity_matching.py:29`）是**单向逐层贪心**：从第 0 层开始，对 `kernel.T`（行=隐单元）算余弦相似度矩阵做 LAP（`src/mnist_mlp_cosine_similarity_matching.py:45-47`），置换立即写回 `pbf_new`（注释强调必须用更新后的参数，`src/mnist_mlp_cosine_similarity_matching.py:44`），并同时改写本层 kernel/bias 与下一层 kernel 的对应行列（`src/mnist_mlp_cosine_similarity_matching.py:52-54`）；层数用 `kmatch("Dense_*/**", k)` 通配符探测（`src/mnist_mlp_cosine_similarity_matching.py:39`）。两个文件内自测：`test_cosine_similarity` 用 `cdist(metric="cosine")` 交叉验证（`src/mnist_mlp_cosine_similarity_matching.py:69-75`）、`test_match_filters` 断言置换后模型输出位级等价（`src/mnist_mlp_cosine_similarity_matching.py:102-103`）；`main` 前先跑测试（`src/mnist_mlp_cosine_similarity_matching.py:305-308`）。

**STE v1（355 行）**。可学习对象是三个 512×512 双随机矩阵：`permute_params_init` 用 `10 + uniform` 初始化再 Sinkhorn 归一（`src/mnist_mlp_ste.py:131`，+10 让初始接近均匀）；`sinkhorn_knopp_projection` 交替行/列归一并 clip 非负（`src/mnist_mlp_ste.py:117-125`，10 轮迭代）；`permute_params_apply` 的 `_P` 是教科书 STE：`stop_gradient(hard) + (soft - stop_gradient(soft))`（`src/mnist_mlp_ste.py:139-141`，注释直链 JAX 官方教程 `src/mnist_mlp_ste.py:138`），然后按连续置换矩阵改写各层 kernel（`Dense_i/kernel = P_{i-1}.T @ (m @ P_i)`，`src/mnist_mlp_ste.py:151-158`）。训练循环：每步先 `lsa` 把当前软置换硬化成置换矩阵（`src/mnist_mlp_ste.py:230-238`），`batch_eval` 对 `(model_a + permuted_b)/2` 中点求 loss（`src/mnist_mlp_ste.py:244`）并减去基线（`src/mnist_mlp_ste.py:249`），梯度只流经软置换；SGD 步后再投影回 Birkhoff 多面体（`src/mnist_mlp_ste.py:261-262`）；loss 非有限即 raise（`src/mnist_mlp_ste.py:283-284`）；最终置换取 `argsort(lsa(...))`（`src/mnist_mlp_ste.py:286`）。

**STE v2（340 行）**。docstring 说明演化：「Params represent the B endpoint and projection is inner product matching」（`src/mnist_mlp_ste2.py:1-2`）。不再学置换矩阵，而是**直接训练 B 端点参数**：`TrainState` 初始化为 model A 的参数（`src/mnist_mlp_ste2.py:209`）；每个 batch 先跑一次 `weight_matching` 把 model B 投影到当前参数坐标系（内积最大化，`src/mnist_mlp_ste2.py:226-232`，`init_perm=perm` 热启动）；`batch_eval` 里对当前参数与投影后参数做 STE 前向（`src/mnist_mlp_ste2.py:178-180`，中点 `lerp(0.5, ...)`）；训练目标是让 B 端点在 A 的盆地里下降——记录迄今最优置换（`src/mnist_mlp_ste2.py:240-243`）存 Artifact。250 epochs（`src/mnist_mlp_ste2.py:127`）远多于 v1 的 10（`src/mnist_mlp_ste.py:184`）。

**steepest descent（306 行）**。思路：直接最小化插值中点 loss 关于置换的目标。先算全训练集上 loss 对 model_a 参数的平均梯度（`src/mnist_mlp_steepest_descent.py:170-182`）与常量项 `<∇L, A>`（`src/mnist_mlp_steepest_descent.py:185`）；`lsa`（`src/mnist_mlp_steepest_descent.py:187`）对第 l 层置换构造代价矩阵 `(M1.T@N1 + M2@N2.T + outer(m1,n1)).T`（`src/mnist_mlp_steepest_descent.py:190`）——即斜率对该层置换的线性化；主循环与 weight_matching 同构：随机层序坐标下降 100 轮（`src/mnist_mlp_steepest_descent.py:223-233`），判据换成斜率下降（`newL < oldL - 1e-12`，`src/mnist_mlp_steepest_descent.py:229`），`calc_slope`（`src/mnist_mlp_steepest_descent.py:210`）做双重校验（`src/mnist_mlp_steepest_descent.py:235`）。层数硬编码 4（`src/mnist_mlp_steepest_descent.py:201`）。

**wm_many（364 行）**。自包含（本地复制 MLPModel/make_stuff/load_mnist，`src/mnist_mlp_wm_many.py:49`/`:64`/`:26`，make_stuff 多了 `dataset_logits`，`src/mnist_mlp_wm_many.py:99-112`）。`__main__` 起 32 个模型（`src/mnist_mlp_wm_many.py:123`），每个用 seed 控制、只看随机一半训练集（`src/mnist_mlp_wm_many.py:147-149`）、Adam 1e-3 训 100 epochs（`src/mnist_mlp_wm_many.py:126-127`）；对照 naive 平均（`src/mnist_mlp_wm_many.py:188`）；`match_many`（`src/mnist_mlp_wm_many.py:211`）是 MergeMany 不动点：轮流把每个模型 weight-match 到**其余模型的均值**（`src/mnist_mlp_wm_many.py:215-221`），L₂ 距离不再下降即收敛（`src/mnist_mlp_wm_many.py:225`），最后取均值得 barycenter（`src/mnist_mlp_wm_many.py:233`）；产出可靠性图（reliability diagram）：个体/naive/ensemble/MergeMany 四条校准曲线（`src/mnist_mlp_wm_many.py:277-293`），存 `figs/`（`src/mnist_mlp_wm_many.py:363-364`）。

**loss contour（277 行）**。拉 v15/v16 两个模型（`src/mnist_mlp_loss_contour.py:50-57`）做 weight matching（`src/mnist_mlp_loss_contour.py:61-67`）；用 `ravel_pytree` 展平成向量（`src/mnist_mlp_loss_contour.py:77-79`），构造二维基：basis1 = naive 方向 `B-A`，basis2 = rebasin 方向去掉 basis1 分量（Gram-Schmidt，`src/mnist_mlp_loss_contour.py:86-92`）；Sobol 采样 2048 个点（`src/mnist_mlp_loss_contour.py:98-100`）逐点评估 test loss（`src/mnist_mlp_loss_contour.py:102-106`）；三角剖分插值画等高线（loss cap 在 0.55 防饱和，`src/mnist_mlp_loss_contour.py:115`）；三个白 x 标 A、naive B、rebasin B（`src/mnist_mlp_loss_contour.py:139-146`），箭头与 Git Re-Basin 文本框（`src/mnist_mlp_loss_contour.py:247`）拼出论文招牌图。

## 3 外部连接

七个文件都消费 `mnist_mlp_train.py` 的三件套与 `weight_matching.py`/`utils.py`；但**三个文件悬空导入**已改名的 `mnist_mlp_run`：`src/mnist_mlp_cosine_similarity_matching.py:16`、`src/mnist_mlp_steepest_descent.py:16`、`src/mnist_mlp_ste.py:18`——三者的 `load_model` 都用 `init_train_state(PRNGKey(0), -1, model)` 三参签名（`src/mnist_mlp_cosine_similarity_matching.py:211`、`src/mnist_mlp_steepest_descent.py:145`），说明旧版 `mnist_mlp_run.py` 曾有此函数（现 `mnist_mlp_train.py` 没有），改文件名时签名也换了。另一个隐藏断裂：`src/mnist_mlp_ste.py:202` 与 `src/mnist_mlp_steepest_descent.py:161` 调 `load_datasets(smoke_test_mode=...)`，而现版 `load_datasets()` 无参（`src/mnist_mlp_train.py:85`）——即使修好 import 也会 TypeError。相对地，ste2 是干净的：直接 `from mnist_mlp_train import ...`（`src/mnist_mlp_ste2.py:19`）。`activation_matching` 与 `loss_contour` 也从 `mnist_mlp_train` 导入（`src/mnist_mlp_activation_matching.py:27`、`src/mnist_mlp_loss_contour.py:18`）。

## 4 数据流

基线/STE 家族的通用尾部与主实验一致：拉两个 Artifact 模型 → 匹配（每种算法产出自己的 `model_b_permutation` Artifact，如 `src/mnist_mlp_ste.py:289`）→ 25 点 naive/clever 插值出曲线。差异全在「置换从哪来」：activation 用激活二阶统计（E[A B]）；cosine 用权重行向量几何；STE v1 用梯度下降学双随机矩阵再硬化；STE v2 反过来学参数、每步用 weight_matching 做投影；steepest descent 用中点斜率的线性化做 LAP。wm_many 的数据流是星型：32 个模型两两无关训练 → match_many 轮流向「其余模型均值」对齐 → 收敛后取均值 → 与 naive/ensemble 比校准。loss_contour 只读两个固定 Artifact（v15/v16），输出是图不是 Artifact。

## 5 设计决策

- **E[A B] vs Pearson**（推断）：Pearson 需要方差归一，对低方差（半死）单元会放大噪声；E[A B] 直接对齐激活内积，与 weight matching 的 `w_a @ w_b.T` 同构（`src/weight_matching.py:215`），所以作者在 `src/mnist_mlp_activation_matching.py:226-229` 切换到后者。
- **STE 的双向技巧**：`_P` 让前向用硬置换、反向用软矩阵的梯度（`src/mnist_mlp_ste.py:139-141`）；每步后投影回 Birkhoff 多面体（`src/mnist_mlp_ste.py:261-262`）保证参数始终近似双随机。
- **v2 的动机**（推断）：v1 学 512×512 矩阵、优化空间与模型参数解耦但梯度间接；v2 直接在参数空间学 B 端点、用现成的 `weight_matching` 当投影算子（`src/mnist_mlp_ste2.py:226`），把「学置换」变成「学模型+正交投影」——代码也更短。
- **MergeMany 用「其余模型均值」做匹配目标**：对齐到均值等价于最小化到所有其它模型的平均 L₂（`src/mnist_mlp_wm_many.py:215-216`），这是置换重心的自然不动点定义；收敛判据直接用 L₂ 下降量（`src/mnist_mlp_wm_many.py:225`）而非分配目标值。
- **cosine 基线逐层串行不迭代**：一次前向扫过（`src/mnist_mlp_cosine_similarity_matching.py:42-54`），不做 weight_matching 式的外层迭代——作为「便宜基线」定位。

## 6 新人提示

- 读这组文件的顺序建议：cosine（最简单）→ activation（统计量前置知识）→ ste v1（STE 机制）→ ste2（对照演化）→ steepest → wm_many → loss_contour。
- `mnist_mlp_cosine_similarity_matching.py:305-308` 的「先测试后 main」是全仓少见的自测执行点；`test_match_filters` 的位级等价断言（`src/mnist_mlp_cosine_similarity_matching.py:102-103`）是理解「置换不改变函数」的最短路径。
- activation matching 虽标 broken，但其 `capture_intermediates` 用法（`src/mnist_mlp_activation_matching.py:163-166`）与 OnlineCovariance 两遍统计流程（`src/mnist_mlp_activation_matching.py:189-216`）是可复用的样板。
- **新坑（任务书未列）**：`src/mnist_mlp_loss_contour.py:226-227`/`:232-233` 在画图时 `plt.imread` 从 emojipedia 的 HTTPS URL 现场下载 ✅/❌ emoji 图——离线环境这一步会直接失败；且输出目录 `figs/` 若不存在 savefig 也会报错（`src/mnist_mlp_loss_contour.py:276`）。wm_many 同样写 `figs/`（`src/mnist_mlp_wm_many.py:363`）。
- `steepest_descent` 与 `weight_matching` 的主循环结构逐行相似（`src/mnist_mlp_steepest_descent.py:223-233` vs `src/weight_matching.py:204-228`），对比两者代价矩阵的构造（梯度线性化 vs 权重内积）能最快理解算法差异。
