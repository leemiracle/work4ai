# 讲透 livekit/agents（livekit/agents）

> Python 实时语音 / 多模态 agent 框架：`AgentServer` 经 LiveKit 房间收发音视频，`AgentSession` / `AgentActivity` 驱动「VAD / STT → LLM → TTS」回合管线，带作业生命周期（JobContext / JobProcess）、IPC 进程池、Inference 网关与 `livekit-plugins/` 插件生态。
> 本单元锚定 commit `18ae234ac583f7876272645cd9f845db2779c415`（提交日 2026-11-24；版本 1.8.13，`livekit-agents/livekit/agents/version.py:15` 的 `__version__`，由 hatchling 动态注入——`livekit-agents/pyproject.toml:7` 是 `dynamic = ["version"]`、`:164-165` 指向该文件），许可 Apache License 2.0。
> 本地仓 `/usr-data/data2/repos/speech-projects/livekit/agents`。本文档行号锚均指该 commit。
> 维护：speech-asr 线（台账 `/usr-data/data2/aiplus/speech-asr/PROGRESS.md`）；文档层修订完成于 2026-11-30；图谱 2026-12-01 由最省档升全量档（本 README 图谱节同日更新；ONBOARDING §3 层表 12-01 20:35 补做升 20 层，其余章节与 explain 正文仍按最省档图写）。

## 状态表（2026-12-01）

| 步骤 | 状态 | 规模（盘上实测） | 产物 |
|---|---|---|---|
| DeepWiki | ✅ 44/44（2026-11-24 抓取） | 44 内容页，`wiki_full.md` 622,779 B | `deepwiki/`：48 件 = 44 页 + `INDEX.md` + `_coverage-check.md` + `_structure.txt` + `wiki_full.md` |
| understand 图谱 | ✅（2026-12-01 finalize；**全量档**＝11-30 最省档 + 12-01 增量升档） | 3237 节点 / 7202 边 / 20 层 / 18 步；validator 0 issues / 0 warnings；fingerprints 403 文件 | 仓内 `.understand-anything/`（见下）；升档台账 `research/_raw/ua-two-repos-20261129/rework-20261130/edge-plan/lk-full-merge-20261201/RUNBOOK.md` |
| ONBOARDING | ✅（§3 已按 20 层更新，2026-12-01） | 148 行 / 12,353 字符（不计空白）/ 122 个行号锚（anchor_verify 全界内） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇 | 合计 45,904 字符（不计空白，单篇 3,669–4,218）；行号锚 479 个，全部界内（逐锚回源） | `explain/01–12` |
| 文档层锚终验 | ✅ 主会话逐锚回源、修点内联应用 | ONBOARDING 6 处 + explain 04（3 处）/ 08 / 11 / 12（3 处）四篇（07 为工人自修行号） | 核对脚本与输出在 `/usr-data/data2/aiplus/speech-asr/research/_raw/accept-scripts-20261130/` |

- 「全量档」（2026-12-01，用户裁决升档）：在 11-30 最省档（批分析 → merge → finalize → ONBOARDING 1 篇 + explain 12 篇）之上做增量——11 个批分析 run（LF01–LF11：10 个供应商插件 99 文件 + 核心新增 11 文件，+715 节点 / +1398 边）→ 严格文件级 imports 解析器补 256 条 imports 边（51 个批件）→ merge（importMap 回补 7 条假边再剪）→ layers +4 / tour +2 → finalize。→ layers +4 / tour +2 → finalize → **回炉**（21:3x：五单元只读语义复核把 715 个新节点全部读过，条目 169 → glm-5.3 三卡改 174 节点、只动 summary → 重 merge / prune / edge_truth → 21:39 重 finalize）。**仍未做**：更多 explain（10 个新入图供应商插件；21:40 两工人在产）；ONBOARDING 只更新了 §3 层表（12-01 20:35 落盘，见更正记录），其余章节未随升档改写。
- 字数口径：不计空白的字符数（含代码与锚）。ONBOARDING 卡面 5500–7500，实际 12,353（文末「验收更正」第 6 条写的 8204 是写该条时的数，之后 §7 插件复算与 12-01 §3 升 20 层又加了字）；explain 卡面 1800–3800，04（4,014）/ 08（3,859）/ 12（4,218）超出部分是验收更正附注。
- DeepWiki 抓取于 2026-11-24（同一 commit 当日），与源码无代差；`_coverage-check.md` 44/44。

## 怎么读

