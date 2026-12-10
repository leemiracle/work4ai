# T01 · 编码 agent 与 harness（agent 知识分册）

> **一句话定位**：给模型造可靠工作环境（harness）的工程线，本机已落到「四仓深度审计＋Claude Code 一手逆向＋Understand 队列 13 仓能力卡」这一步；`REPOS.tsv` 现筛 L2编码Agent 18 仓（A3/B4/C11）加 A 档头部 5 仓与 deepseek-harness，共 24 仓。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **「agent 框架」正在被「harness」替换**：topic:harness 共 1,427 仓，≥1K★ 的 37 仓里 20 仓（54%）创建于 2026 年，是三镜观测中最年轻的赛道；公式化表达「Agent = Model + Harness，模型决定写什么代码，harness 决定何时、何地、怎么写」（`透视GitHub-Harness高星仓库全景.md L10-16`）。
- **harness 的效应有对照实验硬证据**：同模型（Opus 4.5）同任务，无 harness 花 $9/20 分钟产出不可用，全套 harness（planner+generator+evaluator）花 $200/6 小时产出可玩游戏——模型没变，harness 变了（`透视GitHub-Harness高星仓库全景.md L110-112`）。
- **harness 五子系统模型**：Instructions（渐进披露）/State（持久化到磁盘）/Verification（跑通的测试才算证据）/Scope（feature 清单为机器可读边界）/Session Lifecycle（开始初始化、结束清场）（`透视GitHub-Harness高星仓库全景.md L100-108`）。
- **总律第一条就是本主题的定位锚**：「model is the agent, everything else is harness」——工具、知识、观测机制、动作接口、权限都是 harness（`AGENT-METHODOLOGY.md §1 L14-15`）；agent 表现不佳时先查 harness 再考虑改 prompt 或换模型（`AGENT-METHODOLOGY.md §1 L18-19`）。
- **韧性五件套是 harness 的工程内核**：错误回灌＋截断防模拟＋不收敛显式异常＋预算熔断强制降级＋可重启状态外置；上下文工程四操作 write/select/compress/isolate 是 harness 元语言（本档作者定性）（`AGENT-METHODOLOGY.md §2 D3 L105`）。
- **Claude Code 已被一手逆向**：v2.1.261（215MB Bun 单文件）解包出 1,818 模块/57MB 明文 JS，agent loop 概念约 60 行、mini 版 551 行可复刻；工具实为 80 个非公开口径的 49（`_kb/digest/card-p1-claudecode-rea-harness.md L17-20`，digest）。
- **codex 的最独特审计资产是换模型降级链**：WireApi 仅 Responses 一个变体，未知 slug 走 fallback 后无 code mode、无多 agent、无补丁工具，远程压缩仅 OpenAI/Azure 生效，降级可经 model_catalog_json 逆转——非 OpenAI 后端接入前必读（`_kb/digest/audit-codex.md L22、L46`，digest）。
- **deepseek-harness 证明「一切皆插件」**：模型适配器、工具注册表、会话日志乃至 agent 循环都是可替换插件，无特权内核可补丁；「模型可见⟺已记录」立为规则并进测试，但规则只约束循环、不管任意插件（设计内缺口）（`_kb/digest/audit-deepseek-harness.md L17、L19`，digest；`AGENT-METHODOLOGY.md §2 D3 L105`）。
- **pi-mono 给出极简边界样本**：内核仅 6 文件（`AGENT-METHODOLOGY.md §2 D12 L252`）、runLoop 单文件状态机 952 行；无扩展监听 tool_call 时直接放行（fail-open），作企业产品直接铺开不可行除非补齐 P0 三项（`_kb/digest/audit-pi-mono.md L17、L20-21、L25`，digest）。
- **开发流程维（D10）的共识**：Factory model——主产物是产出代码的系统；AGENTS.md 是一等工程工件；AI 生成代码必须人评、建议标注 provenance（`AGENT-METHODOLOGY.md §2 D10 L220`）。
- **Understand 队列 13 仓已过能力卡关卡**：openclaw/ECC/hermes-agent/opencode 两份/claw-code 等全有图谱＋CAPABILITY.md，跨仓复现模式 21 组，其中 3 仓以上复现的 7 组（如「文档宣称 vs 实现差集审计法」3 仓、「计数口径差家族」4 仓）（`讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md L8-22、L30-56`）。

