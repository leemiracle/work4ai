# 05 · 端点规则——endpoint.cc + endpoint.h：三条基于"尾随 blank"的规则，不是 VAD

> 基于 sherpa-onnx commit 17d5f144、2026-11-29 生成、行号锚均从源码现查（主文件 `sherpa-onnx/csrc/endpoint.cc` 96 行、`sherpa-onnx/csrc/endpoint.h` 76 行）。

## 角色定位

`Endpoint` 是一个无状态的判官：拿着调用方算好的"已解码帧数"和"尾随静音帧数"，换算成秒，对三条规则做 OR。它**不看音频、不算能量**，"静音"完全由解码器的 blank 计数代理（第 03 篇 `num_trailing_blanks × 4`）。9 个在线实现都持有一个 `Endpoint` 成员并在 `IsEndpoint` 里调它；门面开关是 `enable_endpoint`（默认 true，`sherpa-onnx/csrc/online-recognizer.h:107`），配置由 `sherpa-onnx/csrc/online-recognizer.cc:91` 级联注册。

## 内部结构

`endpoint.h`：

- `sherpa-onnx/csrc/endpoint.h:14-35` `struct EndpointRule`：三个字段 `must_contain_nonsilence=true`、`min_trailing_silence=2.0`、`min_utterance_length=0`；默认构造 + 三参构造。
- `sherpa-onnx/csrc/endpoint.h:39-59` `struct EndpointConfig`：`rule1/rule2/rule3`；默认构造在 `sherpa-onnx/csrc/endpoint.h:52` 钉死 `rule1{false,2.4,0}`、`rule2{true,1.2,0}`、`rule3{false,0,20}`。
- `sherpa-onnx/csrc/endpoint.h:61-72` `class Endpoint`：唯一成员 `EndpointConfig config_` 按值；只有 `IsEndpoint` 一个方法。

`endpoint.cc`：

- `sherpa-onnx/csrc/endpoint.cc:15-28` `static RuleActivated`：单条规则判定，激活时打 DEBUG 日志。
- `sherpa-onnx/csrc/endpoint.cc:30-45` `static RegisterEndpointRule`：为一条规则注册 3 个命令行选项（`ruleN-must-contain-nonsilence` / `-min-trailing-silence` / `-min-utterance-length`）。
- `sherpa-onnx/csrc/endpoint.cc:47-74` 两个 `ToString` 与 `EndpointConfig::Register`（依次注册 rule1/2/3，共 9 个选项）。
- `sherpa-onnx/csrc/endpoint.cc:76-94` `Endpoint::IsEndpoint`：换算秒后 OR 三条规则。

## 外部连接

endpoint.cc 只 include `log.h` 与 `parse-options.h`；`endpoint.h` 被 `online-recognizer.h` 与两个 QNN 实现直接 include，其余实现经门面头间接获得（连同 `endpoint.cc` 自身与 `python/csrc/` 下 2 个文件，全仓共 6 个 includer）。调用 `Endpoint::IsEndpoint` 的有 9 处：zipformer transducer（`sherpa-onnx/csrc/online-recognizer-transducer-impl.h:415`）、NeMo 系两处、paraformer、CTC、RKNN 两处、QNN 两处。再往上是示例循环 `sherpa-onnx/csrc/sherpa-onnx-alsa.cc:117`、microphone 示例与 JNI 的 `isEndpoint`（纯转发）。

## 数据流

1. 应用循环：`IsReady → DecodeStream → GetResult → IsEndpoint → 命中则 Reset`（`sherpa-onnx/csrc/sherpa-onnx-alsa.cc:147`）。
2. 各实现换算两个输入：`utterance_length = 已处理帧 × 0.01 s`，`trailing_silence = 尾随 blank 数 × 子采样 4 × 0.01 s`（paraformer 用"已处理帧 − 最后一个非 blank 帧"，CTC 的 t-one 模型用 0.03 s 帧移并 ×10）。
3. `RuleActivated`（`sherpa-onnx/csrc/endpoint.cc:18-21`）：`(有非静音 || !must_contain_nonsilence) && trailing_silence >= min_trailing_silence && utterance_length >= min_utterance_length`，其中"有非静音"= `utterance_length > trailing_silence`。
4. 三条规则短路 OR：rule1 命中（尾静音 ≥ 2.4 s，不管有没有说过话）→ rule2（说过话且尾静音 ≥ 1.2 s）→ rule3（本段 ≥ 20 s）。任一命中即返回 true。
5. `Reset`（第 03 篇）写入空结果并清零已处理帧数，所以两个时长都**按段**重新计数。

## 设计决策

1. **用 blank 代替能量做静音判定**。好处：零额外模型、零额外 CPU，判据与解码器一致；代价：被模型"听成字"的噪声/音乐不会触发端点，unk 在 greedy 路径按 blank 计（`sherpa-onnx/csrc/online-transducer-greedy-search-decoder.cc:136-142`）。
2. **三条规则分工 + 20 s 硬上限**。rule1 管开头长时间无声，rule2 管句尾停顿，rule3 保证分段长度有界（解码器状态与结果向量不无限增长）；代价是 20 s 以上的长句会被硬切。
3. **判官无状态、常量由调用方喂**。`Endpoint` 可拷贝、可并发；代价是 0.01 s 帧移与子采样因子散落在 9 个实现里各写一遍，CTC 已出现特例分支（`sherpa-onnx/csrc/online-recognizer-ctc-impl.h:230-237`）。
4. **分辨率受解码粒度限制**。尾静音步长 40 ms，段长步长 = `decode_chunk_len × 10 ms`，且只在应用调用时评估；实际端点延迟 = 阈值 + 最多一个 chunk + 应用轮询间隔。

## 新人提示

- 要降延迟改 rule2（如 0.6–0.8 s），代价是句中停顿被切；rule1 决定"无人说话多久断一次"，rule3 决定最长段。
- 调试：规则激活时 `SHERPA_ONNX_LOG(DEBUG)` 输出 `Endpointing rule ruleN activated: 是否有非静音,尾静音秒,段长秒`（`sherpa-onnx/csrc/endpoint.cc:22-26`）。
- 若改用 VAD 分段（第 06 篇），把 `enable-endpoint` 设为 false，避免两套切断逻辑叠加。
- 所有示例都在 `IsEndpoint` 为真且文本非空时才递增段号，再 `Reset`；顺序别反。

## 附：勘误与未核实项

1. 笔记称 JNI `isEndpoint` "暴露 silero-vad 式端点检测"（NOTES-DIGEST.md:95）：源码只是转发 `recognizer->IsEndpoint(stream)`（`sherpa-onnx/jni/online-recognizer.cc:374`），与 VAD 无关。
2. 图谱节点与行号均正确，但 9 个实现 `IsEndpoint → Endpoint::IsEndpoint` 的 calls 边只建了 4 条（QNN 两个、RKNN 两个），csrc 下 5 个实现缺。
3. 未核实项：Python 绑定对 rule1/2/3 的默认值（`python/csrc/endpoint.cc`）未读；modified_beam_search 路径对 unk 的处理未核实。
