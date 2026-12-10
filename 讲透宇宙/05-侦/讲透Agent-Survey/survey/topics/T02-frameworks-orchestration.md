# T02 · agent 框架与编排（agent 知识分册）

> **一句话定位**：多 agent 框架（pip install 后写应用的库层）怎么选、循环与编排放在哪一层的工程线；本机最深的资产是三框架（agentscope／camel／MetaGPT）十一维源码对照卡；`REPOS.tsv` 现筛 L1框架 32 仓（A2／B6／C24）。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 我们已经知道什么

- **框架不替你做架构**：「框架不是架构：state model、tool boundaries、data contracts、safety rules 四件套才是架构本体」——选型先问需求（agent 数量、工具复杂度、可观测性需求），品牌放最后（`AGENT-METHODOLOGY.md §1 L34`）。
- **选型顺序律（D12 主表）**：原型期＝单 agent loop（裸 SDK／自研 harness），不要一上来就上多 agent 框架；要「确定性外壳包住自主内核」的形态时，crewAI 双引擎（Crews 自主＋Flows 事件驱动）是备选（`AGENT-METHODOLOGY.md §2 D12 L252、L261`）。
- **库形态与 CLI 型 harness 不同层，不直接混比**：agentscope／camel／MetaGPT 均为库/框架形态（pip install 后 SDK 写应用），与 CLI 型 harness 分属两层（`_kb/digest/card-p3-understand-framework-compare.md L17`，digest）。
- **最根本的抽象分叉在「agent 是什么」**：agentscope=ReActAgent、camel=ChatAgent（6430 行 138 方法）、MetaGPT=Role——前两者是「对话智能体」、MetaGPT 是「工位」（`_kb/digest/card-p3-understand-framework-compare.md L18`，digest）。
- **循环放哪有三种答案**：agentscope 循环全在 agent 内（max_iters 默认 10）；camel `step()`=一轮、外部工具调用即 break 返回调用方；MetaGPT 循环在 Team 层（n_round=3）＋超预算抛 NoMoneyException；循环内聚度排序 agentscope＞MetaGPT＞camel（`_kb/digest/card-p3-understand-framework-compare.md L19`，digest）。
- **编排三范式**：agentscope pipeline 是句法糖非执行引擎；camel 协议对象持拓扑、唯一把失败恢复当一等公民；MetaGPT 拓扑=cause_by 消息路由表、无主消息只 warning 静默丢（`_kb/digest/card-p3-understand-framework-compare.md L20`，digest）。
- **模型层三接缝与唯一的框架级输出修复器**：agentscope 方言隔离在 formatter 七族；camel 元类统一注入横切；MetaGPT 反向注册＋`__missing__` 静默回退 OPENAI，其 repair 闭环改写 retry_state 注入下一轮＝三仓唯一（`_kb/digest/card-p3-understand-framework-compare.md L21`，digest）。
- **安全集体不及格**：三仓都没有权限模型、安全默认交给应用；camel require_confirm 默认开但空回车当同意；MetaGPT CI 用 pull_request_target＋frpc 反向 SSH 隧道（`_kb/digest/card-p3-understand-framework-compare.md L22`，digest）。
- **持久化三仓全是半成品**：agentscope state_dict 最好但 session 零消费者、camel 文件粒度、MetaGPT 恢复链丢账本；「何时存、幂等重放」谁都没解（`_kb/digest/card-p3-understand-framework-compare.md L23`，digest）。
- **可观测三种接线＝D13 三层次**：MetaGPT 接控制流（max_budget 默认 10 美元超限停机）、camel 接计量、agentscope 接基础设施（OTel）（`_kb/digest/card-p3-understand-framework-compare.md L24`，digest）。
- **三仓都没有 agent 行为级回归测试设施**：断言「N 步内完成／某工具被调用」的 harness 级 eval 缺位（`_kb/digest/card-p3-understand-framework-compare.md L25`，digest）。
- **生态位：框架已让出 star 巅峰**：agent-framework 主题 81 仓（A16／B30）DeepWiki 覆盖 82%（`SYNTHESIS/REPORT.md L54`）；A 层前 20 名中 coding-agent+skills 类占 11 席，超过经典框架——「个人 coding agent＋技能生态」是当前社区价值共识中心（`SYNTHESIS/REPORT.md L67`）。

