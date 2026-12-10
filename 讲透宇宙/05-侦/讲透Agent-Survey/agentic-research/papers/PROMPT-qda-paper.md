你是论文精读写手。任务：对一篇 agent 系统论文做逐节详解，产物落盘为中文精读文档（与本项目已验收的书籍详解同一格式与纪律）。

## 输入（路径均已核实存在）

- **全文**：`/usr-data/data2/aiplus/agentic-books/text/qda-2611.23388.md`（89,821 字符，19 页，带 `<!-- p.N -->` 页码锚；无内嵌目录。章节标题在文本里是"数字单独一行 + 全大写标题单独一行"）
- **原 PDF**（用 Read 工具按页读图，仅用于核实图表与公式）：`/usr-data/data2/aiplus/agentic-books/papers/qda-2611.23388.pdf`
- 论文：*QDA: Closed-Loop LLM Quantization Design with Agents*，arXiv:2611.23388v1 [cs.LG]，2026-11-17；Xingyang Li\*、Tianlang Zhao\*、Song Han、Ligeng Zhu（MIT / NVIDIA，\*同等贡献）。**不要联网**，不要读源码仓——本任务只做论文本身，源码对照由另一条审计线负责。

**章节页码表**（已核实，均指 PDF 物理页）：

| 节 | 页 |
|---|---|
| Abstract + §1 Introduction | p.1 |
| §2 Background | p.2 |
| §3 Motivation | p.3 |
| §4 QDA: Recipe Design by an LLM Agent（方法主体） | p.4-5 |
| §5 The QDA System（系统架构，Figure 4） | p.6 |
| §6 Evaluation（Table 2/3/4，Figure 5） | p.7-9 |
| §7 Related Work + §8 Conclusion + Acknowledgements | p.10-11 |
| References | p.11-15 |
| 附录 A Baselines、B Evaluation Protocol | p.16 |
| 附录 C Data, Contamination and the Evaluator；D Library, Recipes and Efficiency | p.17 |
| 附录 E Agent, Task Statement and Ablation Variants（Figure 6/7 在 p.18；Table 8/9/10 在 p.19，Table 10 是任务书全文） | p.17-19 |

## 产出

写 `/usr-data/data2/aiplus/agentic-books/papers/qda-2611.23388-DEEPREAD.md`。**先写头部并落盘，再开始深读**，之后每写完一节立即追加写盘。

1. **头部**：论文身份（题目 / 作者 / 机构 / arXiv 号与版本日期 / 一句话定位）、全文脉络、证据强度速评（几个模型、几种精度、预算多少、是否报告多次搜索的方差）。
2. **逐节详解**（Abstract 与 §1 合为一节；§2 … §8 各一节；附录 A-E 各一节，E 最重要）。每节包含：
   - 节主旨（1-2 句）
   - 核心内容：方法与机制的实质（KL 评分怎么算、held-out 推理轨迹怎么对 agent 隐藏、长生成检查查什么、搜索循环怎么转、预算怎么记、21 种方法的库怎么组织）；公式用 LaTeX 重写并解释每个符号；关键数字照录
   - 批判性评估：适用边界、未报告的东西、作者立场带来的偏向（MIT HAN Lab × NVIDIA；对比基线里含 NVIDIA ModelOpt 与厂商 checkpoint）、代理指标（KL）与真实能力之间的缝隙、搜索的随机性与可复现性
   - 关键论断 1-2 条，格式「引文或概述」(p.N)
3. **图表精读**：Figure 3（loop）、Figure 4（架构）、Figure 5（searches found）、Figure 6（12 个最终配方）、Figure 7（预算去向）与 Table 2/3/4/5/8/9/10——**用 Read 工具读 PDF 对应页看图内信息**，再与正文对账；文本抽取里公式与表格可能是乱的，以 PDF 页面为准。
4. **尾部「对 Agent 设计的启示」**：10-15 条要点，每条带 (p.N)。侧重：loop / harness 设计（plan → build → score → prune 的循环怎么组织）、**评分器与被评 agent 之间的信息隔离**（怎么从机制上防止 agent 对评分过拟合）、外部裁判（judge）的角色、预算与停止条件、沙箱与"agent 可写任意代码"的安全模型、任务书（Table 10）怎么写、消融即配置差。
5. **尾部「论文自述机制清单」**：一张表——`机制 | 论文怎么声明（中文转述 + 关键英文原词）| 页锚 |`。把论文声称自己有的每个机制（隔离、污染控制、冻结、长生成检查、预算记账、裁判规则、插件与配置等）逐条列出。这张表随后会交给源码审计线逐条对照，所以**要全、要忠实于论文措辞、不要替它补全**。

## 纪律（硬性）

- **页锚必须核实**：引用前用 `sed -n '/<!-- p.N -->/,/<!-- p.N+1 -->/p' 文件` 取整页区间验内容（禁止 `grep -A几行` 只看页头）；锚一律用 PDF 物理页码。
- 文件约 2.5 万 token，可分 3-4 块读（按上表页码切），不要一次全读。
- 每写完一节立即追加写盘，防中断丢稿；若被限流中断，恢复后先查盘上断点。
- 图表与公式以 Read 工具读到的 PDF 页面为准；读不清的地方如实写"图内未核实"，不要猜。
- 中文写作，术语与标识符保留英文。**篇幅：正文各节 1000-2000 字，§4、§5 各 2000-3000 字，附录合计 2500-4000 字（均不计空格）**；证据密度优先，不注水。
- 不联网、不读源码仓、不修改任何既有文件；不调用任何外部大模型 API。
- 遇限流报错（429/1302/1305）sleep 60 秒后重试。

## 回执

完成后报告：节数 / 总字数（`wc -m`）与正文口径字数 / 页锚引用数与唯一页数 / 看图核实了哪些图表 / 最有价值的 3 个发现（各一句）/ 论文最站不住的 2 处（各一句）。
