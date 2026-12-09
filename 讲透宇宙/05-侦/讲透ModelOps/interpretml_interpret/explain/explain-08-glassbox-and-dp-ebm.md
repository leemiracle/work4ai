# explain-08 · 玻璃盒模型与差分隐私 EBM

> 覆盖图谱层 10（玻璃盒模型，8 文件）：`glassbox/{__init__.py,_aplr.py,_decisiontree.py,_ebm.py,_linear.py,_skoperules.py}` 与 `privacy/{__init__.py,_dpebm.py}`。

## 1 角色定位

玻璃盒子包是 InterpretML 的招牌货架：`ExplainableBoostingClassifier/Regressor`（EBM，本仓科研主体）、线性与浅决策树（教学对照组）、决策列表（规则提取）、APLR（外部适配的投影加性模型），外加差分隐私版 DPEBM。`glassbox/_ebm.py` 以 4449 行（`nl -ba` 口径）成为全仓最大 Python 文件，`BaseEBM`（`:506`）一个类承载了训练、解释、后处理（monotonize/sweep/scale）、导出（json/excel）、不确定性估计全流程——本篇给它最多篇幅，其余四家各一段。**「玻璃盒」的准确定义**：不是「模型简单」，而是「训练目标就是可解释形式」——EBM 学的是加性项的张量评分表（explain-03 的 Term/Tensor），线性/树/列表学的本身就是白箱模型；与之相对，blackbox/greybox（explain-10）解释的是「先训练后解释」的任意模型。这条分界决定了两类的方法论完全不同：玻璃盒的可解释性有精度保证（展示的就是模型本体），黑盒的解释永远只是近似。

## 2 内部结构

**EBM 主类**（`glassbox/_ebm.py`）：`:506` `class BaseEBM(LocalExplainer, GlobalExplainer, _SKBaseEstimator)`；`:291` `class EBMExplanation(FeatureValueExplanation)`（解释对象模板，`:296` 起带 `visualize` 方法直接对接 provider 层）。`fit`（`:538`）签名现读为 `(self, X, y, sample_weight=None, bags=None, init_score=None)`——docstring `:549-557` 详述 bags 语义（+1 训练/-1 验证/0 剔除，外层 bag 矩阵）。方法面（全部现读核实）：`:1778` `estimate_mem`、`:2032` `to_jsonable`、`:2052` `to_json`、`:2087` `_from_jsonable`、`:2100` `_from_json`、`:2122` `to_excel_exportable`、`:2146` `to_excel`、`:2162` `_predict_score`、`:2196` `eval_terms`、`:2224` `explain_global`（返回 `EBMExplanation`，类定义在 `:291`）、`:2511` `explain_local`、`:2667` `term_importances`、`:2715` `monotonize`、`:2829` `remove_terms`、`:2941` `sweep`、`:2993` `scale`、`:3038` `predict_with_uncertainty`——导出面呈「训练一组 + 解释一组 + 后处理四件 + 导出六件」的对称结构（to_* 与 *_from_* 成对）。Mixin 分工：`:3252` `EBMClassifierMixin`（predict_proba/分类指标）与 `:3461` `EBMRegressorMixin`。

**线性**（`_linear.py`）：`:28` `BaseLinear`（docstring `:31` 自述「Currently wrapper around linear models in scikit-learn」——sklearn 是 extras 里的 `linear` 依赖）、`:365` `LinearExplanation`、`:434` `LinearRegression`、`:480` `LogisticRegression`——sklearn 风格包装，权重即解释；它的存在让「EBM vs 线性」的对照实验在同一 API 下完成。

**浅决策树**（`_decisiontree.py`）：`:225` `BaseShallowDecisionTree`、`:573` `RegressionTree`（`:576` 构造器默认 `max_depth=3`——「浅」由默认深度定义）、`:622` `ClassificationTree`——限制深度的树，树图即解释；与 EBM 同场时充当「局部可解释的非线性基线」。

**决策列表**（`_skoperules.py`）：`:111` `DecisionListClassifier`（`:114-116` docstring 自述「a slight variant of SkopeRules from skope-rules」）。现读导入区：`:11` 仅从 `..core._sklearn` 借 `_SKBaseEstimator`/`_SKClassifierMixin`/`_SKNotFittedError`，`:4-9` 其余全是 stdlib+numpy——**纯 numpy 自实现，没有 skope-rules 依赖**（名字是致敬 skope-rules 的规则提取思想，实现是变体而非移植）。

