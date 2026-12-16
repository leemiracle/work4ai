# 06 · VAD 分段——voice-activity-detector.cc + vad-model.cc：滑窗打分、按静音截段，与识别器仅应用层握手

> 基于 sherpa-onnx commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/voice-activity-detector.cc` 303 行、`sherpa-onnx/csrc/vad-model.cc` 98 行）。

## 角色定位

`VoiceActivityDetector` 把连续音频切成带绝对起点的 `SpeechSegment{start, samples}`，不做识别，与 `OnlineRecognizer` **没有任何 C++ 调用关系**——交接在应用层：`Front()` 取段 → `CreateStream` → 灌段 → 循环 `DecodeStream` → `GetResult` → `Pop`（`sherpa-onnx/csrc/sherpa-onnx-vad-with-online-asr.cc:170-187`）。门面是 pimpl；后端由 `VadModel::Create` 按模型路径挑 silero 或 ten-vad。它是第 05 篇端点规则的替代。

## 内部结构

`voice-activity-detector.cc`（裸行号指本文件）：

- 28-243 `Impl`：两构造（30-44）；`Compute`（46-48）；`AcceptWaveform`（`sherpa-onnx/csrc/voice-activity-detector.cc:50-141`，分段状态机）；`Empty/Pop/Clear/Front`（143-160）；`Reset`（162-173）；`Flush`（175-205）；`IsSpeechDetected/CurrentSpeechSegment/GetConfig`（207-211）；`Init`（214-225）；成员 228-242。
- 245-289 门面转发；291-301 模板实例化。

`vad-model.cc`：

- `sherpa-onnx/csrc/vad-model.cc:28-56` 文件版 `Create`：`provider=="rknn"` 且编译了 RKNN → `SileroVadModelRknn`；否则 silero → ten-vad；全空返回 nullptr。
- 58-87 `Manager*` 模板版同逻辑；89-97 显式实例化。
- `VadModel` 接口（vad-model.h 13-45 行）9 个纯虚函数。

所有权：`model_` unique_ptr；`config_`/`buffer_` 按值；`segments_` 存值队列。

## 外部连接

include：`circular-buffer.h`/`macros.h`/`vad-model.h`；`silero-vad-model.h`/`ten-vad-model.h`（RKNN 头在 `#if` 内）。门面头 `voice-activity-detector.h` 被全仓 13 个文件 include（csrc 下 9：8 个 `sherpa-onnx-vad-*.cc` 与本文件；另 c-api.cc、jni 1、`python/csrc` 2）。

常量来自具体模型：silero `WindowSize = window_size + window_overlap_`，v4 为 512（= `WindowShift`），v5 为 576（`sherpa-onnx/csrc/silero-vad-model.cc:175-179`）；秒→采样在模型构造里乘采样率（48-51 行）；默认值在 `sherpa-onnx/csrc/silero-vad-model-config.h:20-32`：threshold 0.5、min_silence 0.5 s、min_speech 0.25 s、max_speech 20 s。VAD 会话同样走 `GetSessionOptions(config)`（`sherpa-onnx/csrc/silero-vad-model.cc:35`）；`num_threads` 默认 1（vad-model-config.h 19-20 行）。

## 数据流