## 2 · 关键仓（20 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| openclaw/openclaw | 393384 | A | 个人 agent 操作系统：Gateway 收口多消息通道＋Agent Runtime＋Nodes 常驻宿主，把 agent 装进消息基础设施（`SYNTHESIS/REPRESENTATIVE.md L5-9`） | 讲透Understand队列/openclaw |
| affaan-m/ECC | 302119 | A | 全链能力卡仓：图谱 1836n＋25 条能力萃取，LLM 判卷骨架、codebuddy/cursor 适配器漂移等实证（`CAPABILITY-INDEX.md L12、L62`） | 讲透Understand队列/ECC |
| deepseek-ai/deepseek-harness | 280027 | A | DeepSeek 官方 harness：全插件 Cordis 运行时，capability seam 三角色协议（`REPRESENTATIVE.md L17-19`） | audit-deepseek-harness |
| NousResearch/hermes-agent | 258554 | A | 图谱 4329n；LLM 容错两件套（402 降级链＋401 OAuth 四步）与持久层防捏造实证（`CAPABILITY-INDEX.md L13、L39-40`） | 讲透Understand队列/hermes-agent |
| anomalyco/opencode | 226512 | A | sst/opencode 的 fork：图谱 3688n，死资产 fork 继承链样本（上游化石渡海进 fork）（`CAPABILITY-INDEX.md L15、L44`） | 讲透Understand队列/opencode-anomalyco |
| sst/opencode | 225657 | A | vendor 中立编码 harness（Codex 书转述的选型建议），图谱 2473n（`AGENT-METHODOLOGY.md L330`） | 讲透Understand队列/opencode |
| ultraworkers/claw-code | 194966 | A | Rust 内核＋Python 移植现场并列成章；Session Management and Compaction 成章，声明式策略引擎＝平台派新证（`REPRESENTATIVE.md L21-25`；`AGENT-METHODOLOGY.md L307`） | 讲透Understand队列/claw-code |
| anthropics/claude-code | 155483 | A | 官方仓＋本机 REA 逆向 14 册：工具 80/权限六模式/hooks 33 事件等二进制实证，文档 vs 二进制差集是独有知识（`REPRESENTATIVE.md L35`） | card-p1-claudecode-rea-harness |
| openai/codex | 135104 | A | 单一内核 codex-core＋app-server 协议出入口的多前端 Rust harness（`_kb/digest/audit-codex.md L17`，digest） | audit-codex |
| google-gemini/gemini-cli | 108807 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/google-gemini_gemini-cli |
| OpenHands/OpenHands | 93366 | B | 图谱 1590n/4310e；其余仅知识层 | 讲透agent-projects/OpenHands |
| cline/cline | 71575 | C | 仅知识层，未读 | 仅 DeepWiki：讲透AI-10K/cline__cline |
| aaif-goose/goose | 56513 | B | AAIF 线全链：图谱 4437n/9220e＋onboarding＋explain 14 篇 | 02-透/讲透goose |
| AntonOsika/gpt-engineer | 54962 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/AntonOsika_gpt-engineer |
| Aider-AI/aider | 50095 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/Aider-AI_aider |
| continuedev/continue | 36465 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/continuedev_continue |
| esengine/DeepSeek-Reasonix | 36147 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/esengine_DeepSeek-Reasonix |
| QwenLM/qwen-code | 29961 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/QwenLM_qwen-code |
| charmbracelet/crush | 29067 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/charmbracelet_crush |
| Kilo-Org/kilocode | 27971 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/Kilo-Org_kilocode |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：harness 到底是什么 | `透视GitHub-Harness高星仓库全景.md §3 L94-133` | 定义现场：五子系统＋四层栈（prompt→context→loop→graph）＋五条产业共识，一页讲清 |
| 动手：抄一手机制做自己的 harness | 讲透ClaudeCode-REA（14 册）＋`projects/p1-claudecode-rea-harness.md L251-267` | 全为二进制实证＋15 条可直接复用的设计决策 |
| 选型：codex 能否接非 OpenAI 模型 | `_kb/digest/audit-codex.md L22、L46-47` → `audits/codex-AUDIT.md` | 换模型降级链拆成可诊断清单，附机密性三缺口 P0 |
| 选型：极简内核 vs 成品 CLI | `_kb/digest/audit-pi-mono.md L42-44` | 三档可行性判断＋六维风险清单，P0 改法齐 |
| 深挖：「一切皆插件」架构 | `_kb/digest/audit-deepseek-harness.md` → 02-透/讲透DeepSeek-Harness | seam 接缝图谱＋「模型可见⟺已记录」参考实现 |
| 做选型问 D3/D10 | `AGENT-METHODOLOGY.md §2 D3 L101-116、D10 L216-231` | 主表每维四列带锚：选定方案＋理由＋书页＋项目参照 |
| 跨仓工程模式（fork 漂移/死资产/口径差） | `讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md` | 13 仓复现模式频次表，≥3 仓即蒸馏 skill 候选 |
| 理解 DeepSeek 的 agent 设计哲学 | `deepseek-ai/distilled/METHODOLOGY.md L18-21` | 注意力经济学＋Mandate 凭证＋Router-Worker 一页版 |
| 生态对照：头部仓形态差异 | `SYNTHESIS/REPRESENTATIVE.md L61` | 消息基础设施化/技能生态化/工作流编排化三路线小结 |

