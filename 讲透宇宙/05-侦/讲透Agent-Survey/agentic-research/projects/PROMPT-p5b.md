你是 agent 生态研究员。任务：对 agent-repos 全仓群主题分类里「agent 本体与形态类」的 8 个主题做**主题抽样精读**——每个主题只读主会话给定的抽样仓的本机 DeepWiki 页，回答三件事：这类项目在 agent 设计上反复出现哪些机制、样本之间在哪里分叉、哪些该进 agent 方法论（设计维度 D1-D14）。产出一张主题模式卡（乙册）。甲册（mcp-tools / gpu-systems-llm / training-data / awesome-learn / eval-safety / infra-platform / multimodal / robotics-sim / science-bio，27 仓）另派一人，你不写；两册之后由主会话合并，所以**不需要**写跨全主题的总结，只写乙册范围。

## 输入（全部只读；路径、页数、star 与主题行数已由主会话 2026-11-27 05:0x 逐项核实）

**1. 抽样清单（26 仓 / 8 主题）**。单元目录均在 `/data/usershare/ai/work4ai/讲透宇宙/` 下，页文件在其 `deepwiki/` 子目录里。「结构页数」取自该单元 INDEX 头部；「抓取日期」是 DeepWiki 快照的日期，不是仓库的提交日期。

**agent-framework**（TSV 83 行，其中 DeepWiki TRUE_100 64 行；抽 4 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| google/adk-python | 22047 / A | `05-侦/讲透AI-10K/google__adk-python` | 97 | 2026-11-19 |
| microsoft/agent-framework | 14378 / A | `05-侦/讲透AI-10K/microsoft__agent-framework` | 55 | 2026-11-19 |
| openai/openai-agents-python | 30381 / A | `05-侦/讲透AI-10K/openai__openai-agents-python` | 99 | 2026-11-19 |
| crewAIInc/crewAI | 60683 / A | `05-侦/讲透AI-10K/crewAIInc__crewAI` | 67 | 2026-11-19 |

**coding-agent**（TSV 70 行，其中 DeepWiki TRUE_100 38 行；抽 4 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| cline/cline | 71040 / A | `05-侦/讲透AI-10K/cline__cline` | 89 | 2026-11-19 |
| Aider-AI/aider | 49819 / A | `05-侦/讲透AI-10K/Aider-AI__aider` | 55 | 2026-11-19 |
| SWE-agent/SWE-agent | 20682 / A | `05-侦/讲透AI-10K/SWE-agent__SWE-agent` | 37 | 2026-11-19 |
| different-ai/openwork | 24320 / A | `05-侦/讲透AI-10K/different-ai__openwork` | 59 | 2026-11-19 |

**apps-chat**（TSV 42 行，其中 DeepWiki TRUE_100 29 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| TauricResearch/TradingAgents | 118361 / A | `05-侦/讲透AI-10K/TauricResearch__TradingAgents` | 52 | 2026-11-19 |
| coreyhaines31/marketingskills | 57354 / A | `05-侦/讲透AI-10K/coreyhaines31__marketingskills` | 43 | 2026-11-19 |
| langchain-ai/executive-ai-assistant | 2206 / B | `05-侦/讲透langchain-ai/executive-ai-assistant` | 33 | 2026-10-26 |

**rag-memory**（TSV 44 行，其中 DeepWiki TRUE_100 24 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| microsoft/graphrag | 36496 / A | `05-侦/讲透AI-10K/microsoft__graphrag` | 84 | 2026-11-19 |
| the-open-agent/openagent | 5726 / B | `05-侦/讲透Harness/the-open-agent_openagent` | 45 | 2026-11-13 |
| HKUDS/MiniRAG | 2029 / B | `05-侦/讲透HKUDS/MiniRAG` | 41 | 2026-11-09 |

