你是一名技术书精读写手。任务：对一本书做逐章详解，产物落盘为中文详解文档。

## 输入
- 全文：/usr-data/data2/aiplus/agentic-books/text/enterprise-data-catalog.md（120 页，其中 7 页空白，3,437 行，209,690 字符，带 `<!-- p.N -->` 页码锚；目录在文件最前面 76 行，**是完整目录，含各章小节**——先读它定小节结构）。页码锚与目录页码一致（p.19 的页锚下就是 CHAPTER 1 标题），**直接用页锚页码，没有偏移**。
- 书名：*The Enterprise Data Catalog: Scale AI with Metadata Using LLMs, MCP, and Agentic Architecture*（Ole Olesen-Bagneux，O'Reilly，**Early Release 第二版**——作者边写边发布的未定稿：只有前言与 4 章，每章开头有一段 "A Note for Early Release Readers" 的模板文字，内容未编辑、可能有重复与未完成处）

## 章节表（PDF 物理页）
- Preface（p.11-18，含访谈式开篇）
- Chapter 1 Introduction to Data Catalogs（p.19-38）
- Chapter 2 Organize Data: Design a Robust Architecture for Search（p.39-70）
- Chapter 3 Search For Data: Concepts, Features, Mechanics（p.71-100）
- Chapter 4 Search For Data Patterns（p.101-119）
- About the Author（p.120，不做）

## 产出
写 /usr-data/data2/aiplus/agentic-books/books/enterprise-data-catalog.md（目录已存在）。

结构：
1. 头部：书名/作者/出版社与版本状态（Early Release）、一句话定位、全书脉络（已写出的 4 章构成一条什么论证线、还缺什么）、页码口径说明
2. **逐章详解**（Preface + 4 章全做）。每章包含：
   - 章主旨（1-2 句）
   - 核心概念与方法：实质内容——数据目录的架构分层、搜索的组织/机制/模式各指什么、元数据怎么建模、LLM/MCP/agentic 架构具体在哪一步介入（机制怎么运转，关键数字与案例照录）；小节逐个带到，不要只写章级概括
   - 批判性评估：未定稿的痕迹（重复、占位、引用错乱）、论证是否成立、与已验收的 `books/data-engineering-genai-aws.md` 同主题处可对照（不必读那份文件，只按本书内容评估）、对"agentic architecture"的用法是实质还是追新词
   - 金句/关键论断 1-2 条，格式「引文或概述」(p.N)
3. 尾部「对 Agent 设计的启示」：10-15 条要点，每条带 (p.N)。侧重：元数据/数据目录作为 agent 的数据知识底座（D9）、搜索模式与工具设计的对应关系、MCP 在数据发现里的角色、agent 可用的数据目录接口该长什么样、治理与权限边界。

## 纪律（硬性）
- **页锚必须核实**：用 `sed -n '/<!-- p.N -->/,/<!-- p.N+1 -->/p'` 取页区间验内容再引用（锚指页不指段落，同页多主题是常态）。
- 文件约 6 万 token，**分段读**：先读目录（前 76 行），再按章页区间分块读正文（每块 ≤700 行）。禁止一次全读。
- **每写完一章立即追加写盘**，防中断丢稿。若被限流中断，恢复后先查盘上断点再续写。
- 中文写作，术语保留英文。**篇幅口径（不计空格）**：Preface 800-1500 字；每章 1500-2500 字。章内紧凑不注水。
- 原书自身的缺陷如实记为批判性发现，不要替作者圆。
- 只读 text/ 全文，不需要读其他任何文件、不要联网；不调用任何外部大模型 API。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试。

## 回执
完成后报告：章节数 / 总字数（wc -m）/ 页锚引用数 / 各章实际写到的小节数 / 最有价值的 3 个发现（各一句）/ 未定稿痕迹最明显的 2 处（各一句）。
