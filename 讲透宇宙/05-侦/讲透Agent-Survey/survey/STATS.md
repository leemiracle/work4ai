# agent-survey 机算全景 · STATS

- 生成时刻：2026-12-10 20:36:48
- 输入行数：S1=2554 S2=264 S3=201 S4=201 S5=80 S5b=80 K1=41 K2封面=44 K2别名=9 K3=160 K4根=20 K5主表=167 K6行=13 K7=10
- 扫描单元总数：12844（slug 解析失败 3443）
- 知识单元数：201（seed 160 + agentic-books 41）
- 仓库行：2029（core 1203 / adjacent 826）

## 仓库总表

| scope | A | B | C | D | 合计 |
|---|---|---|---|---|---|
| core | 52 | 106 | 928 | 117 | 1203 |
| adjacent | 0 | 101 | 365 | 360 | 826 |
| 合计 | 52 | 207 | 1293 | 477 | 2029 |

- 深度合计：A=52 B=207 C=1293 D=477

| tier | A | B | C | D | 合计 |
|---|---|---|---|---|---|
| A | 16 | 122 | 284 | 0 | 422 |
| B | 0 | 19 | 318 | 5 | 342 |
| C | 0 | 60 | 551 | 470 | 1081 |
| （无 stars） | 36 | 6 | 140 | 2 | 184 |

## 按层

### 12 层（layer12）

| 层 | 仓数 | A | B | C | D |
|---|---|---|---|---|---|
| L1框架 | 32 | 2 | 6 | 24 | 0 |
| L2编码Agent | 18 | 3 | 4 | 11 | 0 |
| L3ComputerUse | 17 | 0 | 6 | 11 | 0 |
| L4MCP协议 | 18 | 0 | 2 | 16 | 0 |
| L5RAG检索 | 17 | 1 | 2 | 14 | 0 |
| L6记忆状态 | 11 | 0 | 0 | 11 | 0 |
| L7评测观测 | 11 | 0 | 1 | 10 | 0 |
| L8多智能体 | 10 | 1 | 0 | 9 | 0 |
| L9工作流平台 | 18 | 0 | 0 | 18 | 0 |
| L10技能资源 | 19 | 0 | 7 | 12 | 0 |
| L11垂直领域 | 18 | 0 | 4 | 14 | 0 |
| L12运行时基建 | 13 | 0 | 0 | 13 | 0 |

### harness 7 层（hlayer7）

| 层 | 仓数 | A | B | C | D |
|---|---|---|---|---|---|
| L1AgentHarness | 24 | 2 | 1 | 21 | 0 |
| L2DSH生态 | 15 | 0 | 0 | 12 | 3 |
| L3方法论 | 12 | 0 | 0 | 9 | 3 |
| L4评测Harness | 10 | 0 | 1 | 7 | 2 |
| L5专用Harness | 12 | 0 | 1 | 10 | 1 |
| L6CICD | 4 | 0 | 0 | 1 | 3 |
| L7归档注意 | 3 | 0 | 0 | 2 | 1 |

### 核心仓（不在 12 层与 harness 线）按 topic18

| topic18 | 仓数 |
|---|---|
| mcp-tools | 339 |
| （无 topic） | 175 |
| coding-agent | 64 |
| agent-framework | 62 |
| research-agent | 48 |
| apps-chat | 40 |
| rag-memory | 38 |
| other | 34 |
| infra-platform | 27 |
| prompt-skills | 24 |
| awesome-learn | 20 |
| browser-computer-use | 12 |
| multimodal | 12 |
| agent-rl-training | 9 |
| eval-safety | 7 |
| gpu-systems-llm | 6 |
| science-bio | 4 |
| training-data | 3 |
| robotics-sim | 2 |
| research-artifact | 1 |

## 缺口清单

### ① stars≥10000 且 depth=D（0，列前 50）

- （无）

### ② stars≥10000 且图谱未成 graph∉{DONE,YES,graph,kg}（288，列前 50）

