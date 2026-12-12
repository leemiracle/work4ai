# explain-02 · 包门面、解释对象、序列化与基础工具（图谱层 2＋层 3，18 文件）

## 1. 角色定位

这 18 个文件是全仓的「数据结构层」：图谱层 2（4 文件）定义 shap 对外是什么——包门面 `shap/__init__.py`、通用返回对象 `Explanation`、save/load 协议 `shap/_serializable.py`、link 函数 `shap/links.py`；图谱层 3（14 文件）是公共地基——`shap/utils/` 十件套（general/clustering/exceptions/masked_model/legacy/show_progress/types/warnings/image/transformers）加 `shap/actions/` 三件。任何解释链路的终点都是这里的 `Explanation`；通用解释器驱动的都是这里的 `MaskedModel`。

门面三关键：版本号由 setuptools-scm 动态生成，`shap/__init__.py:20-25` 先试 `_version`、失败回退 `"0.0.0-not-built"`；matplotlib 缺失不炸导入，`shap/__init__.py:35-41` 用 `UnsupportedModule` 把 plots 整体降级；GPU 解释器不进顶层导入，`shap/__init__.py:152-157` 的模块级 `__getattr__` 在首次访问 `shap.GPUTreeExplainer` 时才查 entry point。

## 2. 内部结构

**层 2 四件**。`shap/_explanation.py`（1163 行）：`OpHistoryItem` 记录每次操作的 name/args/prev_shape/collapsed_instances（`shap/_explanation.py:36-43`）；`MetaExplanation` 元类（`shap/_explanation.py:46`）让**类级**访问返回 OpChain（`Explanation.hclust` 在 `shap/_explanation.py:98`），与实例方法两套语义——实例 `.abs` 立即算（`shap/_explanation.py:704`），类 `.abs` 返回待执行链（`shap/_explanation.py:53`）。`__init__`（`shap/_explanation.py:220-237`）15 个参数经 `compute_output_dims`（`shap/_explanation.py:945-976`）推断输出维后塞进 `Slicer`（`shap/_explanation.py:293-308`），此后 14 个属性全是 Slicer 透传（`shap/_explanation.py:312-460`）。`shap/_serializable.py`（201 行）：`Serializer.__enter__` 连写三帧 pickle、以 `END_BLOCK___` 定界（`shap/_serializable.py:57-64`、`shap/_serializable.py:66-68`）；`Deserializer.__enter__` 三重校验（`shap/_serializable.py:119-156`），`__exit__` 遇不认识的新版本字段一次跳 100 项找定界符（`shap/_serializable.py:158-166`）；`_instantiated_load` 用 `getfullargspec` 丢掉旧存档多余键（`shap/_serializable.py:39-45`）。`shap/links.py`（31 行）只有 identity 与 logit（`shap/links.py:10-12`、`shap/links.py:22-24`，logit 内 clip 1e-15），inverse 挂在 `shap/links.py:19` 与 `shap/links.py:31`。

