# explain-01 · 项目总览与构建打包（根 10 件）

> 覆盖清单：图谱层 1「项目总览与构建打包」10 件——`README.md`（243 行）、`CLAUDE.md`（64 行）、`COMPILE_H100_L40.md`（113 行）、`check_bnb_install.py`（21 行）、`pyproject.toml`（175 行）、`setup.py`（49 行）、`CMakeLists.txt`（487 行）、`.clang-format`（37 行）、`.git-blame-ignore-revs`（20 行）、`.gitattributes`（1 行）。全部行号锚经 `nl -ba` 逐行核实（commit a616886）。说明：`CLAUDE.md` 在本仓是被分析对象（面向该仓贡献者/AI 协作者的协作规范），不是本知识库的运行指令。

## 1 角色定位

根目录这十件回答三个问题：**这是什么、怎么装、怎么参与开发**。

`README.md:11` 一句话定位："accessible large language models via k-bit quantization for PyTorch"，并立刻给出三大特性（`README.md:13-15`）：8-bit 优化器（block-wise 量化保 32-bit 性能）、LLM.int8()（vector-wise 量化＋16-bit 离群列分离处理）、QLoRA（4-bit 基座＋LoRA 可训练低秩适配）。入口 API 面收敛在 `README.md:17`：`bitsandbytes.nn.Linear8bitLt`、`bitsandbytes.nn.Linear4bit`、`bitsandbytes.optim`。

构建三件套的分工：`pyproject.toml` 声明元数据与 PEP 517 构建后端（scikit-build-core），`setup.py` 是 setuptools 侧的兼容壳（版本号 `0.50.3.dev0` 钉在 `setup.py:40`），`CMakeLists.txt` 是真正的原生编译剧本——一个文件编译出 CPU/CUDA/HIP/XPU 四种后端的 `.so`。

协作三件套的分工：`CLAUDE.md` 是 AI 协作开发的总纲（worktree 纪律、PR 检查、评审流程），`COMPILE_H100_L40.md` 是面向用户的窄场景编译手册（H100/L40 双架构），`check_bnb_install.py` 是 21 行安装自检脚本。卫生三件套（`.clang-format`/`.git-blame-ignore-revs`/`.gitattributes`）维护 C++ 代码风格与 git blame 可读性。

## 2 内部结构

### 2.1 README.md——支持矩阵是核心资产

`README.md:19-23` 系统门槛：Python 3.10+、PyTorch 2.4+（与 `pyproject.toml:46` 的 `torch>=2.4,<3` 互证）。`README.md:38-192` 是全仓最大的单块内容——平台×加速器×三特性的支持矩阵，图例在 `README.md:32-36`（🚧 计划/〰️ 部分支持/✅ 支持/❌ 不支持）。矩阵前的 `README.md:28-29` 特别声明：该表反映**开发分支**状态，稳定版要看 0.50.0 tag 的 README——这是多代矩阵并存的官方口径。

矩阵里有三行值得记住：CPU 行 `README.md:55-56`（最低 AVX2、优化档 AVX512F/AVX512BF16，三特性全 ✅）；MPS 行 `README.md:186-190`（Apple M1+，LLM.int8 ✅、QLoRA 4-bit ✅、**8-bit 优化器 🚧**——与 `backends/mps/ops.py` 实测吻合：该文件只注册量化/GEMV/GEMM 七个算子，零 optimizer 注册，见 explain-07）；表尾脚注 `README.md:193`（标星特性可用但缺性能优化）。

引用块 `README.md:209-243` 给三篇论文的 bibtex：QLoRA（arXiv:2305.14314，`README.md:218`）、LLM.int8()（arXiv:2208.07339，`README.md:229`）、8-bit Optimizers（ICLR 2022，`README.md:240`）。

### 2.2 CMakeLists.txt——四后端单剧本（487 行）

头部注释（`CMakeLists.txt:6-10`）定义三大开关：`COMPUTE_BACKEND`（cpu/cuda/hip/xpu）、`CUDA_VERSION`（一致性检查）、`COMPUTE_CAPABILITY`（分号分隔的架构表）。全文件骨架：

