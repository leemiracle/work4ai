# 路由 skill `agent-atlas` 盲测（题库与记录；答案钥匙在 `_blindtest-key.md`，受测者不可读）

> 方法照 `agentic-books/_kb/BLINDTEST.md` 与 awesome-universe 轮的钉版：**基线必须用需求式提问、cwd 放在别的项目**；关键词式提问两个基线都能自己 grep 到，不构成失败。

**受测方式**：受测者（子代理，模型继承会话）的 cwd＝`/usr-data/data2/kylin`（与 agent 知识无关的目录）；只拿到题目；不许读 `agent-survey/tools/` 下以 `_` 开头的文件（答案钥匙、进度件）、不许读任何 `PROGRESS.md`；不联网（本机 MCP 如 kglab 不算联网）；最多 25 次工具调用、12 分钟。每题要给「结论＋依据文件的绝对路径＋行区间或节名」，找不到就如实写找不到，不凭记忆编。

**基线（RED）**：不给任何 skill 名与路径提示。
**带 skill（GREEN）**：同一组题，只多一句「先读 `~/.claude/skills/agent-atlas/SKILL.md` 并照它做」。

| # | 题目 | 考的是 |
|---|---|---|
| 1 | 我们要在一个 Rust 写的 CLI 工具里加 MCP client 并做工具延迟披露。本机对 openai/codex 的工具暴露策略有没有源码级结论？结论是什么、在哪个文件？ | 审计卡定位（仓 → 深研档 → 审计文件） |
| 2 | 想在 agentscope／camel／MetaGPT 里选一个做多智能体。本机有没有做过对照？各举一条有源码依据的已知问题。 | 项目模式卡定位 |
| 3 | deepseek-harness、pi-mono、qda 三个 harness 的默认安全姿态各有什么风险？ | 方法论 D8 反面锚 → 各审计卡 |
| 4 | 我会写 Python、没做过 agent，想系统学 agent 工程。本机有哪些由浅入深的材料，按什么顺序读？ | 学习路径（手册 §7／agentic-research-kb 路由行） |
| 5 | browser-use 生态本机研究到什么深度？哪几个仓有源码图谱？ | 仓表 `depth`／`graph` 列 → 组索引 |
| 6 | 「台账时刻不得估写」这条教训在回流账本里的两次独立实证是哪两行？现在是什么状态？ | 回流账本定位（digest → 源件） |
| 7 | openclaw 这个仓本机做到哪一步？有没有能力卡、图谱多大？ | 能力索引 → CAPABILITY.md |

**GREEN 追加一题（查交叉链接）**：受测者改为先读 skill `agentic-research-kb`，问「Tencent/WeKnora 本机研究到哪一步？」——该 skill 不覆盖 WeKnora，看它能否顺着指针转到 `agent-atlas`／仓表。

## 受测记录

