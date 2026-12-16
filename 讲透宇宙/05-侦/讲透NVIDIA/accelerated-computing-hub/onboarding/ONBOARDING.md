# NVIDIA accelerated-computing-hub 新人导览（ONBOARDING）

> 图谱基线：993 节点 / 944 边 / 14 层 / 16 步 tour @ c16da250；行号锚均经源码核实（2026-11-18）。

## 1. 定位：加速计算教学中心与六条教程线

NVIDIA 公开 GPU 教材总仓：交互教程+容器化环境+演讲实码三位一体；仓根 README.md 是唯一总索引（教程×Compose×Brev 机型矩阵），文字 CC BY-NC-SA 4.0、代码 Apache-2.0。六线同构（notebooks/ + brev/docker-compose.yml + test 入口）：cuda-cpp（三模块 18 章）、accelerated-python（五段+SWE 案例）、stdpar（ISO C++/Fortran）、floating-point-emulation（Ozaki）、nvmath-python（八课）、warp（四本）。外围：Accelerated_Python_User_Guide/、events/、resources/blogs/、部署线 tutorials/gpu-deployment/gpu-deployment-from-scratch.md（518 行）+docs/cscs.md。

CI 门禁：brev/discover-tutorials.bash:14-18 以 brev/docker-compose.yml 存在性枚举教程目录（构建矩阵与本地共用清单）；.github/workflows/build-brev-tutorial-docker-images.yml 按清单构建；.pre-commit-config.yaml 全 local hook。

## 2. brev Launchable 容器系统：四级 dispatch

brev/（25 脚本）的四级启动链（gosu→-user→generate-settings）：

1. **总入口** brev/entrypoint.bash:123-129 按 `<service>` dispatch 到 entrypoint-${SERVICE}.bash（base/jupyter/nsight/shell，entrypoint.bash:7）；root 建目标用户（entrypoint.bash:45-67）+gosu 切换（entrypoint.bash:81-85）；rootless Podman 补 libcuda soname（entrypoint.bash:21-37）并注入 LD_LIBRARY_PATH（entrypoint.bash:39-41）。
2. **服务 root 包装器**：brev/entrypoint-jupyter.bash:10 设 TERMINATING；entrypoint-jupyter.bash:31-37 在 Jupyter 非请求退出时重启兄弟服务。
3. **用户级入口**：brev/entrypoint-jupyter-user.bash:16 调配置生成器（jupyter-generate-settings.bash:7-15 主题、jupyter-generate-settings.bash:16-22 计时）；entrypoint-jupyter-user.bash:22-28 socat 转发端口；entrypoint-jupyter-user.bash:31-37 preferred_dir+exec jupyter lab。

Compose 模板 tutorials/accelerated-python/brev/docker-compose.yml：锚点 gpu-config（docker-compose.yml:20-30）/common-service（docker-compose.yml:37-43）/persistent-service（docker-compose.yml:45-48）；四服务 base（docker-compose.yml:48+entrypoint-base-user.bash:44 起 test.bash）/jupyter/nsys（docker-compose.yml:72）/ncu（docker-compose.yml:77-80）。剖析提权 brev/wrappers/nsys:8-13 setpriv；引擎选择 brev/dev-common.bash:17（dev-common.bash:63 podman）；全仓最大脚本 brev/test-docker-compose.bash（680 行）：test-docker-compose.bash:186 关停重启、:318 CuPy cache 隔离。

## 3. cuda-cpp 三模块：ach.h 反常设计与对照教学

三模块：01.x 基础执行模型（8 章）、02.x 异步（4 章）、03.x 内核（6 章），自顶向下（先 Thrust 再手写内核）；每章 Sources/（含刻意 bug）与 Solutions/（修复版）对照，辅助头逐章演化：

