你是 agent 工程研究员。任务：把本机已有的三个 agent 框架的结构化知识产物做成一张**框架机制对照卡**，为 agent 方法论（设计维度 D1-D14）提供"应用框架层"的实证参照。读者是要在自研 harness 与现成框架之间做选型的工程师。

## 输入（路径均已核实存在；全部只读，禁止任何写操作 / 安装 / 构建 / 测试）

三个仓都是**库/框架形态**（用 SDK 写应用），与本战役已审计的 CLI 型 harness（openai/codex、badlogic/pi-mono、deepseek-harness）不是同一层——对照时写清层次差异，不要把两类混比。

| 仓（GitHub slug） | 本地源码根 | HEAD（图谱 commit 与本地 HEAD 一致） | 产物目录 |
|---|---|---|---|
| agentscope-ai/agentscope | `/usr-data/data2/repos/agent-repos/agent-projects/agentscope` | f5e4d3804（2026-03-13） | `/data/usershare/ai/work4ai/讲透宇宙/01-学/讲透Agent/讲透agent-projects/agentscope/` |
| camel-ai/camel | `/usr-data/data2/repos/agent-repos/agent-projects/camel` | 744697873（2026-03-16） | 同上父目录下的 `camel/` |
| FoundationAgents/MetaGPT（本地目录名 MetaGPT） | `/usr-data/data2/repos/agent-repos/agent-projects/MetaGPT` | 11cdf466d（2026-01-21） | 同上父目录下的 `MetaGPT/` |

每个产物目录含：`README.md`（状态表）、`onboarding/ONBOARDING.md`（约 6000 字 8 节，带源码行号锚）、`explain/` 12 篇（每篇讲一个子系统，带源码行号锚；文件名见各目录）、`deepwiki/`（DeepWiki 快照，可能落后于源码）。
另在源码仓内有 understand 图谱：`<源码根>/.understand-anything/knowledge-graph.json`（0.6-1.6MB，节点/边/分层/导览）、`onboard-input.json`（图谱的精简输入，20-32 万字符）、`NOTES-DIGEST.md`（批分析时的甄别笔记，camel 与 MetaGPT 有，约 110KB；agentscope 没有）、`meta.json`。

三个仓的本地 HEAD 都是 2026 年 1-3 月的提交，**落后上游数月**——卡片文头写明版本，不要把结论说成"当前主线"。

**审计框架**：先读 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14 速查表）。已完成的审计可交叉引用（不复核其锚，引时写 `(见 deepseek-harness 审计 §x)`）：`/usr-data/data2/aiplus/agentic-books/audits/` 下的 `codex-AUDIT.md`、`pi-mono-AUDIT.md`、`deepseek-harness-AUDIT.md`。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p3-understand-framework-compare.md`。**先写头部与各节占位标题并落盘，再开始读**，之后每写完一节立即追加写盘。

1. **头部**：三仓身份表（slug、HEAD 与日期、规模——语言/包数/节点数与边数取自各 `meta.json` 与 README，不要另算）、产物清单、版本时效声明、一句话说明"这张卡回答什么问题"。
2. **机制对照**（主体）：按 D1-D14 中三个框架实际涉及的维度组织，每维一节，节内三仓并列。每条 = 该框架的选择 + **锚**（优先源码锚 `相对路径:行号`；explain 篇里的行号锚可以借用，但**每维至少 1 条你要回源码 `sed -n` 核过**；引用 explain 的论断时标 `(explain 07-memory.md §x)`）+ 对照结论（谁更可取、代价是什么、什么场景下无所谓）。**特别查清**：
   - **agent 抽象与循环**：最小执行单元是什么（agent / role / step），一轮循环怎么转，停止条件在哪判定
   - **多 agent 编排**：pipeline、消息总线、team/environment 发布订阅、workforce——拓扑是写死的还是运行时决定的；失败与重试落在哪一层
   - **记忆**：临时记忆与长期记忆怎么分、存储后端怎么换、记忆何时被写、何时被检索进上下文
   - **工具层**：工具怎么注册、schema 怎么生成、MCP 接到什么程度、代码解释器/沙箱怎么隔离
   - **模型层**：多供应商怎么抽象、结构化输出怎么解析与修复、推理内容（reasoning）怎么处理
   - **会话与状态持久化**：session、checkpoint、中断恢复各支持到什么程度
   - **可观测与成本**：trace、token 用量、成本有没有一等公民的地位
   - **扩展机制**：hook / plugin / extension 点在哪，第三方能不能不改核心加能力
   - **安全**：权限、沙箱、prompt injection 防御——三仓各自有没有、是框架强制还是交给应用
   - **RAG**：检索器/嵌入/向量库的抽象与默认实现
   - **评测与测试**：框架自己怎么测 agent 行为，给应用留了什么
3. **横向对照表**：行 = D 维，列 = 三仓，格内一句话 + 关键锚。格式要干净（后续并入方法论主文档）。
4. **「对 Agent 设计的启示」**：12-15 条要点，每条带锚。侧重：哪些机制值得自研 harness 借鉴、哪些是框架为了通用性付的复杂度税、三仓在同类问题上的不同取舍说明了什么。
5. **版本差与勘误清单**：README / ONBOARDING / explain / deepwiki 四者与当前源码不一致之处（explain 篇里已记录的勘误可以收录，标明出处；至少抽 6 条回源码复核并在表里写明"已复核/未复核"）。
6. **未覆盖项清单**。

## 纪律（硬性）

- **一切论断带锚**：源码 `路径:行号`（打开文件核实，禁止凭 explain 或图谱的描述直接当事实）；同一文件首次给全路径，其后可短名续引；省略包前缀的短路径须在文头列「短名 → 全路径」对照表。书页用 `(书名 p.N)`，取自 DISPATCH-AUDIT.md 速查表，不要自行新增书页引用。
- **图谱别整读**：`knowledge-graph.json`、`onboard-input.json` 用 python 按需取（统计节点/边、按 label 或路径前缀过滤节点、查某节点的邻居），不要 cat 全文；`NOTES-DIGEST.md` 分段读。
- **读不到的就如实标注**"未核实/未覆盖"，分析空白不等于可以编造。
- **磁盘让路**：grep 一律带具体子路径；列目录限定深度；重命令前加 `ionice -c3`。
- 不联网、不安装、不构建、不跑测试；不修改任何既有文件；不调用任何外部大模型 API。
- 中文写作，术语与标识符保留英文。**篇幅：正文（不计空格、去代码块、去行号锚）12,000-18,000 字**，以证据密度为准，不注水；只列锚不展开论述的薄条目会被退回。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执
完成后报告：各节字数（总字符与去锚正文口径分开报）/ 源码锚总数、其中回源码核过的条数 / 三仓在哪几个维度上取舍最不同（各一句）/ 版本差条数与已复核条数 / 最有价值的 3 个发现（各一句）/ 未覆盖项清单。
