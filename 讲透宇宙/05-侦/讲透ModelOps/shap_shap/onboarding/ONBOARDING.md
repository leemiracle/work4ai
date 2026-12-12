# shap/shap 新人上手指南（ONBOARDING）

> 对象仓：`shap/shap` @ `146a3317`（2026-11-24 提交；本仓就地钉版不 pull）。图谱：`.understand-anything/knowledge-graph.json`——728 节点（function 493／class 81／file 140／config 9／document 5）、1263 边、14 层、16 步导览；全仓 git 跟踪 619 文件中入图 154 文件（`tests/`、`docs/`、`notebooks/`、`data/` 等已裁剪，详见 `.understand-anything/.understandignore`）。

## 1. 这是什么项目

SHAP（SHapley Additive exPlanations）是博弈论加性特征归因框架的事实标准实现：把「模型输出该记在哪些特征头上」表述成合作博弈的 Shapley 值分配问题，再为不同模型族提供从解析解到采样近似的整套求解器。`README.md:18` 自述为 "a game theoretic approach to explain the output of any machine learning model"，安装通道是 PyPI 的 `pip install shap` 或 conda-forge（`README.md:26-32`）；GPU 加速的 `GPUTreeExplainer` 由独立包 `shap-cuda` 提供，经 `pip install "shap[cuda]"` 一并安装（`README.md:34-42`）。

工程形态上有三个「现代版」特征值得先记住：

- **构建链换代**：以 `scikit-build-core`＋`nanobind>=2.0` 构建 C++ 扩展（`pyproject.toml:1-8`），取代了旧版的 C 扩展与 numba JIT——历史 numba 加速内核整体迁入 nanobind 扩展 `_cutils`（见 §4⑤）。版本号由 setuptools-scm 从 git 标签动态生成（`pyproject.toml:219-222`），本地未构建时 `shap/__init__.py:20-25` 回退占位串 `"0.0.0-not-built"`。
- **GPU 后端独立发布**：`backends/shap-cuda/` 是 uv 工作区里的独立 Python 包 `shap-cuda`，通过入口点组 `shap.tree_backends` 把 `cuda=shap_cuda:GPUTreeExplainer` 注册回主包（`backends/shap-cuda/pyproject.toml:43-44`）；主包 `pyproject.toml:135-136` 的 `workspace.members = ["backends/*"]` 把它纳入同一工作区。
- **前后端双端可视化**：Python 侧 matplotlib 绘图之外，force 图走 React 19＋D3 v7 前端，构建产物 `bundle.js` 被内嵌进生成的 HTML（`shap/plots/_force.py:289`）。

包门面 `shap/__init__.py` 的 `__all__` 共 43 项（命令现数），涵盖 12 个解释器别名、17 个 `*_plot` 旧式函数名与 `plots/datasets/links/utils/actions` 子包；matplotlib 缺失时不炸导入，而是把每个绘图函数换成抛 `ImportError` 的 `unsupported` 哨兵（`shap/__init__.py:35-41`、`shap/__init__.py:90`）。

## 2. 五分钟架构

理解本仓只需抓住两条主线：

**主线一：通用解释器旅程（模型无关）。** 用户写 `shap.Explainer(model, masker)`，`shap/explainers/_explainer.py:182-220` 负责自动分派：先探测 Linear/Tree/Additive 三类「实现感知」解释器（`shap/explainers/_explainer.py:187-194`），否则对可调用模型按掩码器类型选算法——`Independent` 且特征数 ≤10 用 exact、否则 permutation（`shap/explainers/_explainer.py:199-202`）；`Partition` 掩码器阈值放宽到 ≤32（`shap/explainers/_explainer.py:204-207`）；文本/图像掩码器带聚类则用 partition（`shap/explainers/_explainer.py:208-211`）。选定后直接换类：`self.__class__ = explainers.ExactExplainer` 再重跑子类 `__init__`（`shap/explainers/_explainer.py:224-233`）。运行期 `__call__` 逐行调用子类的 `explain_row`，收集 values/expected_values/mask_shapes 等字段后组装 `Explanation`（`shap/explainers/_explainer.py:376-487`）。每行的核心引擎是 `MaskedModel`（`shap/utils/_masked_model.py:16`）——它把「掩码→模型调用→链接函数」粘合成二元集合函数，必要算子（`_delta_masking`、`make_masks` 等）下沉到 `_cutils` 编译扩展（`shap/utils/_masked_model.py:8-13`）。

