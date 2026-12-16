# 11 · WebSocket 路由与传输抽象——单元池 + 每单元一个发送环，释放路径"排空才归还、排不空就隔离"

基于 commit 9e2ed109、2026-11-30 生成、行号锚均从源码现查。精讲 `src/speech_to_speech/api/openai_realtime/websocket_router.py`（1102 行）与 `src/speech_to_speech/api/openai_realtime/transports.py`（115 行）。

## 角色定位

应用工厂 `create_app`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:501`）加一组模块级函数：自己不持管线状态，`PipelineUnit` 池由 `RealtimeServer` 注入，连接到来认领、断开归还；取消链的执行端全在这里。`transports.py` 把"事件与音频怎么到客户端"抽成四方法 ABC `SessionTransport`（`src/speech_to_speech/api/openai_realtime/transports.py:29`），发送环只认它，WS 与 WebRTC 可换。

## 内部结构

常量 6400 字节批、10 s 排空、180 s 隔离（`src/speech_to_speech/api/openai_realtime/websocket_router.py:70-85`）；过期键判定三函数、`_flush_queue`、`_clean_unit`；代际丢弃 `_generation_is_discardable`；释放 `_release_unit_after_drain`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:286-331`）与 `_release_session`；`_dispatch_client_event`；`create_app` 内 `lifespan`（每单元一个 send task）、`_claim_unit`、路由与 `_send_loop_for`。`transports.py`：`send_ws_event`（关停期静默跳过）、`WebSocketTransport`（`asyncio.Lock` 串行发送）。

## 外部连接

import `fastapi`、`numpy`、`openai.types.realtime`，`aiortc` 可选、模块加载期导入；仓内 `llm_proxy`、`pipeline_unit`、service、`pipeline.{control,events,messages}`。被谁 import（`grep -rn` 限 `src/ demo/ scripts/ tests/`）：`src/speech_to_speech/api/openai_realtime/server.py:9` 取 `create_app`，测试 `tests/openai_realtime/test_websocket_router.py:22` 等四个文件；`transports` 另被 `pipeline_unit.py`、`webrtc_session.py`、`test_webrtc.py` 引用；`demo/`、`scripts/` 无。

## 数据流

① 接入：`_claim_unit` 无 await 间隙占第一个空闲单元，全忙则 `build_error_event` + close 1008；`register` → `_clean_unit` → 发 `session.created` → 0.1 s 轮询 `receive_json` → `_dispatch_client_event`。
② 客户端事件：append/commit 切块后以 `(chunk, rt_cfg)` 投 `input_queue`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:428-437`）；`response.create` 成功即 `cancel_scope.new_response()`，`response.cancel` 有响应才 `cancel()` + 三队列 flush + `handle_response_cancel`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:475-498`）。
③ 发送环 `_send_loop_for`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:810-1100`）：文本事件经 `dispatch_pipeline_event` 后若是 `speech_started` 且允许打断 → `cancel()` + `close_pending_responses` + flush（`src/speech_to_speech/api/openai_realtime/websocket_router.py:883-908`）；`AUDIO_RESPONSE_DONE` 分 cleanup_only / 过期代 / 过期键 / 正常四路，正常路 `finish_response` → `should_listen.set`（`src/speech_to_speech/api/openai_realtime/websocket_router.py:969-1020`）；`SESSION_END` 校验 tag 后 `drained.set()`；音频攒到 6400 字节或遇哨兵即发（`src/speech_to_speech/api/openai_realtime/websocket_router.py:1047-1090`），每轮 `sleep(0.01)`。
④ 释放：`finally` → `_release_session`（关响应、清单元、投带 `session_id` 的 `SESSION_END`）；释放任务 50 ms 轮询、10 s 告警、180 s 未排空则 `unregister` + 隔离，`finally` 无条件 `unit.session = None`；`/v1/pool` 列 idle / active / draining / stuck。

## 设计决策

1. **单元池 + 每单元固定发送环**：连接只换 `unit.session` 快照；代价：池大小即并发上限，满了直接 1008。
2. **排空才归还，排不空隔离而非回收**：转写事件不带会话身份，死 handler 的迟到输出会串进下一个认领者（`src/speech_to_speech/api/openai_realtime/websocket_router.py:76-84`）；代价：坏单元永久缩池，只能靠 `/v1/pool` 的 `stuck` 暴露。
3. **过期输出三道闸**：代际（`_generation_is_discardable`，注释说明为何不能只看 `discarding`，`src/speech_to_speech/api/openai_realtime/websocket_router.py:257-272`）、响应键墓碑 `_response_key_is_obsolete`、`response.created` 屏蔽 `_response_key_output_is_blocked`；代价：单槽 `pending_output_item` + 10 ms 轮询。
4. **清队列时簿记项前插保留**：`_flush_queue` 在 `q.mutex` 下把 `TokenUsageEvent` / `AUDIO_RESPONSE_DONE` / `SESSION_END` 插回队首，取消不丢账、释放不卡死；代价：直接摸 CPython `Queue` 内部结构。
5. **传输接口最小化**：`discard_pending_audio` 在 WS 是空操作，WebRTC 必须真冲轨道缓冲（`src/speech_to_speech/api/openai_realtime/transports.py:47-54`）；代价：`send_audio_chunk` 要带 `service` 进来编码。

## 新人提示

- 缺 `aiortc` 时 `POST /v1/realtime/calls` 回 501（`src/speech_to_speech/api/openai_realtime/websocket_router.py:676-681`）。
- `_clean_unit` 里 `cancel()` 后立刻 `reset()`，新会话代际从头计；`SESSION_END` 带 tag 防旧哨兵冒领新会话的排空。

## 附：勘误与未核实项

- 任务书 §4.7 的 19 条线索与深读报告 15 组 router 行号逐条一致；"`should_listen` 全仓无 `.clear()`"亦一致。
- 隔离路径有测试（`tests/openai_realtime/test_websocket_router.py:1570`）；其余分支覆盖与 deepwiki **未核实**。
