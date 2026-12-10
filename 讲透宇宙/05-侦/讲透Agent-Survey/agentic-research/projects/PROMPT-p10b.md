你是技术深读写手。任务：对 Liquid AI（Liquid4All）组织里三个「应用与端侧」仓库——`cookbook`、`LeapSDK-Examples`、`liquid-audio`——做源码级详解，产出一张组卡（中文）。读者是研究 agent 方法论、关心「端侧小模型怎么做成能调工具的 agent」的工程师——他们要带源码证据的判断：这些示例里的 agent loop 怎么写、工具怎么接、人在回路怎么做、微调示例覆盖了什么。

## 输入（路径均已核实存在；子路径请先 ls 再用）

三个仓都在 `/usr-data/data2/repos/agent-repos/Liquid4All/` 下，**只读**。下文用短名 `cookbook/…`、`LeapSDK-Examples/…`、`liquid-audio/…` 指仓根下的相对路径。

**cookbook**（HEAD `458b34a`，2026-11-16 23:06:38 -0500；171 个提交；1,492 个受管文件；约 130 MB，**机械盘，严禁整仓递归 grep / 全树扫描**）。GitHub 元数据（主会话 2026-11-26 核实）：2,798 stars；**许可：GitHub API 返回 null，仓根也没有 LICENSE / NOTICE 文件**（主会话 `ls` 核实）——这是一个要如实写出的法律风险点；created 2025-10-03，pushed 2026-11-17；简介「Examples, end-to-end tutorials and apps built using Liquid AI Foundational Models (LFM) and the LEAP SDK」。
- 一级结构：`examples/` 1,454 个文件（localcowork 523 · telco-triage-ios 249 · AndroidAgent 68 · home-assistant 46 · ShareAI 45 · car-maker-identification 45 · wildfire-prevention 44 · SloganApp 39 · VLMExample 38 · RecipeGenerator 37 · browser-control 37 · voice-assistant 35 · meeting-intelligence-agent 27 · …）；`finetuning/` 28；`guides/` 5。根 `README.md` 标题行：Contents 16 · Desktop Apps 29 · Browser Apps 44 · Mobile Apps 58 · Fine-Tuning Examples 85 · Guides 128 · Third-Party Apps Powered by LFM 140 · Community Projects 150 · Technical Deep Dives 195。
- **localcowork**（本卡重点）：Tauri 桌面应用（ts 204 / py 103 / md 45 / rs 41 / tsx 36 个文件）。`examples/localcowork/src-tauri/src/agent_core/{conversation.rs, database.rs, errors.rs, orchestrator.rs, permissions.rs, plan_parser.rs, plan_templates.rs, response_analysis.rs, tokens.rs, tool_prefilter.rs, tool_router.rs, types.rs}`；`src-tauri/src/commands/{chat.rs, filesystem.rs, hardware.rs, model_download.rs, ollama.rs, python_env.rs, python_env_startup.rs, session.rs, settings.rs}`；`src-tauri/src/inference/client.rs`；`mcp-servers/` 下 16 个目录（system、system-settings、security、document、knowledge、filesystem、meeting、task、email、screenshot-pipeline、data、ocr、calendar、clipboard、audit、_shared）；`docs/architecture-decisions/001`–`008`（tauri-over-electron、mcp-server-language-selection、model-abstraction-layer、ocr-engine-lfm-vision-primary、mcp-init-protocol-alignment、agent-loop-reliability、agent-loop-hardening、tool-calling-optimization-strategy）；`tests/model-behavior`；`.claude/skills`；`README.md` 272 行（What It Does 11 · Architecture 59 · MCP Servers 74 · Human-in-the-Loop 93 · Benchmarks 99 · Quick Start 116 · Customizing the Tool Surface 142 · Tests 218 · Project Structure 234 · Known Limitations 262）。README 自述（**待核实**）：本地跑 LFM2-24B-A2B（约 14 GB）；14 个 MCP server、约 75 个工具。
- **其他示例**（README 行数）：AndroidAgent 20 · browser-control 190（`src/browser_control/{__init__.py, config.py, evaluate.py, fine_tune.py, modal_infra.py, paths.py}`）· home-assistant 390（`app/tools/{handlers.py, schemas.py}`）· meeting-intelligence-agent 138（`src/meeting_intelligence` 10 个文件、`benchmark/results` 6 个）· voice-assistant 367（`docs/agents` 3 个）· local-coding-assistant 231 · telco-triage-ios 192 · ShareAI 20。
- **`finetuning/notebooks/`**（25 个）：antidoom_with_trl、cpt_text_completion_with_unsloth、cpt_translation_with_unsloth、dpo_with_trl、grpo_for_verifiable_tasks、grpo_with_trl_ifstruct、grpo_with_unsloth、lfm3_audio_sft_with_transformers、lfm3_audio_tts_sft_with_transformers、lfm3_cpt_with_trl、lfm3_dpo_with_trl、lfm3_grpo_with_trl、lfm3_omni_sft_with_transformers、lfm3_omni_vqa_sft_with_transformers、lfm3_sft_with_trl、lfm3_vl_grpo_with_trl、lfm3_vl_sft_with_trl、sft_for_decision_models_with_trl、sft_for_decision_models_with_unsloth、sft_for_vision_language_model_with_halo、sft_for_vision_language_model_with_trl、sft_for_vision_language_model_with_unsloth、sft_moe_with_halo、sft_with_trl、sft_with_unsloth（均 `.ipynb`）；另有 `finetuning/scripts/unsloth-sft-lfm2.5.py`。**notebook 是 JSON，可能很大：先 `ls -la` 看大小，再用 python 只取每个 cell 的类型与 source 的前若干行；禁止用 Read 工具整本读。**
- 已有 DeepWiki 页（他人先前生成，可作导航，可能与当前源码有版本差，结论必须回源码核实）：`/data/usershare/ai/work4ai/讲透Liquid4All/cookbook/deepwiki/INDEX.md`（按需读 2-5 页，不要通读）。

