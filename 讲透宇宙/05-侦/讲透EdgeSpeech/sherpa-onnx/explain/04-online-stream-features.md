# 04 · 流与特征——online-stream.cc + features.cc：音频怎么变成 10 ms 一帧、`IsReady` 数的是什么

> 基于 sherpa-onnx commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/online-stream.cc` 421 行、`sherpa-onnx/csrc/features.cc` 459 行）。

## 角色定位

`OnlineStream` 是"一路音频"的总账本：一边把采样喂给 `FeatureExtractor` 攒成 FBANK 帧，一边存这条流的解码结果、编码器状态和游标。两者都是 pimpl：流的真实实现是 `sherpa-onnx/csrc/online-stream.cc:19-243` 的 `OnlineStream::Impl`，按值持有一个 `FeatureExtractor`；特征提取器的实现是 `sherpa-onnx/csrc/features.cc:63-420` 的 `FeatureExtractor::Impl`，内部再持 kaldi-native-fbank 的某种在线后端。第 03 篇里 `IsReady/GetFrames/GetNumProcessedFrames` 调的就是这一层。

## 内部结构

`online-stream.cc`（行号指本文件）：

- `sherpa-onnx/csrc/online-stream.cc:25-61` 特征侧方法：`AcceptWaveform/InputFinished/NumFramesReady/IsLastFrame/GetFrames/GetBufferedFeatures/NumTrailingSamples`，加锁后转发并互换绝对/相对帧号。
- `sherpa-onnx/csrc/online-stream.cc:63-68` `Reset`；其后 70-83 行是 `GetNumProcessedFrames/GetNumFramesSinceStart/GetCurrentSegment` 三个游标访问器。
- `sherpa-onnx/csrc/online-stream.cc:85-166` 结果/状态槽：transducer、keyword（三份）、ctc、paraformer、QNN、NeMo 各一套 Set/Get，**全部无锁**。
- `sherpa-onnx/csrc/online-stream.cc:168-211` 通用 key-value 选项与 kaldi `FasterDecoder` 槽。
- `sherpa-onnx/csrc/online-stream.cc:213-243` 成员：`feat_extractor_` 按值、`mutex_`、`context_graph_` shared_ptr、两个游标、各结果槽与 `states_`；245-419 行是门面：构造 + 42 个单语句转发。

`features.cc`：

- 24-61 行 `FeatureExtractorConfig::Register`（只暴露 5 项）与 `ToString`。
- `sherpa-onnx/csrc/features.cc:65-86` Impl 构造：按 `nemo_buffered_capacity > 0 → is_mfcc → is_whisper → is_t_one → fbank` 挑一种后端。
- `sherpa-onnx/csrc/features.cc:88-146` `AcceptWaveform`（含 ×32768 还原 int16 幅度）与 `AcceptWaveformImpl`（重采样）。
- `sherpa-onnx/csrc/features.cc:148-216` `InputFinished/NumFramesReady/IsLastFrame/NumTrailingSamples`：五路 if-else 分发。
- `sherpa-onnx/csrc/features.cc:218-274` `GetFrames`（取帧、丢旧帧）与 `FeatureDim`。
- `sherpa-onnx/csrc/features.cc:335-405` 四个 `Init*`：把配置逐项搬进 knf 选项后建后端（三个私有分发器在 277-333 行）。
- `sherpa-onnx/csrc/features.cc:407-420` 成员：五个后端 unique_ptr（至多一个非空）、`resampler_`、`last_frame_index_`。

## 外部连接

online-stream.cc include `features.h`、`text-utils.h`、`transducer-keyword-decoder.h`；features.cc include kaldi-native-fbank 两个头、`resample.h`、`macros.h`。`online-stream.h` 被 24 个文件 include（csrc 下 21：门面、各解码器、keyword-spotter、websocket 服务、RKNN/QNN 实现、3 个 CLI 工具与 1 个测试；另 jni 1、`python/csrc` 2），`features.h` 在 csrc 下被 7 个（全仓 9）。默认参数：帧移 10 ms、帧长 25 ms（`sherpa-onnx/csrc/features.h:57-58`），采样率 16 kHz、80 维 Mel、`snip_edges=false`、`normalize_samples=true`。

## 数据流

1. `AcceptWaveform(rate, samples)`：输入采样率 ≠ 配置采样率时，首次按 `0.99×0.5×min(两率)` 截止频率、滤波宽 6 建 `LinearResample`（`sherpa-onnx/csrc/features.cc:121-143`），之后先重采样再喂后端；中途改采样率直接退出进程。
2. 后端按 10 ms 帧移攒帧；`NumFramesReady` 就是后端报告的帧数（无锁，177-192 行）。
3. 流层 `NumFramesReady()` 返回 `后端帧数 − start_frame_index_`（`sherpa-onnx/csrc/online-stream.cc:35-38`），`GetFrames` 再把 `start_frame_index_` 加回去——这是第 03 篇 `IsReady` 比较的右边。
4. `GetFrames(frame_index, n)`：越界即退出（`sherpa-onnx/csrc/features.cc:225-255`）；非 NeMo 路径先 `Pop` 掉已消费帧释放内存，再逐帧拷成行主序一维向量并推进 `last_frame_index_`。
5. 第 03 篇每解一次窗 `num_processed_frames_ += chunk_shift`；端点后 `Reset` 把它累加进 `start_frame_index_` 再清零（`sherpa-onnx/csrc/online-stream.cc:63-68`），特征器不动，帧号坐标系不变。

## 设计决策

1. **锁只管特征侧**：结果/状态槽无锁；`GetNumProcessedFrames/GetCurrentSegment` 返回引用时锁已释放（`sherpa-onnx/csrc/online-stream.cc:70-73`）。前提是同一条流的解码在单线程里做：多线程喂音频 + 单线程解码安全，反之不安全。
2. **绝对/相对帧号双坐标**：`Reset` 不清特征缓存，只推基线。代价：`GetNumFramesSinceStart` 的起点语义依赖 `Reset` 被正确调用。
3. **报错即退出**：越界取帧、回退取帧、改采样率都是 `LOGE + _Exit(-1)`，没有异常路径。
4. **消费即丢弃**：`GetFrames` 之后旧帧不保留，内存与 `chunk_size` 同阶；代价是调用方帧号必须单调不减。

## 新人提示

- 一帧 = 10 ms；`IsReady` 要求"已处理 + T 帧"都就绪，稳态下每 `decode_chunk_len` 帧解一次；首帧还要多等半窗采样。
- `normalize_samples` 默认 true（`sherpa-onnx/csrc/features.h:54`），采样须在 [-1, 1]；int16 比例的模型要在模型配置里关掉它。
- 重采样在 C++ 里逐流做（`resample.cc`），有额外 CPU 开销；尽量让前端直接给 16 kHz。

## 附：勘误与未核实项

1. 图谱 `FeatureExtractor::Impl` 摘要写"按配置四路构造"却列了五个分支：源码是五路（66-85 行）。
2. 图谱 features.cc 的 imports 边只有 3 条（漏 kaldi-native-fbank 两个头）；门面只建了一个函数节点 `OnlineStream::OnlineStream` [245,249]（覆盖 `sherpa-onnx/csrc/online-stream.cc:245-247` 构造与 `:249` `= default` 析构），42 个转发没有节点。
3. 笔记称"互斥锁只保护特征提取与帧游标相关方法"（NOTES-DIGEST.md:133）正确；但 `FeatureExtractor::Impl::NumFramesReady` 自身无锁，流层锁不覆盖生产者线程。
4. 未核实项：`snip_edges=false` 下 kaldi-native-fbank 的加窗/补边逻辑属外部库，未核实。
