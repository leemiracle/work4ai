# sherpa-onnx ONBOARDING（新工程师入门指南）

> 基于 commit 17d5f144（k2-fsa/sherpa-onnx，版本号 2.0.3，见 `CMakeLists.txt:38`），2026-11-29 生成。
> 行号锚均从该 commit 的源码现查（`grep -n` / Read 逐条核实），格式「相对仓根路径：行号」或「路径：起-止」。
> 读者背景：飞腾 ARM CPU（无 GPU）端侧语音选型，sherpa-onnx 作为本地推理层；本文聚焦在线识别链、VAD 分段、线程/Provider 配置、C API/Python 调用方式与 NPU 后端差异。

## 1. 一句话定位

sherpa-onnx 是一个**纯 C++17、只依赖 ONNX Runtime 的语音工具箱**（C++ 标准钉在 `CMakeLists.txt:396-397`）：把 ASR/VAD/TTS/说话人/关键词/标点/音频打标等能力统一成「ONNX 文件 + 配置结构体 + 工厂 + pimpl 门面」一种写法，再用一层薄绑定（C API、Python、JNI、Rust…）暴露给各语言。核心源码在 `sherpa-onnx/csrc/`（644 个 .h/.cc，csrc 顶层口径；含子目录 739），其余目录几乎都是构建脚本与绑定。

模型族数量**按源码数**（不照抄 README）：

- 在线模型：`OnlineModelConfig` 只有 6 个子配置——transducer / paraformer / wenet_ctc / zipformer2_ctc / nemo_ctc / t_one_ctc（`sherpa-onnx/csrc/online-model-config.h:20-25`）；transducer 内部再按 encoder 元数据 `model_type` 分成 conformer / ebranchformer / lstm / zipformer / zipformer2 五种（`sherpa-onnx/csrc/online-transducer-model.cc:170-180`）。
- 离线模型：`OfflineModelConfig` 有 19 个结构体子配置（transducer … w2v_bert_ctc，`sherpa-onnx/csrc/offline-model-config.h:32-50`）外加 1 个纯字符串 `telespeech_ctc`（`sherpa-onnx/csrc/offline-model-config.h:51`）。
- VAD：CPU 路径 silero-v4/v5 与 ten_vad 两种（`sherpa-onnx/csrc/vad-model.cc:46-52`），RKNN 路径只有 silero（`sherpa-onnx/csrc/vad-model.cc:29-34`）。
- Provider：枚举 9 个值 cpu/xnnpack/cuda/coreml/nnapi/trt/directml/spacemit/openvino（`sherpa-onnx/csrc/provider.h:17-27`，字符串解析 `sherpa-onnx/csrc/provider.cc:15-38`）；NPU 后端 rknn/axera/axcl/ascend/qnn 不走枚举，而是在工厂里按 `provider == "rknn"` 等字符串分支（`sherpa-onnx/csrc/online-recognizer-impl.cc:63-105`）。

## 2. 心智模型：<3–5 个核心概念>

**① 配置结构体 → Validate()/Register() → XxxImpl::Create(config) 工厂 → pimpl 门面 → 流对象。** 这是全仓唯一的组织方式。以在线识别为例：`OnlineRecognizerConfig` 是纯 POD（`sherpa-onnx/csrc/online-recognizer.h:100`），`Register()` 把每个字段挂到命令行 `--key=value`（`sherpa-onnx/csrc/online-recognizer.cc:88`），`Validate()` 做必填校验并最终落到 `model_config.Validate()`（`sherpa-onnx/csrc/online-recognizer.cc:134-195`）；门面构造函数一行 `impl_(OnlineRecognizerImpl::Create(config))`（`sherpa-onnx/csrc/online-recognizer.cc:222-223`），工厂按 provider 字符串和配置字段挑出具体 Impl（`sherpa-onnx/csrc/online-recognizer-impl.cc:61`）。所有 Xxx（TTS `sherpa-onnx/csrc/offline-tts.cc:267`、VAD `sherpa-onnx/csrc/voice-activity-detector.cc:245-247`、说话人 `sherpa-onnx/csrc/speaker-embedding-extractor.cc:78-80`）全是同一模板。

**② 一切模型都是「ONNX 文件 + 一个 Ort::Session」。** 会话选项只在一个地方生成：`GetSessionOptionsImpl(num_threads, provider_str, provider_config, cuda_info)`（`sherpa-onnx/csrc/session.cc:226-233`），IntraOp/InterOp 线程数都设成同一个 `num_threads`（`sherpa-onnx/csrc/session.cc:248-250`）。模型结构参数（块长、上下文、词表大小）**不是配置项**，而是导出时写进 ONNX 元数据、加载时读回（例如 zipformer2 的 `T`/`decode_chunk_len`，`sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:124-125`）。

**③ 流（Stream）= 特征提取器 + 解码状态 + 游标。** `OnlineStream::Impl` 只有三样东西：`feat_extractor_`、互斥锁、两个游标 `num_processed_frames_`（子采样前）与 `start_frame_index_`（`sherpa-onnx/csrc/online-stream.cc:214-219`）；解码器的假设/状态则挂在 `OnlineTransducerDecoderResult` 里由 `SetResult/GetResult` 托管（`sherpa-onnx/csrc/online-stream.cc:85-87`）。

**④ 后端是编译期裁剪，不是运行时插件。** `SHERPA_ONNX_ENABLE_RKNN/AXERA/AXCL/ASCEND_NPU/QNN` 五个 option（`CMakeLists.txt:85-89`）只做 `add_definitions(-D…=1)`（`CMakeLists.txt:404-406`）；没开宏时工厂的 `#else` 分支直接打日志并 `SHERPA_ONNX_EXIT(-1)`（`sherpa-onnx/csrc/online-recognizer-impl.cc:76-80`）。只有 QNN 是例外：运行时 `dlopen` 后端库（`sherpa-onnx/csrc/qnn/qnn-backend.cc:107`）。