**主线二：树模型高速路径。** `TreeExplainer`（`shap/explainers/_tree.py:141`，全仓最大文件 2920 行）先由 `TreeEnsemble`（`shap/explainers/_tree.py:1032`）统一装载十余类树后端——XGBoost/LightGBM/CatBoost/sklearn/gpboost/pyspark/Treelite（装载器如 `shap/explainers/_tree.py:2352`、`shap/explainers/_tree.py:2616`、`shap/explainers/_tree.py:2716`）。在 `tree_path_dependent` 口径下 XGBoost 直接短路到原生 `pred_contribs=True`（`shap/explainers/_tree.py:590`），LightGBM/CatBoost 同理；不能短路时下沉到 CPU 扩展 `_cext.dense_tree_shap`（算法真身在 `shap/cext/tree_shap.h`）。GPU 路线则是 `GPUTreeExplainer`（`backends/shap-cuda/shap_cuda/_gpu_tree.py:36`），构造时先做 shap 与 shap-cuda 的版本一致性校验（`backends/shap-cuda/shap_cuda/_gpu_tree.py:47`），再调 `_cext_gpu.dense_tree_shap`（`backends/shap-cuda/shap_cuda/_gpu_tree.py:100-121`）。

两条主线在出口处汇合：归因结果统一装进 `Explanation`（`shap/_explanation.py:103`）——一个基于 Slicer 的可切片容器（`shap/_explanation.py:293`），支持 `mean`/`percentile`/`hstack` 等聚合（`shap/_explanation.py:719`、`shap/_explanation.py:739`、`shap/_explanation.py:813`）——再交给 `shap.plots` 各图型渲染。

## 3. 目录地图

14 个图谱层按职责归并成 7 组（层名与文件数取自图谱）：

| 组 | 图谱层（文件数） | 一句话 | 代表锚 |
|---|---|---|---|
| 构建与门面 | 图谱层 1 仓根配置文档脚本（12）＋图谱层 2 包门面（4） | scikit-build-core 构建定义与全包 API 桶文件 | `CMakeLists.txt:92`、`shap/__init__.py:102` |
| 扰动引擎 | 图谱层 3 utils 与动作（14）＋图谱层 4 maskers（9）＋图谱层 5 models（6） | 「隐藏一个特征等于什么」的完整抽象 | `shap/utils/_masked_model.py:16`、`shap/maskers/_masker.py:14` |
| 模型无关解释器 | 图谱层 6 通用与统计（10）＋图谱层 8 other 基线（7） | 从 exact 全枚举到 Kernel/Sampling/Permutation 近似 | `shap/explainers/_kernel.py` |
| 树与深度解释器 | 图谱层 7 树与深度（8） | 全仓算法核心：树高速路径＋DeepLIFT/期望梯度 | `shap/explainers/_tree.py:141`、`shap/explainers/_gradient.py` |
| C++/CUDA 引擎 | 图谱层 9 cext（5）＋图谱层 10 cutils（9）＋图谱层 11 shap-cuda（15） | nanobind 双扩展与独立 GPU 后端 | `shap/cext/tree_shap.h:385`、`shap/cutils/cutils.cpp:43` |
| 可视化 | 图谱层 12 Python 绘图（24）＋图谱层 13 前端 JS（18） | matplotlib 图型＋React force 图与 bundle.js 桥 | `shap/plots/_force.py:289`、`javascript/Makefile:3` |
| 基准与数据 | 图谱层 14 benchmark 与数据集（13） | 新旧两套评测体系＋内置数据集 | `shap/benchmark/_sequential.py:47`、`shap/datasets.py:17` |

## 4. 核心子系统深读

