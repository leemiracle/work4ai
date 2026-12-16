# 04 EPContext 序列化与引擎 I/O：产物、refit 表与路径安全

## 角色定位

EP 把每个分区编译成 TRT 引擎后，需要把**引擎字节**安放进 ONNX 世界——EPContext 节点就是载体（ONNX 社区的 EP 上下文标准形态：一个 `EP_CACHE_CONTEXT` 属性携带引擎或指向引擎的路径）。这一层负责三件事：引擎的**序列化容器**（含 weight-stripped 变体）、**落盘/读盘 I/O**（映射读、流式写）、以及贯穿两者的**路径安全校验**。核心是 `src/onnx_ctx_model_helper.cc`（1166 行）的 `EPContextNodeHelper`，加上 `src/weightless_refit.cc`（367 行）与 `src/file_stream_writer.cc`。

## 内部结构（带行号）

**EPContextNodeHelper**（onnx_ctx_model_helper.cc:250 起）生命周期四段：①`InitializeEngineOutput`（:250）决定引擎写哪——有回调则流式写（`StreamsEngineOutput` :308），embed 模式或缓存目录可用时写 `engine_cache_path_`（:264 经 `GetCachePath` 组装），目录不可写则退到系统临时目录（:276-295，`FileStreamWriter` 包装 temp 路径）；②引擎构建期间 `SetSerializedEngine`（:318）收内存序列化结果；③`FinalizeEngineOutput`（:323）收尾并取文件大小（:342）；④`GetEngineSize`/header 提取（:350/:362，`kTensorRTEngineHeaderSize=64` 来自 src/tensorrt_rtx_execution_provider.h:71）。节点构造 `CreateEPContextNode`（:390）：`EP_CACHE_CONTEXT` 属性按 embed_mode 二选一——内嵌引擎字节（:596，字符串通道）或外置文件路径（:632，注释 :624 说明属性以文本存于节点）；域属性 `ep_context_op_domain`（:648）。

**字节编解码**：`BinaryToHexString`（onnx_ctx_model_helper.cc:128）与 `HexStringToBinary`（:146）——工厂层 ValidateCompiledModelCompatibilityInfoImpl 拿到的 64 字节引擎头 hex 就是这套编码。**映射读**：`DeserializeMappedEngine` 双平台分支——Windows `CreateFileW`+句柄（:57），POSIX `::open`（:97）。

**weight-stripped 引擎**（权重与引擎分离、加载时 refit 回填）：识别靠 `.stripped` 扩展名（`IsWeightStrippedEngineCache` onnx_ctx_model_helper.cc:225）；refit 表经 EPContext 节点属性 `ep_refit_table` 持久化（src/weightless_refit.h:27-31 注释：属性存在即意味着加载时按表 refit）；记录结构 `WeightlessRefitRecord`（weightless_refit.h:38），refit 缓冲字节量的溢出安全计算在 :53；blob 格式是自描述头+魔数 `kRefitTableMagic=0x31544652`（"RFT1"，小端，weightless_refit.cc:52），解码 Reader 类（weightless_refit.cc:111）；编码入口在 weightless_refit.h:83（超限返回空串）。 TRUE-DEDUP 语义见 examples/cxx/40_ep-context/sample_weightless_buffer.cpp 注释：`SetOutputModelGetInitializerLocationFunc` 回原 offset，非外部初始化器回退 sidecar 或内联。

**路径安全**（`src/utils/path_validation.h`）：三个谓词 IsAbsolutePath（:34）/IsRelativePathToParentPath（:45，`lexically_normal` 后逐段查 `..`，"file..name.txt" 不误伤）/HasRootComponent（:79，专堵 Windows `D:foo`、`\foo` 这类非绝对但经 `operator/=` 会丢基目录的形态）；聚合一次解析的 `PathClassification`+`ClassifyPath`（:89/:102）；消毒器 `SanitizeCacheFilename`（:135——绝对/含穿越就剥到裸文件名，剥完仍不安全返回 nullopt，如裸 `..`）。消费点：`ClassifyPath(cache_path)` 在 onnx_ctx_model_helper.cc:866 校验缓存路径。**已知限制**（path_validation.h:22-25 注释钉版）：只做词法检查，**symlink 不解析**——因为校验时路径可能尚不存在。

## 外部连接

上游：CompileImpl（ep.cc:4160）产出引擎后走本层；引擎头 hex 又被工厂 ValidateCompiledModelCompatibilityInfoImpl（factory.cc:1997）消费形成闭环。下游：加载路径 `GetPathOrParentPathOfCtxModel`（onnx_ctx_model_helper.cc:206）决定相对路径基准（尾分隔符=目录语义）；context model 从 buffer 加载时路径回退链（:889-895）。写盘经 `src/file_stream_writer.h:17` 的 `FileStreamWriter`（nvinfer1::IStreamWriter 实现）。测试：`tests/test_tensorrt_rtx_path_traversal.cpp` 12 个 TEST 覆盖良性名/父穿越/裸 `..`/绝对路径/嵌套穿越/文件名含点/EngineId 穿越/空名（:68/:76/:85/:93/:107/:115/:124/:133）；流式对拍 `tests/test_tensorrt_rtx_stream_reader.cpp` 与 `tests/test_tensorrt_rtx_weightless_refit.cpp`。

## 数据流

编译侧：TRT serialize → SetSerializedEngine 或 FileStreamWriter 落盘 → FinalizeEngineOutput → CreateEPContextNode（内嵌字节或外置路径+refit 表属性）→ EPContext 模型文件。加载侧：读 EPContext 节点 → 属性解出引擎路径/字节 → 路径校验 → `DeserializeMappedEngine` 映射（或 DirectCudaStreamReader 流读，05 篇）→ `.stripped` 则按 ep_refit_table 逐权重回填。

## 设计决策

①**内嵌 vs 外置双模**（embed_mode）：内嵌单文件好分发，外置省 ONNX 文件体积——交给部署者选。②引擎头 64 字节单独可取（onnx_ctx_model_helper.cc:362-372）：兼容性预判只需头不需要全引擎，`ValidateCompiledModelCompatibilityInfo` 因此廉价。③refit 表用**自描述二进制头+魔数**而非 protobuf：表要嵌进字符串属性，紧凑与版本自检兼得。④`SanitizeCacheFilename` 选择"剥到裸名"而非"拒绝"：模型名里带路径分隔符是常见用户输入错误，剥离后仍可用。⑤symlink 限制被明示而非掩盖——安全边界写进注释。

## 新人提示

调试 EPContext 问题先分清三态：内嵌/外置/stripped（`IsWeightStrippedEngineCache` 的 `.stripped` 约定最容易被忽视）。改路径相关代码必须过 path_traversal 套件全部 12 用例；新加路径拼接时优先 `ClassifyPath` 一次解析而非三个谓词串调。读 refit 表格式从 weightless_refit.cc:41 头注释入手（字段布局与端序约定都在那）。
