# explain-06 · 树解释器（图谱层 7，2 文件）

## 1. 角色定位

树模型是 SHAP 唯一有「多项式时间精确解」的模型族，这两个文件（3450 行）就是它的全部：`shap/explainers/_tree.py` 的 `TreeExplainer`（`shap/explainers/_tree.py:141`）负责编排——把 20 余种第三方树模型统一解析成稠密数组、按 feature_perturbation 路由到「模型包原生 C++」或「自家 C 扩展」；`shap/explainers/pytree.py` 是算法的纯 Python 参考实现（docstring 自承 "primarily for illustration"，`shap/explainers/pytree.py:1-4`），把 Tree SHAP 论文的递归逐行写出来给读者对照。与通用解释器族（层 6）最大的不同：TreeExplainer **不走** `Explainer.__call__` 的逐行 explain_row 管线——掩码器只在构造时借来包背景数据（`shap/explainers/_tree.py:273-274`），求值全靠树结构本身解析。

## 2. 内部结构

**TreeExplainer 编排层（`shap/explainers/_tree.py:163-1029`）**。构造函数做四件事：掩码器收编（非 Independent 即 `InvalidMaskerError`，带聚类直接 `ExplainerError` 劝退，`shap/explainers/_tree.py:276-284`）；feature_perturbation 三态归一——`"auto"` 有背景数据选 interventional、没有就 tree_path_dependent（`shap/explainers/_tree.py:293-294`），显式 interventional 却不给数据先 FutureWarning 再降级（`shap/explainers/_tree.py:295-304`）；模型解析成 `TreeEnsemble`（`shap/explainers/_tree.py:323-330`，也接受手工 TreeEnsemble 直传）；期望值三路——log_loss 挂动态期望（按标签条件化，`shap/explainers/_tree.py:359-360`）、有背景数据就 `predict(data).mean(0)`（`shap/explainers/_tree.py:361-371`）、无背景就用叶权重和+base_offset（`shap/explainers/_tree.py:372-378`）。`link`/`linearize_link` 参数被显式忽略（FIXME GH#3513，`shap/explainers/_tree.py:171-173`）。

**求值双路由（`shap/explainers/_tree.py:649-810`）**。`shap_values` 先探短路：`tree_path_dependent` 且模型是 xgboost/lightgbm/catboost 且无背景数据时，直接调模型包自带的 C++ Tree SHAP（`_short_circuit` 方法，`shap/explainers/_tree.py:568-647`——xgboost 走 `pred_contribs=True`，lightgbm 走 `pred_contrib=True`，catboost 走 `get_feature_importance(fstr_type="ShapValues")`），尾列即期望值（`shap/explainers/_tree.py:633-640`）。短路失败才进自家扩展：`_cext.dense_tree_shap` 一次 21 个位置参数（`shap/explainers/_tree.py:759-781`）；`approximate=True` 换 Saabas 近似的 `dense_tree_saabas`（`shap/explainers/_tree.py:783-799`）。交互值 `shap_interaction_values`（`shap/explainers/_tree.py:834-959`）同样先试 xgboost 的 `pred_interactions` 捷径。输出空间由 `get_transform`（`shap/explainers/_tree.py:1767-1797`）映射成四码（码表 `shap/explainers/_tree.py:45-50`）。加和性校验 `assert_additivity` 容差 atol=rtol=1e-2（`shap/explainers/_tree.py:993`；失败时提示换 interventional，`shap/explainers/_tree.py:1000-1001`）。

**TreeEnsemble 解析动物园（`shap/explainers/_tree.py:1066-1723`）**。一条巨型 elif 链按 `safe_isinstance` 逐族认领：sklearn 全家（RF/ET/DT/GBM/HistGBM，HistGBM 的 `nodes` 命名元组逐字段手工翻译，字段表注释 `shap/explainers/_tree.py:1302`）、IsolationForest 走特化 `IsoTree`（`shap/explainers/_tree.py:1157-1170`，用 `_average_path_length` 重算叶值 `shap/explainers/_tree.py:2316-2327`）、pyspark 三型（treeWeights 加权，`shap/explainers/_tree.py:1420-1428`）、xgboost 四类（`_set_xgboost_model_attributes`，`shap/explainers/_tree.py:1725-1748`）、lightgbm/gpboost/catboost、NGBoost（model_output 传整数＝分布参数序号，`shap/explainers/_tree.py:1619-1621`；特征被重排过需映射回原列，`shap/explainers/_tree.py:1634-1638`）、treelite。解析完统一装配稠密数组：每树按 max_nodes 补 -1 哨兵（`shap/explainers/_tree.py:1673-1687`），任一节点权重 ≤0 就把 `fully_defined_weighting` 置 False（`shap/explainers/_tree.py:1712-1714`）——这是 `_validate_inputs` 里 path_dependent 资格检查的数据来源（`shap/explainers/_tree.py:544-555`）。objective/tree_output 名字映射表（`shap/explainers/_tree.py:1094-1120`）把各家损失名归一成 shap 内部词汇。

