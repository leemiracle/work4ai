# explain-08 · TreeSHAP C++ 引擎（图谱层 9，5 文件）

## 1. 角色定位

这 5 个文件（2297 行）是 `shap/explainers/_tree.py` 全部下沉计算的落点——`TreeExplainer` 把各家树模型归一成 (num_trees, max_nodes) 稠密数组后在此求 SHAP 值。分工四层：`shap/cext/_cext.cc` 是 nanobind 入口注册五个函数（`shap/cext/_cext.cc:5`）；`shap/cext/tree_shap_bindings.h` 是 CPU/GPU 两后端共享的形状校验与适配层（自承 "Both backends expose the same Python signature and buffer contract."，`shap/cext/tree_shap_bindings.h:112`）；`shap/cext/tree_shap.h` 是 legacy 核心——递归 path-dependent、迭代 independent、Saabas 近似三算法加总分派（文件头注明 arXiv 1802.03888 与 Hugh Chen 2018 致谢，`shap/cext/tree_shap.h:1-6`）；`shap/cext/interventional_tree_shap.h` 与 `shap/cext/quadrature_tree_shap.h` 是两个实验性重写（`enable_experimental=True` 时接管），分别对应 interventional 与 path-dependent 口径。注意 `backends/shap-cuda/shap_cuda/cext/` 下的同名头是符号链接，真身只此一份。

## 2. 内部结构

**绑定层（144 行）**。数组契约：输入可拷贝成连续存储、输出绝不许转换（写临时副本会丢结果，`shap/cext/tree_shap_bindings.h:14-15`），故只读别名四个加可变 `OutputArray`（`shap/cext/tree_shap_bindings.h:16-21`）。legacy 结构体用可变指针收只读输入，适配靠 `input_data` 的 const_cast（`shap/cext/tree_shap_bindings.h:32-37`）。`make_tree`（`shap/cext/tree_shap_bindings.h:46-78`）按 single_tree 标志收 2 维或 3 维 values 并逐数组校验；`make_data`（`shap/cext/tree_shap_bindings.h:80-100`）要求 R 与 R_missing 同 presence、列数同 X。语义校验在模板 `bind_dense_tree_shap`（`shap/cext/tree_shap_bindings.h:113-143`）：independent 必须给背景数据（`shap/cext/tree_shap_bindings.h:127-129`）、解释损失必须给 y（`shap/cext/tree_shap_bindings.h:130-133`）。**GIL 全程保留**——注释直言 "Retain the GIL: the CPU implementation calls Python's stderr API."（`shap/cext/tree_shap_bindings.h:134`）。

**legacy 核心（1257 行）**。两个 POD：`TreeEnsemble`（`get_tree` 按 max_nodes 切单树视图 `shap/cext/tree_shap.h:57-73`；is_leaf 即 children_left<0 `shap/cext/tree_shap.h:75-77`）与 `ExplanationDataset`（`shap/cext/tree_shap.h:80-101`）。路径元素 `PathElement` 带 zero/one fraction 与多项式权重（`shap/cext/tree_shap.h:107-115`）。类别分裂 `category_in_threshold` 是 `1<<(cat-1)` 位掩码与阈值按位与（`shap/cext/tree_shap.h:155-158`）——cat=0 即 `1<<-1` 未定义行为，treelite loader 的 0xFFFFFF 补丁就是绕它。路由 `tree_predict` 三分支：缺失走 default、type 0 走 `<=`、type 1 走位掩码（`shap/cext/tree_shap.h:173-181`）。三算法：**Saabas**（`shap/cext/tree_shap.h:266-291`）沿单路径记 `value[next]-value[curr]` 给分裂特征（`shap/cext/tree_shap.h:285-287`）；**递归 path-dependent**（`shap/cext/tree_shap.h:385-485`）是论文算法——路径压进三角布局缓冲（`shap/cext/tree_shap.h:401-402`）、叶按 `w*(one_fraction-zero_fraction)*condition_fraction` 累加（`shap/cext/tree_shap.h:417`）、同特征重复分裂先 unwind 再重做（`shap/cext/tree_shap.h:448-457`）、双子递归分传 one_fraction=1/0（`shap/cext/tree_shap.h:471-483`），核心三函数在 `shap/cext/tree_shap.h:322-383`；**迭代 independent**（`tree_shap_indep`，`shap/cext/tree_shap.h:567-922`）用显式栈状态机逐 (x,r) 对求精确期望差，叶权重查 `memoized_weights`（`shap/cext/tree_shap.h:686-692`），贡献累加在 `shap/cext/tree_shap.h:881`。外层 `dense_independent`（`shap/cext/tree_shap.h:954-1096`）把树重排成带父指针的 `Node`（依赖未用槽为负，`shap/cext/tree_shap.h:969-976`）、预算权重表 1/(n·C(n-1,m))（`shap/cext/tree_shap.h:991-996`）、**多输出靠外层多遍**（注释 "only handles single output models" `shap/cext/tree_shap.h:566`，循环在 `shap/cext/tree_shap.h:1005`）、非线性输出按割线斜率逐背景重标定（`shap/cext/tree_shap.h:1054-1061`）后除 num_R 平均（`shap/cext/tree_shap.h:1078-1080`）。