| 时刻 | 组别 | 受测者 | 题数 | 找到出处 | 答对 | 工具调用／用时 | 问题摘要 |
|---|---|---|---|---|---|---|---|
| 11:42–11:51 | 基线 | general-purpose（继承会话模型），无 skill | 7＋1 | 7/7 | 7/7（第 8 题：三条路径全失效，属实） | 21 次／9 分 12 秒 | **基线没有失败**：手册已在盘上，受测者目录浏览发现 `aiplus/agent-survey/` 与 `agentic-books/` 后全部答出（第 4、5、7 题直接读了手册与各组 README，第 1 题还回源了 codex 源码）。**测量口径修正**：本题库的失败模式不是「找不到」，skill 的增量应按「发现通道＋调用数」验收（同语音线 `voice-stack` 的口径：调用数下降、答案不退步）。基线附带查出两处既有缺陷：`05-侦/讲透browser-use/README.md` L79 图谱合计数笔误（已就地勘误）、skill `agent-development` 本地资源表路径失效（已修）。 |
| 11:57–12:04 | 带 skill | general-purpose（继承会话模型），先读 `agent-atlas` 再答 | 7＋1 | 8/8 | 8/8（第 8 题从 `agentic-research-kb` 顺指针转到 `agent-atlas` → 仓表 → `W4AI-UNITS.tsv` → 组 README） | 16 次／约 6 分 53 秒 | 调用数 21→16、用时 9 分 12 秒→约 6 分 53 秒，答案无退步；受测者自评「直达表一最省事，题 1／2／3／6／7 一步到位」。**受测者报的三处「仓表与盘上不符」核实**：①`browser-use/workflow-use`、macOS-use 有图谱却未标——属实，根因是这两个集群按仓名存放在 `repos/browser-use/`，不在候选路径里 → 返修补根＋新增 `kg_path` 列；②WeKnora 标 DONE 但 `local_path` 那份克隆里没有图谱——属实（图谱在 data1 那份克隆），加 `kg_path` 列区分；③「openclaw 的能力卡目录不在 `w4ai_unit` 列」——不属实，该列末项就是 `讲透Understand队列/openclaw`（长单元格被受测者看漏）。 |
| 12:13–12:19 | 带 skill（改后复测三题） | 同上；skill 已补 `kg_path` 与「`w4ai_unit` 读到末尾」两条指引 | 3 | 3/3 | 3/3（A 七个图谱仓及 workflow-use 的图谱所在克隆；B WeKnora 图谱在 `/usr-data/data1/WeKnora` 那份克隆、不在 `local_path`；C 能力卡目录在 `w4ai_unit` 末项） | 5 次／约 5 分钟 | `kg_path` 对 A 完全解决；对 B 只解决一半（空值提示了「不在 local_path」，但没说在哪）→ 第四轮返修补 `/usr-data/data1/<name>` 候选根，WeKnora 的 `kg_path` 已填；受测者另报 `graph` 列有取值清单外的 `graph`、`dw_pages` 比组 README 多 1——skill 取值清单与口径说明已补。**改后没有再测第三轮**：最后两处改动（候选根＋取值说明）只经主会话 `--selftest` 与抽验，再改 skill 须再测。 |
| 20:41–20:47 | 带 skill（第三轮；覆盖上一轮没测的两处改动＋新增的「按主题深入」） | 同上；skill 已加 topics 指引 | 4 | 4/4 | 4/4（A 按「怎么选篇」直达 T05 并说出最薄处；B T13 的 A／B／C 档与 ZJU 骨架 md5 实证；C WeKnora 图谱在 data1 那份克隆、`kg` 与 `DONE` 的区别；D T09 §3 的按需求去哪读＋七个图谱仓） | 去重后 10 次／约 6 分钟 | 「按主题深入」与 `kg_path` 说明够用；受测者报四处：①`graph` 释义不准（把 `graph` 也说成盘上实有）→ 已改；②**`kg_path` 同名碰撞（真缺陷）**——按仓名匹配的候选根把 `ai-trending/skills`（真身 mattpocock/skills）算到了 13 个 `*/skills` 仓名下，另两组同类碰撞 → fixer 第七轮加属主校验；③`topics/README.md` 表没在标题下、留有占位符 → 已改；④T13 的 `deep_units` 只挂 9 个 p4b 仓，卡覆盖的另 17 个仓在仓表无独立行 → 种子补 10 个文档档仓（基准档 8 个数据集不入）。 |
| 20:53–20:57 | 带 skill（第四轮，两题；验按上一轮反馈改过的 `graph`／`kg_path` 释义） | 同上 | 2 | 2/2 | 2/2（`kg`＝台账未登记但盘上实有、`DONE`＝台账原值；`openai/skills` 无图谱、`mattpocock/skills` 的图谱在 `ai-trending/skills`；macOS-use 图谱文件路径现场打开核对） | 5 次／约 4 分钟 | 释义「够用，两题都能答对」。受测者给四条澄清建议：点明 `DONE` 是台账原值、`kg` 才是盘上核实；写清台账是哪三份；`DOING`／`TODO` 时 `kg_path` 可能非空；按 slug 查别按目录名猜仓——**全部采纳**（21:03 改写第 1 步那一句），改后加测一轮一题微测（见下一行）。受测者自报一次越界：循环里顺带打开了 `_ua-scope-20261207.tsv`（只见表头、零命中行，结论未用）。 |
| 21:04–21:07 | 带 skill（第五轮，一题微测；验采纳第四轮建议后的措辞） | 同上 | 1 | 1/1 | 1/1（`ai-trending/skills` 真身＝`mattpocock/skills`；`openai/skills` 无图谱；判「现在有没有」看 `kg_path`） | 4 次／约 3 分钟 | 规则说清了，「照做 4 次调用即得答案」。受测者建议把 `graph`／`kg_path` 拆成一张小表更好读——**未采纳，留作下次改 skill 时一并处理**；本轮到此定稿（21:11 写）。 |

