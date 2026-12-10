你是一名技术书精读写手。任务：对一本小册子做逐节详解，产物落盘为中文详解文档。

## 输入
- 全文：/usr-data/data2/aiplus/agentic-books/text/roadmap-agentic-ai-engineer-2026.md（23 页，639 行，41,892 字符，带 `<!-- p.N -->` 页码锚；目录在前 18 行）。
- 书名：*Roadmap to Become an Agentic AI Engineer in 2026*（Lamhot Siagian；自学出版的小册子）。**正文页眉写的是 "Agentic AI Engineer Roadmap (2026) — Interview Q&A"，全文是问答体**：每个大节下有编号的问题（"1.1 Question: …" / "Answer: …"）。**注意编号错一位**：目录第 N 项对应正文大节 N-1（目录第 3 项 "LLM Fundamentals" 的正文标题是 "3"）。

## 节页表（PDF 物理页，均已核到标题行）
1 How to Use This Roadmap（p.4）· 2 Python Fundamentals (for Agentic AI)（p.5）· 3 LLM Fundamentals（p.7）· 4 Pick a Framework (LangChain/LangGraph vs CrewAI vs AutoGen)（p.9）· 5 Advanced Framework Concepts（p.11）· 6 Memory Management (Short-Term, Long-Term, Checkpointing)（p.13）· 7 Tool Integration（p.15）· 8 RAG Systems (Vector Stores, Embeddings, Retrieval Strategies)（p.17）· 9 Agents & Multi-Agents (ReAct, Supervisors, Communication)（p.19）· 10 Build Real-World Projects (FastAPI, Streamlit/UI, Docker, AWS)（p.21）· 11 Quick Checklist: The Right Order to Learn (2026)（p.23）
（p.1-3 是封面/版权/目录，不做。p.7、p.11、p.15 三页的标题行主会话未直接核过，读到后以实际为准。）

## 产出
写 /usr-data/data2/aiplus/agentic-books/books/roadmap-agentic-ai-engineer-2026.md（目录已存在）。

结构：
1. 头部：书名/作者、一句话定位、全书脉络（"foundation-first" 的学习顺序）、读者设定、页码口径说明
2. **逐节详解**（11 节全做）。每节包含：
   - 节主旨（1 句）
   - 核心内容：这一节回答了哪些问题、每个答案的要点（实质内容：给出的判据、步骤、代码或架构示例在做什么、提到的工具与库）——问答体要把"问"和"答的骨架"都带到，不要只列问题
   - 批判性评估：答案是否准确、是否过时（2026 年的框架格局与命名）、深度够不够、有没有把面试话术当成工程实践
   - 关键论断 1-2 条，格式「引文或概述」(p.N)
3. 尾部「对 Agent 设计的启示」：8-12 条要点，每条带 (p.N)。侧重：框架选型判据（D12）、记忆与 checkpoint（D5）、工具集成（D4）、RAG（D9）、多 agent 模式（D7）、从学习路线反推的能力清单与常见误区。这本是入门级材料，**没有工程细节的地方如实写"本书不涉及"**，不要替它拔高。

## 纪律（硬性）
- **页锚必须核实**：用 `sed -n '/<!-- p.N -->/,/<!-- p.N+1 -->/p'` 取页区间验内容再引用（锚指页不指段落，同页多主题是常态）。
- 文件约 1.2 万 token，分 2-3 块读即可。**每写完 3-4 节追加写盘一次**。
- 中文写作，术语保留英文。**篇幅口径（不计空格）**：每节 300-800 字，第 4、6、8、9 节可到 900 字；全书正文 5,000-8,000 字。节内紧凑不注水。
- 原书自身的缺陷如实记为批判性发现，不要替作者圆。
- 只读 text/ 全文，不需要读其他任何文件、不要联网；不调用任何外部大模型 API。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试。

## 回执
完成后报告：节数 / 总字数（wc -m）/ 页锚引用数 / 各节实际问题数 / 最有价值的 3 个发现（各一句）/ 最过时或最不准的 1 条答案（一句）。
