你是 agent 生态研究员。任务：对 agent-repos 全仓群主题分类里「工具链与底座类」的 9 个主题做**主题抽样精读**——每个主题只读主会话给定的抽样仓的本机 DeepWiki 页，回答三件事：这类项目在 agent 设计上反复出现哪些机制、样本之间在哪里分叉、哪些该进 agent 方法论（设计维度 D1-D14）。产出一张主题模式卡（甲册）。乙册（agent-framework / coding-agent / apps-chat / rag-memory / research-agent / prompt-skills / browser-computer-use / research-artifact，26 仓）另派一人，你不写；两册之后由主会话合并，所以**不需要**写跨全主题的总结，只写甲册范围。

## 输入（全部只读；路径、页数、star 与主题行数已由主会话 2026-11-27 05:0x 逐项核实）

**1. 抽样清单（27 仓 / 9 主题）**。单元目录均在 `/data/usershare/ai/work4ai/讲透宇宙/` 下，页文件在其 `deepwiki/` 子目录里。「结构页数」取自该单元 INDEX 头部；「抓取日期」是 DeepWiki 快照的日期，不是仓库的提交日期。

**mcp-tools**（TSV 373 行，其中 DeepWiki TRUE_100 363 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| NousResearch/hermes-agent | 261927 / A | `05-侦/讲透AI-10K/NousResearch__hermes-agent` | 73 | 2026-11-19 |
| HKUDS/CLI-Anything | 58476 / A | `05-侦/讲透AI-10K/HKUDS__CLI-Anything` | 56 | 2026-11-19 |
| datawhalechina/hello-agents | 85312 / A | `05-侦/讲透AI-10K/datawhalechina__hello-agents` | 54 | 2026-11-19 |

**gpu-systems-llm**（TSV 376 行，其中 DeepWiki TRUE_100 198 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| huggingface/smolagents | 30140 / A | `05-侦/讲透AI-10K/huggingface__smolagents` | 57 | 2026-11-19 |
| microsoft/onnxruntime | 22190 / A | `05-侦/讲透AI-10K/microsoft__onnxruntime` | 71 | 2026-11-19 |
| NVIDIA/TensorRT-LLM | 14975 / A | `05-侦/讲透AI-10K/NVIDIA__TensorRT-LLM` | 110 | 2026-11-19 |

**training-data**（TSV 253 行，其中 DeepWiki TRUE_100 133 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| microsoft/agent-lightning | 18842 / A | `05-侦/讲透AI-10K/microsoft__agent-lightning` | 32 | 2026-11-19 |
| huggingface/open-r1 | 26474 / A | `05-侦/讲透AI-10K/huggingface__open-r1` | 21 | 2026-11-19 |
| OpenPipe/ART | 10827 / A | `05-侦/讲透AI-10K/OpenPipe__ART` | 50 | 2026-11-19 |

**awesome-learn**（TSV 205 行，其中 DeepWiki TRUE_100 107 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| shareAI-lab/learn-claude-code | 79527 / A | `05-侦/讲透AI-10K/shareAI-lab__learn-claude-code` | 52 | 2026-11-19 |
| huggingface/agents-course | 34194 / A | `05-侦/讲透AI-10K/huggingface__agents-course` | 19 | 2026-11-19 |
| microsoft/generative-ai-for-beginners | 122439 / A | `05-侦/讲透AI-10K/microsoft__generative-ai-for-beginners` | 28 | 2026-11-19 |

**eval-safety**（TSV 195 行，其中 DeepWiki TRUE_100 106 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| openai/evals | 19675 / A | `05-侦/讲透AI-10K/openai__evals` | 41 | 2026-11-19 |
| NVIDIA/garak | 9773 / B | `05-侦/讲透NVIDIA/garak` | 29 | 2026-10-26 |
| openai/simple-evals | 4686 / B | `05-侦/讲透openai/simple-evals` | 19 | 2026-10-26 |