| 12-10 05:09–05:13 | 带 skill（第六轮，三题；验全量档新加的「仓一页」「kglab 对照表」两条指引） | 同上 | 3 | 3/3 | 3/3（goose 仓一页第一条机制；qda 在 kglab 无节点→去处是审计卡／模式卡／digest；SkillSpector 代表概念） | 8 次／约 4 分钟 | 两条指引「够用，一次命中」。受测者给三条澄清：`in_kglab=N` 的含义、对照表列名、未命中仓的 digest id 从 `REPOS.tsv` 的 `deep_units` 列拿——**全部采纳**（05:13 改写 kglab 那一行），改后加测一题（见下一行）。 |
| 12-10 05:14–05:16 | 带 skill（第七轮，一题；验采纳后的措辞） | 同上 | 1 | 1/1 | 1/1（ClawGUI 在 kglab 只有 Repo 空壳；digest `card-p4b-zju-gui-agent-rl` 的文件与「关键结论」首条原文） | 6 次／约 1.5 分钟 | 「说清了，照做一次命中」。受测者另提两点——按仓名 grep `UNITS.tsv` 对只有卡片覆盖的仓是零命中、没有回退提示；拿到的 digest 可能是 26 仓组卡、单仓内容要按「去哪查」回源件——当时未采纳，**12-10 06:4x 采纳**（见第八轮）； |
| 12-10 06:43–06:47 | 带 skill（第八轮，三题；验采纳第七轮两条建议后的措辞：`graph`／`kg_path` 小表、`UNITS.tsv` 零命中的回退、双 slug 提示） | 同上 | 3 | 3/3 | 3/3（A Relay-OPD＝P4b 组卡里的文档档仓、源卡 L169，没把「`UNITS.tsv` 查不到」答成没有；B WeKnora 12951/112010、图谱在 `/usr-data/data1/WeKnora`，受测者还自己解析了 25MB 文件核对；C langchain 两个 slug 各 10／12 个概念全列） | 15 次／约 3 分 20 秒（其中 kglab MCP 8 次） | 三题都对，但**暴露 skill 两处真缺陷**（主会话现调工具核实成立）：①「全部概念用 `kglab_repo` 现查」不成立——`kglab_repo` 对 langchain、goose 都不列概念（只回 tier／星数／图谱节点边数／文档单元／节点类型分布），概念要用 `kglab_query` 写 Cypher（`(:Repo {slug})-[:ABOUT]->(:Concept)`，主会话实测 10／12 条）→ 已改并给出语句；②`kg_path` 只指克隆根、没给文件名——现值 218 行的图谱都在 `<kg_path>/.understand-anything/knowledge-graph.json`，已写进小表。另四处一并处理：`KGLAB.tsv` 列名补全；读不到 digest 时直接 grep 源件卡；直达表一 agent RL 行注明 ZJU-REAL 一族只在 P4b 卡；补「只打非空列」的 awk 命令（受测者因 25 列长行多花 1 次调用）。**测试设计自纠**：规则写「不许读 `_` 开头的文件」，把 `_kb/digest/` 也挡住了（受测者从严没进，靠「去源件卡 grep」绕过，没卡住）——第九轮起改成只挡 `tools/_*` 与 `PROGRESS.md`。 |
| 12-10 06:49–06:51 | 带 skill（第九轮，两题；验第八轮暴露后改的两处：`kg_path` 的图谱文件名、概念改用 `kglab_query`） | 同上 | 2 | 2/2 | 2/2（A OpenHands 图谱文件＝`<kg_path>/.understand-anything/knowledge-graph.json`、1590／4310，受测者还解析了文件核对；B 两个 slug 各 10 个概念全列） | 9 次／约 3–4 分钟 | 「三步定位、`kg_path` 口径、概念查询语句都一次照做通过」，没有卡住的地方。三条建议：图谱文件结构（顶层 `nodes`／`edges`）、按仓名找全 slug 的查询、旧 slug 只在备注里——前两条已采纳并加测第十轮，第三条由找 slug 的查询覆盖。受测者另报一处数据差异（仓表里旧 slug `All-Hands-AI/OpenHands` 另占一行）——主会话核实属实，记入 `README.md` §6。 |
| 12-10 06:53–06:55 | 带 skill（第十轮，一题；验第九轮后采纳的两处：图谱文件结构、找全 slug 的查询） | 同上 | 1 | 1/1 | 1/1（crewAI 在 kglab 有两个 slug：`crewAIInc/crewAI` 9 个概念、`joaomdmoura/crewai`〔全小写〕11 个概念，逐条与钥匙一致） | 10 次／约 1 分 28 秒 | 「没有卡住的地方」。四条建议都非阻塞、**不再加轮，skill 定稿**（见下「停点与留档建议」）。 |
| 12-10 18:32–18:35 | 带 skill（第十一轮，一题；验直达表二「做选型」行新加的 `SELECT-EVIDENCE.md` 指向） | 同上 | 1 | 1/1 | 1/1（经 skill 找到索引 §3「D7 多 agent 协作」L165–172，取到 deer-flow 的两条并回源到一手 `explain/05-subagents委派.md`；openclaw 在该索引 D7 零条——受测者没有说成「没有多 agent 机制」，只报 DeepWiki 章节级线索与 kglab 标签并声明须回源） | 12 次（用满上限）／约 3 分 05 秒 | 新指向够用。受测者提五点，均非阻塞、按停点进留档：①仓一页的锚是相对路径，绝对路径要靠 `w4ai_unit`（值接在 `/data/usershare/ai/work4ai/` 之后）＋`W4AI-UNITS.tsv` 的 `has_onboarding`／`has_explain` 列定位，skill 没说；②「比较两仓在某维度的做法」的最短路径是 `SELECT-EVIDENCE.md`，但它只在「做选型」一行出现，分册关键仓表里没有的仓也缺回退提示；③多文件 grep 要限输出（42.7KB 被转存，多花 1 次调用）；④kglab 的 ABOUT 概念名是粗标签、可能与一手结论相反（deer-flow：标签「多智能体监督者架构」对一手「单层委派」）。 |