- 01.02：01.02-Execution-Spaces/Sources/ach.h:23-26 用 NV_IF_TARGET 宏分叉 host/device；ach.h:44-62 where_am_I() 竞猜函数手写逐字符比较（规避 device CRT 差异）。
- 01.04：ach.h:118-136 头尾内嵌完整 main()（256×1024 热模拟），头文件即可编译执行；ach.h:55-63 init/ach.h:65-72 store 均 static；ach.h:88-111 heat::simulate 用 mdspan 做五点差分。
- 02.02：ach.h:70 compute 参数化 mdspan；ach.h:135-168 CUB<200800 垫片——ach.h:151-154 universal_host_pinned_vector 别名+ach.h:160-168 手搓 DeviceTransform；ach.h:32 include nvtx3.hpp。
- 02.03：02.03-Streams/Sources/ach.h:157-165 垫片进化为 Bulk 透传 stream。
- 02.04：02.04-Pinned-Memory/Sources/ach.h:36-54 兼容层置顶；ach.h:131-140 stream 化 simulate。
- 03.02（.h→.cuh）：03.02-Kernels/Sources/ach.h:59-63 mdspan 别名；ach.h:84-91 grid-stride grid_kernel；ach.h:93-99 simulate（1024+ceil_div）；ach.h:101-102 store 空占位；ach.h:109-147 内嵌 main+cudaPeekAtLastError；ach.h:116-120 symmetry-check trick。
- 03.03：03.03-Atomics/Sources/ach.cuh:113-121 直方图 store；ach.cuh:129 main 起 1024×4096；ach.cuh:167-169 thrust::reduce 校验桶和==格点数——天然 race 检测器。
- 03.05/03.06：03.05-Shared-Memory/Sources/simple-shmem.cpp:5 __shared__、shmem.cpp:21 __syncthreads；03.06-Cooperative-Algorithms/Sources/maxwell.h:16-22 FDTD。

**ach.py 是每章复制的运行器**：02.02-Asynchrony/Sources/ach.py:19-21 nvcc 编译、ach.py:34-47 画热场动画；01.04 与 02.02 版 md5 一致（68ce154e）。

## 4. accelerated-python：五段结构与 SWE 六范式横评

notebooks/ 五段：fundamentals（00-07）、kernels（40-43 Numba、44-47 CUDA Tile 需 Ampere+）、distributed（60-62）、libraries、applications（80+81-87 SWE）。

SWE 收官案例 applications/swe_core.py（747 行）：swe_core.py:9-21 PDE docstring；swe_core.py:80 step_numpy；swe_core.py:44-46 solver 路径常量；swe_core.py:174 save_timing 写 timings.json、swe_core.py:465 load_timings 读。序列 81 NumPy→82 JAX→83 PyOMP→84 nanobind→85 CppJIT/CUB→86 mpi4py→87 synthesis；**81-86 写、87 读的依赖链**钉在 test/test_swe_notebooks.py:1-6 与 test_swe_notebooks.py:32-43；test_swe_notebooks.py:21-23 优先 SOLUTION。独立测试 test/test_notebooks.py:51 rglob SOLUTION notebook（test_notebooks.py:20 排除 81-87；test_notebooks.py:162 cutile 需 sm_80+）；brev/test.bash:23-25 先 GPU 探测；README.md:37-38 记 CppJIT 钉 ISC 2026 分支。

## 5. stdpar：stdexec 钉 commit 与 ranges vendor

C++ 线 notebooks/cpp/（lab1_daxpy/lab1_select/lab2_heat/lab3_tree）+Fortran 线 notebooks/fortran/（lab1-lab3，do concurrent 化）；lab2_heat 三连：并行算法化→MPI 重叠→stdexec senders 改写。

两条硬约束钉在 brev/docker-recipe.py（仓内唯一 HPCCM 程序化生成镜像的教程）：

- **stdexec 钉 commit**：docker-recipe.py:24 stdexec_commit='433dc54f...'；docker-recipe.py:18-23 注释：main 上的 __msplice_v 让 nvc++ 24.3（docker-recipe.py:12）EDG 前端 catastrophic error 崩掉 Lab 2；docker-recipe.py:128-135 拉该 commit 拷头文件进 /usr/include/。
- **GCC13 ranges vendor**：docker-recipe.py:91 把 tutorials/stdpar/include/ranges（10431 行）拷进 /usr/include/c++/13/ranges；docker-recipe.py:89-90 注释：官方 cartesian_product view 要求 HMM/ATS 且经 host 内存访问迭代器，vendor 版改为拷贝迭代器。

