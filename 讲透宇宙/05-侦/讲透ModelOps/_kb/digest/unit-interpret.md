---
unit: unit-interpret
title: InterpretML ONBOARDING（@003136ef）
type: audit
source: ../interpretml_interpret/onboarding/ONBOARDING.md
level: 工程
topics: [可解释机器学习, XAI, Explainable Boosting Machine, EBM, libebm C++ 内核, ctypes ABI, zone 注册, LIME, SHAP, 差分隐私, interpret-inline 前端]
related: [card-03-understanding, doc-00-overview]
---
# interpretml/interpret：玻璃盒 EBM 三层栈（Python＋C++＋JS）的图谱单元
InterpretML 0.7.8（HEAD 003136e，MIT）的 understand 图谱 ONBOARDING（八节）。要选型或深改 Explainable Boosting Machine、查 ctypes/C ABI 边界、zone SIMD/GPU 分派或可视化链时先读这里；三层栈认知与死代码清单都在本单元。

## 根本价值
解决「精度逼近 XGBoost/LightGBM 的梯度提升模型如何同时玻璃盒化」：EBM 每个特征贡献是一张可直接阅读的评分曲线（L7）。独特之处：三层栈的每条胶水缝（ctypes 纯 C ABI、webpack bundle）与 zone 机制都拆到可核查的源码行，做原生扩展/多后端内核分派可当参照。

## 关键结论
- 定位：微软可解释机器学习（XAI）旗舰 Python 包，核心卖点是 EBM「玻璃盒」梯度提升模型（L7）；代码分六个子包：玻璃盒／黑盒（Lime/SHAP/PDP/Morris）／灰盒／perf／data／privacy（差分隐私 EBM）（L9-16）；另有 `ext/` 插件机制（L18）。
- 一句话架构：Python 做数据清洗与 API 门面，C++ libebm 做 boosting 数值计算，JS 前端做渲染，三者以 ctypes 纯 C ABI 与 webpack 单文件 bundle 为胶水（L34）。
- C 边界：`libebm.h` 用 `EBM_API_INCLUDE` 宏声明 60 条纯 C 函数（L30）；`fit` 委托 `boost()` 把预处理 numpy 数组指针交给 `Native` ctypes 门面、单例加载 libebm（L29）。
- boosting 每轮：`GenerateTermUpdate.cpp` 按维度分派零维/一维/多维/随机四路生成最优更新（L31）；内核按 zone 分派——字符串注册表＋运行时探测指令集后在 cpu_64/avx2_32/avx512f_32/cuda_32 里选（L31）。
- 可视化链：`explain_global()`/`explain_local()` 产出 Explanation（L32）；`show` 探测宿主（Colab/Binder 等）后默认内联渲染 interpret-inline JS 包的 HTML（L32）。
- 设计取舍：ctypes 而非 pybind11——纯 C 函数＋`void*` 句柄，布局稳定靠 `static_assert(std::is_standard_layout...)`（L106）；两包拆分——`interpret-core`（无 Dash/JS 运行时依赖）与 `interpret`（Dash 壳）同版钉死、core 可单独装进轻环境（L108）；ext 插件走 entry_points，六 key 对六组（L109）。
- 死代码实证：`blackbox/__init__.py:9` 被注释的导入少下划线，PermutationImportance 解释器从未导出（L111）；`compute/objectives/` 17 个文件只有 11 个登记进注册表，CrossEntropy 系五个未登记即死代码（L112）；导入侧函数名直接带 `UNTESTED_*`、多分类后处理函数名 `multiclass_postprocess_RESTORE_THIS`（L113）。
- 版本与血统：0.7.8 三处钉同一版（`_version.py`/`setup.py`/前端 `package.json`），powerlift 独立 0.1.12（L20）；README 831 行中 162–777 行全是文献、Supported Techniques 表不能当作「每个都有本仓代码」的依据（L20、L115-116）。
- powerlift 边界：独立版本号的基准子项目，`interpret` 包不导入它（L117）。

## 去哪查
- L1-3 文首：HEAD 与图谱规模（1276 节点/2298 边/16 层/16 步）、「图谱层 N」约定
- L5-23 §1 这是什么项目：定位、六子包清单、版本三处钉同版、成熟度线索
- L24-35 §2 五分钟架构：README 示例驱动的五步数据流＋一句话架构
- L36-49 §3 目录地图：16 层归并五组（libebm 112／interpret 84／powerlift 28）
- L50-83 §4 核心子系统深读：C API／核心对象／boosting／分箱／zone／EBM Python 层／解释器插件／可视化八块
- L84-95 §5 新人第一周路线：tour 16 步排 5 天＋本地开发版构建链
- L96-103 §6 构建与测试：build.sh 八函数、setup.py 现编原生库、两包同版发布
- L104-118 §7 设计哲学与坑：四条取舍＋已知坑与勘误清单
- L119-123 §8 深入索引：12 篇 explain 逐篇主题＋图谱与 DeepWiki 口径
- 篇目与图谱位置：`explain/` 12 篇（根治理／C API／分箱／boosting／随机数／计算区／入口 utils／玻璃盒 DP／EBM Python 层／黑盒灰盒／可视化／powerlift）；图谱在本地克隆 `.understand-anything/knowledge-graph.json`（fingerprints 256 文件基线）

## 何时来查
- 问「EBM 是什么、精度与可解释怎么兼得」→ 本 digest → L7 定位＋L31 boosting 机制
- 问「Python 调 C++ 内核的 ABI 怎么设计／SIMD·GPU 多后端怎么分派」→ L29-31＋L106-107
- 问「InterpretML 里哪些功能其实没有代码」→ L111-116 死代码与 README 口径清单
- 问「可解释性该看哪个仓」→ 本 digest → card-03-understanding

## 局限与勘误
- 自述所有行号锚均为 `nl -ba` 现读核实（L3）；三个 `tests/` 目录与 `.github/` CI 未入图谱、内容不臆断（L22、L102）；DeepWiki 快照 23 个文件可能滞后、不作为事实来源（L123）。
- 单元 README 勘误：`_detect_*` 宿主探测实为 11 个（ONBOARDING §2 写 12）、9 个文件行数多算 1、`glassbox/__init__.py` 17 个导出非 16 等计数勘误（见单元 README）。
- 单元 README 验收：636 个「文件:行」锚全界内 0 坏、整行回源抽验 130 余处、2 条真错已修；DOCS 文字修正 19 处（含工人捏造 2 处已纠）；calls 假边更正删 8 补 3（见单元 README）。
- 单元 README 覆盖缺口：83 个文件零符号节点（含 `libebm.h` 等纯声明头）；shell/Makefile 函数未提取；C++ 盲区由工人重扫手补；`_clean_x.py` 50 个同名闭包只建首个（见单元 README）。