**APLR**（`_aplr.py`）：`:54` `APLRRegressor`、`:393` `APLRClassifier`。现读可选依赖模式：`:43-51` `try: from aplr import APLRRegressor as APLRRegressorNative` / `except ImportError:` 后定义 `:47` fallback 类，实例化时 `:49-50` 抛「Please install it using 'pip install aplr'」——**可选性不在 `__init__.py` 而在模块内部**。

**导出清单**（`glassbox/__init__.py:4-19`）：现读结论——**16 个导出全部是裸 import，没有 try/except 可选导出**；EBM 家族 6 个（`:4-11`，分类/回归各三件：普通版、带外层 bagging 说明的参数版与 Exportable 变体）＋4 个 `_ebm_core` 工具（`:12-15`，含 `merge_ebms`）＋线性/决策列表/APLR/决策树（`:16-19`）。`privacy/__init__.py:4-10` 同样裸导出 5 个 DP 类。**「裸导出为何不炸」**：唯一带三方依赖的 APLR 把 ImportError 吸收在模块内部（`_aplr.py:43-51` 的 fallback 类），其余玻璃盒全零三方依赖（线性/树/决策列表都只借 `core/_sklearn.py` 的壳）——所以 `__init__.py` 敢裸列；把可选性下沉到「最依赖的那个模块」而不是门口，是这个包组织模式的可抄之处。

**差分隐私**（`privacy/_dpebm.py`）：`:12` `DPEBMModel(BaseEBM)`、`:135` `DPEBMClassifier(EBMClassifierMixin, DPEBMModel)`、`:305` `DPEBMRegressor(EBMRegressorMixin, DPEBMModel)`。DP 参数现读为**构造参数而非 fit 参数**：`:103` `epsilon: float = 1.0`、`:104` `delta: float = 1e-5`、`:105` `composition: Literal["gdp", "classic"] = "gdp"`、`:106` `bin_budget_frac: float = 0.1`（分箱占预算比例）、`:107-109` `privacy_bounds`（每特征上下界，DP 硬前提）；`DPEBMRegressor` 另有目标界参数，`:477-478` 存成 `self.privacy_target_min/max`——回归目标的裁剪界，与特征界同属「先裁剪再加噪」的 DP 前置。`README.md:110-120` 的差分隐私示例即此家族。

## 3 外部连接

- `BaseEBM` 的训练内核全在 `glassbox/_ebm_core/`（explain-09）：`fit` 调 `_boost.py:29` `boost`，分箱调 `_preprocessor.py:556` `construct_bins`，交互调 `_measure_interactions.py:34`。构造器还透传一组正则与切分超参（`reg_alpha`/`reg_lambda`/`max_leaves`/`learning_rate`…）直达 C 侧 `GenerateTermUpdate` 的参数表（`GenerateTermUpdate.cpp:724` 起的签名，见 explain-04）——`_ebm.py` 构造器 docstring 是这些参数的用户侧唯一权威说明。
- DP 链路：`_dpebm.py` → `utils/_privacy.py:20` `calc_classic_noise_multi` / `:69` `calc_gdp_noise_multi` / `:79` `private_numeric_binning` → C 侧 `CreateBoosterFlags_DifferentialPrivacy`（`utils/_native.py:37`）。
- EBM 的 Explanation 对象（`:291`）继承 `core/templates.py:7` `FeatureValueExplanation`，被 `visual/` 层统一渲染（explain-11）。
- `merge_ebms`（`__init__.py:15`）允许联邦式合并多个独立训练的 EBM（`_ebm_core/_merge_ebms.py:312`）。
- APLR 依赖外部 `aplr` PyPI 包（Rust 实现的投影加性模型）；`python/interpret/setup.py:27` 把 `aplr` 列为可选 extra。

## 4 数据流

`fit`（`:538`）：X/y 经 `utils/_unify_data.py:21` `unify_data` 与 `_clean_x.py` 清洗 → `EBMPreprocessor` 分箱并序列化 → `boost()`（`_boost.py:29`）按外层 bag 循环调 C `CreateBooster`/`GenerateTermUpdate`/`ApplyTermUpdate` → 每 bag 得一套 term 张量 → C 侧回传最优分数，Python 侧 `eval_terms`（`:2196`）组装最终模型对象（term_names/scores/bins/intercept）。`explain_global`（`:2224`）把每条 shape function 打包成 data_dict 列表塞进 `EBMExplanation`；`explain_local`（`:2511`）对每个样本查 bin 输出逐特征贡献。导出线：`to_json`（`:2052`）→ `to_jsonable`（`:2032`）产出纯 JSON 结构（实现细节在 `_ebm_core/_json.py:330`），`to_excel`（`:2146`）→ `to_excel_exportable`（`:2122`）→ `_excel.py:1877` 的 `ExportableEBMModel` 面板；导入线 `_from_json`（`:2100`）/_from_jsonable（`:2087`）依赖同文件三个 `UNTESTED_dejsonify_*`（explain-09），round-trip 属于「能用但没回归测试护体」的状态。DP 分支：`DPEBMModel` 在构造时定 ε/δ 预算，分箱先花 `bin_budget_frac`，噪声经 `_privacy.py` 计算后注入直方图，C 侧以 DP flag 跑无 inner bag 的 boosting。

