# 07 · 离线识别门面与模型分发——offline-recognizer.cc + offline-recognizer-impl.cc：`Create` 按"哪个路径非空"挑实现，失败直接 `_Exit`

> 基于 commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/offline-recognizer.cc` 201 行、`sherpa-onnx/csrc/offline-recognizer-impl.cc` 958 行）。

## 角色定位

`OfflineRecognizer` 是非流式识别的 C++ 句柄，也是 C API、Python、JNI 的共同落点（C API 先 `Validate` 再构造）。它不做识别：唯一成员是 `unique_ptr<OfflineRecognizerImpl> impl_`（`sherpa-onnx/csrc/offline-recognizer.h:129`），构造只调工厂 `OfflineRecognizerImpl::Create(config)` 分派给 22 个子类之一。飞腾 CPU 默认 `provider="cpu"`（`sherpa-onnx/csrc/offline-model-config.h:56`），前五段 NPU 分支全跳过，直接进 ONNX 模型族分派。

## 内部结构

门面 `offline-recognizer.cc`：

- `sherpa-onnx/csrc/offline-recognizer.cc:28-131` `Config::Register` + `Validate`：级联注册五个子配置与 `decoding-method`（默认 `greedy_search`）、`max-active-paths`、热词、`rule-fsts`/`rule-fars`；校验要求热词配 `modified_beam_search`、fst/far 逐个 `FileExists`，末尾转交 `model_config.Validate()`。
- `sherpa-onnx/csrc/offline-recognizer.cc:133-199` `ToString`（单行拼接）、两个构造（`Manager*` 模板版 + 普通版）、`= default` 析构、五个一行转发、Android/OHOS 的 `Manager` 显式实例化。

工厂与基类 `offline-recognizer-impl.cc`：

- `sherpa-onnx/csrc/offline-recognizer-impl.cc:81-817` `Create` 两版：路径版 81-445、资产版 447-817，同一套分派重写一遍（资产版把模型读进内存再建会话）。
- `sherpa-onnx/csrc/offline-recognizer-impl.cc:819-941` 基类构造两版（装配 ITN 链与同音替换器 `HomophoneReplacer`）、`ApplyInverseTextNormalization`/`ApplyHomophoneReplacer`、只覆盖 `config_` 的 `SetConfig`。

所有权：门面持 `impl_`；基类 `config_` 按值、`itn_list_`/`hr_` 为 unique_ptr（`sherpa-onnx/csrc/offline-recognizer-impl.h:55-60`）；工厂与 `CreateStream` 返回 unique_ptr，`DecodeStreams` 用裸指针数组借用流。

## 外部连接

门面 include `file-utils.h`/`macros.h`/`offline-lm-config.h`/`offline-recognizer-impl.h`/`text-utils.h`（`sherpa-onnx/csrc/offline-recognizer.cc:20-24`）。impl.cc 无条件 include `onnxruntime_cxx_api.h`、kaldifst/far 与 16 个具体实现头，五个 NPU 平台的头全在 `#if SHERPA_ONNX_ENABLE_*` 块内（`sherpa-onnx/csrc/offline-recognizer-impl.cc:24-77`）；调 `LookupCustomModelMetaData`、`IsQnnTransducerArtifact`。`offline-recognizer.h` 被 38 个文件 include（c-api、python/jni 绑定、21 个离线实现头〔含 QNN 5、Ascend 1〕、基类头与 websocket 实现头、`offline-recognizer.cc`/`offline-stream.cc`、8 个 CLI 工具、`.github/scripts/as-cmake-sub-project/main.cc`）。

## 数据流

1. 调用方先 `Validate`；`Create` 自身不再校验配置。
2. `provider=="rknn"`：开宏只认 SenseVoice/Paraformer，否则日志 `Only SenseVoice and Paraformer models are currently supported by rknn`；未开宏则日志 `Please rebuild sherpa-onnx with -DSHERPA_ONNX_ENABLE_RKNN=ON`；两者都 `SHERPA_ONNX_EXIT(-1)`（`sherpa-onnx/csrc/offline-recognizer-impl.cc:93-105`）。axera/axcl/ascend/qnn 同构。
3. CPU 路径按字段非空依次判（`sherpa-onnx/csrc/offline-recognizer-impl.cc:242-291`）：sense_voice → funasr_nano → qwen3_asr → paraformer → 9 个 CTC 家族任一 → whisper → cohere_transcribe → fire_red_asr → moonshine → moonshine v2 → canary。
4. 全空则看 `model_type` 字段；仍不命中则用 1 线程临时会话加载候选模型读元数据，无元数据则打印"如何加 metadata"的 URL 列表后退出。
5. 元数据映射（`sherpa-onnx/csrc/offline-recognizer-impl.cc:401-426`）：`conformer/zipformer/zipformer2`→transducer、`EncDec*RNNT*`→NeMo transducer、`EncDecCTC*`→CTC、前缀 `whisper`→whisper；都不中则 `Unsupported model_type` 退出。
6. `DecodeStreams(ss, n)` 解码后门面对每条流 `GetResult`（按值拷贝）→ `RemoveLeadingSpaces` → `SetResult` 写回。

## 设计决策

1. **pimpl + 工厂**：22 个子类头全挡在 .cc，绑定层 include 轻；代价是每步一次虚调用，工厂两版合计 736 行（81-445、447-817）难维护。
2. **失败走 `_Exit` 而非异常**：`SHERPA_ONNX_EXIT` = `fflush + _Exit(code)`（`sherpa-onnx/csrc/macros.h:54-59`），不栈展开不析构，`return nullptr` 只为让编译器闭嘴；服务进程配错即整进程消失。
3. **路由靠"路径非空"而非显式类型字段**：多填静默选前者；`model_type` 分支里 whisper/moonshine 标 `unreachable`。
4. **资产版是拷贝而非模板复用**，已漂移：QNN transducer 在资产版直接拒绝（`sherpa-onnx/csrc/offline-recognizer-impl.cc:565-571`）；改路由须两边同改。

## 新人提示

- 探测会话固定 1 线程（`sherpa-onnx/csrc/offline-recognizer-impl.cc:325-326`）且只读元数据；识别会话线程数在子类里按 `model_config.num_threads` 设。
- `modified_beam_search`+LM 时 `max_active_paths` 须 > 0（`sherpa-onnx/csrc/offline-recognizer.cc:73-78`）。
- `--debug` 让基类构造逐个打印加载的 fst/far，是查 ITN 是否生效的最快开关。
- `SetConfig` 门面只转发不重建模型；新增模型族须两版 `Create` 各加分支。

## 附：勘误与未核实项

1. 图谱 `Validate` 摘要写"beam_search 场景校验 LM 必填与 num_active_paths"：源码无"LM 必填"规则，字段名是 `max_active_paths`。
2. 图谱 `ToString` 摘要写"带缩进的多行字符串"：实际单行拼接（`sherpa-onnx/csrc/offline-recognizer.cc:133-152`）。
3. 笔记称 Validate 走"Android 资产管理器双路径"（NOTES-DIGEST.md:155）：本文件只调 `FileExists`。图谱把两版 `Create` 合并为 `[81,817]` 一个节点。
4. 未核实项：无。