1. `deepwiki/INDEX.md` → 按需读章节页。
2. `onboarding/ONBOARDING.md`：§2 心智模型（三个核心概念）→ §3 代码地图（20 层；L17–L20 为 2026-12-01 全量档追加）→ §4 核心链路走读 → §6 已知坑与断链（全部源码实证）→ §8 学习路径（新人 7 天）。附节列勘误与未核实项，文末有 6 条验收更正 + 12-01 升档 1 条。
3. `explain/`：每篇 6 节（角色定位 / 内部结构 / 外部连接 / 数据流 / 设计决策 / 新人提示）+ 附节（勘误与未核实项），行号锚抽讲一对核心文件。

| # | explain | 核心文件 |
|---|---|---|
| 01 | 入口与 CLI 分派 | `livekit-agents/livekit/agents/__main__.py` + `cli/cli.py` |
| 02 | 作业生命周期 | `livekit-agents/livekit/agents/job.py` |
| 03 | 会话外壳 AgentSession | `livekit-agents/livekit/agents/voice/agent_session.py` |
| 04 | 活动核心 AgentActivity | `livekit-agents/livekit/agents/voice/agent_activity.py` |
| 05 | 房间音频 I/O | `livekit-agents/livekit/agents/voice/io.py` + `voice/room_io/room_io.py` |
| 06 | 识别与回合端点 | `livekit-agents/livekit/agents/voice/audio_recognition.py` + `voice/endpointing.py` |
| 07 | 语音句柄与打断 | `livekit-agents/livekit/agents/voice/speech_handle.py` + `inference/interruption.py` |
| 08 | STT 抽象、分句分词与 TTS 配速 | `livekit-agents/livekit/agents/stt/stt.py` + `tokenize/token_stream.py` + `tts/stream_pacer.py` |
| 09 | 插件：Silero VAD 与 turn-detector | `livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py` + `onnx_model.py` + `livekit-plugins-turn-detector/livekit/plugins/turn_detector/base.py` |
| 10 | LLM 核心与上下文 | `livekit-agents/livekit/agents/llm/llm.py` + `llm/chat_context.py` |
| 11 | OpenAI Realtime 协议引擎（抽讲） | `livekit-agents/livekit/agents/llm/realtime.py` + `llm/_realtime/openai.py` |
| 12 | 转录同步与 IPC 消息编码 | `livekit-agents/livekit/agents/voice/transcription/synchronizer.py` + `ipc/channel.py` + `ipc/proto.py` |

## 图谱（仓内 `.understand-anything/`）

- 节点 3237 = function 2336 / file 364 / class 498 / document 23 / config 16（最省档 2522 + 12-01 增量 715 = function 472 / class 102 / file 110 / document 17 / config 14）。
- 边 7202 = contains 2834 / imports 1742 / calls 2340 / inherits 181 / depends_on 105（边键 source / target / type / direction / weight）。12-01 增量 +1654 = contains 574 / imports 420（批件 164 + 严格解析器补边 256）/ calls 605 / inherits 54 / depends_on 1；最省档的 5548 条无一被删。
- 20 层（layered 403 = 全部 file / document / config 节点，坏引用 0）：工程配置与协作文档 12 · 包入口与公共类型 10 · Worker 与作业运行时 6 · 命令行与控制台 9 · IPC 进程通信 18 · Inference 网关接入 19 · 语音会话引擎 19 · 语音 I/O 与子能力 33 · LLM 核心与上下文 13 · LLM 供应商格式与响应引擎 8 · LLM 实时模型与回退 11 · STT/TTS/VAD 适配 15 · 文本分词 10 · 指标与遥测 18 · 通用工具库 32 · 实验功能、插件与评测 45 · 供应商插件：LLM / Responses / 实时模型 44 · 供应商插件：STT / TTS 48 · 音频前处理插件：Krisp VIVA 与 silero 资源 7 · 插件包元数据（README / pyproject）26。
- tour 18 步（坏引用 0）：01 入口：python -m 与 lk CLI 分派 → … → 16 转录同步、IPC 与遥测 → 17 插件生态总览：供应商插件如何挂到核心抽象 → 18 一个插件的纵切：Deepgram STT 从注册到 RecognizeStream。
- 文件：`knowledge-graph.json`（3,876,139 B）· `meta.json`（160 B）· `validate-report.json`（145 B）· `fingerprints.json`（403 文件，1,152,128 B，可增量）· `NOTES-DIGEST.md`（323 B，1 条）· `onboard-input.json`（348,646 B，12-01 按 20 层重生成）· `intermediate/`（106 文件，10.3 MB，批中间产物保留未清）· `.understandignore`（3873 B）。
- 流程：最省档（11-30）批分析（`Agent` general-purpose + glm-5.3）→ 补边 / 补建 → NORM 归一化 → merge → LT 闸 → finalize；升档（12-01）增量批分析 LF01–LF11（glm-5.3，条目 `speech-asr/understand/livekit-agents/plan-full/`）→ 严格文件级 imports 解析器补边（`tools/edge/imports_file_plan.py` + `edge_apply.py`，台账 `changes-edge-lk.tsv`）→ merge → `postmerge_prune.py` 剪 importMap 回补假边 → LT（glm-5.4）→ finalize；日志与量具输出在 `/usr-data/data2/aiplus/speech-asr/understand/livekit-agents/` 与 `research/_raw/ua-two-repos-20261129/rework-20261130/`。

