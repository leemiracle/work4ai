# explain-10 · 黑盒、灰盒、perf 与 ext 插件机制

> 覆盖图谱层 12（黑盒与灰盒解释器，9 文件）与层 13 的 perf/ext 部分：`blackbox/{__init__.py,_lime.py,_partialdependence.py,_permutationimportance.py,_sensitivity.py,_shap.py}`、`greybox/{__init__.py,_shaptree.py,_treeinterpreter.py}`、`perf/{__init__.py,_curve.py,_regression.py}`、`ext/{__init__.py,examples.py,extension.py,extension_utils.py}`、`ext/{blackbox,data,glassbox,greybox,perf,provider}/__init__.py`。

## 1 角色定位

这一层是 InterpretML 的「解释器货架 + 扩展插槽」：黑盒解释器解释任意已训练模型（LIME/SHAP/Morris/PDP），灰盒解释器利用树模型内部结构（TreeSHAP/treeinterpreter），perf 解释器画性能曲线（PR/ROC/校准/回归），而 `ext/` 提供基于 entry_points 的插件协议让第三方包把自己的类注入 `interpret.blackbox` 等命名空间。共同骨架：每个解释器都实现 `core/base.py:23` `DataExplainer` 协议、输出 `FeatureValueExplanation` 族对象，从而被同一个 `show()` 渲染。**货架与插槽的关系是双向的**：官方四黑盒/两灰盒/perf 四件本身也按 ext 协议的标准形状编写（`ext/examples.py` 的七个 Example* 是其极简镜像），第三方插件与内置解释器在用户眼里无差别——`show(explainer.explain_local(X))` 不关心类来自本包还是 pip 装的插件包。

## 2 内部结构

**黑盒四件**（`blackbox/__init__.py:4-7` 导出）：`_lime.py:16` `class LimeTabular(LocalExplainer)`——现读导入策略：模块顶部只 import numpy 与仓内件，**lime 是 fit 时延迟导入**（`_lime.py:33` `from lime.lime_tabular import LimeTabularExplainer`），装不装 lime 不影响包导入。`_shap.py:12` `ShapKernel(LocalExplainer)`——`:28` 延迟 `from shap import KernelExplainer`，公共逻辑抽到 `utils/_shap_common.py:14` `shap_explain_local`（`:15` 函数内 `import shap`）。`_sensitivity.py:16` `MorrisSampler(BaseSampler)` 与 `:33` `MorrisSensitivity(GlobalExplainer)`——`:25`/`:61` 延迟 SALib 两接口。`_partialdependence.py:76` `PartialDependence(GlobalExplainer)`——`:29` `_gen_pdp` 纯 numpy 无三方依赖。**命名里的坑**：Morris 家族有两个类且分工不同——`:16` `MorrisSampler`（只产采样轨迹）与 `:33` `MorrisSensitivity`（完整解释器，内部用前者）；用户直取 `MorrisSensitivity` 即可，`MorrisSampler` 是给它与高级用户暴露的半成品。第五个幽灵：`blackbox/__init__.py:9` 注释行 `# from .permutationimportance import PermutationImportance`（少下划线）；现读 `_permutationimportance.py`——**整个文件逐行被 `#` 注释掉**（`:1-10` 可见原 import 痕迹），是彻头彻尾的死文件，从未导出。

**灰盒两件**（`greybox/__init__.py:4-5`）：`_shaptree.py:13` `ShapTree(LocalExplainer)`——`:29` 延迟 `from shap import TreeExplainer`；`_treeinterpreter.py:15` `TreeInterpreter(LocalExplainer)`——`:81` 延迟 `from treeinterpreter import treeinterpreter as ti`。**灰盒与黑盒的本质差**：灰盒构造期就要「打开」模型——`ShapTree` 与 `TreeInterpreter` 在 fit 阶段用 `safe_isinstance`（`utils/_misc.py:37`）逐一试探已知树实现（sklearn DecisionTree/RandomForest/GBDT、xgboost、lightgbm…），认不出就当场报「不支持的模型类型」；黑盒只要求 predict_fn 可调。所以灰盒类不可用于神经网络/自定义模型，但一旦可用即是精确分解（树路径贡献的精确值）而非采样近似。

