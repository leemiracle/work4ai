# 仅图谱仓一览（B 块最省档）

> **一句话**：核心范围里深度为 B（有 understand 图谱）、但没有审计卡／能力卡／onboarding／explain 的仓，材料不够写成仓一页——这里给「是什么、图谱多大、去哪读」。46 个里 8 个不是 agent 仓（见「范围噪声」），入表 38 个。
> 数据截止 2026-12-10。★／深度／图谱节点边／知识层页数取自 `REPOS.tsv`；「是什么」是仓库 README 的一个正文句（本地克隆，截 96 字；13 个仓的 README 开头是标题行、赞助位或提示语，按原文手工取句）；「层·步」取图谱文件自身的 `layers`／`tour` 长度。只转述、未重跑任何基准。

## 怎么用

- 知道仓名：在下表找；要读知识层去「去哪读」给的 DeepWiki 索引，要读图谱去 `REPOS.tsv` 的 `kg_path` 列（文件＝`<kg_path>/.understand-anything/knowledge-graph.json`）。
- 想要整页的机制转述：先看文末「建议升档」，或查 `topics/` 对应分册第 2 节的仓表行（训练库与研究 agent 两类在 T13／T11 里有现成条目）。
- DeepWiki 是二手文档，章节骨架可能把愿景写成现实；引用前回仓库 README 与源码核对。

## 框架与运行时（4）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| HKUDS/nanobot | 49644 | —／mcp-tools | — | 64 页 | A fast, self-hosted workspace for getting real work done with AI models—from your browser, termi… |
| openai/symphony | 27862 | —／coding-agent | 543/842·8 层·10 步 | 28 页 | Symphony turns project work into isolated, autonomous implementation runs, allowing teams to man… |
| camel-ai/owl | 20191 | L1框架／multimodal | 424/717·12 层·14 步 | 39 页 | 🦉 OWL: Optimized Workforce Learning for General Multi-Agent Assistance in Real-World Task Automa… |
| langchain-ai/open-swe | 11214 | L1框架／agent-framework | 321/580·13 层·14 步 | 59 页 | Elite engineering orgs like Stripe, Ramp, and Coinbase are building their own internal coding ag… |

## 训练库（2）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| microsoft/agent-lightning | 18950 | L1框架／training-data | 495/773·16 层·16 步 | 33 页 | 3,500-Line Lightweight Agentic RL Framework for Training Agents with Real Harnesses! |
| pytorch/rl | — | —／agent-rl-training | 2267/5854·10 层·13 步 | 64 页 | TorchRL is a PyTorch-native toolkit for reinforcement learning, decision making |

## 编码 agent（4）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| openai/codex-plugin-cc | 34712 | —／coding-agent | 213/373·16 层·16 步 | 25 页 | Codex plugin for Claude Code |
| stitionai/devika | 19555 | —／infra-platform | 238/441·14 层·14 步 | 21 页 | Devika - Agentic AI Software Engineer；README 自述仍在早期开发／实验阶段 |
| bytedance/trae-agent | 12199 | L2编码Agent／mcp-tools | 270/598·14 层·16 步 | 33 页 | Trae Agent is an LLM-based agent for general purpose software engineering tasks. It provides a p… |
| Doriandarko/claude-engineer | 11217 | —／apps-chat | 132/209·3 层·6 步 | 17 页 | A powerful self-improving AI Assistant designed for creating and managing AI tools with Claude 3… |

## 计算机使用与浏览器（4）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| feder-cr/Jobs_Applier_AI_Agent_AIHawk | 32415 | —／browser-computer-use | — | 22 页 | AIHawk: The first Jobs Applier AI Web Agent |
| alibaba/page-agent | 29672 | L3ComputerUse／mcp-tools | 431/695·14 层·16 步 | 87 页 | The GUI Agent Living in Your Webpage. Control web interfaces with natural language. |
| nanobrowser/nanobrowser | 14296 | L3ComputerUse／mcp-tools | 436/673·14 层·15 步 | 47 页 | Nanobrowser is an open-source AI web automation tool that runs in your browser. A free alternati… |
| openJiuwen-ai/computer-use | 3 | —／browser-computer-use | 3238/8174·16 层·16 步 | — | openJiuwen's computer-operation engine and agent: agents that read the screen, act on controls a… |

## 研究 agent（3）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| stanford-oval/storm | 31747 | —／eval-safety | 236/590·16 层·16 步 | 25 页 | STORM: Synthesis of Topic Outlines through Retrieval and Multi-perspective Question Asking |
| Alibaba-NLP/DeepResearch | 20138 | L11垂直领域／research-agent | 500/856·16 层·16 步 | 48 页 | We present Tongyi DeepResearch, an agentic large language model featuring 30.5 billion total par… |
| langchain-ai/open_deep_research | 12676 | L11垂直领域／research-agent | 194/373·5 层·8 步 | 22 页 | Deep research has broken out as one of the most popular agent applications. This is a simple, co… |

