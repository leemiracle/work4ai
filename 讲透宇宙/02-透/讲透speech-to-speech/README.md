# 讲透 huggingface/speech-to-speech（HuggingFace speech-to-speech）

> Python 语音到语音级联管线：`s2s_pipeline.py` 把 VAD → STT → LLM → TTS 四段 handler 各放一线程、用带类型的队列与哨兵串起来；`backend_registry.py` 静态登记 26 个后端；`api/openai_realtime/` 另提供 OpenAI Realtime 兼容的 WebSocket / WebRTC 服务（单元池 + 每单元一个发送环 + 抢跑回合 / 取消代际 / 时延账）。
> 本单元锚定 commit `9e2ed1099190a4e4bc8a972b4a3488949ff1b9f6`（提交日 2026-09-30；版本 1.0.0，`pyproject.toml:7`），许可 Apache License 2.0。
> 本地仓 `/usr-data/data2/repos/agent-repos/huggingface/speech-to-speech`。本文档行号锚均指该 commit。
> 维护：speech-asr 线（台账 `/usr-data/data2/aiplus/speech-asr/PROGRESS.md`）；文档层修订完成于 2026-11-30。

## 状态表（2026-11-30）

| 步骤 | 状态 | 规模（盘上实测） | 产物 |
|---|---|---|---|
| DeepWiki | ✅ 52 页，全层级对账终判 TRUE_100（2026-11-17 抓取） | 52 内容页，`wiki_full.md` 581,432 B | `deepwiki/`：55 件 .md = 52 页 + `INDEX.md` + `_coverage-check.md` + `wiki_full.md` |
| understand 图谱 | ✅（2026-11-30 finalize；最省档） | 995 节点 / 1903 边 / 12 层 / 14 步；validator 0 issues；fingerprints 159 文件 | 仓内 `.understand-anything/`（见下） |
| ONBOARDING | ✅ | 127 行 / 8,085 字符（不计空白）/ 137 个行号锚（anchor_verify 全界内） | `onboarding/ONBOARDING.md` |
| explain | ✅ 12 篇 | 合计 46,061 字符（不计空白，单篇 3,734–4,163）；行号锚 384 个，383 个界内、1 个裸锚指向仓外文档属误报（逐锚回源） | `explain/01–12` |
| 文档层锚终验 | ✅ 主会话逐锚回源、修点内联应用 | ONBOARDING 9 处 + explain 06/07/08/12 各 1 处（09/11 为工人自修锚区间） | 核对脚本与输出在 `/usr-data/data2/aiplus/speech-asr/research/_raw/accept-scripts-20261130/` |

- 「最省档」：只做批分析 → merge → finalize → ONBOARDING 1 篇 + explain 12 篇；精简 / 全量档（补边、回炉短摘要、更多 explain）未做，待用户裁决。
- `_coverage-check.md` 里的「结构外页 19 / 覆盖 52/33 (INCOMPLETE)」是假阴性：DeepWiki 目录多轮重组，导航清单只数到二级页；`dw_reconcile_dir.py` 全层级对账终判「结构全层级 52 页 vs 落盘 52 页 / TRUE_100」（该文件内已附终判行）。
- 字数口径：不计空白的字符数（含代码与锚）。explain 卡面 1800–3800，06（4,100）与 12（4,163）超出部分全是验收更正附注。
- DeepWiki 抓取于 2026-11-17，早于本 commit（2026-09-30）之后无新提交，与源码无代差。

## 怎么读

1. `deepwiki/INDEX.md` → 按需读章节页。
2. `onboarding/ONBOARDING.md`：§2 心智模型（四个核心概念）→ §3 代码地图（12 层）→ §4 核心链路走读 → §6 已知坑与断链（全部源码实证）→ §8 学习路径（新人 7 天）。附节列勘误与未核实项，文末有 9 条验收更正。
3. `explain/`：每篇 6 节（角色定位 / 内部结构 / 外部连接 / 数据流 / 设计决策 / 新人提示）+ 附节（勘误与未核实项），行号锚抽讲一到两个核心文件。

