# 09 · C API 导出层（抽讲：在线识别与 VAD）——c-api.cc：不透明句柄包 `unique_ptr`，配置搬运 + 结果深拷贝 + 逐个 Destroy

> 基于 commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/c-api/c-api.cc` 4246 行；只讲在线识别 `sherpa-onnx/c-api/c-api.cc:217-434` 与 VAD `sherpa-onnx/c-api/c-api.cc:1277-1471` 两段，其余导出函数只点名）。

## 角色定位

c-api.cc 是全仓唯一 C ABI 实现，声明在 c-api.h（被 121 个 C/C++ 源文件 include：c-api-examples 66、harmony-os 20、node-addon-api 20、wasm 9、mfc-examples 3、c-api 2、ffmpeg-examples 1；flutter/.NET 等其余语言不直接 include）。飞腾项目用 C 直接链 C API 即可，不必碰 C++ 头。统一模式：C 句柄 = 只含一个 `unique_ptr` 的 struct（识别器与流两个句柄 `sherpa-onnx/c-api/c-api.cc:86-94`）；`Create*` = 搬配置 → Validate → new；结果每次 new 一份 C 结构体，由调用方 Destroy。

## 内部结构

- 辅助三件套（`sherpa-onnx/c-api/c-api.cc:54-84`）：`SHERPA_ONNX_OR(x, y)` 空值兜底宏；`CopyString`（调用方 `delete[]`）；`GetNumThreads`（WASM 下钳到 1）。
- `GetOnlineRecognizerConfig`（`sherpa-onnx/c-api/c-api.cc:100-215`）：几十个字段逐个 `SHERPA_ONNX_OR` 填默认（sample_rate 16000、feature_dim 80、provider `cpu`、decoding_method `greedy_search`、rule1/2/3 = 2.4/1.2/20），debug 时打印 ToString。
- 在线导出三组：识别器与流的 Create/Destroy `sherpa-onnx/c-api/c-api.cc:217-266`；喂音/就绪/单路与多路解码 `sherpa-onnx/c-api/c-api.cc:268-297`；取结果/JSON 与 Reset/InputFinished/选项/端点 `sherpa-onnx/c-api/c-api.cc:299-418`。
- VAD 段：句柄与 `GetVadModelConfig` `sherpa-onnx/c-api/c-api.cc:1277-1334`；Create/Destroy `sherpa-onnx/c-api/c-api.cc:1336-1367`；AcceptWaveform/Empty/Detected/Pop/Clear、Front/DestroySpeechSegment、Reset/Flush `sherpa-onnx/c-api/c-api.cc:1369-1471`。

所有权：句柄持 `unique_ptr`，Destroy 即 `delete` 句柄；结果结构体、JSON 串、语音段的 samples 都是 `new` 出来的深拷贝，归调用方。

## 外部连接

include csrc 的 20 余个头（`sherpa-onnx/c-api/c-api.cc:21-44`），调 `OnlineRecognizerConfig::Validate/ToString`、`OnlineRecognizer`/`OnlineStream`/`VoiceActivityDetector` 门面方法、`Result::AsJsonString`。不 include 任何模型实现头——pimpl 让 C 层不依赖 ORT。

## 数据流

在线识别一次完整调用：

1. 填 C 结构体（不用的指针留 nullptr）→ `SherpaOnnxCreateOnlineRecognizer`（`sherpa-onnx/c-api/c-api.cc:217-239`）：Validate 失败打 `Errors in config!` 返 nullptr；`make_unique` 抛异常打 `Failed to create OnlineRecognizer: %s`、delete 句柄、返 nullptr。
2. `SherpaOnnxCreateOnlineStream` 包 `impl->CreateStream()`。
3. 循环：`AcceptWaveform` → `IsOnlineStreamReady` 为 1 才 `DecodeOnlineStream`；多路用 `DecodeMultipleOnlineStreams`（`sherpa-onnx/c-api/c-api.cc:288-297`）解包成 `OnlineStream*` 数组批解码。
4. `GetOnlineStreamResult`（`sherpa-onnx/c-api/c-api.cc:299-356`）：`GetResult` 按值拷贝 → text/json 各 `CopyString`；tokens 两级数组（连续块 + 指针数组）深拷贝；timestamps `new float[count]`。
5. `IsEndpoint`（`sherpa-onnx/c-api/c-api.cc:413-418`）为 1 → `Reset` 开下一句。
6. 释放（调用方负责，逐个点名）：`SherpaOnnxDestroyOnlineRecognizerResult`（`sherpa-onnx/c-api/c-api.cc:358-368`：五个 `delete[]` + `delete`）、`SherpaOnnxDestroyOnlineStream` 与 `SherpaOnnxDestroyOnlineRecognizer`（`sherpa-onnx/c-api/c-api.cc:241-266` 内）；走 JSON 的用 `SherpaOnnxDestroyOnlineStreamResultJson`。

VAD：`SherpaOnnxCreateVoiceActivityDetector`（`sherpa-onnx/c-api/c-api.cc:1336-1361`）→ `AcceptWaveform`（p 或 samples 空只打日志）→ `Front` 取队首段（start + `new float[n]` 深拷贝）→ `Pop` → `SherpaOnnxDestroySpeechSegment`（`sherpa-onnx/c-api/c-api.cc:1446-1451`：`delete[] samples` + `delete`）→ 最后 `SherpaOnnxDestroyVoiceActivityDetector`。

## 设计决策

1. **不透明句柄 + `unique_ptr`**：C 侧只见前向声明的指针，C++ 类型不进 c-api.h；代价是每个对象一对 Create/Destroy，漏一个即泄漏。
2. **结果深拷贝而非借用**：每次 GetResult 都 new，可跨帧持有；代价是 tokens 两级数组只能按 Destroy 的顺序释放。
3. **失败不抛异常**：try/catch 只包 `make_unique`（`sherpa-onnx/c-api/c-api.cc:229-236`）；但 `OnlineRecognizer` 工厂内部遇到坏配置会 `_Exit`（第 02 篇），Create 前必须先 Validate。
4. **`SHERPA_ONNX_OR` 用真值判断兜底**：未填字段自动取默认；副作用是显式填 0 也被换成默认值（threshold 0 → 0.5）。

## 新人提示

- `SherpaOnnxGetOnlineStreamResultAsJson`（`sherpa-onnx/c-api/c-api.cc:370-377`）不判空，recognizer/stream 为 nullptr 直接解引用崩溃；其余函数判空后静默返回。
- `SherpaOnnxOnlineStreamGetOption`（`sherpa-onnx/c-api/c-api.cc:401-405`）返回流内部字符串的 `c_str()`，归流所有、不得 free，改写同键或销毁流后失效（`sherpa-onnx/c-api/c-api.h:763-765`）。
- `DecodeMultipleOnlineStreams` 不检查 `streams[i]` 是否为空，数组里混入 nullptr 会崩。

## 附：勘误与未核实项

1. 图谱 `SherpaOnnxVoiceActivityDetectorAcceptWaveform` 摘要称"按 samp_rate 归一化后转调"：源码无采样率参数与归一化，只有判空 + 直接转发（`sherpa-onnx/c-api/c-api.cc:1369-1382`）。
2. 任务书线索给的 VAD 起始行其实是 Create 函数，句柄与配置搬运在它前面（`sherpa-onnx/c-api/c-api.cc:1277-1334`）。
3. 未核实：`DecodeMultipleOnlineStreams` 传 n < 0 时的行为。