```mermaid
flowchart LR
  C[OnlineRecognizerConfig<br/>POD + Register/Validate] -->|Create| F[OnlineRecognizerImpl::Create<br/>按 provider / 配置字段分派]
  F --> T[OnlineRecognizerTransducerImpl<br/>header-only]
  T --> M[OnlineTransducerModel<br/>encoder/decoder/joiner 3 个 Ort::Session]
  T --> D[Greedy / ModifiedBeamSearch 解码器]
  R[OnlineRecognizer 门面<br/>unique_ptr&lt;Impl&gt;] --> T
  S[OnlineStream<br/>FeatureExtractor + 解码状态 + 游标] --> R
```

```mermaid
flowchart LR
  C2[OfflineRecognizerConfig] -->|Create| F2[OfflineRecognizerImpl::Create<br/>provider 先分派, 再按配置字段, 最后读元数据]
  F2 --> M2[各模型族 Impl<br/>transducer/paraformer/sense_voice/whisper/ctc…]
  R2[OfflineRecognizer 门面] --> M2
  S2[OfflineStream<br/>一次性喂整段音频 → fbank → InputFinished] --> R2
  V[VoiceActivityDetector<br/>CircularBuffer + silero/ten_vad] -->|SpeechSegment| S2
```

## 3. 代码地图（16 层 layers）

文件数来自图谱 `onboard-input.json`（6293 节点/12725 边），职责一句话按源码核实。

| 层 | 层名 | 文件数 | 一句话职责 | 代表文件（锚） |
|---|---|---|---|---|
| L01 | 工程配置与构建脚本 | 44 | 版本号、全部 `SHERPA_ONNX_ENABLE_*` 开关、32 个 `build-*.sh` 交叉编译脚本、Python 打包 | `CMakeLists.txt:38`、`CMakeLists.txt:55-90`、`build-android-arm64-v8a.sh:127`、`setup.py:26-30` |
| L02 | csrc 基础设施 | 51 | 日志宏、`_Exit` 宏、文件/文本工具、命令行解析、会话选项、Provider 解析、WAV 读取 | `sherpa-onnx/csrc/log.h:71`、`sherpa-onnx/csrc/macros.h:54`、`sherpa-onnx/csrc/session.cc:226`、`sherpa-onnx/csrc/provider.cc:15`、`sherpa-onnx/csrc/wave-reader.cc:131` |
| L03 | 解码框架与词表 | 40 | 符号表、hotwords 上下文图、假设集、端点规则、LM 配置、LoRA FST 工具 | `sherpa-onnx/csrc/symbol-table.h:26`、`sherpa-onnx/csrc/context-graph.h:49`、`sherpa-onnx/csrc/hypothesis.h:25`、`sherpa-onnx/csrc/endpoint.h:61` |
| L04 | 在线模型族 | 42 | 6 个子配置 + 各模型类（创建 session、读元数据、RunEncoder/Decoder/Joiner、状态堆叠） | `sherpa-onnx/csrc/online-model-config.h:19`、`sherpa-onnx/csrc/online-transducer-model.cc:144`、`sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:84`、`sherpa-onnx/csrc/online-ctc-model.h:16` |
| L05 | 在线解码器与识别器 | 33 | 识别器门面/工厂、transducer/CTC/paraformer 解码器、流对象 | `sherpa-onnx/csrc/online-recognizer.cc:222`、`sherpa-onnx/csrc/online-recognizer-impl.cc:61`、`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:98`、`sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc:74`、`sherpa-onnx/csrc/online-stream.cc:19` |
| L06 | 离线模型族 | 90 | 19 个子配置 + 各离线模型类 | `sherpa-onnx/csrc/offline-model-config.h:31`、`sherpa-onnx/csrc/offline-transducer-model.cc:371`、`sherpa-onnx/csrc/offline-sense-voice-model.cc:168`、`sherpa-onnx/csrc/offline-whisper-model.cc:495` |
| L07 | 离线解码器与识别器 | 64 | 离线门面/工厂（含 16 个后端头文件条件编译）、各解码器、离线流 | `sherpa-onnx/csrc/offline-recognizer.cc:159`、`sherpa-onnx/csrc/offline-recognizer-impl.cc:81`、`sherpa-onnx/csrc/offline-stream.cc:147`、`sherpa-onnx/csrc/offline-transducer-greedy-search-decoder.cc:20` |
| L08 | VAD 与说话人 | 46 | VAD 工厂、silero/ten_vad 模型、分段状态机、说话人嵌入/聚类/分离 | `sherpa-onnx/csrc/vad-model.cc:28`、`sherpa-onnx/csrc/silero-vad-model.cc:97`、`sherpa-onnx/csrc/voice-activity-detector.cc:50`、`sherpa-onnx/csrc/speaker-embedding-extractor.cc:80`、`sherpa-onnx/csrc/offline-speaker-diarization.cc:85` |
| L09 | 语音合成 TTS | 72 | TTS 门面/工厂、各 vocoder（vits/kokoro/piper/matcha…）、文本正则化 | `sherpa-onnx/csrc/offline-tts.cc:267`、`sherpa-onnx/csrc/offline-tts-impl.cc:41`、`sherpa-onnx/csrc/offline-tts.h:102` |
| L10 | 语音增强与源分离 | 51 | 离线/在线降噪、源分离各模型 | `sherpa-onnx/csrc/offline-speech-denoiser.cc:37`、`sherpa-onnx/csrc/offline-speech-denoiser-impl.h:1` |
| L11 | 辅助音频能力 | 65 | 关键词唤醒、标点、音频打标、语种识别、强制对齐 | `sherpa-onnx/csrc/keyword-spotter.cc:147`、`sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:197`、`sherpa-onnx/csrc/offline-punctuation.cc:62` |
| L12 | NPU 硬件后端 | 97 | rknn/qnn/ascend/axcl/axera 五套模型类与 Impl；RK3588 核心掩码工具 | `sherpa-onnx/csrc/rknn/utils.cc:167`、`sherpa-onnx/csrc/rknn/online-zipformer-transducer-model-rknn.h:22`、`sherpa-onnx/csrc/qnn/qnn-backend.cc:107`、`sherpa-onnx/csrc/CMakeLists.txt:213` |
| L13 | 命令行与 C 接口 | 70 | C API（5319 行纯声明）、C++ 封装、各 CLI 二进制、麦克风/ALSA/WebSocket 服务端 | `sherpa-onnx/c-api/c-api.h:446`、`sherpa-onnx/c-api/cxx-api.h:290`、`sherpa-onnx/csrc/sherpa-onnx.cc:83`、`sherpa-onnx/csrc/microphone.h:12`、`sherpa-onnx/csrc/alsa.h:16`、`sherpa-onnx/csrc/online-websocket-server-impl.h:78` |
| L14 | Python 绑定与包 | 176 | pybind11 封装（每个 C++ 类一对 .h/.cc）、纯 Python 封装层、测试 | `sherpa-onnx/python/csrc/sherpa-onnx.cc:54`、`sherpa-onnx/python/csrc/online-recognizer.cc:237`、`sherpa-onnx/python/sherpa_onnx/online_recognizer.py:34`、`sherpa-onnx/python/sherpa_onnx/__init__.py:1` |
| L15 | JVM/Rust/Swift 绑定 | 207 | JNI、Java/Kotlin API、Rust sys/bindgen、Swift 源码 | `sherpa-onnx/jni/offline-stream.cc:16`、`sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/LibraryLoader.java:7`、`sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:28` |
| L16 | CI 脚本与测试 | 122 | 217 个 workflow、模型导出脚本、各语言端到端测试脚本、gtest/pytests | `.github/scripts/test-rust.sh:5`、`.github/scripts/export-qnn/device_info.py`、`sherpa-onnx/python/tests/test_online_recognizer.py:50` |

