# explain-01 · 仓根配置、文档与脚本（图谱层 1，12 文件）

## 1. 角色定位

这一层是仓库的「门面＋控制台」：12 个文件没有一个属于运行时代码，却决定了 shap 怎么被构建（`pyproject.toml`＋`CMakeLists.txt`）、怎么被协作开发（`CONTRIBUTING.md`、`.pre-commit-config.yaml`、`.coderabbit.yaml`、`.gitattributes`、`.git-blame-ignore-revs`）、怎么对外展示（`README.md`、`.readthedocs.yml`）、怎么被性能监控（`asv.conf.json`），以及两个特殊执行脚本（`scripts/run_notebooks_timeouts.py`、`scripts/run_pyodide_tests.py`）。它向下为图谱层 9/10 的 C++ 扩展与图谱层 11 的 uv 工作区后端提供全部构建定义——理解了这层，「现代版 shap」的工程形态就清楚了一半。

构建链的核心换代写在 `pyproject.toml:1-8`：`scikit-build-core>=0.10.0`＋`nanobind>=2.0.0` 取代旧版 C 扩展与 numba 构建链，`build-backend = "scikit_build_core.build"`。版本号走 setuptools-scm 动态生成（`pyproject.toml:45` 的 `dynamic = ["version"]`＋`pyproject.toml:219-222` 的 `version_file = "shap/_version.py"`）。

## 2. 内部结构

按职责分四组（行数均为 `nl -ba` 现数）：

**构建定义（2 件）**。`pyproject.toml`（370 行）：依赖仅 8 项核心包（`pyproject.toml:19-28`——numpy/scipy/scikit-learn/pandas/tqdm/packaging/`slicer==0.0.8`/cloudpickle），`requires-python = ">=3.12"`（`pyproject.toml:18`）；GPU 后端以 extra 形式挂接（`pyproject.toml:47-48` 的 `cuda = ["shap-cuda"]`）；六个依赖组 plots/download-datasets/docs/test-core/test/nbtest（`pyproject.toml:51-119`），其中 test 组钉双 RC——`tensorflow==2.22.0rc1` 与 `tf-keras==2.22.0rc0`，注释注明 TensorFlow 2.22 才修复 Triton import crash（`pyproject.toml:92-95`）；uv 工作区把后端纳入（`pyproject.toml:135-136`）；scikit-build 段排除全部 C/C++/CUDA 源文件出轮、钉稳定 ABI cp312（`pyproject.toml:253-256`）；cibuildwheel 段覆盖 linux/windows/macos 多架构（`pyproject.toml:345-370`）。`CMakeLists.txt`（100 行）：定义 `_cutils`（`CMakeLists.txt:41-58`，FREE_THREADED＋STABLE_ABI＋NB_STATIC）与 `_cext`（`CMakeLists.txt:87-97`）两个 nanobind 模块，并生成 `_cutils.pyi` 类型桩（`CMakeLists.txt:62-69`）；两处都加 `NOMINSIZE`——注释实证 GCC `-Os` 下 path-dependent TreeExplainer 慢约 40%（`CMakeLists.txt:90-92`）。非 scikit-build 环境直接 cmake 会 FATAL_ERROR（`CMakeLists.txt:10-14`）。

**协作文档（3 件）**。`README.md`（360 行）按图型组织五个入门示例：树集成（`README.md:55`）、transformers 文本（`README.md:135`）、DeepExplainer（`README.md:158`）、GradientExplainer（`README.md:188`）、KernelExplainer（`README.md:235`）；安装通道 pip/conda（`README.md:26-32`）与 GPU extra（`README.md:34-42`）；引用指南在 `README.md:351` 起的 Citations 节——但文档末尾 `README.md:360` 埋着一个 1×1 Facebook Pixel 追踪像素（`display:none` 的 img 标签）。`CONTRIBUTING.md`（462 行）覆盖从装环境（`CONTRIBUTING.md:70` 的 git+ 安装、`CONTRIBUTING.md:95` 的环境创建、`CONTRIBUTING.md:103` 的源码安装）到发布（`CONTRIBUTING.md:411` 的 Making releases）全流程；发布节有个复制粘贴笔误——conda-forge bot 的时序说明写成 "within a few hours of the PyPSA package being published"（`CONTRIBUTING.md:440`），应为 PyPI。`.coderabbit.yaml`（59 行）配置 AI 评审：profile=chill 聚焦真问题（`.coderabbit.yaml:8-9`），五路 path_instructions 按路径定制——Python 代码盯 SHAP 值加和性（`.coderabbit.yaml:29-35`）、`shap/cext/**` 盯 C++ 越界/溢出/泄漏/引用计数（`.coderabbit.yaml:36-40`）。