**research-agent**（TSV 50 行，其中 DeepWiki TRUE_100 15 行；抽 4 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| Alibaba-NLP/DeepResearch | 20090 / A | `05-侦/讲透Agent/Alibaba-NLP_DeepResearch` | 47 | 2026-11-13 |
| SakanaAI/AI-Scientist | 14824 / A | `05-侦/讲透AI-10K/SakanaAI__AI-Scientist` | 28 | 2026-11-19 |
| langchain-ai/open_deep_research | 12680 / A | `05-侦/讲透AI-10K/langchain-ai__open_deep_research` | 21 | 2026-11-19 |
| allenai/asta-theorizer | 173 / C | `05-侦/讲透allenai/asta-theorizer` | 27 | 2026-10-26 |

**prompt-skills**（TSV 24 行，其中 DeepWiki TRUE_100 11 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| blader/humanizer | 62389 / A | `05-侦/讲透AI-10K/blader__humanizer` | 25 | 2026-11-19 |
| Orchestra-Research/AI-research-SKILLs | 14384 / A | `05-侦/讲透AI-10K/Orchestra-Research__AI-Research-SKILLs` | 37 | 2026-11-19 |
| microsoft/PromptKit | 114 / C | `05-侦/讲透microsoft/PromptKit` | 35 | 2026-10-26 |

**browser-computer-use**（TSV 12 行，其中 DeepWiki TRUE_100 9 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| openai/openai-cua-sample-app | 1914 / B | `05-侦/讲透openai/openai-cua-sample-app` | 30 | 2026-10-26 |
| LambdaTest/agent-skills | 386 / C | `01-学/讲透Agent/讲透awesome-agent-skills/LambdaTest--agent-skills` | 41 | 2026-10-26 |
| openai/openai-testing-agent-demo | 771 / C | `05-侦/讲透openai/openai-testing-agent-demo` | 16 | 2026-10-26 |

**research-artifact**（TSV 83 行，其中 DeepWiki TRUE_100 6 行；抽 2 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| allenai/autodiscovery-neurips | 215 / C | `05-侦/讲透allenai/autodiscovery-neurips` | 20 | 2026-10-26 |
| google-deepmind/action_piece | 70 / C | `05-侦/讲透google-deepmind/action_piece` | 39 | 2026-10-26 |

主题行数出自 `/usr-data/data2/repos/agent-repos/SYNTHESIS/DATA/repos-scored.tsv`（2,554 行，制表符分隔；列 path / slug / org / name / stars / tier / topic / last_commit / n_files / lang1 / lang2 / dw / graph / host；`topic` 是关键词分类，已知有噪声；star 是 2026-11-09 的快照，含同 slug 跨集群双 clone 的重复行）。你**不需要**打开这个 TSV——本卡的数字以本任务书给的为准；确需核对某个仓时只 `grep` 具体行。

**2. DeepWiki 单元怎么读**
- `deepwiki/INDEX.md`：首行 `# DeepWiki 索引 — <slug>`（先核对与本仓 slug 一致，不一致就停笔、在回执里报告），2-3 行是抓取日期与页数，之后是带链接的页清单。
- 每章一个 md 文件，文件名 = `编号-标题.md`；`x` 开头的页是结构清单之外的页（所以磁盘上的页文件数会比表里的「结构页数」多几个，以磁盘为准）。
- **不要读 `wiki_full.md`**（它是全部页的拼接，读它等于全读）；`_coverage-check.md`、`_structure.txt` 也不用读。
- 页文件结构：第 1 行是 HTML 注释（抓取信息），然后 `# 标题`、`<details>` 相关源文件清单，再往下是若干 `##` 节。典型页 150-300 行、8-15KB（九成的页在 20KB 以内）。
- 证据性质：DeepWiki 页是 AI 基于仓库生成的文档（二手），不是源码。卡里一律写"据 DeepWiki X.Y 页"，不要写成"源码第 N 行"。
- 已核实的三处：① `different-ai/openwork` 另有两个旧抓取件（`05-侦/讲透langchain-ai/openwork`，首行标题是 langchain-ai/openwork，2026-10-26；以及 `03-查/讲透openwork`），本卡用表里的 2026-11-19 那一件，旧件不要读；② `LambdaTest/agent-skills` 的单元在 `01-学/` 下（不在 `05-侦`），而 `05-侦/讲透ai-trending/agent-skills` 是另一个仓（addyosmani/agent-skills）——不要读它；③ 抓取日期以表为准——8 件抓取于 2026-10-26、1 件 11-09、2 件 11-13、15 件 11-19，写"截至何时"时带上日期。

