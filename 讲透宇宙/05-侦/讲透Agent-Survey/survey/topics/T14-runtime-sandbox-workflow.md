# T14 · 运行时沙箱与工作流平台（agent 知识分册）

> **一句话定位**：agent 跑在哪、怎么被安全地跑——harness 运行时、代码沙箱、可视化工作流三合一。本机两张清单 31 仓全是知识层（L9工作流平台 18 仓 0A0B、L12运行时基建 13 仓 0A0B），唯一深资产是 openclaw（393384★，A 档全链＋能力卡）与一份 37 仓 harness 全景透视报告。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **总纲：Agent = Model + Harness**。2025-2026 年「agent 框架」正在被「harness（运行时环境）」替换——社区共识从「给模型写编排代码」转向「给模型造可靠的工作环境」；模型决定写什么代码，harness 决定何时、何地、怎么写（`work4ai/透视GitHub-Harness高星仓库全景.md L12-L14`）。
- **这是最年轻的赛道**：topic:harness 共 1,427 仓，≥1K★ 的 37 仓里 20 仓（54%）创建于 2026 年、28 仓（76%）创建于 2025 年之后（对比 topic:ai 高星仓仅 11% 创建于 2026）（同上 `L16`）。
- **harness 五子系统定义**：Instructions（渐进披露的指令）/ State（持久化到磁盘、跨会话精确接续）/ Verification（只有跑通的测试算证据）/ Scope（feature_list.json 机器可读边界）/ Session Lifecycle（init 与清场、交接条）（同上 `L100-L108`）。
- **Anthropic 对照实验是硬证据**：同模型（Opus 4.5）同任务，无 harness 花 $9/20 分钟产出不可用；全套 harness 花 $200/6 小时产出可玩游戏——模型没变、harness 变了。OpenAI 对 Codex 报告同构结论：好 harness 让同一模型从「不可靠」变「可靠」，是质性跃迁而非边际改进（同上 `L112`）。
- **四层栈 prompt→context→loop→graph**：loop 层六原语（automations/worktrees/skills/connectors/sub-agents/external state）＋generator 与 evaluator 分离；graph 层警示——in-loop 检查点治不了三种结构病：Goodhart、向上盲区、冲突（同上 `L118-L121`）。
- **与「框架」的分野有产业文本**：Inngest《Your Agent Needs a Harness, Not a Framework》＋LangChain《The Anatomy of an Agent Harness》＋学界 CAR 分解（Control–Agency–Runtime）与 HarnessCard 报告格式（同上 `L125`）；方法论侧同立场——框架不是架构，state model／tool boundaries／data contracts／safety rules 四件套才是本体，扩展走 Plugins not loop changes（`aiplus/agentic-books/AGENT-METHODOLOGY.md L252`）。
- **评测观转向**：基准应该比的是 harness 质量而不是模型质量（SWE-bench/Terminal-Bench/τ-bench 的 harness 读法）（`透视GitHub-Harness高星仓库全景.md L133`）。
- **赛道结构「整机＞零件」**：七条赛道里超级 harness 14 仓（38%）做本体、元 harness 4 仓做生成 harness 的 harness（RSI 载体）、零件类（SDK/记忆/工具基建）12 仓（同上 `L82、L86、L90`）；skill 是跨 harness 的通用货币——SKILL.md 是数据不是代码（同上 `L141`）。
- **openclaw＝本主题唯一 A 档**：393384★，消息基础设施化 agent 平台，Gateway+Channels 双层主线；understand 全链 4646n/8293e/16 层、onboarding 10651 字 102 锚、explain 12 篇 807 锚、能力卡 25 条（`work4ai/讲透宇宙/05-侦/讲透Understand队列/openclaw/README.md L3、L13-L17、L21`；`讲透Understand队列/CAPABILITY-INDEX.md L10`）。
- **openclaw 深读发现（运行时工程样本）**：chat.send 主链分层（request→session→pre-admission→admission→ACK→detached dispatch→finalization）；热重载用 reload generation 代际排辈＋GatewayRestartTransaction 事务状态机＋密钥 revision 快照 IfCurrent 双门防 ABA；worker 退出码 42-45 语义化；Anthropic 扩展 fd3 凭据传输（描述符编号＋HMAC 指纹＋零填充销毁）；渠道三层安全模型单一收口（README `L41-L45`）。
- **部署纪律（方法论侧）**：生产线钉版本 never latest；lineage 五项（数据指纹/git SHA+环境/config/eval/上下游产物）任何决策可重放；幂等键＋Saga 补偿事务逆序回滚；多供应商韧性五层（重试退避→profile 切换→AI gateway→账户池化→本地兜底）（`AGENT-METHODOLOGY.md L269`）；反面锚：codex metrics_exporter 默认 Statsig——默认把指标交给厂商（同上 `L280`）。
- **工作流平台选型三问**：先问「确定性 workflow 还是自主对话／几个 agent／工具多复杂」，品牌放最后；显式图（LangGraph 类，配 checkpoint/replay）适用流程稳定需 time-travel 的场景（同上 `L258、L263`）。