**perf 三件**（`perf/__init__.py:4-5` 导出四个类）：`_curve.py:17` `PR(PerfExplainer)`、`:109` `ROC(PerfExplainer)`、`:200` `CalibrationCurve(PerfExplainer)`，对应 Explanation 类 `:398` `PRExplanation`、`:325` `ROCExplanation`、`:469` `CalibrationCurveExplanation`（均继承 `BaseExplanation`）；`_regression.py:14` `RegressionPerf(PerfExplainer)`。**为什么 perf 也是「解释器」**：ROC/PR/校准曲线回答的是「模型本身可信吗」——与 LIME/SHAP 的「特征贡献」同属模型理解面，所以与黑盒/灰盒共享 `DataExplainer` 协议（`core/base.py:23`）与 `show()` 渲染管线（perf dicts 走 `visual/plot.py:42` `plot_performance_curve`）；分类与回归各有专属 perf 类（`PR`/`ROC`/`CalibrationCurve` vs `RegressionPerf`），构造时按 `predict_fn` 的输出形状自动分派。

**ext 插件机制**：`ext/extension.py:8-13` 六个 key 常量（`PROVIDER/BLACKBOX/GREYBOX/GLASSBOX/DATA/PERF_EXTENSION_KEY`，值为 `interpret_ext_*`）；`:16` 起 `_is_valid_*` 校验函数族（检查 `explainer_type` 与每个 `available_explanations` 是否有对应 `explain_*` 方法，`:21-28`）。`ext/extension_utils.py:33` `load_class_extensions(current_module, extension_key, extension_class_validator)` 现读机制：`:43` `entry_points().select(group=extension_key)` 取组 → `:48-49` entrypoint 的 **name 即类名**、`load()` 取类 → `:53` `_validate_class_name` → `:55` validator 校验 → `:63` `setattr(current_module, name, class)` 动态挂进模块 → 任何异常 `:65-73` 只 warn 不炸。六个子包 `ext/{blackbox,data,glassbox,greybox,perf,provider}/__init__.py` 结构完全同构：import key+validator+loader，各自 `:9-10`（provider 是 `:8-9` 单行）调 `load_class_extensions(sys.modules[__name__], <KEY>, _is_valid_*)`。`ext/__init__.py` 仅版权行。`ext/examples.py` 七个官方示例：`:7` `ExampleExplanation`、`:20` `ExampleDataExplainer`、`:31` `ExamplePerfExplainer`、`:42` `ExampleGlassboxExplainer`、`:59` `ExampleGreyboxExplainer`、`:70` `ExampleBlackboxExplainer`、`:81` `ExampleVisualizeProvider`——经 `python/interpret-core/setup.py:188-206` 六个 entry_points 组注册，是插件的活样板。**机制要点是「两组名空间的缝合」**：importlib 的 entry_points 组名（`interpret_ext_blackbox`）与 Python 包的子模块名（`interpret.blackbox`）在六个 ext 子包里一一缝合——第三方类的「注册地址」在 setup.py 元数据里、「可见地址」在 import 后的模块上，两边靠 `setattr` 在包导入时焊死；因此插件只在**包首次导入时**发现一次，运行期安装的新插件要重启进程。

## 3 外部连接

- 所有解释器共享 `utils/` 基建：`preclean_X`/`unify_data`（`_clean_x.py`）、`unify_predict_fn`（`_unify_predict.py:134`）、selector 生成（`_explanation.py:94`/`:138`）。
- 输出对象被 `visual/_inline.py:57` `_build_viz_figure` 按 `visualize_data` 字段分发到 bar/scatter/pd 等视图。
- ext 协议对上游：任何第三方包在自己的 setup.py 声明 `interpret_ext_blackbox = ["MyExplainer = my_pkg:MyExplainer"]` 即被 `interpret.blackbox.MyExplainer` 可见——`ext/blackbox/__init__.py:9-10` 在包导入时完成发现。
- `PerfExplainer` 基类与 perf 曲线的 plotly 绘制走 `visual/plot.py:42` `plot_performance_curve`。

## 4 数据流

黑盒解释通用流：构造时存 predict_fn → `explain_local(X)` 先 `unify_predict_fn` 包装 → 采样/扰动（LIME 核权重、SHAP kernel、Morris 轨迹、PDP 网格）→ 调原模型预测 → 算贡献 → 组装 `FeatureValueExplanation`（selector 由 `gen_local_selector` 生成）。灰盒流：先 `safe_isinstance` 认树模型 → 直接实例化 TreeExplainer/treeinterpreter 读内部结构 → 贡献分解不经扰动。perf 流：真值+预测分数 → PR/ROC 点列与 AUC → perf dicts。ext 流：包导入 → 六个子包 `__init__` 各扫自己组的 entry_points → setattr 注入 → 用户 `dir(interpret.blackbox)` 即见第三方类。