| # | explain | 核心文件 |
|---|---|---|
| 01 | 命令行入口与后端注册表 | `src/speech_to_speech/cli.py` + `backend_registry.py` |
| 02 | 参数类 | `arguments_classes/module_arguments.py` + `vad_arguments.py` |
| 03 | 管线装配 | `s2s_pipeline.py` + `baseHandler.py` |
| 04 | 消息契约与哨兵 | `pipeline/messages.py` + `handler_types.py` + `queue_types.py` + `control.py` |
| 05 | VAD 与回合调度 | `VAD/vad_handler.py` + `vad_iterator.py` |
| 06 | 抢跑回合、取消与时延账 | `pipeline/speculative_turns.py` + `cancel_scope.py` + `turn_latency.py` |
| 07 | STT：基类、过期输入过滤与流式协议 | `STT/base_stt_handler.py` + `STT/streaming_handler.py` |
| 08 | LLM：OpenAI 兼容后端与输出处理 | `LLM/base_openai_compatible_language_model.py` + `LLM/lm_output_processor.py` |
| 09 | TTS：可取消的流式合成 | `TTS/openai_compatible_handler.py` |
| 10 | Realtime 服务与运行时配置 | `api/openai_realtime/service.py` + `runtime_config.py` |
| 11 | WebSocket 路由与传输抽象 | `api/openai_realtime/websocket_router.py` + `transports.py` |
| 12 | Response 处理器与生命周期 | `api/openai_realtime/handlers/response.py` + `handlers/base.py` |

## 图谱（仓内 `.understand-anything/`）

- 节点 995 = file 135 / class 119 / function 717 / service 4 / document 17 / config 3。
- 边 1903 = contains 836 / imports 331 / inherits 44 / calls 669 / depends_on 23（边键 source / target / type / direction / weight）。
- 12 层（layered 159，坏引用 0）：工程配置与容器 6 · 项目文档 7 · 入口与后端注册 5 · 管线数据类型与调度 12 · LLM 语言模型 17 · STT 语音识别 16 · TTS 语音合成 10 · VAD 语音端点检测 6 · Realtime API 服务 20 · CLI 参数类 29 · Web 演示 demo 23 · 工具、基准与示例 8。
- tour 14 步（坏引用 0）：01 命令行入口与后端注册表 → … → 14 基准与压测脚本、示例工具。
- 文件：`knowledge-graph.json`（1,058,200 B）· `meta.json`（160 B）· `validate-report.json`（144 B）· `fingerprints.json`（159 文件，370,758 B，可增量）· `NOTES-DIGEST.md`（58 B，几乎为空）· `onboard-input.json`（204,818 B）· `intermediate/`（45 文件，2.95 MB，批中间产物保留未清）· `.understandignore`（561 B）。
- 流程：批分析（`Agent` general-purpose + glm-5.3）→ 补边 / 补建 → NORM 归一化 → merge → LT 闸 → finalize；日志与量具输出在 `/usr-data/data2/aiplus/speech-asr/understand/speech-to-speech/`。
- 仓内 `git status` 另有 `?? deepwiki/`（2026-11-17 轮抓取遗留，非本线产物）。

### 图谱已知局限（最省档未补）

- **inherits 只覆盖已建节点之间**；非显著的可选符号没有建节点；**calls 边候选未补**——查「谁调用谁」以源码 `grep` 为准，图谱看结构与依赖轮廓。
- 批件 part 编号不连续（同一逻辑批的分片序号有跳号），按逻辑批号去重计数才准；merge 日志 `missing part` Warning 4 条为良性。
- 短摘要未回炉；任务书 §6「假边」口径是设计缺陷；document / service / config 节点不带 lineRange 属归一化设计。
- LT（层 / tour 文本）闸后主会话更正 3 处。
- explain 未覆盖的文件：`LLM/language_model.py` / `LLM/chat.py`、`TTS/` 的 qwen3 / kokoro 等本地后端、`LLM/llm_proxy.py` / `audio_client.py`、`api/openai_realtime/webrtc_session.py`、`handlers/` 的 audio / session / conversation、`demo/`、`scripts/`。

## 文档层锚终验修订清单（2026-11-30）

**口径**：锚只判「路径可解析、行号界内、无同名歧义」（pipeline-bin `anchor_verify.py`）；每个锚解析到的整行由 `anchor_dump.py` 导出后主会话逐条回源（裸行号 `Lnnn` / 续锚 `:nnn` 按句意归位——dump 的「接同行最近文件」会把它们归错文件，不计为坏锚）。机器闸 `explain_gate.py`：六节 + 附节齐全、每节锚 ≥1、每篇锚 ≥12 且全界内、文件名集合 = 卡表。已知误报：02 附节的裸 `L1026` 指向深读报告 `research/12` 的行号而非仓内文件，anchor_verify 报 NO_IN_RANGE 属误报。