**实验 interventional 重写（500 行）**。闭式系数替代递归：叶联盟多项式 t^a(1-t)^b 积分后前景特征分 1/(a·C(a+b,a))、背景特征分 -1/(b·C(a+b,b))（`shap/cext/interventional_tree_shap.h:21-23`），`Coefficients` 表逐因子相乘防溢出（`shap/cext/interventional_tree_shap.h:44-46`）。`Traversal`（`shap/cext/interventional_tree_shap.h:89-174`）：x/r 分歧且特征未指派才双子递归计 a+1/b+1（`shap/cext/interventional_tree_shap.h:142-157`），否则按已指派 source 走单边（`shap/cext/interventional_tree_shap.h:159-161`）。第二个算法 `Patterns` 把可达叶的路径特征编成 16 位模式，**唯一前景模式×唯一背景模式**平摊全部行的工作（设计出处 WOODELF background SHAP，`shap/cext/interventional_tree_shap.h:199-211`；16 位上限 `shap/cext/interventional_tree_shap.h:213-215`）；位组合的玩家/dummy/不可达四规则写在 `shap/cext/interventional_tree_shap.h:310-315`（双零不可达跳过 `shap/cext/interventional_tree_shap.h:328`）。总入口 `Explain` **逐树分流**：无 transform 且路径特征 ≤16 且 `PreferPatterns` 成立才走模式算法（`shap/cext/interventional_tree_shap.h:483-491`）；成本模型 `sqrt(leaves)*(1.5n+0.5r)<=n*r` 为四数据集拟合（留一稳定、最差 2.0-2.3x，`shap/cext/interventional_tree_shap.h:456-460`，公式 `shap/cext/interventional_tree_shap.h:461-465`）。transform 情形按背景行分开累计再逐对重标定（`shap/cext/interventional_tree_shap.h:396-398`），背景 margins 只预算一次（`shap/cext/interventional_tree_shap.h:406-409`）。

**实验 quadrature 重写（321 行）**。把 path-dependent 的路径多项式改成 Gauss-Legendre 数值积分（论文 Quadrature-TreeSHAP，arXiv 2605.04497，`shap/cext/quadrature_tree_shap.h:15-17`）：m 个不同路径特征→被积式次数 m-1→ceil(m/2) 个积分点即精确（`shap/cext/quadrature_tree_shap.h:54-56`，`RuleSize` 在 `shap/cext/quadrature_tree_shap.h:68-71`），节点/权重 Newton 迭代现算（64 轮上限、容差 1e-15，`shap/cext/quadrature_tree_shap.h:38-44`）。`BranchWeight` 保留极小正概率而非上游 float32 地板（注释自承 float32 地板会改变稀有分支归因，`shap/cext/quadrature_tree_shap.h:73-78`）；基线从叶+cover 递推而非信根值（`shap/cext/quadrature_tree_shap.h:91-93`）。`Runner` 模板（`shap/cext/quadrature_tree_shap.h:110-242`）按深度分 workspace（`shap/cext/quadrature_tree_shap.h:146-148`），`Visit` 递推基函数并算交互对（`shap/cext/quadrature_tree_shap.h:150-215`）；交互矩阵最后对称化 0.5*(a+b) 并把对角扣掉同行交互和（`shap/cext/quadrature_tree_shap.h:252-262`）。每树只备一次 rule/ratios/mean（`shap/cext/quadrature_tree_shap.h:288-299`），单输出特化分流（`shap/cext/quadrature_tree_shap.h:301-305`）。

## 3. 外部连接

- **上游唯一生产消费者** `shap/explainers/_tree.py`（导入 `shap/explainers/_tree.py:34`；七调用点＝正常值 `shap/explainers/_tree.py:759`、交互值 `shap/explainers/_tree.py:935`、saabas `shap/explainers/_tree.py:783`、predict `shap/explainers/_tree.py:1864`、update_weights `shap/explainers/_tree.py:2256`、compute_expectations `shap/explainers/_tree.py:2292`）；`enable_experimental` 经 getattr 透传（`shap/explainers/_tree.py:780`）。benchmark/ 零引用。
- **tests（未入图）**：`tests/explainers/test_tree_bindings.py:8` 直 import `_cext`，五入口参数化数值断言（期望值表 `tests/explainers/test_tree_bindings.py:86-90`）＋只读输入/noconvert/形状/交互形状/背景标签逐项测（`tests/explainers/test_tree_bindings.py:106-190`）；`tests/explainers/test_tree.py:3027` monkeypatch `dense_tree_shap` 验证分派。
- **构建**：`CMakeLists.txt:90-92` 的 NOMINSIZE 注释实证——GCC 下 -Os 让 path-dependent TreeExplainer 慢约 40%；C++17 钉在 `CMakeLists.txt:98`。
- **与 `_cutils` 是两个独立扩展**：本层 `_cext` 只服务树路径；通用解释器走 `shap/cutils/`（层 10）。
- `shap/explainers/pytree.py:93`、`shap/explainers/pytree.py:111`、`shap/explainers/pytree.py:134` 对 `shap._cext` 的引用全在注释里——纯 Python 参考实现并不调用它。