**读图提示**：L02/L03 是横切层（被所有上层引用），L04/L06 只负责「加载模型 + 跑 session」，L05/L07 负责「调度流与解码」，L12 是 L04–L07 的 NPU 镜像（类名后缀 `-rknn`/`-qnn`/`-ascend`），L13–L15 都是 L05/L07 门面的薄包装。

## 4. 核心链路走读：一帧音频的旅程

### (a) 在线识别（transducer 主线）

1. **构造**：`OnlineRecognizer(config)` 一行转交工厂（`sherpa-onnx/csrc/online-recognizer.cc:222-223`）→ `OnlineRecognizerImpl::Create`（`sherpa-onnx/csrc/online-recognizer-impl.cc:61`）：先判 provider rknn/qnn（`:63-105`），再按配置字段 transducer → paraformer → CTC 族（`:107-141`）。transducer 分支先把 **decoder** 加载成 1 线程 session，只为数输出个数（`:110-123`）：1 个输出 → `OnlineRecognizerTransducerImpl`（`:125-126`），否则是 NeMo transducer（`:128`）。Impl 构造里才真正建 encoder/decoder/joiner 三个 session（`sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:46-56`），并读回块长 `T`/`decode_chunk_len`（`:124-125`；`debug=1` 时打印，`:158-159`）。
2. **CreateStream**（`sherpa-onnx/csrc/online-recognizer.cc:232` → `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:210-215`）：建 `OnlineStream(feat_config, hotwords_graph_)`，`InitOnlineStream` 写入空解码结果与初始编码器状态（`:528-541`）。
3. **AcceptWaveform**：门面 → `OnlineStream::Impl` 加锁转给特征器（`sherpa-onnx/csrc/online-stream.cc:25-28`）→ `FeatureExtractor::AcceptWaveform`：`normalize_samples=true`（默认）原样送入，false 才 ×32768（`sherpa-onnx/csrc/features.cc:88-98`）；输入采样率 ≠ 配置采样率时才**懒创建** `LinearResample`（`sherpa-onnx/csrc/features.cc:121-134`，低通 0.99×0.5×min_freq、宽 6，`:128-131`），流中途改采样率直接 EXIT（`:105-110`）。特征器五选一：nemo_buffered / mfcc / whisper / t_one 原始样本 / fbank（`:65-86`）；fbank 默认帧移 10ms、帧长 25ms（`sherpa-onnx/csrc/features.h:57-58`）。
4. **解码触发**：`IsReady` = `已处理帧 + ChunkSize() < 就绪帧`（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:272-275`），`ChunkSize()=T_`、`ChunkShift()=decode_chunk_len_`（`sherpa-onnx/csrc/online-zipformer2-transducer-model.h:48-50`）——块长不是运行时配置，而是导出时写死的元数据。
5. **DecodeStreams**（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:311-382`）：按 `chunk_size` 取帧（`:329-330`），游标 `+= chunk_shift`（`:338`，因此相邻块有 `T − decode_chunk_len` 帧重叠作 look-back）；多流状态 StackStates 后**共用一次** `RunEncoder`（`:364-367`），再 `decoder_->Decode`（`:370-372`），UnStackStates 回写各流（`:375-381`）。贪心解码逐帧跑 joiner，非空白即出 token 并重跑 prediction network（`sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc:136-143`、`:160`）。
6. **GetResult**（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:384-400`）：时间戳用硬编码 `frame_shift_ms=10`、`subsampling_factor=4`（`:389-390`）。
7. **IsEndpoint**（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:402-417`）：`num_trailing_blanks × 4` 折成 10ms 特征帧（`:410-413`）→ `Endpoint::IsEndpoint`（`sherpa-onnx/csrc/endpoint.cc:76-94`）三条规则任一命中即端点，默认 rule1{不必含非静音, 尾静音 2.4s}、rule2{必含非静音, 1.2s}、rule3{最长 20s}（`sherpa-onnx/csrc/endpoint.h:52`；字段定义 `:14-24`）。`Reset`（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:419-467`）只重置解码结果、保留编码器状态（`:435-452`，`reset_encoder=true` 才清，`:448-451`），流的 `start_frame_index_` 永不重置（`sherpa-onnx/csrc/online-stream.cc:63-68`、`:219`）。
8. **InputFinished** → `FeatureExtractor::InputFinished`（`sherpa-onnx/csrc/features.cc:148-174`）让 fbank 吐出尾部帧；CLI 例子会在音频前后补 0.5s/0.8s 静音（`sherpa-onnx/csrc/sherpa-onnx.cc:87-88`）。

**延迟构成**：① 块长 `T` 决定一次编码的最小粒度，要看具体模型的元数据；② `IsReady` 用严格小于，需多一帧就绪；③ 端点默认 rule2 要 1.2s 尾静音才切段，对「说完即出结果」影响最大——要更快就调小 `min_trailing_silence`；④ 多流批处理共享一次 encoder 调用，并发时 RTF 更好；⑤ VAD 回溯起点（见 b）会让每段开头多带约 2 个窗口的音频。

### (b) VAD 驱动的分段

- `VoiceActivityDetector(config, buffer_size_in_seconds=60)`（`sherpa-onnx/csrc/voice-activity-detector.cc:30-35`）持有 `VadModel::Create`（`sherpa-onnx/csrc/vad-model.cc:28`）与 `CircularBuffer`。
- `AcceptWaveform`（`sherpa-onnx/csrc/voice-activity-detector.cc:50-141`）：缓冲区超过 `max_speech_duration`（默认 20s，`sherpa-onnx/csrc/silero-vad-model-config.h:32`）时切换到 threshold=0.90、min_silence=0.1s 强制切段（`sherpa-onnx/csrc/voice-activity-detector.cc:51-53`、`:239-240`）；按 `window_size`/`window_shift`（512 样本≈32ms，`sherpa-onnx/csrc/silero-vad-model-config.h:27`；v5 窗口 512+64 重叠，`sherpa-onnx/csrc/silero-vad-model.cc:177-179`、`:208-216`）逐窗 `IsSpeech`（`sherpa-onnx/csrc/voice-activity-detector.cc:84-89`）。silero 内部状态机：prob>threshold 先记 `temp_start_`，满 `min_speech_duration`（0.25s）才算说话（`sherpa-onnx/csrc/silero-vad-model.cc:113-128`）；prob<threshold 持续满 `min_silence_duration`（0.5s）才算停（`:155-170`）。
- 语音起点回溯 `2×WindowSize + MinSpeechDurationSamples`（`sherpa-onnx/csrc/voice-activity-detector.cc:95-101`）；第一个非语音窗到来且 `start_!=-1` → 段终点 = `Tail − MinSilenceDurationSamples`，压入 `segments_` 并弹出缓冲（`:112-127`）。
- 消费端：`Empty()/Front()/Pop()`（`sherpa-onnx/csrc/voice-activity-detector.h:40-41`）取 `SpeechSegment{start, samples}`（`:14-23`）。离线用法每段新建 OfflineStream 解码（`sherpa-onnx/csrc/sherpa-onnx-vad-with-offline-asr.cc:229-231`）；在线用法每段新建 OnlineStream、补尾部静音、InputFinished 后一次 Decode（`sherpa-onnx/csrc/sherpa-onnx-vad-with-online-asr.cc:175-182`）。音频结束时 `Flush()` 补出未闭合段（`sherpa-onnx/csrc/voice-activity-detector.cc:175-205`）。

### (c) 离线识别

- 构造 `OfflineRecognizer(config)`（`sherpa-onnx/csrc/offline-recognizer.cc:159-160`）→ `OfflineRecognizerImpl::Create`（`sherpa-onnx/csrc/offline-recognizer-impl.cc:81`）：provider 五路（`:83-240`）→ 配置字段 11 路（`:242-292`）→ `model_type` 字符串（`:297-320`）→ 都没有则**加载模型读元数据**（`:322-358`，日志 "Trying to load the model to get its type" `:317`）。
- `CreateStream()`（`sherpa-onnx/csrc/offline-recognizer.cc:169-170`）→ `OfflineStream::AcceptWaveform`（`sherpa-onnx/csrc/offline-stream.cc:147-161`）：重采样路径**每次调用新建** resampler 并立即 `InputFinished()`（`:163-197`，非重采样路径同样 `:202-203`）——离线流是一次性的，整段音频一次喂入，不要分多次。Whisper 路径首块做 reflect 中心填充（`:212-234`）。
- `DecodeStream(s)` 即 `DecodeStreams(&s, 1)`（`sherpa-onnx/csrc/offline-recognizer.h:107-110`），结果 `GetResult`（`sherpa-onnx/csrc/offline-stream.cc:442-443`）。

## 5. 运行与调试

- **构建**：仓根 32 个 `build-*.sh`（android×4、ios×4、macos×3、ohos×3、riscv64×2、wasm-simd×10、aarch64-linux-gnu、arm-linux-gnueabihf、rknn-linux-aarch64、axera、axcl、flutter-web-wasm）。飞腾可直接借 `build-aarch64-linux-gnu.sh`（toolchains/aarch64-linux-gnu.toolchain.cmake）；通用路径 `cmake -S . -B build && cmake --build build --config Release`（本文未在仓内构建）。产物：静态库 `sherpa-onnx-core`（`sherpa-onnx/csrc/CMakeLists.txt:368`）、`SHERPA_ONNX_ENABLE_BINARY=ON` 时默认 17 个 `sherpa-onnx-*` 二进制（`:510-527`；开 TTS / 说话人日志各再加 1 个，`:529-535`）；ALSA 8 个（`:602-611`）、PortAudio 9 个（`:673-715`）、WebSocket 3 个（`:771-789`）随各自开关另加，全开共 39 个；C API `sherpa-onnx/c-api/`（`c-api.h` 5319 行纯声明，`sherpa-onnx/c-api/c-api.h:446`）、安装规则 `install(TARGETS sherpa-onnx-core DESTINATION lib)`（`sherpa-onnx/csrc/CMakeLists.txt:589`）。
- **基准 CLI `sherpa-onnx.cc`**：`config.Register(&po)`（`sherpa-onnx/csrc/sherpa-onnx.cc:90`）→ `po.Read`（`:101`）→ 打印 `config.ToString()`（`:115`）→ `Validate`（`:117`）→ 建识别器并打印 "Recognizer created in X s"（`:122-125`）→ 每个 wav 前后补 0.5s/0.8s 静音（`:87-88`）→ 循环 `IsReady` 收集就绪流后 `DecodeStreams` 直到无就绪流（`:170-191`）→ 打印 "Number of threads / Elapsed seconds / Audio duration / Real time factor"（`:200-204`）。计时从建完识别器后开始（`:129`），RTF 含尾部填充的解码时间，与 "Recognizer created" 的初始化耗时要分开看。
- **C API 最小循环**（`c-api-examples/decode-file-c-api.c:48-49`）：`num_threads=2`、`provider="cpu"` → Create recognizer/stream（`:68-70`）→ 每 3200 样本（0.2s，`:81`）`AcceptWaveform`（`:94`）→ `while IsReady: DecodeOnlineStream`（`:96-98`）→ `GetOnlineStreamResult`（`:101`）→ `IsEndpoint` 则 `OnlineStreamReset`（`:107-112`）→ 末尾 0.3s 尾静音 + `InputFinished`（`:118-124`）→ Destroy（`:139-140`）。C++ 封装 `cxx-api.h` 用 CRTP `MoveOnly`（只移不拷，`sherpa-onnx/c-api/cxx-api.h:290-342`）。
- **Python 包**：根 `setup.py`（无 pyproject.toml）从 CMakeLists 正则取版本（`setup.py:26-30`）、构建前向 `__init__.py` 追加 `__version__`（`:48-49`）、以 `cmake_extension("_sherpa_onnx")` 编 C 扩展（`:98-99`）；`sherpa_onnx/__init__.py` 从 `lib/_sherpa_onnx` 导入 pybind 符号（`sherpa-onnx/python/sherpa_onnx/__init__.py:1`，模块定义 `sherpa-onnx/python/csrc/sherpa-onnx.cc:54`）；`is_ready/get_result/is_endpoint/reset` 绑定在 `sherpa-onnx/python/csrc/online-recognizer.cc:237-253`，Python 侧类 `OnlineRecognizer` 在 `sherpa-onnx/python/sherpa_onnx/online_recognizer.py:34`（`create_stream` `:1034`，`normalize_samples` 参数 `:110`）。
- **csrc 全部 `getenv`**（共 4 个变量）：`SHERPA_ONNX_LOG_LEVEL`（`sherpa-onnx/csrc/log.h:75`；TRACE/DEBUG/INFO/WARNING/ERROR/FATAL，默认 INFO `:72`，非法值只打印提示 `:92-97`）；`SHERPA_ONNX_ABORT`（`sherpa-onnx/csrc/log.h:105`，FATAL 时是否 `abort()` 而非 throw，Android 恒 abort `:168-177`）；`SHERPA_ONNX_MIC_DEVICE` 与 `SHERPA_ONNX_MIC_SAMPLE_RATE`（`sherpa-onnx/csrc/sherpa-onnx-microphone.cc:92`、`:101`，另 6 个 `*-microphone*.cc` 同名同用，csrc 共 7 个文件读这两个变量）。构建期 CMake 环境变量：`SHERPA_ONNX_RKNN_TOOLKIT2_LIB_DIR`（`sherpa-onnx/csrc/CMakeLists.txt:413-414`）、`QNN_SDK_ROOT`（`CMakeLists.txt:460`）、`ASCEND_TOOLKIT_HOME`（`CMakeLists.txt:452`）、`SHERPA_ONNX_CMAKE_ARGS`/`SHERPA_ONNX_CUDA_VERSION`（`setup.py:32`、`:37`）。
- **log.h**：六级日志（`sherpa-onnx/csrc/log.h:24-30`）；`SHERPA_ONNX_LOGE` 是宏（`sherpa-onnx/csrc/macros.h:24`），OHOS 走 `OH_LOG_INFO`（`sherpa-onnx/csrc/macros.h:35`）；`NDEBUG` 下所有 `SHERPA_ONNX_CHECK*` 变空操作（`sherpa-onnx/csrc/log.h:18-21`、`:359-367`）；`SHERPA_ONNX_EXIT` 是 `_Exit`（`sherpa-onnx/csrc/macros.h:54-59`）——不调析构、不打印栈。

## 6. 已知坑与断链（全部源码实证，阅读前必看）

1. **Validate() 不会自动调用，非法 provider 静默回退 CPU。** 只有 CLI 显式调 `Validate()`（`sherpa-onnx/csrc/sherpa-onnx.cc:117-118`）；门面构造函数（`sherpa-onnx/csrc/online-recognizer.cc:222-223`）不校验，字段为空要到工厂深处才以 "Please specify a model" 退出（`sherpa-onnx/csrc/online-recognizer-impl.cc:143`）。`ProviderConfig::Validate` 只查 device/cuda/trt（`sherpa-onnx/csrc/provider-config.cc:116-131`）；provider 字符串拼错只打一行 "Unsupported string: %s. Fallback to cpu" 后继续跑 CPU（`sherpa-onnx/csrc/provider.cc:37-38`）。
2. **模型文件存在性只在 Validate 里查。** `OnlineTransducerModelConfig::Validate` 用 `FileExists` 逐个检查 encoder/decoder/joiner（`sherpa-onnx/csrc/online-transducer-model-config.cc:49-127`）；`num_threads < 1` 只在 provider 不是 rknn/qnn 时才拒绝（`sherpa-onnx/csrc/online-model-config.cc:65-68`）。
3. **header-only impl 与 .cc 混用。** 全部在线 Impl 与 16 个离线 Impl 中的 14 个的实现整段内联在 `-impl.h` 里，只被一个 .cc include（`sherpa-onnx/csrc/online-recognizer-impl.cc:26-30`、`sherpa-onnx/csrc/offline-recognizer-impl.cc:30-45`）；只有 funasr-nano / qwen3-asr 是声明式 .h + .cc（`sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl.h:31-38`）。想知道某模型"到底怎么跑"要去对应 `-impl.h`；别的 TU 再 include 这些头会重复定义（gtest 文件 `sherpa-onnx/csrc/online-recognizer-transducer-impl-test.cc:5` 就是故意 include 来测内联 `Convert`）。
4. **pimpl 所有权与移动语义。** 门面只持 `std::unique_ptr<Impl>`（`sherpa-onnx/csrc/online-recognizer.h:243`），析构必须 out-of-line（`sherpa-onnx/csrc/online-recognizer.cc:230`），门面可移动不可拷贝；C++ API 的 `MoveOnly` 明确 delete 拷贝（`sherpa-onnx/c-api/cxx-api.h:301-303`）；C API 是裸指针 + `DestroyXxx`（`sherpa-onnx/c-api/c-api.h:501`）。流对象的 `GetNumProcessedFrames()` 返回 `int32_t&` 供解码器直接改游标（`sherpa-onnx/csrc/online-stream.cc:70-73`）。
5. **重采样只在采样率不一致时发生，中途改采样率直接退出。** 懒创建 resampler（`sherpa-onnx/csrc/features.cc:121-134`）；中途换采样率报 "You changed the input sampling rate!!" 后 EXIT（`sherpa-onnx/csrc/features.cc:105-110`）。离线流每次 `AcceptWaveform` 都新建 resampler 并立刻 `InputFinished()`（`sherpa-onnx/csrc/offline-stream.cc:163-197`，同采样率路径 `:199-210`）——离线流是一次性的，整段音频一次喂入。
6. **NPU 后端是编译期裁剪 + 模型族白名单。** 没开宏时工厂 `#else` 分支打日志后 EXIT（`sherpa-onnx/csrc/online-recognizer-impl.cc:76-80`、`sherpa-onnx/csrc/offline-recognizer-impl.cc:101-106`、`sherpa-onnx/csrc/vad-model.cc:37-43`）；开了宏也只认部分模型族：RKNN 在线只有 transducer / zipformer2_ctc，其它模型打日志后回退 CPU（`sherpa-onnx/csrc/online-recognizer-impl.cc:65-73`），离线只有 SenseVoice / Paraformer（`sherpa-onnx/csrc/offline-recognizer-impl.cc:85-92`），VAD 只有 silero（`sherpa-onnx/csrc/vad-model.cc:34`）；`ValidateVadModelProvider` 还要求模型文件后缀与 provider 匹配（`sherpa-onnx/csrc/vad-model-config.cc:36-57`）。
7. **RK3588 上 `num_threads` 被重新解释为 NPU 核心掩码。** 注释在 `sherpa-onnx/csrc/online-model-config.cc:56-64`（1=自动、0/-1/-2=单核、-3/-4=多核）；`SetCoreMask` 的其它值只打 LOGE 不设掩码（`sherpa-onnx/csrc/rknn/utils.cc:167-194`），非 RK3588 机器可忽略该提示（`sherpa-onnx/csrc/rknn/utils.cc:195-199`）。
8. **时间戳与端点里的 10ms / ×4 是硬编码。** `frame_shift_ms=10`、`subsampling_factor=4` 上方留着 "TODO(fangjun): Remember to change these constants"（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:388-390`），端点静音长度同样按 `num_trailing_blanks * 4 * 0.01` 折算（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:410-413`）；RKNN 版原样复制（`sherpa-onnx/csrc/rknn/online-recognizer-transducer-rknn-impl.h:176-177`）。模型若不是 10ms 帧移 / 4 倍子采样，时间戳与端点静音长度都会偏。关键词唤醒另有 1.5s 静音自动 Reset 的硬阈值（`sherpa-onnx/csrc/keyword-spotter-transducer-impl.h:202-210`）。
9. **初始化时模型会被加载两次。** 先建 1 线程 session 读 `model_type`（`sherpa-onnx/csrc/online-transducer-model.cc:48-55`），再正式加载（`sherpa-onnx/csrc/online-transducer-model.cc:159-167`）；decoder 还要单独加载一次只为数输出个数（`sherpa-onnx/csrc/online-recognizer-impl.cc:110-123`）；离线同理（`sherpa-onnx/csrc/offline-recognizer-impl.cc:317-358`）。"Recognizer created in X s" 偏大不等于推理慢。
10. **样本幅度约定。** `normalize_samples=true`（默认）把输入当 [-1,1] 浮点原样用，false 才乘 32768（`sherpa-onnx/csrc/features.cc:88-98`）；WAV 读取只接受 format 1/3（`sherpa-onnx/csrc/wave-reader.cc:131`）、拒绝 WAVE_FORMAT_EXTENSIBLE（`sherpa-onnx/csrc/wave-reader.cc:139-140`）、按 `/32768` 归一（`sherpa-onnx/csrc/wave-reader.cc:249`）。WeNet CTC / paraformer 在内部强制 false（`sherpa-onnx/csrc/online-recognizer-ctc-impl.h:278-282`、`sherpa-onnx/csrc/online-recognizer-paraformer-impl.h:228-231`，离线 funasr-nano 同 `sherpa-onnx/csrc/offline-recognizer-funasr-nano-impl.cc:245`）。自己喂 int16 尺度的浮点又没设 `normalize_samples=false`，CPU 模型会识别成乱码。
11. **VAD 分段延迟与误用点。** 起点回溯 `Tail − 2×WindowSize − MinSpeechDurationSamples`（`sherpa-onnx/csrc/voice-activity-detector.cc:97-99`），终点 `Tail − MinSilenceDurationSamples`（`sherpa-onnx/csrc/voice-activity-detector.cc:114`）——默认要 0.5s 静音后段才入队；超过 `max_speech_duration`（默认 20s，`sherpa-onnx/csrc/silero-vad-model-config.h:32`）后阈值切到 0.90 / 0.1s 强制切（`sherpa-onnx/csrc/voice-activity-detector.cc:51-53`、`:238-240`）。`Front()` 在 `Empty()` 为真时返回静态空段并打 LOGE（`sherpa-onnx/csrc/voice-activity-detector.cc:149-157`）。两个 VAD CLI 样例把采样率写死 16000（`sherpa-onnx/csrc/sherpa-onnx-vad-with-offline-asr.cc:221-222`）。
12. **`_Exit` 与 NDEBUG 的双重静默。** `SHERPA_ONNX_EXIT` 不跑析构（`sherpa-onnx/csrc/macros.h:54-59`）；FATAL 默认 throw，`SHERPA_ONNX_ABORT` 打开或 Android 下改为 abort（`sherpa-onnx/csrc/log.h:101-108`、`:168-177`）；Release（NDEBUG）下所有 `SHERPA_ONNX_CHECK*` 为空（`sherpa-onnx/csrc/log.h:359-367`），Debug 能抓到的参数错误 Release 直接放过。
13. **死代码与陈旧注释。** `YsToFst` 只有声明（`sherpa-onnx/csrc/lodr-fst.h:41`）；`lodr_scale_` 无人使用（`sherpa-onnx/csrc/offline-lm.h:61`）；离线贪心解码的 `ss` 参数注释掉但形参仍在（`sherpa-onnx/csrc/offline-transducer-greedy-search-decoder.cc:22`）；Python 绑定 include 路径多一个斜杠（`sherpa-onnx/python/csrc/online-lm-config.cc:9`）；两个降噪文件首行注释写错文件名（`sherpa-onnx/csrc/offline-speech-denoiser.cc:1`、`sherpa-onnx/csrc/offline-speech-denoiser-impl.h:1`）；未开 TTS 宏时 OHOS TTS 的 C API 桩返回 nullptr（`sherpa-onnx/c-api/c-api.cc:3895-3900`）。
14. **CLI 的 RTF 口径。** 默认前后补 0.5s / 0.8s 静音（`sherpa-onnx/csrc/sherpa-onnx.cc:87-88`），RTF 含尾部填充的解码时间，计时从识别器建完后开始（`sherpa-onnx/csrc/sherpa-onnx.cc:129`）——对比飞腾实测数字时要把填充占比算进去。