## 2 · 关键仓（20 个，数据取自 REPOS.tsv）

筛选：`layer12=L12运行时基建`（13 仓）∪ `layer12=L9工作流平台`（18 仓）∪ `openclaw/openclaw`，共 32 仓；按 ★ 取前 18＋两个沙箱专仓（E2B/CubeSandbox，主题核心但星数低）。

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| openclaw/openclaw | 393384 | A | 消息基础设施化 agent 平台（Gateway+Channels） | 讲透Understand队列/openclaw（全链＋CAPABILITY 能力卡） |
| n8n-io/n8n | 210348 | C | 工作流自动化平台（AI 节点生态） | 仅 DeepWiki：讲透Agent/n8n-io_n8n |
| langgenius/dify | 161075 | C | LLM 应用/agent 开发平台 | 仅 DeepWiki：讲透dify |
| open-webui/open-webui | 158528 | C | 自托管 LLM 前端 | 仅 DeepWiki：讲透Agent/open-webui_open-webui |
| langflow-ai/langflow | 156585 | C | 可视化 agent 编排 | 仅 DeepWiki：讲透Agent/langflow-ai_langflow |
| lobehub/lobehub | 85209 | C | LLM 聊天框架＋插件市场 | 仅 DeepWiki：讲透agent-projects/lobehub |
| daytonaio/daytona | 71323 | C | 安全云沙箱（coding agent 开发环境） | 仅 DeepWiki：讲透Agent/daytonaio_daytona |
| openinterpreter/openinterpreter | 68872 | C | 本地代码执行 agent | 仅 DeepWiki：讲透Agent/openinterpreter_openinterpreter |
| FlowiseAI/Flowise | 55570 | C | 可视化 LLM 流编排 | 仅 DeepWiki：讲透Agent/FlowiseAI_Flowise |
| CherryHQ/cherry-studio | 53470 | C | 多模型桌面客户端 | 仅 DeepWiki：讲透Agent/CherryHQ_cherry-studio |
| LibreChat-AI/LibreChat | 47071 | C | 多供应商聊天前端 | 仅 DeepWiki：讲透Agent/LibreChat-AI_LibreChat |
| chatboxai/chatbox | 42318 | C | 桌面 AI 客户端 | 仅 DeepWiki：讲透Agent/chatboxai_chatbox |
| ToolJet/ToolJet | 41227 | C | 低代码应用构建 | 仅 DeepWiki：讲透Agent/ToolJet_ToolJet |
| reworkd/AgentGPT | 36260 | C | 浏览器内自主 agent 组合 | 仅 DeepWiki：讲透Agent/reworkd_AgentGPT |
| jackwener/OpenCLI | 31049 | C | agent CLI 运行时 | 仅 DeepWiki：讲透Agent/jackwener_OpenCLI |
| kestra-io/kestra | 30219 | C | 事件驱动编排平台 | 仅 DeepWiki：讲透Agent/kestra-io_kestra |
| simstudioai/sim | 30132 | C | agent 工作流构建器 | 仅 DeepWiki：讲透Agent/simstudioai_sim |
| activepieces/activepieces | 25507 | C | 开源自动化替代（AI 工作流） | 仅 DeepWiki：讲透Agent/activepieces_activepieces |
| e2b-dev/E2B | 14833 | C | 代码执行沙箱云（48 页知识层） | 仅 DeepWiki：讲透Agent/e2b-dev_E2B |
| TencentCloud/CubeSandbox | 13237 | C | 腾讯沙箱基础设施（30 页知识层） | 仅 DeepWiki：讲透Agent/TencentCloud_CubeSandbox |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 概念入门：harness 是什么 | `work4ai/透视GitHub-Harness高星仓库全景.md` §3 概念卡 | 五子系统＋四层栈＋CAR 分解一页讲透 |
| 要数据佐证赛道判断 | 同上 §1 宏观统计＋§2 七赛道 | star 分桶/语言/年份/组织四维硬数据 |
| 学唯一深资产 openclaw | `讲透Understand队列/openclaw/README.md`＋`onboarding/` | 全链状态表＋勘误 11 条＋深读发现 |
| 选工作流/编排平台 | 本页 §2 仓表＋`AGENT-METHODOLOGY.md §2 D12` | 三问先行，显式图 vs 自主 loop 有裁决行 |
| 判「框架还是 harness」 | D12 选定方案行（L252）＋透视 L125 | 四件套本体论＋产业檄文双源 |
| 定部署与回滚纪律 | `AGENT-METHODOLOGY.md §2 D13`（L269-L280） | 钉版本/lineage/幂等/Saga＋codex 反面锚 |
| 沙箱实现深挖 | `讲透ClaudeCode-REA/06-permissions.md`（T12 线） | bwrap+seccomp/Seatbelt 的 OS 级实现（本页仓表仓均无此深度） |
| 学热重载/凭据传输工程 | `讲透Understand队列/openclaw/explain/` | IfCurrent 防 ABA、fd3 传输的源码级精讲 |