**① 核心对象与序列化。** `Explanation` 用 `MetaExplanation` 元类把类方法变成 OpChain 模板（`shap/_explanation.py:46-100`），每次切片记入 `op_history`（`shap/_explanation.py:35-43`）；2D output_names 的索引 workaround 里作者自留 FIXME（`shap/_explanation.py:525`）。序列化走自研块协议：`Serializer.__enter__` 连写 serializer_version/block_name/block_version 三个 pickle 帧（`shap/_serializable.py:57-64`），块尾写 `END_BLOCK___`（`shap/_serializable.py:66-68`）；`Deserializer` 读端三重校验（`shap/_serializable.py:119-156`），`__exit__` 最多跳过 100 个残留数据项找结束块（`shap/_serializable.py:158-166`）；`_instantiated_load` 按 `inspect.getfullargspec` 只把 `__init__` 认识的键传入构造、多余键静默丢弃（`shap/_serializable.py:44-45`）。链接函数只有 `identity` 与 `logit` 两个（`shap/links.py:10`、`shap/links.py:22`），逆函数直接挂在函数属性上（`shap/links.py:19`、`shap/links.py:31`）。

**② 掩码器与模型包装。** `Masker` 基类只声明接口（`shap/maskers/_masker.py:14`），`__call__` 是占位（`shap/maskers/_masker.py:21-22`）。表格三兄弟 Independent/Partition/Impute 同居 `shap/maskers/_tabular.py`——其中 `Impute` 只有构造器没有 `__call__`（`shap/maskers/_tabular.py:273-294`），docstring 承诺的相关性插补实际未实现。`Text`（559 行）与 `Image`（236 行）覆盖文本 token 与图像超像素；`Composite` 用 `co_argcount` 反射推算子掩码器参数个数（`shap/maskers/_composite.py:25-32`），两个非空聚类合并时直接 `NotImplementedError`（`shap/maskers/_composite.py:146-149`）。模型侧 `Model` 基类把 torch.Tensor 自动转 numpy（`shap/models/_model.py:25-29`），HF 文本三件套：`TransformersPipeline` 摊平 dict 输出、`TeacherForcing` 按 token 算 log odds、`TextGeneration` 负责目标句生成；注意 `TopKLM` 的序列化块名误写成 `shap.models.TextGeneration`（`shap/models/_topk_lm.py:258`、`shap/models/_topk_lm.py:271`），两端一致所以自身往返不受影响。

**③ 通用与统计解释器。** 十个文件覆盖四种精度/成本权衡：`ExactExplainer` 走 Grey 码全枚举（配合 `_cutils` 灰码内核）、`KernelExplainer` 是最通用的加权局部线性回归采样、`SamplingExplainer` 走 IME＋Sherman-Morrison 单样本岭回归更新、`PermutationExplainer` 是最快的工程近似。已知坑：`PermutationExplainer.__init__` 无条件 `np.random.seed(seed)`，`seed=None` 也会重置全局随机态（`shap/explainers/_permutation.py:66`）；`SamplingExplainer` 把差值方差转均值方差时除 `sqrt(n)` 而非 `n`（`shap/explainers/_sampling.py:181-182`）；`PartitionExplainer` 的 `output_indexes.startswith("max(")` 抢先截获使 `max(abs(` 分支不可达（`shap/explainers/_partition.py:757` 与 `shap/explainers/_partition.py:761`）；基类 `shap/explainers/_explainer.py:117` 的 `masker is list` 用 `is` 拿实例比类型对象恒为假，Composite 包装分支实际不可达。