### 图谱已知局限（2026-12-01 全量档后）

- **inherits / calls 只覆盖已建节点之间**；非显著的可选符号仍无节点（`SpeechHandle.create` / `wait_if_not_interrupted`、`RecognitionUsage`、`token_stream.py` 的 `_is_xml_only`、`stream_pacer.py` 的 `_recv_task`；`SpeechEvent` 已有节点）。核心包（最省档批次）的 calls 候选未回炉补，12-01 只对新增的 574 个符号节点按条目 1:1 发了 calls（+605）。
- 12 个 junk 逻辑批（141 文件：tests / examples / docs 等）未分析；merge 日志 `missing part` Warning 12 条为良性（最省档 8 条 + 全量档片号按 plan 跳号 4 条）。
- imports 边口径：文件级 `imports` 只含模块级 / try / with / if（含 TYPE_CHECKING）作用域的 import，12-01 用严格解析器（`imports_file_plan.py`）补齐 256 条后「扫描集内可解析的文件级 import」闭合（`edge_truth.py` (a) 1742/1742 TRUE）；函数体内延迟 import 按模板属 `depends_on`，严格解析器识别出的 124 条未补，其中 4 条源/目标间无任何边（`ipc/job_proc_lazy_main.py:324`、`llm/_provider_format/google.py:155`、`testing.py:51`、speechmatics `stt.py:989`）；另有 7 条 `src=file` 回退 depends_on 边；1 条 11-30 留下的口径偏差边 `evals/evaluation.py:118 -> inference/llm.py`（import 在 `JudgeGroup.__init__` 体内）未动。扫描器把 stdlib `types` / 第三方 `openai` 包后缀误配的 7 条假 imports 边：11-30 手删，12-01 merge 又回补、由 `postmerge_prune.py` 按 truth-pairs 再剪——**每次 merge 都会回补，merge 后必须再剪**。
- 入图插件 13 / 87（`livekit-plugins/` 下含 `livekit/plugins` 包的目录）：最省档 4（minimal / nltk / silero / turn-detector）+ 12-01 10（openai / google / cartesia / nvidia / deepgram / elevenlabs / ultravox / krisp / speechmatics，silero 另补资源包）；其余 74 个（anthropic / assemblyai / aws / azure / bey / groq / hume 等）未入图。
- 最省档与全量档批件均已回炉（11-30 七卡 48 run 改 219 节点；12-01 三卡 21 批件改 174 节点，验收 `accept_rework.py` 机械比对 + 主会话回源抽验）；12 个 junk 批仍未析；任务书 §6「假边」口径是设计缺陷；document / service / config 节点不带 lineRange 属归一化设计。
- LT（层 / tour 文本）闸后主会话更正：11-30 6 处；12-01 1 处（L17 摘要 `gemini_translation.py` 的类名补为 `GeminiTranslationModel(TranslationModel)`）。
- explain 未覆盖的文件：`worker.py` / `proc_pool`、`inference/*`（除 `interruption.py`）、`tool_context` / mcp、`fallback` / `_strict` / `_provider_format` / `_responses_engine`、`gpt_live` / `duplex_adapter`、`telemetry` / `metrics`；以及 12-01 新入图的 10 个供应商插件（只有 tour 17 / 18 两步带读）。
- 量具口径差（查图时别被误导）：`edge_truth.py` 的 MISSING 检查会把第三方 `openai` 解析成插件 `livekit/plugins/openai/__init__.py`（自动导入根含 `…/livekit/plugins`），5 条假 ADD 已裁定不补；`accept_run.py` C5 在补边后对 LF01 / 03 / 07 / 09 / 11 报「imports 边多出」属预期（LEDGER `accepted` 是补边前状态）。
- 用图谱查「谁调用谁」以源码 `grep` 为准；图谱适合看文件 / 类结构与依赖轮廓。