**协作配置（3 件）**。`.pre-commit-config.yaml`（48 行）：ruff＋ruff-format 双钩子（`.pre-commit-config.yaml:7-14`）、pre-commit-hooks 七件套（`.pre-commit-config.yaml:16-26`）、nbcheckorder 钩子排除 12 本排序未过的笔记本（`.pre-commit-config.yaml:28-48`）。`.gitattributes`（5 行）：全文件 `text=auto`（`.gitattributes:2`）＋CHANGELOG 并集合并（`.gitattributes:5`）。`.git-blame-ignore-revs`（13 行）：列 6 个全仓风格化提交（isort 排序、去尾随空白、EOF 修正、行尾重归一化、docstring 批量更新、ruff formatter），让 `git blame` 跳过纯格式提交。

**监控与脚本（4 件）**。`.readthedocs.yml`（23 行）：RTD 用 asdf 装 uv、`uv venv`＋`uv sync` 建环境（`.readthedocs.yml:9-19`）。`asv.conf.json`（22 行）：基准目录指向 `monitoring/`（`asv.conf.json:19-21`，该目录被 .understandignore 裁掉未入图），Python 钉 3.13（`asv.conf.json:18`）。`scripts/run_notebooks_timeouts.py`（104 行）：30 秒超时执行笔记本（`scripts/run_notebooks_timeouts.py:9`），维护两张豁免清单——允许失败 23 本（`scripts/run_notebooks_timeouts.py:11-35`）与允许超时 29 本（`scripts/run_notebooks_timeouts.py:37-67`，条目数命令现数）；执行集＝全部笔记本减去两清单（`scripts/run_notebooks_timeouts.py:72-76`）——实际效果是把 52 本笔记本完全排除在执行之外而非「跑了但宽容」；内核名取 `find_kernel_specs()` 第一个键（`scripts/run_notebooks_timeouts.py:79`），依赖字典迭代序而非显式选择。`scripts/run_pyodide_tests.py`（39 行）：在 Pyodide（WASM）环境跑测试套件，先启用 Node socket 文件系统（`scripts/run_pyodide_tests.py:17`）再导入 shap（`scripts/run_pyodide_tests.py:21-25`），并从 `SHAP_TEST_DATA_CACHE` 环境变量复用原生 CI 下载的数据缓存（`scripts/run_pyodide_tests.py:28-33`）——因为 socket 支持不等于 TLS 支持。

## 3. 外部连接

- 向下：`pyproject.toml:224-256` 的 scikit-build 配置直接驱动图谱层 9（`shap/cext/`）与层 10（`shap/cutils/`）的编译；`pyproject.toml:135-139` 的 workspace 定义把图谱层 11 的 `backends/shap-cuda` 变成同仓可编辑安装的成员。
- 向外：CI 侧由 GitHub Actions 消费（`.github/` 未入图）；AI 评审由 CodeRabbit 按 `.coderabbit.yaml:56-59` 的知识库配置读 `CONTRIBUTING.md` 作为代码规范来源；文档站由 ReadTheDocs 按 `.readthedocs.yml` 构建；性能基准由 asv 按 `asv.conf.json` 跑 `monitoring/` 下的基准脚本。
- `scripts/run_pyodide_tests.py:22` 显式导入 `shap._cext` 与 `shap._cutils` 验证 WASM 扩展可用，是全仓唯一同时点名两个编译扩展的脚本。