**LeapSDK-Examples**（HEAD `e2f8874`，2026-05-14 23:17:08 +0200；90 个提交；521 个受管文件：Android 400、iOS 78、macOS 21、Web 16；Kotlin 为主）。GitHub 元数据（主会话核实）：78 stars；许可 MIT；created 2025-06-30，pushed 2026-10-08；简介「Example apps for LeapSDK」。仓根有 `CLAUDE.md`（内容只有一句「See [AGENTS.md](./AGENTS.md).」）与 `AGENTS.md`——读后者，客观陈述它要求 AI 代理做什么。
- Android 应用（受管文件数）：LeapKoogAgent 64 · YouTubeSummarizer 62 · LeapAudioDemo 58 · ShareAI 44 · LeapChat 44 · VLMExample 36 · SloganApp 36 · RecipeGenerator 36 · LeapVoiceAssistantDemo 19；iOS：LeapChatExample 19 · LeapVoiceAssistantDemo 14 · LeapSloganExample 12 · LeapAudioDemo 12；macOS/LeapVoiceAssistantDemo 21；Web/LeapVoiceAssistantDemo 16。
- **LeapKoogAgent**（本卡重点）：`Android/LeapKoogAgent/app/src/main/kotlin/ai/liquid/koogleapsdk/` 下 `agents/weather/{WeatherTools.kt 369, OpenMeteoClient.kt 133, WeatherAgentProvider.kt 127}`、`agents/calculator/{CalculatorAgentProvider.kt 119, CalculatorTools.kt 66}`、`agents/common/{AgentProvider.kt 23, ExitTool.kt 20}`、`ui/…`（MVI：Screen / ViewModel / State / Event / Route 各若干）+ `README.md` 40 行（Features 5 · Getting Started 10 · Koog Framework 30 · License 38）。
- 已有 DeepWiki 页：`/data/usershare/ai/work4ai/讲透Liquid4All/LeapSDK-Examples/deepwiki/INDEX.md`（含 Model Lifecycle、Conversation and Streaming Inference、Constrained Generation 等节；按需读 2-4 页）。

**liquid-audio**（HEAD `19e6584`，2026-06-05 12:49:06 +0900；14 个提交；78 个受管文件，其中 64 个 py）。GitHub 元数据（主会话核实）：606 stars；许可 GitHub API 标 NOASSERTION（**即自定义许可——读 `LICENSE` 文件后自己定性：是否允许商用、有何限制**）；created 2025-09-29，pushed 2026-10-03；简介「Liquid Audio - Speech-to-Speech audio models by Liquid AI」。结构：`src/liquid_audio/{moshi 39, model 11, data 5, demo 3}` + `trainer.py` / `processor.py` / `detokenizer.py` / `utils.py`；`examples/{train.py, preprocess_jenny_tts.py}`；`README.md`（Installation 12 · Usage 25（Gradio demo 32 / Multi-turn multi-modal chat 39 / ASR 147 / TTS 194）· Finetuning 253（Preprocess 261 / Train 285））与 `README_JP.md`。DeepWiki 页：`/data/usershare/ai/work4ai/讲透Liquid4All/liquid-audio/deepwiki/INDEX.md`。

