---
unit: unit-shap
title: SHAP ONBOARDING（shap/shap @146a331）
type: audit
source: ../shap_shap/onboarding/ONBOARDING.md
level: 工程
topics: [SHAP, Shapley 加性归因, TreeExplainer, 掩码器 Masker, nanobind C++ 扩展, shap-cuda GPU 后端, force 图可视化, 源码级坑]
related: [card-03-understanding, doc-00-overview]
---
# SHAP ONBOARDING（shap/shap @146a331）
博弈论加性特征归因框架的事实标准实现（L7）；源码钉版 146a3317（2026-11-24 提交、就地钉不 pull），图谱 728 节点／1263 边／14 层／16 步导览、619 跟踪文件入图 154（L3）。三个最常用入口：§2 五分钟架构＝L17-26；§4 核心子系统＝L41-56；§7 哲学与坑＝L76-83。

## 根本价值
把「模型输出记在哪些特征头上」表述成 Shapley 值分配、提供解析解到采样近似的整套求解器（L7）；统一 `Explainer(model, masker)` 入口、归因装进 Slicer 可切片的 `Explanation`（L21、L25）。工程形态三现代特征：scikit-build-core＋nanobind>=2.0 换代、numba 内核整体迁入扩展 `_cutils`（L11）；GPU 后端 `shap-cuda` 作 uv 工作区独立包、经 `shap.tree_backends` 入口点注册（L12）；force 图走 React 19＋D3 v7、bundle.js 内嵌 HTML（L13）。

## 关键结论
- 通用解释器主线（L21）：`Explainer` 自动分派先探测 Linear/Tree/Additive；Independent 且特征数 ≤10 用 exact、否则 permutation、Partition 放宽到 ≤32；选定后 `self.__class__=` 换类重跑 `__init__`、逐行 `explain_row` 组装 `Explanation`；核心引擎 `MaskedModel` 把「掩码→模型调用→链接函数」粘成二元集合函数。
- 树高速路径（L23）：`TreeExplainer`（2920 行全仓最大文件）由 `TreeEnsemble` 装载 XGBoost/LightGBM/CatBoost/sklearn/gpboost/pyspark/Treelite 十余类后端；`tree_path_dependent` 下 XGBoost 短路原生 `pred_contribs=True`、否则下沉 `_cext.dense_tree_shap`（算法真身在 C++ 头）；GPU 路线构造时先做 shap 与 shap-cuda 版本一致性校验。
- 核心对象层（L43、L45）：序列化自研块协议——`Serializer` 连写三 pickle 帧、读端三重校验、`_instantiated_load` 只传 `__init__` 认识的键、多余键静默丢弃、链接函数仅 identity/logit；`Impute` 只有构造器没有 `__call__`、承诺的相关性插补未实现；`Composite` 两个非空聚类合并直接 NotImplementedError；`TopKLM` 序列化块名误写成 TextGeneration。
- 通用解释器坑（L47）：`PermutationExplainer.__init__` 无条件 `np.random.seed(seed)`、seed=None 也重置全局随机态；`SamplingExplainer` 方差转换除 sqrt(n) 而非 n；`PartitionExplainer` 的 `startswith("max(")` 抢先截获致 `max(abs(` 分支不可达；基类 `masker is list` 用 `is` 比类型恒假、Composite 包装分支不可达。
- 深度与对照线坑（L49）：`pytree.py` 一维分支漏外层元组括号；`approximate` 移除版本 docstring 写 v0.49.0、弃用警告写 v0.48.0；TF 版 `record_gradient` 恢复代码不在 finally 块；`other/_lime.py` 1D 分类路径无限递归、`_maple.py` 传 `fe_type="gbdt"` 致 `feature_scores` 静默全零。
- CPU/GPU 不是同一实现（L80）：`tree_shap.h` 文末挂求积型（arXiv 2605.04497）与干预型两实验头、靠 `enable_experimental` 分派——GPU 版同名形参收下不用、`independent` 分支实际跑干预算法；GPU 四个算法头是 `shap/cext/` 的符号链接、sdist 时解引用（L51）。
- 构建取舍（L71-74）：两扩展显式 NOMINSIZE——注释实证 GCC `-Os` 下 path-dependent `TreeExplainer` 慢约 40%；CUDA 后端 CMake 下限 3.24（主包 3.15）、无工具链只装纯 Python（错误推迟到运行期）；test 组钉 TF 双 RC（TF 2.22 才修复 Triton import crash）。
- 坑精选（L81）：`_action.py` 的 `__repr__` 调不存在的 `__str__`、子类不补即无限递归；`_sequential.py` 的 `score()` 依赖从未赋值的 `self.f`；`benchmark/framework.py` 的 `from . import perturbation` 指向不存在模块、导入即报错（L55）；`CONTRIBUTING.md` 把 PyPI 误写 "PyPSA"；README 埋 Facebook 追踪像素。

## 去哪查
- L1-4 头部：源码钉版／图谱口径／裁剪范围
- L5-16 §1 这是什么项目：定位、安装、三现代特征
- L17-26 §2 五分钟架构：通用解释器＋树高速路径
- L27-40 §3 目录地图：14 图谱层归并 7 组
- L41-56 §4 核心子系统深读：七个子系统（含基准双体系）
- L57-68 §5 新人第一周路线：16 步导览排 5 天
- L69-75 §6 构建与测试：双构建＋依赖组
- L76-83 §7 设计哲学与坑：哲学四条＋坑精选
- L84-89 §8 深入索引：explain 12 篇＋图谱位置

## 何时来查
- 问「SHAP 一次归因内部怎么走、自动选哪个解释器」→ L21、L23
- 问「树模型怎么加速、GPU 后端怎么装」→ L23、L67、L72
- 问「有哪些源码级坑、哪些接口不可信」→ L43-49、L81
- 问「构建链怎么换代、C++ 扩展怎么编译」→ L11、L71-72

## 局限与勘误
- 本单元行锚相对仓根；tests/docs/notebooks/data 等未入图（619 文件入图 154），引用须标「未入图」（L3）。
- §7 自述「兼容性内债」密度不低——读码时对注释掉的 raise 保持警觉（L82）。
- 单元 README（次源，不挂行锚）另钉 ONBOARDING 未展开的高影响坑：CUDA 后端 `transform` 全链路死码（非 raw 的 `model_output` 静默返回 raw margin 值）、`independent + interactions` 在 CPU/GPU 均只打 stderr 警告即返全零矩阵、`tree_saabas` 不查 `threshold_types` 把 LightGBM 类别位掩码当数值比较——生产 GPU 后端务必限 `model_output="raw"`；验收 1,326 锚 0 坏、`docs_anchor_check` 有非 `.py` 扩展盲区（见单元 README）。
- DeepWiki 单元只作背景、冲突时以本套源码锚定版为准（L88）。
