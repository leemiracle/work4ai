# 05 · stdpar 线：ISO 标准并行 C++/Fortran 与两条工具链硬约束

## 角色定位

`tutorials/stdpar/` 教「不用任何 CUDA 方言把代码跑上 GPU」：C++ 走 ISO 标准的并行算法（`std::ranges::transform` 等，nvc++ 编译时自动卸载），Fortran 走 `do concurrent`。它是六线里唯一的「纯 ISO」路线，面向已有标准 C++/Fortran 代码库的迁移场景；也是仓内工具链最脆的一线——两条硬约束（stdexec 钉 commit、GCC13 ranges vendor）都源于编译器现实，是「教学理想 vs 编译器现实」碰撞的活标本。

## 内部结构

- **C++ 线四实验**：lab1_daxpy（notebooks/cpp/lab1_daxpy/daxpy.ipynb 44 cell，串行基线在 starting_point.cpp:41 的 `daxpy` 函数，八练习渐进到 std::ranges::transform）、lab1_select、lab2_heat（notebooks/cpp/lab2_heat/heat.ipynb 18 cell 三连：exercise1.cpp:68 的 TODO 要求以 `std::transform_reduce` 并行化 stencil；exercise2.cpp:76-81 MPI_Init_thread 多线程初始化+halo 通信重叠；exercise3.cpp:41 起用 `stde::sender auto iteration_step(...)` 以 stdexec senders 改写迭代步；配 bind_one_gpu_per_rank.bash 做 MPI 绑卡）、lab3_tree（books.sh 拉数据+tree.ipynb）。exercise1.cpp:184/241 已示范 `std::for_each(std::execution::par, ...)` 与 `for_each_n` 两种并行算法调用。
- **Fortran 线平行展开**：lab1_matmul/lab2_daxpy/lab3_heat；lab3 的 heat.ipynb:38 明言目标是「portable ISO Fortran 2023 mini-application」，:40 从 `do concurrent` 并行化 initial_condition 起步；exercise2.f90:100 与 exercise3.f90:100 的 `do concurrent(...) reduce(+:energy) shared(u_old,u_new)` 是 reduce+shared 子句的实战样本，exercise3.f90:194 再做内层并行——与 C++ lab2 同构对照。
- **镜像生成器 docker-recipe.py**（HPCCM，仓内唯一程序化生成镜像的教程）：基座 nvhpc:24.3-devel-cuda12.3（docker-recipe.py:12-14 版本三元组）+ LLVM18/AdaptiveCpp（docker-recipe.py:112-119 源码构建，供 std::execution 的第二种实现对照）+ range-v3/stdexec 头文件注入。
- **stdexec 钉 commit**：docker-recipe.py:24 `stdexec_commit='433dc54f93ab503b5595c2c7c047c8e9b80b62bd'`；docker-recipe.py:18-23 注释说明动机——stdexec main 分支的 `__msplice_v` 变量模板会触发 nvc++ 24.3 EDG 前端 catastrophic internal error，直接打断 lab2_heat 的第三连（senders 练习）；该 commit（2026-01-08）是最后一批既能在 nvc++ 24.3 multicore/gpu 双模式编译、又保留教程所教 `stdexec::on(sch, sender)` API 的版本。docker-recipe.py:128-135 以 `git fetch --depth=1 origin <commit>`+拷贝 include 到 /usr/include 完成注入；:125 注释「Bump this together with nvhpc_ver」。
- **GCC13 ranges vendor**：docker-recipe.py:91 把 tutorials/stdpar/include/ranges（**10431 行**的单文件）直接拷进 `/usr/include/c++/13/ranges` 系统头位置；docker-recipe.py:89-90 注释：官方 GCC13 cartesian_product view 要求 HMM/ATS（统一地址空间）且通过 host 内存访问底层 range 迭代器，容器/虚机环境常不满足；vendor 版改为**拷贝迭代器**。配套 include/ach/cartesian_product.hpp（docker-recipe.py:90）单独注入 /usr/include/ach/。

## 外部连接

上游依赖：nvc++（NVHPC 24.3）、GCC13（ranges 头被替换的对象）、stdexec/range-v3/AdaptiveCpp 三个上游仓库。下游：镜像 ghcr.io/nvidia/stdpar-tutorial 由 CI 按 docker-recipe.py 构建；教程服务沿用标准四服务 Compose（与 accelerated-python 同构，详见 01 篇）；README 记录推荐 4xL4/2xL40S 多卡机型（MPI 实验）。

## 数据流

教学流：notebook 讲解 → 学员改 exercise*.cpp → cell 内 `%sys` 编译运行（nvc++ -std=c++20/acc:gpu）→ 输出对比验证；lab2_heat 的 MPI 部分经 bind_one_gpu_per_rank.bash 把 rank 绑到 GPU。构建流：CI 跑 docker-recipe.py → HPCCM 产出 Dockerfile → 基础镜像 + ranges/cartesian_product/stdexec 三次头文件覆盖 + AdaptiveCpp 源码构建 → 教程镜像。

## 设计决策

- **钉 commit 而非 fork/patch**：stdexec 演进快于 nvc++ 前端修复，锁一个双方兼容的点并在注释里写清升版联动（docker-recipe.py:25「Bump together with nvhpc_ver」），把脆弱性显式化。
- **vendor 系统头而非 patch GCC**：直接覆盖 /usr/include/c++/13/ranges 让所有 `#include <ranges>` 无感吃到修补——粗暴但零构建链改动；代价是 10431 行 vendor 文件与 GCC 版本强耦合。
- **AdaptiveCpp 双实现**：同一套 std::execution 教两遍（nvc++ 原生 + AdaptiveCpp），让学员知道标准的多实现生态。
- **C++/Fortran 双线同构**：同一组算例（daxpy/heat）两种语言平行展开，迁移教学的最小冗余。

## 新人提示

改 lab 前先记住两条硬约束：动 nvhpc_ver 必查 stdexec_commit 是否仍编译；换 GCC 版本必重审 ranges vendor。lab2 的三连有依赖关系（exercise3 建立在 1/2 之上）。跑 Fortran 线用容器内的 nvfortran，宿主 gfortran 不认 `do concurrent` 的 GPU 卸载。镜像内 /usr/include/c++/13/ranges 是 vendor 版，别拿它当 GCC 官方头 Debug。
