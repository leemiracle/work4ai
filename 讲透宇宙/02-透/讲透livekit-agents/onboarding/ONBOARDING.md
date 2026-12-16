# livekit/agents ONBOARDING（新工程师入门指南）

> 基于 commit `18ae234a`（2026-11-24），2026-11-30 生成；行号锚均从源码现查（相对仓根路径:行号）。
> 视角：边缘侧语音选型（飞腾 ARM、无 GPU），本仓不部署，仅作设计参考；图谱与源码不符处以源码为准（附录）。

## 1. 一句话定位

LiveKit 官方 Python 语音 agent 框架 monorepo：核心包把「房间音频→VAD/STT→回合端点→LLM→分句 TTS→播放与转录同步」串成可打断的管线（默认 stt_node→llm_node→tts_node，`livekit-agents/livekit/agents/voice/agent.py:374`）；89 个插件目录按同一组抽象类接云服务；默认捆绑 silero VAD 与本地 EOT。

## 2. 心智模型：三个核心概念

1. **worker/job/JobContext**：AgentServer（`livekit-agents/livekit/agents/worker.py:306`）预热进程池；每个房间任务是一个 job，在子进程/线程跑 entrypoint，拿到 JobContext。
2. **AgentSession 是门面，AgentActivity 是回合引擎**：端点等待、打断、SpeechHandle 优先级队列都在后者。
3. **Pipeline = 可重写 node**（stt→llm→tts）；模型全经抽象基类，插件 import 时注册。

```mermaid
flowchart LR
  S[AgentServer] --> P[ProcPool] --> J[_JobProc._start_job] --> C[JobContext] --> U[entrypoint] --> A[AgentSession] --> V[AgentActivity]
```

```mermaid
flowchart LR
  R[rtc.Room] --> I[音频输入流] --> AR[VAD+STT+EOT] -- on_end_of_turn --> N[stt→llm→tts node] --> F[forward_generation] --> O[音频输出流] --> R
  F -. 文本 .-> Y[TranscriptSync] -. 同步转录 .-> R
  AR -- VAD START --> X[打断检测]
```

## 3. 代码地图（20 层 layers；L17–L20 为 2026-12-01 全量档追加，L01 / L05 / L08 / L16 的文件数同步改）

文件数取自图谱（口径见附录）。

| 层 | 名称 | 文件数 | 职责 | 代表文件 |
|---|---|---|---|---|
| L01 | 工程配置与协作文档 | 12 | 构建 | `makefile:85`、`NOTICE:1` |
| L02 | 包入口与公共类型 | 10 | 入口 | `livekit-agents/livekit/agents/__main__.py:58` |
| L03 | Worker 与作业运行时 | 6 | 作业 | `livekit-agents/livekit/agents/job.py:213`、`livekit-agents/livekit/agents/plugin.py:13` |
| L04 | 命令行与控制台 | 9 | CLI | `livekit-agents/livekit/agents/cli/cli.py:254` |
| L05 | IPC 进程通信 | 18 | 进程池 | `livekit-agents/livekit/agents/ipc/proc_pool.py:32`、`livekit-agents/livekit/agents/ipc/job_proc_lazy_main.py:308` |
| L06 | Inference 网关接入 | 19 | 网关/EOT | `livekit-agents/livekit/agents/inference/vad.py:50`、`livekit-agents/livekit/agents/inference/eot/detector.py:34` |
| L07 | 语音会话引擎 | 19 | 会话 | `livekit-agents/livekit/agents/voice/agent_session.py:393`、`livekit-agents/livekit/agents/voice/turn.py:116` |
| L08 | 语音 I/O 与子能力 | 33 | RoomIO | `livekit-agents/livekit/agents/voice/room_io/room_io.py:44` |
| L09 | LLM 核心与上下文 | 13 | LLM 基类 | `livekit-agents/livekit/agents/llm/utils.py:275`、`livekit-agents/livekit/agents/llm/_strict.py:10` |
| L10 | LLM 供应商格式 | 8 | 厂商报文 | `livekit-agents/livekit/agents/llm/_responses_engine.py:52` |
| L11 | LLM 实时模型与回退 | 11 | 实时 | `livekit-agents/livekit/agents/llm/realtime.py:114` |
| L12 | STT/TTS/VAD 适配 | 15 | 三类基类 | `livekit-agents/livekit/agents/stt/stt.py:170`、`livekit-agents/livekit/agents/tts/tts.py:551` |
| L13 | 文本分词 | 10 | 分句 | `livekit-agents/livekit/agents/tokenize/tokenizer.py:36`、`livekit-agents/livekit/agents/tokenize/token_stream.py:151` |
| L14 | 指标与遥测 | 18 | 遥测 | `livekit-agents/livekit/agents/metrics/base.py:21` |
| L15 | 通用工具库 | 32 | 工具 | `livekit-agents/livekit/agents/utils/audio.py:62` |
| L16 | 实验功能、插件与评测 | 45 | beta/插件 | `livekit-agents/livekit/agents/beta/tools/end_call.py:27`、`livekit-agents/livekit/agents/beta/toolsets/tool_search.py:56` |
| L17 | 供应商插件：LLM / Responses / 实时模型 | 44 | 插件 LLM | `livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:94`、`livekit-plugins/livekit-plugins-google/livekit/plugins/google/realtime/realtime_api.py:250` |
| L18 | 供应商插件：STT / TTS | 48 | 插件 STT/TTS | `livekit-plugins/livekit-plugins-deepgram/livekit/plugins/deepgram/stt.py:83`、`livekit-plugins/livekit-plugins-cartesia/livekit/plugins/cartesia/tts.py:88` |
| L19 | 音频前处理插件：Krisp VIVA 与 silero 资源 | 7 | 降噪 | `livekit-plugins/livekit-plugins-krisp/livekit/plugins/krisp/viva_filter.py:167` |
| L20 | 插件包元数据（README / pyproject） | 26 | 元数据 | `livekit-plugins/livekit-plugins-deepgram/pyproject.toml:31`、`livekit-plugins/livekit-plugins-minimal/README.md:1` |