**infra-platform**（TSV 172 行，其中 DeepWiki TRUE_100 102 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| infiniflow/ragflow | 93132 / A | `05-侦/讲透AI-10K/infiniflow__ragflow` | 67 | 2026-11-19 |
| OpenHands/OpenHands | 92213 / A | `05-侦/讲透AI-10K/OpenHands__OpenHands` | 75 | 2026-11-19 |
| labring/FastGPT | 29943 / A | `05-侦/讲透AI-10K/labring__FastGPT` | 88 | 2026-11-19 |

**multimodal**（TSV 153 行，其中 DeepWiki TRUE_100 74 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| camel-ai/owl | 20165 / A | `05-侦/讲透AI-10K/camel-ai__owl` | 35 | 2026-11-19 |
| lobehub/lobehub | 83590 / A | `05-侦/讲透AI-10K/lobehub__lobehub` | 98 | 2026-11-19 |
| huggingface/speech-to-speech | 13599 / A | `05-侦/讲透AI-10K/huggingface__speech-to-speech` | 33 | 2026-11-19 |

**robotics-sim**（TSV 49 行，其中 DeepWiki TRUE_100 25 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| NVIDIA/Isaac-GR00T | 8291 / B | `05-侦/讲透RL/NVIDIA_Isaac-GR00T` | 58 | 2026-11-13 |
| google-deepmind/android_env | 1251 / B | `05-侦/讲透google-deepmind/android_env` | 35 | 2026-10-26 |
| google-deepmind/open_x_embodiment | 2088 / B | `05-侦/讲透google-deepmind/open_x_embodiment` | 12 | 2026-10-26 |

**science-bio**（TSV 38 行，其中 DeepWiki TRUE_100 21 行；抽 3 仓）

| slug | star / 层（TSV 2026-11-09） | DeepWiki 单元目录（`/data/usershare/ai/work4ai/讲透宇宙/` 下） | 结构页数 | 抓取日期 |
|---|---|---|---|---|---|
| anomalyco/opencode | 223089 / A | `05-侦/讲透AI-10K/anomalyco__opencode` | 49 | 2026-11-19 |
| anthropics/healthcare | 431 / C | `05-侦/讲透anthropics/healthcare` | 21 | 2026-10-26 |
| google-deepmind/alphafold3 | 8697 / B | `05-侦/讲透google-deepmind/alphafold3` | 41 | 2026-10-26 |

主题行数出自 `/usr-data/data2/repos/agent-repos/SYNTHESIS/DATA/repos-scored.tsv`（2,554 行，制表符分隔；列 path / slug / org / name / stars / tier / topic / last_commit / n_files / lang1 / lang2 / dw / graph / host；`topic` 是关键词分类，已知有噪声；star 是 2026-11-09 的快照，含同 slug 跨集群双 clone 的重复行）。你**不需要**打开这个 TSV——本卡的数字以本任务书给的为准；确需核对某个仓时只 `grep` 具体行。

**2. DeepWiki 单元怎么读**
- `deepwiki/INDEX.md`：首行 `# DeepWiki 索引 — <slug>`（先核对与本仓 slug 一致，不一致就停笔、在回执里报告），2-3 行是抓取日期与页数，之后是带链接的页清单。
- 每章一个 md 文件，文件名 = `编号-标题.md`；`x` 开头的页是结构清单之外的页（所以磁盘上的页文件数会比表里的「结构页数」多几个，以磁盘为准）。
- **不要读 `wiki_full.md`**（它是全部页的拼接，读它等于全读）；`_coverage-check.md`、`_structure.txt` 也不用读。
- 页文件结构：第 1 行是 HTML 注释（抓取信息），然后 `# 标题`、`<details>` 相关源文件清单，再往下是若干 `##` 节。典型页 150-300 行、8-15KB（九成的页在 20KB 以内）。
- 证据性质：DeepWiki 页是 AI 基于仓库生成的文档（二手），不是源码。卡里一律写"据 DeepWiki X.Y 页"，不要写成"源码第 N 行"。
- 已核实的两处：`openai/simple-evals` 的 README 头写着 "Deprecation Notice July 2025"（不再更新新模型与基准结果）——读它的评测数据模型即可，不要把它的现状写成"活跃维护"；`huggingface/smolagents` 被分在 gpu-systems-llm 是关键词分类的结果，它实际是一个 agent 框架，照实读、照实记。