## 7. 上游与生态

- **FetchContent 依赖**（统一在根 `CMakeLists.txt:567-602` 引入，`cmake/` 下 53 个 `.cmake`）：onnxruntime（34 个平台变体，如 `cmake/onnxruntime-linux-aarch64.cmake:40`、`cmake/onnxruntime-wasm-simd.cmake:36`）、kaldi-native-fbank（`cmake/kaldi-native-fbank.cmake:32`）、kaldi-native-io（`cmake/kaldi-native-io.cmake:31`）、kaldifst（`cmake/kaldifst.cmake:36`）、openfst（`cmake/openfst.cmake:44`）、kaldi-decoder（`cmake/kaldi-decoder.cmake:31`）、kaldi-hmm-gmm（`cmake/kaldi-hmm-gmm.cmake:32`）、simple-sentencepiece（`cmake/simple-sentencepiece.cmake:47`）、kissfft（`cmake/kissfft.cmake:37`）、eigen（`cmake/eigen.cmake:31`）、nlohmann json（`cmake/json.cmake:28`）、asio（`cmake/asio.cmake:28`）、websocketpp（`cmake/websocketpp.cmake:29`）、portaudio（`cmake/portaudio.cmake:35`）、pybind11（`cmake/pybind11.cmake:28`）、googletest（`cmake/googletest.cmake:33`）、hclust-cpp（`cmake/hclust-cpp.cmake:29`）、utf8proc（`cmake/utf8proc.cmake:34`）。
- **绑定语言**：实现目录 `sherpa-onnx/{c-api,jni,java-api,kotlin-api,pascal-api,python,rust}`（JNI 入口如 `sherpa-onnx/jni/offline-stream.cc:16`，Java 侧 `sherpa-onnx/java-api/src/main/java/com/k2fsa/sherpa/onnx/LibraryLoader.java:7`，Rust sys `sherpa-onnx/rust/sherpa-onnx-sys/src/lib.rs:28-32`）；仓根另有 28 个绑定/示例/平台目录（20 个 `*-examples`：c-api、cxx-api、python、go、nodejs、rust、swift、dart、dotnet、java、kotlin、lazarus、pascal、mfc、ffmpeg、flutter、react、tauri、spm、nodejs-addon；加 android、flutter、ios-swift、ios-swiftui、harmony-os、wasm、Sources、toolchains）。
- **模型导出与 CI**：`.github/scripts/` 53 项（含 `export-qnn/` 17 文件、`export-ascend/` 5 文件、各语言 `test-*.sh` 如 `.github/scripts/test-rust.sh:5-6`）；根 `scripts/` 54 项按模型族分目录（zipformer-transducer、zipformer-ctc、paraformer、wenet、sense-voice、whisper、silero_vad、nemo、mfa、vits、kokoro…）；`.github/workflows` 217 个 yml（含 android-rknn、ascend、axcl/axera-linux-aarch64、build-wheels-aarch64-rknn）。

