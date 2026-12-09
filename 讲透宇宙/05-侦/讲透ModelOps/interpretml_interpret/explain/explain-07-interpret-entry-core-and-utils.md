# explain-07 · interpret 入口、core 基类与工具层：门面、ctypes 桥与数据清洗

> 覆盖图谱层 8（interpret入口与core基类，9 文件）与层 9（interpret工具层utils，17 文件）：`__init__.py`、`_version.py`、`develop.py`、`core/{__init__.py,_sklearn.py,base.py,templates.py}`、`data/{__init__.py,_response.py}`、`utils/` 全部 17 模块。

## 1 角色定位

Python 侧的「腰部」：向上是 `from interpret import show` 的门面（`__init__.py`），向下是 ctypes 绑定（`utils/_native.py` 的 `Native` 类把 60 条 C API 逐条包成方法），中间是全仓复用的三样基础设施——**解释器基类协议**（`core/base.py` 的 Explainer/Explanation 抽象）、**数据清洗怪兽**（`utils/_clean_x.py` 4409 行，把 numpy/pandas/稀疏/dict/字符串列统一成内部 schema）、**一批小工具**（链接函数、种子、隐私噪声、解释器选择器）。读懂这一层，任何 explain_* 输出的数据形状与任何 glassbox 模型的输入预处理就都通了。

## 2 内部结构

**入口**：`__init__.py:6` `from ._version import __version__`（`_version.py:5` 即 `0.7.8`）、`:7` `from .visual._interactive import ...`——`show`/`preserve`/`set_visualize_provider` 等顶层 API 全是可视化层的转发。`develop.py` 是隐藏子命令 `interpret develop`：`:33` `get_option` / `:37` `set_option`（选项存全局字典）、`:45` `print_debug_info`、`:78` `dynamic_system_info`、`:118` `static_system_info`、`:162` `debug_mode`（开启原生库 debug 日志落盘）、`:202` `register_log`——诊断「libebm 加载失败/崩溃」的第一站。**入口文件的「薄」是刻意设计**：`__init__.py` 只做版本与转发两件事，submodule（glassbox/blackbox/perf/…）按需导入——`from interpret import show` 不会连带拉起 sklearn/pandas 任何可选依赖，冷启动开销压到最低，这也是两层包拆分（explain-01）在模块组织上的落点。

**core 基类**：`core/base.py:23` `DataExplainer`（ABCMeta，解释器协议）、`:39` `BaseExplanation`（解释结果协议）；`core/templates.py:7` `FeatureValueExplanation`——绝大多数解释器的统一输出模板（data/overall/perf 三类图 + selector 元数据）。协议的三个关键属性：解释器声明 `explainer_type`（`blackbox`/`greybox`/`glassbox`…）与 `available_explanations`（如 `["local", "global"]`），每个声明必须对应一个 `explain_local`/`explain_global` 方法——ext 校验器（`ext/extension.py:16` 起的 `_is_valid_*`）查的正是这套 duck-typing 契约，而非基类继承；解释对象则携带 `visualize_data`（`visual/_inline.py:57` 按它选图型）与 selector（`_explanation.py:94`/`:138` 生成）。`core/_sklearn.py:82` `_is_classifier` / `:93` `_is_regressor`——sklearn 探测（本仓对 sklearn 依赖收口在 `core/_sklearn.py` 一处）。`core/__init__.py` 仅版权行。

**data 解释器**：`data/_response.py:28` `Marginal`（边际散点+均值线）＋`:145` `MarginalExplanation`；`:309` `ClassHistogram` ＋ `:381` `ClassHistogramExplanation`。`data/__init__.py:4` 只导出这两个——数据类解释器家族就到此为止。

**ctypes 桥（`utils/_native.py`）**：`:27` `class Native` 把 `libebm.h` 的常量（`:29` `FLOAT64_TO_INT64_MAX`、`:31-57` 各类 Flags）与 60 条函数镜像成类成员；`:102` `__init__` 现读加载逻辑——`:963` 先找 `{lib_path}/libebm{.so/.dywin}`，失败则按平台回落到 wheel 内置名（`:971` `libebm_linux_x64` / `:973` `linux_arm` / `:975` `win_x64` / `:977` `mac_x64` / `:979` `mac_arm`，`.dll` 对应 `.pyd` 约定）；`:107` `get_native_singleton(is_debug=False)` 全局单例（debug 走另一份带符号库）。代表方法：`:438` `measure_impurity`、`:477` `purify`、`:559` `cut_uniform`、`:573` `cut_quantile`、`:593` `cut_winsorized`、`:643` `discretize`。

