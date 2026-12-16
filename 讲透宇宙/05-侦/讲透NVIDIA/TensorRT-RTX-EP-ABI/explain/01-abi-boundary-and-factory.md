# 01 ABI 边界与工厂：.def/.lds 两符号 + provider_factory 2640 行

## 角色定位

这一层回答一个问题：**ONNX Runtime 如何在不认识任何 TensorRT 代码的前提下，把这个 EP 装载进来**。答案是把接触面压到物理最小——整个共享库对 ORT 只导出两个 C 符号，其余全部符号对外不可见；`tensorrt_rtx_provider_factory.cc`（2640 行）是这两个符号背后的全部实现，充当 ORT 插件体系与 EP 内部 C++ 世界之间唯一的翻译层。它是仓内"离 ORT 最近"的代码：上面是 ORT 的 C ABI 函数表，下面是 EP 自己的类体系。

## 内部结构（带行号）

**导出表**。Windows 侧 `src/tensorrt_rtx_execution_provider.def:1` 只有两行：`CreateEpFactories @1` 与 `ReleaseEpFactory @2`（序号导出）。Linux 侧 `src/tensorrt_rtx_execution_provider.lds:1` 是版本脚本：`VERS_1.0.0` 语言块里 `global:` 声明同名两符号，`local: *;` 把其余一切吞掉——这意味着 EP 内部的所有 C++ 符号（包括模板实例化）都不会与宿主进程的其它 DSO 冲突，是插件隔离的硬保证。

**入口 `CreateEpFactories`**（factory.cc:2518）分四步：①空参防御——`ort_api_base` 为 null 时连 OrtStatus 都造不出来，只能返回 nullptr 交给 ORT 判错；②**API 版本协商**——`trt_rtx_ep::ApiInit(ort_api_base)` 把"单个 DLL 载入任意兼容版本 ORT host"变成协议：请求版本失败时降级取 v1 API 报错（`CreateStatus` 自 v1 起就在 OrtApi 偏移 0，factory.cc:2543 附近注释钉版）；③`std::call_once` 加载可选 `tensorrt_plugins`（Windows 经 `GetCurrentModuleDirectory(&CreateEpFactories)` 用入口函数自身地址定位 EP 目录，Linux 用 `dladdr`，见 factory.cc:2585 起的平台分支）；④`std::make_unique<TensorrtRtxExecutionProviderFactory>` 产出唯一工厂写入 `factories[0]`。`ReleaseEpFactory`（factory.cc:2628）只是带 null 防御的 delete。

**工厂方法群**（声明于 `src/tensorrt_rtx_provider_factory.h:155-190`，全部 `static ... ORT_API_CALL`）：身份四件套 GetName/GetVendor/GetVersion/GetVendorId（factory.cc:987/998/1009/1020）；`GetHardwareDeviceIncompatibilityDetailsImpl`（factory.cc:1294）做设备级否决——非 NVIDIA 设备、算力探测失败、按架构推最低驱动版本（Blackwell CC 12.x 需 ≥570.00，factory.cc:1355）；`GetSupportedDevicesImpl`（factory.cc:1442）汇总枚举；`CreateEpImpl`（factory.cc:1613）创建 EP 实例；`CreateAllocatorImpl/ReleaseAllocatorImpl`（factory.cc:1721/1828）按设备探测 CUDA mempool 能力，失败记入 `mempool_runtime_disabled_` 并回退 BFC arena（`ShrinkCudaMempoolAllocators` factory.cc:816、`CreateBfcArenaForDevice` factory.cc:867）；`CreateDataTransferImpl`（factory.cc:1837）；`IsStreamAwareImpl/CreateSyncStreamForDeviceImpl`（factory.cc:1866/1877）；`ValidateCompiledModelCompatibilityInfoImpl`（factory.cc:1997）把 64 字节引擎头 hex 解码后交给 `nvinfer1::IRuntime::getEngineValidity` 三态判定（kVALID→SUPPORTED_OPTIMAL，kSUBOPTIMAL→PREFER_RECOMPILATION，kINVALID→UNSUPPORTED）；还有图形互操作 Init/DeinitGraphicsInterop（factory.cc:2186/2407）与外部资源导入器（factory.cc:2458）。

## 外部连接

向上：`OrtEpFactory` C 函数表（ORT 提供）；`CreateEpFactories` 的签名就是 ORT 动态加载 EP 库后 `dlsym` 的目标。向下：`CreateEpImpl` 构造 `TensorrtRtxExecutionProvider`（见 02 篇）；分配器路径接 ep_arena/cuda_mempool_arena（05 篇）；设备探测依赖 NVML/CUDA driver API；引擎头校验依赖 TRT-RTX runtime。横向：`tests/test_tensorrt_rtx_proto_preprocessing.cpp:395` 的 `CompileModelWithTrtRtx` 只是测试本地辅助函数——**它不是 ABI 方法也不是导出符号**（名勘误：别被"Compile"字样骗到导出表里找它；真正的编译入口是 `OrtEp::Compile`，ep.cc:2824 装填、ep.cc:4160 实现）。

## 数据流

以 ORT 加载会话为轴：ORT `dlopen` EP 库 → `dlsym(CreateEpFactories)` → 版本协商 → 可选插件加载 → 工厂就位 → ORT 逐设备问 `GetHardwareDeviceIncompatibilityDetails`（不合格设备在此被否决）→ `CreateEpImpl` 得到 EP → 后续 allocator/datatTransfer/sync-stream 按需创建 → 会话编译期 `ValidateCompiledModelCompatibilityInfo` 用引擎头做快速兼容预判。两个导出符号只在首尾出现：加载时 Create、卸载时 Release。

## 设计决策

①**两符号 ABI 是刻意的极简主义**：符号越少，兼容面越小，版本协商（factory.cc:2536 注释明言取代了无条件 `GetApi(ORT_API_VERSION)`）才能兑现"一个 DLL 服务整个版本区间"。②序号导出（@1/@2）而非名字导出在 Windows 上省去名字装饰问题。③mempool 失败**按设备记忆**再回退（factory.cc:839-865 的 disabled 集合），而不是全局降级——单卡驱动异常不连坐其它卡。④`GetEngineValidity` 用互斥锁包住 runtime 创建（factory.cc:2056 的 `runtime_creation_mutex`），因为 TRT runtime 创建不是线程安全的。

## 新人提示

读这层的顺序：先看 12 行的 .def/.lds 建立"边界极小"的直觉，再从 factory.cc:2518 正向读到工厂构造，然后跳到 factory.h:65 看成员布局。改代码时记住：**任何新导出符号都是 ABI 破坏**，加功能走 provider options（`src/tensorrt_rtx_provider_options.h`）而不是新入口；调试设备不被枚举的问题先看 GetHardwareDeviceIncompatibilityDetailsImpl 的 reason 码路径（factory.cc:1311-1360）。