## 2 · 关键仓（20 个，数据取自 REPOS.tsv）

| 仓 | ★ | 深度 | 一句话定位 | 去哪读 |
|---|---|---|---|---|
| langchain-ai/langchain | 149429 | B | 框架生态母仓；仅图谱层，本分册未读 | 讲透AI-10K/langchain-ai__langchain |
| microsoft/autogen | 61800 | C | 微软多 agent 对话框架；图谱列未成（`STATS.md L132`） | 仅 DeepWiki：讲透AgentEco/microsoft_autogen |
| crewAIInc/crewAI | 60832 | C | 双编排引擎：Crews 自主协作＋Flows 事件驱动（`REPRESENTATIVE.md L67`） | 讲透agent-projects/crewAI |
| FoundationAgents/OpenManus | 58962 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/FoundationAgents_OpenManus |
| run-llama/llama_index | 52885 | C | 「集成层即产品」：数据框架定位（`REPRESENTATIVE.md L69`） | 讲透agent-projects/llama_index |
| langchain-ai/langgraph | 44882 | C | 图状态编排；仅知识层，未读 | 仅 DeepWiki：讲透Agent/langchain-ai_langgraph |
| agno-agi/agno | 43180 | C | Learning Machine→AgentOS Runtime→Company OS 三级递进（个人→运行时→组织 OS）（`REPRESENTATIVE.md L73`） | 讲透agent-projects/agno |
| stanfordnlp/dspy | 39026 | C | 声明式编程范式框架；仅知识层，未读 | 仅 DeepWiki：讲透AgentEco/stanfordnlp_dspy |
| agentscope-ai/agentscope | 35895 | A | 阿里多 agent 框架：单智能体内核完备＋OTel 生产配套；P3 对照卡深研对象（`_kb/digest/card-p3-understand-framework-compare.md L26`，digest） | card-p3-understand-framework-compare |
| langchain-ai/deepagents | 31254 | C | 仅知识层，未读 | 仅 DeepWiki：讲透Agent/langchain-ai_deepagents |
| openai/openai-agents-python | 30645 | C | 官方极简 SDK；仅知识层，未读 | 仅 DeepWiki：讲透Agent/openai_openai-agents-python |
| huggingface/smolagents | 30346 | B | CodeAgent 路线；仅图谱层，未读 | 讲透AI-10K/huggingface__smolagents |
| mastra-ai/mastra | 29494 | C | TS 框架；仅知识层，未读 | 仅 DeepWiki：讲透AgentEco/mastra-ai_mastra |
| microsoft/semantic-kernel | 28762 | C | 仅知识层，未读 | 仅 DeepWiki：讲透AgentEco/microsoft_semantic-kernel |
| deepset-ai/haystack | 26999 | C | 管道式 NLP/agent 框架；仅知识层，未读 | 仅 DeepWiki：讲透AgentEco/deepset-ai_haystack |
| google/adk-python | 22198 | C | Google 官方 Agent Development Kit；仅知识层，未读 | 讲透agent-projects/adk-python |
| openai/swarm | 22130 | B | 教学性质 handoff 极简实现；仅图谱层，未读 | 讲透AI-10K/openai__swarm |
| pydantic/pydantic-ai | 21182 | C | 类型优先 agent 框架；仅知识层，未读 | 仅 DeepWiki：讲透Agent/pydantic_pydantic-ai |
| camel-ai/owl | 20191 | B | 多智能体研究框架（camel 家族应用层）；仅图谱层，未读 | 讲透agent-projects/owl |
| camel-ai/camel | 18033 | A | 生态宽度之王、细节 bug 密度也最高；P3 对照卡深研对象（`_kb/digest/card-p3-understand-framework-compare.md L26`，digest） | card-p3-understand-framework-compare |

深度口径：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆或清单。

## 3 · 按需求去哪读