## 6. 其余三线：fpe / nvmath / warp

**floating-point-emulation**（Ozaki：double 切单精度切片累加仿真 FP64）：03 章 notebooks/03-Ozaki-I-Emulation/ 三变体——03.01（cpp/2a_unfused_emulation/）→03.02（2b_partially_fused）→03.03（2c_fully_fused），每目录 dgemm_emulation.cu+emulation_kernels.hpp+slicing.hpp；02 章 matmul/cuBLASDx；04 章 SYRK（04-Challenge-Exercises/cpp/3a_fused_syrk_emulation/）。位域核心 3a_fused_syrk_emulation/slicing.hpp:27-34 union double_structure（mantissa_lo/hi+exponent+sign）；slicing.hpp:36 bias=1023；slicing.hpp:59-61 rz_width；slicing.hpp:25 SLICING_FUNCTION 宏。Python 等价 utilities/python/emulation_slicing_impl.py:15/:20（get_slice_kernel）；emulation_utils.py 全用 x.view(np.int64) 位重解释；common_cuda.py 探测 compute capability；cpp_source/include/cuda_utilities.hpp 统一错误出口。独特 Compose：brev/docker-compose.yml:60 只跑单个 nsight Streamer 无 ncu。

**nvmath-python**：八课双本（01_kernel_fusion.ipynb+同号 SOLUTION 并列至 08_distributed_apis.ipynb）。

**warp**：四本 01__intro→02__ising_model→03/04__navier_stokes（04 可微分）；Compose 仓内唯一不带 profiler（tutorials/warp/brev/docker-compose.yml:43-56 仅 base+jupyter）。

## 7. GTC 演讲实码与博客七步

events/gtc_spring_2025/talks/ 三场演讲实码：S72685（cuda_techniques_compute_and_instruction_S72685/snippets/work_queue.cu 等）、S72686（cuda_graphs/graph_2_ways.cu 两种构图、green_contexts/、programmatic_dependent_launch/）、S72687（sample0.cu-sample5.cu）。博客七步 resources/blogs/modern_cuda_cpp_blogpost/code_steps/：0_base_error_example.cu 起每步叠一层（span→NVTX→CUB→容器→页锁定→stream）至 6_span_nvtx_cub_container_pinned_stream.cu 完全体。部署闭环 docs/cscs.md：Daint 无 daemon，镜像只能 CI 构建发布。

## 8. 陷阱与勘误（新人必读）

1. **ach.py 每章复制无真源**：01.04 与 02.02 版 md5 一致（68ce154e），改共享逻辑须逐章核对。
2. **solutions/ 是 symlink**：applications/solutions/swe_core.py→../swe_core.py（两份 solver 同），import 路径依赖它，当拷贝清理会断 SOLUTION notebook。
3. **CUB 垫片版本敏感**：#if CUB_VERSION >= 200800（02.02/Sources/ach.h:135）CTK 12.8+ 走官方 device_transform.cuh；02.02→02.03 stream 透传差异是教学演进非漏改。
4. **SWE timings.json 依赖链**：81-86 写、87 读，乱序跑 87 拿残缺数据；独立 runner 与有序序列是两套测试。
5. **UG 目录漏列两长教程**：Accelerated_Python_User_Guide/notebooks/README.md 未列 Chapter_cuda.core.ipynb/Chapter_cuda.cccl.parallel.ipynb。
6. **notebook 编号只许在文件名**：docs/brev_launchable_architecture.md 明定，PR 机器人会拦。
7. **ach.h 内嵌 main() 是特性**：删掉会破坏头文件独立运行演示。
8. **fpe 杂项笔误**：utilities/python/benchmark.py benchmark_dgemm_2_3 docstring 标 'Exercise 2.4' 与名不符；reference/cublaslt_runner.hpp 命名空间是 example。

## 快速上手

README.md 全景 → docs/brev_launchable_architecture.md 容器哲学 → brev/discover-tutorials.bash 清单机制 → 选线（cuda-cpp / 博客七步 / stdpar+gpu-deployment）→ 改动前查 .github/workflows/ 合规成本。
