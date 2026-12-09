# InterpretML（interpretml/interpret）Onboarding

> 基于仓内 HEAD 003136e 源码与 `.understand-anything/` 图谱（1276 节点 / 2298 边 / 16 层 / 16 步 tour）写成。所有行号锚均为 `nl -ba` 现读核实；「图谱层 N」指 knowledge-graph.json 的层编号。字数口径＝不计空格字符。

## 1. 这是什么项目

InterpretML 是微软可解释机器学习（XAI）的旗舰 Python 包，`README.md:1` 的标题就是 `# InterpretML`。它的核心卖点是 `README.md:37` 引入的 Explainable Boosting Machine（EBM）——一个精度逼近 XGBoost/LightGBM、但每个特征贡献都是一张可直接阅读的评分曲线的「玻璃盒」梯度提升模型。安装即 `pip install interpret`（`README.md:32`）。

除 EBM 之外，`README.md:51` 的 Supported Techniques 一节罗列了全家族技术，代码上分成六个子包：

- **玻璃盒**（模型本身可解释）：`python/interpret-core/interpret/glassbox/__init__.py:4-19` 导出 EBM 家族（`EBMModel`/`EBMClassifier`/`EBMRegressor`/`ExplainableBoostingClassifier`/`ExplainableBoostingRegressor`）＋回调 `CallbackAction`、`EBMPreprocessor`、`measure_interactions`、`merge_ebms`，以及线性（`_linear.py:434` `LinearRegression`、`:480` `LogisticRegression`）、决策树（`_decisiontree.py:622` `ClassificationTree`、`:573` `RegressionTree`）、决策列表（`_skoperules.py:111` `DecisionListClassifier`）与 APLR（`_aplr.py:54` `APLRRegressor`、`:393` `APLRClassifier`）。
- **黑盒**（事后解释任意模型）：`blackbox/__init__.py:4-7` 四个——`LimeTabular`、`PartialDependence`、`MorrisSensitivity`、`ShapKernel`。
- **灰盒**（解释树模型内部）：`greybox/__init__.py:4-5` 两个——`ShapTree`、`TreeInterpreter`。
- **perf**（模型性能）：`perf/__init__.py:4-5` 导出 `PR`、`ROC`、`CalibrationCurve`、`RegressionPerf`。
- **data**（数据分布）：`data/__init__.py:4` 只有 `ClassHistogram` 与 `Marginal` 两个。
- **privacy**（差分隐私 EBM）：`privacy/__init__.py:4-10` 导出 `DPEBMClassifier`/`DPEBMModel`/`DPEBMRegressor` 及两个 `DPExplainable*` 别名。

另有一套 `ext/` 插件机制（entry_points 动态发现第三方解释器，见第 7 节）。

版本与许可：`python/interpret-core/interpret/_version.py:5` `__version__ = "0.7.8"`，与 `python/interpret-core/setup.py:13` 的 `version = "0.7.8"`、前端 `shared/vis/package.json:3` 的 `"version": "0.7.8"` 三处钉同一版；基准子项目 `python/powerlift/pyproject.toml:7` 独立为 `version = "0.1.12"`。MIT 许可，致谢名单在 `README.md:139`（Acknowledgements，详细名单在 `ACKNOWLEDGEMENTS.md`），引用格式在 `README.md:162`（Citations）。README 共 831 行（`README.md:831` 是末行），其中 162–777 行全是文献：`README.md:595` 起 Videos / External links / Papers / Books / External tools / Contact 六节——一半篇幅是学术资源列表，代码信息集中在前 160 行。

成熟度线索：仓内有三个 `tests/` 目录（`python/interpret-core/tests/`、`python/powerlift/tests/`、`shared/libebm/tests/`）与 `.github/` CI 工作流，均未入图谱（`.understandignore` 裁剪）；治理文档齐全（`GOVERNANCE.md:1` Governance Policy、`MAINTAINERS.md:1` Maintainers、`CONTRIBUTING.md:1`、`CHANGELOG.md:1` 821 行更新日志）。

## 2. 五分钟架构

