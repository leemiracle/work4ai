# 03 · 管线装配——从 `ParsedArguments` 到「每段 handler 一线程 + 八条队列」

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查。

## 角色定位
`s2s_pipeline.py` 是 `serve`/`local` 的装配总控：把 02 篇的 `ParsedArguments` 变成 `ThreadManager`（`s2s_pipeline.py:595-632`、`:635-670`），`run_pipeline_command` 负责起停（`:673-726`）。没有 stage 抽象——「管线」= handler 列表 + `queue.Queue`；`baseHandler.py` 的 `BaseHandler`（`baseHandler.py:25`）是所有 handler 的线程主循环。

## 内部结构
`s2s_pipeline.py` 分四层：`ParsedArguments`（`s2s_pipeline.py:102-109`）；`prepare_*_args`（`:325-352`）做能力校验与 `device` 投影；`_build_handlers`（`:355-464`）返回 `[vad, *speech_input_handlers, lm, lm_processor, tts]`；`_build_pipeline_unit`（`:482-592`）建一条隔离管线。
`_build_pipeline_unit` 先建共享状态：三份后端选择拷贝、两个 `Event`、`CancelScope`/`SpeculativeTurnTracker`/`TurnLatencyStore`（`:500-510`），再建**八条无界 `Queue()`**（`:512-519`）：`recv_audio_chunks_queue`→`AudioInItem`、`spoken_prompt_queue`→`VADOutItem`、`stt_output_queue`→`STTOutItem`、`text_prompt_queue`→`TextPromptItem`、`lm_response_queue`→`LMOutItem`、`lm_processed_queue`→`TTSInItem`、`send_audio_chunks_queue`→`AudioOutItem`、`text_output_queue`→`TextEventItem`；再建 `RealtimeService`（`:524-531`）、调 `_build_handlers`（`:537-556`）、包成 `PipelineUnit`（`:581-592`）。
`_build_handlers` 接线：VAD 收全部 vad 字段 + `text_output_queue` + tracker（`:379-392`）；STT 出队按 `bypasses_transcription_notifier` 二选一（`:394-395`），必要时插 `TranscriptionNotifier`（`:413-423`）；`streams_audio_chunks` 为真则 STT 兼作 `vad.streaming_stt_sink`（`:410-411`）；LLM/TTS 共用闭包 `handler_context`（`:425-439`）。
`baseHandler.py`：`__init__` 存三引用即调 `setup`（`baseHandler.py:35-48`）；钩子 `process`（`:53`）、`should_process_input`（`:56-81`，预取事务等待/过期代际丢弃）、`should_emit_output`/`before_emit_output`（`:83-86`）、`output_for_queue`（`:89-103`）、`cleanup`/`on_session_end`（`:181-185`）；`run`（`:105-164`）。所有权：队列/事件/tracker 由 `_build_pipeline_unit` 建、归 `PipelineUnit`，handler 只持引用，线程归 `ThreadManager`。

## 外部连接
`s2s_pipeline.py` 顶层导入 20 余符号（`s2s_pipeline.py:21-57`），`RealtimeService` 等延迟导入（`:498`）；被 `cli.py:199` 懒导入，`demo/`、`scripts/` 零引用，测试侧 10 文件引用（`tests/openai_realtime/test_pipeline_builder.py:7`）。`baseHandler.py` 被 `src/` 21 个文件导入（全部 handler + `handler_types.py`），自身依赖 `control.py`/`events.py`/`messages.py`（`baseHandler.py:13-17`）。

## 数据流
**A. `speech-to-speech serve --num_pipelines 2`**
1. `run_pipeline_command`（`s2s_pipeline.py:673`）：解析 → 日志 → 转写闸 → `num_pipelines` 校验 → `prepare_all_args`（`:676-687`）。
2. `build_pipeline`（`:703`）：循环 `_build_pipeline_unit` 建池（`:605-616`）→ 一个 `RealtimeServer(pool, …)`（`:618-626`）→ `ThreadManager(handlers + [server])`（`:628-632`）。
3. 装 SIGINT/SIGTERM（`:716-717`）→ `start()`（`thread_manager.py:18-23`）→ `wait()`。
4. 线程体 `BaseHandler.run`：`get(timeout=0.1)`（`baseHandler.py:112`）→ `SESSION_END` 软重置后转发（`:116-123`）→ `PIPELINE_END` 跳出（`:125-128`）→ `PipelineEvent` 直通（`:140-142`）→ `should_process_input` 过滤 → `process` 迭代产出、逐项计时入队（`:144-159`）；退出时 `cleanup()` 并向下游放 `PIPELINE_END`（`:163-164`）。

**B. `local`**：`build_local_pipeline`（`s2s_pipeline.py:635`）在 `build_pipeline(host="127.0.0.1")` 之上再挂一个 `RealtimeAudioClient`（`:653-670`），线程数 = handlers + server + client。

## 设计决策
1. **每 handler 一线程 + 无界队列，不做 DAG**：`ThreadManager.start()` 对任意带 `run`/`stop_event` 的对象起线程（`thread_manager.py:18-23`），server/客户端非子类也照跑（`audio_client.py:1037-1041`）。
2. **池化靠深拷贝隔离**：每 unit 复制三份后端选择与 vad 参数（`s2s_pipeline.py:501-504`），防第三方库 setup 期改写。
3. **软硬两种停机**：`SESSION_END` 只重置会话状态（`baseHandler.py:116-123`），`PIPELINE_END` 才退出线程；但 `src/` 无人往输入队列放它（唯一 put 在 `baseHandler.py:164`，放自己的输出队列），实际停机靠 `ThreadManager.stop()`：置 `stop_event` + 5 s join（`thread_manager.py:29-39`）。

## 新人提示
- 线程顺序 = `_build_handlers` 返回顺序，数据顺序 = 队列接线；`text_output_queue` 被 VAD/STT/LLM 共写（`s2s_pipeline.py:389`、`:400`、`:430`），是旁路总线。
- 计时只记「上一产出到本产出」（`baseHandler.py:159`），段耗时不可相加（06 篇）。
- 加一段：写 `BaseHandler` 子类 → 在 `_build_handlers` 插入并接好 `queue_in/out` → 线程数 +1，回填索引与时延账本（`s2s_pipeline.py:557-559`）。

## 附：勘误与未核实项
1. 深读报告 L214「`src/` 没有代码往输入队列放 `PIPELINE_END`」属实（唯一 put 在 `baseHandler.py:164`）。
2. 图谱函数节点行号与源码一致；未给 `RealtimeServer`/`RealtimeAudioClient` 建节点。
3. 未核实：`websocket_router.py` 认领/释放 `PipelineUnit` 的流程。
