# 03 图改写五 pass 管线：qdq_lowering 与它的四个兄弟

## 角色定位

模型进 EP 之后、喂给 TensorRT parser 之前，有一段**确定性图改写**：把 TRT 不友好或不支持的 ONNX 形态，等价变换成 TRT 能吃的形态。这段代码全部在 proto 层面操作（改 `onnx::ModelProto`，不碰 OrtGraph），由 `src/trt_proto_preprocessing.cc` 统一编排——整个文件仅 36 行，是"编排器极小、pass 各自成文件"的教科书布局。改写都是**语义保持**的：要么是纯等价变换，要么是对 TRT 行为差异的兼容补丁。

## 内部结构（带行号）

**编排器**（`src/trt_proto_preprocessing.cc:14` 的 `RunTensorRtProtoPreprocessing`）固定五步，顺序不可乱：

1. **QDQ 降低**（trt_proto_preprocessing.cc:17 → `RunQdqLoweringForTensorRt`，声明 src/qdq_lowering.h:77，实现 src/qdq_lowering.cc:1904）。2291 行、全仓第二大文件。文件头注释（qdq_lowering.cc:8）自述分层：policy 层（Evaluate* 家族）做决策，机械层做 proto 手术。
2. **bool 逻辑输出规范化**（trt_proto_preprocessing.cc:22）。`src/logical_output_compatibility.cc`（262 行）：识别 Chromium 系 WebNN 前端产出的 bool→uint8→Cast(T) 桥（logical_output_compatibility.cc:171 注释），安全时规范化为 int32 桥；判定链 `IsKnownBoolProducer`（:151）/`IsBoolTensor`（:159）。
3. **Clip 边界补全**（trt_proto_preprocessing.cc:26）。`src/clip_bound_compatibility.cc`（480 行）：WebNN 的无界 clamp 默认值进入 TRT 前要补全成有限激活参数。位级判定家族 `ClassifyFloatValue/ClassifyDoubleValue/ClassifyFloat16Bits/ClassifyBFloat16Bits`（clip_bound_compatibility.cc:177/194/211/226）直接拆位解析半精度判 ±inf/有限值；张量字节三视图入口 `TryGetExternalDataView/TryGetRawDataView`（:105/:151）。
4. **膨胀池化降级**（trt_proto_preprocessing.cc:30）。`src/pooling_dilation_compatibility.cc`（607 行）：把可证明等价的带 dilation AveragePool/MaxPool 降级为 ExtractSlice 原语组合，两段式——计划 `TryBuildPoolLoweringPlan`（pooling_dilation_compatibility.cc:334）→ 执行 `DecodeTapCoordinates`（:450）解 tap 坐标、`BuildSliceParameters`（:462）造 Slice、`AddFloatScalarInitializer`（:282，含 FP32→FP16 位转换）注权重；主循环 :500-559。
5. **多 RoPE 缓存偏移**（trt_proto_preprocessing.cc:32）。`src/multi_rotary_cache_concat_offset.cc` 仅 63 行：给 Phi-4 LongRoPE 类模型的多缓存 concat 注 offset 属性，`ApplyMultiRotaryCacheConcatOffset`（multi_rotary_cache_concat_offset.cc:25）递归进子图（:41/:45），入口 :53。

**qdq_lowering 内部**（决策架构）：`TensorDataView`（qdq_lowering.cc:59）统一 external_data/raw_data/typed_fields 三种张量字节来源，`PackTensorFromTypedFields`（:386）与 `TryGetTensorDataView`（:519）是字节读写的地基；决策值对象 `QdqLoweringDecision`（:1540）；基础判定 `EvaluateBaseDequantizeLowering`（:1626）/`EvaluateBaseQuantizeLowering`（:1653）；特异性判定——常量 DQ 折叠 `TryFoldConstantDequantizeLinear`（:1311）、zero-point 提升 `NeedsPromotedZeroPoint`（:1458）与 `HasExplicitNonZeroZeroPoint`（:1448）、对称候选 `IsSymmetricConstantDequantizeCandidate`（:1695）、锚点算子 `IsComputeAnchorOp`（:1596）；形状适配 `MaybeAddAxisReshape`（:1224）与广播解析 `TryResolveBroadcastIndex`（:955）；总判定 `EvaluateDequantizeLowering`（:1840）汇总后由 `RunQdqLoweringForTensorRt`（:1904）落刀。

## 外部连接

上游：EP 编译链在序列化 proto 后调用（src/qdq_lowering.h:29 注释钉版：两个调用点都必须先跑 QDQ 降低）；下游：改写后的 ModelProto 直接进 TRT parser 分区判定（02 篇，ep.cc:1834"判定与编译同源"）。选项入口：`nv_multi_rotary_cache_concat_offset`（src/tensorrt_rtx_provider_options.h:275）控制 pass⑤ 的偏移量。测试对拍：`tests/test_tensorrt_rtx_proto_preprocessing.cpp`（含 `CompileModelWithTrtRtx` :395 辅助）与 `tests/test_tensorrt_rtx_utils.h`。

## 数据流

onnx::ModelProto 进 → 五 pass 依序原地改写（每 pass 只见上一步的产物）→ 返回 `LoweredQdqInfo`（src/qdq_lowering.h:62，记录被降低的 Q/DQ 信息供上层决策）→ 改写后的 proto 交给 TRT。QDQ 降低内部是"扫描-决策-手术"三段：遍历 QuantizeLinear/DequantizeLinear 节点 → Evaluate* 产 QdqLoweringDecision → 机械层执行折叠/提升/重写。

## 设计决策

①**顺序即语义**：logical-output 清理刻意排在 QDQ 之后（trt_proto_preprocessing.cc:19-21 注释：保证交给 TRT 的最终 proto 不含冗余 bool 桥）；Clip 规范化排在 TRT 解析 Clip 边界之前（:24-25 注释）。②**每个 pass 头文件独立**（clip/pooling/logical/multi_rotary 各自成对 .h/.cc），编排器零逻辑——加第六个 pass 只改一行编排。③qdq 的 policy/mechanic 分层让"要不要降"与"怎么降"解耦，测试可以单测决策函数。④池化降级先 TryBuild 计划再执行（pooling_dilation_compatibility.cc:500 失败即放弃），不可证明等价就保守不动。⑤multi_rotary 只有 63 行——pass 大小由问题决定，不为对称性凑数。

## 新人提示

读码从 trt_proto_preprocessing.cc 全文开始（36 行，两分钟），再进 qdq_lowering.cc:1904 总入口反推。测试是最好的语义文档：tests/test_tensorrt_rtx_proto_preprocessing.cpp 里每个用例名对应一类改写（clamp_min_only/pool dilation 等，:1027-1052）。改动注意：这些 pass 在**每个分区**上都会跑，性能敏感；决策函数新增分支时务必同步 EvaluateBase* 家族，否则总判定与基础判定会漂移。