**数据清洗（`utils/_clean_x.py` 4409 行，全仓最大 Python 文件）**：两个入口 `:1304` `unify_columns_schematized`（有 feature_type schema）与 `:3785` `unify_columns_nonschematized`（无 schema 自动推断）；内部一族 `_process_*` 分派器——`:501` `_process_column_initial_nonschematized`、`:581` `_process_continuous_strings`（字符串列解析为数值）、`:623` `_process_arrayish_nonschematized`、`:809` `_process_numpy_column_nonschematized`、`:856`/`:1106` pandas 两路、`:1138`/`:1174` 稀疏两路、`:1223` dict 列。配套 `utils/_clean_simple.py:53` `clean_dimensions`（维度一致性）与 `:237` `typify_classification`（标签类型化）。

**其余工具**（`utils/`）：`_unify_data.py:21` `unify_data`（X/y 统一入口）；`_unify_predict.py:27` `determine_classes` / `:134` `unify_predict_fn`（把任意 predict 函数包成统一签名）；`_link.py:21` `identify_task` / `:29` `link_func` / `:137` `inv_link`（镜像 C 侧 `DetermineLinkFunction.cpp:220`/`:313` 的字符串表）；`_explanation.py:94` `gen_global_selector` / `:138` `gen_local_selector` / `:171` `gen_name_from_class`——`show()` 下拉框的数据源；`_histogram.py:35` `make_all_histogram_edges`（C 侧 `GetHistogramCutCount` 的消费端）；`_synthetic.py:9` `make_synthetic`（分类可视化时的合成散点）；`_shap_common.py:14` `shap_explain_local`（blackbox `_shap.py` 与 greybox `_shaptree.py` 的公共本地解释包装）；`_SPOTgreedy.py:14` `SPOT_GreedySubsetSelection`（SPOT 贪心子集选择，类别特征最优合并的 Python 侧研究实现）；`_measure_mem.py:11` `total_bytes`（`_ebm.py:1778` `estimate_mem` 的基础）；`_misc.py:21` `normalize_objective`（目标名规范化，喂 C 注册表）/ `:37` `safe_isinstance` / `:49` `clean_index`；`_seed.py:7` `normalize_seed` / `:40` `increment_seed`（跨 bag 种子推进）；`_purify.py:18` `purify`（C 净化的入口）；`_privacy.py:20` `calc_classic_noise_multi` / `:69` `calc_gdp_noise_multi` / `:79` `private_numeric_binning`（DP 噪声计算，消费方在 `privacy/_dpebm.py`）。`utils/__init__.py` 同样仅版权。

## 3 外部连接

- `Native`（`_native.py:27`）被 `glassbox/_ebm_core/_boost.py:29`、`_preprocessor.py`、`_measure_interactions.py` 与 `_purify.py:18` 消费——全仓唯一的 C 入口。
- `FeatureValueExplanation`（`core/templates.py:7`）是 `blackbox/*`、`greybox/*`、`perf/*`、`data/*` 及 `_ebm.py` 的 `EBMExplanation` 的共同祖先；`visual/_inline.py:57` `_build_viz_figure` 按它的 `visualize_data` 字段选图。
- `_clean_x.py` 的输出（schema 化的 column dict）直接进 `_ebm_core/_compressed_dataset.py:15` `bin_native`。
- `develop.py` 挂在 `python/interpret-core/setup.py` 的 console_scripts（`interpret` 命令的子命令派发）。

## 4 数据流

一次 `ebm.fit(X, y)` 的 Python 侧前置：`unify_data`（`_unify_data.py:21`）→ `unify_columns_schematized/nonschematized`（`_clean_x.py:1304`/`:3785`）逐列 `_process_*` 落成 `{name, role, type, np_data}` → EBMPreprocessor 分箱（`_native.py` 的 cut_*）→ `bin_native` 压缩 → `_boost.py:29` `boost()` 在 C 侧循环（每轮回调 Python 的早停判断）。解释侧：`explain_global/local` 产出 `FeatureValueExplanation` 族对象 → `gen_global_selector`/`gen_local_selector`（`_explanation.py:94`/`:138`）拼下拉元数据 → `show()` 渲染。预测侧：`determine_classes`（`_unify_predict.py:27`）+ `unify_predict_fn`（`:134`）把第三方模型的 predict 包装成黑盒解释器可用的统一函数。