## 文档层锚终验修订清单（2026-11-30）

**口径**：锚只判「路径可解析、行号界内、无同名歧义」（pipeline-bin `anchor_verify.py`）；每个锚解析到的整行由 `anchor_dump.py` 导出后主会话逐条回源（裸行号 `Lnnn` / 续锚 `:nnn` 按句意归位——dump 的「接同行最近文件」会把它们归错文件，不计为坏锚）。机器闸 `explain_gate.py`：六节 + 附节齐全、每节锚 ≥1、每篇锚 ≥12 且全界内、文件名集合 = 卡表。

**修点（工人原稿由主会话内联改，文末留更正记录；工人原记录不改写）**

- ONBOARDING 6 条（见该文末）：§6 标题恢复固定写法；§7 插件分类复算（LLM 12→14、RealtimeModel 9→11、纯 avatar 17→18、其它 7→8，差额来自间接继承）；§5 补 `LIVEKIT_LOG_LEVEL`；§4 精度补锚；勘误① `proc_pool.py:212`→`:218`；字数裁定不压缩。
- explain：04（3 处文件计数，见该篇附节）；08「配速」段原写「≤300 字」→ 源码 `livekit-agents/livekit/agents/tts/stream_pacer.py:137-144` 是累加到 ≥300 即止、末句可使批次超出；11「新人提示」`process_base_url` 补 `/openai/v1`（非 Azure 分支 `livekit-agents/livekit/agents/llm/_realtime/openai.py:867`）；12 三处——「内部结构」原写字节原语「均大端」不实（`livekit-agents/livekit/agents/ipc/channel.py:99-108` 的 float/double 用 `struct.pack` 原生序），同节 Inference 请求起点补为 proto.py L170，设计决策 3「只挂音频时文本直通」改为「只挂一端时直通、每轮只告警一次」。01 / 02 / 03 / 05 / 06 / 09 / 10 零修点。
- 工人自修与复检（非主会话改）：07 把打断锚 `agent_activity.py` 1987 改为 def 所在行 1986；08 更正行的行号原由主会话写成 `tts/stream_pacer.py` 的 L108–L113（指到了 wakeup 等待段），工人 21:59 续做复检时改为同文件 L137–L144（`livekit-agents/livekit/agents/tts/stream_pacer.py:137`），主会话回源确认后者正确；同次复检保留 08 / 11 的主会话更正行、裁掉 08 的 5 个次要行号引用。

**逐篇规模与复检**（anchor_verify 全界内 / 不计空白字符 / 主会话验收时 md5 前 12 位）

| 篇 | 锚 | 字符 | md5 | 篇 | 锚 | 字符 | md5 |
|---|---|---|---|---|---|---|---|
| 01 | 18/18 | 3,739 | 850edea2dbee | 07 | 52/52 | 3,799 | deab7af600aa |
| 02 | 18/18 | 3,764 | 4783dc157a67 | 08 | 59/59 | 3,859 | 23024cced8ed |
| 03 | 15/15 | 3,797 | 296189c72d66 | 09 | 59/59 | 3,749 | 0e9d5df0a8d1 |
| 04 | 16/16 | 4,014 | 0ca8fa92ae85 | 10 | 68/68 | 3,761 | 84f61f4617d9 |
| 05 | 17/17 | 3,669 | 14494499373a | 11 | 58/58 | 3,746 | ef08d4b4939c |
| 06 | 16/16 | 3,789 | 12aca72229b2 | 12 | 83/83 | 4,218 | 9ea3c2fcf4d0 |

（合计 479 锚 = 上表 12 篇之和；`explain_gate.py` rc=0，字数出区间的 04 / 08 / 12 只报告不拦截。md5 为 2026-11-30 22:11 的复核值，工人 22:02 收工后未再变。）

## 源码级要点与勘误（行号实证）