## 4 · 未决与盲区

- 审计卡均为单 HEAD 快照（codex／dsh 见本行锚，claude-code 单版本快照见下条）：codex 为 shallow 克隆仅 1 提交、提交活跃度/bus factor 未核实（`_kb/digest/audit-codex.md L11、L52`，digest）；dsh 结论只对 HEAD 8bd073392e 成立（`_kb/digest/audit-deepseek-harness.md L51`，digest）。
- Claude Code 机制数字（80 工具/33 事件/19+1 模型）为 v2.1.261 单版本快照，随版本演进可能过期（`_kb/digest/card-p1-claudecode-rea-harness.md L52`，digest）。
- L2编码Agent 18 仓里 11 仓仅 C 知识层（`STATS.md L33`）：gemini-cli、cline、aider、gpt-engineer 等主流编码 agent 本机没有图谱与深研，选型结论不可下。
- openai/codex 图谱列未成（`REPOS.tsv` 第 17 列），A 档 9 仓中唯一无图谱——审计卡是唯一深资产。
- 星数口径陷阱：REPRESENTATIVE 注明星数为 2026-10~11 快照（`SYNTHESIS/REPRESENTATIVE.md L3`），harness 赛道 star 半衰期短（`透视GitHub-Harness高星仓库全景.md L160`），引用前对 `REPOS.tsv` 现值。
- CAPABILITY-INDEX 有 12 条模式仅 1 仓出现、待第二仓复现（`CAPABILITY-INDEX.md L58-71`），引用时勿当跨仓规律。
- pi-mono 审计边界为静态读码：只读源码与仓内文档，未联网、未构建、未跑测试（`_kb/digest/audit-pi-mono.md L48`，digest），运行时行为未验证。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（第 6 列 layer12=L2编码Agent，加任务书指定 A 档 slug：openclaw/openclaw、affaan-m/ECC、NousResearch/hermes-agent、ultraworkers/claw-code、sst/opencode 与 anomalyco/opencode，另加 hlayer7=L1AgentHarness 的 deepseek-ai/deepseek-harness；共 24 仓，按第 4 列 ★ 降序取前 20）、`STATS.md L33`、`LAYERS.md L40-61`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。锚根路径：`AGENT-METHODOLOGY.md`、`_kb/digest/`、`projects/`、`audits/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`SYNTHESIS/` 以 `/usr-data/data2/repos/agent-repos/` 为根；`deepseek-ai/distilled/` 以 `/usr-data/data2/repos/` 为根；`CAPABILITY-INDEX.md` 以 `/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Understand队列/` 为根；`STATS.md`／`LAYERS.md`／`REPOS.tsv` 以 `/usr-data/data2/aiplus/agent-survey/` 为根；其余相对路径以 `/data/usershare/ai/work4ai/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列。