**3. 每仓的阅读规则**
- `INDEX.md` 全读；然后挑 **3 页**（表里「结构页数」≤ 21 的仓挑 2 页）。优先级：架构总览 / 执行·编排·状态 / 工具·插件·集成 / 记忆·存储 / 评测·测试 / 安全·权限。跳过：安装、快速开始、翻译、API 参考、CI/CD、升级迁移、术语表、发布。
- 单页超过 40KB 的（如 onnxruntime 的 6.5、2.5、3.5 页，CLI-Anything 的 6.9 页）：先 `grep -n '^#' 文件` 看标题，再 `sed -n '起,止p'` 只读相关节，并在覆盖表登记"只读了哪几节"。
- 主题与 agent 的关系各不相同，读的时候带着下面的问题（每个主题一句，答不上来就写"样本中未见"）：
  - mcp-tools：工具如何被描述 / 注册 / 发现；把命令行程序包装成工具的范式；权限与安全边界；「技能（skill）」与「工具」的关系。
  - gpu-systems-llm：推理后端给 agent 提供了什么（工具调用、结构化输出、流式、远程执行器）；smolagents 的 CodeAgent 怎样把"代码"当动作、怎样隔离执行。内核与算子细节不展开。
  - training-data：agent 的强化学习训练抽象（采样 / 奖励 / 训练如何解耦）；R1 复现的训练管线；在线多轮训练的工程要点。
  - awesome-learn：教学型项目怎样把 agent 概念落成最小实现；课程强调的设计原则；给初学者的告警。
  - eval-safety：评测的数据模型（题目注册 / 求解 / 判分）；红队扫描的探针结构（生成器 / 探针 / 检测器 / 缓冲）；评测与安全怎样进入开发流程。
  - infra-platform：平台型项目的编排引擎、工具接入、多租户与权限、可观测性；它们为 agent 运行时提供了什么。
  - multimodal：多模态在 agent 里所处的位置（输入侧 / 输出侧）；模型集成层；实时语音管线的环节与失效处理。
  - robotics-sim：环境接口（观测 / 动作空间）、数据管线与数据集标准、策略模型的训练与推理接口——对应 agent 的"环境"这一维。
  - science-bio：领域技能包怎样组织；科学工具的输入数据模型与封装接口；被误分进来的 coding agent（opencode）按 coding-agent 的眼光读。

