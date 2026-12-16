# 09 · silero VAD 与 turn-detector 插件——本地 ONNX 端点检测器，与一个已弃用的文本轮次判定器

基于 commit 18ae234a、2026-11-30 生成、行号锚均从源码现查。主文件为 silero 插件的 `vad.py`（608 行，非核心包同名文件）、`onnx_model.py`（103 行）、turn-detector 的 `base.py`（297 行）；各段裸行号指该段标明的文件。

## 角色定位

silero `VAD`（`livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:52`）继承核心 `agents.vad.VAD`：模型随包分发、ONNX Runtime 纯 CPU 推理，每路对话一个 `VADStream` 独享 RNN 隐状态，输出 START_OF_SPEECH / INFERENCE_DONE / END_OF_SPEECH 供 `voice/audio_recognition.py` 切段送 STT 与打断。turn-detector 的 `EOUModelBase`（`livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:204`）则用对话文本预测"用户说完了"的概率；**该插件已弃用**，替代者是核心包 `livekit.agents.inference.TurnDetector`。对飞腾 CPU 项目，前者可直接参考，后者只借鉴思路。

## 内部结构

**vad.py**：L41–49 `_VADOptions`；`load()`（L59–141）默认 min_speech 0.05 s、min_silence 0.55 s、activation 0.5、16 kHz、`force_cpu=True`，L138 deactivation 缺省 `max(activation−0.15, 0.01)`；L149 `update_interval=0.032`；`stream()` L162–177 每流新建 `OnnxModel`（L172）。`VADStream`（L229）：L234 `ExpFilter(alpha=0.35)`；`_main_task`（`livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:306`）遇哨兵调 `_reset_state()`（L328–368），主循环 L410–608。

**onnx_model.py**：`new_inference_session`（`livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py:20`）读包内 `silero_vad.onnx`（L24–26），`force_cpu` 时只用 CPUExecutionProvider（L43–48）；`OnnxModel` L53：16 kHz 窗 512/上下文 64，8 kHz 256/32（L61–66）；`__call__`（L92–103）拼 context+新窗、更新 rnn state。

**base.py**：L25–26 `MAX_HISTORY_TOKENS=128`、`MAX_HISTORY_TURNS=6`；`_EUORunnerBase`（`livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:47`）：`_format_chat_ctx` L69–94（合并相邻同角色轮次、套模板、去末尾 `<|im_end|>`）、`initialize()` L96–153、`run()` L155–181；`unlikely_threshold()` L240–258、`predict_end_of_turn()` L264–297。

## 外部连接

- 基类 `livekit-agents/livekit/agents/vad.py:76`（`VADStream` L98、`_FlushSentinel` L99、`flush()` L155）。
- 事件消费点 `livekit-agents/livekit/agents/voice/audio_recognition.py:1504`（START）、L1531（INFERENCE_DONE）、L1554（END）；`agent_activity.py:945`–`950` 支持运行时换 VAD。
- turn-detector 经 `InferenceExecutor.do_inference` 把 JSON 送进推理子进程；包 `__init__.py` L35–43 发弃用警告并注册两个模型。测试 `tests/test_vad.py` 等。

## 数据流

**VAD 一窗**：`push_frame` → 攒够 512 点（L416–420）→ 线程池推理（`livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:431`）→ 指数滤波（L432）→ 原始帧拷进 `_speech_buffer`（L439–459）→ 发 INFERENCE_DONE（L504–525）→ 迟滞判 speaking：进入后累计 ≥ min_speech 发 START_OF_SPEECH（L533–549）；静音累计 ≥ min_silence 发 END_OF_SPEECH，缓冲只留 prefix 作下一段前缀（L558–581）。32 ms 一窗下，默认第 2 个语音窗即 START、第 18 个静音窗 END。

**EOU 一次预测**：`predict_end_of_turn`（`livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:264`）取末 6 轮文本 → JSON → `do_inference` 跨进程（默认 3 s 超时，L287–289）→ `run()` 套模板、左截断到 128 token → ONNX → 回 `eou_probability`，与该语言阈值比较。

## 设计决策

1. **每流一份模型状态，session 共享**（vad.py L172）：rnn state/context 随流走，多路并发按流数估内存。
2. **概率平滑 + 双阈值迟滞**（`livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:527`）：`p ≥ activation` 进入、说话中 `p > deactivation` 维持，缺省相差 0.15。
3. **推理进线程池、拷贝留事件循环**：单窗超 200 ms 只告警（L466–470）不丢帧；重采样用 QUICK（L393），VAD 不吃音质。
4. **turn-detector 模型隔离到子进程且离线加载**（`livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py:126`）：模型须先 `python -m livekit.agents download-files`；端侧可借鉴"重模型另起进程"。

## 新人提示

- 采样率只收 8000/16000（`livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/onnx_model.py:17`）；`padding_duration` 已弃用，1.5.0 移除（vad.py L124）；运行中改 `max_buffered_speech` 走拷贝而非 `ndarray.resize`（L287–297）。
- `unlikely_threshold` 是 `async def` 却无 await（base.py L240），调用要 `await`；中文用 `MultilingualModel`（multilingual.py L26）。
- turn-detector 导入即发 `DeprecationWarning`（包 `__init__.py` L35），新代码勿再用。

## 附：勘误与未核实项

- 图谱缺 `_VADOptions`（vad.py L41–49）、`OnnxModel.reset`（onnx_model.py L87–90）、`EOUModelBase.supports_language`（base.py L260–261）节点；`VADStream._main_task` 区间 [305, 608] 含装饰器行，`async def` 在 `livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py:306`。未核实项：无。