## 垂直与应用（4）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| TauricResearch/TradingAgents | 122355 | L11垂直领域／apps-chat | 189/416·14 层·15 步 | 53 页 | TradingAgents: Multi-Agents LLM Financial Trading Framework |
| NVIDIA/OpenShell-Research | 43 | —／apps-chat | 1284/1069·15 层·16 步 | — | OpenShell Research is where we build, document, and share research engineering work that uses Op… |
| NVIDIA/AI-Factory-Operations-Agent | 29 | —／agent-framework | 312/376·16 层·16 步 | — | Deploy specialized AI agents to investigate cluster issues and streamline governed AI factory op… |
| openJiuwen-ai/agent-plugin | 1 | —／agent-framework | 162/331·14 层·15 步 | — | JiuwenSwarm（九问蜂群）官方 plugin 插件包集合仓：对应 Hub 市场资产类型 agent-plugin，为智能体提供技能（skill）/ 工具（tool）/ 生命周期钩子（r… |

## 端侧工具调用模型（1）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| cactus-compute/needle | 14397 | —／eval-safety | 115/184·6 层·8 步 | 33 页 | Needle 2 is an open 45M-parameter model for tool calling, device use and structured extraction. … |

## 技能与教程（12）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| obra/superpowers | 308643 | —／coding-agent | 195/297·16 层·16 步 | 79 页 | Superpowers is a complete software development methodology for your coding agents, built on top … |
| anthropics/skills | 193813 | L10技能资源／eval-safety | 615/803·16 层·16 步 | 40 页 | Skills are folders of instructions, scripts, and resources that Claude loads dynamically to impr… |
| nextlevelbuilder/ui-ux-pro-max-skill | 142580 | —／mcp-tools | 455/595·12 层·15 步 | 39 页 | An AI skill that provides design intelligence for building professional UI/UX across multiple pl… |
| addyosmani/agent-skills | 116825 | L10技能资源／— | 84/192·13 层·16 步 | 47 页 | Production-grade engineering skills for AI coding agents. |
| shareAI-lab/learn-claude-code | 79527 | —／awesome-learn | 328/612·13 层·16 步 | 53 页 | Learn Claude Code -- A nano Claude Code-like agent, built from 0 to 1 |
| mvanhorn/last30days-skill | 65908 | —／mcp-tools | 1067/1751·13 层·15 步 | 37 页 | An AI agent-led search engine scored by upvotes, likes, and real money - not editors. |
| blader/humanizer | 62389 | —／prompt-skills | 3/3·3 层·13 步 | 26 页 | A skill for Claude Code and OpenCode that removes signs of AI-generated writing from text, makin… |
| huggingface/agents-course | 34836 | L10技能资源／awesome-learn | 440/2615·16 层·14 步 | 24 页 | The course is divided into 4 units. These will take you from the basics of agents to a final ass… |
| zarazhangrui/frontend-slides | 31563 | —／coding-agent | 185/260·10 层·14 步 | 56 页 | A coding-agent skill for creating stunning HTML presentations — from scratch or by converting Po… |
| phuryn/pm-skills | 27527 | —／apps-chat | 159/252·14 层·16 步 | 32 页 | PM Skills Marketplace: The AI Operating System for Better Product Decisions |
| google/skills | 21683 | —／mcp-tools | 141/194·13 层·16 步 | 28 页 | This repository contains Agent Skills for Google |
| ibelick/ui-skills | 10356 | —／infra-platform | 82/113·5 层·6 步 | 21 页 | Skills for Design Engineers |

## 资料与清单（3）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| x1xhlol/system-prompts-and-models-of-ai-tools | 144640 | L10技能资源／infra-platform | 137/103·11 层·16 步 | 114 页 | AI 工具系统提示词的收集仓（README 自述「the most comprehensive repository of AI system prompts」） |
| e2b-dev/awesome-ai-agents | 30917 | L10技能资源／awesome-learn | 5/2·4 层·13 步 | 12 页 | AI agent 清单仓（README：Welcome to our list of AI agents.） |
| awesome-opencode/awesome-opencode | 10782 | —／— | 162/290·9 层·10 步 | 34 页 | A curated list of plugins, themes, agents, and resources for Opencode. |

## 相邻（RAG 文档问答）（1）

