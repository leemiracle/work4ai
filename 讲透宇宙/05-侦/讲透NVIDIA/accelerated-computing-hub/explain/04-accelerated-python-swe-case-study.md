# 04 · accelerated-python 线：Python↔C++ 桥梁与 SWE 有序案例

## 角色定位

`tutorials/accelerated-python/` 是 cuda-cpp 课程的 Python 对偶：fundamentals 从「GPU 是什么」教到 cuda.core（00-07），kernels 线 40-43 用 Numba 手写内核、44-47 进 CUDA Tile Python（需 Ampere+），distributed 线 60-62 覆盖 mpi4py/dask。它的独特贡献是**把 Python↔C++ 桥接做成一条渐进路径**——80 cpp_interop、84 nanobind、85 CppJIT/CUB 三种桥依次登场——并用 SWE（浅水方程）六范式横评（81-87）把全线的工具收拢到同一个物理问题上做公平计时。cuda-cpp 线的 ach.py 运行器（02.02-Asynchrony/Sources/ach.py:14-50 的 run() 函数）是这种「notebook 驱动 C++」模式的雏形；本线把它放大成完整案例研究。

## 内部结构

- **共享核心 swe_core.py**（applications/，747 行 30 函数）：swe_core.py:9-21 docstring 即 PDE 规格——连续性+动量方程、Rusanov interface flux、前向欧拉，离散更新 `q_new[i]=q[i]-(dt/dx)(F[i+½]-F[i-½])`；`bump_ic`（swe_core.py:51-64）造 1D Gaussian bump 初始条件（分裂成对向传播的两个波包）；`apply_bc_reflective`（swe_core.py:66）与 CFL 稳定步长 `fixed_dt`（swe_core.py:74）构成物理框架。`step_numpy`（swe_core.py:80）是唯一真源参考实现，所有工具版经 `max_diff(h_tool, h_numpy) < TOL` 验收。
- **计时与归档框架**：`timed_run`（swe_core.py:146-172）warmup=2+repeats=5 取 median/min/max，契约明言「fn must not return until its work is done」——同步责任在 runner；`save_timing`（swe_core.py:174-）把记录追加写 timings.json；`nsys_breakdown`（swe_core.py:437）附时间线分解到既有行；`load_timings`（swe_core.py:465）读取全部记录。规模工程：`device_l2_mib`/`llc_total_mib`（swe_core.py:277-286）探测硬件缓存、`sweep_points`/`timed_sweep`（swe_core.py:310-376）做规范网格扫描。
- **C++ 编译目标**：swe_core.py:44-46 定义三份路径常量——swe_step.cpp（单步内核）、swe_cub_solver.cpp（CUB 版 solver）、swe_raw_cuda_solver.cpp（手写 kernel 版），85 章 CppJIT 直接编译它们。
- **81-87 有序序列**：81 intro（NumPy 基线+框架教学）→82 JAX→83 PyOMP→84 nanobind（手写 C++ 扩展）→85 CppJIT/CUB（运行时编译 C++）→86 mpi4py（多进程）→87 synthesis（读全部 timings 画对比）。**81-86 各写 timings.json、87 只读**——这是仓内唯一有跨 notebook 写读依赖的序列。
- **测试三分离**：test/test_swe_notebooks.py:1-6 docstring 明言「81 through 86 write shared benchmark state and 87 reads it」；:32-43 硬编码 SWE_STEMS（pytest 参数化按列表序执行）；:21-23 `_runnable_notebook` 优先 solutions/ 变体；:65-67 逐 cell 执行（86 章切 pyhpc kernel）。独立 SOLUTION 测试 test/test_notebooks.py:51 rglob 收全部 `*SOLUTION*.ipynb`，:20 的 ORDERED_APPLICATION_PREFIXES（81-87）把有序序列排除出独立集合，:162 cutile 课探测 sm_80+ 不足则 skip。

## 外部连接

上游：NumPy/CuPy/JAX/PyOMP/nanobind/CppJIT/mpi4py 七套工具链（README.md:37-38 记录 CppJIT 钉课程 ISC 2026 分支、随镜像分发）；syllabi/ 六份大纲的 Compose 由 CI 在 generated 分支生成。下游：brev/test.bash:23-25 GPU 探测放行后把包测试+独立 notebook+有序 SWE 三套全跑；solutions/ 目录的 swe_core.py 等三件是 symlink（→../swe_core.py），保 CI 以 solutions 为工作目录时 import 路径一致。

## 数据流

单章流水：bump_ic 造初态 → 本章工具实现 step（对 NumPy 版校验 max_diff）→ timed_run 计时 → save_timing 追加 timings.json →（可选）timed_sweep 附规模扫描、nsys_breakdown 附时间线。87 章收束：load_timings 汇总 81-86 全部记录做跨工具/跨硬件对比表。CI 侧：test_swe_notebooks 按 SWE_STEMS 顺序逐本执行（依赖 timings.json 的写读序），test_notebooks 并行跑其余 SOLUTION。

## 设计决策

- **同一物理问题六范式**：bump/Rusanov/Euler 固定后，唯一变量是工具——计时可比性靠共享 swe_core 的初值/验收/计时三件套保证。
- **timings.json 落盘而非内存传递**：notebook 间不共享进程，文件是唯一跨章通道；代价是必须有序执行，测试框架为此专门设计。
- **solutions symlink 而非拷贝**：三份核心资产单一真源，CI 目录切换零成本；清理脚本误删 symlink 会断 SOLUTION。
- **同步责任下放 runner**（swe_core.py:151 契约注释）：计时框架不管 GPU 异步，各范式自己保证返回时结果就绪——避免框架层乱加 sync 污染 JAX/mpi4py 等惰性执行模型的计时。

## 新人提示

改 applications 目录结构要同时过 test_notebooks.py 与 test_swe_notebooks.py 两套；跑 87 前确认 81-86 已按序跑过（否则 timings 残缺）；单章调试用 `brev/test.bash 85`（pytest -k 过滤）；读工具章先读 swe_core 的 docstring（PDE 与验收标准都在里面），再看各章 SOLUTION 的 step 实现差异。
