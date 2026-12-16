# speech-to-speech ONBOARDING（新工程师入门指南）

> 基于 commit 9e2ed109 · 2026-11-30 生成 · 行号锚均从源码现查。s2s/=src/speech_to_speech/，rt/=s2s/api/openai_realtime/；裸 Lnnn 指同句最近出现的文件，后续裸文件名同目录，README.md 指仓根。

## 1. 一句话定位

Python 级联全双工语音管线（Silero VAD→STT→LLM→TTS）+ OpenAI Realtime 事件子集服务（WS/WebRTC），26 条可替换后端（s2s/backend_registry.py L344–L642；STT 14 / LLM 4 / TTS 8）。对飞腾 ARM CPU 端侧项目，价值不在移植（硬依赖 torch，pyproject.toml L46–L51），而在管线调度、抢跑回合与取消、Realtime 兼容三层参照。

## 2. 心智模型：四个核心概念

1. **一线程一段、队列相连**：共用 BaseHandler.run（s2s/baseHandler.py L105），八个无界 Queue 串起（s2s/s2s_pipeline.py L512–L519）。
2. **LLM 不由 STT 队列驱动**：TranscriptionNotifier 只投 text_output_queue（s2s/STT/transcription_notifier.py L42）；触发 LLM 的是 asyncio 侧 RealtimeService 投 text_prompt_queue（rt/service.py L727–L741）。
3. **回合 = (turn_id, revision)**：SpeculativeTurnTracker（s2s/pipeline/speculative_turns.py L33）重开即 rev+1，下游以 is_latest_after_reopen_grace（L106）为放行闸。
4. **取消 = 代次 + 丢弃标志**：CancelScope.cancel 代次 +1（s2s/pipeline/cancel_scope.py L31–L33）；LLM 每 token 查 is_stale（s2s/LLM/language_model.py L493–L496）。

图 1 · 线程与队列：

```mermaid
flowchart LR
  subgraph ev["asyncio 线程"]
    RX["接收循环"]
    SVC["RealtimeService"]
    TX["发送循环 → 客户端"]
  end
  subgraph th["管线线程 ×6"]
    V["VAD"] -->|spoken_prompt_queue| S["STT"] -->|stt_output_queue| N["Notifier"]
    G["LLM"] -->|lm_response_queue| P["LMOutputProcessor"] -->|lm_processed_queue| A["TTS"]
  end
  RX -->|recv_audio_chunks_queue| V
  N -->|text_output_queue| TX
  SVC -->|text_prompt_queue| G
  A -->|send_audio_chunks_queue| TX
```

图 2 · serve 请求路径（锚：rt/websocket_router.py）：

```mermaid
flowchart TD
  W["WS/WebRTC → realtime_endpoint L545 → 认领单元"] --> RX["接收循环 L583 → _dispatch_client_event L384"]
  RX -- append --> V["input_queue → VAD → STT → Notifier → 发送循环 L810"]
  V -- TranscriptionCompleted --> GEN["_on_transcription_completed → text_prompt_queue"]
  GEN --> G["LLM → LMOutputProcessor → TTS → encode_audio_chunk → 客户端"]
```

## 3. 代码地图（12 层 layers）

文件数取 onboard-input.json 的 fileCount。

| 层 | 名称 | 文件数 | 职责 | 代表文件（锚） |
|---|---|---|---|---|
| L01 | 工程配置与容器 | 6 | 镜像/编排 | Dockerfile L1、docker-compose.yml L5 |
| L02 | 项目文档 | 7 | 文档 | README.md L382、AGENTS.md L1 |
| L03 | 入口与后端注册 | 5 | CLI/装配 | s2s/s2s_pipeline.py L482、backend_registry.py L344 |
| L04 | 管线数据类型与调度 | 12 | 消息/取消/抢跑 | s2s/pipeline/messages.py L31、cancel_scope.py L24 |
| L05 | LLM | 17 | 后端+分句 | s2s/LLM/language_model.py L166、lm_output_processor.py L133 |
| L06 | STT | 16 | 后端+通知器 | s2s/STT/transcription_notifier.py L42、streaming_handler.py L27 |
| L07 | TTS | 10 | 8 后端 | s2s/TTS/qwen3_tts_handler.py L109、kokoro_handler.py L127 |
| L08 | VAD | 6 | 端点检测 | s2s/VAD/vad_handler.py L62、smart_turn.py L20 |
| L09 | Realtime API | 20 | 协议/服务 | rt/websocket_router.py L545、service.py L311 |
| L10 | CLI 参数类 | 29 | 参数类 | s2s/arguments_classes/module_arguments.py L13、vad_arguments.py L58 |
| L11 | Web demo | 23 | Space+配额 | demo/server.py L60、demo/limiter.py L41 |
| L12 | 工具/基准/示例 | 8 | 工具/基准 | s2s/utils/utils.py L81、scripts/benchmark_stt.py L7 |

## 4. 核心链路走读：一段语音的旅程

