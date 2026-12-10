# _kb digest 主会话验收账（只追加；读数全部盘上现算）

口径：每份 digest 抽 2–4 条行锚，把源件**整行**打印对读（`sed -n 'Np'`，长行至少读前 700 字符）；另机核「去哪查」每个行段起点是否落在 `SECTIONS.tsv` 的标题行上。**只对工人收工后的终稿验收**：digest 的 mtime 晚于验收时刻的要重验。任一份出现事实错 → 该组升格全量复核。

| 时刻 | 组 | 单元 | 字节 | 行锚数（工具口径） | 抽验行 | 结果 | 章节地图机核 |
|---|---|---|---|---|---|---|---|
| 12-06 20:47 | KB-A | book-agentic-ai-for-dummies | 5536 | 52 | L18／L76／L213-215／L501 | 4/4 | 19 段起点全在标题行（文首约定段按内容划） |
| 12-06 21:05 | KB-A2 | book-agentic-ai-retail | 5970 | 68 | L22／L205／L313 | 3/3 | 16 段全在标题行 |
| 12-06 21:05 | KB-A2 | book-data-engineering-genai-aws | 5985 | 64 | L20／L256 | 2/2 | 15 段全在标题行（L298 尾注按内容划） |
| 12-06 21:05 | KB-A2 | book-mastering-langchain-langgraph | 5970 | 62 | L242／L330／L418 | 3/3 | 20 段全在标题行 |
| 12-06 21:10 | KB-A2 | book-building-ai-systems-python（21:05:02 终稿） | 5995 | 50 | L8／L212／L241／L689／L386／L605 | 6/6 | 10 段全在标题行（38 章按七 Part 组列） |

**书 5/15 已验收**：事实抽验 18/18，行锚越界 0（`kb_tool.py check`）。

## 第二批（12-06 21:10–22:21）：KB-B 5 份＋KB-A/KB-A2 补全量复核＋KB-C/D/E 15 份

**口径升级**：KB-B 全量回源发现「锚在界内却不支撑该句」这类缺口（事实在源件里有、所引行里没有）后，前 10 份全部按「逐条结论、逐分句回源」重做一遍；KB-C/D/E 用 `kb_tool.py support`（v1.2 分句级词面支撑筛）初筛，再对命中的逐条回源。

| 组 | 单元数 | 回源方式 | 结果 | 主会话更正（每处旧文恰好命中一次） |
|---|---|---|---|---|
| KB-B | 5（roadmap／coding-claude-code／theories-practices／building-agentic-ai-systems／codex-cli） | 约 55 个锚逐条 | 事实全部有出处 | 6 处锚缺口：building 2（SWE-bench 死因按 L207 写全限定、「10-100 倍」真出处 L264／L267）、claude-code 1（补 L252）、codex 3（L371／L589／L1047） |
| KB-A/KB-A2 复核 | 5 | 约 95 个锚逐条 | 事实全部有出处 | 6 处：for-dummies 2（五支柱在 L152、Providence 在 L324）、aws 3（DCR 在 L50、压轴引语在 L254、目测趋势启示在 L287）、python 1（VLM 在 L145，L146 是空行） |
| KB-C | 7（cross-compare／security／sdlc／data-architectures／catalog／mapping 论文／mesh） | `support` 初筛 56 条命中（C+D+E 合计）＋逐条回源 | 事实全部有出处 | 1 处：security「查询一个场」在 L123，补锚 |
| KB-D | 4（p6／p5／p5a／p5b） | 同上 | 同上 | 0 |
| KB-E | 4（p8／p10a／p9／p10b） | 同上 | 同上 | 0 |

另：4 份书 digest 的「去哪查」把尾注写成 `- L261 尾注：…`（v1.2 起报 `map range not at heading`）→ 改成 `- 尾注（L261）：…`，WARN 清零。KB-C 工人 21:41:56 被 1302 杀（7 份已全落盘，死时只是在压最后一份的 69 字节），不复活、直接验收。

**读数（22:21 `check`）**：27 份 digest 在盘，FAIL 13＝未写单元数，WARN 2（KB-G 在写的 pi-mono 暂超限；ledger-feedback 源件无 H2 属预期）。

**这轮的三条教训**：

## 第三批（12-07 09:24–09:27）：KB-F／KB-G 死前落盘的 7 份终稿

