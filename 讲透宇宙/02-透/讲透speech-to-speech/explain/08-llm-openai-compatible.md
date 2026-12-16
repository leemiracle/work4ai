# 08 · LLM：OpenAI 兼容后端与输出处理——所有 provider 共用的生命周期骨架，加一个不切句的顺序转发器

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查。精讲 `src/speech_to_speech/LLM/base_openai_compatible_language_model.py`（1162 行）与 `src/speech_to_speech/LLM/lm_output_processor.py`（293 行）。

## 角色定位

`BaseOpenAICompatibleHandler`（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:147`）是 OpenAI 兼容 LLM 后端的抽象基类：provider 差异压成四个钩子（序列化 / 发请求 / 两种事件映射；类内共 7 个抽象方法），自己包办门控、取消、切句攒批、历史回写与收尾；子类 `ResponsesApiModelHandler` / `ChatCompletionsApiModelHandler`。`LMOutputProcessor`（`src/speech_to_speech/LLM/lm_output_processor.py:44`）是 LLM 与 TTS 之间的一级 handler：它**不切句**，把 `LLMResponseChunk` 的每个 part 原样转成 `TTSInput`，文本事件另走旁路队列给 Realtime 客户端。

## 内部结构

`base_openai_compatible_language_model.py`：`_Turn` / `_GenState`；抽象钩子 `_request` / `_iter_stream_events` / `_iter_response_events`，`_iter_events` 按 `self.stream` 分发（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:271-313`）；预取 `_start_prefetch_worker` / `_iter_prefetch_events_interruptibly`；消费路径 `_consume_streaming` / `_consume_nonstreaming`；编排 `_generate` → `_process_audio` → `process`（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:737-1155`）。`lm_output_processor.py`：`_start_response` / `_reset_response` 管响应生命周期，`process` 三分支（`src/speech_to_speech/LLM/lm_output_processor.py:73-290`）。所有权：客户端、预取 worker、`compactor` 归 handler，`api_response` 在 `_generate` 的 `finally` 关。

## 外部连接

基类 import `httpx` / `nltk.sent_tokenize` / `openai.OpenAI`，仓内 `LLM.chat`、`LLM.utils`、`CancelScope`。被谁 import（`grep -rn` 限 `src/ demo/ scripts/ tests/`）：基类被两个子类文件与测试 `tests/test_responses_api_language_model.py:27`；`LMOutputProcessor` 被 `src/speech_to_speech/s2s_pipeline.py:377`。`demo/`、`scripts/` 无引用。

## 数据流

**A. 流式文本一轮**：① `process` 先查 `_turn_is_latest`，不过直接 `yield EndOfResponse` 退出（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:1083-1091`）。② `_generate` 发请求、`_iter_events`。③ `_consume_streaming`：每个事件前查取消/最新性，命中即跳出（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:618-621`）；`TextDelta` 累进后用 `sent_tokenize_preserving_markdown_code` 切句（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:658`），攒够 `stream_batch_sentences`（默认 3）句就 `_flush` 成一个 chunk。④ 耗尽后 `can_commit` 成立才写回历史，预取走 `transaction.complete`，失败 `discard`（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:864-908`）；最后发 `TokenUsage` 与 `EndOfResponse`。

**B. 非流式**：不切句，整段一次出。

**C. `LMOutputProcessor.process`**：先过 `_turn_output_allowed`，tool call 首次出现往 `text_output_queue` 发 `AssistantToolCallReadyEvent`，每个 part 都 `yield AssistantOutputEvent`；文本 part 且要音频时 `yield TTSInput`（`src/speech_to_speech/LLM/lm_output_processor.py:274-290`）——一个 part 一个 `TTSInput`，切句全在上游。

## 设计决策

1. **事件词汇表 + 四钩子**：provider 差异隔离在子类，切句/取消/历史全在基类一处；代价是基类 1162 行。
2. **流式按句攒批而非逐 delta 发 TTS**：`sent_tokenize` 需离线预装 nltk punkt；`_flush` 空格拼接，中文句间会多空格；`stream_batch_sentences=1` 退化为逐句。
3. **取消是协作式而非抢占式**：只在事件迭代推进时检查，httpx 阻塞读无法被 `cancel()` 中断，源码注释明说靠 `request_timeout_s` 兜底（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:1042-1044`）。
4. **工具调用先落历史再转发**：`add_provisional_generation_items` + `rollback_generation` 做事务，防 `function_call_output` 回来时历史里没有该 call。

## 新人提示

- `sent_tokenize` 内部按文本自动判语言，**不读 `language_code`**；代码块未闭合时整段不切（`src/speech_to_speech/LLM/utils.py:106-107`）。
- `_turn_output_allowed` 走 `is_latest_after_reopen_grace`，宽限内会阻塞。
- `extra_body`：显式 `reasoning_effort` 优先；否则非官方端点且 `disable_thinking` 才关思考链。

## 附：勘误与未核实项

- 任务书问“`LMOutputProcessor.process` 怎么切句”——源码实证它**不切句**（逐 part 转发），切句在 `src/speech_to_speech/LLM/base_openai_compatible_language_model.py:658`；记为任务书前提修正。
- 深读 §3.3 行号与测试对 `_generate` 回滚路径的覆盖未逐条比对，**未核实**。
- 验收补注（2026-11-30，主会话回源）：「四个钩子」指 `_serialize` / `_request` / `_iter_stream_events` / `_iter_response_events`；`@abstractmethod` 实为 7 个，另三个 `warmup` / `_build_compaction_generate_fn` / `_build_optional_kwargs` 同在 `src/speech_to_speech/LLM/base_openai_compatible_language_model.py:272-311`，正文已补。