四件黑盒的采样成本谱系（选型参考）：`PartialDependence`（`_partialdependence.py:76`）是网格求均值——成本＝网格点×特征数 次预测，最便宜；`MorrisSensitivity`（`_sensitivity.py:33`）按轨迹扫参——中等；`ShapKernel`（`_shap.py:12`）每样本解一次加权回归——贵且随特征数平方级涨；`LimeTabular`（`_lime.py:16`）局部扰动+加权线性拟合——贵但可调 `n_samples`。灰盒两件（`_shaptree.py:13`/`_treeinterpreter.py:15`）则是「一次前向遍历树」级——比任何黑盒法便宜一个量级，这也是「能拿到模型内部就别用黑盒法」的量化理由。

## 5 设计决策

1. **三方依赖全部延迟导入**：lime/shap/SALib/treeinterpreter 都在 fit/explain 方法体内 import（`_lime.py:33`、`_shap.py:28`、`_sensitivity.py:25`、`_shaptree.py:29`、`_treeinterpreter.py:81`）——核心包安装零可选依赖摩擦，报错推迟到真正用到时且栈指向明确。
2. **插件用 entry_points 而非继承注册**：`load_class_extensions`（`extension_utils.py:33`）以「entrypoint name=类名」setattr 进模块（`:63`），失败仅 warn（`:65-73`）——坏插件永不拖垮宿主。
3. **死代码留全注释文件**：`_permutationimportance.py` 整体注释保留，配 `__init__.py:9` 的少下划线注释行——比删文件更能传达「曾计划导出」的历史（也埋了导入名写错的坑）。
4. **PDP 零依赖自算**：`_gen_pdp`（`_partialdependence.py:29`）纯 numpy——四件黑盒里唯一不装三方包也能跑的，常被当最小可用示例。
5. **校验器查协议而非类型**：`_is_valid_explainer`（`extension.py:16`）只验 duck-typing 协议（`explainer_type`/`available_explanations`/`explain_*`），插件不必继承任何基类。
6. **黑/灰/perf 三族共享输出协议而非继承树**：`PR`（`_curve.py:17`）与 `LimeTabular`（`_lime.py:16`）没有共同父类超出 `DataExplainer`——`show()` 能统一渲染是因为都吐 `BaseExplanation` 族对象（`core/base.py:39`）；「协议在两端、中间零耦合」让每一族可以独立换实现（如未来用 C++ 重写 Morris）而不动渲染层。

## 6 新人提示

- 装了 shap 却报 `ImportError`：检查是否在 fit 前就 `from interpret.blackbox import ShapKernel` 以外的路径触发了真导入——正常情况下导入永远成功，报错点应在 `:28`/`:29` 的延迟行。
- 写插件时 entrypoint name 必须等于类名（`extension_utils.py:53` 的 `_validate_class_name`），且不能与既有类重名（`:59-61`）。
- `_permutationimportance.py` 是死文件——README 若提 Permutation Importance，本仓代码并不提供。
- perf 的三个曲线类共享 `PerfExplainer` 基类（`core/base.py` 一系），改基类协议会同时影响六类解释器。
- 想看插件实战：`ext/examples.py` 七类 + `setup.py:188-206` 六组 entry_points 是最小可抄模板。
- SHAP kernel 在 50+ 特征上慢到不可用是预期行为——切 `ShapTree`（树模型）或降特征数，不是性能 bug。
- perf 曲线的 Explanation 对象不带 selector（无样本可切换），`show()` 里它们是单页——「下拉框不见了」在 perf 页是正常的。
- 第三方插件的重名冲突（与官方类同名）会被 `extension_utils.py:59-61` 拒绝且只 warn——用户侧症状是「我的类没出现」，开 `-W` 看 warning 才能定位。
- `PartialDependence`（`_partialdependence.py:76`）的网格点不是均匀 linspace：`_gen_pdp` 对连续特征走 `_percentile_grid_points`（`:47`，分位数网格），类别/低基数特征走唯一值网格（`:44`）——对比论文里的均匀网格图时注意口径差。
