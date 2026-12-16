# 06 · samples：C++/Python 对等三件套与 CMake 链

> 对象：`samples/{helloWorld,apiUsage,memoryManagement}`——每个都有 cpp/ 与 python/ 双语对等实现，是 TensorRT-RTX API 的官方教科书。

## 角色定位

三件套是从 API 认知到内存掌控的递进课程，且**双语严格对等**：C++ 用 NvInfer 头文件与 CUDA Runtime，Python 用 `tensorrt_rtx` 与 `cuda.bindings`，连函数名都一一对应（C++ 驼峰 `createSerializedEngine` ↔ Python 蛇形 `create_serialized_engine`）。CI 的 build job 只编译这三件（`.github/workflows/build.py:23-27` cmake 配置+编译 samples），runSamples 目标构建即跑（`samples/CMakeLists.txt:49`）。

## 内部结构（带行号）

**helloWorld（入门）**：两层全连接 MLP。C++：Logger 实现 nvinfer1::ILogger（`helloWorld.cpp:32-56`）；STRONGLY_TYPED 标志（:84-85，TRT-RTX 只支持强类型网络）；addInput/addConstant/setWeightsName/addMatrixMultiply 逐层搭网（:91-124）；`--onnx=` 参数可切换 nvonnxparser 解析（:131-174，parseFromFile :153 后校验 IO 维度 :160-171）；AOT/JIT 两阶段注释是全仓最佳概念讲解（:176-185 与 :299-301——AOT 慢做一次可部署，JIT 快且面向本机 GPU，引擎不保证前向兼容须随 TRT 版本重建）。Python 对等：`hello_world.py:48` create_network、`:91` create_network_from_onnx（OnnxParser :102、parse_from_file :105）、`:129` create_serialized_engine（trt.Weights 包 numpy :151-152）、`:162` run_inference（execute_async_v3 :213、五轮循环 :199-229）。

**apiUsage（API 全景）**：C++ `apiUsage.cpp`——Logger :34、createBuilderConfig :70（动态 shape 的 optimization profile、compute capability 策略）、createNetwork :149、createSerializedEngine :198、`useOptionalAdvancedDynamicShapesAPI` :402、main :444。Python `api_usage.py` 457 行严格对等：create_builder_config :45（min/opt/max profile :51-57，`num_compute_capabilities=1`+`ComputeCapability.CURRENT` 换最快 AOT :69-70）、create_network :99、create_serialized_engine :155、`use_optional_advanced_dynamic_shapes_api` :177、InferenceContext 类 :205（run_inference :210 按 tensor size 逐 binding cudaMallocAsync :249-251）、main :434。

**memoryManagement（内存掌控）**：自定义分配器接管 TRT 内部分配。C++：SyncGpuAllocator 继承 nvinfer1::IGpuAsyncAllocator（`memoryManagement.cpp:67`，allocateAsync 内 cudaMalloc :80）；块注释 :59-66 是设计动机——默认 cudaMallocAsync 在 CiG mode 或 RTX Spark 统一内存环境可能分配失败，同步分配器根治但**牺牲 CUDA Graphs 支持且有轻微性能损失**；256 字节对齐说明 :124；动态 batch MLP 让 activation 随 shape 变（:141-142）；ScopedDeviceBuffers RAII :211；两条路径：kSTATIC=TRT 托管 activation（:282）与 kUSER_MANAGED=应用自管（:311-312，`updateDeviceMemorySizeForShapes` 按 shape 定尺寸后自分配）；main :378。Python 对等：SyncGpuAllocator(trt.IGpuAsyncAllocator)（`memory_management.py:52`，allocate_async 走 cuMemAlloc :58、deallocate_async 走 cuMemFree :69，同步 allocate/deallocate/reallocate 系列一并覆写 :77-87）；**构建前注册** `builder.gpu_allocator = allocator`（:96，注释明示让构建期分配也过自管账本）；demonstrate_trt_managed_memory :168 与 demonstrate_user_managed_memory :189 双演示；多 shape 重演 main :230。

