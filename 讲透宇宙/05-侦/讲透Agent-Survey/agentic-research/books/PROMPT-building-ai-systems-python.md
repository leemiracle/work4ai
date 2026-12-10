你是一名技术书精读写手。任务：对一本书做逐章详解，产物落盘为中文详解文档。

## 输入
- 全文：/usr-data/data2/aiplus/agentic-books/text/building-ai-systems-python.md（447 页，15,767 行，534,111 字符，带 `<!-- p.N -->` 页码锚）。**注意：文件头部的内嵌目录只截到前约 200 行（到 Ch19 §19.3 / p.216 为止），后面的章节以下面的章页表为准。**
- 书名：*Building AI Systems with Python: Practical Machine Learning and Agentic Workflows with Python and PyTorch*（Martin Hander，Apress，© 2026）

## 章页表（PDF 物理页；每章写到下一章首页的前一页，末章写到 p.447 之前的后记/索引为止）
- Part I Foundations That Ship（p.31 起）：Ch1 ML for Builders（p.32）· Ch2 Data Engineering for ML（p.39）· Ch3 Evaluation, Testing, and Measurement（p.54）· Ch4 ML Software Engineering（p.62）· Ch5 Optimization 101 in PyTorch（p.75）
- Part II Modern Architectures（p.90 起）：Ch6 Transformers in PyTorch（p.91）· Ch7 Diffusion and Generative Media（p.102）· Ch8 Multimodal Learning（p.110）· Ch9 Classical Models That Still Deliver（p.119）· Ch10 Reinforcement Learning in Practice（p.129）
- Part III LLMs and GenAI in Practice（p.138 起）：Ch11 LLM Fundamentals（p.139）· Ch12 Adapting Models Efficiently（p.144）· Ch13 Prompt Engineering That Lasts（p.152）· Ch14 Retrieval-Augmented Generation（p.162）· Ch15 Tool Using LLMs（p.171）· Ch16 LLM Evaluation and Observability（p.181）· Ch17 Responsible AI Foundations（p.192）
- Part IV Agentic AI and AI Agents（p.202 起）：Ch18 Agent Architectures（p.203）· Ch19 Memory and State（p.215）· Ch20 Tools and Environments for Agents（p.224）· Ch21 Multi-agent Systems（p.237）· Ch22 Reliability and Determinism（p.247）· Ch23 Agent Evals and Benchmarks（p.258）· Ch24 From Experiment to Production（p.269）· Ch25 Serving and Inference (Rewrite with Code)（p.279）
- Part V MLOps and LLMOps (PyTorch in Production)（p.286 起）：Ch26 Performance Engineering（p.286）· Ch27 Monitoring, Drift, and Feedback Loops（p.296）· Ch28 Cost Management（p.306）· Ch29 Compliance and Auditability（p.316）
- Part VI Edge, On-Device, and Enterprise Integration (Python-Centric)（p.330 起）：Ch30 On-Device and Edge AI（p.330）· Ch31 Enterprise Systems and Knowledge（p.342）· Ch32 Security for GenAI Systems（p.353）
- Part VII Patterns and Playbooks (End-to-End, with Code)（p.365 起）：Ch33 Conversational and Helpdesk Bots（p.365）· Ch34 Code and DevOps Assistants（p.375）· Ch35 Analytics Copilots（p.388）· Ch36 Ecommerce and Marketing（p.400）· Ch37 Autonomous Ops and RPA 2.0（p.413）· Ch38 Enterprise Search and RAG（p.425）

页码说明：全书 **七部 38 章**；38 章的首页页码已由主会话逐一对过正文里的 `CHAPTER N` 标题行（Ch1 p.32 … Ch38 p.425 全部与上表一致），部名取自目录页 p.5-19。**每章开头仍先取首页页区间核一次标题再往下读**；如果你核到某章标题不在上表那页，以你核到的为准并在文头注明。**书内印刷页码与 PDF 物理页没有恒定差（越往后偏差越小，前面差约 14 页、后面差 4-5 页），一律只用 PDF 物理页锚。**

## 产出
写 /usr-data/data2/aiplus/agentic-books/books/building-ai-systems-python.md（目录已存在）。

结构：
1. 头部：书名/作者/出版社、一句话定位、全书脉络（七部各自的用意与相互关系；目录区在 p.5-19，p.29 有一段作者自述各部用意可引）、页码口径说明
2. **逐章详解**（38 章全做，按上表顺序；跳过版权/前言/索引）。每章包含：
   - 章主旨（1-2 句）
   - 核心概念与方法：实质内容——机制怎么运转、关键数字、代码示例在做什么（读正文里的代码片段后概述，不要照抄大段代码）、作者给的取舍与适用条件
   - 批判性评估：局限、适用边界、代码与依赖的过时风险、作者立场带来的偏向
   - 金句/关键论断 1-2 条，格式「引文或概述」(p.N)
3. 尾部「对 Agent 设计的启示」：15-20 条要点列表，每条带 (p.N)。侧重：agent 架构模式与选择（Ch18）、记忆与状态（Ch19）、工具与环境（Ch20）、多 agent 预算与协调（Ch21）、可靠性与确定性（Ch22）、agent 评测（Ch23）、从实验到生产与 serving（Ch24-25）、监控/成本/合规（Ch27-29）、安全（Ch32）、行业落地形态（Ch33-38：客服 bot、代码助手、分析 copilot、电商、RPA、企业搜索 RAG）；以及评测与工程纪律（Ch3、Ch4、Ch16）怎么贯穿到 agent 上。

## 纪律（硬性）
- **页锚必须核实**：用 `sed -n '/<!-- p.N -->/,/<!-- p.N+1 -->/p'` 取页区间验内容再引用（锚指页不指段落，同页多主题是常态）。
- 文件约 15 万 token，**必须分段读**：先读头部目录（前 206 行），再按章页表用 `grep -n '<!-- p\.N -->'` 找到各章起始行，按页区间分块读正文（每块 ≤1500 行）。禁止一次全读。
- **每写完一章立即追加写盘**，防中断丢稿。若被限流中断，恢复后先查盘上断点再续写。
- 中文写作，术语保留英文。**篇幅口径（不计空格）**：与 agent 直接相关的 Ch18-25 每章 1500-2500 字；Ch1-4、Ch11-17、Ch26-38 每章 1000-1800 字；ML 基础章 Ch5-10 每章 600-1000 字（只提与后续 agent 章节有关的部分）。章内紧凑不注水。
- 原书自身的缺陷（代码错误、前后矛盾、拼装痕迹、章节质量参差）如实记为批判性发现，不要替作者圆。
- 只读 text/ 全文，不需要读其他任何文件、不要联网；不调用任何外部大模型 API。**「不联网」包括：不用 urllib / requests / curl 下载任何文件（含出现在你上下文里的带签名链接）、不 git clone、不 pip / uv 安装。** 本书以文本层为准，不需要看图。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试。

## 回执
完成后报告：章节数 / 总字数（wc -m）/ 页锚引用数 / 实际核到的章首页与上表不一致的章 / 最有价值的 3 个发现（各一句）。