## 8. 学习路径（新人 7 天）

- **Day 1 门面与配置**：`sherpa-onnx/csrc/online-recognizer.h:100`（配置结构体）→ `sherpa-onnx/csrc/online-recognizer.cc:88`（Register）/`:134-195`（Validate）/`:222-232`（构造、CreateStream）。自测：说出哪些字段必填、Validate 在哪被调。
- **Day 2 工厂与解码循环**：`sherpa-onnx/csrc/online-recognizer-impl.cc:61-146` → `sherpa-onnx/csrc/online-recognizer-transducer-impl.h:272`（IsReady；DecodeStreams `:311`、GetResult `:384`、IsEndpoint `:402`、Reset `:419`）→ `sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:46-56`、`:124-125`。自测：画出一次 DecodeStreams 的调用序列，说出块长从哪来。
- **Day 3 特征、会话与线程**：`sherpa-onnx/csrc/features.cc:65-86`（五路分派）/`:105-134`（重采样）/`:148-174`（InputFinished）→ `sherpa-onnx/csrc/online-stream.cc:25-73` → `sherpa-onnx/csrc/session.cc:226-250` → `sherpa-onnx/csrc/provider.cc:15-38`。自测：num_threads 在哪生效、provider 拼错会怎样。
- **Day 4 端点与 VAD**：`sherpa-onnx/csrc/endpoint.h:14-52` → `sherpa-onnx/csrc/endpoint.cc:76-94` → `sherpa-onnx/csrc/voice-activity-detector.cc:50-141` → `sherpa-onnx/csrc/silero-vad-model.cc:97-172`。自测：默认三组端点规则、VAD 起点回溯多少样本。
- **Day 5 跑基准**：构建出的 `sherpa-onnx` 二进制对一个流式 zipformer 模型跑 `--num-threads=1/2/4`，对照 `sherpa-onnx/csrc/sherpa-onnx.cc:83-205` 读懂每行输出；`--debug=1` 可看模型块长打印（`sherpa-onnx/csrc/online-zipformer2-transducer-model.cc:158-159`）。
- **Day 6 C API 与 Python**：跑通 `c-api-examples/decode-file-c-api.c:48-140` 并改成分块回调；读 `sherpa-onnx/python/sherpa_onnx/online_recognizer.py:34` 与绑定 `sherpa-onnx/python/csrc/online-recognizer.cc:237-253`。自测：Python 的 `decode_streams` 与 C API 的 `while(IsReady)` 循环如何对应。
- **Day 7 NPU 路径与飞腾基线**：`CMakeLists.txt:85-89`、`CMakeLists.txt:404-406`、`build-android-arm64-v8a.sh:127-128`、`sherpa-onnx/csrc/rknn/utils.cc:167-199`；整理飞腾上的 RTF/延迟表（区分初始化耗时与解码 RTF，见第 6 节第 9/14 条）。

