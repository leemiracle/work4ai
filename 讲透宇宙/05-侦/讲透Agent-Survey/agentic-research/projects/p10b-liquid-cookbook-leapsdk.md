# Liquid4All 应用与端侧三仓深读:cookbook · LeapSDK-Examples · liquid-audio

> 组卡 p10b。状态:已完成(0-10 全节 + 未覆盖清单 + 网络调用披露)。

## 0. 头部

**一句话定位**:Liquid AI(Liquid4All)组织里三个「应用与端侧」仓——`cookbook` 是 LFM 模型的示例/教程/微调大本营(内含重点桌面 agent `localcowork`),`LeapSDK-Examples` 是端侧 SDK 示例(重点 `LeapKoogAgent` 用 Koog 框架把 LFM 接成 Android agent),`liquid-audio` 是 speech-to-speech 音频模型的训练/推理代码库;三者共同回答一个问题:**小模型(1B-24B)怎么在端侧做成能调工具的 agent**。

**版本口径**(本会话 `git log -1` 实测):
- `cookbook` @ `458b34a`,2026-11-16 23:06:38 -0500,171 commits,1,492 受管文件
- `LeapSDK-Examples` @ `e2f8874`,2026-05-14 23:17:08 +0200,90 commits,521 受管文件
- `liquid-audio` @ `19e6584`,2026-06-05 12:49:06 +0900,14 commits,78 受管文件

**核实图例**:✅ 源码核实(本会话 Read / `grep -n` 实测)/ ⚠️ README 自述且与源码大体一致 / ❌ README 或旧说法与源码不符 / ❓ 本地无法核实。

**短名 → 全路径对照**:

| 短名 | 全路径 |
|---|---|
| `cookbook` | `/usr-data/data2/repos/agent-repos/Liquid4All/cookbook` |
| `LeapSDK-Examples` | `/usr-data/data2/repos/agent-repos/Liquid4All/LeapSDK-Examples` |
| `liquid-audio` | `/usr-data/data2/repos/agent-repos/Liquid4All/liquid-audio` |
| localcowork | `cookbook/examples/localcowork` |
| LeapKoogAgent | `LeapSDK-Examples/Android/LeapKoogAgent` |

**与任务书的实测出入**(以实测为准):① 任务书称 localcowork 架构决策文档 8 篇,实测 `docs/architecture-decisions/` 有 **10 篇**(001-010,多出 009-dual-model-orchestrator、010-rag-prefilter-benchmark-analysis);② 任务书称 cookbook 仓根无 LICENSE(实测属实,`git ls-files` 仓根确无 LICENSE/NOTICE),**但 `examples/localcowork/LICENSE` 存在且为 MIT**(`cookbook/examples/localcowork/README.md:270-272` 亦自述 MIT)——「cookbook 无许可」需精确表述为「仓根无许可,localcowork 子目录自带 MIT」;③ mcp-servers 目录实测 16 个 = 15 个 server 目录 + `_shared`(README:69 自述 14 servers,README 表格未列 `system-settings`,见 §3);④ localcowork README 实测 272 行与任务书一致。

## 1. 生态总览

### 1.1 五仓分工

Liquid4All 的应用与端侧生态由五个仓构成(本卡深读其中三个;训练侧两仓归另一张卡,此处只画位置):

| 仓 | 定位 | 一句话 |
|---|---|---|
| **cookbook** | 示例与教程总集 | 30 个 examples 目录(29 个示例 + 1 个共享层 android-common)+ 25 个微调 notebook + 5 个能力指南,覆盖桌面/浏览器/移动三端(根 `README.md:14`) |
| **LeapSDK-Examples** | 端侧 SDK 示例 | Android/iOS/macOS/Web 四端调用 LEAP Edge SDK 的 18 个 app 目录(Android 9 / iOS 6 / macOS 2 / Web 1;cookbook 根 README 的桌面/浏览器/移动端三表合计外链其中 15 个),目标「让 SLM 部署像调云端 API 一样容易」(cookbook `README.md:60` 引述) |
| **liquid-audio** | 语音模型 | LFM2.5-Audio 系 speech-to-speech 模型的推理 + 全参数微调代码(moshi 仅 vendor 其 Mimi tokenizer,见 §7) |
| liquid-finetune | 微调框架(另卡) | cookbook 的 satellite-vlm / wildfire-prevention 示例直接指它做 LFM2.5-VL-450M 微调(`README.md:116-117`) |
| antidoom | 偏好数据工具(另卡) | 「消除 doom loop」的 FTPO(final token preference optimization)管线,cookbook 的 `antidoom_with_trl` notebook 消费它(`README.md:102`) |

三仓之间的引用关系:cookbook 的移动端示例表直接外链到 LeapSDK-Examples 的 app(`README.md:66-72`);cookbook 的 voice-assistant 示例又指回 liquid-audio PyPI 包(`README.md:121`「Fine-tune LFM2.5-Audio-1.5B ... using liquid-audio」)。**cookbook 是入口与总目录,另外两仓是它引用的能力底座**。

### 1.2 LFM 模型族取证表(只从本三仓代码与 README 取证)

| 模型名 | 出现位置(锚) | 用途 |
|---|---|---|
| LFM2-24B-A2B | cookbook `README.md:39`;localcowork `_models/config.yaml`(模型注释)+ orchestrator.rs 全文 | localcowork 主力 planner;**MoE** |
| LFM2.5-1.2B-Router-FT | localcowork `_models/config.yaml` 条目+注释 | 双模型架构的微调 router(LoRA r=64) |
| LFM2.5-1.2B-Instruct | localcowork `_models/config.yaml`(router 底模信息) | router 微调底模;8084 端口对照条目 |
| LFM2.5-24B | localcowork `_models/config.yaml`(注释「production target (not yet released)」) | 未发布的生产目标模型,pythonic 工具格式 |
| LFM2.5-VL-1.6B | localcowork `_models/config.yaml`(8081 vision 条目);cookbook `README.md:52` | localcowork OCR 主引擎;浏览器视频字幕 |
| LFM2-1.2B-Tool | cookbook `README.md:38`;localcowork `_models/config.yaml`(8083 legacy) | audio-car-cockpit 的文本/工具半边;localcowork 遗留条目 |
| LFM2.5-Audio-1.5B | cookbook `README.md:36/38/51/54/67/121` | ASR / TTS / 语音助手全线;voice-assistant 微调对象;liquid-audio 主模型 |
| LFM2.5-1.2B-Thinking | cookbook `README.md:37` | flight-search-assistant 工具调用 |
| LFM2-350M | cookbook `README.md:40` | home-assistant 微调起点 |
| LFM3-1.7B | cookbook `README.md:92-95` | 微调四件套(SFT/CPT/DPO/GRPO)的默认对象 |
| LFM3-VL-2B | cookbook `README.md:110/111/115` | 收据抽取 SFT、公式转 LaTeX GRPO、风机叶片巡检 |
| LFM3-Audio-2B | cookbook `README.md:119-120` | 语音命令→函数调用 SFT、新音色 TTS SFT |
| LFM3-Omni-2B | cookbook `README.md:123-124` | 语音智能家居命令 SFT、医学影像语音问答 SFT |
| LFM2.5-VL-450M | cookbook `README.md:116-117` | 卫星影像 VQA / 野火检测(leap-finetune 线) |
| LFM2.5-VL-3B | cookbook `README.md:114` | CPPE-5 目标检测 SFT(Halo) |
| LFM2-VL-3B | cookbook `README.md:35` | invoice-parser 发票结构化 |
| LFM2.5-8B-A1B | cookbook `README.md:100` | **MoE**,Halo 双路专家并行 SFT |
| LFM2-8B-A1B | cookbook `README.md:190`(社区项目行) | 社区终端 agent(非官方示例) |
| d1-3B | cookbook `README.md:107-108`;`README.md:55`(road-decider) | **决策模型**(intent 分类,非生成) |
| LFM2.5-Encoder | cookbook `README.md:126` | 编码器,长文档多标签分类 |
| LFM2-1.2B / 2.6B-Longevity | cookbook `README.md:138` | 临床/甲基化/蛋白质组学衰老数据解读 |
| LFM2(泛指) | cookbook `README.md:50`(HF Space LFM2-WebGPU) | 浏览器工具调用 |

**架构细节披露程度**:本三仓里唯一一处模型内部结构披露是 localcowork `_models/config.yaml` 的 LFM2-24B-A2B 注释——「24B total, 2.3B active, 64 experts top-4, 40 layers (1:3 attn:conv ratio)」;其余模型在仓内只作为名字与权重引用,不涉及架构。想看 LFM2 卷积注意力混合的结构性描述需去上游论文/文档(不在本三仓,❓ 本地无法核实)。

### 1.3 一条主线

把模型表竖着看,就能看出 Liquid 的端侧叙事:**一条「能力模态 × 参数档位」的矩阵在往 agent 收敛**——LFM2 世代先有 350M/1.2B/2.6B 文本与 VL/Audio 分体模型;LFM2.5 世代补齐 Thinking、Encoder、450M VL、Router 微调与 8B-A1B/24B-A2B 两个 MoE;LFM3 世代(1.7B 文本、2B VL/Audio/Omni)开始强调 omni 统一模态与工具调用微调(`README.md:87`「We recommend fine-tuning LFM3 for your specific use case」)。agent 相关的示例几乎每个世代都有:LFM2 世代是 AndroidAgent/browser-control(GRPO),LFM2.5 世代是 localcowork(双模型)与 flight-search-assistant(Thinking 工具调用),LFM3 世代是 GRPO-for-tool-calling notebook(108 工具选对,`README.md:95`)。

## 2. cookbook 画像

**体量与版本**:HEAD `458b34a`(2026-11-16),171 个提交,1,492 个受管文件,约 130 MB(机械盘)。一级结构(`git ls-files` 实测):`examples/` 1,454 · `finetuning/` 28 · `guides/` 5 · `assets/` 1 + 根 README 220 行 + `.pre-commit-config.yaml` / `.gitmodules` / `.gitignore`。

**目录地图**(examples 下 30 个目录 = 29 个示例目录 + 1 个共享层,合计 1,454 文件;按形态分组、组内按受管文件数排列):