- n8n-io/n8n ★210348 graph=NO
- microsoft/markitdown ★195154 graph=NO
- langgenius/dify ★161075 graph=TODO
- open-webui/open-webui ★158528 graph=NO
- langflow-ai/langflow ★156585 graph=NO
- farion1231/cc-switch ★154054 graph=（空）
- Shubhamsaboo/awesome-llm-apps ★144531 graph=NO
- openai/codex ★135104 graph=TODO
- microsoft/generative-ai-for-beginners ★122439 graph=TODO
- thedotmack/claude-mem ★116636 graph=NO
- google-gemini/gemini-cli ★108807 graph=NO
- D4Vinci/Scrapling ★102258 graph=NO
- ruvnet/RuView ★101598 graph=TODO
- NationalSecurityAgency/ghidra ★98869 graph=（空）
- punkpeye/awesome-mcp-servers ★97669 graph=NO
- pbakaus/impeccable ★95513 graph=TODO
- infiniflow/ragflow ★94098 graph=TODO
- All-Hands-AI/OpenHands ★93024 graph=-
- microsoft/ML-For-Beginners ★91860 graph=TODO
- Lum1104/Understand-Anything ★91678 graph=-
- opencv/opencv ★91373 graph=TODO
- unclecode/crawl4ai ★87294 graph=NO
- datawhalechina/hello-agents ★86879 graph=TODO
- lobehub/lobehub ★85209 graph=TODO
- ruvnet/ruflo ★81595 graph=（空）
- santifer/career-ops ★81325 graph=-
- dair-ai/Prompt-Engineering-Guide ★80024 graph=NO
- microsoft/ai-agents-for-beginners ★79526 graph=NO
- ComposioHQ/awesome-claude-skills ★79371 graph=NO
- openai/openai-cookbook ★76866 graph=TODO
- colbymchenry/codegraph ★75908 graph=TODO
- rohitg00/ai-engineering-from-scratch ★75605 graph=TODO
- usestrix/strix ★75215 graph=NO
- cline/cline ★71575 graph=TODO
- daytonaio/daytona ★71323 graph=NO
- ZhuLinsen/daily_stock_analysis ★71134 graph=TODO
- asgeirtj/system_prompts_leaks ★71051 graph=（空）
- microsoft/AI-For-Beginners ★70369 graph=TODO
- mem0ai/mem0 ★68898 graph=NO
- openinterpreter/openinterpreter ★68872 graph=NO
- upstash/context7 ★64712 graph=NO
- sansan0/TrendRadar ★63615 graph=NO
- BerriAI/litellm ★63201 graph=NO
- microsoft/autogen ★61800 graph=TODO
- crewAIInc/crewAI ★60832 graph=NO
- MemPalace/mempalace ★60540 graph=NO
- FoundationAgents/OpenManus ★58962 graph=NO
- HKUDS/DeepTutor ★58733 graph=NO
- HKUDS/CLI-Anything ★58476 graph=（空）
- hesreallyhim/awesome-claude-code ★57891 graph=NO

### ③ S2 DOING 行（7）

- obra/superpowers
- anthropics/skills
- x1xhlol/system-prompts-and-models-of-ai-tools
- HKUDS/nanobot
- android/architecture-samples
- android/compose-samples
- SakanaAI/AI-Scientist

### ④ S1 TRUE_100 但无同 slug 扫描单元（0，列前 20 例）


### ⑤ slug_src=unresolved 且单元在 agent 组前缀下（36，列前 30 例）

- 讲透宇宙/05-侦/讲透browser-use/agent-studio
- 讲透宇宙/05-侦/讲透browser-use/agentenv-framework
- 讲透宇宙/05-侦/讲透browser-use/awesome-projects
- 讲透宇宙/05-侦/讲透browser-use/browser-agent-template
- 讲透宇宙/05-侦/讲透browser-use/browser-harness-tui
- 讲透宇宙/05-侦/讲透browser-use/browser-use-examples
- 讲透宇宙/05-侦/讲透browser-use/browser-use-rsi
- 讲透宇宙/05-侦/讲透browser-use/browser-worlds-tinker-rl
- 讲透宇宙/05-侦/讲透browser-use/chat-ui-example
- 讲透宇宙/05-侦/讲透browser-use/contact-use
- 讲透宇宙/05-侦/讲透browser-use/docs
- 讲透宇宙/05-侦/讲透browser-use/evaluation-endpoint
- 讲透宇宙/05-侦/讲透browser-use/eve
- 讲透宇宙/05-侦/讲透browser-use/gemini-demo
- 讲透宇宙/05-侦/讲透browser-use/go-harnessless
- 讲透宇宙/05-侦/讲透browser-use/media
- 讲透宇宙/05-侦/讲透browser-use/mix-eval-go
- 讲透宇宙/05-侦/讲透browser-use/n8n-nodes-browser-use
- 讲透宇宙/05-侦/讲透browser-use/nicehack69
- 讲透宇宙/05-侦/讲透browser-use/online-mind2web
- 讲透宇宙/05-侦/讲透browser-use/open-duet
- 讲透宇宙/05-侦/讲透browser-use/plugin-marketplace
- 讲透宇宙/05-侦/讲透browser-use/plugins
- 讲透宇宙/05-侦/讲透browser-use/profile-use-releases
- 讲透宇宙/05-侦/讲透browser-use/stress-tests
- 讲透宇宙/05-侦/讲透browser-use/studio-pair
- 讲透宇宙/05-侦/讲透browser-use/template-library
- 讲透宇宙/05-侦/讲透browser-use/usercontent-host
- 讲透宇宙/05-侦/讲透browser-use/vc-use
- 讲透宇宙/05-侦/讲透browser-use/webagents.md

### ⑥ clone_kind 与 S3 shallow/git 交叉不一致（0，列前 20 例）

- （无）

## 知识单元

| kind | 单元数 |
|---|---|
| audit | 5 |
| book | 15 |
| card | 14 |
| case | 6 |
| deepread | 2 |
| doc | 30 |
| index | 22 |
| ledger | 2 |
| paper | 2 |
| record | 1 |
| repo-page | 47 |
| selfbuilt | 7 |
| series | 22 |
| skill | 8 |
| synth | 3 |
| topic | 15 |

- 总字节：1,597,608,344；总文件数：38,555
- K3 path 不存在：0（应为 0）；K1 path 不存在：0