以 `README.md:65-92` 的三段示例为主线走一遍数据流：

1. 用户写 `from interpret.glassbox import ExplainableBoostingClassifier`（`README.md:70`），`ebm.fit(X_train, y_train)`（`README.md:73`）。
2. `fit` 主体在 `python/interpret-core/interpret/glassbox/_ebm.py:538`，核心委托给 `glassbox/_ebm_core/_boost.py:29` 的 `boost()`：它把预处理后的 numpy 数组指针交给 `python/interpret-core/interpret/utils/_native.py:27` 的 `Native`（ctypes 门面，`:107` `get_native_singleton` 单例加载 libebm 动态库）。
3. C 侧边界是 `shared/libebm/inc/libebm.h`——`:313-510` 用 `EBM_API_INCLUDE` 宏声明了 60 条纯 C 函数；`BoosterShell.cpp:183` 的 `CreateBooster` 建立训练器。
4. 每一轮 boosting：`GenerateTermUpdate.cpp:724` 生成当前项的最优更新（内部按维度分派零维/一维/多维/随机四路），`ApplyTermUpdate.cpp:34` 把更新写回样本分数与张量。计算内核按 zone 分派（`compute/Registration.hpp:107` 的字符串注册表，运行时 `compute_accessors.cpp:91` `DetectInstructionset` 探测指令集后在 cpu_64 / avx2_32 / avx512f_32 / cuda_32 里选）。
5. 训练完 `ebm.explain_global()`（`_ebm.py:2224`）/ `explain_local()`（`_ebm.py:2511`）产出 Explanation 对象；`from interpret import show`（`README.md:81`）→ `visual/_interactive.py:137` `show()` → `provider/_environment.py` 探测宿主（Colab/Binder/SageMaker/Kaggle/VSCode/Databricks 等 12 个 `_detect_*`）→ 默认走 `visual/_inline.py:221` `render()` 输出一段引用 `shared/vis/` 构建的 interpret-inline JS 包的 HTML，notebook 里内联渲染交互图表。

一句话：**Python 做数据清洗与 API 门面，C++ libebm 做 boosting 数值计算，JS 前端做渲染**，三者以 ctypes 纯 C ABI 与 webpack 单文件 bundle 为胶水。

## 3. 目录地图

图谱 16 层（名称取自 `layers.json` / `onboard-input.json`，层内文件数合计 256）可归并成五组：

| 组 | 图谱层（文件数） | 代表文件锚 |
|---|---|---|
| 根与构建 | 层01 根目录治理与原生构建（13）、层02 Python打包与仓库脚本（12） | `README.md`、`build.sh:5`、`python/interpret-core/setup.py:13`、`scripts/Makefile:64` |
| libebm C++ 内核 | 层03 C API与核心对象（25）、层04 数据集与分箱（19）、层05 boosting与分区（20）、层06 随机数与内部支撑（16）、层07 计算区与目标函数（32）——合计 112 | `shared/libebm/inc/libebm.h:313`、`BoosterShell.cpp:183`、`CutQuantile.cpp:2415`、`GenerateTermUpdate.cpp:724`、`compute/Registration.hpp:107` |
| interpret Python 包 | 层08 入口与core基类（9）、层09 工具层utils（17）、层10 玻璃盒模型（8）、层11 EBM核心Python层（17）、层12 黑盒与灰盒解释器（9）——合计 84 | `python/interpret-core/interpret/__init__.py:6`、`utils/_native.py:27`、`glassbox/_ebm.py:506`、`blackbox/_lime.py:16` |
| 前端与可视化 | 层13 perf插件与provider 的 provider 部分（共 16）、层14 visual可视化层（8）、层15 前端interpret-inline（7） | `visual/_interactive.py:137`、`visual/_udash.py:31`、`shared/vis/package.json:2` |
| powerlift | 层16 Powerlift基准子项目（28） | `python/powerlift/powerlift/bench/benchmark.py:18` |

其中 libebm 112 文件、interpret 包 84、powerlift 28、vis 7、根与脚本 25。`docs/`、`R/`（R 语言绑定）、三个 `tests/` 与 `.github/` 均被 `.understandignore` 裁掉未入图。