## 4. 核心链路走读：一段语音会话的旅程

### (a) 启动 → 作业就绪

start → main（`livekit-agents/livekit/agents/__main__.py:97`）→ _run_worker → AgentServer.run（`livekit-agents/livekit/agents/worker.py:550`）建 ProcPool 预热进程；任务到达 → _JobProc._start_job 建 JobContext 跑 entrypoint → session.start(agent, room=ctx.connect())，RoomIO 挂房间输入/输出流。

### (b) 音频 → VAD → 端点 → STT → 回合结束 → LLM → 分句 → TTS → 播放

1. **默认注入**：未传 vad → inference.VAD(model="silero")（`livekit-agents/livekit/agents/voice/agent_session.py:652`）。
2. **VAD/STT 事件**：VAD START 取消端点任务（`livekit-agents/livekit/agents/voice/audio_recognition.py:1525`），END_OF_SPEECH 触发检测（`livekit-agents/livekit/agents/voice/audio_recognition.py:1576`）；STT FINAL 拼入转录并触发检测；interim 仅展示/抢占式生成，不进 chat_ctx。
3. **端点等待**（`livekit-agents/livekit/agents/voice/audio_recognition.py:1624`）：等 min_delay（`livekit-agents/livekit/agents/voice/audio_recognition.py:1673`），turn detector 判"未结束"则改 max_delay（`livekit-agents/livekit/agents/voice/audio_recognition.py:1764`），均自最后说话时刻起算（`livekit-agents/livekit/agents/voice/audio_recognition.py:1891`）；到点回调 on_end_of_turn。
4. **回合提交** _user_turn_completed_impl（`livekit-agents/livekit/agents/voice/agent_activity.py:2948`）：打断当前 speech → 抢占式结果等价则采纳（`livekit-agents/livekit/agents/voice/agent_activity.py:3099`），否则 _generate_reply 跑三 node（`livekit-agents/livekit/agents/voice/agent_activity.py:3126`）。
5. **TTS 与播放**：默认 tts_node 把非流式 TTS 包成 StreamAdapter(text_pacing=False)+blingfire 分句（`livekit-agents/livekit/agents/voice/agent.py:626`）；forward_generation（`livekit-agents/livekit/agents/voice/generation.py:718`）并行转发文本/音频至播放完；TranscriptSynchronizer（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:492`）重估语速，输出同步转录。

**影响延迟的默认值**：

| 项 | 默认与含义 |
|---|---|
| 端点等待 | min_delay/max_delay=0.5/3.0 s（`livekit-agents/livekit/agents/voice/turn.py:138`）；流式 detector 0.3/2.5 s（`livekit-agents/livekit/agents/voice/turn.py:145`）：自最后说话起的最短/兜底等待；dynamic 用 ExpFilter 学习停顿（`livekit-agents/livekit/agents/voice/endpointing.py:76`） |
| 抢占式生成 | 默认 enabled=True、preemptive_tts=False、max_speech_duration=10.0 s、max_retries=3（`livekit-agents/livekit/agents/voice/turn.py:226`）：final 已到但回合未提交时先跑 LLM 不跑 TTS |
| TTS 配速 | 默认关（`livekit-agents/livekit/agents/tts/stream_adapter.py:31`）；开启后 SentenceStreamPacer（`livekit-agents/livekit/agents/tts/stream_pacer.py:19`）按已推送音频时长放行文本 |

### (c) 打断

用户开口 → _interrupt_by_audio_activity（`livekit-agents/livekit/agents/voice/agent_activity.py:2512`）：先 pause()，false_interruption_timeout=2.0 s（`livekit-agents/livekit/agents/voice/turn.py:199`）内无后续语音则恢复，否则 interrupt(source="audio_activity") 并清输出缓冲；可选 AdaptiveInterruptionDetector 走云端判 barge-in。

## 5. 运行与调试

- **CLI**：_dispatch：console→_run_tcp_console（强制线程），start→_run_worker；入口由 get_import_data（`livekit-agents/livekit/agents/cli/discover.py:86`）发现；--dev = 彩色日志+热重载+lk console 接入。
- **环境变量**（核心包全部读取点，{} 为族缩写）：
  - LIVEKIT_{URL,API_KEY,API_SECRET,WORKER_TOKEN,AGENT_NAME,AGENT_NAME_OVERRIDE,AGENT_DEPLOYMENT,AGENT_ID,OBSERVABILITY_URL,REGION_NAME}（`livekit-agents/livekit/agents/worker.py:343`）：连接/身份；HTTPS_PROXY/HTTP_PROXY、PROMETHEUS_MULTIPROC_DIR
  - LIVEKIT_{INFERENCE_URL,INFERENCE_API_KEY,INFERENCE_API_SECRET}（`livekit-agents/livekit/agents/inference/_utils.py:106`）、LIVEKIT_{REMOTE_EOT_URL,DEV_MODE,AGENTS_PRELOAD_LOCAL_INFERENCE}：网关/模式
  - LIVEKIT_{AGENTS_LOOP_BLOCK_WARN_MS,AGENTS_LOOP_BLOCK_ERROR_MS,TELEMETRY_ALLOW_PII,HOSTED_LOGS,HOSTED_LOGS_HANDOFF_FILE,HOSTED_LOGS_JOBS_DIR,HOSTED_LOGS_HANDED_OFF}、OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT、LIVEKIT_LOG_LEVEL（旧 typer CLI `--log-level` 选项的 envvar，`livekit-agents/livekit/agents/cli/_legacy.py:1699`）：观测/托管
  - NUM_CPUS、SSL_CERT_{FILE,DIR}、LK_{DUMP_TTS,OPENAI_DEBUG,KEYTERMS_DEBUG,DUMP_STACK_TRACES,DUMP_DIR}、LIVEKIT_EVALS_VERBOSE：进程/调试
  - OPENAI_{API_KEY,BASE_URL,API_VERSION}、AZURE_OPENAI_{API_KEY,ENDPOINT}：模型
  - LIVEKIT_{SIP_OUTBOUND_TRUNK,SIP_NUMBER}、TWILIO_{ACCOUNT_SID,AUTH_TOKEN}：beta
- **测试**：tests/ 244 个 test_*.py，选项见 `tests/conftest.py:64`/`pyproject.toml:185`；`tests/Makefile:32` 跑 --unit --plugin --evals --docs；根 `makefile:85` 只跑 --unit --audio_eot，无需云账号。
- **检查**：make lint（`makefile:57`）、type-check（`makefile:71`）。
- **许可**：Apache-2.0（`livekit-agents/pyproject.toml:10`）；捆绑模型受 `MODEL_LICENSE:38` 约束（仅限配合本框架使用）；见 `NOTICE:1`。

## 6. 已知坑与断链（全部源码实证，阅读前必看）

1. **无 fork 上下文**（仅 spawn|forkserver，`livekit-agents/livekit/agents/worker.py:266`）；Windows 默认线程执行器（`livekit-agents/livekit/agents/worker.py:133`）。
2. **turn detector 默认可能走云**：dev/Cloud 托管用云端 v1，否则本地 v1-mini（`livekit-agents/livekit/agents/inference/eot/detector.py:61`）；云端失败回退本地。
3. **VAD 静音下限**：流式 detector 要求 min_silence ≥ 0.25 s，否则报错（`livekit-agents/livekit/agents/voice/audio_recognition.py:964`）。
4. **realtime 服务端端点 + allow_interruptions=False 必报错**（`livekit-agents/livekit/agents/voice/agent_activity.py:459`）。
5. **一个 job 只能一个 primary AgentSession 带 record=True**（第二个会话显式传 record 且开着录制会抛 RuntimeError，`livekit-agents/livekit/agents/voice/agent_session.py:980`；未显式传则自动关录制，`livekit-agents/livekit/agents/voice/agent_session.py:985`）；插件只能主线程注册（`livekit-agents/livekit/agents/plugin.py:32`）。
6. **turn_detector 插件 import 即弃用警告**（`livekit-plugins/livekit-plugins-turn-detector/livekit/plugins/turn_detector/__init__.py:35`），改用 inference.TurnDetector。
7. **根 makefile .PHONY 声明 test/test-unit/build 但无定义**（`makefile:1`），只有 unit-tests。
8. AgentSession(mcp_servers=...) 已弃用（`livekit-agents/livekit/agents/voice/agent_session.py:677`），改用 MCPToolset。

## 7. 上游与生态

- **核心依赖**：livekit、livekit-protocol、livekit-local-inference（本地 silero/EOT）、livekit-blingfire（分句）、openai、opentelemetry-*、av、pydantic；Python >=3.10,<3.16（`livekit-agents/pyproject.toml:11`）；py<3.11 时 onnxruntime <1.24（`pyproject.toml:2`）。
- **workspace**：[tool.uv.sources] 在根 `pyproject.toml:14`（87 个 workspace = true：核心包 + 86 插件）；members（`pyproject.toml:104`，节 `pyproject.toml:103`）另含 10 个 examples/*；default-groups（`pyproject.toml:3`）；required-environments 含 linux aarch64（`pyproject.toml:9`）。
- **插件分类**（口径：`livekit-plugins/*/livekit/plugins` 包内定义了继承 STT/TTS/LLM/RealtimeModel/VAD 的类即计入——含经中间基类 / 别名的间接继承；可重叠）：STT 37、TTS 43、LLM 14、RealtimeModel 11、VAD 1（silero，ONNX），五类并集 62；DecisionModel 6；纯 avatar 18；其它 8（非模型的 browser/hamming/krisp/minimal/nltk/turn-detector，加没有 `livekit/plugins` 包的 livekit-blockguard、livekit-durable）；共 89 目录（复算方法与差额见文末「验收更正」）。
- **姊妹仓**：livekit-rtc、livekit-protocol、LiveKit Server。

## 8. 学习路径（新人 7 天）

- **D1** 跑通：make install（`makefile:38`→`makefile:40`），lk dev 任一 examples/。
- **D2** 进程模型：worker.py → proc_pool.py → job_proc_lazy_main.py。
- **D3** 回合与端点（重点）：_on_vad_event/_run_eou_detection + turn.py，调 min/max_delay 看 eou_wait。
- **D4** 打断与生成：_interrupt_by_audio_activity、generation.py、默认 tts_node。
- **D5** 模型抽象与配速：stt.py、tts.py、stream_pacer.py；用 tests/fake_stt.py 跑单测。
- **D6** 插件写法：对照 livekit-plugins-silero 与一个 STT 插件读基类。
- **D7** 边缘选型复盘：列依赖云的环节（turn detector v1、AdaptiveInterruption、各 STT/TTS）与可纯本地项（silero VAD、v1-mini EOT），写替换接口清单。

## 附：勘误与未核实项

**勘误**：
1. 写作卡提示"fork 不可用回退线程"——源码无 fork 选项，回退只经 job_executor_type（`livekit-agents/livekit/agents/ipc/proc_pool.py:218`，`_proc_spawn_task` 内按 THREAD / PROCESS 分派）。
2. inference/turn_detector.py 不存在；TurnDetector 在 inference/eot/detector.py（见 §3 L06）。
3. [tool.uv.sources] 在根 `pyproject.toml:14`，livekit-agents/pyproject.toml 无此表。
4. 根 makefile 无 test/test-unit 目标，只有 unit-tests（`makefile:1`）。
5. 图谱各层 fileCount 为图谱裁剪口径，与目录真实文件数不一致。

**未核实**：
- onboard-input.json fileCount 的统计脚本口径。
- `livekit-agents/livekit/agents/inference/eot/base.py:431` _fallback_to_local 的完整触发矩阵。
- 「纯 avatar 17」里 keyframe 包导出 emotion_tts_node，或应计入 TTS。

**验收更正（2026-11-30，主会话回源后内联改；工人原稿其余不动）**：

1. §6 标题恢复任务卡的固定写法「已知坑与断链（全部源码实证，阅读前必看）」。
2. §7 插件分类改为复算值：LLM 12→14、RealtimeModel 9→11、纯 avatar 17→18、其它 7→8。复算方法＝遍历 `livekit-plugins/*/livekit/plugins/**/*.py` 的 `class X(基类)`，先去掉 `[...]` 泛型再按基类名匹配。差额来自间接继承：baseten / cerebras / groq / sarvam / vlmrun 的 `OpenAILLM` 是 openai 插件 `LLM`（`livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/llm.py:94`，继承 `llm.LLM`）的 import 别名；azure / perplexity / xai 继承 `openai.responses.LLM`（`livekit-plugins/livekit-plugins-openai/livekit/plugins/openai/responses/llm.py:68`）；langchain 的 `LLMAdapter`、google 的 `AIPlatformLLM` 也直接继承 `llm.LLM`；boson-ai / thunderphone 的 RealtimeModel 继承 openai 插件 `realtime/realtime_model.py:22`，后者再继承核心包 `livekit-agents/livekit/agents/llm/_realtime/openai.py:349` 的 `llm.RealtimeModel`。工人原数的口径不可复现，以复算为准。对账：87 个目录含 `livekit/plugins` 包＝并集 62 + 仅 DecisionModel 的 typesafe + 纯 avatar 18 + 非模型 6；再加无插件包的 blockguard、durable 得 89。原「未核实」第 3 条据此销案：keyframe 不定义 TTS 子类，按口径仍是纯 avatar。
3. §5 环境变量清单补 `LIVEKIT_LOG_LEVEL`：它是旧 typer CLI `--log-level` 选项的 envvar（`livekit-agents/livekit/agents/cli/_legacy.py:1699`，另两处 `:1734`、`:1793`），按 `os.getenv` / `os.environ.get` grep 查不到。
4. 精度补锚（断言不变）：§4(b)2 的「VAD START 取消端点任务」在 `_on_vad_event`（`livekit-agents/livekit/agents/voice/audio_recognition.py:1525`），不在 endpointing.py（那里只记时间戳）；「END_OF_SPEECH 触发检测」在 `livekit-agents/livekit/agents/voice/audio_recognition.py:1576`；§4(b)3 的「先等 min_delay、判未结束改 max_delay、自最后说话时刻起算」三处分别见 `livekit-agents/livekit/agents/voice/audio_recognition.py:1673`、`:1764`、`:1891`；其余新增锚见正文（默认 tts_node 的 StreamAdapter、forward_generation、TranscriptSynchronizer、ExpFilter、抢占式默认值并补 max_retries=3、TTS 配速、Windows 线程执行器、primary 会话两处、插件主线程注册、turn_detector 弃用警告）。
5. 勘误①的 `ipc/proc_pool.py:212` 改为 `:218`（THREAD 分支所在行）。
6. 字数 8204（不计空白），超任务卡上限 7500；主会话裁定不再压缩（正确性优先）。

**验收更正（2026-12-01，图谱升全量档后；主会话改）**：

7. §3 代码地图按全量档终图（3237 节点 / 20 层）更新：层标题 16→20；L01 / L05 / L08 / L16 文件数 8→12 / 16→18 / 24→33 / 44→45；追加 L17–L20 四行（文件数 44 / 48 / 7 / 26，20 层合计 403 = 文件级节点数）。其余章节仍按 11-30 最省档图写，未随升档改写。