**审计框架速查表**：`/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14，每维一句定义）。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p10b-liquid-cookbook-leapsdk.md`。**先写第 0 节与各节占位标题并落盘，再开始深读**；之后每写完一节立即追加写盘（防中断丢稿）。

0. **头部**：一句话定位；版本口径（三仓 HEAD 与日期）；核实图例（✅ 源码核实 / ⚠️ README 自述且与源码大体一致 / ❌ README 或旧说法与源码不符 / ❓ 本地无法核实）；「短名 → 全路径」对照表。
1. **生态总览**：五个仓的分工（cookbook 示例与教程 / liquid-finetune 微调框架 / antidoom 偏好数据工具 / liquid-audio 语音模型 / LeapSDK-Examples 端侧 SDK 示例——后两个训练仓是另一张卡，这里只画位置）；LFM 模型族在代码与 README 里出现的名字与用途（LFM2 / LFM2.5 / LFM3 / MoE / omni / audio / VL——**只从代码与 README 取证**，列一张表：模型名 / 出现在哪个文件 / 用途；仓里对 LFM 架构细节披露了多少也如实写）。
2. **cookbook 画像**：目录地图（桌面 / 浏览器 / 移动 / 微调 / 指南）、体量、成熟度信号（提交数、测试分布、各示例有无 CI）、**许可缺失**这一事实及其含义。
3. **localcowork 深读（重点之一）**：
   - 架构：Tauri（Rust `agent_core` + React/TS 前端）+ MCP servers；模块依赖方向（文字图或 mermaid）。
   - **agent loop**：`orchestrator.rs` 的循环怎么写——一轮做什么、停止条件、最大步数、工具调用怎么从模型输出解析（`plan_parser.rs`、`response_analysis.rs`、`plan_templates.rs`）、失败重试与兜底；`tool_prefilter.rs` + `tool_router.rs` 的两段式工具选择各做什么（谁给候选、用什么信号排序）。
   - **权限与人在回路**：`permissions.rs` 与 README「Human-in-the-Loop」——哪些动作要确认、确认的粒度（工具级 / 参数级 / 会话级）、拒绝之后发生什么。
   - **模型抽象与推理后端**：`inference/client.rs`、`commands/ollama.rs`、`commands/model_download.rs`——支持哪些后端、工具调用是模型原生还是靠提示词约定、上下文窗口怎么管理（`tokens.rs`）。
   - **会话与状态**：`conversation.rs`、`database.rs`、`commands/session.rs`——历史怎么存、怎么截断、多会话怎么隔离。
   - **八份架构决策文档**：逐篇提炼「问题 / 备选 / 决定 / 理由」，并回源码核对「决定」有没有真的落地。
   - 测试（`tests/`、`tests/model-behavior`）测的是什么；Benchmarks 一节的证据形态（有没有脚本与结果文件）；Known Limitations 原话照录。
4. **其他 agent 相关示例**：AndroidAgent、home-assistant（`app/tools/`）、meeting-intelligence-agent、voice-assistant（`docs/agents`）、browser-control（`fine_tune.py` / `evaluate.py`：拿什么做 GRPO 微调、环境是什么）、local-coding-assistant、telco-triage-ios——各一小节：做什么、模型怎么接、工具 / agent 机制、代码规模、有无测试。其余示例在 cookbook 画像里一行一个点名即可。
5. **`finetuning/` 矩阵**：一张表（notebook / 目标模型 / 方法：SFT·CPT·DPO·GRPO / 依赖库：trl·unsloth·halo·transformers / 模态 / 奖励或数据来源），后跟 5-8 条观察（例如 GRPO 类 notebook 的环境与奖励怎么定义、verifiable tasks 是什么）。
6. **LeapSDK-Examples**：画像；**LeapSDK 能力面**——从各示例的实际调用归纳（模型加载与下载、流式推理、工具调用、结构化 / 约束输出、音频输入输出），每一项带一个示例文件锚；**LeapKoogAgent 深读（重点之二）**：Koog 的 `AIAgent` 怎么接 LeapSDK（哪个类做模型适配）、工具怎么声明（`WeatherTools.kt` / `CalculatorTools.kt`）、`AgentProvider` 抽象与两个 Provider 的差别、`ExitTool` 的作用、ViewModel 与 agent 之间的线程 / 事件流、错误处理与网络失败（`OpenMeteoClient.kt`）；`AGENTS.md` 的内容与含义。LeapVoiceAssistantDemo（四端）与 LeapAudioDemo 简述：管线各段（音频采集 → 识别 → 文本 → 语音合成）分别用什么。
7. **liquid-audio**：画像；流水线（音频 token 与文本 token 怎么在一条流里交替；ASR / TTS / 多轮对话三种用法在代码入口上的差别）；`moshi/` 39 个文件是什么（移植、改编还是自研——以文件头注释与 README 为准，如实写）；`LICENSE` 定性；微调入口。
8. **横向观察**：三仓之间的依赖与复用（公共模块、模型下载逻辑、构建脚手架）、许可差异（cookbook 无许可 / LeapSDK-Examples MIT / liquid-audio 自定义）及对「想拿示例去改」的人的影响、维护活跃度信号。
9. **D1-D14 定位表**：按仓各一行一维（有内容写「选择 + 锚」，没内容写「不涉及」）。
10. **对 Agent 方法论的启示**：可迁移的机制（如两段式工具选择、权限确认粒度、端侧 agent 的工具声明与退出工具、架构决策文档的写法）与反模式；局限与风险（各带证据）；未覆盖清单。