| 你要… | 读什么 | 为什么是它 |
|---|---|---|
| 入门：要不要用框架 | `AGENT-METHODOLOGY.md §2 D12 L248-263` | 选型顺序律主表：原型期单 agent loop、何时才升级到框架、crewAI 备选项 |
| 选型：三大框架机制横评 | `_kb/digest/card-p3-understand-framework-compare.md L29-47` → `projects/p3-understand-framework-compare.md` | 11 个 D 维逐条对照的入口地图，每维带源码行锚 |
| 选型：按基础设施需求挑 | 同上卡 `L52`（横向对照表入口） | 要 OTel／预算熔断／失败恢复／检索降本时按行查表 |
| 动手：编排机制抄谁 | 同上卡 `L19-20` | 循环三种放法＋编排三范式，含各自坑位（pipeline 句法糖／静默丢消息） |
| 深挖：已知 bug 与勘误 | 同上卡 `L53`（E1-E19 勘误复核表入口） | 19 条勘误已复核全中，避坑清单 |
| 深挖：值得自研 harness 抄的机制 | 同上卡 `L54`（十三条设计启示入口） | 13 条带源码锚的设计启示 |
| 理解框架层与 harness 层分界 | `透视GitHub-Harness高星仓库全景.md L114-121` | 四层栈（prompt→context→loop→graph）定位框架在哪一层 |
| 改名仓考据（crewAI／llama_index／agno） | `SYNTHESIS/REPRESENTATIVE.md L63-77` | 五个改名仓新家的一句定位与迁移叙事 |
| 看框架赛道生态位 | `SYNTHESIS/REPORT.md L54、L66-67` | 主题版图里框架仓的覆盖与 star 结构（已被 coding-agent 反超） |

## 4 · 未决与盲区

- P3 对照卡版本时效：三仓 HEAD 停 2026 年 1-3 月，上游近况未核实（`_kb/digest/card-p3-understand-framework-compare.md L57`，digest）；未覆盖项 11 条（图谱零查询、D6/D10/D14 未单列等，同卡 L58）。
- 头部框架本机无深研：langchain 仅 B 图谱未读；autogen／langgraph／dspy／OpenManus 等 24 仓仅 C 知识层（`STATS.md L32`），选型结论不可下。
- autogen 图谱列未成（`STATS.md L132`），微软系多 agent 线缺一手图谱。
- 「camel 细节 bug 密度最高」是横向相对结论，单仓引用需回源码锚核实（`_kb/digest/card-p3-understand-framework-compare.md L26`，digest）。
- P3 卡验收时主会话就地更正 25 处（行号漂移 7 组、计数修正 6 类）——引用其计数时以源件最新版为准（同卡 L59）。
- 星数为 2026-10~11 快照（`SYNTHESIS/REPRESENTATIVE.md L3`），框架赛道名次变动快，引用前对 `REPOS.tsv` 现值。

## 5 · 口径

- 本页数字来源：`REPOS.tsv`（第 6 列 layer12=L1框架，共 32 仓；A 档 2 仓 agentscope／camel 为 P3 卡深研对象必进，其余按第 4 列 ★ 降序取 18，共 20 行——agent-zero 19846／agent-lightning 18950 等落榜）、`STATS.md L32`、`LAYERS.md L5-38`。
- 锚的两种写法：源件锚 `<路径> L起-止`；digest 锚 `_kb/digest/<id>.md L<n>`（标「digest」的是二手导航，回源件再引用）。锚根路径：`AGENT-METHODOLOGY.md`、`_kb/digest/`、`projects/` 以 `/usr-data/data2/aiplus/agentic-books/` 为根；`SYNTHESIS/` 以 `/usr-data/data2/repos/agent-repos/` 为根；`STATS.md`／`LAYERS.md` 以 `/usr-data/data2/aiplus/agent-survey/` 为根；其余相对路径以 `/data/usershare/ai/work4ai/` 为根。
- 转述声明：结论转述自上述源件，未重跑任何基准；仓表 ★ 与深度照抄 `REPOS.tsv` 第 4/21 列。