## 5 设计决策

1. **单类巨擘而非多层继承**：4449 行的 `BaseEBM` 用两个薄 Mixin（`:3252`/`:3461`）分出分类/回归——避免「解释能力」被继承链切碎；代价是文件巨大，靠 explain-09 的 `_ebm_core/` 子包把纯函数拆出去。**DP 也走同一 Mixin 通道**：`DPEBMClassifier(EBMClassifierMixin, DPEBMModel)`（`_dpebm.py:135`）的 MRO 让分类行为来自 EBM 家族既有 Mixin、训练行为来自 DP 子类——三类正交能力（任务类型×可解释×隐私）用两个轴的继承组合表达，没有复制粘贴。
2. **后处理方法齐备即产品哲学**：`monotonize`（`:2715`）/`sweep`（`:2941`）/`scale`（`:2993`）/`remove_terms`（`:2829`）让用户在**训练后**直接编辑模型——玻璃盒不只可读还可改，这是 InterpretML 区别于纯事后解释工具的核心主张。
3. **DP 做成子类而非 flag**：`DPEBMModel(BaseEBM)` 继承全部分析能力，只换训练预算逻辑——用户换一行 import 即得 DP 模型（`README.md:110-120` 演示与普通 EBM 完全同构的 API）。
4. **可选依赖延迟报错**：APLR 的 fallback 类（`_aplr.py:47-51`）让 `import interpret.glassbox` 永不失败，错误推迟到实例化——可选 extras 不拖累核心导入链。
5. **决策列表零三方依赖自实现**：`_skoperules.py` 纯 numpy——避开已停维护的 skope-rules 包（`python/interpret/setup.py:23` 注释 no longer maintained），保留规则提取能力。

## 6 新人提示

- 别找 `fit(..., stage=...)`：现读 `:538-545` 签名没有 stage/fit_staged/iterative 参数；分阶段训练语义由外层 bags 参数与 CallbackAction（`_ebm_core/_callbacks.py:9`）承担。
- `explain_global` 的返回类型 `EBMExplanation` 定义在同文件 `:291`（不在 `core/`），grep 时容易漏。
- DP 参数（ε/δ）在构造器（`:103-104`），`fit` 不接收隐私参数——与某些库「fit 时传 eps」习惯不同。
- `monotonize`/`sweep`/`scale` 返回新对象还是原地改？用前读 `:2715`/`:2941`/`:2993` 的 return 语义（链式调用需接返回值）。
- `explain_local`（`:2511`）对训练时没见过的特征值落在最近 bin——「新值贡献为零」通常是分箱边界语义不是 bug；`eval_terms`（`:2196`）是查这条语义的快捷入口。
- pickle 大模型变慢/过大：`term_importances`（`:2667`）排序后 `remove_terms`（`:2829`）砍低价值交互项是最直接的瘦身法，比重训便宜三个数量级。
- `_aplr.py:50` 的报错文案是用户看到的唯一提示——改包名时记得同步 `setup.py` extras。
- `to_excel` 链路（`:2146`→`:2122`→`_excel.py:2079`）的末端是 `UNTESTED_to_excel_exportable`——生产环境用 Excel 导出前先手工验证一次输出。
- 货架上的五家玻璃盒怎么选：教学/基线用 `LinearRegression`（`_linear.py:434`）或 `RegressionTree`（`_decisiontree.py:573`，`max_depth=3` 可调）、规则需求用 `DecisionListClassifier`（`_skoperules.py:111`）、主战用 EBM、隐私敏感用 DPEBM——它们共享 `LocalExplainer/GlobalExplainer` 协议，`show()` 对五家一视同仁。
- DPEBM 的 `privacy_bounds`（`_dpebm.py:107-109`）与回归的 `privacy_target_min/max`（`:477-478`）没给全时部分特征会缺界——构造期不报错、训练期才炸，提前自查。
- `estimate_mem`（`_ebm.py:1778`）在大数据集上先跑一次再 fit——它便宜且能避免训练中途 OOM 前功尽弃。
