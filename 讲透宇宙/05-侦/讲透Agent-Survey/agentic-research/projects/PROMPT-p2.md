你是 agent 生态研究员。任务：基于本机已有的 agent-repos 全仓群综合报告与主数据表，做一张**生态模式卡**——回答"在 2500 多个 agent 相关仓库里，每一类项目反复出现哪些架构与工程模式"，为 agent 方法论（设计维度 D1-D14）提供生态层面的实证参照。

## 输入（路径均已核实存在；全部只读，禁止任何写操作）

目录 `/usr-data/data2/repos/agent-repos/SYNTHESIS/`（数据截止 2026-11-09）：

- `README.md`（产物索引与各组覆盖率状态表）、`REPORT.md`（11.8KB：集群结构 / 18 主题版图 / DeepWiki 覆盖规律 / 工程信号 / 方法与局限）、`REPRESENTATIVE.md`（10.3KB：12+ 个代表项目深析——openclaw、superpowers、deepseek-harness、claw-code、prompts.chat、codex、dify、transformers、HKUDS 三连、ghidra 等）、`BLINDSPOTS.md`（5KB：未收录结构与证据盲区）、`PROGRESS.md`
- `DATA/repos-scored.tsv`（主数据表，2,554 行，制表符分隔，14 列：path / slug / org / name / stars / tier / topic / last_commit / n_files / lang1 / lang2 / dw / graph / host）。取值含义：`tier` A/B/C 按 star 分层（A 243 / B 391 / C 1909）；`dw` = DeepWiki 覆盖（TRUE_100 1325 / NOT_INDEXED 1211 / NO_DATA 18）；`graph` = 是否有 understand 图谱（几乎全是 `-`）。`topic` 共 18 类加一个 meta：gpu-systems-llm 376 / mcp-tools 373 / other 324 / training-data 253 / awesome-learn 205 / eval-safety 195 / infra-platform 172 / multimodal 153 / agent-framework 83 / research-artifact 83 / coding-agent 70 / research-agent 50 / robotics-sim 49 / rag-memory 44 / apps-chat 42 / science-bio 38 / prompt-skills 24 / browser-computer-use 12
- `DATA/repos-parsed.tsv`（原始采集，含 readme_head 列——判断一个仓到底是做什么的，以它为准）

**已知的分类噪声（必须先读 REPORT §2 与 §7）**：`topic` 是关键词分类，污染明显——技能/提示词仓被分进 mcp-tools 或 coding-agent，llama_index 落在 eval-safety，JARVIS 落在 eval-safety。**你选代表仓时必须用 readme_head 人工确认它确实属于该主题，并把"标签与实际不符"的例子记下来。**

**DeepWiki 原料定位**（抽样核实用，不是必读）：权威 slug→路径对照表 `/data/usershare/ai/work4ai/讲透总索引-deepwiki检索表.md`（344 行；查不到的仓再用 `find /data/usershare/ai/work4ai/讲透宇宙 -maxdepth 4 -type d -name '<org>_<name>'` 兜底，**maxdepth 不要超过 4**）。deepwiki 目录下 `INDEX.md` 是章节清单，各章是单独的 md 文件。

**审计框架**：先读 `/usr-data/data2/aiplus/agentic-books/audits/DISPATCH-AUDIT.md`（D1-D14 速查表）。

## 产出

写 `/usr-data/data2/aiplus/agentic-books/projects/p2-ecosystem-pattern-card.md`。**先写头部与各节占位标题并落盘，再开始读**，之后每写完一节立即追加写盘。

1. **头部**：数据口径（仓群范围、截止日期、star 分层、主题分类方法及其噪声）、一句话说明"这张卡回答什么问题"、证据强度速评（哪些结论是全量统计、哪些只是代表性样本的外推）。
2. **主题版图精读**：对与 agent 设计直接相关的主题逐个写一节——agent-framework、coding-agent、research-agent、rag-memory、mcp-tools、infra-platform、browser-computer-use、eval-safety、prompt-skills、apps-chat（其余主题合并成一节带过）。每节：该类的规模与分层（A/B/C 分布、star 中位数、语言构成、2026 年仍活跃的比例——用 python 从 TSV 算，写出你用的口径）、反复出现的 2-4 个模式、代表仓 3-5 个（slug / star / 一句话它是什么，以 readme_head 或 deepwiki 为据）、标签噪声实例。
3. **代表项目深析的要点回收**：把 `REPRESENTATIVE.md` 里 12+ 个项目的深析各压成一段（它是什么、架构关键词、对 harness 设计的意义），标明出处节号；不另起调查。
4. **抽样核实**：从第 2 节的代表仓里选 **6-8 个有 DeepWiki 原料的仓**，读其 `INDEX.md` 与 1-2 个核心章节页，核实你写的模式确实在该仓成立；每个仓记"核了哪章、支持/部分支持/不支持"。
5. **生态 → 方法论映射表**：行 = D1-D14，列 = `生态里的典型做法 | 代表仓（slug、star、主题）| 原料出处（REPORT §x / REPRESENTATIVE §x / deepwiki 路径与章节 / TSV 统计）| 一句话启示`。这张表随后并入方法论主文档，格式要干净。
6. **「对 Agent 设计的启示」**：12-15 条要点，每条带出处。
7. **盲区与局限**：`BLINDSPOTS.md` 的要点 + 这张卡自己的证据边界（例如论文仓覆盖率只有 7% 意味着"研究型 agent 的工程实践"在数据里是欠代表的）。
8. **未覆盖项清单**。

## 纪律（硬性）

- **一切数字可复算**：凡出自 TSV 的统计，写出筛选条件与口径（例如"tier ∈ {A,B} 且 topic = coding-agent，共 25 仓"）；代表性判断写明是个案还是统计。
- **代表仓的身份以 readme_head 或 deepwiki 为准**，不要凭仓名猜它是什么。
- **磁盘让路**：只读 SYNTHESIS 目录与被抽中的 deepwiki 目录；不要遍历 `/usr-data/data2/repos/agent-repos` 的源码树，不要全树扫描 `讲透宇宙`；重命令前加 `ionice -c3`。
- **读不到的就如实标注**"未核实/未覆盖"，分析空白不等于可以编造。不联网、不安装、不修改任何既有文件、不调用任何外部大模型 API。
- 中文写作，术语与标识符保留英文。**篇幅：正文（不计空格、去代码块、去锚）12,000-18,000 字**，以证据密度为准，不注水。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试；恢复后先查盘上已写到哪一节，从断点续写。

## 回执
完成后报告：各节字数（总字符与去锚正文口径分开报）/ 抽样核实了哪 6-8 个仓及各自结论 / 标签噪声实例数 / 最有价值的 3 个发现（各一句）/ 这张卡最站不住的 2 处（各一句）/ 未覆盖项清单。