黑盒解释器的数据流另有两条辅助线：其一，直方图与合成散点——`make_all_histogram_edges`（`_histogram.py:35`）消费 C 侧 `GetHistogramCutCount`（`interpretable_numerics.cpp:1833`）的切点建议，`make_synthetic`（`_synthetic.py:9`）在分类可视化需要二维投影时生成合成点；其二，SHAP 公共包装——`shap_explain_local`（`_shap_common.py:14`）统一 lime 式的输出组装，让 `_shap.py`（kernel）与 `_shaptree.py`（tree）两条产品线共享同一套「贡献矩阵→Explanation 对象」的落盘逻辑，重复代码被压到一处。

## 5 设计决策

1. **sklearn 依赖单点收口**：全仓对 sklearn 基类的引用集中在 `core/_sklearn.py`，其余模块只 import 这一处——未来脱离 sklearn 或版本迁移只动一个文件。
2. **清洗按「schematized 与否」双入口而非运行时开关**：`_clean_x.py` 两个顶层函数各走各的 `_process_*` 族，代价是文件巨大（4409 行），收益是每条路径可独立测试、避免分支叠加。
3. **库名双轨制**（`_native.py:963`/`:971-979`）：优先加载开发环境的 `libebm.so`，找不到再按平台回落 wheel 内置静态名——同一份代码兼容「源码装」与「pip 装」两种布局，且 debug 单例（`:107`）可换带符号库。
4. **链接函数表两侧镜像**：`_link.py:21` 与 `DetermineLinkFunction.cpp` 各维护一份字符串↔枚举——改动必须双侧同步，这是文档化的已知债。
5. **`develop.py` 做成模块而非散装脚本**：环境信息、日志注册、debug 模式一站式，降低用户报障的来回沟通成本。

## 6 新人提示

- 「我的 dataframe 里有 mixed type 列报错」类 issue，90% 落在 `_clean_x.py` 的 `_process_pandas_column_nonschematized`（`:1106`）与 `_process_continuous_strings`（`:581`）交界处；先复现列类型再读对应分支。
- `interpret develop` 的 `debug_mode`（`develop.py:162`）能把原生库日志重定向到文件——C 侧崩溃先开它。
- 改 `_native.py` 任何签名必须对着 `libebm.h` 的声明逐字核对（参数顺序/ctypes 类型），错一个就是段错误而非 Python 异常。
- `_explanation.py` 的 selector 决定 `show()` 界面里能切换哪些条目——「图表少了某项」先查 selector 生成而非渲染。
- `_clean_x.py` 4409 行别通读，按入口+列类型二分定位；行数口径若见他处写 4410，系多算 1。
- 写第三方模型包装时用 `safe_isinstance`（`_misc.py:37`）判类型——直接 isinstance 对「另一个进程装的同名库」会误判，这是黑盒解释器能接住 sklearn/xgboost/lightgbm 各版本的原因之一。
- `unify_predict_fn`（`_unify_predict.py:134`）对分类模型期待「返回 (n, k) 概率矩阵」——自定义 predict 返回标签列表时会静默走错分支，先看 `determine_classes`（`:27`）的输出再排查。
- 换 numpy 大版本后 EBM 训练崩溃：`install_requires` 钉的是 `numpy>=1.25`（`setup.py:209`）无上界，ABI 层问题先 `interpret develop`（`develop.py:78` `dynamic_system_info`）打印环境再报 issue。
- `develop.py:45` `print_debug_info` 一条命令可导出「版本+平台+库名+加载路径」全套——issue 模板要的环境信息它全给，别手抄。
- 黑盒解释器「同一个模型两次解释结果不同」：LIME/SHAP kernel 内部各有随机采样且默认不固定种子——对结果做统计断言前先在构造器固定随机性。
- `_synthetic.py:9` 的合成散点只用于分类可视化（真实特征高维无法直出二维），别把它当数据增强或隐私保护——它不进训练。