| 仓 | ★ | 十二层／主题 | 图谱 | 知识层 | 是什么 |
|---|---|---|---|---|---|
| PromtEngineer/localGPT | 22200 | —／infra-platform | 313/592·14 层·16 步 | 32 页 | LocalGPT - Private Document Intelligence Platform |

## 去哪读（逐仓路径）

| 仓 | DeepWiki 索引（相对 `/data/usershare/ai/work4ai/`） | 图谱文件所在克隆 |
|---|---|---|
| HKUDS/nanobot | 讲透Data2补齐/HKUDS_nanobot/deepwiki/INDEX.md | — |
| openai/symphony | 讲透Data2补齐/openai_symphony/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/openai/symphony |
| camel-ai/owl | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/owl/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/owl |
| langchain-ai/open-swe | 讲透宇宙/05-侦/讲透AI-10K/langchain-ai__open-swe/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/langchain-ai/open-swe |
| microsoft/agent-lightning | 讲透宇宙/05-侦/讲透AI-10K/microsoft__agent-lightning/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent-lightning |
| pytorch/rl | 讲透宇宙/03-查/讲透rl/deepwiki/INDEX.md | /usr-data/data2/repos/pytorch-landscape/repos/rl |
| openai/codex-plugin-cc | 讲透Data2补齐/openai_codex-plugin-cc/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/openai/codex-plugin-cc |
| stitionai/devika | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/stitionai_devika/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/devika |
| bytedance/trae-agent | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/trae-agent/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/trae-agent |
| Doriandarko/claude-engineer | 讲透Data2补齐/Doriandarko_claude-engineer/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/claude-engineer |
| feder-cr/Jobs_Applier_AI_Agent_AIHawk | 讲透Data2补齐/feder-cr_Jobs_Applier_AI_Agent_AIHawk/deepwiki/INDEX.md | — |
| alibaba/page-agent | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/page-agent/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/page-agent |
| nanobrowser/nanobrowser | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/nanobrowser/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/nanobrowser |
| openJiuwen-ai/computer-use | — | /usr-data/data2/repos/agent-repos/openJiuwen-ai/computer-use |
| stanford-oval/storm | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/stanford-oval_storm/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/storm |
| Alibaba-NLP/DeepResearch | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/DeepResearch/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/DeepResearch |
| langchain-ai/open_deep_research | 讲透宇宙/05-侦/讲透AI-10K/langchain-ai__open_deep_research/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/langchain-ai/open_deep_research |
| TauricResearch/TradingAgents | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/TradingAgents/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/TradingAgents |
| NVIDIA/OpenShell-Research | — | /usr-data/data2/repos/agent-repos/NVIDIA/OpenShell-Research |
| NVIDIA/AI-Factory-Operations-Agent | — | /usr-data/data2/repos/agent-repos/NVIDIA/AI-Factory-Operations-Agent |
| openJiuwen-ai/agent-plugin | — | /usr-data/data2/repos/agent-repos/openJiuwen-ai/agent-plugin |
| cactus-compute/needle | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/cactus-compute_needle/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/needle |
| obra/superpowers | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/obra_superpowers/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/obra_superpowers |
| anthropics/skills | 讲透宇宙/05-侦/讲透AI-10K/anthropics__skills/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/anthropics/skills |
| nextlevelbuilder/ui-ux-pro-max-skill | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/nextlevelbuilder_ui-ux-pro-max-skill/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/nextlevelbuilder_ui-ux-pro-max-skill |
| addyosmani/agent-skills | 讲透宇宙/05-侦/讲透AI-10K/addyosmani__agent-skills/deepwiki/INDEX.md | /usr-data/data2/repos/ai-trending/agent-skills |
| shareAI-lab/learn-claude-code | 讲透Data2补齐/shareAI-lab_learn-claude-code/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/learn-claude-code |
| mvanhorn/last30days-skill | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/mvanhorn_last30days-skill/deepwiki/INDEX.md | /usr-data/data2/repos/ai-trending/last30days-skill |
| blader/humanizer | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/blader_humanizer/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/blader_humanizer |
| huggingface/agents-course | 讲透宇宙/05-侦/讲透AI-10K/huggingface__agents-course/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/huggingface/agents-course |
| zarazhangrui/frontend-slides | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/zarazhangrui_frontend-slides/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/zarazhangrui_frontend-slides |
| phuryn/pm-skills | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/phuryn_pm-skills/deepwiki/INDEX.md | /usr-data/data2/repos/ai-trending/pm-skills |
| google/skills | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/google_skills/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/google_skills |
| ibelick/ui-skills | 讲透宇宙/01-学/讲透Agent/讲透AgentEco/ibelick_ui-skills/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agent-skills/skills-repos/ibelick_ui-skills |
| x1xhlol/system-prompts-and-models-of-ai-tools | 讲透宇宙/05-侦/讲透AI-10K/x1xhlol__system-prompts-and-models-of-ai-tools/deepwiki/INDEX.md | /usr-data/data2/repos/ai-trending/system-prompts-and-models-of-ai-tools |
| e2b-dev/awesome-ai-agents | 讲透宇宙/01-学/讲透Agent/讲透agent-projects/awesome-ai-agents/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/agent-projects/awesome-ai-agents |
| awesome-opencode/awesome-opencode | 讲透Data2补齐/awesome-opencode_awesome-opencode/deepwiki/INDEX.md | /usr-data/data2/repos/awesome-opencode |
| PromtEngineer/localGPT | 讲透Data2补齐/PromtEngineer_localGPT/deepwiki/INDEX.md | /usr-data/data2/repos/agent-repos/repo/agent/awesome-agents/repos/localgpt |