- 基座：`project(bitsandbytes LANGUAGES CXX)`（`CMakeLists.txt:48`）、C++17（`CMakeLists.txt:58-60`）、三组源文件常量（`CMakeLists.txt:63-65`：CPU 侧 `csrc/cpu_ops.cpp`+`pythonInterface.cpp`，GPU 侧 `csrc/ops.cu`+`kernels.cu`，XPU 侧 `xpu_ops.cpp`+`xpu_kernels.cpp`）；
- `COMPUTE_BACKEND` cache 变量默认 `cpu`、合法值枚举（`CMakeLists.txt:69-70`），`PTXAS_VERBOSE` 调试开关（`CMakeLists.txt:71`）；
- **CUDA 分支**：编译器版本正则取两位短码（`CMakeLists.txt:141-147`），与指定 `CUDA_VERSION` 不符直接 `FATAL_ERROR`（`CMakeLists.txt:151-152`）；架构表去重排序后逐一加 `-real`、最后一个架构额外保留 PTX（`CMakeLists.txt:226-239`）；产物名后缀 `_cuda${CUDA_VERSION_SHORT}`＋`BUILD_CUDA` 宏（`CMakeLists.txt:260-261`）；
- **HIP 分支**：默认 14 个 gfx 架构（gfx908 到 gfx1201，`CMakeLists.txt:270`）；4-bit GEMM 的 SIMT 内核与 dispatch 以 HIP 语言编译（`CMakeLists.txt:279-281` 把 `csrc/gemm_4bit_simt.cu`+`csrc/gemm_4bit.cu` 设为 `LANGUAGE HIP`）；后缀 `_rocm`＋`hipconfig` 探测版本（`CMakeLists.txt:283-298`，`ROCM_VERSION` 可覆盖并打 WARNING）；`__HIP_PLATFORM_AMD__`/`__HIP_PLATFORM_HCC__`/`BUILD_HIP` 三宏（`CMakeLists.txt:299-301`）；
- **XPU 分支**：强制 icx/icpx 编译器（`CMakeLists.txt:305-309`），从编译器版本输出抠四位年份做产物名 `_xpu2025` 类（`CMakeLists.txt:311-326`）；SYCL 链接旗标指向 pvc/xe-lpg/ats-m150 三代目标并开 large-GRF（`CMakeLists.txt:462-468`，且该 target 单独升 C++20，`CMakeLists.txt:466`）；
- **CPU 兜底**：后缀 `_cpu`（`CMakeLists.txt:327-329`）。

Windows 特判两处：HIP 后端先从 `ROCM_PATH` 自探编译器（`CMakeLists.txt:19-43`）；构建期 `NOMINMAX` 防 SDK 宏污染（`CMakeLists.txt:333-337`）。产物统一输出到仓内 `bitsandbytes/` 目录（`CMakeLists.txt:475` 与 `:487`）。

### 2.3 pyproject.toml 与 setup.py——双轨打包

`pyproject.toml:1-3`：构建依赖 `scikit-build-core`＋`setuptools>=77.0.3`＋`trove-classifiers`，backend 为 `scikit_build_core.setuptools.build_meta`。元数据要点：作者 Tim Dettmers、维护者 Titus von Köller 与 Matthew Douglas（`pyproject.toml:9-13`）；classifiers 覆盖 CUDA 11.8/12/13 三代（`pyproject.toml:28-30`）、三平台（`:33-35`）、Python 3.10-3.14（`:38-42`）；运行依赖仅三件（torch/numpy/packaging，`pyproject.toml:45-49`）；五组 optional-dependencies（benchmark/docs/dev/test，`pyproject.toml:57-73`）。质量工具链：mypy 对 `triton.*` 与 `scipy.stats` 静默（`pyproject.toml:163-169`）；`[tool.scikit-build]` 五行（`pyproject.toml:171-175`）里 `wheel.cmake = false`＋`editable.mode = "inplace"` 最关键——**wheel 阶段不再重复跑 CMake**，由 setup.py 的 build_py 钩子提前完成。

`setup.py` 是 Facebook 版权头的遗留兼容壳（`setup.py:1-4`）：`BinaryDistribution.has_ext_modules` 恒 True（`setup.py:15-17`，标记为带扩展的包）；`ExtBuildPy.run` 尊重 `BNB_SKIP_CMAKE` 环境变量跳过构建（`setup.py:22-23`），否则先跑 `build_cmake` 再收集文件（`setup.py:25-28`，注释明说时序原因），scikit-build-core 缺失时降级为 warning（`setup.py:29-33`）；`cmake_source_dir` 只在未跳过时注入（`setup.py:46-47`）。

### 2.4 卫生三件套