背景：22:33:03／22:34:14 两组同被 1308 五小时墙杀（重置 12-07 01:03:27）；本会话里 `SendMessage` 复活第三次报 `No transcript found` → 不重写已落盘件，余量以新工人（KB-F2／KB-G2）补。

| 单元 | 字节 | 验收方式 | 结果 |
|---|---|---|---|
| card-p1-claudecode-rea-harness | 5964 | `support` 零告警＋固定种子抽 3 条 | 3/3（L22 中断合成 tool_result／L8 一句话定位／L232 `tengu_ext_diff_accepted`） |
| card-p3-understand-framework-compare | 5996 | 同上 | 3/3（L53 循环内聚度／L160 BM25 中文归零／L107 MetaGPT repair） |
| card-p4b-zju-gui-agent-rl | 5636 | 同上 | 3/3（L63 GiGPO／L265 rollout loop 独立分叉／L13 评测与部署契约） |
| card-p7-closed-loop-search-agent | 5975 | 通读＋`support` | 通读无断尾；五条件／四动词／版本差十五条均带分句锚 |
| audit-pi-mono | 5967 | 通读＋`support` | 通读无断尾；安全默认值三件事与 P0 三项行区间齐 |
| audit-codex | 5984 | `support`＋抽 3 条 | 3/3（L59 两条 SDK 通道／L171 降级链／L4 shallow 未核实声明） |
| audit-deepseek-harness | 5760 | `support`＋抽 3 条 | 3/3（L254 迁移成本／L100 会话格式 V4／L171 默认 workspace-write） |

这两组工人是带着「`support` 告警清零」的要求写的——7 份 156 个分句零告警，说明**把机械筛前置给工人自检**比事后人工全量回源省得多。

**累计 32/41 验收通过**（书 15／15、卡 11／14、审计 4／5、论文 1／2、其余 5 份未写）。

## 第四批（12-07 09:35–09:40）：KB-G2 两份＋一处我漏掉的越界

| 单元 | 字节 | 验收方式 | 结果 |
|---|---|---|---|
| audit-qda（7242→5961 收口；原件备份 `_kb/_progress/KB-G2-qda-before.md`） | 5961 | 通读前 30 行＋整行回源 4 处 | L95「无无改进即停」／L135-137（默认 none、收据链默认关、跳过 .safetensors 与 >64 MiB）全中；压缩后无断尾 |
| paper-qda-2611.23388（新写） | 5935 | 通读＋整行回源 2 处 | L150（ModelOpt 对照低 0.5–1.3 点）／L278（任务书不点名方法）全中 |

**勘误（我自己的漏检）**：09:24 那次 `check` 我用 `grep -E '^WARN|^CHECK|missing digest'` 看结果，把「missing」以外的 FAIL 行滤掉了——`audit-deepseek-harness` 的 `L370-374` 终点越界（源件 373 行）是 KB-G2 工人报出来的。已改为 `L370-373`；此后看 `check` 一律先单独列「非 missing 的 FAIL」。

## 第五批（12-07 09:40–09:44）：KB-F2 两份

| 单元 | 字节 | 验收方式 | 结果 |
|---|---|---|---|
| card-p2-ecosystem-pattern（6599→5950 两轮收口；原件备份 `_kb/_progress/KB-F2-p2-before.md`） | 5950 | `support` 零告警＋整行回源 2 处 | L263（「agent-repos」名下 88% 不是 agent 仓、约 300 仓占 12%）／L15（graph 列几乎无图谱）全中 |
| card-p4a-zju-agent-platforms（新写，四稿 8179→5977） | 5977 | 通读＋`support` 零告警＋整行回源 2 处 | L100（护栏写死、prompt 与 skill 不可覆盖、LLM 永不编写 shell 命令）／L81（Sextant 确定性短路）全中 |

**累计 36/41**（书 15／15、卡 14／14、审计 5／5、论文 2／2；余 KB-H 5 份在写）。**累计 34/41**（书 15／15、卡 11／14、审计 5／5、论文 2／2、余 card-p2（收口中）／card-p4a（在写）／KB-H 5 份）。