(a) 启动：parse_arguments（s2s/s2s_pipeline.py L176）→ _build_pipeline_unit（L482）→ build_pipeline（L595）。延迟点：setup 同步加载——Silero torch.hub.load（s2s/VAD/vad_handler.py L151–L156）、smart turn 下载（smart_turn.py L88–L101）、LLM _load_model。

(b) 一段用户音频：
1. append → 接收循环 wait_for(…,0.1) → _dispatch_client_event → input_queue.put（rt/websocket_router.py L583–L589、L431）。
2. VAD process（s2s/VAD/vad_handler.py L636）判起止（vad_iterator.py L132–L170）；延迟 speech_started：有效语音≥384 ms（续说〔已有重开候选或回合可重开〕时 192 ms，阈值见 _active_speech_min_ms L268–L272）才发（vad_handler.py L678–L712）。
3. 收尾（vad_handler.py L774–L932）：smart turn 等待（L594–L634）、yield VADAudio(final)。
4. Notifier 发 TranscriptionCompletedEvent → _on_transcription_completed（rt/service.py L683）→ text_prompt_queue.put（L741）。
5. LLM process → LMOutputProcessor → TTS → 发送循环丢过期（rt/websocket_router.py L1037）→ encode_audio_chunk（rt/service.py L482–L488）→ response.output_audio.delta。

时延日志：Turn {id} rev={r} latency: stt= llm= tts_ttfa= e2e= vad_decision= hold= smart_turn_status= status=（s2s/pipeline/turn_latency.py L145–L159）。

(c) 抢跑与取消：重开判定 _should_reopen_current_turn（s2s/VAD/vad_handler.py L274）。取消传播：SpeechStartedEvent → 发送循环先 dispatch（rt/websocket_router.py L878–L881）→ on_speech_started 标 cancelled（rt/handlers/audio.py L332–L342）→ 再判打断并 cancel()（rt/websocket_router.py L883–L912、s2s/pipeline/cancel_scope.py L24）；response.cancel → cancel+flush（rt/websocket_router.py L486–L498）；线程侧 should_process_input 按代次丢输入（s2s/baseHandler.py L56–L80）。会话结束投 SESSION_END（rt/websocket_router.py L378）。

## 5. 运行与调试

5.1 三命令（s2s/cli.py L18）：serve 默认 127.0.0.1:8765（s2s/arguments_classes/realtime_server_arguments.py L7），默认后端 parakeet-tdt / responses-api / qwen3（module_arguments.py L34–L56），需连 OpenAI；local = 服务+本机声卡（s2s/s2s_pipeline.py L657–L658）；talk 只起客户端（cli.py L98）。

5.2 安装与外围：缺可选依赖时按提示装 [extra]（s2s/backend_registry.py L187–L216）。容器：Dockerfile 基于 CUDA 镜像、无 CMD（Dockerfile L1），Dockerfile.arm64 同为 CUDA 基底；compose 的 llama 用 ghcr.io/ggml-org/llama.cpp:server-cuda（docker-compose.yml L5–L8）。demo 监听 7860（demo/Dockerfile L19）。基准：scripts/benchmark_{stt,tts}.py（L7）。

5.3 CPU 可跑后端（静态读码）：device 经 resolve_device（s2s/utils/utils.py L81）。允许 cpu：STT faster-whisper（s2s/STT/faster_whisper_handler.py L63–L66）、whisper、parakeet-tdt、qwen3-asr、sense-voice/paraformer；TTS kokoro（s2s/TTS/kokoro_handler.py L127）、pocket（默认 cpu）；LLM transformers（s2s/LLM/language_model.py L843）。默认链卡点：默认 LLM 是远程 API；默认 TTS qwen3 的 torch 后端只允许 cuda（s2s/TTS/qwen3_tts_handler.py L191–L192），ggml 后端自选设备，CPU 需 qwentts-cpp-python==0.3.1+cpu（README.md L177–L179）。

5.4 环境变量全量（grep os.getenv|os.environ 全量）：写——TORCHINDUCTOR_CACHE_DIR（s2s/s2s_pipeline.py L72）、KMP_DUPLICATE_LIB_OK=TRUE（faster-whisper 启动）；读——OPENAI_API_KEY（s2s/LLM/base_openai_compatible_language_model.py L207 等 4 处）、SPEECH_TO_SPEECH_ICE_SERVERS（rt/webrtc_session.py L44）、HF_TOKEN（scripts/ 客户端鉴权）；demo——SERPER_API_KEY / LOAD_BALANCER_URL / SPACE_ID（后二者同有才计量）/ LB_HF_TOKEN / SPEECH_TO_SPEECH_URL / RTC_ICE_SERVERS / STARTUP_GREETING（demo/server.py L60–L118）、UNLIMITED_ORGS / OAUTH_CLIENT_ID / AUTH_DEBUG（demo/auth.py L47–L89）、LIMIT_ANON_SEC / LIMIT_FREE_SEC / RESERVE_CHUNK_SEC / HEARTBEAT_SEC / SESSION_REAP_SEC / USAGE_HASH_SECRET（demo/limiter.py L41–L50）、USAGE_DB_PATH（demo/limiter.py L94）；compose 读 DOCKERFILE（docker-compose.yml L37）。