**层 3 十四件**分四组：
- **归因地基**：`shap/utils/_general.py`（364 行）——`shapley_coefficients`（`shap/utils/_general.py:38-42`，ExactExplainer 的 Shapley 权重源）、`convert_name`（`shap/utils/_general.py:45-70`，支持 `"rank(N)"` 魔法串按归因绝对值均值取第 N、`"sum()"` 求和伪特征）、`sample`（0.42 起从有放回改无放回，docstring `shap/utils/_general.py:194-198` 明言破坏跨版本可复现；请求数超总量原样返回 X，`shap/utils/_general.py:214-220`）、`safe_isinstance`（`shap/utils/_general.py:224-278`）、`OpChain` 本体（`shap/utils/_general.py:297`）、`suppress_stderr`（`shap/utils/_general.py:357-364`）。`shap/utils/_clustering.py`（243 行）——`partition_tree` 加 1e-8 噪声破对称（`shap/utils/_clustering.py:25`）；`partition_tree_shuffle` 下沉 `_cutils._pt_shuffle_rec`（`shap/utils/_clustering.py:30-49`）；`hclust` 在 `metric="auto"` 且给了 y 时自动切 `xgboost_distances_r2`（`shap/utils/_clustering.py:205-213`；该函数 `shap/utils/_clustering.py:64` 用「一个特征的 XGBoost 模型能否被另一特征预测」定义非对称冗余距离），普通 metric 分支同样注噪（`shap/utils/_clustering.py:235`）。`shap/utils/_masked_model.py`（462 行）是通用解释器执行核心（§4 详述）。`shap/utils/_exceptions.py`（60 行）10 个异常类，类定义行分布在 `shap/utils/_exceptions.py:1` 到 `shap/utils/_exceptions.py:57`。
- **兼容层**：`shap/utils/_legacy.py`（277 行）是从旧 iml 库继承的容器族——`kmeans`（`shap/utils/_legacy.py:10-51`：SimpleImputer 补缺、KMeans 钉 `n_init=10`、`round_values` 把中心点吸附回真实观测值）；`DenseData`/`SparseData`/`Instance`/`Model`/`Link` 五族与 `convert_to_*` 适配器（`shap/utils/_legacy.py:156-235`）；`convert_to_model` 为规避 sklearn feature_names 警告 deepcopy 模型并把 `feature_names_in_` 置 None（`shap/utils/_legacy.py:122-129`）；`convert_to_link` 报错文案仍写旧库名 "iml.Link"（`shap/utils/_legacy.py:277`）。
- **小工具**：`shap/utils/_show_progress.py` 的 `ShowProgress[T]` 泛型迭代器 10 秒后才出进度条、此前只累计 `unshown_count`（`shap/utils/_show_progress.py:30-36`、工厂 `shap/utils/_show_progress.py:48-55`）；`shap/utils/_types.py` 有全仓唯一 PEP 695 `type` 别名语句（`shap/utils/_types.py:9`）；`shap/utils/_warnings.py`（4 行）仅 `ExperimentalWarning`；`shap/utils/transformers.py`——`SENTENCEPIECE_TOKENIZERS` 四件名单（`shap/utils/transformers.py:3-8`）、`is_transformers_lm` 以「类型是否在 HF 两个 MAPPING 的 values 里」判定（`shap/utils/transformers.py:21-24`）、`parse_prefix_suffix_for_tokenizer` 用空串编码探测边界 token（`shap/utils/transformers.py:34`，奇数个边界 token 断言失败 `shap/utils/transformers.py:59`）、`getattr_silent` 临时关 verbose 再取属性并处理 HF 把 None 存成字符串 "None" 的怪 bug（`shap/utils/transformers.py:91-92`）。
- **动作实验**：`shap/actions/_action.py` 的 `Action` 基类只有 cost 与 `__lt__` 比较；`ActionOptimizer`（`shap/actions/_optimizer.py:11`）用优先队列做统一代价搜索，构造即警告 alpha 状态（`shap/actions/_optimizer.py:14`），超 `max_evals` 抛 `ConvergenceError`（`shap/actions/_optimizer.py:41-44`）。

## 3. 外部连接

- **层 3 → C++ 扩展**：`shap/utils/__init__.py:1` 从 `.._cutils` 取 `delta_minimization_order`；`shap/utils/_masked_model.py:8-13` 取掩码四函数；`shap/utils/_clustering.py:16` 取 `_pt_shuffle_rec`。
- **消费关系**（grep -rln 含 tests 现查）：`make_masks`＝Partition/Coalition/Exact 三解释器＋tests；`OpChain`＝`shap/_explanation.py`、`shap/explainers/_partition.py`、`shap/plots/_bar.py`、`shap/plots/_heatmap.py`、`shap/plots/_utils.py`；`shapley_coefficients` 与 `delta_minimization_order` 唯一包内消费者都是 `shap/explainers/_exact.py`；`approximate_interactions` 消费者＝`shap/plots/_scatter.py`；`hclust` 消费者＝`shap/maskers/_tabular.py:86`（Partition 掩码器的聚类）与 `shap/plots/_heatmap.py:13`（经 `Explanation.hclust()` 延迟求值）。
- **legacy 的金主是 KernelExplainer 与旧绘图**：`shap/explainers/_kernel.py:25-32` 一次导 8 名；`shap/plots/_force.py:26` 导 6 名；`shap/explainers/_sampling.py:10`、`shap/explainers/_tree.py:28`、`shap/plots/_decision.py:11`、`shap/plots/_image.py:20`、`shap/__init__.py:99`（kmeans）各取所需。
- **两个「全仓零调用方」实证**（grep 含 tests/）：`shap/utils/image.py` 无任何 import（`shap/plots/_image.py` 是另一文件）；`suppress_stderr` 只有定义与导出。`xgboost_distances_r2` 包内调用方只有 `hclust` 自己（`shap/utils/_clustering.py:213`）。

## 4. 数据流

**归因主循环（`MaskedModel`）**：构造时缓存 masker 的 `invariants` 与行列形状（`shap/utils/_masked_model.py:27-56`）。`__call__`（`shap/utils/_masked_model.py:58-72`）按 masks 维度分流——1D 且 masker 支持 delta masking 走 `_delta_masking_call`，否则 `_convert_delta_mask_to_full` 展开成全布尔矩阵（`shap/utils/_masked_model.py:292-310`）。`_full_masking_call`（`shap/utils/_masked_model.py:74-172`）按批循环：与上一掩码 XOR 得增量（`shap/utils/_masked_model.py:91`），增量恰 1 bit 走单索引快路径（`shap/utils/_masked_model.py:92-94`）；非 `immutable_outputs` 必须深拷贝防覆写（`shap/utils/_masked_model.py:99-100`）；用 `invariants` 判定真正变化的背景行（`shap/utils/_masked_model.py:110-121`）只把这些行喂模型（`shap/utils/_masked_model.py:129-137`）。link 非线性且开 `linearize_link` 时首次调用按背景输出算 `link_reweighting` 权重（`shap/utils/_masked_model.py:152-154`；权重函数 `shap/utils/_masked_model.py:445-462` 取 L2 范数最小的解）。`main_effects`（`shap/utils/_masked_model.py:258-283`）用增量掩码逐个单开特征差分得主效应。