**SingleTree 六格式归一（`shap/explainers/_tree.py:1951-2297`）**。sklearn Tree（含 `missing_go_to_left` 缺失方向，`shap/explainers/_tree.py:1972-1973`）、新/旧两种 dict、pyspark 树（前序递归 buildTree；类别分裂 NotImplementedError，`shap/explainers/_tree.py:2051-2053`）、lightgbm dump 的 BFS（类别阈值编成位掩码 sum(2^(cat-1)) 且 threshold_type=1，`shap/explainers/_tree.py:2117-2123`）、xgboost 的 JSON 与文本 dump 两种（文本版切 `yes=/no=/missing=` 字符串，`shap/explainers/_tree.py:2220-2229`）。归一后若给了背景数据就 `_cext.dense_tree_update_weights` 原位重算节点权重（`shap/explainers/_tree.py:2254-2268`），零权重节点补 ε=1e-6 防 unwind_path 除零出 NaN（GH#3574，注释整段论证在 `shap/explainers/_tree.py:2270-2289`），最后 `compute_expectations` 递归把父节点值写成子节点加权平均（`shap/explainers/_tree.py:2291-2297`）。

**三个专用加载器**。`XGBTreeModelLoader`（`shap/explainers/_tree.py:2352-2613`）不经 xgboost API，直接 `save_raw(ubj)`+UBJSON 解码（`shap/explainers/_tree.py:2383-2385`）：base_score 按目标函数族换算链接（logistic→logit、gamma/poisson 等指数族→log，`shap/explainers/_tree.py:2419-2448`）；XGBoost 用 `<` 而 SHAP 用 `<=`，阈值 `np.nextafter` 向下挪 1 ULP（`shap/explainers/_tree.py:2511-2513`）；vector-leaf（每迭代树数不齐）直接拒绝（`shap/explainers/_tree.py:2401-2409`）。`CatBoostTreeModelLoader`（`shap/explainers/_tree.py:2616-2713`）把 oblivious 树的叶权自底向上 unravel 成完全二叉索引（`shap/explainers/_tree.py:2647-2666`）。`TreeliteModelLoader`（`shap/explainers/_tree.py:2716-2920`）最讲究：比较运算符 `>`/`>=` 要交换左右子（`shap/explainers/_tree.py:2826-2830`）、1 ULP 平移必须在原 dtype 里做完再升 float64（`shap/explainers/_tree.py:2832-2836`）、cat=0 撞 C 扩展 `1<<(cat-1)` 的 UB 用补码 0xFFFFFF+swap 修补（`shap/explainers/_tree.py:2866-2879`）、LightGBM 自定义 sigmoid 的 sigmoid_alpha 要同乘 base_score 与叶值（`shap/explainers/_tree.py:2784-2795`）。

**pytree.py 参考实现（530 行）**。核心三函数 `extend_path`/`unwind_path`/`unwound_path_sum`（`shap/explainers/pytree.py:265-319`）维护路径多项式权重；`tree_shap_recursive`（`shap/explainers/pytree.py:378-530`）是论文算法直译——hot/cold 分支按样本取值定（`shap/explainers/pytree.py:441-453`）、同特征重复分裂先 unwind 旧路径再重做（`shap/explainers/pytree.py:459-469`）、叶节点对路径上每个特征用 `unwound_path_sum` 取权重累加进 phi（`shap/explainers/pytree.py:431-436`）。numba `@jit` 装饰器全部被注释（`shap/explainers/pytree.py:264` 等，与 `shap/maskers/_image.py` 的 `_jit_` 前缀同代遗迹）。

## 3. 外部连接

- **上游**：`Explainer` 基类与 `maskers.Independent`（层 6/4）；`DenseData` legacy（层 3）；`decode_ubjson_buffer` 来自 `shap/explainers/other/_ubjson.py`（`shap/explainers/_tree.py:31`，层 8）。
- **下游 C++（`shap._cext`）五入口**：`dense_tree_shap`/`dense_tree_saabas`/`dense_tree_predict`/`dense_tree_update_weights`/`compute_expectations`（调用点 `shap/explainers/_tree.py:759-799`、`shap/explainers/_tree.py:1864-1880`、`shap/explainers/_tree.py:2254-2268`、`shap/explainers/_tree.py:2292-2297`；层 9 C++ 源按此对照），注意是 `_cext` 而非通用解释器的 `_cutils`，两个不同扩展模块。
- **模型包原生路由**：xgboost/lightgbm/catboost 的 `predict`/`get_feature_importance`（`shap/explainers/_tree.py:568-647`）。
- **tests 消费**：`tests/explainers/test_tree.py` 主行为、`tests/explainers/test_tree_bindings.py` 对 `_cext` 五入口逐函数数值断言、`tests/explainers/test_tree_independent_large_trees.py` 大树回归。
- **pytree.py 零消费者**：grep 含 tests 现查全仓无 import 与字面提及（`shap/explainers/_tree.py:2276` 注释提到同名的 `tree_shap_recursive`/`unwind_path`）——与 `shap/utils/image.py` 同级的纯参考模块；它顶层的 `TreeExplainer` 类与 `shap.TreeExplainer` 同名不同物且**不继承** `Explainer`（`shap/explainers/pytree.py:140-141`）。