**4. 审计框架**：先读 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md` 里「D1-D14 审计速查」那张表（文件开头第 5 行起），之后不再读该文件。

## 产出

只写一个文件：`/usr-data/data2/aiplus/agentic-books/projects/p5a-substrate-topics-card.md`。**先写头部与各节占位标题并落盘，再开始读**；之后按主题顺序写，写完一个主题立即落盘，再读下一个主题的仓。

0. **头部**（600 字以内）：口径（每主题抽 2-4 仓、每仓 INDEX + 2-3 页；证据是 DeepWiki 生成文档；star 与抓取日期的含义）、本册回答什么问题、证据强度速评（主题内"共性"只是 2-4 个样本的外推，不是统计结论；哪些主题的样本其实不是 agent 项目）。
1. **抽样与阅读覆盖表**：每仓一行——slug | 读了哪些页（文件名）| 每页是全文还是部分（部分写了哪几节）| 页文件行数。
2-10. **逐主题**，每节五个固定小标题：
   - `N.1 主题概况`：样本各是什么类型、标签与实际是否相符（不符的照实写，这本身是发现）。
   - `N.2 逐仓要点`：每仓 350-600 字——它是什么（一句话，以 Overview 页为据）；核心机制 3-6 条，每条带锚；值得方法论吸收的 1-2 点；局限与风险。
   - `N.3 共性模式`：2-4 条样本间都出现的做法，每条列出"在哪些样本成立"。
   - `N.4 分化点`：样本间不同的设计选择与各自取舍。
   - `N.5 对方法论的输入`：映射到 D1-D14 的哪几个维度，每条一句话 + 锚。

   主题顺序与编号：2 mcp-tools / 3 gpu-systems-llm / 4 training-data / 5 awesome-learn / 6 eval-safety / 7 infra-platform / 8 multimodal / 9 robotics-sim / 10 science-bio。
11. **甲册跨主题对照表**：主题 | 样本仓 | 最相关的 D 维度 | 一句话共性模式 | 最值得警惕的一点。
12. **给 AGENT-METHODOLOGY 的输入清单（甲册范围）**：按 D1-D14 聚合，每条"维度 | 输入一句话 | 来源（主题 / 仓 / 页:行）"；没有输入的维度写"甲册无"。
13. **未核实与局限**：只读了部分节的页、DeepWiki 页里没讲清的机制、样本代表不了的地方、标签噪声实例汇总。

**锚的写法**（验收会逐锚对读原文）：`<仓名>/<页文件名>:<行号>`，仓名取 slug 的最后一段（如 `adk-python/3.4-agent-execution-lifecycle.md:57`、`aider/4.3-xxx.md:88`），页文件名用磁盘上的实际文件名，行号是该页文件的实际行号（Read 工具或 `grep -n` 给出的行号）。页上原话与你的归纳分开写。

## 纪律（硬性）

- **引语与机制清单必须出自你实际读到的页**：加引号的"逐字"内容要与页文本一致（英文原句照抄，不改写）；逐项枚举的机制（"它有 A、B、C"）每一项都要在你读过的节里找得到；页里没写的机制不得写成有——没读到就写"所读节未提及"，不要用对同类项目的常识补全。
- **只读了部分节的页**要在覆盖表登记；没读的节不支持任何论断。一仓的机制不得安到另一仓名下；跨仓共性每一条都要列出在哪些样本成立，样本里不成立的照实写"未见"。
- 一切数字可复算：行数、页数、样本数写出出处；代表性判断写明是个案还是样本。
- **磁盘让路（机械盘）**：只 `ls` / `grep` / `sed` / Read 抽样清单里的单元目录；`grep` 带具体文件路径，不全树扫描 `讲透宇宙`，不遍历 `/usr-data/data2/repos/agent-repos` 的源码树。
- 不联网、不下载：不用 urllib / requests / curl / wget 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone / fetch / pull / checkout、不 pip / uv / npm 安装、不调用任何外部大模型 API、不用 WebSearch / WebFetch。不派子代理（不使用 Agent / Task / Skill 工具）。只写唯一输出文件 `/usr-data/data2/aiplus/agentic-books/projects/p5a-substrate-topics-card.md`；不修改、不新建任何其他文件（/tmp 也不建）。不运行仓内代码。
- 引用锚只能来自你本次实际读到的内容，禁止凭记忆或凭常识补页名与行号。
- 中文写作，术语与标识符保留英文。**篇幅：正文（不计空格、去代码块、去锚）18,000-26,000 字**，以证据密度为准，不注水。
- 遇限流报错（429 / 1302 / 1305）：sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执

文末写回执，如实写明：各节字数（总字符与去锚正文口径分开报）/ 覆盖表合计（全文读了几页、部分读了几页）/ 标签与实际不符的样本数 / 最有价值的 3 个发现（各一句）/ 最站不住的 2 处（各一句）/ 是否发生过任何网络调用、是否派过子代理、写入过哪些文件。