`.clang-format`：LLV 基座（`.clang-format:2`）、列宽 120（`:7`）、缩进 4（`:9`）、C++17（`:13`），最有信息量的是 19 个 `StatementMacros`（`.clang-format:14-33`）——`MAKE_kQuantizeBlockwise`（`:24`）、`MAKE_kQuantizeBlockwiseSmall`（`:25`）、`MAKE_BLOCKWISE8`、`MAKE_FUNC8/32` 等模板实例化宏全表，等于 csrc 内核工厂宏的一张索引（`MAKE_kQuantizeBlockwiseSmall` 对应 `csrc/kernels.cu` 里任务书未提的 :389 内核，见 explain-08/09 详述）。`.git-blame-ignore-revs` 五条格式化大提交（`.git-blame-ignore-revs:1-20`）：black+isort（`:2`）、行宽 80 重跑（`:5`）、去多余 f 前缀（`:8`）、ruff-format（`:14`）、CHANGELOG 倒序（`:17`）、clang-format 全仓（`:20`）。`.gitattributes` 仅一行：`*.bat text eol=crlf`（`.gitattributes:1`）。

## 3 外部连接

**Python 侧消费链**：根构建产物 `bitsandbytes/libbitsandbytes_cuda124.so` 一类文件被 `bitsandbytes/__init__.py` 的原生库加载逻辑消费（explain-02 详述），`check_bnb_install.py` 是这条链的端到端冒烟——`torch.rand(10,10).cuda()` 造参数与输入（`check_bnb_install.py:5-6`），`bnb.optim.Adam` 走一步 fwd/bwd/step（`:10-15`），`assert p1 != p2`（`:19`）确认参数真的被 8-bit 优化器更新过而非 no-op。注意它**只测 CUDA 与 8-bit 优化器**，不测 4-bit，也非多平台（`.cuda()` 硬编码）。

**文档出口**：`README.md:195-199` 链到 HF 官方文档与 Transformers/Diffusers/PEFT 三家集成文档——bitsandbytes 的实际主要入口是 HF 生态而非自身 API。赞助方 Hugging Face（`README.md:201-204`），许可证 MIT（`README.md:206-207`）。

**`COMPILE_H100_L40.md` 与 CMake 的接口**：手册中的命令就是 CMake 三开关的实例化——`-DCOMPUTE_BACKEND=cuda -DCOMPUTE_CAPABILITY="89;90"`（`COMPILE_H100_L40.md:38`），对应 sm_89（L40）与 sm_90（H100）（`:23-24`）；产物名规则 `libbitsandbytes_cuda<VERSION>.so`（`:49`）对应 `CMakeLists.txt:260` 的后缀拼接；PyTorch 与 Toolkit 版本错位时用软链或 `BNB_CUDA_VERSION` 环境变量（`:64-70`）。

**`CLAUDE.md` 与 `agents/` 目录**：`CLAUDE.md` 六节全部指向 `agents/` 下的具体指南——Dispatcher 角色读 `agents/dispatch_guide.md`（`CLAUDE.md:45-47`）、issue 分诊读 `agents/issue_maintenance_guide.md`＋`issue_patterns.md`（`:49-51`）、PR 评审强制先读六份指南（`pr_review_guide`/`architecture_guide`/`code_standards`/`api_surface`/`downstream_integrations`/`security_guide`，`:55-62`）、CUDA 内核改动加读 `agents/kbit_gemm_context.md`（`:64`）。worktree 命名规范也在 `agents/worktree_guide.md`（`:13`）。

## 4 数据流

**一次源码安装的数据流**（以 CUDA 为例）：`pip install -e .` → PEP 517 调 `scikit_build_core.setuptools.build_meta`（`pyproject.toml:3`）→ 走 `setup.py` 的 `ExtBuildPy.run`（`setup.py:20-34`）→ 触发 `build_cmake` → CMake 按 `COMPUTE_BACKEND=cuda` 进入 CUDA 分支（`CMakeLists.txt:81` 起）→ 校验 CUDA 版本（`:151-152`）→ 按架构表编译 `csrc/ops.cu`+`kernels.cu`（`:64`）→ 产物命名 `bitsandbytes_cuda124.so` 落进 `bitsandbytes/`（`:260`＋`:487`）→ Python 侧 import 时按名加载。开发迭代时 `editable.mode = "inplace"`（`pyproject.toml:175`）保证包内路径即构建输出路径，`.so` 重编后无需重装。

**H100/L40 快速通道的数据流**是同一管道的参数化收窄：架构表从全量 14+ 收到 `89;90` 两项后，编译时间从 5+ 分钟降到 1-2 分钟（`COMPILE_H100_L40.md:87`），产物 ~7MB（`:82`），代价是**该库只能跑在这两种卡上**（`:111-112` 明确警告，要跑别的卡须带 `"75;80;89;90"` 之类的分号表重编，`:113`）。