**④ 树、深度与对照解释器。** `_tree.py` 之外，`pytree.py`（530 行）是纯 Python 参考实现，一维分支 `np.zeros(X.shape[0] + 1, n_outputs)` 漏了外层元组括号（`shap/explainers/pytree.py:193`）；`approximate` 参数的移除版本 docstring 写 v0.49.0（`shap/explainers/_tree.py:244`）而弃用警告写 v0.48.0（`shap/explainers/_tree.py:264`）。深度线按框架分发：`DeepExplainer` → PyTorch 版（`shap/explainers/_deep/deep_pytorch.py`）或 TF 版（`shap/explainers/_deep/deep_tf.py`，790 行）；TF 版替换 `tf_execute.record_gradient` 后的恢复代码不在 finally 块（`shap/explainers/_deep/deep_tf.py:363` 与 `shap/explainers/_deep/deep_tf.py:374-377`），求值抛异常会残留钩子。`GradientExplainer`（`shap/explainers/_gradient.py`，715 行）实现期望梯度。`other/` 基线组里 `_lime.py` 的 1D 分类路径把 `self.model` 覆写成内部又调 `self.model` 的闭包，触发即无限递归（`shap/explainers/other/_lime.py:49`、`shap/explainers/other/_lime.py:54`）；`_maple.py` 传 `fe_type="gbdt"` 给只认 `"rf"/"gbrt"` 的计分逻辑，`feature_scores` 静默全零（`shap/explainers/other/_maple.py:80-81`）。

**⑤ C++/nanobind 双扩展与 CUDA 后端。** CPU 侧两个扩展：`_cext`（TreeSHAP，源码 `shap/cext/`，注册入口 `shap/cext/_cext.cc`）与 `_cutils`（通用加速内核，`shap/cutils/cutils.cpp` 一次性 include 七个 `*_utils.h` 头）。`_cutils` 绑定强调出参 `.noconvert()`——否则 C++ 原地写入会落进临时转换副本后静默丢弃（`shap/cutils/cutils.cpp:43-45`）；聚类工具头要求入参带 `nb::device::cpu` 防 CUDA 张量被宿主端解引用（`shap/cutils/clustering_utils.h:12-16`）。`shap/cext/tree_shap.h`（1257 行）尾部还 `#include` 两个实验算法头（`shap/cext/tree_shap.h:1225-1226`）：求积型（arXiv 2605.04497）与干预型 Tree SHAP。绑定层因进度条直调 Python C API 必须持 GIL（`shap/cext/tree_shap_bindings.h:134`）。GPU 侧 `backends/shap-cuda/shap_cuda/cext/` 的四个算法头全是指向 `shap/cext/` 的符号链接，由 `backends/shap-cuda/_build_backend.py:27-41` 在打 sdist 时解引用成实文件、finally 恢复。

**⑥ 双端可视化。** `shap/plots/__init__.py` 导出 17 个公开符号（16 个图型函数＋`initjs`）（bar/beeswarm/waterfall/force/scatter/heatmap/violin/decision/text/image 等），标签文案集中定义在 `shap/plots/_labels.py`（13 个键）。force 图双实现：matplotlib 版（`shap/plots/_force_matplotlib.py`）与 HTML 版——后者读取 `resources/bundle.js`（2 行文件，首行许可指引＋单行 38 万字符压缩代码）内嵌进 HTML（`shap/plots/_force.py:289`）。前端 `javascript/` 的 `buildjs` 目标串联 `npm install && npm run build && npm run test` 之后才把 `build/bundle.js` 拷回 Python 资源目录（`javascript/Makefile:1-3`）——测试失败不污染包资源；同理直接手改 bundle.js 会被下次前端构建覆盖。

**⑦ 基准评测双体系与内置数据集。** `shap/benchmark/` 并存两套：旧版 `experiments/measures/metrics/models/plots`＋`methods.py` 的 17 个归因方法工厂（命令现数），新版 `_sequential.py`（顺序掩码曲线）/`_explanation_error.py`/`_result.py`。旧框架 `framework.py` 的 `from . import perturbation` 指向不存在的模块，导入即报错（`shap/benchmark/framework.py:7`），整文件是重构遗留死码。`shap/datasets.py` 提供 12 个具名数据集加载函数（`corrgroups60`/`independentlinear60` 为合成）＋学习排序的 `rank()`＋`cache()` 工具；数据 URL 钉死在数据仓 commit `fc3e290e`（`shap/datasets.py:17-19`），`cache()` 把远程文件下载进包内 `shap/cached_data/`（`shap/datasets.py:705-716`）——site-packages 只读环境下会失败。