- **桌面/CLI(10)**:localcowork 523、telco-triage-ios 249(实为 iOS 移动,README 归在 iOS 表)、home-assistant 46、meeting-intelligence-agent 27、local-coding-assistant 25、invoice-parser 20、audio-transcription-cli 22、audio-car-cockpit 20、flight-search-assistant 11、meeting-summarization 9。
- **浏览器/WebGPU(5)**:browser-control 37(BrowserGym 上的 GRPO 训练流水线,Python 训练脚本 + 浏览器环境,未列入根 README 示例表)、hand-voice-racer 11、road-decider 18(游戏)、vl-webgpu-demo 4、audio-webgpu-demo 1。
- **移动(9+共享层)**:AndroidAgent 68、ShareAI 45、car-maker-identification 45、wildfire-prevention 44、SloganApp 39、VLMExample 38、RecipeGenerator 37、voice-assistant 35、leap-slogan-example-ios 1、android-common 23(多示例共享的 Android 模块)。
- **微调配套示例(4)**:wind-turbine-inspection 14、satellite-vlm 9、lfm-encoder-classification 13、lfm2-english-to-korean 6。
- **未列入根 README 示例表(1)**:voice-chat 14(第三方贡献,2025-11-29 PR #7 进入主干,作者 Pau Labarta Bajo;LFM2-Audio-1.5B 语音对话,模型包在 Modal serverless GPU 上,`examples/voice-chat/README.md:5`)。

根 README 的示例表只外链其中 16 个 examples 目录(Desktop 6 / Browser 4 / iOS 表 1 / Fine-Tuning 5),其余 13 个示例目录不在表里(含 AndroidAgent、ShareAI、SloganApp、VLMExample、RecipeGenerator 等——README 的同名条目外链的是 LeapSDK-Examples 仓,见下文「两个结构性事实」②)。
- **`finetuning/`**:25 个 notebook + `scripts/unsloth-sft-lfm2.5.py` + 两个维护脚本(`clean_notebooks.sh`/`remove_widget_metadata.py`)。**`guides/`**:5 个能力指南 notebook(LFM3-VL/Audio/Omni capabilities、LFM2.5-VL 图像理解、Longevity)。

**两个结构性事实**:①`.gitmodules` 登记了 **5 个 llama.cpp 子模块**(SloganApp / VLMExample / RecipeGenerator / ShareAI / AndroidAgent 各嵌一份 `examples/<名>/llama.cpp`)——移动端示例是「app 源码 + llama.cpp 源码整体进仓」的形态,不是预编译 SDK;②cookbook 根 README 的移动端表格多数直接外链到 LeapSDK-Examples 仓(`README.md:66-72`),即「移动端示例其实住在隔壁仓」。

**成熟度信号**:

- **无 CI**:`git ls-files` 里没有任何 `.github/` 或 workflows 文件(grep exit 1,全仓静态判断);唯一的自动化是 `.pre-commit-config.yaml` 一个 hook——提交 notebook 时跑 `remove_widget_metadata.py` 清理 widget 元数据。
- **测试分布极不均匀**(按路径含 test/bench 计,`git ls-files` 实测;**命中数不等于测试数**,见本条末):localcowork 523 文件中 194 个(37%,其中 mcp-servers 96 + 仓级 `tests/` 83 在测试目录下,五层测试体系见 §3.7)> home-assistant 46 中 23 > telco-triage-ios 249 中 27 > meeting-intelligence-agent 27 中 8 > local-coding-assistant 25 中 3 > voice-assistant 35 中 2 > AndroidAgent 68 中 1、browser-control 37 中 1。命中数要逐个看:home-assistant 的 23 个全在 `benchmark/`(19 个结果 md + 跑分脚本与 2 个数据集脚本,零测试);meeting-intelligence-agent 的 8 个、local-coding-assistant 的 3 个同样全是 `benchmark/`;browser-control 那 1 个是 `media/click_test.gif` 图片;telco-triage-ios 的 27 个里有 20 个 `*Tests.swift` + 5 个 Fixtures(另 2 个是名字带 Test 的业务源码);voice-assistant 2 个是真测试(`tests/test_parser.py`、`scripts/smoke_test_pytorch.py`),AndroidAgent 1 个(`WeatherToolsTest.kt`),android-common 4 个(androidTest + test 两套)。**只有 localcowork 和 telco-triage-ios 是「工程」级测试密度,多数示例是 demo 级**。
- 社区运营重:README 里 Third-Party Apps 3 条、Community Projects 约 20 条、Technical Deep Dives 7 场录播(`README.md:195-207`,2025-11 至 2026-06),贡献流程就是「PR 加个链接」(`README.md:211-213`)——这是一个社区展示仓的形态,不是产品仓。

**许可缺失(法律风险,如实写出)**:cookbook 仓根**没有 LICENSE / NOTICE 文件**(`ls -a | grep -i -E "license|notice"` 无输出;GitHub API license 字段 null)。含义:默认版权保留(all rights reserved),他人无授权复制/修改/再分发——对想拿示例去改的工程师是实际障碍;2,798 stars 的社区影响力与「无许可可合法复用」形成落差。唯一例外是 `examples/localcowork/LICENSE` 存在且为 MIT(§0 已列)——即**仓整体无许可,但最重要的单个示例自带 MIT**,像是先写了仓级 README 再补了局部许可的演进痕迹(静态判断)。

## 3. localcowork 深读(重点之一)

### 3.1 架构与模块依赖

localcowork 是一个 **Tauri 2.0 桌面应用**:Rust 后端(`src-tauri/src/`)+ React/TS 前端(`src/`)+ 15 个 MCP server 子进程(`mcp-servers/`,stdio JSON-RPC)。README 自述的分层(`cookbook/examples/localcowork/README.md:59-70`):Presentation(Tauri+React)→ Agent Core(Rust:ConversationManager / ToolRouter / MCP Client / Orchestrator / ToolPreFilter / Audit)→ Inference(OpenAI 兼容 API @ localhost)→ MCP Servers。

模块依赖方向(静态判断,依据 `use` 链):

```
commands/chat.rs (3221 行,IPC 入口 + 单模型 agent loop)
  ├→ agent_core::orchestrator (双模型管线,可选)
  │     ├→ plan_parser / plan_templates (计划解析与模板)
  │     ├→ tool_prefilter (RAG 工具预筛)
  │     └→ inference::client + mcp_client::client
  ├→ agent_core::conversation (历史/预算) → agent_core::database (SQLite)
  ├→ agent_core::permissions (PermissionStore)
  ├→ inference::client → streaming / tool_call_parser / config
  └→ mcp_client (client/registry/lifecycle/discovery/transport) ─stdio→ 子进程 servers
agent_core::tool_router (ToolRouter:验证→确认→执行→审计→undo)
  ——已实现、有完整单测;ToolRouter 本体未被 chat.rs 构造调用,chat.rs 只借用其两个辅助函数(见 3.3)
```

选 Tauri 而非 Electron 的理由(ADR-001):**整机要塞一个约 14 GB 的本地模型**,Tauri shell 约 20 MB 常驻 vs Electron 100+ MB,且 capability 权限模型与「每个 MCP server 只授予它需要的路径/API」天然对齐(`cookbook/examples/localcowork/docs/architecture-decisions/001-tauri-over-electron.md:16-30`)。ADR-002 定了双语言分工:IO 型 server 用 TypeScript、ML 型用 Python,决定因素是依赖可用性(Whisper/PaddleOCR/sentence-transformers 只有成熟 Python 绑定);两侧共享 `_shared/ts/mcp-base.ts` 与 `_shared/py/mcp_base.py` 同构基类(`cookbook/examples/localcowork/mcp-servers/_shared/`)。

MCP server 数量存在三种口径:README:69 说「14 servers, 75 tools (8 TypeScript + 6 Python)」且表格列了 14 个;实测 `git ls-files` 有 **15 个 server 目录 + `_shared`**(多出的 `system-settings` 未进 README 表格);ADR-002 写作时是「13 servers (8 TS + 5 Py)」。数字随时间漂移,以实测 15 为准(⚠️ README 自述且与源码大体一致)。

### 3.2 agent loop:两条路径

**路径 A:单模型循环**(`src-tauri/src/commands/chat.rs:1648` `for round in 0..MAX_TOOL_ROUNDS`,上限 10 轮,`chat.rs:215`)。一轮做什么:

1. **Token 预算闸门**:`budget.remaining < MIN_ROUND_TOKEN_BUDGET`(1500 tokens)则直接 break,防上下文溢出(`chat.rs:1649-1667`;1500 ≈ 模型响应 500 + 工具结果 1000,ADR-006 Layer 1)。
2. **流式调用模型**:`chat_completion_stream(messages, tools, tool_turn_sampling)`——工具轮用低温采样(tool_temperature 0.1 vs 对话 0.7,`_models/config.yaml` 的 `lfm2-24b-a2b` 条目;ADR-008 Layer 3)。流式超时 180s(非流式 30s),注释明说 18+ 消息上下文首 token 慢、30s 会被静默截断成「空响应」假象(`src-tauri/src/inference/client.rs:30-37`)。
3. **空响应处理**(0 文本 + 0 工具调用):计数 `empty_response_count`,`≥ MAX_EMPTY_RETRIES`(2)强制 summary;否则注入 nudge 消息(「You returned an empty response... call the appropriate tool now」)再 continue——注释强调重发相同上下文只会复现同样的停滞(`chat.rs:1756-1798`)。
4. **纯文本响应 = 停止条件**:模型返回文本而无工具调用即任务完成、信任模型判断退出循环。`chat.rs:1804-1824` 注释直言这是「the same pattern as Claude Code: model produces text → loop ends. If the user wants more, they say "continue."」,并记录了教训:此前用启发式(`is_incomplete_response` / `has_unverified_completion` / `is_deflection_response`)二次猜测模型,害大于利——一个 324 字符的合法系统摘要因含 "let me know" 被 FM-3 检测器误判,把模型逼进无意义的连环工具调用。这三个函数仍留在 `agent_core/response_analysis.rs`(有单测覆盖)但 loop 已不再调用(`chat.rs:12-15` 注释钉版)。
5. **两段式工具选择(two-pass)**:`ToolSelectionPhase::Categories` 首轮只给约 15 个类目元工具(约 1,500 tokens),模型选类目后展开为真实工具(`chat.rs:1830-1925`);类目「调用」不执行,只声明能力域。门槛 `TWO_PASS_MIN_TOOLS = 30`(`chat.rs:55-60`):LFM2-24B-A2B 在 ≤21 工具时会被类目元工具搞糊涂(回文本不调工具),67+ 工具全量约 8,670 tokens 时 two-pass 每轮省约 7,170 tokens 才划算。
6. **工具执行与四重防呆**:①重复调用拦截——同 `(工具名, 参数)` 签名直接跳过执行,以 tool result 形式回灌「You already called ... Summarize those results now」(`chat.rs:2169-2217`);②连续错误轮——全轮工具失败 ≥2 次注入纠正提示(带 `ToolRegistry::resolve()` 的建议工具名,`chat.rs:2342-2381`);③单工具熔断——同一工具失败 ≥3 次把它从工具定义里移除并注入硬停提示(`chat.rs:2383-2409`);④结果截断——`MAX_TOOL_RESULT_CHARS = 6,000`(`chat.rs:272`),约 2,143 tokens ≈ 对话预算 10%,防单个 OCR 大结果吃光上下文(ADR-007 Fix 3/4)。另有 `audit.*` 工具的 `session_id` 由 harness 自动注入覆盖——模型常幻觉出 `"SESSION_ID_FROM_CURRENT_CONTEXT"` 之类的占位值(`chat.rs:1978-1994`)。

工具调用从模型输出解析的路径:`inference/tool_call_parser.rs`(1,077 行)按配置归一三种格式——`native_json`(OpenAI 标准,Qwen/GPT)、`pythonic`(LFM2.5 的 `Tool: … / Arguments: …` 文本)、`bracket`(LFM2-24B-A2B 的 `[server.tool(args)]` 或 `<|tool_call_start|>…<|tool_call_end|>`,`tool_call_parser.rs:1-26`、`config.rs:19-25`)。即:**工具调用是「模型原生格式 + 客户端解析归一」的混合**——不是纯提示词约定(模型确实有原生 bracket 工具语法),但 bracket→JSON 的归一和畸形 JSON 修复(`repair_malformed_tool_call_json`,`client.rs:17`)都由 harness 承担。模型不可用时的兜底是三级 fallback chain:`lfm2-24b-a2b → qwen3-30b-moe → static_response`(硬编码「model unavailable」消息,`_models/config.yaml` 尾部、`chat.rs:1729-1735`)。

**路径 B:双模型 orchestrator**(`agent_core/orchestrator.rs`,ADR-009),**默认关闭**(`config.yaml` `orchestrator.enabled: false`,注释:「With 20 curated tools, single-model loop is faster. Enable for 67+ tools」)。三阶段:

- **Phase 0 模板匹配**:`plan_templates.rs:try_template_match` 用关键词组打分(≥3 组命中)直接返回预置 StepPlan(UC-1 收据对账 4 步 / UC-4 下载分诊 5 步 / UC-7 合同副驾 3 步),跳过 planner 省 2-3s(`plan_templates.rs:18-60`)。
- **Phase 1 Plan**:planner(LFM2-24B-A2B)输出 bracket 格式计划(`[plan.add_step(step=1, server="filesystem", description="…")]`…`[plan.done()]`),最多 10 步、温度 0.1、带最近 6 轮历史(`orchestrator.rs:363-440, 443-504`)。选 bracket 不选 JSON 的原因是实测 **JSON 输出 94% 解析失败率**(`orchestrator.rs:361-362`)。欠分解检查(F11):用户消息含复合信号("and then"、"scan…create a task"、SSN+API key 等词对)但计划只有 1 步 → 用更强的分解指令重规划一次,新计划步数更多才采纳(`orchestrator.rs:506-564`)。
- **Phase 2 Execute**:每步给 router(微调过的 LFM2.5-1.2B-Router)**干净的单轮 prompt,零历史零累积**——设计依据是 session-031 基准:1.2B 模型单步准确 78%,带多轮历史的多步链完成率崩到 8%,「参数量限制,提示工程救不了」(ADR-009 Context 节)。候选工具由 `adaptive_filter` 组成:planner 提示的 server 的全部工具打底,RAG 相似度填满到 K=15(`orchestrator.rs:598-644`)。RAG 预筛(`tool_prefilter.rs`)的 embedding 来自 **router 模型自己的 `/embeddings` 端点**——工具以 `"name: description"` 文本嵌入、mean-pool + L2 归一、余弦排序取 top-K(`tool_prefilter.rs:66-149`);ADR-010 坦承拿 chat 模型当 embedding 模型是「hack that works surprisingly well」(K=15 命中率 87%)。router 的 system prompt 是**编号文本工具清单**而非 OpenAI `tools` 参数——因为微调训练数据就是这个格式,发 JSON 参数会被 llama-server 的 chat template 重排成 1.2B 没见过的样子,工具调用率直接归零(`orchestrator.rs:568-596`)。每步最多重试 `step_retries`(3)次,重试 prompt 附 bracket 格式示例(`orchestrator.rs:1076-1093`)。
- **参数覆盖(F6,本仓最精彩的一段)**:1.2B router「选工具 100% 但参数是从训练数据里背出来的」——会返回 `~/Documents/example.txt` 这种示例路径而不是用户消息里的真实路径。harness 的对策:`construct_args_from_context` 按 MCP schema 的参数名从步骤描述里正则提取(path/title/due 三类,含反引号路径、绝对路径、"Downloads folder" 同义目录、星期几与 ISO 日期),`merge_args` 合并时**路径类键永远用 context 提取值覆盖**,非路径键只在 router 值命中 `is_placeholder_value`(示例路径、schema 字面量如 "Due date (ISO 8601)"、空串等)时才覆盖(`orchestrator.rs:719-1011`)。重试全耗尽后还有最后兜底(I2):响应文本恰好只提到一个候选工具名就硬构造调用(`orchestrator.rs:646-675`)。
- **Phase 3 Synthesize**:planner 流式生成用户可见总结,提示词含防捏造约束「NEVER fabricate results」(`orchestrator.rs:1406-1412`);失败则退化为「步骤: 描述 → 工具 → 结果」列表拼接(`orchestrator.rs:322-337`)。
- **回退条件**:`fell_back=true` 的来源有三处——plan 失败(`orchestrator.rs:132-139`)、工具索引构建失败(`orchestrator.rs:204-211`)、关键步失败(后续步骤描述引用了失败步骤,`orchestrator.rs:303-311`);chat.rs 侧还有第四条回退路径 F3(不置该标志、直接落回单模型循环):orchestrator「成功」但零工具被调用(`chat.rs:1578-1593`)。

**两段式工具选择的分工小结**:候选由 planner 的 server 提示 + embedding 相似度(信号 = 工具描述文本与步骤描述的余弦相似度)给出,最终选择交给微调 router 模型;单模型路径下则是 two-pass 类目 → 真实工具的两级漏斗,选择全部由同一个模型完成。

### 3.3 权限与人在回路

README 自述「The confirmation system (ToolRouter, PermissionStore, frontend ConfirmationDialog) is built but not yet wired into the agent loop. Today, tools execute immediately after the model selects them」(`README.md:95`)——**这句与当前源码不符(❌)**:

- `agent_core/tool_router.rs` 的 `ToolRouter::dispatch_single`(validate → confirm → execute → audit → undo 全生命周期,`tool_router.rs:106-245`)**确实未被接线**——`ToolRouter` 只在 `agent_core/mod.rs:34` 被 `pub use` 转出、全仓零构造,`commands/chat.rs:19` 只从该模块 import 了两个辅助函数(`generate_preview, is_destructive_action`),`chat.rs:455` 的注释也写着「future ToolRouter integration」;
- 但 `chat.rs:1996-2167` 有一套**内联实现的、真正在跑的确认流**:`list_directory`/`read_file` 两个 builtin 只读工具永不确认(`chat.rs:2000`);MCP 工具按 registry 的 `confirmation_required` 元数据判定,**未知工具默认要确认**(`registry.rs:73-78`,fail-safe);需要确认时经 oneshot channel `emit("confirmation-request")` 给前端并**阻塞 agent loop 等用户响应**(`chat.rs:2047-2058`)。

确认的粒度与后果(均 ✅ 源码核实):**工具级、非参数级**;用户五种响应——`Rejected`(审计记 `RejectedByUser`,以 tool result 形式告知模型「Tool 'X' was rejected by the user」并计入错误数,`chat.rs:2059-2137`)、`Confirmed`(仅本次)、`ConfirmedForSession`(会话内免确认,`clear_session()` 失效)、`ConfirmedAlways`(持久化到平台数据目录 `permissions.json`,临时文件+rename 原子写,`permissions.rs:210-245`)、`EditedAndConfirmed{new_arguments}`(**参数级修改**,用户改完参数再执行,`chat.rs:2152-2157`)。`PermissionStore` 就是三档授权的存储(`permissions.rs:1-9`)。destructive 判定是**工具名白名单**(`delete_file/delete_collection/delete_task/send_draft`,`tool_router.rs:389-395`);`generate_preview` 为 write/move/delete/copy/create/send 等工具生成人类可读预览(如 `Move: {src} → {dst}`,`tool_router.rs:412-485`)。`docs/patterns/human-in-the-loop.md` 把全量工具分成非破坏(立即执行)/可变更(预览+确认)/破坏性(类型确认+undo)三类并画了 mermaid 时序图。

**静态判断的安全缺口**:双模型 orchestrator 的工具执行走 `mcp.call_tool` 直通,**完全绕过确认流**(`orchestrator.rs:1161-1163, 1241-1242`)——单模型路径有 HITL、双模型路径没有,而双模型恰恰是给 67+ 工具的大表面场景用的。

每次执行(含拒绝)都写 SQLite `audit_log` 表(`chat.rs:2230-2259`),audit server 的 `get_tool_log`/`generate_audit_report`/`export_audit_pdf` 消费它——这就是 README:9「every tool execution is logged to a local audit trail」的落地。

### 3.4 模型抽象与推理后端

ADR-003 定下「Agent Core 只通过 OpenAI 兼容 chat completions API 说话」——换模型 = 改 `_models/config.yaml`,不改代码。`config.yaml` 实测登记 **16 个模型条目**:LFM 家族 6 个(lfm2-24b-a2b 主力 / lfm25-24b 生产目标 / lfm25-vl 视觉 OCR(8081 端口)/ lfm25-1.2b-router-ft(8082)/ lfm25-1.2b-instruct(8084)/ lfm2-1.2b-tool legacy(8083))+ 对照组 10 个(GPT-OSS-20B dev proxy、Qwen3 家族 4 个、Mistral-Small-24B、Gemma3-27B、Phi-4-mini、Llama3.2-3B、Qwen2.5-32B)。runtime 三种:llama_cpp、ollama、mlx(macOS only),各配 health_check 与启动超时(`config.yaml` `runtimes:` 节)。

config.yaml 注释披露的模型与微调细节(✅ 配置文件原文):LFM2-24B-A2B =「24B total, 2.3B active, 64 experts top-4, 40 layers (1:3 attn:conv ratio)」;LFM2.5-1.2B-Router-FT V2 = LoRA r=64/alpha=128、4,314 训练样本、覆盖 83 工具/15 servers、**GPT-4o 教师数据**、eval token accuracy 93.0% / live 83.7%、底模 LFM2.5-1.2B-Instruct(base 成绩 0.880 agent score、BFCLv3 49.12);bracket 训练格式带特殊 token `<|tool_call_start|>[fn(params)]<|tool_call_end|>`。微调脚本在 `scripts/`(fine-tune-router.py / fine-tune-lora.py / fine-tune-grpo.py / generate_training_data_v2.py 等,`git ls-files examples/localcowork/scripts` 实测 15 个)。

上下文窗口管理(`agent_core/tokens.rs` + `conversation.rs`):字符启发式双比率——散文 3.2 chars/token(故意高估,低估会静默溢出)、JSON 2.8 chars/token,消息 overhead 4 tokens、每工具调用 overhead 10 tokens(`tokens.rs:19-32`);这是 ADR-006 Layer 2 的落地(原 4.0 比率导致约 25% 低估、eviction 永不触发)。`model_download.rs` 提供流式下载 + SHA-256 校验 + 进度事件;`ollama.rs` 提供 Ollama 模型列表/状态/pull(限定 `http://localhost:11434`,`ollama.rs:11`)。

### 3.5 会话与状态

`ConversationManager`(conversation.rs,841 行)管理 SQLite 持久化历史 + 上下文预算:默认 32,768 tokens 窗口(`conversation.rs:24`)。预算公式 = 窗口 −(system prompt 实测值 + **工具定义实测值**(ADR-007 Fix 1:序列化真实工具定义来估,废掉 2,000 的静态常数)+ 输出预留 + 安全缓冲)− 已累积对话 tokens(`conversation.rs:260-278`)。**截断即驱逐式摘要**:remaining 低于阈值时删掉完整明细窗口之外的最老消息,把被删消息摘要成一行行 `summarize_turn` 追加进 session summary(收集工具调用里出现过的文件路径),summary 超过 `MAX_SUMMARY_TOKENS` 就截头加 `[earlier context omitted]`;重建消息时 summary 前置进 system prompt(`conversation.rs:280-372`)。ADR-006 Layer 1 要求**循环中驱逐**(每轮工具执行后 `evict_if_needed`,而不是循环前一次),并解释了为何不用固定轮数上限:批处理 10 个文件合法需要 15+ 轮,大结果 5 轮就溢出——mid-loop eviction 按实际内容大小自适应。多会话按 `session_id` 隔离(消息表与审计表都带该列),前端经 `commands/session.rs` 列出/加载/删除会话并查询预算快照(`session.rs:15-37`)。

### 3.6 十篇架构决策文档(ADR-001 至 010)

| ADR | 问题 | 决定(一句话) | 回源码核对 |
|---|---|---|---|
| 001 tauri-over-electron | 桌面壳选型,14GB 模型下内存零头都重要 | Tauri 2.0 + Rust(shell ~20MB vs 100+MB;capability 权限模型贴合 MCP 沙箱) | ✅ `src-tauri/` 全 Rust 落地 |
| 002 mcp-server-language-selection | 15 个子进程 server 用什么语言 | TS 8 个(IO 型)+ Py 5-6 个(ML 型),判据=依赖可用性;`_shared` 双基类同构 | ✅ `_shared/ts/mcp-base.ts` + `_shared/py/mcp_base.py` 实测存在;server 数从 13→14→15 漂移 |
| 003 model-abstraction-layer | 多后端不改代码 | 只走 OpenAI 兼容 API;模型差异收敛到 client 配置;LFM2.5 pythonic 调用在 client 归一 | ✅ `config.rs:19-25` ToolCallFormat 三值枚举 + `tool_call_parser.rs` 三格式解析 |
| 004 ocr-engine | OCR 走传统引擎还是本地视觉模型 | LFM Vision 为主、Tesseract 兜底、弃 PaddleOCR(省 ~500MB 依赖);结构化抽取由模型直接出 JSON,废掉 OCR→text→regex 链 | ✅ README:80「LFM Vision primary, Tesseract fallback」与 config.yaml `lfm25-vl` 条目(vision 能力、独立 8081 端口)一致 |
| 005 mcp-init-protocol-alignment | 8 个 TS server 全部 `-32601 Unknown method: initialize` 启动失败 | TS 基类对齐 request-response 握手(删掉主动推 string id 的 `sendInitialize`);用 `zod-to-json-schema` 换掉返回 `{type:'object'}` 的 stub——stub 时代 LLM 拿不到任何参数信息,只能瞎编 | ✅ 协议在 `_shared/ts/`(本卡未逐行核 `mcp-base.ts`,标注未核实);效果链在 `registry.rs` 的真实 params_schema 消费(orchestrator.rs:735-747) |
| 006 agent-loop-reliability | 4 失败模式:上下文无限涨/乐观 token 估计/强制 summary 捏造/无行为策略 | 三层:mid-loop eviction + 1500 token 预算闸 + 防捏造 summary 约束;双比率 token 估计;系统提示加 4 条行为规则(顺序处理/不重复调用/进度跟踪/真实性) | ✅ 全部对应 chat.rs:1649-1667 / tokens.rs:19-26 / chat.rs 系统提示构建(`chat.rs:144` 起) |
| 007 agent-loop-hardening | 又 5 模式:静态工具预算/HTTP 500 致死/32KB 单结果/无截断/预算盲 | 动态实测工具定义预算;HTTP 500 列入可重试(本地模型 server 的 500 多为模型生成畸形 JSON,瞬态);结果 6,000 字符封顶 + 截断提示 | ✅ `conversation.rs:106-120` setter / `chat.rs:272` 常数 / `client.rs` is_retriable(ADR 引「Files Changed」) |
| 008 tool-calling-optimization | 6 失败模式(2 结构 4 语义),先微调还是先省钱 | **先不上微调**:4 层免费优化(GBNF 语法约束/few-shot/工具轮低温/评估 Qwen3-30B-A3B),accuracy <85% 才微调;toolshim 备选演化成 009 | ✅ tool_temperature 0.1 在 config.yaml;`force_json_response: false  # Enable after live testing`(Layer 1 仍未默认开,诚实标注) |
| 009 dual-model-orchestrator | 1.2B 模型单步 78%→多步 8%,参数量天花板 | planner(24B)分解 + router(1.2B 微调)逐步单轮执行 + planner 综合;A/B:双模型消除 5 种行为病理、快 2.5 倍;4+ 步受 planner 欠分解限制;**LFM-only**(bracket 硬编码三处),非 LFM 模型禁用 | ✅ orchestrator.rs 全文与 ADR 描述逐点吻合;默认 `enabled: false` |
| 010 rag-prefilter-benchmark | 67 工具全量喂 1.2B 只有 36% 准确率 | embedding 预筛 K=15:68%,加提示工程(对比式工具描述/防拒答/同义词增强/宽松 bracket 解析)到 78%;K=15 是覆盖率(87%)与误选率的平衡点;file-operations 反而从 80% 回退到 53.3%(词汇多样被过滤器误伤) | ✅ `tool_prefilter.rs` 是其 Rust 移植(头注释:「Ported from TypeScript benchmark-lfm.ts lines 270-414」) |

ADR 的写法本身是个可移植资产:每篇固定「Status / Context(带失败模式编号 FM-N 与 agent.log 行号证据)/ Decision / Rationale(每个「为什么不做 X」都有反证)/ Trade-offs / Consequences(正/负/风险三列)」,且 008→009 有显式演化链(「Update (2026-02-15): This approach was validated and evolved into ADR-009」)。

### 3.7 测试、Benchmarks 与 Known Limitations

测试分五层(README:218-232 自述 853 个全过、无需活模型;结构实测对应):①TS server 单测(每个 server `tests/*.test.ts`);②Python server pytest;③integration UC-1 到 UC-10 十个端到端场景(`tests/integration/uc1_receipt_reconciliation.test.ts` 等 10 个 + `tests/fixtures/` 下 shared / uc1 / uc2 / uc3 / uc4 / uc8 / uc9 七组 20 个夹具文件,uc5-uc7 无夹具);④`tests/model-behavior`——**180 条 prompt→工具定义**(`definitions/{tool-selection,multi-step,edge-cases}.json` + `benchmark-lfm.ts`/`benchmark-multi-step.ts`/`benchmark-orchestrator.ts`/`benchmark-quality.ts` 跑分器);⑤`cargo test` 357 个 Rust 测试(agent_core 各文件内联 `#[cfg(test)]`,orchestrator.rs 单测覆盖 F6 参数覆盖与 F11 分解检查的每个分支,orchestrator.rs:1474-1997)。另有 `tests/cross-platform/`(含 `ci-template.yml`,README 未宣称接了真 CI——**各示例均无 GitHub Actions 配置**,静态判断)。

Benchmarks 一节(README:99-114)的证据形态:**报告文档 + 可跑脚本**,没有入库的原始结果数据——`docs/model-analysis/` 下 10 篇报告 md + 1 个 README(lfm2-24b-a2b-benchmark / tool-calling-benchmark-results / quality-benchmark-results / dual-model-orchestrator-performance / fine-tuning-results / qwen3-30b-a3b-tool-calling / gpt-oss-20b / accuracy-improvement-roadmap / project-learnings-and-recommendations / ollama-demo-prompts)+ `scripts/benchmark-{lfm2-24b,finetuned,demo}.sh`。README 主表:6 模型 × 67 工具(Apple M4 Max),LFM2-24B-A2B 80% 准确率 @390ms、多步链完成 26%;Gemma3-27B 91% @24,088ms;结论句「Every model we tested fails at cross-server transitions. That's the universal barrier」(README:112)。

**Known Limitations 原话照录**(README:262-268):

> - **1-2 step workflows are reliable.** 4+ step chains degrade as conversation history grows -- multi-step completion is 26% across all tools. The curated 20-tool demo set is selected for proven chain participation.
> - **Batch operations process partial results** -- the model may handle 2 items from a set of 10. Iteration prompting is a known gap.
> - **Cross-server transitions are the universal barrier.** Every model tested fails at these. UX is designed around human confirmation to compensate.

三句限制与 3.3 的发现对读有一个隐藏矛盾:「UX is designed around human confirmation to compensate」——但如前述,双模型路径绕过确认、README 自己也说确认「not yet wired」,补偿性 UX 在当前代码里只覆盖单模型路径(❌ 口径不一,静态判断)。

## 4. 其他 agent 相关示例

cookbook 里除 localcowork 外还有七个 agent 相关示例,完整度差异极大——从 20 行 README 的 demo 到 249 文件的准产品架构。按 agent 机制含量排序:

### 4.1 home-assistant —— 最小完整 agent loop 教材

46 文件。一个 Python Web 应用:`app/agent.py`(258 行)实现教科书式工具循环——OpenAI SDK 双后端(`http://localhost:8080/v1` 的 llama.cpp 或 gpt-4o-mini 对照,`agent.py:12-18`),6 个工具操作内存里的模拟家庭状态(`app/tools/handlers.py:4-89`:toggle_lights / set_thermostat / lock_door / get_device_status / set_scene / intent_unclear)。三个值得抄的细节:①**`intent_unclear` 把「听不懂」工具化**——系统提示明确要求歧义/跑题/缺目标/不支持设备四种情况「Call intent_unclear (never plain text)」(`agent.py:27-31`),不明确意图成为一等工具调用而非自由文本;②**重复调用防护**——`seen_calls` 集合按 `(工具名, 排序后参数)` 去重,撞重复直接 break 进收尾(`agent.py:120,149-157`);③**强制收尾**——`max_iter=5` 耗尽或死循环时用 `tool_choice="none"` 让模型总结刚才做了什么(`agent.py:240-252`)。它还有 LFM2 文本格式工具调用的双格式解析器:先试 `<|tool_call_start|>…<|tool_call_end|>` 内的 JSON,失败再用 `ast.parse` 解析 Python 函数记号 `[toggle_lights(room="kitchen", state="on")]`(`agent.py:35-79`)——与 localcowork 的 bracket/pythonic 两格式同族。配套 `benchmark/`(`benchmark/results/` 19 个结果 md——18 个带时间戳 + 汇总 `results.md`,对比 LFM2-350M vs LFM2.5-1.2B vs gpt-4o-mini;另有 `run.py` / `tasks.py` 与 `datasets/` 下 2 个脚本)+ `finetune/`(leap-finetune 风格 config)。仓内有 CLAUDE.md(AI 协作开发元资产)。

### 4.2 AndroidAgent —— LeapKoogAgent 的直连前身

68 文件(+ 5 份 llama.cpp 子模块之一 + `android-common/` 23 文件共享运行时)。包名 `ai.liquid.koogleapsdk` 与 LeapSDK-Examples 的 LeapKoogAgent **完全相同**,agents/{calculator,weather,common} 目录结构也一致——静态判断这是同一示例的两个世代:**本仓版本用自研 llama.cpp 绑定,LeapSDK-Examples 版本换用 Koog 框架+LeapSDK**(对照详见 §6.4)。核心抽象极简:`Tool<Args, Result>` 抽象类三要素(name/description/parameters JSON schema)+ `parametersSchema` DSL(`agents/common/Tool.kt:15-41`);`Agent.kt`(100 行)就是完整工具循环——OpenAI 形状的 `tool_calls` JSON、`maxIterations` 上限、无工具调用即答、**工具执行异常作为 result 文本回传让模型重试**(`Agent.kt:80-89`)。模型 LFM2.5-1.2B-Instruct Q5_K_M,经 `NativeAgentModel`(android-common 共享运行时,`LlamaChat.kt:3-11`);README 强调共享运行时做模型文件 SHA-256 校验、断点续传、跨屏幕旋转保留模型、串行化原生队列防推理竞态(`README.md:18-20`)。

### 4.3 browser-control —— GRPO 教学流水线

37 文件。LFM2-350M 在 BrowserGym(经 OpenEnv,跑成 HF Space 的 Docker 容器)上用 TRL `GRPOTrainer` 学 MiniWoB `click-test` 任务。**拿什么做微调**:策略=LFM2-350M(全量 FT 与 LoRA 两套 config);**环境**=BrowserGym 的 OpenEnv 封装,观察取 **accessibility tree 文本**(截 2,000 字符,非截图,`fine_tune.py:163-167`);动作=响应里第一个「像函数调用」的行(含括号即认,兜底 `noop()`,`fine_tune.py:173-182`);**奖励**=环境稀疏奖励三值化——成功 1.0 / 失败 0.0 / 中间透传(`fine_tune.py:134-140`),训练数据集是「同一个 goal 字符串复制 dataset_size 份」(`fine_tune.py:242`)。基础设施三件套:GRPOTrainer 与 vLLM 同 GPU 共置、BrowserGym 容器 CPU、全跑在 Modal serverless GPU(A100)上(`fine_tune.py:209-220`)。`evaluate.py` 用 HF transformers 本地跑 10 episodes,硬编码评测已发布 checkpoint `Paulescu/LFM2-350M-browsergym-20251224-013119`(`evaluate.py:14`)。README:150 有一处笔误「LFM2-300M」(模型实为 350M,⚠️)。README 论证「为什么 RL 不 SFT」值得一读:多解任务凑演示数据不现实,RL 还能学会走错后回退(`README.md:51-66`)。

### 4.4 meeting-intelligence-agent 与 local-coding-assistant —— 同构双生子

两仓文件树近乎同构(`src/<名>/{agent,context,tools,config,main,server}.py` + `llm/{base,llama_client}.py` + `benchmark/`),是同一套骨架的两个实例化;差别在 meeting 版有 `data/`(样例转录 + 团队名录)无 `tasks/`,coding 版有 `tasks/create_mvp/`(plan.md / task.md)无 `data/`。**meeting-intelligence-agent**(27 文件):读会议转录→抽 action items→查本地团队名录→建任务→存摘要→草拟邮件,5 个工具(read_transcript / lookup_team_member / create_task / save_summary / send_email,`README.md:12-19` mermaid 图),llama.cpp `llama-server` + LFM2-24B-A2B-GGUF Q4_0(`README.md:71`),benchmark 结果 JSON 在仓(4 模型:LFM2.5-1.2B-Thinking / LFM2-8B-A1B / LFM2.5-1.2B-Instruct / LFM2-24B-A2B,全 Q4_0)。**local-coding-assistant**(25 文件):自我定位「Claude Code 的镜像素描」——四工具 read_file / write_file / list_directory / run_bash(`README.md:17-24`)、模型无关循环、CLI 界面(`README.md:3-5`);比 meeting 版多一个 `llm/anthropic_client.py`,默认后端 anthropic + `claude-sonnet-4-6`(`README.md:57-58`)——**这是本卡读到的示例里唯一默认走付费云 API 的示例**(其余示例未逐一证无),llama_client 路线才是本地档。两仓都带 `MEETING_INTELLIGENCE.md`(同一份文档双贴,示 AI 协作开发痕迹)。

### 4.5 telco-triage-ios —— 反生成式 agent 范本

249 文件,cookbook 第二大示例,SwiftUI。家庭宽带排障助手,架构立场最鲜明:**「The LFM decides compact understanding labels; Swift policy decides route, source, tool safety, confirmation, and handoff」**(`README.md:64-66`)——模型只出分类标签,不生成答案。链路:关系分类器(多轮状态)→ 共享理解分类器(一次 LFM2.5-350M 前向 + 9 个分类头:意图/车道/工具/云/复杂度/升级/PII/转录/槽位完整度,`README.md:53-58,78`)→ BM25 检索规范支持单元 → Swift 策略引擎选路 → **确定性 composer 从选定证据渲染带引用的答案**(`README.md:28-41` mermaid)。有界对话修复 verbalizer「只重述已选状态,永不选择工具/引用/路由/交接」(`README.md:14-17`)。微调产物以 GGUF + classifier head weights 形式随包(`README.md:75-83`)。这是「小模型当理解层、策略与表达收回宿主」的完整实现,与 localcowork 的「模型自由生成+harness 防呆」是两个极端(§10 对读)。

### 4.6 voice-assistant —— 文档目录的甄别

35 文件。**这是 liquid-audio 训练栈的语音函数调用实战**(根 README:121 唯一一个非本仓训练框架的 fine-tuning 条目):LFM2.5-Audio-1.5B 在 OHF-Voice 数据集(55,302 对 (音频, 函数调用),41 个 Home Assistant 操作)上微调,「audio in, function call out」,**跳过中间转录步骤**(`voice-assistant/README.md:4-6, 26-28`);四步流水线 preprocess→fine-tune(Modal ~20 分钟)→quantize→publish 成 GGUF 四文件组→evaluate(`:26-31/59`),端侧跑在 `llama-liquid-audio-server`(llama.cpp 定制服务端,预编译二进制由 eval 脚本自动下载,`:61-62`);README:129 注明只走 LFM2 技术报告(arXiv 2511.23404)Fig.7 的 Panel A 音频到文本路径,vocoder 随 GGUF 带上但函数调用推理不用——即音频生成能力被「冻运」而只消费其文本通道。要点甄别在 `docs/agents/`:三个文件 domain / issue-tracker / triage-labels 是**「AI coding agent 应如何消费本工程文档」的规范文档**(讲 CONTEXT.md 与 docs/adr 的读法,`docs/agents/domain.md:1-11`),不是语音 agent 机制——本体的函数调用机制就是 home-assistant 那套。另有 `docs/adr/` 两篇真 ADR(eval-methodology / vendoring-strategy)、configs/ 5 份 yaml(baseline / demo / finetuned-f16 / finetuned-q4 / finetuned-q8)、scripts/ 全链脚本。

### 4.7 其余示例一行点名

flight-search-assistant(LFM2.5-1.2B-Thinking 工具调用订机票)、audio-car-cockpit(LFM2.5-Audio 语音 + LFM2-1.2B-Tool 文本双模型座舱)、invoice-parser(LFM2-VL-3B 发票结构化)、road-decider(d1 决策模型玩像素游戏)、hand-voice-racer(手势+语音浏览器游戏)、vl-webgpu-demo / audio-webgpu-demo(浏览器 WebGPU 演示)、meeting-summarization、lfm2-english-to-korean、lfm-encoder-classification、satellite-vlm 与 wildfire-prevention(LFM2.5-VL-450M 卫星影像线)、wind-turbine-inspection(LFM3-VL-2B SFT+GRPO 工业巡检)、car-maker-identification、ShareAI / SloganApp / VLMExample / RecipeGenerator / leap-slogan-example-ios(LeapSDK 基础 demo)。

## 5. finetuning/ 矩阵(重点之二)

`finetuning/notebooks/` 25 个 notebook(其中 17 个带 Open In Colab 徽章),方法×库×模态的覆盖矩阵如下(模型名/库/奖励函数均以 python 解析每个 notebook 的 cell 源码实测,非 README 自述;`✱` = 该 notebook 源码中同时提及 SFT/DPO/GRPO 作对比讨论,主方法以标题为准):

| Notebook | 目标模型 | 方法 | 依赖库 | 模态 | 奖励 / 数据来源 |
|---|---|---|---|---|---|
| lfm3_sft_with_trl | LFM3-1.7B | SFT | trl | 文本 | LiquidAI/structured-extraction(多语种文档→schema JSON) |
| lfm3_cpt_with_trl | LFM3-1.7B | CPT | trl | 文本 | wikimedia/wikipedia(tr)+fineweb-2+turblimp |
| lfm3_dpo_with_trl | LFM3-1.7B | DPO | trl | 文本 | LiquidAI/grounded-qa(教模型说「我不知道」) |
| lfm3_grpo_with_trl | LFM3-1.7B | GRPO | trl | 文本 | **tool_call_reward**:解析调用与 gold 逐参数比对(见观察 2) |
| lfm3_vl_sft_with_trl | LFM3-VL-2B | SFT | trl | 视觉 | naver-clova-ix/cord-v2(收据照片→JSON) |
| lfm3_vl_grpo_with_trl | LFM3-VL-2B | GRPO | trl(+unsloth ✱) | 视觉 | **format_reward**(整串正则匹配 `$$…$$`)+ **latex_reward**(token 级编辑距离相似度);数据 unsloth/LaTeX_OCR |
| lfm3_audio_sft_with_transformers | LFM3-Audio-2B | SFT | transformers | 音频 | 语音命令→函数调用 |
| lfm3_audio_tts_sft_with_transformers | LFM3-Audio-2B | SFT | transformers | 音频 | MikhailT/lj-speech(新音色 TTS) |
| lfm3_omni_sft_with_transformers | LFM3-Omni-2B | SFT | transformers | 全模态 | 语音命令→函数调用 |
| lfm3_omni_vqa_sft_with_transformers | LFM3-Omni-2B | SFT | transformers | 全模态 | simwit/omni-med-vqa-mini(医学影像语音问答) |
| sft_with_trl | LFM2-350M/700M/2.6B/8B-A1B | SFT | trl | 文本 | HuggingFaceTB/smoltalk |
| sft_with_unsloth | LFM2.5-1.2B-Instruct | SFT | unsloth | 文本 | mlabonne/FineTome-100k |
| dpo_with_trl | LFM2-700M 等 | DPO | trl | 文本 | mlabonne/orpo-dpo-mix-40k |
| cpt_text_completion_with_unsloth | LFM2.5-1.2B-Base | CPT | unsloth | 文本 | roneneldan/TinyStories |
| cpt_translation_with_unsloth | LFM2.5-1.2B-Base | CPT | unsloth | 文本 | alpaca-gpt4-korean + wikipedia |
| grpo_for_verifiable_tasks | LFM2.5-1.2B-Instruct | GRPO | trl(+vllm) | 文本 | **think_format_reward**(`<think>` 格式正则)+ reasoning_accuracy_reward——直接 `from trl.rewards import`(TRL 内置奖励) |
| grpo_with_trl_ifstruct | LFM2.5-350M | GRPO | trl | 文本 | **三奖励**:json_format_reward + field_count_reward + schema_validation_reward(结构化输出合规) |
| grpo_with_unsloth | LFM2.5-1.2B-Instruct | GRPO | unsloth(+vllm) | 文本 | open-r1/DAPO-Math-17k-Processed(数学可验证) |
| antidoom_with_trl | LFM2.5-1.2B-Base | **FTPO** | trl | 文本 | LiquidAI/antidoom-mix-v1.0(见观察 5) |
| sft_for_decision_models_with_trl | d1-3B | SFT | trl | 文本(分类) | mteb/banking77 意图分类 |
| sft_for_decision_models_with_unsloth | d1-3B | SFT | unsloth | 文本(分类) | mteb/banking77 |
| sft_for_vision_language_model_with_trl | LFM2.5-VL 全档 | SFT | trl | 视觉 | simwit/omni-med-vqa-mini |
| sft_for_vision_language_model_with_unsloth | LFM2.5-VL 全档 | SFT | unsloth | 视觉 | unsloth/LaTeX_OCR |
| sft_for_vision_language_model_with_halo | LFM2.5-VL-3B | SFT | **halo** | 视觉 | CPPE-5 目标检测 |
| sft_moe_with_halo | LFM2.5-8B-A1B | SFT | **halo** | 文本(MoE) | Halo 双路专家并行 |

另有 `scripts/unsloth-sft-lfm2.5.py`(等价脚本体)+ `clean_notebooks.sh` / `remove_widget_metadata.py`(维护脚本,后者挂在 pre-commit hook)。

**八条观察**(全部回 notebook 源码核实):

1. **矩阵的骨架是「LFM3 世代 × 方法学」**:LFM3 家族(1.7B/VL-2B/Audio-2B/Omni-2B)每个成员都配了 SFT,文本版额外配齐 CPT/DPO/GRPO——四篇 lfm3_*_with_trl 是「同一模型把 RLHF 工具箱走一遍」的系统性示范;LFM2/LFM2.5 世代的 notebook 则是通用模板(不挑模型,源码里列了可换的模型清单)。
2. **GRPO-for-tool-calling 的环境与奖励定义**(lfm3_grpo_with_trl,本节最有含金量的一篇):环境不是交互式模拟器,而是**静态数据集里的 gold 工具调用**——固定 108 个工具 schema 全量进每个 prompt(约 8,000 tokens),奖励 `tool_call_reward` 把模型输出解析成调用列表后与 gold **逐参数比对**:完全匹配 1.0,部分匹配给 0.2 × 工具名 F1。没有环境反馈回路,是「输出空间上的可验证奖励」。两个反偏斜对策值得抄:①数据里仅 15% 请求不该调工具(no_tool/clarify 类),纯 RL 会把模型教成「永远调工具」——对策是把无调用样本**复制一份重采样**;②`beta=0.04` 的 KL 惩罚专门保住「问澄清问题」这类奖励很少触发的行为,且 LoRA 下参考模型直接「禁用 adapter」得到,不加载第二份模型。超参全部给了工程理由(num_generations=8=组大小、generation_batch_size=8 因为 8k prompt 一次生成 32 答案会爆内存、temperature=1.0 为了组内区分度、max_steps=150)。
3. **三个 GRPO notebook 展示三种奖励形态**:`think_format_reward`(纯格式正则)+ `reasoning_accuracy_reward`(TRL 内置,数学答案对错)→ 纯学习型;`{json_format, field_count, schema_validation}_reward`(LFM2.5-350M 结构化输出合规)→ 纯规则型;`tool_call_reward` → 规则+部分分混合型。加上 browser-control 的环境稀疏奖励(§4.3),cookbook 里 GRPO 奖励的谱系从「字符串正则」到「活环境」全齐。
4. **视觉 GRPO 的奖励也能可验证**:lfm3_vl_grpo 用 LaTeX 转写做 GRPO——format_reward 是整串 `fullmatch` 布尔,latex_reward 是把预测与参考都 token 化后的**编辑距离相似度**(连续奖励,`1 - dist/max(len_a, len_b)`),两者叠加。数据 unsloth/LaTeX_OCR(公式图片→LaTeX)。
5. **FTPO 是 antidoom 管线的消费端**:小推理模型的 doom loop(重复同一短语直到上下文耗尽)用 **Final Token Preference Optimization** 治——DPOTrainer 子类化、**一次只训一个 token 位置**的单 token 偏好对;训练数据两条路:直接加载预计算的 `LiquidAI/antidoom-mix-v1.0-LFM2.5-1.2B-Base`,或跑模型自己检测 doom loop 现场生成(慢但可换自己的模型)。这是 Liquid 自研方法进 cookbook 的唯一一例(antidoom 仓归另一张卡)。
6. **库的分工**:TRL 是默认主线(18/25 篇源码 `import trl`——13 篇非 unsloth 版全部用,unsloth 版里也有 5 篇 `from trl import …`,唯一不碰 trl 的是 cpt_translation_with_unsloth);Unsloth 是「同一方法的省显存替身」(6 篇:SFT/CPT/GRPO 各有 unsloth 版,目标档位多为 ≤1.2B——Colab 单卡可跑,例外是 sft_for_decision_models_with_unsloth 的 d1-3B);Halo 只出现在两篇(LFM2.5-8B-A1B MoE 与 VL-3B 目标检测),而且不是 import 进来的库,是在 Docker 容器里起的训练 CLI(`!halo launch sft <config.yaml>`,MoE 版加 `-n 2`;镜像只有 hopper / blackwell 两档,两篇都明写不在 Google Colab 运行),是唯一做**专家并行**微调的库;transformers 裸用(不走 TRL Trainer)只出现在 LFM3-Audio/Omni 四篇——多模态 SFT 的数据整理自己写。
7. **模态扩展的路径清晰**:文本(SFT/CPT/DPO/GRPO)→ 视觉(SFT/GRPO)→ 音频(SFT:语音→函数调用、新音色 TTS)→ omni(SFT:语音+影像+文本任意组合)。**「语音直接进函数调用」在 Audio 和 Omni 上各做了一遍**——这是端侧 agent 叙事在微调层的投影:命令链路从「ASR→文本→工具」压缩成「音频→工具」。
8. **notebook 工程质量信号**:25 篇全部带分节 markdown,其中 17 篇带 Open In Colab 徽章(8 篇无:四篇 `lfm3_*_with_transformers`、两篇 `*_with_halo`、`sft_for_vision_language_model_with_trl` 与 `_with_unsloth`);最大 585KB(grpo_with_trl_ifstruct,内嵌运行结果)、最小 12KB(dpo_with_trl);repo 用 pre-commit hook 自动剥 widget 元数据——notebook 被当受管资产维护,不是一次性产物。

## 6. LeapSDK-Examples(重点之二:LeapKoogAgent)

### 6.1 画像

HEAD `e2f8874`(2026-05-14),90 提交,521 受管文件,MIT 许可(仓根 LICENSE)。四端布局(`git ls-files` 实测):Android 9 app 399 文件 + `Android/README.md`(LeapAudioDemo 58 / LeapChat 44 / **LeapKoogAgent 64** / YouTubeSummarizer 62 / ShareAI 44 / VLMExample 36 / SloganApp 36 / RecipeGenerator 36 / LeapVoiceAssistantDemo 19)、iOS 6 app 77 文件 + `iOS/README.md`(LeapChatExample 19 / LeapVoiceAssistantDemo 14 / LeapAudioDemo 12 / LeapSloganExample 12 / LeapVLMExample 10 / RecipeGenerator 10)、macOS 2 app 21、Web 1 app 16;其余 6 个是仓根 README / AGENTS.md / CLAUDE.md / LICENSE / .gitignore 与 1 个 workflow。**有一个 CI workflow**(`.github/workflows/android-leap-chat-test.yml`:LeapChat/YouTubeSummarizer 的 build + Firebase Test Lab E2E,least-privilege 权限注释写得很认真)——与 cookbook 全仓无 CI 形成对照。根 README:66-74 给 LeapSDK 定位:「Liquid Inference Engine」驱动、端侧推理、token 级流式、iOS/macOS/Android/Web(Kotlin/Wasm)四端。SDK 本体在隔壁仓(leap-ios / leap-android-sdk,`README.md:80-81`),本仓只是示例。

### 6.2 LeapSDK 能力面(从示例实际调用归纳)

| 能力 | 调用形态 | 示例锚 |
|---|---|---|
| 模型加载/下载 | `LeapModelDownloader`(queryStatus / observeDownloadProgress / requestDownloadModel + 系统通知),`LeapClient`+`ModelRunner` 生命周期 | `Android/RecipeGenerator/.../MainActivityViewModel.kt:59-99`(LFM2-700M Q8_0 下载进度流) |
| 流式推理 | `Conversation.generateResponse(...)` 返回 Flow,`MessageResponse` sealed 家族按 `Chunk / AudioSample / Complete` 分型 | `Android/LeapVoiceAssistantDemo/.../AudioPipeline.kt:411-428` |
| 约束输出 | `@Generatable` + `@Guide` 注解 data class,`ai.liquid.leap.structuredoutput` 包,产出直接反序列化 | `Android/RecipeGenerator/.../MainActivityViewModel.kt:12-14, 31-48`(Recipe schema) |
| 音频输入输出 | `ChatMessageContent.Audio(WAV bytes)` 进、`MessageResponse.AudioSample(samples, sampleRate)` 出(边生成边播) | `AudioPipeline.kt:409-425` |
| 工具调用 | 经 Koog 适配层(见 6.3),或 android-common 的自研绑定 | LeapKoogAgent / cookbook AndroidAgent |
| 采样控制 | `LeapLLMParams(temperature=0f)` 注入 prompt DSL | `Android/LeapKoogAgent/.../CalculatorAgentProvider.kt:19, 80-82` |

AGENTS.md 还披露了 SDK 主类清单:`LeapClient` / `ModelRunner` / `Conversation` / `ChatMessage`(Role 含 **TOOL**) / `ChatMessageContent`(sealed:Text/Audio/Image)/ `MessageResponse` / `LeapModelDownloader`(`AGENTS.md:99-108`)——ChatMessage.Role 含 TOOL 说明 SDK 层原生支持工具消息往返。

### 6.3 LeapKoogAgent 深读

**Koog 的 AIAgent 怎么接 LeapSDK——模型适配点一句话**:适配不在本仓,而在独立库 `io.github.lemcoder.koog.edge.leap` 包——`getLeapLLMClient(modelsPath)` 造 LLM client(注入 Koog 的 `SingleLLMPromptExecutor`)、`LeapModels.Chat.LFM2_1_2B_Tool` 枚举选模型、`LeapLLMParams` 传采样参数(`WeatherAgentProvider.kt:19-21, 36`、`CalculatorAgentProvider.kt:94`、`WeatherAgentProvider.kt:102`)。模型文件从 adb push 到 `/tmp/models`(`agents/common/Common.kt:3` 常量 + `README.md:20`:`adb push lfm2-1.2b-tool.bundle /tmp/models`)——用 **LFM2-1.2B-Tool**,即 localcowork 里标记 legacy 的那个 bracket 工具模型的移动端形态。

**工具怎么声明**:Koog 的 `Tool<Args, Result>` 基类 + `@Serializable` 参数/结果 data class + **`@LLMDescription` 注解逐参数给描述**。两个 demo 两套:`CalculatorTools.kt`(66 行)是最小骨架——抽象基类收拢共享 Args(a/b Float),四个单例 PlusTool/MinusTool/DivideTool/MultiplyTool 各 5 行(`CalculatorTools.kt:31-65`);`WeatherTools.kt`(369 行)是进阶版,三个工具各有一个值得抄的设计:①**`Result : ToolResult.TextSerializable` + `textForLLM()`——工具结果面向 LLM 的专门文本化**,例如 AddDatetimeTool 把结构化字段渲染成「Date: 2026-01-01 (starting from today) after adding 2 days」这样的自然语言而非裸 JSON(`WeatherTools.kt:118-147`);②**相对日期显式工具化**——current_datetime + add_datetime 两个工具把「明天」拆成显式日期运算,系统提示要求「ALWAYS use date and time tools to handle dates and times」(`WeatherAgentProvider.kt:91`);③防御性解析——timezone 解析失败回 UTC、date 解析失败回今天、days `coerceIn(1,7)`(`WeatherTools.kt:70-75, 157-166, 252`)。

**AgentProvider 抽象与两个 Provider 的差别**:`AgentProvider` 是 23 行接口——title/description 元数据 + `provideAgent(onToolCallEvent, onErrorEvent, onAssistantMessage): AIAgent<String, String>` 工厂(`AgentProvider.kt:8-24`),三个 suspend 回调就是 agent 与 UI 的全部接触面。两个实现的差别:Calculator 用**单工具线性节点链**(`nodeLLMRequest → nodeExecuteTool → nodeLLMSendToolResult → nodeFinish`,iterations=10,temperature=0);Weather 用**多工具并行节点**(`nodeLLMRequestMultiple / nodeExecuteMultipleTools(parallelTools=true) / nodeLLMSendMultipleToolResults`,iterations=50;文件里显式写出的边是 start→request、request→并行执行(有工具调用时)或→assistant(有 assistant 消息时)、并行执行→回传、回传→assistant(有 assistant 消息时)、assistant→finish;没有写「回传→request」的回边,多轮循环依赖 Koog 回传节点的默认行为——Koog 源码不在本机,未核)——Weather 侧多轮多工具、Calculator 侧单发单工具(`CalculatorAgentProvider.kt:48-74` vs `WeatherAgentProvider.kt:48-81`)。两个都注册 `ExitTool`。

**ExitTool 的作用**:一个 20 行的 `SimpleTool<ExitTool.Args>`——description 直白:「Exit the agent session with the specified result. Call this tool to finish the conversation with the user」(`ExitTool.kt:17-18`)。**把「结束对话」本身做成工具**,让小模型的退出决策显式化、可被框架观测,而不是隐式地「输出纯文本就结束」。这与 localcowork「文本即退出」是两种退出哲学(§10 对读)。

**ViewModel 与 agent 的线程/事件流**:MVI 单向数据流(`MviViewModel<WeatherToolState, WeatherToolEvent>`)。`fetchWeather` 在 `viewModelScope.launch` 里现造一个 agent 实例并 `agent.run(prompt)`,三个回调:UI 侧 `onToolCallEvent` 只打 Log、`onErrorEvent` 弹 Snackbar、`onAssistantMessage` 更新 `weatherInfo` state(`WeatherToolViewModel.kt:32-66`)。注意两处毛边:prompt 是硬编码模板 `"What is the weather in: $cityName"`(用户输入被拼进英文模板,`WeatherToolViewModel.kt:33`);catch 块里留着 `// TODO handle errors`(`WeatherToolViewModel.kt:63-65`)——异常静默吞掉,与 AGENTS.md:500-515「不许吞异常」的自家规范冲突(❌ 自家规范 vs 示例实现)。

**错误处理与网络失败**:`OpenMeteoClient.kt`(133 行)Ktor + kotlinx.serialization,`ignoreUnknownKeys + coerceInputValues` 宽松解析(`OpenMeteoClient.kt:19-22`);geocoding 查无结果返回空表,由 WeatherForecastTool 转成「Location not found」**文本结果**回给模型让它自己解释(`WeatherTools.kt:241-249`)——网络失败不是异常路径而是正常工具结果,模型可以重试或换城市。agent 级失败经 Koog `onAgentExecutionFailed` 事件回调进 Snackbar(`WeatherAgentProvider.kt:118-120`)。

**与 cookbook AndroidAgent 的对照**:两仓同包名 `ai.liquid.koogleapsdk`、同 agents/{calculator,weather} 结构——LeapKoogAgent 把 AndroidAgent 自研的 `Agent.kt` 循环(§4.2)整体替换为 Koog 的图 DSL strategy,把 `NativeAgentModel` 替换为 LeapSDK;工具层从自研 `Tool<Args,Result>` 平移到 Koog `SimpleTool`。**这是「agent 循环要不要用框架」的一组天然 A/B**(静态判断,详见 §10)。

### 6.4 AGENTS.md 的内容与含义

625 行,仓根 CLAUDE.md 只有一行「See AGENTS.md」——即 **AGENTS.md 是给 AI coding agent 的仓库工程规范**,九节:代码风格(禁 star imports、ktfmt Google style、Android 必须 stringResource 不许硬编码字符串)、Conventional Commits(type 前缀+解释 why)、项目结构(**写明 SDK 源码位置 `~/development/leap-ios-sdk` / `leap-android-sdk` 与主类 API 清单**)、架构模式(MVI 模板代码全文)、并发与线程(dispatcher 选择表、Channel vs Flow、竞态防护「创建资源前同步清理」、禁 runBlocking)、资源管理(**onCleared 里模型卸载必须 fire-and-forget 的六条理由**,`AGENTS.md:269-277`)、音频处理(audio focus、流式优雅完成、状态跟踪)、测试哲学(**No mocks——用实现真实接口的 fake**,Robolectric,行为测试)、Common Pitfalls(六个反模式,含单调时钟、有界集合)。含义:这个仓默认 AI agent 参与开发,且把「教 AI 别踩移动端坑」写成了一等文档——LeapAudioDemo 的测试目录(Robolectric + FakeAudioPlayback/FakeAudioRecording,`Android/LeapAudioDemo/app/src/test/`)就是这套哲学的实物。与 cookbook 侧 localcowork 的 `.claude/skills`、home-assistant/voice-assistant 的 CLAUDE.md 同属 Liquid 生态的 AI 协作开发元资产线。

### 6.5 LeapVoiceAssistantDemo(四端)与 LeapAudioDemo

**LeapVoiceAssistantDemo**:iOS / macOS / Android / Web 四端同一形态——press-and-hold 语音助手,核心是 `leap-ui` 包的 `VoiceAssistantWidget` + `VoiceConversation` 协议。Android 实现的 AudioPipeline.kt(436 行)是全仓音频工程最深处:录音 16kHz mono PCM float + RMS 幅度驱动 orb 动画 + 60s 上限(`AudioPipeline.kt:41-131`);**播放端做了 RTF 自适应缓冲**——0.5s 预热后实测实时率(RTF),RTF<1(生成慢于播放)就按 `2/rtf − 2` 秒抬高缓冲水位线(0.2-3.0s 钳位),硬件缓冲低于 50ms 且通道空则暂停防 underrun(`AudioPipeline.kt:243-299`);PCM float 先编成 16-bit WAV 再交 SDK(`encodePcm16Wav`,`AudioPipeline.kt:365-385`),响应侧每收一个 `MessageResponse.AudioSample` 立即回调播放,**边生成边播**(`AudioPipeline.kt:404-428`)。iOS/macOS 的 `AppleVoiceConversation.swift` 头注释是 KMP 桥接坑的一手记录:**LeapSDK 与 LeapUi 两个 XCFramework 各带一套 Kotlin runtime 注册表,`unsafeBitCast` 不可用,只能靠 NSData roundtrip 在两个 runtime 间传值**(`iOS/LeapVoiceAssistantDemo/.../AppleVoiceConversation.swift:5-14`)。Web 版是 Kotlin/Wasm Compose 移植,webpack 配置里有 dev-proxy 与 inference-engine-copy(把推理引擎 wasm 拷进产物,`Web/LeapVoiceAssistantDemo/webpack.config.d/`)。

**LeapAudioDemo**(Android 58 文件 / iOS 12):LFM2.5-Audio-1.5B Q4_0、**context 1024 tokens、单轮对话(「audio model limitation」)**、双输入(麦克风 60s/文本)双输出(流式文本+音频)、生成中可停(`README.md:5-24`)。管线段位:采集(AudioRecord)→编码(WAV)→模型(SDK Conversation,音频 token 流)→播放(AudioTrack 流式);它是 LeapVoiceAssistantDemo 的「裸 SDK 版」——不带 VoiceAssistantWidget,自己管 AudioEncoder/AudioPlayback/AudioPlayer 全套(`Android/LeapAudioDemo/app/src/main/.../` 9 个 Kotlin 文件)。Android 侧依赖经 **GitHub Packages 认证**分发(需 GITHUB_PACKAGES_TOKEN,`README.md:36-44`)——SDK 二进制不进公共 Maven。

## 7. liquid-audio

### 7.1 画像与定性

HEAD `19e6584`(2026-06-05),14 提交,78 受管文件(64 py),pip 包 `liquid-audio` v1.3.0(`pyproject.toml:2-3`),Python ≥3.12(`pyproject.toml:11`),核心依赖 torch/torchaudio/transformers/accelerate/datasets/einops/librosa/sentencepiece(`pyproject.toml:12-21`)。这是 LFM2-Audio / LFM2.5-Audio-1.5B 语音模型的**推理+微调参考实现仓**,不是示例集合——它就是 SDK 本身(对比:LeapSDK 是 C++/Kotlin 端侧引擎,这里是 Python 研究侧)。**来源构成(README:300 自述+文件头核实)**:①自研核心 = `model/lfm2_audio.py`(534 行,主模型)、`processor.py`、`detokenizer.py`、`trainer.py`、`data/`、`demo/`;②`model/conformer/`(encoder.py 1,163 行)= **NVIDIA NeMo Conformer 编码器**,Apache 2.0 版权头(`conformer/encoder.py:1-3`),配套 checkpoint 用 canary-180m-flash(CC-BY 4.0);③`moshi/` 39 文件 = **Kyutai moshi 的 vendored 拷贝**——每个文件头都是「Copyright (c) Kyutai」+「adapted from Audiocraft (Meta)」双版权链(`moshi/__init__.py:1-9`、`moshi/models/lm.py:1-10`),README:300 明说「To simplify dependency resolution, we also ship the Python code of Kyutai Mimi」——**有意 vendor 而非自研**,用途只有一个:加载 Mimi 音频 tokenizer 做音频输入侧编码(见 7.2)。仓内唯一 CI(`.github/workflows/check.yml`)只跑 ruff check 与 ruff format --check(`check.yml:49-53`;10 分钟超时,零测试——moshi/ 里两个 `*_test.py` 是上游残留)。维护节奏:14 提交里最后一笔是 bump 版本,README Updates 段记录了 LFM2-Audio→LFM2.5-Audio(换 LFM2.5-1.2B 底座+新 detokenizer+更强 ASR/TTS)→日文版 LFM2.5-Audio-1.5B-JP→v1.2.0 微调支持四步(`README.md:7-10`)。

### 7.2 流水线:音频 token 与文本 token 怎么在一条流里交替

**表示层**:文本 token = 1 元素张量;音频帧 = 8 元素张量(Mimi 8 codebooks,vocab 2048+1,`lfm2_audio.py:71`);LFM2-Audio 的输入序列是**同一条 token 流**,每个位置带一个 `modality_flag`(TEXT / AUDIO_IN / AUDIO_OUT,`utils.py` 的 LFMModality 枚举),`_prefill` 按三种 mask 把三种 embedding 填进同一个 `(B, L, D)` 张量(`lfm2_audio.py:363-372`)。音频输入侧:waveform → log-mel(NeMo preprocessor)→ **ConformerEncoder** 编码 → MLP adapter 投到 LFM hidden(`lfm2_audio.py:345-353`)——注意音频输入不走 Mimi token,是连续 embedding;音频输出侧:8 个 codebook 各自 embed 后求和成单向量进流(`lfm2_audio.py:358-359`,codebook_offsets 让一张共享 embedding 表服务 8 codebooks,`lfm2_audio.py:101-102`)。

**Depthformer——音频输出侧的关键解耦**:LFM 主干每步只吐一个 hidden 向量,`depth_linear` 投成 8×depth_dim,再由一个自研小型 transformer(**Depthformer**)沿 codebook 维度逐层自回归展开成 8 个 codebook 的 token——推理时 `_sample_audio_frame` 逐 codebook `forward_cached`(`lfm2_audio.py:501-534`),训练时用 `roll(1,1)`+末位置零构造 teacher-forcing 布局(`lfm2_audio.py:424-430`)。这是 RQ-Transformer 式的「时间维×深度维」解耦:主 LLM 不必每帧生成 8 个 token,只需 1 个向量。**音频输出 codec 反而不是 Mimi**:老模型用 Mimi 解码(`processor.mimi` property,`processor.py:101-119`);LFM2.5-Audio 换成了自研 `LFM2AudioDetokenizer`——FusedEmbedding(512)→6× 最近邻上采样→**LFM2 主干带 30 帧 sliding-window attention mask**(`detokenizer.py:115-136`)→Linear 512→1282 拆 log-magnitude/angle→`torch.polar`→自写 ISTFT(Vocos 改编,`detokenizer.py:30-50`)。走哪条路由 checkpoint 里文件存在性决定(`processor.py:67-71`):有 `audio_detokenizer/` 目录就用 `processor.decode`,否则回退 Mimi。README:10 称新 detokenizer「lightning fast」,且它本身就踩在 LFM2 hybrid conv+attention 架构上——**语音声码器也用自家 LLM 底座**,与主模型同一套 kernels。

**两种生成模式的切换控制(核心差异)**:
- `generate_sequential`(`lfm2_audio.py:171-231`):模态由**模型自己发的 special token** 决定——采样出 `128 = <|audio_start|>` 就从 TEXT 切到 AUDIO_OUT(`:212-213`);首个(语义)codebook 采样出 `2048 = EOAudio` 就把整帧置 2048 切回 TEXT(`if next_token[0] == 2048`,`:226-228`;interleaved 路径同款判断在 `:300-302`);`7 = <|im_end|>` 结束(`:214-215`)。适合 ASR(音频进、纯文本出)与 TTS(文本进、纯音频出),系统提示切换任务:`Perform ASR.`(`README.md:148`)、`Perform TTS. Use the UK male voice.` 四选一(`README.md:195-201`)——**TTS 音色是系统提示词选择的**。
- `generate_interleaved`(`lfm2_audio.py:233-305`):**配额轮转,不看模型意见**——默认 `interleaved_n_text` 个文本 token 后强制切 `interleaved_n_audio` 个音频帧(`:283-285, 296-298`),只有两个例外:文本出 `<|text_end|>`(130)提前锁定 text_done、音频出 EOAudio 立即切回。训练侧 `LFM2AudioChatMapper` 默认 **6 文本 token + 12 音频帧** 交替打包(`data/mapper.py:22-23, 148-164`)。系统提示 `Respond with interleaved text and audio.`(`README.md:40`)。README:5 的理由:interleaved 最小化首音频延迟与 token 数,适合资源受限设备上的实时对话;sequential 交给模型决定,适合非对话任务。

**三种用法在代码入口上的差别**——全都是 `ChatState` 组装 + 同一个模型,差别只在系统提示 + 调哪个 generator + 收哪种张量:多轮对话用 `generate_interleaved` 且每轮结束要把生成的 text/audio_out/modality_flag `chat.append` 回历史(`README.md:116-121`);ASR 用 `generate_sequential` 只收 `numel()==1` 的文本 token(`README.md:187-189`);TTS 用 `generate_sequential` 只收 `numel()>1` 的音频帧,且采样参数不同(audio_temperature 0.8/top_k 64,对话是 1.0/4,`README.md:243` vs `README.md:98`)。`ChatState` 是个 Mapping(`processor.py:184`),`model_inputs` 列的是 text / audio_in / audio_in_lens / audio_out / modality_flag 五项(`processor.py:185`),`**chat` 直接展开成 generate 的关键字参数(`processor.py:205`)。

### 7.3 LICENSE 定性

`LICENSE` = **LFM Open License v1.0**(GitHub 标 NOASSERTION 的原因)。要点:①版权+专利授权完整、永久、免版税(`LICENSE:23-24`);②**商用门槛**:法人实体年营收 ≥ **1,000 万美元**(Threshold,`LICENSE:22`)时,商用(直接或间接商业利益,`LICENSE:19`)「not licensed」(`LICENSE:31-33`)——即**小公司/个人/研究可自由商用,大厂需另签商业协议**;③501(c)(3) 类非营利的研究用途豁免门槛(`LICENSE:34`);④贡献回灌:向 Licensor 提交的 Contribution 默认按本许可(`LICENSE:35`);⑤违规即终止+删库义务(`LICENSE:40`)。**代码与权重同许可**(README:298)。对「想拿去改」的人:改代码做产品,年收 < $10M 无障碍;≥ $10M 的公司连内部商用也在限制范围(“Commercial Use” 定义宽:indirect commercial advantage)。三个仓里这是限制最重的一份(对比 LeapSDK-Examples MIT / cookbook 无许可)。

### 7.4 微调入口

极简两步(`README.md:253-294`):①`examples/preprocess_jenny_tts.py` 把数据集映射成 `list[ChatMessage]`——role + 三种 content 段(`TextSegment` / `AudioSegment` / `InterleavedSegment`,`data/types.py:9-34`,Interleaved 段就是 7.2 的 6+12 轮转训练格式)——交给 `LFM2AudioChatMapper` 产出「pre-packed」样本(text/audio_in/audio_out/modality_flag/**supervision_mask** 六张量,`data/types.py:37-45`);②`examples/train.py` 读预处理产物跑 `Trainer`。`Trainer`(`trainer.py:218 行`)是手写 accelerate 训练器:bf16、AdamW fused(betas 0.9/0.95, wd 0.1)、linear warmup→cosine(eta_min=lr×0.1)、DDP find_unused_parameters、automatic_checkpoint_naming 保留 30 份、5GB 分片保存(`trainer.py:47-75, 119-125`)。**没有 LoRA/PEFT 选项——全参数微调**(训练目标就是 7.2 的 forward:文本 CE + depthformer 音频 CE 按 codebook 加权,语义 codebook 权重单独放大,`lfm2_audio.py:104-113, 453-481`)。examples/train.py 默认参数很「研究侧」:context_length **256**、batch 64、lr 1e-4、5,000 步(`examples/train.py:14-18`)——256 token 上下文印证训练样本是短切片(Jenny TTS 单句),不是长对话。监督面由 supervision_mask 控制:只有 assistant 轮参与 loss(`data/mapper.py:104` 的 `supervised=(msg.role == "assistant")`)。README:9 宣称微调覆盖「ASR、TTS、function calling、端到端语音对话」——function calling 的配套实物在 **cookbook/examples/voice-assistant**(`voice-assistant/README.md:4-6`「audio in, function call out」无中间转录;OHF-Voice 55,302 对 (音频, 函数调用) 样本覆盖 41 个 Home Assistant 操作,`:26-28`;微调后量化成 GGUF 四文件组跑 `llama-liquid-audio-server`,`:29-30/89`;README:129 还注明只走 LFM2 技术报告 arXiv 2511.23404 Fig.7 的 Panel A「音频到文本」路径,vocoder 随 GGUF 带上但不参与函数调用推理)——即 liquid-audio 出训练栈、cookbook 出实战教程、llama.cpp 出端侧运行时,三仓在此闭环(详见 §4.6)。

## 8. 横向观察

### 8.1 三仓的依赖与复用关系

**cookbook 是入口与索引,另外两仓是它引用的能力底座**(总览 §1 已画位置,这里补证据):cookbook README 的 Mobile Apps 表把 LeapChat / Voice Assistant / **LeapKoogAgent** / SloganApp / ShareAI 五个条目直接外链到 LeapSDK-Examples 的目录(`cookbook/README.md:66-70`),Mac/Web 的语音助手条目同样外链(`:41/56`)——**但其中 4 条已失效**:Android(`:67`)/ Mac(`:41`)/ Web(`:56`)/ iOS(`:81`)的 Voice Assistant 条目都指向 `LeapSDK-Examples/tree/main/leap-ui-demo/…`,而该仓现无 `leap-ui-demo/` 目录(`git ls-files` 零命中,现行路径是 `Android|iOS|macOS|Web/LeapVoiceAssistantDemo`;按本地克隆 HEAD `e2f8874` 判断);fine-tuning 表的 LFM2.5-Audio 条目外链 PyPI `liquid-audio` 包(`:121`)。即三仓分工:**cookbook=总目录+教程+agent 示例 / LeapSDK-Examples=端侧 SDK 示例(是被索引方) / liquid-audio=Python 训练与推理栈**。

**四 app 的「双仓双引擎」现象**:SloganApp、VLMExample、RecipeGenerator、ShareAI 同时存在于 cookbook 与 LeapSDK-Examples,前者用 llama.cpp 子模块绑定(cookbook `.gitmodules` 五条 llama.cpp submodule 记录,`AndroidAgent/ShareAI/VLMExample/SloganApp/RecipeGenerator` 各挂一份),后者用 LeapSDK。AndroidAgent 更进一步:cookbook 版自研 llama.cpp 绑定,LeapSDK-Examples 的 LeapKoogAgent 是它的同包名二代(§4.2/§6.3)。这五组重复是**llama.cpp 路线与 LeapSDK 路线的平行对照**——Liquid 同时维护两条端侧推理路线,ggml 生态(LFM GGUF + llama-server)与自研引擎(Liquid Inference Engine + .bundle 模型包)。

**模型下载逻辑的三处同构演进**:AndroidAgent 的 ModelDownloader(SHA-256 校验+断点续传+串行化队列,§4.2)→ localcowork `commands/model_download.rs`(203 行:reqwest 流式下载+进度事件+SHA-256,`model_download.rs:3/96-104/149-151`)→ LeapSDK 的 `LeapModelDownloader`(SDK 内建,带系统通知与下载进度 Flow,§6.2)。同一套「下载即校验」的产品纪律在三个代码库里重复出现——端侧模型分发的最小安全基线被当成了组织级惯例。

**cookbook 内部还有 android-common 共享模块**(`examples/android-common/` 23 文件)供多个移动示例复用;liquid-audio 则通过 vendor moshi(而非加依赖)消灭运行时依赖歧义(§7.1)——两种相反的复用策略并存:**共享源码模块(移动端)** vs **vendored 第三方树(Python 侧)**。

### 8.2 许可差异对「想拿示例去改」的人意味着什么

| 仓 | 许可 | 改代码做产品的边界 |
|---|---|---|
| cookbook | **无**(仓根无 LICENSE,GitHub API null) | 默认版权所有——法律上未经授权不可复用;examples/localcowork/ 内有一份孤立的 MIT(`examples/localcowork/LICENSE`),只覆盖该子目录。实用主义解法:只借用 ideas 不搬代码,或先向 Liquid 申请 |
| LeapSDK-Examples | MIT | 最宽松:改、商用、闭源衍生皆可,保留版权声明即可——**三个仓里唯一可以放心 fork 的** |
| liquid-audio | LFM Open License v1.0 | 个人/年营收 < $10M 的公司:商用 OK;≥ $10M 的法人:商用(含间接商业利益)**不被许可**,需商业协议(§7.3)。代码与模型权重同许可 |

要点:**法律风险与代码质量恰好错位**——工程最重、测试最全的 localcowork 恰好在无许可的 cookbook 里;想合法抄 agent loop 实现的人只能去 MIT 的 LeapSDK-Examples(但那里只有 demo 级 Koog 集成)。另一个容易踩的坑:liquid-audio 里 vendored 的 moshi 子树本身是 MIT(Kyutai),conformer 子树是 Apache 2.0(NeMo)——**从 liquid-audio 拷贝单个子树比拷贝整仓的许可处境更宽松**,但整仓分发受 LFM Open 约束。

### 8.3 维护活跃度信号

- **cookbook**:171 提交,pushed 2026-11-17(主会话元数据),HEAD `458b34a` 2026-11-16——**三仓中最活跃**,localcowork 是持续迭代的核心(ADR 已到 010);全仓无 CI,但 localcowork 自带五层测试。
- **LeapSDK-Examples**:90 提交,HEAD `e2f8874` 2026-05-14,pushed 2026-10-08(README/文档后补)——6 个月无代码提交,有 CI(仅 LeapChat/YouTubeSummarizer 的 build+Firebase Test Lab)。**演进信号:重心已从「教你怎么用 SDK」让位给 SDK 本体(leap-android-sdk/leap-ios 独立仓)**。
- **liquid-audio**:14 提交,HEAD `19e6584` 2026-06-05,pushed 2026-10-03——提交最少但每笔都是版本级变更(v1.2.0 加微调→v1.3.0),定位是稳定的小型参考实现而非活跃开发;CI 只有 ruff check + format check。

综合判断(静态判断):Liquid 的应用层精力明显集中在 **localcowork(桌面 agent)+ LeapSDK(端侧引擎)两条产品线**上;cookbook 其余示例与 liquid-audio 是「发布配套资产」——随模型发布而写,不追求长期演进。

## 9. D1-D14 定位表

三仓按审计框架逐维定位(维=本机 agent 审计速查表 D1-D14;有内容写「选择+锚」,没内容写「不涉及」;「不涉及」多为示例仓体量下的合理空白):

| 维 | cookbook(localcowork 为主) | LeapSDK-Examples(LeapKoogAgent 为主) | liquid-audio |
|---|---|---|---|
| D1 定位边界 | 桌面个人副驾,开放域任务+MCP 工具面;`orchestrator.rs` 单轮/多步双模按任务复杂度分流(ADR-009) | 封闭流程 demo(天气/计算器),两工具面;`AgentProvider` 接口把任务域钉死在 Provider 里(`AgentProvider.kt:8-24`) | 非对话 agent;语音→函数调用是 voice-assistant 的封闭域(41 个 HA 操作,`voice-assistant/README.md:28`) |
| D2 模型推理 | **双模型路由**:Planner LFM2-24B-A2B+Router LFM2.5-1.2B LoRA,78% 单步;token 预算闸 1500(`chat.rs:1648` 区段) | 单模型 LFM2-1.2B-Tool 全任务;temperature 0(Calculator,`CalculatorAgentProvider.kt:80-82`) | 单模型 LFM2.5-Audio-1.5B;双采样参数面(text/audio 各自 temperature/top-k,`lfm2_audio.py:181-184`) |
| D3 Loop/Harness | 纯文本即停+MAX_TOOL_ROUNDS=10+空响应 nudge+重复调用拦截+单工具熔断≥3+6000 字符截断(`chat.rs:1648-1870` 区段)——harness 承担全部出错修复 | 循环外包给 Koog 图 DSL:iterations 10/50 两档(`CalculatorAgentProvider.kt:48-74`/`WeatherAgentProvider.kt:48-81`);ExitTool 显式退出 | 无 agent 循环;两 generator 的 max_new_tokens+模态切换 token 即终止语义(`lfm2_audio.py:212-215/276-277`) |
| D4 工具层 | 15 个 MCP server/config 24 工具+**RAG 工具预筛 top-15**(ADR-010)+bracket/JSON/pythonic 三格式解析(`tool_prefilter.rs`/`tool_router.rs`) | Koog SimpleTool+@LLMDescription 逐参数描述+textForLLM() 面向 LLM 文本化(`WeatherTools.kt:118-147`);两 demo 各 2-4 工具 | 无工具层(voice-assistant 的函数调用是微进行为,非运行时工具层) |
| D5 记忆 | SQLite 会话持久化+多会话隔离(`database.rs`/`session.rs`);跨会话记忆不涉及 | 无持久化,每次 fetchWeather 新建 agent(`WeatherToolViewModel.kt:38-50`) | ChatState 仅单会话内追加(`processor.py:258`) |
| D6 规划分解 | Planner 产 bracket 计划+`plan_parser`/`plan_templates`;不需要工具的请求由 planner 直接给 `direct_response`(`orchestrator.rs:173-177`);78% 是 router 的单步准确率、不是「单步任务占比」(ADR-009) | 不涉及(线性/多工具节点图由开发者手写) | 不涉及 |
| D7 多 agent | 不涉及(orchestrator 内单 agent) | 不涉及 | 不涉及 |
| D8 安全 | 工具级 grant+参数级 EditedAndConfirmed 五档确认(`permissions.rs`+`chat.rs:1996-2167`);**缺口:双模型路径绕过确认流**(§3.3) | 无权限层(demo 定位);OpenMeteo 只读 API;AGENTS.md 自家规范 vs TODO 吞异常的毛边(`WeatherToolViewModel.kt:63-65`) | 不涉及 |
| D9 数据底座 | router 模型自带 /embeddings 做 RAG 预筛,mean-pool+L2+cosine top-15(ADR-010) | 不涉及 | 训练数据管线:ChatMessage→LFM2AudioChatMapper→pre-packed 数据集(`data/mapper.py:14-30`) |
| D10 开发流程 | 五层测试(路径含 test/bench 命中 194 文件,其中 mcp-servers 96 + 仓级 `tests/` 83 在测试目录下)+model-behavior 行为测试+10 篇 ADR;**无 CI** | 有 CI(build+Firebase Test Lab)+「No mocks 用 fakes」测试哲学(`AGENTS.md:400-465`) | CI 仅 ruff check + format check,零测试(`check.yml:49-53`) |
| D11 评测 | meeting-intelligence 10 任务基准(24B 9/10 vs 1.2B 4/10,`meeting-intelligence-agent/README.md:103-108`)+browser-control MiniWoB;localcowork 有基准报告与跑分脚本、无入库原始数据(§3.7) | 无评测 | demo 内置样例音轨;无基准 |
| D12 框架选择 | **全自研 harness**(Tauri+Rust,ADR-001/002);MCP 协议接入但循环自持 | **全框架**(Koog 图 DSL+LeapSDK,`README.md:30-36`);两仓构成框架 vs 自研的天然对照(§6.3) | 自研训练器(accelerate 手写 218 行,不用 TRL——与 cookbook finetuning 的 TRL/unsloth 路线互补,`trainer.py:20-75`) |
| D13 部署运维 | 单机桌面;下载校验/断点续传/串行队列(`model_download.rs:3/149-151`) | 端侧 app;GitHub Packages 私有分发(`LeapAudioDemo README:36-44`) | PyPI 包+GGUF 经 HF 分发;llama-liquid-audio-server 预编译二进制(`voice-assistant/README.md:61-62`) |
| D14 落地形态 | 个人桌面工具(本地模型+本地数据);护栏=确认流+工具白名单 | 手机端 demo→产品前置(LeapChat 有 CI+Test Lab,最接近产品形态) | 研究参考实现+微调起点;商用受 $10M 门槛(§7.3) |

读法提示:三仓在 D3/D4/D8/D12 四维上证据最密——这四维也正是「端侧小模型 agent」的核心难题(循环可靠性、工具面控制、权限、要不要框架);D7(多 agent)全线空白印证 Liquid 的路线:**单 agent+强 harness,不做多 agent 编排**。

## 10. 对 Agent 方法论的启示

面向「端侧小模型怎么做成能调工具的 agent」的工程师,这三仓提供了一批可抄的机制与一批该避开的坑。

### 10.1 可迁移的机制

1. **两段式工具选择是端侧刚需**(localcowork ADR-010):被测的是 1.2B 小模型而非 24B 主模型——1.2B 直面 67 个工具定义时只有 36% 选对,embedding 预筛只留 top-15 后 68%(K=15 时正确工具 87% 落在候选集),再叠加提示工程(对比式工具描述 / 防拒答 / 同义词增强 / 宽松 bracket 解析)才到 78%(`docs/architecture-decisions/010-rag-prefilter-benchmark-analysis.md:12-14, 29, 57`);嵌入直接取自 router 模型自己的 /embeddings 端点(§3.2)。迁移要点:预筛器可以是同机更小的模型;嵌入不必引入新服务(router 模型自带);这一层与「two-pass 类目选择」(TWO_PASS_MIN_TOOLS=30,`chat.rs:1648` 区段)叠成三级漏斗。对应审计框架 D2/D4 的标准答案:**工具数量是上下文成本,预筛是独立子系统**。
2. **「文本即退出」是端侧最稳的停止条件**(localcowork `chat.rs:1804-1824`):模型返回不含工具调用即结束循环,与 Claude Code 同构;辅以 MAX_TOOL_ROUNDS=10、token 预算闸、空响应 nudge、重复调用拦截、单工具熔断 ≥3、结果 6000 字符截断——**六重防线全部住在 harness 层,不指望模型自觉**。这是「出错修复归属 harness」(D3)的最完整实物教材。
3. **退出做成工具 vs 退出做成文本信号**是两种可对读的哲学:ExitTool 把「结束会话」变成显式工具调用,框架可观测可计数(`ExitTool.kt:17-18`);localcowork 反向选择「纯文本即退出」。端侧小模型上后者更鲁棒(不依赖模型学会调退出工具),前者更可控(退出决策可审计)——Koog 框架二选一时把两者都留了(ExitTool 存在但 LLM 输出纯文本同样走完节点图)。
4. **权限确认要做参数级,且要覆盖每一条执行路径**(localcowork `chat.rs:1996-2167`):五档确认响应含 EditedAndConfirmed——用户可以在批准前改参数,这是比「同意/拒绝」高一档的 HITL 形态;但双模型 orchestrator 路径绕过该确认流的安全缺口(§3.3)同样说明:**确认闸必须放在 dispatch 的唯一咽喉上,放进单条路径就会漏**。
5. **工具结果要为 LLM 而非为程序格式化**:WeatherTools 的 `textForLLM()` 把结构化结果渲染成自然语言(「Date: 2026-01-01 (starting from today) after adding 2 days」,`WeatherTools.kt:118-147`)——小模型读自然语言比读 JSON 稳。配套细节:相对时间显式工具化(current_datetime+add_datetime),系统提示禁令「ALWAYS use date and time tools」(`WeatherAgentProvider.kt:91`)——**把小模型最容易错的东西(今天几号)从参数猜测变成工具查询**。
6. **GRPO 反偏斜设计三件套**(finetuning/grpo_for_verifiable_tasks):15% no_tool 样本+双份重采样对冲「永远调工具」的策略塌缩;逐参数比对奖励 1.0 或 0.2×工具名 F1 的部分信用;beta=0.04 KL 锚定。微调工具调用模型时,奖励设计必须同时压制「过度调用」与「调用不足」两个方向。
7. **音频 agent 的模态调度做成可配置策略**:liquid-audio 的 interleaved(固定 6 文本+12 音频帧轮转,延迟优先)vs sequential(special token 自主切换,质量优先,`lfm2_audio.py:171-305`)——同一模型两种调度模式,任务侧用系统提示选择(`Perform ASR.` / `Respond with interleaved text and audio.`)。把「延迟预算 vs 质量」从模型能力变成工程选项。
8. **ADR + 教 AI 的 AGENTS.md 是两代 agent 工程文档**:localcowork 的 10 篇 ADR 每篇问题/备选/决定/理由且可回源码核验落地;LeapSDK-Examples 的 625 行 AGENTS.md 把「教 AI 别踩移动端坑」写成一等文档(资源释放六条理由、No-mocks 测试哲学)。二者共同点:**写给模型的规范与写给人的决策记录分开维护**。
9. **小模型+确定性外壳的反生成式路线**(telco-triage-ios):LFM2.5-350M 只出 9 个分类头标签,BM25 检索+Swift 策略引擎+确定性 composer 出带引用的答案(`telco-triage-ios/README.md:49-66`)——当任务域封闭时,「LM 出标签、策略出路由」比生成式 agent 可靠一个量级。这是 D1 定位边界的最佳反面教材:**先问任务是否封闭,再问要不要生成**。

### 10.2 反模式

1. **orchestrator 绕过确认流**(localcowork):双模型路径(Planner 计划+Router 执行)不经 HITL 闸直接 dispatch——分层架构里每加一条执行路径,权限闸就要重申一次(§3.3)。
2. **README 自述与源码漂移**:localcowork README:95 自称确认流「not yet wired」而源码 200 行确认流已在(§3.3);README 称 14 servers/75 工具,实测 `_models/config.yaml` 是 7 个 enabled_servers(`config.yaml:22-29`)+ 24 个 enabled_tools(`config.yaml:35-67`),而 config 自己的注释还停在「20 high-accuracy tools across 6 servers」(`config.yaml:31`)「21 curated tools」(`config.yaml:417`),fallback_chain 行写「78% single-step, 24% chain completion」(`config.yaml:383`)、README 主表是 80% / 26%。**示例仓的 README 是营销面,数字要回 config 核——config 的注释同样会漂**。
3. **硬编码 prompt 模板+TODO 吞异常**(LeapKoogAgent `WeatherToolViewModel.kt:33/63-65`):用户输入直接拼进英文模板;catch 块静默——demo 仓可以理解,但被 cookbook 索引为「Integration with Koog framework」的参照实现就带坏了抄作业的人。
4. **训练目标单一导致行为塌缩**的教训从反面写进了 GRPO 设计(10.1 第 6 条);直接证据是 meeting-intelligence 基准上 LFM2-8B-A1B 0/10 且只花 6.5s/32K token——**分数与 token 数同低说明模型没进工具循环就放弃了**,纯 SFT 出来的小模型常见此态(`meeting-intelligence-agent/README.md:103-108`)。
5. **vendor 第三方树却不升级**:liquid-audio 的 moshi/ 是 Kyutai 快照,上游修复不回流;conformer 子树同理。小仓可接受,长生命周期项目要写 vendoring 策略(voice-assistant 倒是写了 vendoring-strategy ADR,`docs/adr/`)。

### 10.3 局限与风险

- **许可风险是最大外部风险**:cookbook 无许可=法律上不可复用其代码(含工程最重的 localcowork);liquid-audio 的 $10M 商用门槛会把中大型公司挡在商业协议谈判前(§8.2)。想学机制,读源码写自己的实现是最干净的路径。
- **能力面风险**:localcowork 的 router 模型单步 78%、带多轮历史的多步链完成率 8%(session-031,ADR-009),主模型 LFM2-24B-A2B 在 README 基准主表里的多步链完成率也只有 26%(README:105)——多步链是全模型的公共短板;README:99 的 Benchmarks 一节有报告文档与可跑脚本,但没有入库的原始结果数据(§3.7),「声称的评测」与「可复算的评测」之间有缺口。
- **端侧模型的天花板清晰可见**:meeting-intelligence 10 任务上 1.2B 档 3-4/10 vs 24B 9/10(`README.md:103-108`)——端侧 agent 的工具调用质量目前仍强烈依赖模型规模;1.2B-Tool 经微调(voice-assistant 的 OHF-Voice 路线)或强 harness(localcowork 路线)才可用,两条路本卡都找到了实物。
- **静态判断的边界**:本卡全部结论来自静态阅读,未运行任何代码;各 demo 的实际表现(RTF、工具调用成功率、RT 端延迟)以 README 自述与基准表为准,未独立复测。

---

## 未覆盖清单

- 三个仓的 `.understand-anything` 图谱/DeepWiki 深页未逐页对读(仅按需核对了少量条目;DeepWiki 版本差条数见回执)。
- cookbook 其余未深读示例:car-maker-identification、wildfire-prevention、SloganApp/VLMExample/RecipeGenerator/ShareAI(cookbook 侧仅读了 .gitmodules 与 README 条目)、browser-control 的 modal_infra.py/paths.py、local-coding-assistant 的非 README 源码、telco-triage-ios 的 Swift 源码(仅 README+架构描述)、voice-assistant 的 docs/adr 两篇正文与 scripts/ 脚本本体、guides/ 5 个文件。
- finetuning/ 25 个 notebook 只做了元数据全表+4 个 GRPO 深挖,其余 21 个的 cell 级实现未逐格读。
- LeapSDK-Examples 未深读:LeapChat/YouTubeSummarizer/ShareAI/VLMExample/SloganApp/RecipeGenerator(cookbook 侧同款)的源码、iOS/macOS 端除 AppleVoiceConversation.swift 外的实现、Web 版 Kotlin/Wasm 源码、android-common 库、CI 的 Firebase Test Lab 配置细节。
- liquid-audio 未深读:moshi/ 39 文件的逐文件核对(仅定性+抽读 3 个文件头)、model/transformer.py、model/mlp.py、model/conformer/ 其余文件、demo/chat.py 的 Gradio 实现、README_JP.md。
- 所有仓的 git 历史(除 HEAD 与提交数)未做考古;issue/PR 讨论未读(需联网)。
- 运行时行为(RTF、延迟、工具调用成功率、基准复跑)全部未验证——不运行仓内代码是任务书硬约束。

## 网络调用披露

**本会话零网络调用**:未使用 urllib/requests/curl/wget 下载任何文件、未 git clone、未 pip/uv install、未调用任何外部大模型 API。全部结论来自三个本地源码仓与本地已有文档的静态阅读。


---

## 验收记录（主会话 glm-5.4，2026-11-27）

- **结论：验收通过**。篇幅超限按现状收：去锚正文 52,029（不计空格、去围栏代码块、去行号锚），任务书 18,000–28,000；超出部分是证据密度（行号锚 245 个、逐示例文件数与逐 notebook 实测）而非注水，不做删减。
- **核验范围**：机械锚扫 245 个全部可解析且行号界内（2 个 OOB 是扫描器把 cookbook 根 README 的 `README.md:95`、`:66-72` 归到 AndroidAgent 的假阳）。逐节回源抽验：§1/§2 目录与文件数（`git ls-files` 逐目录重算）、§3 localcowork 的 orchestrator.rs / chat.rs / config.yaml / ADR-009 / ADR-010 / README / 十篇 ADR 文件名、§4 七个示例的文件树与 benchmark 目录、§5 25 个 notebook 用 python 解析 cell 源码重算（import / 徽章 / halo 命令）、§6 LeapSDK 四端逐 app 文件数与 Koog 两个 Provider 的边、§7 liquid-audio 的 pyproject / check.yml / lfm2_audio.py / processor.py / mapper.py / LICENSE。
- **纪律扫描**（子代理 transcript）：工具调用 Read 58 / Bash 50 / Edit 16 / Write 1；零网络调用；写入目标只有本卡；未派子代理。三仓 `git status --porcelain` 均为 0。
- **就地更正 43 处**（均为主会话回源核实后改写）：
  1. §1.1/§2：cookbook `examples/` 是 30 个目录（29 个示例 + android-common）而非 31；browser-control 从「桌面/CLI」移到「浏览器/WebGPU」；补 voice-chat（未列入根 README）与「根 README 示例表只外链 16 个 examples 目录」；根 README 220 行。
  2. §1.1：LeapSDK-Examples 是 18 个 app 目录（Android 9 / iOS 6 / macOS 2 / Web 1），不是 13 个。
  3. §2 测试分布：口径改为「路径含 test/bench」并写明命中数≠测试数（home-assistant 23 个全在 `benchmark/`、browser-control 那 1 个是 gif 等）；「工程级测试密度」由 localcowork + home-assistant 改为 localcowork + telco-triage-ios。
  4. §3.1 依赖图与 §3.3：原文「`lib.rs` 零引用、未被 chat.rs 调用」不准——`ToolRouter` 只在 `agent_core/mod.rs:34` 被 `pub use` 转出、全仓零构造，`chat.rs:19` 借用了同模块的 `generate_preview, is_destructive_action`。
  5. §3.2 回退条件：原文「来源有四——…、;」残句改为三处置标志（`orchestrator.rs:132-139 / 204-211 / 303-311`）+ chat.rs 侧第四条不置标志的 F3。
  6. §3.4/§3.7：`scripts/` 15 个（原 16）；夹具 7 组 20 文件（uc5-uc7 无）；`docs/model-analysis/` 10 篇 + README；benchmark 证据形态改述为「有报告与脚本、无入库原始结果数据」。
  7. §4：home-assistant benchmark 结果 md 19 个（原 22）；两仓「近乎同构」并写明差异（`data/` vs `tasks/`），「唯一默认走付费云 API」限定为本卡读到的示例；voice-assistant configs 5 份 yaml（原写四档）。
  8. §5：带 Colab 徽章的是 17 篇（原「25 篇全部带」）；TRL 18/25 篇（原 15/25）、Unsloth 6 篇、Halo 是 Docker 容器内的训练 CLI 而非 import 的库。
  9. §6：Android 399 + `Android/README.md`、iOS 77 + `iOS/README.md`（原文 LeapChat 重复列出，合计对不上 521）；Weather 节点图的边按源码逐条列出，原文「LLM 节点与 assistant 消息节点构成循环」在文件里没有显式回边支撑，标为未核。
  10. §7：pyproject 行号（版本 `:2-3`、依赖 `:12-21`，原 `:5` / `:13-22`）；CI 是 ruff check + format check（原 ruff lint，三处）；EOAudio 判定限定为首个（语义）codebook（`next_token[0]`）；`ChatState.model_inputs` 五项（原「四个缓冲」）；`mapper.py:104`（原 `:114`）。
  11. §8.1：补 cookbook 根 README 的 4 条 Voice Assistant 链接指向 LeapSDK-Examples 已不存在的 `leap-ui-demo/`（`:41 / 56 / 67 / 81`）。
  12. §9：D6 的 78% 是 router 单步准确率而非「78% 任务单步直答」（ADR-009；`orchestrator.rs:173-177`）；D8 / D11 与 §10.2 三处 §3.4 → §3.3（确认流在 §3.3）；D10 测试口径同步；D11 localcowork 评测条目改述。
  13. §10.1 第 1 条：ADR-010 的 36% → 68% → 78% 是 **1.2B 小模型在 67 个工具**上的成绩（原写成「24B 主模型直面 24 工具」）；§10.2 第 2 条补 config.yaml 自身注释的漂移（20 / 6、21、78% / 24%）；§10.3 能力面风险改述为 1.2B router 78% / 8% 与 24B 主模型多步链 26%（README:105）。
- **复核后成立的核心结论**：localcowork「文本即退出」+ harness 六重防线；README:95 称确认流未接线而 200 行确认流已在、`ToolRouter` 确未接线；双模型路径绕过确认流；config 24 tools / 7 servers；ADR-010 的 36% → 68% → 78%；ADR-009 单步 78% / 多步链 8%；GRPO 反偏斜三件套；三仓互链闭环；LeapKoogAgent 的 ExitTool / textForLLM；liquid-audio 单流多模态 + Depthformer。
- **主会话补充**（卡内已就地写入，此处汇总）：cookbook 根 README 4 条失效链接（第 11 条）；根 README 示例表只外链 16 / 29 个示例目录；`config.yaml:383` 注释 78% / 24% 与 README 主表 80% / 26% 漂移。