- 一轮助手发言 = 一个 `SpeechHandle`（三个 Future：scheduled / interrupted / done）；在阻塞工具里 `await speech_handle` 直接 `raise RuntimeError`（`livekit-agents/livekit/agents/voice/speech_handle.py:248`）；错误不入 `_done_fut`（存 `_error`，`_done_fut` 永远 `set_result(None)`，忘调 `exception()` 就吞错）。
- 「打断后还有一句照播」多半是 `allow_interruptions=False` 的排队语音：`AgentActivity.interrupt()` 吞 `RuntimeError`（`livekit-agents/livekit/agents/voice/agent_activity.py:2019-2027`）。打断暂停用计数不用布尔（`speech_handle.py:153-174`）。
- 自适应打断（`inference/interruption.py`，把重叠语音切窗送 LiveKit 推理服务裁「抢话 / 附和」）**生产默认关**（`agent_activity.py:5507-5514`）；常量：16 kHz、最短打断 50 ms、最大窗 3 s、切片间隔 0.1 s、前缀 1 s、推理超时 0.7 s、`max_retry=0`（`interruption.py:51-60`）；阈值皆无则服务端 500（`:875-884`）；`_estimate_probability` 取第 2 高帧分数作报告值（`:1080`）。
- `STT.stream()` 默认 `raise NotImplementedError`（`livekit-agents/livekit/agents/stt/stt.py:330-338`），逼插件显式选「整段 recognize + StreamAdapter」或原生流式；`push_frame` 做采样率一致性校验并按需重采样（`:636-659`）；`_InputChan` 以帧到达时刻打时间戳、重连后 `restart_provider_clock` 防漂移（`:378-439`）。
- `BufferedTokenStream` 的 XML 感知默认关（`livekit-agents/livekit/agents/tokenize/token_stream.py:162-167` 文档：裸 `<` 会卡住流直到 flush）；`push_text` 攒到 `min_ctx_len` 才切、切出 ≥2 段才发首段留尾段做上下文（`:183-232`）。
- TTS 配速 `StreamPacerWrapper`：按已推送音频时长节拍发放，默认剩余 ≤5 s 才发下一批、批累加到 ≥300 字即止、首句立即发、生成中 0.2 s 醒一次（`livekit-agents/livekit/agents/tts/stream_pacer.py:19-20`、`:97-164`）；emitter 已关时 `end_input()` 直接置 `_closing` 不等尾巴（`:70-76`）。
- LLM 重试与上下文：`LLMStream._main_task` 是 `max_retry + 1` 次的重试循环（`livekit-agents/livekit/agents/llm/llm.py:334`）；已向下游发过 chunk 且未开 `retry_on_chunk_sent` 就把错误标为不可重试（`:354`）；TTFT 只认 `has_response()` 的 chunk（`:419-421`）；`CompletionUsage.reasoning_tokens` 已含在 completion_tokens 里、不要再加（`:45-49`）。`ChatContext.truncate` 的 `max_items` 负数直接 `ValueError`、传 0 只留指令（`livekit-agents/livekit/agents/llm/chat_context.py:696-697`）；agent 拿到的是只读视图 `_ReadOnlyChatContext`，变异即 `RuntimeError`（`:1093`），改上下文走 `agent.update_chat_ctx()`（`livekit-agents/livekit/agents/voice/agent.py:250`）。
- OpenAI Realtime：致命错误码白名单（insufficient_quota / credit_balance_exhausted / invalid_api_key / account_deactivated / billing_hard_limit_reached）命中直接 raise 不重连（`livekit-agents/livekit/agents/llm/_realtime/openai.py:293-301`、`:2492-2496`）；`process_base_url` 只替换首个 `http`，非 Azure 时路径为空 / `/v1` / `/openai` / `/openai/v1` 才补 `/realtime`（`:851-852`、`:867-868`）；重连 = 全量重放，未决 `generate_reply` 一律 `set_exception`（`:1047-1052`）；`session(turn_detection_disabled=True)` 把本会话 `turn_detection` 置 None（`:914-917`）。
- IPC 与配速：长度前缀与整型大端、float/double 用 `struct.pack` 原生序（`livekit-agents/livekit/agents/ipc/channel.py:99-108`）；`write_long` 无符号、`write_int` 有符号（`:83-88`、`:115-120`）；`InferenceResponse` 用 `has_data` 布尔区分「空数据」与「无数据」（`livekit-agents/livekit/agents/ipc/proto.py:201`）。`TranscriptSynchronizer` 按音节配速、词前后各睡 delay/2（`livekit-agents/livekit/agents/voice/transcription/synchronizer.py:439`、`:445-449`），两端都挂上才启用（`:580`）。
- 其余见 ONBOARDING §6 与各篇「设计决策 / 新人提示」节。

