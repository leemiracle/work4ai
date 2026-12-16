# 03 · 流式 transducer 实现——online-recognizer-transducer-impl.h：chunk 调度、批量前向、端点判定与分段全在这一个头文件

> 基于 sherpa-onnx commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/online-recognizer-transducer-impl.h` 559 行）。

## 角色定位

这是 zipformer 流式模型的"主力后端"：第 02 篇的工厂发现 decoder 只有 1 个输出时就 `new` 它（`sherpa-onnx/csrc/online-recognizer-impl.cc:28` include 本头）。每个流的"取一窗特征 → 编码器批量前向 → 解码 → 状态写回 → 端点判定 → 分段重置"全部在这里（类声明在 98 行）。每次解码吃多长音频、延迟由什么构成，答案就在 `ChunkSize/ChunkShift` 与 `IsReady` 的关系里。

## 内部结构

按源码顺序（未带路径的行号均指本头文件）：

- `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:38-96` 自由函数 `Convert`：解码器结果 → `OnlineRecognizerResult`（查符号表、byte-BPE 还原、去 CJK 空格、换算时间戳）。
- `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:100-208` 两个构造（config 版 / `Manager*` 模板版）：建模型与符号表，按 `decoding_method` 选 greedy 或 modified_beam_search 解码器（后者才建 LM 与热词编码器）。
- `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:210-309` `CreateStream` 两版（后者带热词图）与 `WarmpUpRecognizer`（warmup 限 1–100）。
- `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:311-382` `DecodeStreams`：批量前向 + 解码 + 回写。
- `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:384-417` `GetResult`（去前导 blank、ITN、同音替换）与 `IsEndpoint`。
- `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:419-467` `Reset`：分段计数与上下文裁剪。
- `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:470-554` 私有区：`InitHotwords` 三版、`InitOnlineStream`，以及全部数据成员（544-554 行）。

所有权：`model_`/`lm_`/`decoder_`/`bpe_encoder_` 是 unique_ptr，解码器只拿 `model_.get()` 裸指针；`hotwords_graph_` 是 shared_ptr。

## 外部连接

include `online-transducer-model.h`（`ChunkSize/ChunkShift` 纯虚声明在 `sherpa-onnx/csrc/online-transducer-model.h:114-129`）、两个解码器头、`online-lm.h`、`symbol-table.h`、`utils.h`（`EncodeHotwords`）、ssentencepiece。被 `online-recognizer-impl.cc` 与单元测试 include；NeMo 实现复用 `Convert`。运行期调用 `OnlineStream` 的取帧/状态读写（第 04 篇）、`StackStates/RunEncoder/UnStackStates`、`Endpoint::IsEndpoint`（第 05 篇）。

## 数据流

1. `IsReady`（272-275 行）：`已处理帧 + ChunkSize() < NumFramesReady()`，**严格小于**，即要多攒一帧才触发。`ChunkSize()` 是 zipformer2 元数据 `T`，`ChunkShift()` 是 `decode_chunk_len`（`sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:124-125`）；两者之差即右上下文。
2. `DecodeStreams` 逐流取 `chunk_size` 帧（起点 = 已处理帧数）、可选 whisper 归一化、**先把 `GetNumProcessedFrames() += chunk_shift`**（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:338`，注释自己也在问该不该加），再把解码结果与编码器状态从流里 move 出来。
3. n 个流拼成 `[n, chunk_size, feature_dim]` 一个张量加 `[n]` 已处理帧数张量，`StackStates → RunEncoder` **一次**前向。
4. 解码器逐编码器输出帧跑 joiner，有流吐字才再跑一次 decoder；任一流带上下文图时把 `ss` 传入做热词偏置（369-373 行）。
5. `UnStackStates` 后逐流 `SetResult/SetStates` 回写。
6. `IsEndpoint`（402-417 行）：`enable_endpoint` 关则恒 false；否则以已处理帧数、`尾随 blank 数 × 4`、`0.01 s` 交给 `endpoint_`。×4 是因为 blank 计数发生在子采样后的编码器帧上，1 个 blank = 40 ms。
7. `Reset`：上次结果非空且长于 `context_size` → `segment+1`，各假设末尾 `context_size` 个 token 留作下一段 decoder 上下文（编码器状态保留）；否则按 `reset_encoder` 决定是否重置编码器；上下文图回根；最后 `s->Reset()` 只重置计数、不丢采样。

## 设计决策

1. **一次前向处理整批**：所有流共享同一 `chunk_size` 与 `ss[0]` 的特征维数，拼成一个张量送 ORT。代价：不能混用不同模型/特征维度的流（代码无检查），批内流必须同步推进。
2. **本文件不并行**：全文无任何线程设置。线程数只在 `session.cc` 生效（第 01 篇），由模型构造时 `GetSessionOptions(config)` 传入（`sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:41-43`），即 ORT 算子内并行，不是流级并行。
3. **时间戳常量硬编码**：`GetResult` 写死 `frame_shift_ms=10`、`subsampling_factor=4`，换非 icefall 导出的模型会错。
4. **热词与 greedy 不兼容**：greedy 从不建 `bpe_encoder_`，带热词的 `CreateStream` 遇 BPE 建模单元会告警并退回无热词流（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:223-233`），避免空指针。

## 新人提示

- 单次解码跨度 = `decode_chunk_len` 帧，送入编码器的却是 `T` 帧；`debug=1` 时模型打印全部元数据（`sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:155-159`）。
- `num_trailing_blanks` 是端点规则 2/3 的输入，解码器每吐一个非 blank 就清零（`sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc:140-142`）。
- `GetNumProcessedFrames()` 返回引用（`sherpa-onnx/csrc/online-stream.h:85`），所以 `+= chunk_shift` 直接改流内计数。

## 附：勘误与未核实项

1. 图谱文件摘要称本文件支持"CTC 假设词级时间戳（optional CTC head）"：全文 grep 无 ctc，该能力不在此文件。
2. 图谱只有文件节点与类节点：`Convert` 与全部成员函数无节点；imports 边 14 条（漏 ssentencepiece），无 calls 边。
3. 笔记称 "DecodeStream 对 beam search 维护 hyps 状态跨 chunk"（NOTES-DIGEST.md:160）：本文件只有 `DecodeStreams`。
4. 未核实项：典型 `T`/`decode_chunk_len` 的具体数值未在仓内核实（以模型元数据为准）。
