# TensorRT-RTX-EP-ABI 上手指南（ONBOARDING）

> 基于 763 节点/856 边图谱（13 层/14 步 tour）写作。行号锚约定：factory.cc=src/tensorrt_rtx_provider_factory.cc，ep.cc=src/tensorrt_rtx_execution_provider.cc，均可 `sed -n` 复核；图谱在仓内 `.understand-anything/knowledge-graph.json`。

## 1. 定位

NVIDIA 面向 **RTX GPU 客户端推理**的 ONNX Runtime 执行提供方（EP），以独立插件实现 **ORT Plugin EP ABI**——不在 onnxruntime 主干内，而是被 ORT 动态加载的共享库（README.md，Ampere 起）。场景为消费级/工作站。README.md 的 Test Matrix 是版本兼容唯一权威：EP 0.5 ↔ 基线 ORT 1.30.0（兼容 1.24.x–1.30.0）↔ TRT-RTX 1.7.x.x；Linux 自 0.3、Windows-on-Arm 自 0.4。能力演进：weight streaming、CUDA graph、weightless EPContext、compile-only AOT、CIG 图形互操作。顶层布局：`src/`、`tests/`（gtest+`python_tests/`）、`examples/cxx/`（10/20/21/30/40 五组）、`tools/benchmark/`、`python/` wheel、`docs/`、`cmake/`+根 `CMakeLists.txt`（810 行，CUDA 12.9；TRT_RTX_ROOT 必填、ORT SDK 默认 1.30.0）。

## 2. 两符号 ABI 边界 + 工厂

EP 对 ORT 暴露的**全部符号只有两个**：Windows 导出表 `src/tensorrt_rtx_execution_provider.def:1`（CreateEpFactories@1/ReleaseEpFactory@2）与 Linux 版本脚本 `src/tensorrt_rtx_execution_provider.lds:1`（global 仅两符号、`local: *;` 吞掉其余一切）。入口 `CreateEpFactories` 在 factory.cc:2518：先 `ApiInit` 做 **API 版本协商**（单个 DLL 可载入区间内任意 ORT host），再 `std::call_once` 从 EP 自身目录加载可选 `tensorrt_plugins`，产出唯一工厂（`src/tensorrt_rtx_provider_factory.h:65`）。工厂 ORT_API_CALL 方法群：身份四件套（factory.cc:987/998/1009/1020）；设备枚举（factory.cc:1442）与兼容判定（factory.cc:1294，非 NVIDIA/算力失败/按架构推最低驱动，Blackwell 需 ≥570.00 factory.cc:1355）；CreateEpImpl（factory.cc:1613）；分配器（factory.cc:1721/1828，探测 CUDA mempool 失败回退 BFC：factory.cc:816/867）；CreateDataTransferImpl（factory.cc:1837）；流感知（factory.cc:1866/1877）；引擎头校验（factory.cc:1997，64 字节 header 走 `IRuntime::getEngineValidity` 三态，`kTensorRTEngineHeaderSize=64` 在 src/tensorrt_rtx_execution_provider.h:71）。**名勘误**：`CompileModelWithTrtRtx` 不是 ABI 方法也不是导出符号，只是测试辅助函数（tests/test_tensorrt_rtx_proto_preprocessing.cpp:395）；ABI 级编译入口是 `OrtEp::Compile`（ep.cc:2824 装填、:4160 实现）。

## 3. EP 心脏：execution_provider.cc（6925 行）

全仓最大文件，`TensorrtRtxExecutionProvider` 的**构造函数（ep.cc:2806）本身就是图分区器**——约六百行完成配置解析/分区/引擎构建/缓存挂接；构造体内装填接口指针（ep.cc:2818）。分区核心 `GetSupportedList`（ep.cc:935）：OrtGraph 经 `OrtGraphToProto` 转 proto、问 TRT parser 要支持区间、递归下钻控制流子图（ep.cc:979），环检测 DFS `FindCycleHelper`（ep.cc:519），迭代上限 `max_partition_iterations_=1000`（src/tensorrt_rtx_execution_provider.h:631）。入口 `GetCapabilityImpl`（ep.cc:3592）在主图/子图两处调用（ep.cc:3943/4049）。`CompileImpl`（ep.cc:4160）产出 fused node 与 OrtNodeComputeInfo；执行期 CreateState/Compute 装填在 ep.cc:5491，`setTensorAddress` 绑张量（ep.cc:5728）。配套：runtime cache 挂接与析构序列化写回（ep.cc:160/293/:385-410）、weight streaming 预算（ep.cc:484/495）。906 行头文件承载运行时角色（weight_streaming_budget_ 在 src/tensorrt_rtx_execution_provider.h:639）。