5.5 日志/文档/测试/许可：--log_level / --log_transcripts；文档 README.md L260/L676、rt/README.md；tests/ 递归 77 个 .py（顶层 56）；Apache-2.0（pyproject.toml L11）、Python ≥3.10（L10）。

## 6. 已知坑与断链（全部源码实证，阅读前必看）

1. **api/ 服务零入站鉴权、无 CORS 中间件**：src/ 下无入站 Authorization 校验与 CORS 处理，仓内出现的 Authorization 头都是向上游/负载均衡器转发的出站头（如 rt/llm_proxy.py L227）；demo 另有 OAuth 配额门，仅 LOAD_BALANCER_URL 与 SPACE_ID 同有时启用（demo/server.py L85–L86）；LLM 代理自述"no authentication and no throttling"（rt/llm_proxy.py L5–L6）。
2. **排障看不到错误正文**：转录日志默认关、log_exception 只打异常类型名（s2s/pipeline/transcript_logging.py L25/L85）。
3. **should_listen 只有 set 无 clear**：_clean_unit 置位后恒通（rt/websocket_router.py L235；连接建立时也调，L579、L714），全仓无 should_listen.clear()，s2s/VAD/vad_handler.py L642 门禁失效。
4. **停机语义**：ThreadManager.stop 不投 PIPELINE_END、线程非 daemon、join 仅 5 s（s2s/utils/thread_manager.py L21–L39）。
5. **--mac-optimal-settings 无平台检查**（s2s/s2s_pipeline.py L245–L248）：Linux 误用到 _load_model 才 ImportError。
6. **speech_pad_ms 三轨默认**：handler 30 / 迭代器 30 / CLI 500（s2s/VAD/vad_handler.py L72、s2s/arguments_classes/vad_arguments.py L58）。
7. **协议是子集**：仅 8 种客户端事件（rt/service.py L96–L103）；README 自述"tested core subset"（README.md L382）。
8. **默认链首启要联网且钉分支**：smart turn 从 HF Hub 下载（s2s/VAD/smart_turn.py L88–L101）。

## 7. 上游与生态

- 依赖（pyproject.toml L27–L68）：torch / torchaudio / transformers、nano-parakeet、faster-qwen3-tts[ggml]、onnxruntime、openai、fastapi / uvicorn / websockets；extras 13 组（L70–L112）。
- HF 关系：Hub 模型 pipecat-ai/smart-turn-v3（s2s/VAD/smart_turn.py L20）。
- 前端 SDK：@openai/agents 0.14.3（demo/package.json L13、README.md L382）。
- compose 镜像：见 5.2。
- Realtime 兼容范围：WS 子协议 realtime（rt/websocket_router.py L549）；WebRTC 需 extra，缺则 501（L676–L679）。
- 许可：Apache-2.0；OmniVoice 权重 CC-BY-NC（README.md L661）。

## 8. 学习路径（新人 7 天）

- D1 跑通 local / talk，读 response.done.metadata。
- D2 s2s/baseHandler.py L56–L164 + 图 1。
- D3 s2s/s2s_pipeline.py L176–L632，跟链 (a)。
- D4 s2s/VAD/vad_handler.py L636–L932，调 --thresh / --min_silence_ms。
- D5 s2s/pipeline/speculative_turns.py、cancel_scope.py，跟链 (c)。
- D6 rt/ 目录。
- D7 挑一个 5.3 的 CPU 后端跑通。

## 附：勘误与未核实项

勘误：①写作卡"坏 handler 永远隔离"——实为排空即回池，仅线程死掉才隔离。②深读报告"Python 3.11–3.14"——pyproject.toml L10 为 >=3.10。③RealtimeServer 代码默认 host 0.0.0.0（rt/server.py L27），CLI 默认 127.0.0.1。④TranscriptionNotifier 不向 LLM 队列产出。

未核实：smart-turn-v3 权重许可；qwentts-cpp-python aarch64 wheel；.github/workflows/ci.yml 矩阵；README 的 HF Space 自述；CPU 后端实际可运行性与性能（仅静态读码）。

验收更正（2026-11-30，主会话回源后内联改）：§1 后端表锚改 L344–L642 并注明 14/4/8；§4(b) 补续说阈值 192 ms；§4(c) 取消传播顺序改为先 dispatch 后判打断；§5.1 参数类锚改 L34–L56；§5.4 USAGE_DB_PATH 锚改 L94、tests 注明递归口径；§6.1 标题与措辞收窄为 api/ 无入站鉴权（仓内 Authorization 头均为出站）；§6.3 补连接建立时的置位来源；§7 WebRTC 501 判定行改 L676–L679；§6 节标题恢复写作卡固定标题。