## 4. 核心子系统深读

### ① C API 边界（图谱层 3）

`libebm.h` 用 `EBM_API_INCLUDE`（`:21` 非 Windows 为 `extern`，`:46` Windows 为 `__declspec(dllimport)`）声明 60 条导出函数，` :313` `SetLogCallback`、`:314` `SetTraceLevel`、`:315` `GetTraceLevelString` 是头三条通用工具，`:499` `CreateInteractionDetector`、`:509` `FreeInteractionDetector`、`:510` `CalcInteractionStrength` 是末三条。两组门面：Booster 侧 `BoosterShell.hpp:29` 类定义 + `BoosterShell.cpp:61` `Create`（从已存在的 `BoosterCore` 派生轻壳）、`:77` `FillAllocations`、`:183` `CreateBooster`、`:337` `CreateBoosterView`（更轻的只读视图）、`:381` `GetBestTermScores`、`:455` `GetCurrentTermScores`、`:529` `FreeBooster`；Interaction 侧 `InteractionShell.cpp:49` `Create`、`:91` `CreateInteractionDetector`、`:218` `FreeInteractionDetector`。**一个 BoosterCore 可挂多个 Shell/View**——这是外层 bag（多 BoosterShell 共享一个 Core）的实现基础。

### ② 核心对象

`BoosterCore.hpp:30` / `BoosterCore.cpp:139` `Free`、`:264` `Create`；`InteractionCore.cpp:143` `Create`、`:357` `InitializeInteractionGradientsAndHessians`。数据集 `DataSetBoosting.cpp:49` `InitGradHess`、`:98` `InitSampleScores`、`:374` `InitTermData`、`:729` `InitBags`、`:1095` `InitDataSetBoosting`（总入口）。三组 inner bag 结构：`DataSetInnerBag.hpp:22`、`TermInnerBag.hpp:21`、`SubsetInnerBag.hpp:19`。张量 `Tensor.cpp:25` `Allocate`、`:235` `Expand`、`:461` `Add`、`:748` `IsEqual`——每个 term 一张多维评分表。

### ③ boosting 主循环（图谱层 5）

`GenerateTermUpdate.cpp:724` 是 C API 入口，按 term 维度分派：`:161` `BoostZeroDimensional`（截距）、`:224` `BoostSingleDimensional`、`:290` `BoostMultiDimensional`、`:676` `BoostRandom`。一维分区在 `PartitionOneDimensionalBoosting.cpp:479` `FindBestSplitGain`；多维走 `PartitionMultiDimensionalTree.cpp:1127` 与 `PartitionMultiDimensionalCorner.cpp:557` / `PartitionMultiDimensionalStraight.cpp:532` / `PartitionMultiDimensionalFull.cpp:132` 三种交互近似（后两个返回 double 交互得分而非 ErrorEbm）。`ApplyTermUpdate.cpp:34` 入口、`:515` `GetTermUpdate`。配套 `InitializeGradientsAndHessians.cpp`、`DetermineLinkFunction.cpp:27` `DetermineTask`、`:63` `DetermineLinkFunction`（任务/链接函数枚举表）。交互强度 `CalcInteractionStrength.cpp:119`。

### ④ 分箱（图谱层 4）

C 侧五个导出：`Discretize.cpp:223`、`CutQuantile.cpp:2415`（3196 行，全仓最大 C++ 文件；核心是 `:383` `BuildNeighbourhoodPlan` 与 `:1494` `TreeSearchCutSegment`）、`CutUniform.cpp:368`、`CutWinsorized.cpp:39`、`ConvertAddBin.cpp:24`——分箱算法独立于 boosting，可单独经 C API 调用。Python 侧 `glassbox/_ebm_core/_preprocessor.py:73` `EBMPreprocessor`、`:556` `construct_bins`，推理用 `_bin.py:38` `eval_terms`、`:200` `ebm_predict_scores`；ctypes 绑定在 `utils/_native.py:559` `cut_uniform`、`:573` `cut_quantile`、`:593` `cut_winsorized`、`:643` `discretize`。

