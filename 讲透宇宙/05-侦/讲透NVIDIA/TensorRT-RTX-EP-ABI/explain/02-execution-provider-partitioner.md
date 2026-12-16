# 02 EP 心脏：execution_provider.cc 的会话、图分区与执行

## 角色定位

`src/tensorrt_rtx_execution_provider.cc`（6925 行，全仓最大）实现 `TensorrtRtxExecutionProvider`——工厂交出来的那个 `OrtEp` 实体。它承担 EP 的三段生命周期：**会话期**（构造时解析全部配置）、**编译期**（图分区 + 引擎构建 + 产物序列化）、**执行期**（每次 InferenceSession.Run 的 enqueue）。与常规印象不同，这个类没有独立的 "Partitioner" 组件——**构造函数本身就是图分区器**，这是本仓最独特的结构事实。

## 内部结构（带行号）

**构造函数即分区器**（ep.cc:2806-3443，约六百行）：初始化列表接住 factory/name/session_options/logger/device_id 后，先把 OrtEp 接口函数表一次性装填（ep.cc:2818-2830：GetName/GetKernelRegistry/GetCapability/Compile/... ，`ort_version_supported` 取**协商版本**而非编译期版本），随后展开全部 provider options 解析、设备上下文创建、CUDA graph 门控与引擎构建参数装配；构造收尾处把配置全量打进日志（ep.cc:3430-3445，逐项 nv_* 键值）。

**分区核心 `GetSupportedList`**（ep.cc:935 起，声明于 src/tensorrt_rtx_execution_provider.h:746）：输入是节点集合，流程为——对每个候选子图组，先判定已支持节点保持原状（ep.cc:963），再经 `GetSubgraph` 构造子图视图（ep.cc:988），用 `OrtGraphToProto`（src/utils/ort_graph_to_proto.h:172）把 OrtGraph 序列化成 ONNX ModelProto（ep.cc:1013-1018，失败即跳过该子图并记日志），交给 TRT parser 求支持区间；外层作用域 initializer 拉取失败会点名报错（ep.cc:1075）；控制流节点递归下钻（ep.cc:1297 对 subgraph 递归 `GetSupportedList`）。**环检测**用显式 DFS：`FindCycleHelper`（ep.cc:519-536）维护 visited/stack 两个标记数组，把环上节点回填进 cycles。迭代保险丝 `max_partition_iterations_=1000`（src/tensorrt_rtx_execution_provider.h:631）。

**编译与执行**：`GetCapabilityImpl`（ep.cc:3592）是 ORT 调分区的入口，主图与控制流子图两处分别调 `GetSupportedList`（ep.cc:3943/4049）。`CompileImpl`（ep.cc:4160）对每个分区构建 TRT 引擎并产出 fused node + `OrtNodeComputeInfo`（结构定义 src/tensorrt_rtx_execution_provider.h:891）。执行期三角 CreateState/Compute/ReleaseState 装填于 ep.cc:5491-5493；`ComputeImpl` 内 `setTensorAddress` 绑定普通与 shape 输入（ep.cc:5728/5752）。

**引擎生命周期配套**：runtime cache 挂接 `ResolveRuntimeCacheFile`（ep.cc:160）与恢复/覆写逻辑（ep.cc:192-257，反序列化失败仅告警并 reset，不致命）；`IExecutionContextDeleter`（ep.cc:293，定义见 src/tensorrt_rtx_execution_provider.h:251）在上下文析构时把 `runtime_cache_->serialize()` 写回文件（ep.cc:385-410）；weight streaming 预算经 `ResolveWeightStreamingBudget`（ep.cc:461）+`ApplyWeightStreamingBudget`（ep.cc:484，`setWeightStreamingBudgetV2` ep.cc:495，失败报文含 resolved/streamable 双字节数）；profile 形状应用 `ApplyProfileShapesFromProviderOptions`（ep.cc:629）。头文件还定义并发声明 `IsConcurrentRunSupportedImpl`（ep.cc:4312）与运行钩子 OnRunStart/OnRunEnd（ep.cc:4620/4673）。

## 外部连接

上游：工厂 `CreateEpImpl`（factory.cc:1613）唯一构造点；ORT 在 session 编译期回调 GetCapability/Compile。向下：`OrtGraphToProto` 是分区的前提（994 行 header-only，图谱人工补扫件）；引擎构建产物交给 EPContext 序列化（04 篇）；执行期显存来自分配器体系（05 篇）；辅助流与 `CreateSyncStreamForDeviceImpl`（ep.cc:4269）接 ORT stream 框架。旁路：profiler（src/tensorrt_rtx_profiler.h）、CUDA graph 管理（src/cuda_graph.h:47 CUDAGraphManager，按 annotation id 存取，src/cuda_graph.h:39-41）。

## 数据流

会话编译一次：OrtGraph → GetCapabilityImpl → GetSupportedList（proto 化 → TRT parser → 支持区间 → 子图递归 → 环检测）→ SubGraphCollection → CompileImpl（五 pass 预处理 → 引擎构建 → runtime cache 查用 → EPContext 节点）→ OrtNodeComputeInfo。执行多次：ORT 调 CreateState → ComputeImpl（setTensorAddress → enqueueV3 → 可选 sync_stream_after_enqueue_，ep.cc:3337-3342 注释解释为何多流并发时无需同步）→ ReleaseState。上下文析构：cache serialize 写回。

## 设计决策

①**分区器住进构造函数**：分区结果（引擎、profile、context）本来就要做成员，与其两段初始化不如构造一次成型——代价是构造函数极重，测试里 EP 创建即触发全部分区工作。②**proto 化再问 TRT**：TRT parser 只吃 ModelProto，所以每层递归都要付一次序列化成本，换来的是分区判定与最终喂给 TRT 的 proto **逐字节同源**（ep.cc:1834 注释：TRT 编译的就是支持性判定所见的那个 proto）。③runtime cache 失败不致命（ep.cc:231-239）：缓存是优化不是正确性。④环检测手写 DFS 而非通用库——图规模有限，依赖最小化。

## 新人提示

读码路线：ep.cc:2818 接口表 → ep.cc:935 GetSupportedList → ep.cc:3592 GetCapabilityImpl → ep.cc:4160 CompileImpl → ep.cc:5491 执行三角。调试分区问题用 `nv_dump_subgraphs`（src/tensorrt_rtx_provider_options.h:103）与 subgraph 计数器（ep.cc:459 的 `s_subgraph_dump_counter`）。改分区逻辑时先读 ep.cc:1834 附近注释——"判定与编译同源"是不变量，任何在分区后再改 proto 的行为都会破坏它。