## 4. 数据流

一条样本 x 进总分派 `dense_tree_shap`（`shap/cext/tree_shap.h:1231-1257`）：path_dependent 走 `shap/cext/tree_shap.h:1102-1125`——逐树切片、根值入偏置列、递归把路径多项式权重乘叶值累进 phi，多树靠 Shapley 线性性相加。independent 走 `dense_independent`——内层逐背景行 r，`tree_shap_indep` 沿 x 与 r 的合流/分歧路径显式入栈出栈，分歧特征各分得组合系数份叶值，最后对 num_R 平均。实验版换内核不换布局：interventional 版把「分歧才递归、一致顺走」压成线性可达节点数（循环序让每棵树驻缓存，`shap/cext/interventional_tree_shap.h:417-418`）；quadrature 版单遍树遍历同时出主效应与交互（基函数递推 `shap/cext/quadrature_tree_shap.h:161-164`）。交互值 legacy 路线是逐特征 on/off 两遍 `tree_shap` 取差折半（`shap/cext/tree_shap.h:1190-1200`）。

## 5. 设计决策

- **稠密数组契约让 C 层零分支**：C++ 不知道 xgboost/lightgbm/sklearn 的存在，模型差异全消化在 loader 层——代价是 max_nodes 补 -1 哨兵的内存开销与 Node 重排。
- **三算法共存而非替换**：legacy 两算法保底，两个实验命名空间并行重写，经同一 `enable_experimental` 旗标切换（`shap/cext/tree_shap.h:1242-1251`）；interventional 版注释明言对齐旧布局 "Matches dense_independent's output layout"（`shap/cext/interventional_tree_shap.h:478-479`）。
- **GIL 不放**：进度条调 `PySys_WriteStderr` 与 `PyObject_CallMethod`（`shap/cext/tree_shap.h:933`、`shap/cext/tree_shap.h:943-947`）——为打日志牺牲 Python 线程并行；10 秒内还不显示（`shap/cext/tree_shap.h:928`）。实验重写已不含 Python API 调用，但绑定层契约没改。
- **类别分裂处理不一致**（见第 6 节）：`tree_predict`/递归/两实验版都查 `threshold_types`（`shap/cext/quadrature_tree_shap.h:228-230`、`shap/cext/interventional_tree_shap.h:68`），唯独 Saabas 不查。
- **实验版的工程讲究**：系数表按树实际深度建而非信 max_depth 元数据（`shap/cext/interventional_tree_shap.h:176`）；quadrature 的 workspace 跨行复用、每行单遍（`shap/cext/quadrature_tree_shap.h:271-272`）。

## 6. 新人提示

- **interventional＋interactions＝静默全零**：总分派对 independent+interactions 只往 stderr 打一行 "does not support interactions!" 就 return（`shap/cext/tree_shap.h:1239-1245`），`out_contribs` 保持 Python 侧 np.zeros 初值；而 Python 侧的 path_dependent 断言被整行注释掉（`shap/explainers/_tree.py:877`）——`shap_interaction_values` 在 interventional 模式返回全零矩阵，不抛错。
- **Saabas 忽略类别分裂**：`tree_saabas` 只做裸 `x[feature] <= threshold` 比较（`shap/cext/tree_shap.h:276-282`），不查 `threshold_types`——LightGBM 类别树的位掩码阈值被当数值比较后路径走错。Python 侧只挡了 xgboost 类别（`shap/explainers/_tree.py:752`）；LightGBM 的 "approximate=True is not supported" 断言只在无背景数据的短路路径上（`shap/explainers/_tree.py:603`）——interventional＋LightGBM＋approximate 静默产出错误归因。
- **`shap/cext/tree_shap.h` 不直接 include Python.h**：PySys_WriteStderr 等符号全靠 tree_shap_bindings.h 先引 nanobind 的包含顺序养活，单独拿走编译会失败。
- **`Node` 字段曾是 int16**："node indices can exceed 2^15 - 1, see GH#3486"（`shap/cext/tree_shap.h:544`）——超 32767 节点的树在老版静默溢出。
- **权重表 [0][0]=inf 但永不读**：`memoized_weights` 从 n=0 起算 1/(0·1)，读点都有 N!=0 守卫（`shap/cext/tree_shap.h:685-690`）。
- `tree_shap.h` 尾部才 include 两个实验头（`shap/cext/tree_shap.h:1225-1226`）——它们依赖前面的 `TreeEnsemble` 定义，挪到文件头编译失败。
- `SHAP_INTERVENTIONAL_FORCE` 宏可强制算法选择做基准（1=traversal/2=patterns，`shap/cext/interventional_tree_shap.h:450-453`），默认 0 自动分流。