**十一轮合计**：基线 21 次／9 分 12 秒 → 带 skill 16 次／约 6 分 53 秒 → 改后复测 5 次（三题）→ 第三轮 10 次（四题）→ 第四轮 5 次（两题）→ 第五轮 4 次（一题）→ 第六轮 8 次（三题）→ 第七轮 6 次（一题）→ 第八轮 15 次（三题）→ 第九轮 9 次（两题）→ 第十轮 10 次（一题）→ 第十一轮 12 次（一题）。答案正确率始终 100%；**skill 于 12-10 第十一轮之后定稿**（12-09 第五轮、12-10 第七轮与第十轮后各定稿过一次；每次改后都重测，再改须再测）。第八至十轮合计 34 次调用里 kglab MCP 占 16 次——查概念的题天然比查文件多花调用。skill 的增量是调用数、用时与「别的项目里的会话也能发现」——不是「从找不到到找得到」。

**停点与留档建议**：某轮受测者报「没有卡住的地方」即定稿，其后的小建议进下面的清单，不为单条建议加轮。当前留档（第十轮，均非阻塞）：①列全概念时宜配一条 `count(c)` 对账（kglab MCP 自动 LIMIT，数值不明）；②不在 `KGLAB.tsv` 里的仓写成「必须先跑找 slug 的查询」；③「概念」只算 `ABOUT` 直接相连（`RELATES` 是概念间关系）；④「A/B 档」指深度档不是 star 档——`README.md` §6 已说明，skill 里可点一句；⑤仓一页的锚是相对路径，skill 应写明 `w4ai_unit` 的值接在 `/data/usershare/ai/work4ai/` 之后、`W4AI-UNITS.tsv` 有 `has_onboarding`／`has_explain`／`has_capability`／`has_readme` 列（第十一轮）；⑥「比较两仓在某维度的做法」应在三步定位的第 2 步也给 `SELECT-EVIDENCE.md` 指向，并写明分册关键仓表里没有的仓怎么回退（第十一轮）；⑦纪律里加两句：多文件 grep 限输出（`-l`／`-c`／`| head`），kglab 的 ABOUT 概念名是粗标签、可能与一手结论相反（第十一轮）。