## 4. 数据流

以解释一个 XGBClassifier 为例：构造时 `TreeEnsemble` 认领模型，`XGBTreeModelLoader` 从 UBJSON 原始字节里拆出每树的 children/features/thresholds/values（`shap/explainers/_tree.py:2487-2537`），`base_score` 经 logit 换算进 base_offset（`shap/explainers/_tree.py:2436-2437`），装配成 (num_trees, max_nodes) 稠密阵（`shap/explainers/_tree.py:1671-1723`）。求值时若无背景数据（path_dependent），X 包成 DMatrix 调 `booster.predict(pred_contribs=True)`（`shap/explainers/_tree.py:583-593`），返回矩阵尾列是期望值、其余是 phi（`shap/explainers/_tree.py:633-640`）；有背景数据（interventional）则走自家 `_cext.dense_tree_shap`，背景矩阵与缺失掩码一起进 C 层按叶覆盖度积分（`shap/explainers/_tree.py:759-781`）。树权重在两种口径下来源不同：path_dependent 用训练期 cover/Hessian（xgboost loader 的 `sum_hess`，`shap/explainers/_tree.py:2502`），interventional 用背景数据重算（`shap/explainers/_tree.py:2254-2268`）——同一棵树两套权重，正是两种 feature_perturbation 语义的分水岭。

## 5. 设计决策

- **双路由省力又保底**：模型包原生 C++（快、自家语义）优先短路，自家 C 扩展兜底所有包——代价是同一模型在两种路由下数值路径不同，xgboost 类别分裂只在原生路由可用（guard 注释，`shap/explainers/_tree.py:110-115`）。
- **稠密数组统一格式**：C 扩展只见 (num_trees, max_nodes) 六件套——格式适配全部压进 SingleTree/loader 层，C 层零分支。
- **阈值语义对齐靠 ULP**：`<` vs `<=`、比较符方向、原 dtype 精度三处坑都用 `np.nextafter`/swap 处理（`shap/explainers/_tree.py:2511-2513`、`shap/explainers/_tree.py:2826-2836`）——树归因对阈值边界敏感，差 1 ULP 样本就可能换叶子。
- **ε=1e-6 代替报错**：背景数据覆盖不满叶子时不再硬拦（GH#3574 前的行为），零权重补 ε 让 path_dependent 能跑且加和性 <1e-7（`shap/explainers/_tree.py:2270-2289`）——用可忽略偏差换可用性。
- **pytree 留作活教材**：慢 100 倍也不删，供逐行对照 C++——`shap/explainers/_tree.py:2276` 的 GH#3574 注释提到的 `tree_shap_recursive`/`unwind_path` 除零根因，对照本文件一目了然。

## 6. 新人提示

- **`shap/explainers/pytree.py` 不是内部后备**：它从不被 import，也不会在 C 扩展缺失时兜底——「纯 Python 实现」不是降级路径；其 `TreeExplainer` 也不继承 `Explainer`，序列化/`__call__` 协议全不同。
- **TreeExplainer 拒绝聚类**：传带聚类的 masker 直接 `ExplainerError`（`shap/explainers/_tree.py:281-284`）——要 Owen 值请去 `shap.Explainer` 自动选型。
- **GradientBoostingClassifier 仅二分类**（`shap/explainers/_tree.py:1368-1370`）；CatBoost 解析失败会**静默**把 trees 置 None 转走原生路由（`shap/explainers/_tree.py:1570-1571`），报错可能出现在很远的 predict 里。
- **XGBClassifier 的 sklearn 属性要透传给 DMatrix**（missing/n_jobs/enable_categorical/feature_types，`shap/explainers/_tree.py:2335-2349`），否则捷径路由的预测与用户直调不一致（GH#3313）。
- **interventional 无数据现在是警告不是错误**（`shap/explainers/_tree.py:295-304`），但 TODO 已写明 0.48 起改抛错——依赖降级行为的脚本要提前改。
- **`link` 参数被静默忽略**（`shap/explainers/_tree.py:171-173`），传了不报错也不生效；输出空间只能靠 model_output 四选一。
- **stump（单叶）lightgbm 树的 leaf_count 不存在**，权重置 0（FIXME 链 LightGBM#5962，`shap/explainers/_tree.py:2146-2151`）——path_dependent 下这种树期望值会退化。
- 自定义树模型两条路：dict 喂 `TreeEnsemble`（`shap/explainers/_tree.py:1122-1136`）或直接构造实例传入（`shap/explainers/_tree.py:323-328`）——后者是类别分裂树当前唯一走法。
