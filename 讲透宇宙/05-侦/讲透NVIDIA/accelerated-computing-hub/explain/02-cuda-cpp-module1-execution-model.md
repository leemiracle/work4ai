# 02 · cuda-cpp 模块一：基础执行模型与 ach.h 的反常设计

## 角色定位

`tutorials/cuda-cpp/notebooks/01.*`（8 章）是 CUDA C++ 教程的地基模块：不教线程模型，先教「代码在哪执行」（01.02 执行空间）、「用什么容器装数据」（01.04 词汇类型）、「算法怎么组合」（01.03 扩展算法），把 Thrust/CCCL 库层用熟后才在模块三下探手写内核。每章的 `Sources/ach.h` 辅助头承担三件事：执行空间样板、热模拟（heat）数据工具、以及一个反常设计——部分章节的头文件尾部直接内嵌完整 main()，使 ach.h 可以单独 `nvcc ach.h` 编译运行。

## 内部结构

- **执行空间样板**（各章共有）：01.02-Execution-Spaces/Sources/ach.h:23-26 的 `is_executed_on_gpu()` 用 `NV_IF_TARGET(NV_IS_HOST, ...)` 宏在编译期分叉 host/device 路径；ach.h:32-42 的 `max_bandwidth()` 从 cudaDeviceProp 算理论内存带宽（memoryClockRate×busWidth×2）。01.02 版的灵魂是 ach.h:44-62 的 `where_am_I(expected)` 竞猜函数——手写逐字符比较而非 strcmp（规避 device 侧 CRT 差异），学员先猜再验证；01.03 起进化为 `I_expect`（01.04/Sources/ach.h:50-52）。
- **heat 命名空间**：五点差分热模拟是全课程的一贯示例载体。01.02-Execution-Spaces/Sources/ach.h:77-100 的 `heat::simulate` 以 `cuda::std::mdspan`（ach.h:79）把线性 universal_vector 映射成二维网格，`thrust::tabulate`（ach.h:81-99）对每个格点算 d2tdx2+d2tdy2（ach.h:89-94）更新温度。这套 stencil 在 01.04/Sources/ach.h:88-111 原样复用。
- **01.04 的内嵌 main()**：ach.h:118-136 在头文件尾部写完整 main——256×1024 网格、外层 100 次写盘×内层 100 步模拟的双层循环（ach.h:126-135）；配套的 `ach::init`（ach.h:55-63，边界 90.0/内部 15.0 初始化）与 `ach::store`（ach.h:65-72，写 `/tmp/heat_<step>.bin` 二进制）都声明为 static（仅本翻译单元可见），`simulate` 只留声明（ach.h:114-116）由示例 .cpp 各自提供。这是刻意安排：notebook 里 `ach.run("heat-2D.cpp")` 前可以先单独跑头文件版做基线。
- **01.03 练习桩**：variance.cpp:6-7 的 `auto squared_differences = ...;` 是故意的不可编译桩（TODO 要求换成 make_transform_iterator 表达式）；optimized-max-diff.cpp:15-18 的 `median` 刻意保留 `std::sort` CPU 实现并注释「rewrite to sort on GPU」——无防护原始解与 Solutions 修复版的对照点。01.03/Sources/ach.h 另有 NV_IF_TARGET 驱动的 GPU/CPU 检测与 mdspan stencil 模板（fanIn 12，全章示例 .cpp 都 include 它）。
- **01.06 内存空间**：ach.h:57-60 保持 universal_vector 基线（universal 内存自动迁移），`heat-2D-explicit-memory-spaces.cpp` 是显式 host_vector/device_vector 改写练习——用显式内存空间重写同一热模拟。
- **01.05 串行 vs 并行**：ach.h include 列表扩充 constant/counting/discard/transform/transform_output 五种迭代器头，服务迭代器优化主题。

## 外部连接

上游：ach.h 依赖 Thrust（universal_vector/tabulate/fill）+libcu++（cuda::std::mdspan、nv/target）。下游：模块二三的辅助头全部从这里出发演化——02.02 版把 heat::simulate 换成 stream 化 compute，03.02 版把 tabulate 换成手写 grid_kernel；`ach.py` 运行器（见 04 篇）读走 ach::store 写的 /tmp/heat_*.bin。测试链：notebook cell 内直接编译执行，无独立 pytest。

## 数据流

教学闭环是「改 .cpp → notebook 里编译跑 → 看动画」：示例 .cpp include ach.h → nvcc 编译（ach.py:19-21，-arch=native --extended-lambda）→ main() 跑热模拟按 ach::store 格式落盘（height/width 两个 int + 浮点数据）→ ach.py:34-47 的 drawframe 逐帧读 /tmp/heat_*.bin 渲染热度动画。执行空间演示则走 printf 路径（where_am_I/I_expect）。

## 设计决策

- **头文件内嵌 main() 是特性不是 bug**：让「热模拟基线」不依赖任何示例文件即可复现，notebook 可以先跑基线再展示优化版对比；代价是 ach.h 不能被多个 .cpp include 到同一程序（单 main 冲突），所以每章 Sources/ 是独立目录、ach.h 每章一份拷贝。
- **静态函数+声明分离**：init/store 设 static 避免 ODR 问题，simulate 留声明让每章练习重定义——这是「模板复制+局部漂移」维护模式的根因。
- **热模拟作为万能载体**：执行空间、迭代器、内存空间、异步、内核全用同一物理问题，学员的认知负荷只落在 CUDA 概念上。
- **练习桩不可编译是刻意的**：variance.cpp:6 的 `...` 强制学员动手而非抄答案。

## 新人提示

读这模块先看每章 Sources/ach.h 与上一章的 diff——教学演进全写在垫片变化里；跑示例务必在教程容器内（宿主机无 nvcc -arch=native 环境）；改 ach.h 记住它有 18 份副本（见 ONBOARDING 第 8 节陷阱 1）；01.04 的 mdspan 是 cuda::std::mdspan（libcu++ 移植版）非 std::mdspan，二者 API 有差异。