1. 应用每 512 采样调一次 `AcceptWaveform`，流结束调 `Flush`（`sherpa-onnx/csrc/sherpa-onnx-vad-with-online-asr.cc:154-160`）。`last_` 不足一窗直接返回；够则切 `k = (len − window_size)/window_shift + 1` 窗，每窗先推 `window_shift` 个采样进环形缓冲再 `IsSpeech`（67-92 行）。
2. 每次调用前重设参数：缓冲超 `max_utterance_length_` → `SetMinSilenceDuration(0.1)`+`SetThreshold(0.9)`（51-53 行）；否则恢复配置值（55-60 行）。
3. silero `IsSpeech`（`sherpa-onnx/csrc/silero-vad-model.cc:97-173`）：prob > threshold 持续 ≥ `min_speech_samples_` 才返回 true；之后 prob < threshold 持续 ≥ `min_silence_samples_` 才返回 false；迟滞阈值 `max(threshold−0.15, 0.01)`（137-142 行）。
4. 检测器：首个语音窗把起点回退 `2×WindowSize + MinSpeechDurationSamples`（94-101）；每窗刷新 `cur_segment_`（102-105）；转为非语音时按 `Tail − MinSilenceDurationSamples` 截段入队并 `Pop`（112-127）；无声时丢弃 `Tail − 2×WindowSize − MinSpeech` 前的采样（129-137）。
5. `Flush` 把 `last_` 残余并入、进行中的段强制入队（175-205）。交接：每段新流，补 1.28 s 零后 `InputFinished`，`while(IsReady) DecodeStream`，再 `GetResult`/`Pop`，不走 `IsEndpoint/Reset`（`sherpa-onnx/csrc/sherpa-onnx-vad-with-online-asr.cc:175-187`）。

## 设计决策

1. **模型只判窗，分段在检测器**（接口 `sherpa-onnx/csrc/vad-model.h:33-44`）。好处：三后端共用一套分段逻辑；代价：起点回退量 `2×WindowSize` 写死，与模型上下文无关。
2. **超长段靠每次调用重设阈值收紧**（51-53 行）：代价是 `Front()` 不告知段是否被强制截断。
3. **环形缓冲按绝对索引**。`Head/Tail` 64 位线性、`Segment.start` 即绝对采样位置（`sherpa-onnx/csrc/circular-buffer.h:61-65`）；容量 60 s 但溢出实际倍增不退出（`sherpa-onnx/csrc/circular-buffer.cc:106-142`）。代价：长语音内存上界 = `max_speech_duration` + 缓冲。
4. **与识别器零耦合**。代价：串行化由应用负责，首字延迟 = `min_silence_duration` 0.5 s + 整段解码；要低延迟用第 05 篇端点，或 `IsSpeechDetected` 触发 + 每 0.2 s 整段重识别的伪流式（`sherpa-onnx/csrc/sherpa-onnx-vad-microphone-simulated-streaming-asr.cc:244-248`）。

## 新人提示

- 配置写秒，模型内部乘采样率变采样数（`sherpa-onnx/csrc/silero-vad-model.cc:185-187`）；`sample_rate` 必须 16000，构造即查（42-46 行）；`AcceptWaveform` 的 n 任意但建议 = window_size（70-71 行）。
- `Compute` 不是只读：跑网络并推进 LSTM 状态（`sherpa-onnx/csrc/silero-vad-model.cc:516-518`，写回 404-410 行），却不推进 `current_sample_`，与 `IsSpeech` 混用会让时长计时失真。
- `IsSpeechDetected()` 等价于 `start_ != -1`（207 行），比段入队早至少 `min_silence_duration`。

## 附：勘误与未核实项

1. 图谱 `Init` 摘要称"把阈值/最短静音时长下发给模型后端"：源码只算 `max_utterance_length_`（`sherpa-onnx/csrc/voice-activity-detector.cc:214-225`），下发在 `AcceptWaveform`（52-60 行）。
2. 图谱 `VadModel::Create` lineRange [28,92]（把文件版 28-56、模板版 58-87 与 Android 显式实例化 89-92 并成一个节点）；本文件缺 `Compute/Front/IsSpeechDetected` 等节点与门面节点，无 calls 边（`vad-model.cc` 的 calls 边只有 2 条：`VadModel::Create` → `SileroVadModel`/`TenVadModel` 两个类节点）。
3. `circular-buffer.h` 14-15、28 行注释说满则退出：实现是倍增扩容不丢数据（`sherpa-onnx/csrc/circular-buffer.cc:106-142`）。
4. 笔记（NOTES-DIGEST.md:84）与源码一致。
5. 未核实：ten-vad 状态机与 RKNN 实现未读。