### ⑤ zone 注册机制（图谱层 7）

`compute/Registration.hpp:60` `ParamBase` / `:77` `FloatParam` / `:92` `BoolParam` / `:107` `Registration`（目标+参数打包成字符串键）/ `:248` `RegistrationPack`（按 zone 装袋）/ `:394-397` `Register<>` 模板。登记表 `compute/objectives/objective_registrations.hpp:40-58` `RegisterObjectives()` 共 11 条（`:46` `rmse_log` 旁注 `TODO: future removal`）。内核实现按 zone：`compute/cpu_ebm/cpu_64.cpp`（基准）、`avx2_ebm/avx2_32.cpp`、`avx512f_ebm/avx512f_32.cpp`（32 位浮点 SIMD）、`cuda_ebm/cuda_32.cu`（GPU）。每个 zone 必须提供的内核签名声明在 `compute/zoned_bridge_cpp_functions.hpp:14`；运行时 `compute_accessors.cpp:91` `DetectInstructionset`（`:154` `IsFMA3`）选 zone。

### ⑥ Python EBM 层（图谱层 10、11）

`glassbox/_ebm.py:506` `BaseEBM` 方法面：`:538` `fit`、`:1778` `estimate_mem`、`:2052` `to_json`、`:2162` `_predict_score`、`:2196` `eval_terms`、`:2224` `explain_global`、`:2511` `explain_local`、`:2667` `term_importances`、`:2715` `monotonize`、`:2829` `remove_terms`、`:2941` `sweep`、`:2993` `scale`、`:3038` `predict_with_uncertainty`；Mixin 在 `:3252` `EBMClassifierMixin`、`:3461` `EBMRegressorMixin`。差分隐私 `privacy/_dpebm.py:12` `DPEBMModel` / `:135` `DPEBMClassifier` / `:305` `DPEBMRegressor`，噪声计算 `utils/_privacy.py:20` `calc_classic_noise_multi`、`:69` `calc_gdp_noise_multi`、`:79` `private_numeric_binning`。

### ⑦ 解释器家族与插件（图谱层 8、12）

基类 `core/base.py:23` `DataExplainer`、`:39` `BaseExplanation`；模板 `core/templates.py:7` `FeatureValueExplanation`；sklearn 探测 `core/_sklearn.py:82` `_is_classifier`。黑盒 `blackbox/_lime.py:16`、`_shap.py:12`、`_sensitivity.py:16`(`MorrisSampler`)/`:33`(`MorrisSensitivity`)、`_partialdependence.py:76`；灰盒 `greybox/_shaptree.py:13`、`_treeinterpreter.py:15`。插件 `ext/extension.py:8-13` 六个 `*_EXTENSION_KEY` ↔ `python/interpret-core/setup.py:188-206` 六个 `interpret_ext_*` entry_points 组一一对应，`ext/extension_utils.py:33` `load_class_extensions` 负责发现加载。

### ⑧ 可视化链（图谱层 13 provider、14、15）

`visual/_interactive.py:16` `get_visualize_provider`、`:25` `set_visualize_provider`、`:94` `init_show_server`、`:137` `show`、`:192` `preserve`。宿主探测 `provider/_environment.py` 12 个 `_detect_*`（`:55` Colab、`:59` Binder、`:63` SageMaker、`:67` Kaggle、`:87` VSCode、`:91` Databricks、`:109` Azure Synapse）。渲染 `visual/_inline.py:47` `_build_cytoscape_json`、`:57` `_build_viz_figure`（plotly figure）、`:130` `_build_javascript`、`:221` `render`。Dash 面板 `visual/_udash.py:31` `UDash`（`:82` `generate_app_mini`、`:332` `generate_app_full`、`:879` `generate_app`）与 `visual/dashboard.py:38` `AppRunner`；静态图 `visual/plot.py:42` `plot_performance_curve`、`:302` `plot_density`。前端 `shared/vis/package.json:2` 包名 `@interpretml/interpret-inline`，`:20-23` 依赖 cytoscape + plotly.js-cartesian-dist-min。