## 5. 新人第一周路线

图谱 16 步导览按 5 天排（`tests/`、`docs/`、`notebooks/` 未入图，需自行浏览）：

- **Day 1（导览步 1-3）**：读 `pyproject.toml` 与 `CMakeLists.txt` 建立构建观感，再读 `shap/__init__.py` 摸清 API 面；下午过 `shap/_explanation.py` 的 Slicer 切片与 `shap/_serializable.py` 的块协议——这是后面所有解释器的公共语言。
- **Day 2（导览步 4-5）**：扰动引擎：`shap/maskers/_masker.py` → `_tabular.py` → `_text.py`/`_image.py` → `_composite.py`，配 `shap/utils/_masked_model.py` 的 `MaskedModel.__call__`（`shap/utils/_masked_model.py:58`）。动手跑 `README.md:59-74` 的 XGBoost 示例。
- **Day 3（导览步 6-8）**：`shap/explainers/_explainer.py` 的自动分派全流程，然后 Exact/Kernel/Sampling/Permutation 四选二精读，重点 `shap/explainers/_kernel.py` 的回归迭代。
- **Day 4（导览步 9-11）**：树主线：`shap/explainers/_tree.py` 的 `TreeExplainer.shap_values`（`shap/explainers/_tree.py:649`）→ `shap/cext/tree_shap.h` 主算法 → 对照 `shap/explainers/pytree.py` 参考实现；有余力看 `other/` 基线组与 `_ubjson.py`。
- **Day 5（导览步 12-16）**：`shap/cutils/cutils.cpp` 与七个工具头 → `backends/shap-cuda/` 独立后端 → `shap/plots/` 双端可视化 → `shap/benchmark/` 双体系收尾。

环境搭建只写文档里真有的命令：`uv venv`（`CONTRIBUTING.md:100`）、`pip install -e . --group test-core --group plots`（`CONTRIBUTING.md:121`）、CUDA 后端源码构建 `pip install -e backends/shap-cuda --no-build-isolation`（`CONTRIBUTING.md:138`）、`pre-commit install`（`CONTRIBUTING.md:149`）、`pytest`（`CONTRIBUTING.md:176`）。改前端必须走 `make buildjs`（`javascript/Makefile:1`）。

## 6. 构建与测试

- **主包构建**：`pyproject.toml:1-8` 声明 scikit-build-core＋nanobind；`CMakeLists.txt:41-58` 定义 `_cutils`（FREE_THREADED、STABLE_ABI、NB_STATIC），`CMakeLists.txt:87-97` 定义 `_cext`。两处都显式加 `NOMINSIZE`——注释实证 GCC `-Os`（nanobind 默认）下 path-dependent `TreeExplainer` 慢约 40%（`CMakeLists.txt:90-92`），是「体积换速度」的直接取舍。非 Emscripten 构建还会生成 `_cutils.pyi` 类型桩（`CMakeLists.txt:62-69`）。轮产物排除全部 C/C++/CUDA 源文件、钉稳定 ABI cp312（`pyproject.toml:253-256`）。
- **CUDA 后端构建**：`backends/shap-cuda/CMakeLists.txt:1` 的 CMake 下限 3.24（高于主包的 3.15）；CUDA 是可选语言，无工具链时整体跳过 `_cext_gpu` 只装纯 Python 包（`backends/shap-cuda/CMakeLists.txt:29`），错误推迟到运行期；架构列表 60/70/75/80、CUDA_STANDARD 17（`backends/shap-cuda/CMakeLists.txt:53-54`）。源码开发须双 `-e` 安装（pip 不读 uv 工作区，单装 `backends/shap-cuda` 会从包索引解析而非本检出，`backends/shap-cuda/README.md:88-89`）。
- **依赖组**：`pyproject.toml:51-119` 定义 plots/download-datasets/docs/test-core/test/nbtest 六组；test 组钉了 `tensorflow==2.22.0rc1` 与 `tf-keras==2.22.0rc0` 双 RC——注释说明 TensorFlow 2.22 才修复 Triton import crash（`pyproject.toml:92-95`）。
- **质量工具链**：pre-commit（`.pre-commit-config.yaml`）＋ruff（line-length 120，`pyproject.toml:278`）＋mypy（`pyproject.toml:141-146`）＋pytest（`--mpl -m 'not xslow'`，`pyproject.toml:260`）＋asv 基准（`asv.conf.json`、`CONTRIBUTING.md:196`）。文档有专门的 CodeRabbit AI 评审配置（`.coderabbit.yaml`，按路径定制五路评审指令）。