**这轮的三条教训**：
1. **机器闸只查锚越界，查不出「锚不支撑该句」**——这类缺口在好工人身上也有约 10% 的分句，集中在多分句共用一组锚的条目。对策＝写作规矩「每个分句各挂各的锚」＋`support` 初筛＋人工回源。
2. **`support` v1.2 自身两处设计缺陷（待 v1.2.1 修）**：①无锚分句继承了「条目末尾那组锚」，而正确的是继承「后面最近的有锚分句」（sdlc／p5b／p10b 三条因此被误报，digest 本身没错）；②按「——」切分把「X——解释（L）」切断。另：只含引号串的分句必被报 NO_LEXICAL_SUPPORT；ASCII 直双引号顺序配对会产出垃圾引语；「」里多是工人的忠实转述（含英译中），不宜当逐字引语查——只对含英文字母／数字的引号串查逐字。
3. **关键词定向搜索要大小写与同义多试**（`landing zone` 对 `Landing Zone`、`同一 embedding` 对 `同一个 Embedding 模型`）：搜索写法不对会造出假缺口，定位不到先换写法再下结论。

备注：
- 行段终点普遍比 `SECTIONS.tsv` 的行段终点少 1 行＝工人不算标题前那个空行，属良性，不要求改。
- 四份书 digest 落在 5970–5995 B（贴 6000 上限）：工人为过闸做了压缩（python 一份自报 7426→5995 三轮）。逐份通读定稿版，未见改意思或断尾。**教训**：21:04 我读到的 python 份是定稿前版本（工人 21:05:02 又改过）——以后等工人收工通知再验收，或验收后比 mtime。
- 行锚数「工具口径」排除 `AL0`／`AL2` 这类前面带字母的串；工人自报 55 是把它算进去了，以工具口径 50 为准。
- 事故：KB-A 首派 20:44:56 被 1302 杀（死前落 1 份），transcript 未留无法复活 → 验收采纳后以 KB-A2 重派续余 4 份。
- 工具验收：`kb_tool.py` v1.0 主会话独立验收 PASS（双解释器；脚本 `drafts/_archive/kb-accept-20261206/accept_kb_tool.py`：合成夹具行区间／围栏跳过／末行无换行／幂等 md5／真实 1077 行重算一致／H1 行段首尾相接／6 个变异体全拦）。审出两处盲区（`L0` 不报、`L5–18` 非 ASCII 连字符锚不进检查）→ v1.1 补丁在途。

## KB-H 补齐（2026-12-09，agent-survey 线代补；工人 general-purpose＋fable）

| 时刻 | 组 | 单元 | 字节 | 行锚数（工具口径） | 抽验行 | 结果 | 备注 |
|---|---|---|---|---|---|---|---|
| 12-09 12:20 | KB-H2 | doc-agent-methodology（12:13 终稿） | 5999 | 76 | L3／L4／L14／L18／L22／L36／L38／L66／L88／L170／L236／L304-311／L315-331／L333／L345-355／L361-380／L386-393／L399-405／L413／L414／L424／L508／L513／L515／L512／L212／L418／L252（主会话对照 12-03 读过的主文档全文逐条核） | 28/28 | `kb_tool.py check` 首跑 FAIL＝`L0 < 1`——digest 里「L0 素材层」是层号不是行锚，被机器当锚；主会话就地改写三处层号表述（「素材层→本档→skill 层→回流层」），改后重跑 sections／index／check |
| 12-09 12:20 | KB-H2 | record-practice-record（12:06 终稿） | 5997 | 72 | L12／L221-223／L356／L507／L508／L552（整行打印对读） | 6/6 | 同上，「L0→L1→L2 skill→L3 回流」「L1 合稿」「L2 提炼」三处层号表述就地改写 |

**`kb_tool.py check` 终态（源与 work4ai 镜像各跑一次）：`CHECK result=PASS FAIL=0 WARN=1`**（WARN＝ledger-feedback 源件无 H2，属预期）。41/41 digest 齐。工人自报规格张力：结构化主文档「去哪查按章节地图列全」＋「多分句各挂各锚」两条硬条款下 digest 顶到 6KB 上限——下次同型件建议放宽到 4–6KB 或只列 H2 级。

| 12-09 20:22 | 勘误 | card-p4b-zju-gui-agent-rl（agent-survey 线审查员查出） | 5997→5997 | 72 | L52 所引源件 L305 | 1/1 | digest「局限与勘误」把 σ_k 补注的源件行写成 L309，实在 L305（L309 是另一条「未改、仅记录」）；就地更正一个数字，字节不变 |