**修点（工人原稿由主会话内联改，文末留更正记录；工人原记录不改写）**

- ONBOARDING 9 处（见该文末）：§1 后端表锚改 L344–L642 并注明 14/4/8；§4(b) 补续说阈值 192 ms；§4(c) 取消传播顺序改为先 dispatch 后判打断；§5.1 参数类锚改 L34–L56；§5.4 `USAGE_DB_PATH` 锚改 L94、tests 注明递归口径；§6.1 收窄为 api/ 无入站鉴权（仓内 Authorization 头均为出站）；§6.3 补连接建立时的置位来源；§7 WebRTC 501 判定行改 L676–L679；§6 节标题恢复写作卡固定标题。
- explain 06：「删 4 字段」→ `docs/response-latency.md:27-28` 列 5 个；07：「11 个本地后端」→ 11 个直接子类文件含流式类，后端 handler 10 个；08：补注「四个钩子」所指与类内 7 个抽象方法；12：附节原写「深读报告引用 `handlers/response.py` 的 L94-100 / L480-492」不实（深读报告未引这两处；两处本身与源码一致），已改写并补注两张 128 条 LRU 表的位置。
- 工人自修（非主会话改）：09 把 `_resample_to_blocks` 锚区间收到 `:L796`（`np.pad` 补零行，主会话回源确认「末块不足 blocksize 会补零」成立）；11 把音频批锚区间延到 `:L1090`（含 `send_audio_chunk` 真正发送行）。

**逐篇规模与复检**（anchor_verify 全界内 / 不计空白字符 / 主会话验收时 md5 前 12 位）

| 篇 | 锚 | 字符 | md5 | 篇 | 锚 | 字符 | md5 |
|---|---|---|---|---|---|---|---|
| 01 | 52/52 | 3,734 | 410a3ef57eeb | 07 | 22/22 | 3,792 | bda86330b8b5 |
| 02 | 39/40（1 裸锚误报） | 3,799 | a0133d8add95 | 08 | 16/16 | 3,742 | 150c3cea27eb |
| 03 | 23/23 | 3,799 | cb157f2a3108 | 09 | 22/22 | 3,754 | 52c59b3f758b |
| 04 | 41/41 | 3,792 | 577bb892417d | 10 | 22/22 | 3,794 | a5df5b88c7fe |
| 05 | 39/39 | 3,798 | c2fa6866153b | 11 | 17/17 | 3,794 | 3655c57424e0 |
| 06 | 49/49 | 4,100 | 0a0c5b43ce39 | 12 | 41/41 | 4,163 | 723a318f82c7 |

（合计 384 锚 = 上表 12 篇之和；02 的 1 个坏锚是其附节的裸 `L1026`，指深读报告 `research/12` 的行号，非坏锚。md5 为 2026-11-30 21:32 的复核值，工人 21:24 收工后未再变。）

## 源码级要点与勘误（行号实证）