## 本 README 的更正记录

- 2026-11-30：首版建立。
- 2026-11-30 22:15–22:30（收口复核）：工人 22:02 正常收工（235 轮）后，07 / 08 / 11 三篇在 21:59 被工人重写，主会话按锚集 diff 重验——07 仅把打断锚 1987 改为 1986；08 裁掉 5 个次要行号、保留主会话更正行；11 保留更正行；12 全量回源修 3 处（float/double 原生序 / Inference 请求起点 `livekit-agents/livekit/agents/ipc/proto.py:170` / 决策 3 措辞）。两仓 `explain_gate.py`：lk rc=0；s2s rc=1 仅因 02 的裸 L1026 指向仓外文档（anchor_verify 假坏，不计）。本 README 的行号锚经 `anchor_dump.py` 导出逐条回源，`anchor_verify.py` 全界内（30 个）。
- 2026-11-30 22:15–22:30（勘误 L4）：首版照 s2s README 的句式写成「版本 1.0.0，`livekit-agents/pyproject.toml:7`」，回源发现该行是 `dynamic = ["version"]`；真实版本 1.8.13 见 `livekit-agents/livekit/agents/version.py:15`（提交 9ce5a1e15，2026-11-18），已改。ONBOARDING / explain 未引用该错锚。
- 2026-12-01 14:2x（图谱升全量档）：状态表 / 图谱节 / 局限节按 finalize 终态重写（3237n / 7202e / 20 层 / 18 步；数字由脚本现算：节点按 type 计数、边按 (source,target,type) 多重集对差、层节点数 Counter）；ONBOARDING §3 层表 L01 / L05 / L08 / L16 文件数改 12 / 18 / 33 / 45 并追加 L17–L20。**勘误旧局限节**：首版「`interruption.py` 零 calls 边」不实——最省档图（11-30 备份）里该文件已有 17 条出 / 11 条入 calls 边，已删该例。
- 2026-12-01 20:3x（勘误上条 + 补做）：上条写「ONBOARDING §3 层表 … 追加 L17–L20」时，盘上的 ONBOARDING.md 仍是 11-30 版（md5 15b01d960963，§3 标题仍 16 层、暂存与归档副本皆然）——那次改动没有落盘。20:35 由主会话按终图 `layers` 现算补做：层标题 16→20，L01 / L05 / L08 / L16 文件数 8→12 / 16→18 / 24→33 / 44→45，追加 L17–L20 四行（44 / 48 / 7 / 26，合计 403 = 文件级节点数），代表文件锚逐条回源；anchor_verify 122/122，148 行 / 12,353 字符，md5 344d1b1f5b5b，归档副本同步。同次核出：LF01–LF11 的 715 个新节点未做语义复核与回炉（11-30 的 RW 七卡只覆盖最省档 48 run），列入「仍未做」。
- 2026-12-01 21:4x（回炉 + 重 finalize）：上条「仍未做」的回炉已补——五单元只读语义复核（F1–F5，715 节点全读；条目 必修 18 / 小修 39 / 措辞 72 / 可选 40，notes 在 `research/_raw/ua-two-repos-20261129/rework-20261130/notes/F*.note.txt`）→ 三张回炉卡（glm-5.3；21 批件 174 节点只改 summary，tags 0 处；备份 `backup/batch-*.json`、明细 `changes-batch-*.tsv`）→ 重 merge（3237n / 7209e）→ prune 剪同一组 7 条回补假边（7202e）→ edge_truth 与 13:54 逐行相同（须带同一组 91 个 `--src`，否则根集不同出假差异）→ 21:39 重 finalize（validate 0/0；`knowledge-graph.json` md5 `893f2abbca29`）。守恒账：节点集 / 边多重集与回炉前全等，仅 174 节点摘要变。

## 来源

- DeepWiki：`mcp.deepwiki.com` MCP 通道，2026-11-24 抓取，44/44。
- 图谱：understand-anything 管线，2026-11-30 最省档 finalize + 2026-12-01 全量档增量 finalize（同一 commit `18ae234a`）。
- ONBOARDING / explain：2026-11-30 由 glm-5.4 无头工人生成（卡 `_workers/cards/LK-DOCS-*.md`），主会话逐锚回源修订；暂存副本在 `/usr-data/data2/aiplus/speech-asr/understand/livekit-agents/`。