## 4. 图改写五 pass 管线

模型进 EP 先改写。编排器仅 36 行：`src/trt_proto_preprocessing.cc:14` 按固定顺序跑：①QDQ 降低（:17，`src/qdq_lowering.cc` 2291 行全仓第二大）；②bool 逻辑输出规范化为 int32 桥（:22，`src/logical_output_compatibility.cc`）；③WebNN 无界 Clamp 补默认值（:26，`src/clip_bound_compatibility.cc` 位级半精度判 ±inf）；④膨胀池化降级 ExtractSlice（:30，`src/pooling_dilation_compatibility.cc` 两段式 TryBuild→BuildSliceParameters）；⑤多 RoPE 缓存偏移（:32，Phi-4 LongRoPE，`src/multi_rotary_cache_concat_offset.cc`）。qdq 决策架构：`TensorDataView`（qdq_lowering.cc:59）统一 external_data/raw_data/typed_fields 三种张量字节来源；决策结构（:1540）、基础判定（:1626/:1653）、常量 DQ 折叠（:1311）、zero-point 提升（:1458）、对称候选（:1695）、总入口（:1904）。

## 5. EPContext 与流式 I/O

编译产物序列化为 **EPContext ONNX 节点**。`src/onnx_ctx_model_helper.cc`（1166 行）的 EPContextNodeHelper 是中枢：InitializeEngineOutput（:250）决定引擎写缓存还是临时目录、CreateEPContextNode（:390）造节点，EP_CACHE_CONTEXT 属性按 embed_mode 内嵌字节（:596）或外置路径（:632）；hex 编解码（:128/:146）；跨平台映射读 DeserializeMappedEngine（:57 Windows/:97 POSIX）。**weight-stripped 引擎**：`.stripped` 扩展名识别（:225），refit 表经 ep_refit_table 属性持久化（src/weightless_refit.h:31），blob 头魔数 RFT1（src/weightless_refit.cc:52）。**流式装载**：`src/direct_cuda_stream_reader.cc`（509 行）pinned 双缓冲把引擎文件直读入显存——cudaHostAlloc staging ring（:183-193）、WaitSlot 等槽复用（:226）、非对齐读经对齐窗口+前缀裁剪（:37/:43）。**路径安全三分类**（src/utils/path_validation.h）：IsAbsolutePath（:34）、IsRelativePathToParentPath（:45，lexically_normal 后逐段查 `..`）、HasRootComponent（:79，堵 Windows `D:foo`/`\foo` 经 `operator/=` 丢基目录）；**只做词法检查不解析 symlink**（:22-25）。

## 6. 内存分配器 + secure_load