- **管线骨架**：每段 handler 一线程（`BaseHandler.run` 循环取队列 → `should_process_input` 入口闸 → `process()` → 出口闸 `should_emit_output`，`src/speech_to_speech/baseHandler.py:105`、`:135`、`:147`）；硬哨兵 `PIPELINE_END` 是 `bytes`，逐段传播并结束线程（`:125`）；`SESSION_END` 是软控制消息，只重置每会话状态、不停线程（`:31`）。
- **谁最新、谁作废**：`pipeline/speculative_turns.py` 的纯状态对象 + `cancel_scope.py` 的代际（`is_stale` / `discarding`）；STT 基类只在入口 / 出口闸过滤过期输入（`src/speech_to_speech/STT/base_stt_handler.py:29-96`），`speculative_turns is None` 时全放行（`:105-106`）。
- **取消是协作式**：LLM 侧只在事件迭代推进时检查，httpx 阻塞读无法被 `cancel()` 中断，靠 `request_timeout_s` 兜底（`src/speech_to_speech/LLM/base_openai_compatible_language_model.py:1042-1044`）；TTS 侧用独立读线程 + 25 ms 轮询穿透（`src/speech_to_speech/TTS/openai_compatible_handler.py:42-43`）；流式 STT 侧 vLLM 无 clear 事件、只能关连接重连（`src/speech_to_speech/STT/streaming_handler.py:200-203`），一条连接只许一个未决转写，后一轮命令进 `deferred_commands`（`:811-816`）。
- **STT 后端口径**：`grep -rnE "class \w+\(.*BaseSTTHandler" src/` = 11 个直接子类文件 = 10 个后端 handler + 1 个流式类（`StatefulStreamingSTTHandler`，`src/speech_to_speech/STT/streaming_handler.py:928`）；基类被 11 个文件 import。
- **Realtime 路由** `src/speech_to_speech/api/openai_realtime/websocket_router.py`：单元池 + 每单元一个发送环 `_send_loop_for`（`:810-1100`）；常量 6400 字节批 / 10 s 排空 / 180 s 隔离（`:70`、`:75`、`:85`）；池满 `ws.close(code=1008)`（`:563`）；缺 `aiortc` 时 WebRTC 回 501（`:676-681`）；`_clean_unit` 先 `cancel()` 后 `reset()`（`:228`、`:234`）。router 对 `dispatch_pipeline_event` 的 4 处调用（`:364`、`:879`、`:949`、`:961`）全是阻塞版；`src/speech_to_speech/api/openai_realtime/service.py:554` 的 `try_dispatch_pipeline_event` / `:562` 的 `should_defer_pipeline_event` 有定义、仓内零调用。
- **Realtime 服务**：`ConnState` 56 个注解字段（`src/speech_to_speech/api/openai_realtime/service.py:192-308`）；`interrupt_response_enabled` 默认 True（`runtime_config.py:60-77`）；api/ 无入站鉴权（仓内 `Authorization` 头均为出站）。
- **Response 处理器**：响应按需隐式创建、`response.created` 未发出前的输出被 `response_created_pending_key` 屏蔽（`src/speech_to_speech/api/openai_realtime/handlers/response.py:71-90`、`:853`）；两张 128 条 LRU 表（`:140`、`:364`、`:385`）；`_end_response` 清 23 个字段并无条件关轮次（`:102-169`）；带外响应 turn 字段全 None（`:835-837`）。源码内部不一致：`handle_response_create` docstring 称无 `text_prompt_queue` 时返回 `None`（`:759-760`），实际 `if queue:` 只包住 `put`、恒返回 `ResponseCreatedEvent`（`:862-866`）。
- **参数类**：`VADHandlerArguments` 22 个字段（`src/speech_to_speech/arguments_classes/vad_arguments.py:5-131`；深读报告曾写 20 个，已勘误）；TTS 末块不足 `blocksize` 用 `np.pad` 补零（`src/speech_to_speech/TTS/openai_compatible_handler.py:795-796`）。
- 其余见 ONBOARDING §6 与各篇「设计决策 / 新人提示」节。

## 本 README 的更正记录

- 2026-11-30：首版建立。
- 2026-11-30 22:15–22:30（收口复核）：工人 21:24 收工后文档层未再变（13 个文件的 md5 与上表逐一对账一致）；`explain_gate.py` rc=1 仅因 02 附节那个指向仓外文档的裸行号（anchor_verify 误报，见上节「口径」），其余 11 篇全过；本 README `anchor_verify.py` 24/24 全界内。首稿三处更正：数字曾凭印象写（文件字节数等，已按盘上实测改正）；同一句里混用两个文件的续锚（已拆为一句一文件）；硬哨兵 `PIPELINE_END`（`bytes`，逐段传播并结束线程）与软控制消息 `SESSION_END`（只重置每会话状态）曾混淆（已按源码改正，见「源码级要点」首条）。

## 来源

- DeepWiki：`mcp.deepwiki.com` MCP 通道，2026-11-17 抓取，52 页 TRUE_100（全层级对账终判）。
- 图谱：understand-anything 管线（最省档），2026-11-30 finalize。
- ONBOARDING / explain：2026-11-30 由 glm-5.4 无头工人生成（卡 `_workers/cards/S2S-DOCS-*.md`），主会话逐锚回源修订；暂存副本在 `/usr-data/data2/aiplus/speech-asr/understand/speech-to-speech/`。
- 整仓深读报告：`/usr-data/data2/aiplus/speech-asr/research/12-hf-speech-to-speech-DEEP.md`（1,040 行，带行号锚，同一 HEAD）。