## 4. 数据流

这一层没有运行时数据流，但有两条「构建流」：①源码→轮：`pyproject.toml` 的 build-system 声明 → pip/uv 拉起 scikit-build-core → `CMakeLists.txt` 编译 `_cutils`（`CMakeLists.txt:41`）与 `_cext`（`CMakeLists.txt:87`）→ 装进 `shap` 包目录（`CMakeLists.txt:81`、`CMakeLists.txt:100`）→ 源文件被 `pyproject.toml:253` 排除出轮；②笔记本 CI 流：`notebooks/` 全集 → 减去 `scripts/run_notebooks_timeouts.py:72-76` 的两张豁免清单 → 每本 30 秒 `ExecutePreprocessor` 执行（`scripts/run_notebooks_timeouts.py:78`）→ 失败/超时即整体 RuntimeError（`scripts/run_notebooks_timeouts.py:97-98`）。

## 5. 设计决策

- **体积换速度**：nanobind 默认 `-Os` 优化体积，本仓两处显式 `NOMINSIZE` 并留下量化注释（`CMakeLists.txt:90-92`）——对一个以 TreeSHAP 速度为卖点的库，这是少见的「注释即决策记录」的好例子。
- **稳定 ABI cp312＋单轮多平台**：`pyproject.toml:256` 的 `wheel.py-api = "cp312"` 配合 cibuildwheel 多架构矩阵（`pyproject.toml:358-366`），显著减少发布轮数。
- **uv 工作区替代 monorepo 粘合**：`backends/*` 进 workspace（`pyproject.toml:136`）后，uv 一次 sync 装齐主包与 GPU 后端；但 pip 用户单装 `backends/shap-cuda` 会从包索引解析而非本检出（pip 不读 uv 工作区），所以 `backends/shap-cuda/README.md:88-89` 要求双 `-e` 安装。
- **RC 钉版的务实**：test 组宁可钉 `tensorflow==2.22.0rc1` 也要避开 Triton import crash（`pyproject.toml:92-95` 注释引用 tensorflow#124205），并留了「稳定版发布后移除」的 TODO。
- **AI 评审路径化**：`.coderabbit.yaml:28-51` 五路指令把「这类代码该盯什么」显式写成配置——数值加和性、C++ 内存安全、测试确定性各有专人（AI）负责，这是把 review checklist 基础设施化的做法。
- **Pyodide 支持进主线**：`scripts/run_pyodide_tests.py` 说明 WASM 是受支持的构建目标，`CMakeLists.txt:5-8` 的 EMSCRIPTEN 分支（补 `#include cstdio`）与之呼应。

## 6. 新人提示

- 改 C++ 后先读 `pyproject.toml:126-133` 的 uv cache-keys——`shap/cext/*.h` 与 `shap/cutils/*.h` 都在键里，改头文件才会触发重建；只改 `.py` 不需要重编。
- 本地开发三步照抄 `CONTRIBUTING.md:95-123`：`uv venv` → `uv sync --group test-core --group plots` → `pre-commit install`；GPU 后端再补 `CONTRIBUTING.md:138` 的 `pip install -e backends/shap-cuda --no-build-isolation`。
- `CMakeLists.txt:10-14` 会拒绝裸 cmake——别绕过 pip/uv 直接 cmake，构建缓存目录由 scikit-build 管理（`pyproject.toml:250`）。
- 新增笔记本时检查两张豁免清单（`scripts/run_notebooks_timeouts.py:11-67`）：清单的本意是「这些老笔记本已知跑不动」，新笔记本不应进清单，进了就永远不会被执行。
- `README.md:360` 的 Facebook Pixel 与产品功能无关，是从旧版官网模板带来的遗留；fork 内部版本时可考虑移除。
- 版本相关问题先看 `CONTRIBUTING.md:379` 的 Versioning 与 `CONTRIBUTING.md:411` 的发布清单，别只看 tag。