## 范围噪声（不做页的）

核心范围里另有 32 个深度 B 的仓不成页：

- **AccumulateMore/CV**（★24165，主题被记作「awesome-learn」）：PyTorch 视频教程笔记（主题被关键词规则误判）。
- **qax-os/excelize**（★21025，主题被记作「science-bio」）：Go 的 Excel 读写库。
- **openai/gpt-oss**（★20498，主题被记作「mcp-tools」）：模型权重与推理库。
- **openai/tiktoken**（★19554，主题被记作「mcp-tools」）：分词器。
- **openai/shap-e**（★12265，主题被记作「mcp-tools」）：3D 生成模型。
- **huggingface/huggingface_hub**（★4024，主题被记作「mcp-tools」）：Hub 客户端库。
- **NVIDIA/OWL**（★47，主题被记作「mcp-tools」）：OptiX 便利库。
- **NVIDIA/Dependency-Patterns**（★1，主题被记作「coding-agent」）：C 工程依赖模式演示。
- **当初就剔除的 24 个**（有 onboarding，12-09 定 A 块清单时按「非 agent 仓」整批剔除）：其中 20 个确实不是 agent 仓——NVIDIA 的系统库、驱动与测试框架 19 个（Megatron-LM、stdexec、MatX、kvpress、jetson-gpio、torch-harmonics、soma-retargets、NVTX、logits-processor-zoo、recsys-examples、optix-toolkit、nvidia-modprobe、ACCV-Lab、go-ratelimit、spdm、nv-bmc-shmem、nvidia-monitor-eventing、GreenLiT、remote-media）＋ `NVIDIA/personaplex`（语音运行时）；**另 4 个是漏网的 agent 相邻仓**（筛选条件卡在「有 explain」，它们只有 onboarding），见「建议升档」末段。

**噪声的来源**：`scope=core` 把 a-tier 图谱队列与 agent-repos 打分表的行按关键词主题收进来，关键词规则有约 ±10% 的误判（`README.md` §6 早有记录）。要收紧就得改生成器并重算全表，六处公开索引的计数都要回填——留到下一次数据刷新。

## 建议升档（值得写整页的 14 个）

图谱够大、是 agent 本体、且 `topics/` 里只有仓表行没有机制转述的：`openai/symphony`、`HKUDS/nanobot`（图谱在做，见 agent 线 understand 轮）、`camel-ai/owl`、`langchain-ai/open-swe`、`alibaba/page-agent`、`nanobrowser/nanobrowser`、`openJiuwen-ai/computer-use`、`bytedance/trae-agent`、`microsoft/agent-lightning`、`Alibaba-NLP/DeepResearch`、`openai/codex-plugin-cc`、`NVIDIA/OpenShell-Research`、`stitionai/devika`、`cactus-compute/needle`。技能与教程类（12 个）不建议逐仓成页，T08 已按主题覆盖。

**A 块清单漏掉的 4 个（有 onboarding，材料够整页，建议直接补页）**：`SakanaAI/AI-Scientist`（自主科研 agent，★14824，图谱 476/1241）、`NVIDIA/NeMo-Agent-Toolkit-UI`（NeMo Agent Toolkit 的官方前端，★110）、`NVIDIA/GenerativeAIExamples`（生成式 AI 示例集，★4218，图谱 2660/3328）、`NVIDIA/LogSage`（LLM 驱动的训练日志根因分析，★5）。

## 口径

- 入表 38＝46−8；分类是人工按仓库 README 判的，不是 `topic18` 列（那一列有误判，表里照录）。
- 「知识层」为「—」的 4 个仓只有图谱、没有 DeepWiki；`HKUDS/nanobot` 相反（64 页知识层，图谱在做、`kg_path` 为空）。
- 本文件不是仓一页：不进 `--check-repo-pages` 机检清单，也不计入知识单元数。