## 4 · 未决与盲区

- **两张清单 31 仓零深读**：L9工作流平台 18 仓 0A0B18C、L12运行时基建 13 仓 0A0B13C（`STATS.md L40、L43`）——n8n/dify/langflow 等主流平台本机全停 DeepWiki 知识层。
- **openclaw 的 Runtime 层没进图谱**：裁剪决策把 src/agents 全部（1711 非测试文件）留待增补轮（`讲透Understand队列/openclaw/README.md L23`）——「Runtime 层」恰是本主题核心，深读只覆盖 Gateway+Channels 主线。
- **透视报告是 2026-08-15 star 快照**：赛道增速极快（qm 三周 13.6k★），数字半衰期短；topic 标签自报存在蹭词（polyaxon 的 harness 指 ML 实验控制面）与漏标，结果偏低估而非高估（`透视GitHub-Harness高星仓库全景.md L158-L163`）。
- **沙箱线深度不足**：E2B/CubeSandbox/daytona/coder/dagger 全部 C 档；OS 级沙箱（bwrap+seccomp/Seatbelt）的实证知识在 Claude Code 逆向册而非本线任何仓。
- **层分类噪声**：open-webui/cherry-studio/chatbox 是聊天前端、casdoor 是身份认证，与工作流平台同层——18 层是关键词规则分类，单仓定位看 DeepWiki 原文。
- **仓表取舍**：12 仓未入表（screenpipe 22356★/MaxKB 23152★/coze-studio/LangBot/windmill/coder/dagger/casdoor/nasiko/cocoindex/superagent/macos-harness），去哪看全量见 `LAYERS.md` L9/L12 段。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（`layer12=L12运行时基建` ∪ `layer12=L9工作流平台` ∪ `openclaw/openclaw`，32 仓取 ★ 前 18＋沙箱专仓 E2B/CubeSandbox 补入）、`STATS.md`（12 层表 L40、L43）、`透视GitHub-Harness高星仓库全景.md`（其内 star 为 2026-08-15 快照，与本表 REPOS.tsv 口径不同源）。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`。本页未用 digest 锚。
- 转述声明：结论转述自上述源件，未部署验证任何平台；C 档仓定位转述自 DeepWiki 知识层；Anthropic 对照实验数字引自透视报告转述，未见原始实验记录。
