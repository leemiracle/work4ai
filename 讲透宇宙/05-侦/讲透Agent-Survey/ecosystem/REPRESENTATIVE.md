# 代表性项目深析（agent-repos 生态）

> 选样逻辑：A 层 star 头部 × 主题多样性 × 本轮新收录增量（HKUDS/prompt 组）。架构骨架全部取自本地 DeepWiki 产物 INDEX（讲透*/），页数=结构全层级页数；星数为 2026-10~11 快照。与二进制逆向/精读既有资产互链。

## 1. openclaw/openclaw — 393k★ · 个人 agent 操作系统（apps-chat 类目下的"平台"）

DeepWiki 10 页骨架：Overview / **Gateway / Agent Runtime / Messaging Channels** / Extensions / **Native Clients & Nodes** / Security / Build & Release / Development / Glossary（+结构外：Browser Automation、Command System）。

解读：本质是"把 agent 装进消息基础设施"——Gateway 收口多消息通道（Telegram/Discord/WhatsApp 类），Agent Runtime 承载循环，Nodes 提供常驻宿主。32k 文件的 TypeScript 巨仓（本仓群 11 个巨仓之一），是 2026"个人 AI 助理常驻化"路线的代表实现。工程看点：Messaging Channels 与 Extensions 的解耦、Security 单列一章（个人 agent 的权限模型是第一公民）。产物：`讲透AgentEco/openclaw_openclaw/deepwiki/`。

## 2. obra/superpowers — 309k★ · Claude Code 技能生态的事实标准

12 页骨架：Overview / Getting Started / **Core Concepts / Architecture** / Platform-Specific Features / Development Workflows / **Key Skills Reference / Creating Skills** / **Testing Infrastructure** / Technical Reference / Visual Companion Server Internals / Glossary。

解读：把"技能=版本化指令+脚手架"工程化——Creating Skills 独立成章说明其主价值是**教用户造技能而非自带技能**；Testing Infrastructure 成章（技能的验收脚本化）是它在 30 万 star 竞争里活下来的差异点。与 anthropics/skills（185k★）、mattpocock/skills（307k★）构成本仓群 skills 三极，直接喂饱了 mcp-tools 主题 97% 的 DeepWiki 收录率。产物：`讲透AgentEco/obra_superpowers/deepwiki/`。

## 3. deepseek-ai/deepseek-harness — 266k★ · Agent harness 的"参考架构"开源

本仓群最富深度知识资产的仓：`讲透DeepSeek-Harness/`（DeepWiki 39 页 + onboarding 5088 字 + explain 14 篇 + 0.2 版 DELTA onboarding）。核心洞见（既有深读钉版）：**capability seam 三角色协议**（Service Definition+Provider+Consumer）、**surface/log-only 持久事件二分**（"模型可见⟺已记录"）、**agent 循环本身也是插件**（ctx.agentLoop 是唯一 bundle 角色）。harness-engineering skill 即蒸馏自此线。2026-11 巨量更新至 0.2.2-alpha.3，值得跟踪其 docs 22 主题（capability-seams/agent-lifecycle/tool-execution-pipeline）。

## 4. ultraworkers/claw-code — 195k★ · Rust 实现的 coding agent + Python 移植现场

6 页骨架 + 4 结构外页：Overview / **Rust Implementation / Python Porting Workspace** / Configuration and Permissions / Testing and CI /（x）Model Compatibility and Provider Routing / Recovery Recipes and Branch Management / **Session Management and Compaction** / Slash Commands。

解读：罕见地把"**Rust 内核 + Python 移植工作区**"并列成章——一份活体移植实验记录；Session Management and Compaction 成章印证 2026 coding agent 的真战场是上下文生命周期（会话压缩/恢复配方 Recovery Recipes）。产物：`讲透AgentEco/ultraworkers_claw-code/deepwiki/`。

## 5. f/prompts.chat — 177k★ · 提示词的"应用化"而非"集合化"

13 页骨架：Overview / Getting Started / **Core Architecture / Prompt System / User System / Content Discovery / Educational Content** / Internationalization / UI & Theming / **Admin System** / Developer Tools & APIs / Configuration / Deployment。

解读：与 leaked-system-prompts（15k★，纯集合）不同，prompts.chat 是**全栈提示词平台**——Prompt System（提示词数据模型）+ User System（账户/投票）+ Content Discovery（检索）+ Educational Content（教学分层）+ i18n。骨架证明"提示词工程"已产品化为一个有后台、API、主题系统的完整 web 应用。本轮新抓。产物：`讲透prompt/prompts.chat/deepwiki/`。

## 6. openai/codex — 132k★ · 官方 coding agent 的开源本体

产物：`讲透openai/codex/deepwiki/`（同族：codex-universal 1101★、codex-action、codex-security、codex-plugin-cc——openai org 在本仓群形成 codex 子生态 5 连）。与 anthropics/claude-code（154k★，9 页骨架：Core Systems / **Built-in Mods / Official Plugins** / GitHub Automation / Claude Gateway——注意 DeepWiki 视角下其 Mods/Plugins/Gateway 是开源仓的组织结构）对照阅读，是研究两大厂商 coding agent 形态差异的一手材料。claude-code 另有本机 REA 逆向 14 册资产（`讲透ClaudeCode-REA/`，工具 80/权限六模式/hooks 33 事件等二进制实证），文档 vs 二进制差集是独有知识。

## 7. langgenius/dify — 160k★ · 工作流编排平台范式

产物：`讲透dify/deepwiki/`（10-26 轮 repo-dify 平铺）。与 openclaw 的消息中心范式、superpowers 的技能范式并列的第三范式：**可视化工作流编排**（LLM app 的低代码平台）。infra-platform 主题 A 层 26 仓的中枢。