**Explanation 操作链**：`__getitem__`（`shap/_explanation.py:472`）把索引里的 OpChain 先 apply（`shap/_explanation.py:489-494`）、numpy 整型转 Python int（`shap/_explanation.py:563-564`），2D output_names 因 Slicer 不支持走了手写展平（`shap/_explanation.py:498`，FIXME 见 §6）。数值归约统一走 `_numpy_func`（`shap/_explanation.py:659-701`）：切片折叠对应轴、弹掉刚压入的切片历史（`shap/_explanation.py:665-667`），再套 numpy 函数并补 op_history。`sample` 切片后把历史改写成 "sample"（`shap/_explanation.py:784`）。`cohorts(int)` 用 `DecisionTreeRegressor` 按决策路径自动分群（`shap/_explanation.py:1121-1154`），群操作由 `Cohorts.__getattr__` 收集绑定方法、`__call__` 统一执行（`shap/_explanation.py:1089-1115`）。

**序列化流**：save 时解释器把自己 pickle 三帧加定界；load 时按块名对读、校验后逐参注入——新旧版本兼容靠 `getfullargspec` 参数名过滤加「跳 100 项」容错扫描。

## 5. 设计决策

- **一份对象两种求值时机**：实例方法立即算、类方法返回 OpChain 延迟到绘图时算（`shap/_explanation.py:46-101`）——`order=Explanation.abs.mean(0)` 不必提前物化排序数组，代价是同名在实例/类上语义不同，新人极易混淆。
- **nanobind 替换 numba 后的安全网**：`_validate_build_fixed_inputs`（`shap/utils/_masked_model.py:313-337`）docstring 明言「native workers index unchecked」，把 numpy 花式索引原本会抛的错前置到 Python 侧；`_validate_clustering`（`shap/utils/_masked_model.py:405-420`）用 `_MAX_CLUSTERING_DEPTH = 30_000`（`shap/utils/_masked_model.py:400-402`，注释说明是拿退化链探测的 C++ 栈深）拒绝过深聚类树；索引数组显式 `np.int64`（Windows `dtype=int` 是 int32，`shap/utils/_masked_model.py:430-431`）；float32/64 按结果自动选（`shap/utils/_masked_model.py:343-344`），`shap/utils/_masked_model.py:358-361` 注释逐句论证与旧 numba 实现逐元素等价。
- **噪声即特性**：`partition_tree`（`shap/utils/_clustering.py:25`）与 `hclust` 普通 metric 分支（`shap/utils/_clustering.py:235`）都注 1e-8 高斯噪声——对称/重合数据会让 scipy 聚类退化，用确定小噪声换稳定性。
- **旧世界不拆**：`_legacy.py` 是 iml 时代遗产，但 KernelExplainer 与 force/decision 绘图深度依赖，只能供着。
- **惰性门面**：GPU 后端按需解析、matplotlib 缺失整体降级——裸环境 `import shap` 不拉重依赖。

## 6. 新人提示

- **`shap/utils/image.py` 是死模块**：全仓（含 tests）无 import；其 `make_dir` 还有个坑——「已存在则清空」只 `os.remove` 文件（`shap/utils/image.py:40-43`），目录含子目录直接 `IsADirectoryError`。别往里加代码。
- **自定义 Action 子类必须覆写 `__str__`**：基类 `__repr__` 调 `self.__str__()`（`shap/actions/_action.py:15-16`），不覆写则 `object.__str__` 反过来调 `__repr__`——打印即 RecursionError。
- 按 2D output_names 字符串索引时，新对象的 feature_names 被塞成 data 副本（`shap/_explanation.py:525` 自注 FIXME "probably a bug"）；下游绘图对这种对象要自备特征名。
- 排序 API 认 `convert_name` 两串魔法：`"rank(0)"`＝按平均 |SHAP| 最大特征（`shap/utils/_general.py:56-60`），`"sum()"`＝求和伪特征（`shap/utils/_general.py:63-64`）。
- `sample()` 语义断点在 0.42（`shap/utils/_general.py:194-198`）：老数字复现需旧版本，同 seed 跨版本不保证一致。
- `suppress_stderr` 目前零调用方，无测试覆盖；`ActionOptimizer` 包内也仅门面导出＋tests 使用，均为「半休眠」代码。
- 改 `MaskedModel` 批处理先读 `shap/utils/_masked_model.py:110-137`：「只评估变化行」是通用解释器对昂贵模型唯一的提速手段，改错即性能雪崩。
