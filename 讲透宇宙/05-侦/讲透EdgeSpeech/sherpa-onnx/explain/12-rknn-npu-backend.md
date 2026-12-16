# 12 · RKNN NPU 后端的流式识别——`provider == "rknn"` 时整条链换成 Rockchip NPU 三段式推理，编译宏关着就直接退进程

> 基于 commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 online-recognizer-transducer-rknn-impl.h 271 行、online-zipformer-transducer-model-rknn.cc 512 行）。

## 角色定位

`OnlineRecognizerImpl` 在 `provider == "rknn"` 时的实现：识别器壳（.h，全部内联）+ 模型体（.cc，再套一层 pimpl）。只服务 Rockchip 带 NPU 的 SoC；飞腾纯 CPU 选型用不到，但分发行为要记清（`sherpa-onnx/csrc/online-recognizer-impl.cc:63-81`）：宏 `SHERPA_ONNX_ENABLE_RKNN` 为假时打 `Please rebuild sherpa-onnx with -DSHERPA_ONNX_ENABLE_RKNN=ON if you want to use rknn.` 后 `EXIT(-1)`，**不是回退 CPU**；CMake 选项默认 OFF（`CMakeLists.txt:85`）。

## 内部结构

- `Convert`（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:27-71`）：解码结果 → `OnlineRecognizerResult`（byte-fallback、时间戳换算）。
- `OnlineRecognizerTransducerRknnImpl`（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:73-267`）：config 版与 Manager 模板版两套构造同逻辑：建模型 → 建 `SymbolTable` → 记 `<unk>` id → 按 `decoding_method` 选贪心或 modified_beam_search 解码器，其它值 `EXIT(-1)`；其后是 CreateStream/IsReady/DecodeStreams/GetResult/IsEndpoint/Reset 与私有 DecodeStream。
- `OnlineZipformerTransducerModelRknn::Impl`（`sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:31-446`）：析构 `rknn_destroy` 三 ctx；构造 `ReadFile` 三模型后各 `Init*`；`RunEncoder/RunDecoder/RunJoiner`；三个 `Init*` + `PostInit`（`sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:300-414`）。

## 外部连接

.cc 只依赖 rknn 工具层 `InitContext`（`rknn_init`，`sherpa-onnx/csrc/rknn/utils.cc:84-97`）、`rknn_query` 取属性与 custom string、`Parse`、上下文队列；错误检查宏 `SHERPA_ONNX_RKNN_CHECK`（`sherpa-onnx/csrc/rknn/macros.h:10-17`）。

## 数据流

1. 构造：三模型各 `rknn_init` → `rknn_query` 取属性 → encoder 读 custom string 解析 `T`（chunk size）与 `decode_chunk_len`（chunk shift）→ `PostInit` 把每个 ctx `rknn_dup_context` 10 份入队并设核掩码（`sherpa-onnx/csrc/rknn/context-blocking-queue-rknn.cc:18-27`）。
2. `CreateStream`：`OnlineStreamRknn` + 空解码结果 + 初始状态。
3. `IsReady`：`已处理帧 + ChunkSize() < 就绪帧`。
4. `DecodeStream`：取 `chunk_size` 帧，已处理帧数 `+= chunk_shift`，`RunEncoder` 回写新状态，再 `decoder_->Decode`（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:239-258`）。
5. `RunEncoder`：组 `rknn_input`（特征 float32 + 各状态）→ 队列 `Take` ctx → `rknn_inputs_set`/`rknn_run`/`rknn_outputs_get`（`sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:180-189`，输出预分配）→ 4 维状态 NCHW→NHWC → `Put`。
6. 贪心解码器每帧 `RunJoiner`（同样三连调用，`sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:273-280`）取 argmax，非 blank 非 unk 才发 token 并重跑 `RunDecoder`，否则复用上帧输出。
7. `GetResult`：去前导 blank → `Convert` → 逆文本正态化 → 同音替换。

## 设计决策

1. **三模型三 ctx + 上下文池**：ctx 复制 10 份入阻塞队列供多线程；但 `DecodeStreams` 是顺序 for（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:165-169`），单路无并发收益。
2. **元数据藏在 custom string**：`T/decode_chunk_len/context_size` 来自模型文件而非配置（`sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:336-346`），键缺失不校验。
3. **Reset 不清编码器状态**：只重置解码结果并保留末尾 `context_size` 个 token，重置状态那行被注释掉（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:219-231`）。
4. **常量硬编码**：`frame_shift_ms=10`、`subsampling_factor=4`、blank id = 0（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:175-177`）。

## 新人提示

- 热词不支持：打 `Hotwords for RKNN is not supported now.` 后退回无参 `CreateStream`（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:152-156`）。
- `num_threads` 在此是**核掩码**：1 自动、0/-1/-2 单核、-3/-4 双核/三核，其它值只告警（`sherpa-onnx/csrc/rknn/utils.cc:167-194`）。
- 宏开着但 encoder 与 `zipformer2_ctc` 都为空：打 `Fallback to CPU` 并真落到 CPU 分支（`sherpa-onnx/csrc/online-recognizer-impl.cc:65-69`）；宏关着则退进程。
- `RunEncoder` 复用传入 states 当输出缓冲，调用方须 `std::move` 传入。
- 仅支持 zipformer v1（`sherpa-onnx/csrc/online-recognizer-impl.cc:153`）。

## 附：勘误与未核实项

1. 图谱称本模型"覆盖 zipformer v1/v2"：源码注释明说只支持 v1（`sherpa-onnx/csrc/online-recognizer-impl.cc:153`）。
2. 图谱称 `ContextBlockingQueueRknn::Impl::Put` "做容量上限保护"：源码 `Put` 只检查 `stopped_`（`sherpa-onnx/csrc/rknn/context-blocking-queue-rknn.cc:42-52`）。
3. 图谱 `RunEncoder` 摘要"切片拷回"：实为 `is_prealloc=1` 预分配 + NCHW→NHWC（`sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.cc:191-207`）。
4. 未核实：无。