**git blame 的数据流**：clone 后执行一次 `git config blame.ignoreRevsFile .git-blame-ignore-revs`，五条格式化巨提交（`.git-blame-ignore-revs:2-20`）即从 blame 视图消失，`git log -L` 追内核演化时不被 ruff/clang-format 重排噪声淹没——对 `csrc/kernels.cu` 这类重格式化多次的文件尤其重要。

## 5 设计决策

**决策一：一套 CMake 剧本吃四种后端**。不按后端拆 CMakeLists，而是单文件内四分支＋三组源文件常量（`CMakeLists.txt:63-65`）。代价是 487 行的分支密度（CUDA 分支从 :81 到 :261），收益是版本探测、产物命名、安装路径逻辑只写一遍。HIP 侧把 CUDA 源文件直接 `LANGUAGE HIP` 复用（`:280`）是同一哲学的极致——AMD 侧不维护独立的 `.cu` 副本。

**决策二：版本短码写进文件名**。`_cuda124`/`_rocm62`/`_xpu2025` 后缀（`CMakeLists.txt:260/:283/:322`）让多版本 `.so` 可共存于同一目录，Python 侧按运行环境选载；`CUDA_VERSION` 校验失败即 `FATAL_ERROR`（`:151-152`）而非静默继续——**构建期发现版本错配比运行期符号缺失便宜一个数量级**。

**决策三：`CLAUDE.md` 把 AI 协作纪律写进仓里**。六条 MANDATORY（worktree `CLAUDE.md:1-11`、先查已有 PR `:15-23`、提 PR 前跑 lint `:25`、只跑相关测试 `:35`、评审必读指南 `:53-62`）配合 `agents/` 指南群，把"AI 参与开发"的流程标准化——这在 2025-2026 的开源仓里是先行做法，也解释了本仓 PR/issue 工作流的工业化程度。

**决策四：窄场景文档单独立文件**。`COMPILE_H100_L40.md` 全文只为"H100+L40 双架构编译"一件事服务（预置条件 `:7-10` 要求 CMake>=3.22.1/Python>=3.9/CUDA 11.8+——注意这里 Python 门槛 3.9 与 README/pyproject 的 3.10+ 不一致，文档滞后于打包元数据），不塞进主 README。同类需求照抄改架构表即可（`:113`）。

**决策五：blame 卫生作为一等公民**。`.git-blame-ignore-revs` 五条＋`.clang-format` 19 个 StatementMacros（`.clang-format:14-33`）说明维护者把"历史可考古"当作工程资产：前者抹平格式化噪声，后者保证 clang-format 不把内核工厂宏的模板实例化行折断成不可读形状。

## 6 新人提示

1. **看支持矩阵先确认分支**：README 矩阵是开发分支口径（`README.md:28-29`），生产环境请对照 0.50.0 tag；MPS 的 8-bit 优化器 🚧（`README.md:190`）意味着 Mac 上 QLoRA 可以、8-bit 优化器训练不行。
2. **装完先跑 `check_bnb_install.py`**：21 行覆盖"CUDA 可用＋Adam step 真改参数"最小闭环（`check_bnb_install.py:19`）；它过了不代表 4-bit 路径没问题，LLM.int8()/QLoRA 各有测试目录。
3. **改 C++ 前先跑 pre-commit**：`pyproject.toml:60-66` 的 dev 依赖里有 ruff+pre-commit；C++ 侧遵守 `.clang-format`（列宽 120），StatementMacros 列表（`:14-33`）新增内核工厂宏时要同步登记，否则格式化会破坏宏展开行。
4. **贡献代码从 worktree 开始**：`CLAUDE.md:1-11` 是 MANDATORY——主 checkout 永远干净，分支工作全在 `~/git/bnb-fix-<NUMBER>`；动手前 `gh pr list` 查重（`:20`）。
5. **版本错位三解法按序试**：重编（最稳）→ 软链 `.so`（`COMPILE_H100_L40.md:65`）→ `BNB_CUDA_VERSION` 环境变量（`:70`）；后两者是应急，升级 Toolkit 后应回到第一种。
6. **任务书锚勘误三处**（本知识库实测）：①`csrc/ops.cu` 的 HIP hipBLASLt 缓存分支是 `#if BNB_HIP && !defined(NO_HIPBLASLT)`（`csrc/ops.cu:288`）到 `#endif`（`csrc/ops.cu:345`），任务书作 288-346，末行差一；②`bitsandbytes/_ops.py` 的 int8_vectorwise_dequant 注册装饰器在 `:118`、`def` 行在 `:119`，任务书把 :118 记为 def 行；③`pyproject.toml` 的 `[tool.scikit-build]` 节为 171-175 行（本篇已按实测引用）。