## 8. huggingface/transformers — 168k★ · 分层教科书级骨架

10 页骨架：Overview / **Core Architecture / Model Architectures** / Tokenization / Text Generation / Training / **Quantization / Distributed & Parallel Inference / Attention Backends & Kernel Integration** / Pipelines。

解读：骨架本身就是一份推理栈课程大纲——量化、分布式推理、注意力后端与 kernel 集成独立成章，说明 2026 版 transformers 的复杂度重心已从"模型定义"移到"推理系统集成"。gpu-systems-llm 主题（376 仓）的上游根。

## 9-11. HKUDS 实验室三连（本轮新抓 21 仓的精华）

**LightRAG — 40.6k★**：11 页骨架 Overview / **Core RAG Engine / LLM and Embedding Providers / Storage Backends / Document Ingestion Pipeline** / REST API Server / Web UI / Deployment /（x）**Native DOCX Parser and Smart Heading**。图谱 RAG 的参考实现；Providers+Storage 双解耦层是可复用的架构模式。HKUDS 系（LightRAG/MiniRAG 2k/VideoRAG 3.5k/RAG-Anything 24.5k）构成 RAG 演进光谱：从核心引擎到多模态到 Anything 级封装。

**CLI-Anything — 58.5k★**：10 页骨架含 **The 7-Phase Generation Pipeline / Generated CLI Architecture / Application Harness Examples / CLI-Anything Hub**（+结构外：Claude Code Plugin、Codex Skill）。定位是"**自动生成 CLI 工具的 harness**"，且已内建 Claude Code/Codex 双平台适配——生成型工具×agent 平台桥接的独特样本。

**DeepTutor — 57.2k★**：骨架含 **Intelligent Agent Modules / Knowledge and RAG System / Partners (Persistent AI Companions)**——"常驻 AI 学伴"方向，Partners 持久陪伴实体独立成章是其差异点；与 openclaw 的常驻路线对照（消息通道驱动 vs 教学关系驱动）。

## 12. 国家安全局也开源：NationalSecurityAgency/ghidra — 98.9k★

61 页 TRUE_100。逆向工程框架（Java/ANSI C）。在本仓群的意义有二：①manifest-ar 曾漏收的顶层散仓，本轮补探即收录（说明**漏收比未收录更值得防**——枚举完整性 > 收录率）；②与本机 REA 工具链（`/usr-data/data1/reverse/rea`）互为补充的逆向基础设施。产物：`讲透ghidra/deepwiki/`。

---

**横向小结**：头部项目呈现三种"平台化"路线——消息基础设施化（openclaw）、技能生态化（superpowers/skills 三极）、工作流编排化（dify）；而 coding agent 赛道已进入内核工程深水区（claw-code 的移植现场/claude-code 的 Mods-Plugins 架构/codex 家族）。HKUDS 展示了单一实验室如何以 RAG 为轴心长出全谱产品。

## 13-17. 改名仓新家五连（2026-11-09 追加轮，全部 TRUE_100）

改名是高星项目的常态（org 转移/品牌重塑），旧 slug 的 DeepWiki 快照会永久滞留——**新家重新进线**是唯一正解。

**crewAIInc/crewAI — 60.7k★ · 双编排范式并存**（79 页）：骨架最有信息量的是 **Crews（自主编排）与 Flows（事件驱动编排）并列成章**——2026 主流框架都长出了"声明式多智能体"与"代码优先工作流"双引擎（对照 langgraph 的 graph vs openclaw 的消息通道）；Memory and Knowledge Systems + Observability 独立成章说明生产化成熟度。产物：`讲透agent-projects/crewAI/deepwiki/`。

**run-llama/llama_index — 52.9k★ · 集成层即产品**（64 页）：9 章骨架里 **Vector Store/Embedding/Data Connectors 三章 Integrations** 占据核心——LlamaIndex 的本质是"LLM 数据接入的适配器矩阵"，Agent System 与 Workflow System 反而是后加层。与 DeepWiki 视角的 transformers（推理栈集成）对照：两者都是"集成面=主产品面"的架构。

**letta-ai/letta — 25.4k★ · 记忆系统的最小骨架**（10 页）：前身 MemGPT。骨架只有 Overview/**Repository Structure and Migration**/Governance/Glossary 四章——DeepWiki 对这个仓的索引很薄（10 页 vs crewAI 79 页），**"Repository Structure and Migration"成章是改名史的直接印记**；记忆系统本体的知识要看代码而非 wiki。

**agno-agi/agno — 43.1k★ · 框架即操作系统叙事**（100 页）：骨架出现 **Learning Machine / AgentOS Runtime / Company OS** 三级递进章——把 agent 框架写成"个人→运行时→组织 OS"的进化叙事是 agno 的市场差异化；Knowledge and Storage 与 Tool Ecosystem 常规。100 页的体量=全五家最深。

**eosphoros-ai/DB-GPT — 20.3k★ · 数据库×LLM 的完整分层**（62 页）：骨架是教科书级分层——**dbgpt-core / SMMF（模型管理）/ RAG / Agent / Datasource Connectors / Next.js 前端 / REST SDK** 九层，从内核到前端全栈自持；"用 LLM 重做一遍数据库工具链"的野心在章节名里一目了然。

**五连横向**：crewAI（双编排）与 agno（OS 叙事）走平台化、llama_index 走集成矩阵、DB-GPT 走垂直全栈、letta 单点（记忆）——A 层 agent 框架的五个差异化生存策略样本。