## 5. 新人第一周路线

按图谱 16 步 tour 排成 5 天（步号 t01–t16 与 tour.json 一致）：

- **第 1 天（t01–t02）**：通读 `README.md` 前 160 行与治理文档（`GOVERNANCE.md`/`MAINTAINERS.md`/`CONTRIBUTING.md`/`CHANGELOG.md`）；再过构建链 `build.sh` 与 `scripts/Makefile`。动手：`pip install interpret`（`README.md:32`），跑通 `from interpret.glassbox import ExplainableBoostingClassifier`（`README.md:70`）→ `ebm.fit(X_train, y_train)`（`README.md:73`）。
- **第 2 天（t03–t06）**：包入口 `python/interpret-core/interpret/__init__.py:6` 与 core 基类；`utils/_native.py:27` ctypes 门面与 `_clean_x.py` 数据清洗；C API 边界 `libebm.h:313-510`；核心对象 `BoosterCore.cpp:264`、`DataSetBoosting.cpp:1095`。动手：`from interpret import show`（`README.md:81`）看 `ebm_global = ebm.explain_global()`（`README.md:83`）的渲染。
- **第 3 天（t07–t08）**：boosting 主循环 `GenerateTermUpdate.cpp:724` 与分箱 `CutQuantile.cpp:2415`；注册表 `compute/Registration.hpp` 与四 zone。动手：`ebm_local = ebm.explain_local(X_test, y_test)`（`README.md:92`）。
- **第 4 天（t09–t12）**：`glassbox/_ebm.py:506` 全文、`privacy/_dpebm.py:12` 差分隐私；黑盒灰盒 `blackbox/`、`greybox/`；`perf/` 与 `ext/` 插件。动手：差分隐私示例 `README.md:110-120`（`from interpret.privacy import ...` 到 `show(dp_ebm.explain_global())`）。
- **第 5 天（t13–t16）**：`provider/` 与 `visual/_udash.py`；前端 `shared/vis/`（改一处 `src/index.js` 后 `npm run build-prod`）；`python/powerlift/` 基准子项目；仓库脚本 `scripts/`。

构建本地开发版：`scripts/Makefile:64` `install` 依赖 `:75` `build` → `:76` `build-wheel` → `:84` `build-javascript` + `:91` `build-native`。

## 6. 构建与测试

原生构建 `build.sh`（810 行）八个 shell 函数：`:5` `sanitize`（单引号转义）、`:13` `get_file_body`、`:18` `check_install`（apt/dnf 自动装依赖）、`:66` `make_paths`、`:82` `compile_file`、`:124` `compile_directory`、`:145` `link_file`、`:164` `copy_bin_files`、`:176` `copy_asm_files`；参数循环在 `:235-276`；`:299` 定位 `shared/libebm` 源、`:303` 按是否 conda 决定调用方式。Windows 对应 `build.bat`（`scripts/Makefile:12-13` 按平台选择）。

Python 打包 `python/interpret-core/setup.py`：`:13` 版本、`:39` `build_libebm`（`:46` Windows 调 `build.bat`，`:49` 以 `/bin/sh` 在 `cwd=sym_path` 下调 `build.sh`——**原生库是 setup.py 构建时现编，不是预编译二进制**）、`:52` `build_vis_if_needed`（`:63-64` `npm install && npm run build-prod`）、`:83` `BuildCommand`、`:118` `SDistCommand`、`:188-206` 六个 entry_points 组、`:208` `install_requires`。外壳包 `python/interpret/setup.py:16` `interpret_core_extra`、`:25` 加 `dash`、`:54-55` `install_requires=["interpret-core[...]==<同版本>"]`——**两包同版发布**，版本号全仓同步靠 `python/scripts/update-version.py:3-4`（`old-version new-version` 两参）。前端脚本 `shared/vis/package.json:9-14`（`build-prod` 即 `webpack --mode production`）。powerlift 打包 `python/powerlift/pyproject.toml:6-8`。