**CMake 链三层**：根 `samples/CMakeLists.txt`——TRTRTX_INSTALL_DIR CACHE PATH（:20-24，空值 FATAL_ERROR :26-27）、find_package(CUDAToolkit)（:35）、add_subdirectory 三件（:44-46）、runSamples 顺跑全部（:49）。子目录如 `samples/helloWorld/cpp/CMakeLists.txt`——include 版本模块（:18）、add_executable（:36）、deprecated 警告抑制（:40）、get_version/get_library_name 探测（:45-46）、链接 `${TRTRTX_LIB_NAME} ${TRTRTX_ONNXPARSER_LIB_NAME} CUDA::cudart`（:53）。版本模块 `samples/cmake/modules/get_version.cmake`：get_version（:33）用 file(STRINGS REGEX "#define TRT_.*_RTX")（:39）从头文件抓版本，get_library_name（:78）拼带 soversion 的库名。

## 外部连接

上游只依赖 TRT-RTX SDK 安装目录（TRTRTX_INCLUDE_DIR/TRTRTX_LIB_DIR）与 CUDA Toolkit；**三件套之间零引用**——每个 .cpp 的 #include 全是 SDK 头（NvInfer.h/NvInferRuntime.h/NvOnnxParser.h，helloWorld :18-20、apiUsage、memoryManagement 各自独立）+ std 库 + cuda_runtime，无共享项目头。CI 链：`.github/workflows/utils.py` 的 setup_trt_rtx 下载 zstd 包流式解压装 SDK，build.py :23-27 调 cmake。demo/ 的 Python 侧与 samples 无 import 关系（demo 有自己的 utils 包）。

## 数据流

helloWorld：随机权重→AOT buildSerializedNetwork→serialize/deserialize→createExecutionContext(JIT)→cudaMallocAsync 双 binding→setTensorAddress→循环{memcpyAsync H2D→enqueueV3→memcpyAsync D2H→sync}×5。apiUsage：同一 MLP 加动态 batch profile 与 compute capability 策略，InferenceContext 封装多 shape 复用。memoryManagement：注册分配器→build（内部分配过账本）→kSTATIC 直接推理对比 kUSER_MANAGED 手动定尺寸→两种模式同 shape 重演验证。

## 设计决策

1. **双语对等而非双语抽象**：不做公共绑定层，两份代码平行演进，让读者逐行对照学 API 形状（这对 TRT-RTX 这种 Python 绑定与 C++ 同天发布的生态尤其重要）。
2. **分配器注册在 build 之前**（memory_management.py:96）：构建期与推理期分配同走一条账本，演示才完整。
3. **同步分配器是逃生舱不是默认**：cpp 注释 :59-66 明说 cudaMallocAsync 才是推荐路径，同步版为特定环境兜底——教学样本把取舍写在注释里。
4. **CMake 版本探测而非硬编码**：get_version.cmake 正则抓宏，SDK 升级无需改构建脚本。
5. **runSamples 一键验证**：构建完成立即运行三个可执行文件，CI 天然冒烟。

## 新人提示

入门顺序 helloWorld→apiUsage→memoryManagement，每件先读 C++ 再读 Python（或反之），对照表就在两份文件的同名函数间。跑法：`cmake -B build -S samples -DTRTRTX_INSTALL_DIR=<sdk>` 后 `cmake --build build`，或直接 `--target runSamples`（samples/CMakeLists.txt:45）。勘误提醒：samples 与 demo 是两个世界——demo 的 `demo/utils/engine.py` 走 polygraphy 高层封装，samples 手写底层 API，两者不共享代码；图谱层面 .cpp 的 import 边全部指向 SDK 头（文件系统中不存在于本仓），故 samples 子图是三个孤立连通分量，这是**设计使然不是图谱缺陷**。