三层设备内存：**BFC arena**（src/ep_arena.cc 947 行+src/ep_arena.h 804 行，合并式分配器，Extend 双策略 src/ep_arena.cc:101，配置键在 src/ep_arena.h:88，拷贝自 onnxruntime::OrtArenaCfg 保键名一致）→ **CUDA mempool**（src/cuda_mempool_arena.h:50 CudaMempoolAllocator，cudaMallocAsync 后端按流释放，Shrink 调 cudaMemPoolTrimTo(0) 还显存）→ **设备/pinned 双 OrtAllocator**（src/tensorrt_rtx_allocator.h:35/:68）。GpuSyncAllocator（src/gpu_sync_allocator.h:31）是同步直通开关：实现 IGpuAsyncAllocator 转发 BFC——RTX 上 cudaMallocAsync 不可靠（CUDA Windows bug 5509073），经 setGpuAllocator 安装后杜绝任何分配触达它。**Windows 装载深水区**：src/dll_main.cc:45 DllMain 自钉根治 App Verifier 0x900（:22），且故意不调 ShutdownProtobufLibrary（src/dll_main.cc:30，loader lock 下等线程句柄触发 0x304）；src/secure_load.cc:150 verifyDllSignature 保证 DLL 在 EP 目录，`#ifdef TRT_RTX_EP_PRODUCTION_BUILD`（src/secure_load.cc:177）生产构建追加 NVIDIA Authenticode 验证（src/utils/security.h:289）；delayLoadNotifyHook（src/secure_load.cc:203）把 TRT 依赖 DLL 重定向到 EP 目录，经 __pfnDliNotifyHook2/__pfnDliFailureHook2（:308/311）注册。

## 7. 三级测试与 Python wheel

**C++ gtest**（tests/，30+ 文件）：唯一入口 tests/test_tensorrt_rtx_main.cpp:182，全局 ort_env 单例（:38）使 EP 注册跨用例持久；20 个 inline 模型工厂在 tests/test_tensorrt_rtx_model_builder.h 复用。代表套件：weight_streaming 19 TEST、路径穿越八用例（tests/test_tensorrt_rtx_path_traversal.cpp:68-133）、control_flow 分区归属、proto_preprocessing；dx/vk CIG 套件在 _WIN32 条件编译内。**Python**：wheel 侧 python/onnxruntime_ep_nv_tensorrt_rtx/__init__.py（374 行）_preload_* 家族编排装载顺序（:207/:326/:250 修 ELF soname 链接），约束是 **EP 只从自身目录加载 TRT 库**；测试侧 tests/python_tests/conftest.py:21 RegisteredEp+子进程 worker 隔离注册状态。**基准** tools/benchmark/trt_ep_perf_test.cpp：MeasureStage（:578，MemoryMonitor 采样 NVML 峰值）按 compile/load/inference（:711/:726/:741）分阶段计时。文档站选项页由 docs/generate_provider_options.py 从 src/tensorrt_rtx_provider_options.h（391 行 constexpr 键：nv_max_workspace_size :73、nv_weight_streaming_budget :211）自动生成。

## 8. 陷阱与勘误

①**条件编译盲区**：dx/vk CIG 测试与 secure_load 大量代码在 _WIN32/TRT_RTX_EP_PRODUCTION_BUILD 块内，tree-sitter 全盲，图谱结构由源码重扫补齐。②**ort_graph_to_proto.h 全盲**：994 行 header-only 的 ORT 图→ModelProto 转换核心（KahnsTopologicalSort src/utils/ort_graph_to_proto.h:302、双重载 :172/:186、回调 :157）被 scanner 完全漏提，节点关系全部人工补扫。③**根 CMakeLists 节点 id 污染已修复**：config:CMakeLists.txt 节点 id 曾被文本前缀污染致边悬空，已按 filePath 重建，validate-report 现 0 issues。④CompileModelWithTrtRtx 是测试本地辅助（见 §2）。⑤src/nv_includes.h 的 TRT_RTX_WEIGHTLESS_REFIT_SUPPORTED 由 TRT 版本门禁推导——weight-stripped 是**编译期开关**，同一 EP 在不同 TRT-RTX SDK 下能力面不同。⑥src/utils/filesystem_utils.h 把 const std::string& 重载一律 =delete，强制经 ToPathString 转换，杜绝 Windows ANSI 隐式解码。

## 快速上手

三步：①README.md Test Matrix 对齐版本；②读 .def/.lds 理解 ABI 极简边界；③沿 CreateEpFactories（factory.cc:2518）→CreateEpImpl（factory.cc:1613）→EP 构造（ep.cc:2806）→GetCapabilityImpl（ep.cc:3592）→CompileImpl（ep.cc:4160）→ComputeImpl（ep.cc:5491）主链；跑起来用 examples/cxx/10_ep-device-selection/。

*生成于 understand-anything 流水线。*