质量配置：`ruff.toml`（target-version py310）、`codecov.yml`、`lgtm.yml`；C++ 侧规范 `shared/libebm/CODING_STYLE.md`、`IMPORTANT.md`、`.clang-format`、`include_ordering.txt`、`vs_python_setup.txt`。三个 `tests/` 目录与 `scripts/Makefile:94-102` 的 `test` / `test-python`（`:96`）/ `test-javascript`（`:99`）/ `test-native`（`:102`）目标未入图谱，内容本文不臆断。

## 7. 设计哲学与坑

1. **ctypes 而非 pybind11**：C API 用 `EBM_API_BODY` 导出纯 C 函数、句柄一律 `void*`；Python 侧 `utils/_native.py:27` `Native` 用 ctypes 绑定。跨编译器布局稳定靠 `static_assert(std::is_standard_layout...)`——`BoosterShell.hpp:164`、`TreeNode.hpp:246`、`SplitPosition.hpp:58`、`compute/Objective.hpp:1013` 都有。
2. **zone 名字字符串注册**：目标函数与内核按浮点类型×加速标志注册成字符串（`Registration.hpp:394-397`），运行时 `compute_accessors.cpp:91` 探测指令集后按名查找；`cuda_32.cu` 与 CPU 实现共用同一套桥签名（`zoned_bridge_cpp_functions.hpp:14`）。
3. **两包拆分**：`interpret-core`（无 Dash/JS 运行时依赖，含原生库）与 `interpret`（Dash 壳，`python/interpret/setup.py:54-55` 同版钉死）——`interpret-core` 可单独装进轻环境。
4. **ext 插件走 entry_points**：`ext/extension.py:8-13` 六个 key ↔ `setup.py:188-206` 六个组；`ext/examples.py` 七个 `Example*` 类是官方示例实现。
5. **已知坑与勘误**：
   - `blackbox/__init__.py:9` 被注释的导入写成 `from .permutationimportance import`（少下划线；实际模块是 `_permutationimportance.py`），该解释器从未导出。
   - `compute/objectives/` 目录 17 个文件＝16 个 Objective 头＋注册表自身，只有 11 个在 `objective_registrations.hpp:40-58` 登记；`CrossEntropyBinary`/`CrossEntropyMulticlass`/`CrossEntropyMulticlassMultitask`/`LogLossBinaryMultitask`/`RmseRegressionMultitask` 五个未登记即死代码；`:46` `rmse_log` 标 `TODO: future removal`。
   - 名字即状态：`glassbox/_ebm_core/_multiclass.py:9` `multiclass_postprocess_RESTORE_THIS`、`_json.py:400` `UNTESTED_dejsonify_lists` / `:414` `UNTESTED_dejsonify_item` / `:424` `UNTESTED_from_jsonable`、`_excel.py:2079` `UNTESTED_to_excel_exportable`。
   - `shared/vis/package.json:18` 的 `directory` 仍写旧路径 `python/interpret-core/js`。
   - `data/__init__.py:4` 只导出两个数据解释器；README 的 Supported Techniques 表不能当作「每个都有本仓代码」的依据。
   - `README.md` 831 行中 162–777 行全是文献列表。
6. **powerlift 边界**：`python/powerlift/` 是独立版本号的基准子项目（`pyproject.toml:7` 0.1.12），`interpret` 包不导入它。

## 8. 深入索引

- 12 篇 explain（`../explain/`）：01 根治理与打包 / 02 libebm C API 与核心对象 / 03 数据集与分箱 / 04 boosting 与分区 / 05 随机数与内部支撑 / 06 计算区与目标函数 / 07 interpret 入口 core 与 utils / 08 玻璃盒与差分隐私 EBM / 09 EBM 核心 Python 层 / 10 黑盒灰盒 perf 与 ext / 11 可视化与前端 / 12 powerlift 基准子项目。
- 图谱：`$REPO/.understand-anything/knowledge-graph.json`（1276 节点/2298 边/16 层/16 步 tour）、`onboard-input.json`（导览输入）、`fingerprints.json`（256 文件基线）。
- DeepWiki 快照：`../deepwiki/`（B 阶段抓取，23 个文件，可能滞后于源码，不作为事实来源）。