## 附：勘误与未核实项

**勘误（图谱/笔记/仓内注释与源码不符）**：
1. NOTES-DIGEST 称 `sherpa-onnx-fa.cc` 的 `kUsageMessage` 陈旧——本 commit 不成立，usage 已是 GMM 强制对齐文本（`sherpa-onnx/csrc/sherpa-onnx-fa.cc:17-44`）。
2. NOTES-DIGEST 把"非法 provider 字符串会怎样"留为待查——源码答案：LOGE 后静默回退 CPU（`sherpa-onnx/csrc/provider.cc:37-38`）。
3. `sherpa-onnx/csrc/features.h:50-54` 关于 `normalize_samples` 的注释易误读，实际行为以 `sherpa-onnx/csrc/features.cc:88-98` 为准（true 原样、false ×32768）。
4. `sherpa-onnx/csrc/offline-speech-denoiser.cc:1` 与 `sherpa-onnx/csrc/offline-speech-denoiser-impl.h:1` 的首行文件名注释均写错。
5. `sherpa-onnx/python/csrc/online-lm-config.cc:9` 的 include 路径 `sherpa-onnx//csrc/…` 多一个斜杠（`sherpa-onnx/python/csrc/offline-lm-config.cc:9` 同）。

**未核实**：任一具体模型 ONNX 元数据中 `T`/`decode_chunk_len` 的数值（需加载模型）；未在仓内执行构建/测试/安装 Python 包，二进制输出目录未实证；`cmake/onnxruntime-*.cmake` 34 个变体仅按文件名计数；`.github/workflows` 217 / `.github/scripts` 53 / `scripts/` 54 为目录条目计数；WAV 读取对 8/24-bit 位深的处理未逐行核实；ten_vad 内部状态机未读（只读了 silero）。