## 纪律（硬性）

- **一切论断带锚**：源码 `仓短名/路径:行号`（打开文件核实，禁止凭记忆或凭旧文档猜行号）；README 用 `cookbook/examples/localcowork/README.md:行` 这类写法。README 与代码注释里的自述是「待核实的对象」，不能当证据；确需引用时标「README 自述」。
- **旧知识产物只作导航**：DeepWiki 页里的机制描述写入前回源码核实；发现与当前源码不一致处，明确写「DeepWiki 称 X，当前源码为 Y（锚）」。
- **磁盘让路（硬性）**：cookbook 约 130 MB、1,492 个文件——**禁止对整仓做递归 grep 或全树扫描**；先 `git -C /usr-data/data2/repos/agent-repos/Liquid4All/cookbook ls-files examples/<名字>` 列文件，再按路径读；grep 一律带具体子路径；重命令前加 `ionice -c3`。
- **读不到的就如实标注**「未核实 / 未覆盖」，分析空白不等于可以编造。**不运行任何代码**：不安装、不构建、不跑测试、不启动应用、不加载模型；凡是读代码得出的行为判断都写明「静态判断」。
- **不联网**：不用 urllib / requests / curl 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone、不 pip / uv 安装；不调用任何外部大模型 API；不派子代理；不修改三个仓与任何既有文件。回执如实写明是否发生过任何网络调用。
- 中文写作，术语与标识符保留英文。**篇幅口径：去锚正文（不计空格、去代码块、去行号锚）18,000-28,000 字**。以证据密度为准，不注水；第 3、5、6 节是重点。
- 遇限流报错（429 / 1302 / 1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

完成后报告：各节字数（不计空格）/ 源码与 README 锚总数与抽验方式 / DeepWiki 与源码的版本差条数（各一句）/ localcowork 的 agent loop 停止条件与权限粒度（各一句）/ LeapKoogAgent 的模型适配点（一句）/ 最有价值的 3 个发现（各一句）/ 未覆盖项清单 / 是否发生过网络调用。

## 勘误（主会话，2026-11-27 验收时补记）

- 「输入」第 9 条与「产出」第 3 节写的 ADR 是 `001`–`008`、「八份架构决策文档」：实际是 **10 篇**（`examples/localcowork/docs/architecture-decisions/001…010-*.md`），多出的两篇是 009-dual-model-orchestrator（双模型路由的依据：单步 78% / 多步链 8%）与 010-rag-prefilter-benchmark-analysis（embedding 预筛把 1.2B 模型在 67 个工具上的选择准确率从 36% 提到 68%，叠加提示工程到 78%）——恰好是本卡最核心的两篇。任务书派发前只数到 008，属主会话盘点不全；写手自行补齐。
- 「输入」第 14-15 条 LeapSDK-Examples 的文件数口径：Android 400 = 9 个 app 399 + `Android/README.md`；iOS 78 = 6 个 app 77 + `iOS/README.md`（任务书只列了 4 个 app，漏 `iOS/LeapVLMExample` 10 与 `iOS/RecipeGenerator` 10）；「macOS/LeapVoiceAssistantDemo 21」应为 macOS 2 个 app 共 21（LeapVoiceAssistantDemo 11 + LeapVLMExample 10）；四个端合计 515，另 6 个是仓根 `AGENTS.md` / `CLAUDE.md` / `LICENSE` / `README.md` / `.gitignore` 与 `.github/` 下 1 个 workflow。
- 任务书未给 cookbook `examples/` 的目录数，写手实测定为 30 个目录（29 个示例 + `android-common`），根 README 示例表只外链其中 16 个。
- 派发前教训：盘点清单里的「文件数」要给出分项并能加总对上总数（本例 400+78+21+16=515≠521 当时未对账）；ADRs 这类成组文档要 `ls` 目录取全名而不是凭 README 提法写起止号。