**3. 每仓的阅读规则**
- `INDEX.md` 全读；然后挑 **3 页**（表里「结构页数」≤ 21 的仓挑 2 页）。优先级：架构总览 / 执行·编排·状态 / 工具·插件·集成 / 记忆·存储 / 评测·测试 / 安全·权限。跳过：安装、快速开始、翻译、API 参考、CI/CD、升级迁移、术语表、发布。
- 单页超过 40KB 的（marketingskills 的 x41、x46 页，AI-research-SKILLs 的 x20、4.3 页；DeepResearch 的 4.2 页接近 40KB）：先 `grep -n '^#' 文件` 看标题，再 `sed -n '起,止p'` 只读相关节，并在覆盖表登记"只读了哪几节"。
- 读的时候带着下面的问题（每个主题一句，答不上来就写"样本中未见"）：
  - agent-framework：agent 的抽象（类 / 配置文件 / 指令）；编排原语（workflow / graph / handoff / team / 流程）各自的表达力与代价；状态、会话与上下文管理；回调 / 钩子 / 插件 / 追踪；人机协同（审批、输入节点）；内置评测。
  - coding-agent：循环控制（计划 / 执行 / 任务认领 / 重试与评审）；代码库理解与检索；编辑与版本控制集成；权限审批与沙箱；与宿主（编辑器 / 桌面）的集成；自我改进或记忆机制。
  - apps-chat：领域应用的分解（角色 / 流程 / 结构化输出）；技能包的组织（SKILL.md 结构、渐进披露、命令）；长任务（邮件、日程）的可靠性与学习 / 反思回路。
  - rag-memory：索引与图构建管线；查询模式（局部 / 全局 / 漂移）；存储抽象；与 agent 的集成方式（工具、会话状态）。
  - research-agent：研究流程的分解（搜索 → 阅读 → 大纲 → 写作 → 评审）；角色与提示词；评测基准；代码执行与外部调用的安全措施。
  - prompt-skills：SKILL.md 的结构与写作规范；技能的组织 / 命名 / 渐进披露；上下文工程原则；技能的评测与安装。
  - browser-computer-use：computer-use 循环（截图 → 推理 → 动作）与终止条件；动作的安全确认；流式（SSE）；测试 agent 的断言与报告。
  - research-artifact：论文配套代码仓的形态（配置驱动的角色、评测脚本、可复现性）；从"研究原型"到"可用 agent"之间缺什么。