## 7. 设计哲学与坑

- **统一协议优先**：任何模型＋掩码器组合都应能走 `Explainer(model, masker)` 一个入口，代价是自动分派逻辑里堆满了类型探测（`shap/explainers/_explainer.py:102-133` 对 DataFrame/ndarray/tokenizer/TransformersPipeline 的连环包装），也埋下了 `shap/explainers/_explainer.py:117` 这类恒假条件。
- **算法下沉、Python 做胶水**：热路径全部下沉 C++（TreeSHAP 与 cutils），且 `_cutils` 刻意复刻 numba 版的负索引回绕与先乘后除舍入次序，保证迁移逐位一致（`shap/cutils/masked_model_utils.h:73-75`、`shap/cutils/partition_explainer_utils.h:13-16`）。
- **实验算法留在主链路里**：`shap/cext/tree_shap.h:1225-1226` 文末挂载求积型/干预型两个实验头，靠 `enable_experimental` 开关分派——但 GPU 版同名形参收下不用（`backends/shap-cuda/shap_cuda/cext/_cext_gpu.cu:404`），且 GPU 的 `independent` 分支实际跑干预算法（`backends/shap-cuda/shap_cuda/cext/_cext_gpu.cu:415`），CPU/GPU 不是同一实现。
- **已知坑精选**（详见各 explain 篇）：`shap/actions/_action.py:15-16` 的 `__repr__` 调不存在的 `__str__`，子类不补 `__str__` 即无限递归；`shap/maskers/_text.py:475` 的 `group2[-1] not in closers` 疑漏 `.s` 后缀（Token 对字符串键恒真）；`shap/benchmark/_sequential.py:216` 的 `score()` 依赖从未赋值的 `self.f`，一执行即 AttributeError；`javascript/visualizers/AdditiveForceVisualizer.jsx:467` 的 `"#rgba(0,0,0,0)"` 是井号拼函数的无效颜色串；`CONTRIBUTING.md:440` 把 PyPI 误写成 "PyPSA"；`README.md:360` 埋有 1×1 Facebook Pixel 追踪像素。
- **兼容性内债**：`shap/_explanation.py:525` 的 FIXME、`shap/explainers/_additive.py:62-65` masker 为 None 先算后抛的不可达 return、`shap/utils/image.py:32-43` 的 `make_dir` 对文件路径抛 `NotADirectoryError`——这类「作者自知」的债在仓内密度不低，读代码时对 FIXME/注释掉的 raise 保持警觉。

## 8. 深入索引

- **精讲 12 篇**：`../explain/explain-01-root-build-scripts.md`（仓根配置）～`explain-12-benchmark-datasets.md`（基准与数据集），与图谱 14 层一一对应，覆盖全部 154 个入图文件。
- **图谱**：`$REPO/.understand-anything/knowledge-graph.json`（728 节点/1263 边）；精简版 `onboard-input.json`（14 层摘要＋16 步导览＋30 枢纽节点）；批产物在 `.understand-anything/intermediate/`（32 件，全部经主会话逐批抽验订正）。
- **既有 DeepWiki 单元**：`讲透宇宙/05-侦/讲透AI-10K/shap__shap/`（26 内容页），可与本套文档互为背景参照，但其断言以本套源码锚定版为准。
- **上游文档**：`README.md`（安装与示例）、`CONTRIBUTING.md`（开发全流程）、`backends/shap-cuda/README.md`（GPU 后端）、`javascript/developer-docs.md`（前端开发）。
