# 10 · Realtime 服务与运行时配置——协议事件 ↔ 管线事件的互译器，加一份无锁共享的会话配置

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查。精讲 `src/speech_to_speech/api/openai_realtime/service.py`（929 行）与 `src/speech_to_speech/api/openai_realtime/runtime_config.py`（104 行）。

## 角色定位

`RealtimeService`（`src/speech_to_speech/api/openai_realtime/service.py:311`）不是线程：每个 `PipelineUnit` 持一个，跑在 asyncio 路由线程里，把 OpenAI Realtime 协议事件与内部 `PipelineEvent` 互译，保存每连接全部协议状态；STT → LLM 的桥也在这里——终稿一到就向 `text_prompt_queue` 投 `GenerateResponseRequest`。`RuntimeConfig`（`src/speech_to_speech/api/openai_realtime/runtime_config.py:27`）是 `session.update` 写、VAD/LLM/TTS 处理中读的共享可变配置，canonical 状态是 `session` 字段。

## 内部结构

`service.py`：`ConnState`（`src/speech_to_speech/api/openai_realtime/service.py:192-308`）约 60 字段——响应键生命周期（`pending_response_keys` / 128 条墓碑）、输入项按 (turn, revision) 路由、工具后续预取槽、延迟 item；`__init__` 挂四个子 handler 并建 `_pipeline_dispatch` 表（`src/speech_to_speech/api/openai_realtime/service.py:343-358`）；L362–L547 皆薄转发；`_dispatch_pipeline_event`（`src/speech_to_speech/api/openai_realtime/service.py:579-631`）是真正分发点；STT→LM 桥三函数（`src/speech_to_speech/api/openai_realtime/service.py:683-822`）。所有权：`_conns` 归 service；请求对象直接带走 `st.runtime_config` 引用，不拷贝。

## 外部连接

线格式借官方 `openai` realtime pydantic 模型；仓内依赖 `handlers.*`、`Chat`、`pipeline.{events,messages,speculative_turns,turn_latency}`，运行时调 `speculative_turns.is_latest*` 与 `chat.add_item` / `replace_user_message_text` / `rollback_provisional_generation`。被谁 import（`grep -rn` 限 `src/ demo/ scripts/ tests/`）：`src/speech_to_speech/s2s_pipeline.py:498` 懒导入并构造；`api/openai_realtime/` 内 router、`pipeline_unit`、`webrtc_session`、`transports` 与四 handler；测试 `tests/openai_realtime/test_realtime_service.py:52` 等十余个文件。`RuntimeConfig` 被 VAD/LLM/TTS 与 `pipeline/messages.py` 全链路 import（`src/speech_to_speech/VAD/vad_handler.py:14`）。`demo/`、`scripts/` 无引用。

## 数据流

① 连接：`register` 重置 tracker、新建 `ConnState`；`unregister` 关 chat、滚入 `pending_token_usage` 后 `total_usage += st.response_usage`（`src/speech_to_speech/api/openai_realtime/service.py:362-397`）。
② 客户端入站：`parse_client_event` 查表 → `model_validate`，非法载荷只告警返 `None`（`src/speech_to_speech/api/openai_realtime/service.py:427-441`）；`session.update` 交 `SessionHandler`（调 `apply_session_update`），成功则重建工具后续预取。
③ 管线事件入站：`TokenUsageEvent` 先计费；响应已失败则吞掉其后的文本/工具事件；再问 `_is_stale_turn_event`，过期只记日志返 `[]`（`src/speech_to_speech/api/openai_realtime/service.py:588-616`）。
④ `_is_stale_turn_event` 三态（`src/speech_to_speech/api/openai_realtime/service.py:633-671`）：输入侧事件裸 `is_latest`，只返 `bool`；输出侧五类事件走重开宽限闸——阻塞版等到裁决返 `bool`，try 版未决时返 `None`；无 tracker 或不在闸内恒 `False`。
⑤ STT 终稿 → LLM：同轮重开则 `replace_user_message_text`，否则 `add_item`；有转写即建 `GenerateResponseRequest` → 绑时延 → `mark_response_pending` → `queue.put`（`src/speech_to_speech/api/openai_realtime/service.py:703-741`）；转写完成事件先扣住，轮次提交后才放。

## 设计决策

1. **线格式直接用官方 SDK 模型**：兼容性交给 `openai` 包；代价是协议扩展（快照 `extensions`）只能靠 `extra` 字段 `getattr`。
2. **配置无锁共享、只合并客户端真正发了的字段**：`_apply_update` 遍历 `model_fields_set`，嵌套 BaseModel 递归合并、其余整体替换（`src/speech_to_speech/api/openai_realtime/runtime_config.py:10-24`）；不加锁理由：GIL 下单属性读写原子；边界：跨字段读可能半新半旧。
3. **立即算、延迟放**：终稿一到就投 LLM，闸门全压在输出事件分发处；代价是 router 走阻塞版，asyncio 线程会停在重开宽限的 `Condition.wait`（`src/speech_to_speech/api/openai_realtime/service.py:665`）。
4. **用量按 `response_key` 记账，取消不丢账**：`TokenUsageEvent` 先于过期判定处理，已关响应的用量进全局、未归属的挂 `pending_token_usage`（`src/speech_to_speech/api/openai_realtime/service.py:826-849`）。

## 新人提示

- `interrupt_response_enabled` 默认 `True`，同时接受 pydantic 模型与 dict 两种 `turn_detection`（`src/speech_to_speech/api/openai_realtime/runtime_config.py:60-77`）；真正打断 = 事件开关 ∧ 会话开关（`handlers/audio.py`）。
- `build_error_event` 是模块级函数、不记用量，池拒绝时用它而非 `make_error`。
- 新管线事件要同时决定进不进 `_pipeline_dispatch` 与 `_is_stale_turn_event` 的闸内元组。

## 附：勘误与未核实项

- 任务书 §4.6 的 24 条线索全部一致。
- 深读 L334 称 asyncio 分发用 try 版（不阻塞）：源码实证 router 只调阻塞版 `dispatch_pipeline_event`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:879`），`try_` / `should_defer_` 两版 `src/` 内零调用、仅测试引用；深读 L337 亦一致。
- 深读其余 service.py 行号抽查一致；deepwiki 与 `docs/` 未比对，**未核实**。