**4. 审计框架**：先读 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md` 里「D1-D14 审计速查」那张表（文件开头第 5 行起），之后不再读该文件。

## 产出

只写一个文件：`/usr-data/data2/aiplus/agentic-books/projects/p5b-agent-core-topics-card.md`。**先写头部与各节占位标题并落盘，再开始读**；之后按主题顺序写，写完一个主题立即落盘，再读下一个主题的仓。

0. **头部**（600 字以内）：口径（每主题抽 2-4 仓、每仓 INDEX + 2-3 页；证据是 DeepWiki 生成文档；star 与抓取日期的含义）、本册回答什么问题、证据强度速评（主题内"共性"只是 2-4 个样本的外推，不是统计结论；哪些样本的标签与实际不符）。
1. **抽样与阅读覆盖表**：每仓一行——slug | 读了哪些页（文件名）| 每页是全文还是部分（部分写了哪几节）| 页文件行数。
2-9. **逐主题**，每节五个固定小标题：
   - `N.1 主题概况`：样本各是什么类型、标签与实际是否相符（不符的照实写，这本身是发现）。
   - `N.2 逐仓要点`：每仓 350-600 字——它是什么（一句话，以 Overview 页为据）；核心机制 3-6 条，每条带锚；值得方法论吸收的 1-2 点；局限与风险。
   - `N.3 共性模式`：2-4 条样本间都出现的做法，每条列出"在哪些样本成立"。
   - `N.4 分化点`：样本间不同的设计选择与各自取舍。
   - `N.5 对方法论的输入`：映射到 D1-D14 的哪几个维度，每条一句话 + 锚。

   主题顺序与编号：2 agent-framework / 3 coding-agent / 4 apps-chat / 5 rag-memory / 6 research-agent / 7 prompt-skills / 8 browser-computer-use / 9 research-artifact。
10. **乙册跨主题对照表**：主题 | 样本仓 | 最相关的 D 维度 | 一句话共性模式 | 最值得警惕的一点。
11. **给 AGENT-METHODOLOGY 的输入清单（乙册范围）**：按 D1-D14 聚合，每条"维度 | 输入一句话 | 来源（主题 / 仓 / 页:行）"；没有输入的维度写"乙册无"。
12. **未核实与局限**：只读了部分节的页、DeepWiki 页里没讲清的机制、样本代表不了的地方、标签噪声实例汇总。

**锚的写法**（验收会逐锚对读原文）：`<仓名>/<页文件名>:<行号>`，仓名取 slug 的最后一段（如 `adk-python/3.4-agent-execution-lifecycle.md:57`、`aider/4.3-xxx.md:88`），页文件名用磁盘上的实际文件名，行号是该页文件的实际行号（Read 工具或 `grep -n` 给出的行号）。页上原话与你的归纳分开写。

## 纪律（硬性）

- **引语与机制清单必须出自你实际读到的页**：加引号的"逐字"内容要与页文本一致（英文原句照抄，不改写）；逐项枚举的机制（"它有 A、B、C"）每一项都要在你读过的节里找得到；页里没写的机制不得写成有——没读到就写"所读节未提及"，不要用对同类项目的常识补全。
- **只读了部分节的页**要在覆盖表登记；没读的节不支持任何论断。一仓的机制不得安到另一仓名下；跨仓共性每一条都要列出在哪些样本成立，样本里不成立的照实写"未见"。
- 一切数字可复算：行数、页数、样本数写出出处；代表性判断写明是个案还是样本。
- **磁盘让路（机械盘）**：只 `ls` / `grep` / `sed` / Read 抽样清单里的单元目录；`grep` 带具体文件路径，不全树扫描 `讲透宇宙`，不遍历 `/usr-data/data2/repos/agent-repos` 的源码树。
- 不联网、不下载：不用 urllib / requests / curl / wget 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone / fetch / pull / checkout、不 pip / uv / npm 安装、不调用任何外部大模型 API、不用 WebSearch / WebFetch。不派子代理（不使用 Agent / Task / Skill 工具）。只写唯一输出文件 `/usr-data/data2/aiplus/agentic-books/projects/p5b-agent-core-topics-card.md`；不修改、不新建任何其他文件（/tmp 也不建）。不运行仓内代码。
- 引用锚只能来自你本次实际读到的内容，禁止凭记忆或凭常识补页名与行号。
- 中文写作，术语与标识符保留英文。**篇幅：正文（不计空格、去代码块、去锚）18,000-26,000 字**，以证据密度为准，不注水。
- 遇限流报错（429 / 1302 / 1305）：sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

文末写回执，如实写明：各节字数（总字符与去锚正文口径分开报）/ 覆盖表合计（全文读了几页、部分读了几页）/ 标签与实际不符的样本数 / 最有价值的 3 个发现（各一句）/ 最站不住的 2 处（各一句）/ 是否发生过任何网络调用、是否派过子代理、写入过哪些文件。
