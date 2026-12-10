# agent-survey · agent 知识与仓库系统性汇总（入口）

> **一句话**：把本机从 2026-08 到 2026-12-09 调研过的 agent 相关知识与仓库收拢成一个可引用的入口——五代资产全景、统一仓表（带四档研究深度）、知识单元表、人类手册、智能体路由 skill。
> **生成**：2026-12-09，主会话直读索引件＋一个写码工人（`tools/build_landscape.py`）。**只汇总、不新增研究，没有重跑任何基准**。时间线与回源记录见 `PROGRESS.md`。
> **路径约定**：`work4ai/`＝`/data/usershare/ai/work4ai/`，`aiplus/`＝`/usr-data/data2/aiplus/`，`repos/`＝`/usr-data/data2/repos/`。
> **work4ai 镜像**：`work4ai/讲透宇宙/05-侦/讲透Agent-Survey/`（同步命令见镜像目录的 `README.md`）。

## 0. 速览（TL;DR）

1. **知识的主干已经成形**：十四条总律＋D1–D14 逐项选择表＋46 条反模式（`aiplus/agentic-books/AGENT-METHODOLOGY.md` v1.6），证据底座是 15 本书详解、14 张项目卡、4 份源码级审计、2 篇论文精读，外加 2026-08 的讲透系列（52 个知识单元，实验本机跑通）。
2. **仓库多、深研少**：机读仓表共 2,029 仓（核心 1,203 ＋ 相邻 826）；其中深研档（A）52 个、图谱档（B）207 个、仅知识层（C）1,293 个、只有克隆或清单（D）477 个（`STATS.md` 现算）。
3. **最厚的深研资产集中在 harness**：codex／deepseek-harness／pi-mono／qda 四份审计＋Claude Code 逆向 14 册＋13 仓能力卡——选型与审配置先看这里。
4. **选型的真变量是六条分化谱系**（自主性／安全姿态／动作表达力／编排成本／断言哲学／工具粒度），不是框架品牌。
5. **四个头部 harness 的默认安全姿态都不是最强档**（环境变量全量继承／网络不在沙箱词表／fail-open／隔离级别 none）——拿来即用前先审默认值。
6. **个人提升走四段路径**：入门 → 上手 harness → 架构 → 前沿，每段配一个输出倒逼输入的练习（手册 §7）。
7. **知识带回流回路**：教训记 `FEEDBACK.md` → 巡检 → 二次实证升格进主文档；方法论 v1.2–v1.6 五版全部由此而来。
8. **最大盲区**：star≥1 万却没有源码图谱的仓 289 个；agent 线 201 仓里 164 个无图谱；DeepWiki 对论文配套仓覆盖率仅 7%。
9. **两个入口怎么用**：人读手册；智能体加载 skill `agent-atlas`（或直接查 `REPOS.tsv`／`UNITS.tsv`）。
10. **要按主题深入读分册**：`topics/` 15 篇（编码 agent／框架／上下文／工具协议／记忆／多智能体／自进化／技能／浏览器／RAG／Deep Research／评测安全／agent RL／运行时平台／本机实战），每篇「已知结论（带锚）／关键仓（现算）／按需求去哪读／未决」。
11. **要深入看某一个仓**：`repo-pages/` 47 篇仓一页（openclaw、ECC、goose、browser-use 一族、OpenHands、WeKnora、A2A、MCP 规范本体…），每页「为什么值得看／关键机制／已知问题与边界／去哪读」；只有图谱、没有 onboarding 的 38 个仓看 `repo-pages/graph-only.md`（B 块最省档：是什么、图谱多大、去哪读）。
12. **kglab 覆盖有边界**：核心 A/B 档 157 仓里 129 个在本机知识图谱 kglab 里有节点（103 个带图谱、98 个有 ABOUT 概念）；**28 个未命中的全是只有审计卡／模式卡覆盖的研究仓**（ZJU-REAL 一族 23 个、qda、pi、Liquid4All 两个、mapping-networks）——kglab 的覆盖跟着 DeepWiki／understand 走，卡片研究不进图谱，这些仓的概念追问走 `agentic-books` 的 digest。

## 1. 资产全景

五代资产、五个入口，此前互不打通——全景表、时间线与本包补的缺口见手册 §1。一句话版：

| 代 | 资产 | 入口 |
|---|---|---|
| G1 2026-08 讲透系 | 讲透 Agent 主线、四部曲、实战案例、全景综合、Claude Code 逆向 | `work4ai/讲透宇宙/01-学/讲透Agent/` |
| G2 2026-09～10 | agent-kb（anthropics／allenai／huggingface 782 仓） | `work4ai/agent-kb/` |
| G3 2026-10～11 | agent-repos 综合报告、201 仓×十二层、harness 80 仓×七层、各组知识层 | `repos/agent-repos/SYNTHESIS/`、`aiplus/agent/`、`aiplus/harness/` |
| G4 2026-11-20～12-07 | understand 图谱队列、13 仓能力卡、跨仓模式 | `work4ai/讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md` |
| G5 2026-11-25～12-07 | 15 书／14 卡／4 审计／方法论 v1.6／回流账本／`_kb` 41 digest | `aiplus/agentic-books/` |

## 2. 导航

| 文件 | 内容 | 什么时候读 |
|---|---|---|
| `Agent知识总汇手册.md` | 十分钟上手表、全景、十四条总律、D1–D14 速查、六条谱系、反模式精选、十二层版图、学习路径、坑精选、盲区 | 第一次进来；要学习或选型 |
| `REPOS.tsv` | 机读仓表：slug × 层 × star × 研究深度 × 去哪读 | 查「某仓研究过没、到哪一步」 |
| `LAYERS.md` | 十二层分层仓表（机算，给人读） | 按层看代表仓 |
| `UNITS.tsv` | 知识单元表（书／卡／审计／论文／讲透系列／实战／skill／自建项目） | 按主题找知识件 |
| `STATS.md` | 机算统计与缺口清单 | 要数字、要排下一步 |
| `KGLAB.tsv` | 仓表 × kglab 知识图谱对照（核心 A/B 档 157 仓：命中 129／未命中 28；带图谱数、概念数、代表概念） | 要做概念级追问，或看某仓在知识图谱里有没有节点 |
| `W4AI-UNITS.tsv` | work4ai 知识单元索引（DeepWiki 页数／图谱配套／repo-docs） | 要找某仓的知识层落在哪个讲透目录 |
| `topics/` | 15 个主题分册（T01–T15）＋`README.md` 索引 | 要按主题深入 |
| `repo-pages/` | 47 篇仓一页＋`README.md` 索引（按主题选页）＋`graph-only.md`（38 个仅图谱仓一览） | 要深入看某一个仓 |
| `SELECT-EVIDENCE.md` | 选型证据索引（C 块最省档）：11 个对象的 D1–D14 逐维行号＋20 个只有仓一页的对象的条目维度归类 | 按设计维度横向比、找某一维的带锚证据 |
| `seed/` | 手维护种子（知识单元、卡片覆盖、核心仓补充、仓一页清单、扫描根） | 新增知识单元、补仓或加仓一页时改 |
| `tools/` | `build_landscape.py` 与任务书 | 数据变了要重算 |
| `PROGRESS.md` | 台账：时间线、验收记录、下一步 | 核对本包数字；续做 |

## 3. 按需求入口

**人**：手册 §0 的「你想做什么 → 去哪查」。

**智能体**（没有 skill 时的三步）：

1. 查仓：`grep -i '<slug 或关键词>' aiplus/agent-survey/REPOS.tsv` → 看 `depth`（A 深研／B 图谱／C 知识层／D 仅克隆）与 `deep_units`／`w4ai_unit`／`local_path` 列决定去哪读。
2. 查知识：`grep -i '<主题词>' aiplus/agent-survey/UNITS.tsv` → 按 `path` 读；agentic-books 的 41 个单元先读 `aiplus/agentic-books/_kb/digest/<id>.md`。
3. 做设计／审查：加载 skill `agent-methodology`；按 D1–D14 横向比本机有资产的仓，先查 `SELECT-EVIDENCE.md`（哪个对象的哪一维已有带锚证据、去哪读）；审计一个仓：skill `agent-project-audit`；harness 建设：skill `harness-engineering`。

## 4. 深度口径

| 档 | 判据（机器） |
|---|---|
| A 深研 | 被 agentic-books 审计卡／模式卡／论文精读覆盖，或扫描单元含 `CAPABILITY.md` |
| B 图谱 | 图谱状态 DONE／YES／graph，或任一本地克隆里存在 `.understand-anything/knowledge-graph.json`，或能力索引记有图谱（后两种情形 `graph` 列写 `kg`；DOING／partial 也记 B，`graph` 列原样保留） |
| C 知识层 | DeepWiki TRUE_100，或扫描到知识层页，或 repo-docs 兜底 |
| D 仅克隆 | 其余 |

范围：`core`＝201 仓×十二层 ∪ harness 80 仓 ∪ 被卡片覆盖的仓 ∪ agent-repos 里八个 agent 主题 ∪ 落在 agent 专项讲透组里的单元 ∪ `seed/core-extra.tsv` 补入的仓（MCP 规范本体与 agent-RL 训练框架）；`adjacent`＝agent-repos 的四个相邻主题与 a-tier 队列其余行。

## 5. 与相邻入口的关系

- **`aiplus/agentic-books/_kb/`**（skill `agentic-research-kb`）：书／卡／审计那 41 个单元的导航，本包不重复它，只收录其索引。
- **`work4ai/讲透宇宙/01-学/讲透Agent/` 与 `05-侦/讲透Agent/`**：前者是教程与实战（G1），后者是 179 个仓的 DeepWiki 知识层——同名不同物。
- **`repos/agent-repos/SYNTHESIS/`**：agent-repos 2549 仓的生态综合（18 主题、收录规律、盲区），本包的 `REPOS.tsv` 复用其打分表。
- **`aiplus/voice-survey/`、`work4ai/讲透宇宙/05-侦/讲透Awesome-Universe/`**：同配方的两个先例（语音线、开源弹药库）。
- **`aiplus/research-direction/`**：研究方向层面的裁决（问题空间、武器库、验证器工程），本包只做入口收录。

## 6. 口径与局限

- 只转述、未重跑；手册里标「转述」的数字引用前回源件。
- 深度档由机器判定，D 档里可能混有被别的线读过但没留产物的仓；清单不保证穷尽。
- star 多源（2026-11-13 实查与 2026-10-30～11-09 快照并存），`stars_src` 列记来源；主题分类是关键词规则，有约 ±10% 噪声。
- G1 讲透系与三镜全景是 2026-08 快照，SYNTHESIS 是 2026-11-09 快照。
- **两套 A/B/C**：`REPOS.tsv` 的 `tier` 是 star 档（分层用），`depth` 才是研究深度——本包与 skill 说「A 档」「核心 A/B 档」一律指 `depth`（例：`crewAIInc/crewAI` 是 `tier=A`、`depth=C`，所以不在 `KGLAB.tsv` 里）。
- **仓表按「slug＋克隆」计行**：改名仓在新旧 slug 下各有一份克隆时占两行（已知两例，都是 C 档：`All-Hands-AI/OpenHands`、`modelscope/agentscope`——旧 slug 那份克隆更新，2026-05-28）；`aliases` 列只在 8 行记了旧 slug。合并它们要动生成器并重算全表，留给下一次数据刷新。

## 7. 维护

- 数据变了（新克隆／新 DeepWiki／新 understand 图谱）：`python3 aiplus/agent-survey/tools/build_landscape.py`（五件机算件自动刷新；`--selftest` 自检），再对照 `STATS.md` 改手册与本文的数字。
- 新增知识单元：`seed/units-seed.tsv` 加一行（路径先核实存在）→ 重跑脚本。
- 新增审计卡／模式卡：`seed/card-covers.tsv` 加一行 → 重跑。别名行负责归并，不要删（删掉会变成两行）。
- 五张源表都不收的 agent 仓：`seed/core-extra.tsv` 加一行 → 重跑。
- 主题分册：`python3 aiplus/agent-survey/tools/build_landscape.py --check-topics` 机检；仓一页：`--check-repo-pages`。
- 裁决证据：`tools/evidence/`——仓一页口径冲突回源码时落的三份名单（如 `opencode-cassettes-20261210.json`），复现用。
- `KGLAB.tsv` 不随机算刷新：核心 A/B 档集合变了，按 `tools/TASKBOOK-kglab.md` 重查（或只查新增 slug 后追加）；重查前可用 `tools/kglab/kglab_verify.py` 把现有 157 行逐项对回图谱。
- **kglab 里有两个 slug 节点的仓**（新旧名各一个、概念各抽各的，追问时两个都查）：langchain（旧 `hwchase17/langchain`）、SWE-agent（`princeton-nlp/swe-agent`）、MetaGPT（`geekan/MetaGPT`）、agentscope（`modelscope/agentscope`）、OpenHands（`All-Hands-AI/OpenHands`）、hermes-agent（小写 `nousresearch/hermes-agent`）。不止这六个：按仓名搜还能找到别的改名对（`crewAIInc/crewAI`／`joaomdmoura/crewai`、`phidatahq/phidata`／`agno-agi/agno`、`cpacker/memgpt`／`letta-ai/letta`），用 `MATCH (r:Repo) WHERE toLower(r.slug) CONTAINS '<仓名>' RETURN r.slug` 找全（slug 的大小写照返回原样写）；**概念清单要用 `kglab_query`**（`MATCH (r:Repo {slug:'<slug>'})-[:ABOUT]->(c:Concept) RETURN c.name AS name`），`kglab_repo` 不列概念。
- **仓表图谱数对超过 6MB 的图谱留空**（不解析）：目前 4 个——WeKnora、jiuwenswarm、NeMo-Agent-Toolkit、agentgateway；要数字看 `KGLAB.tsv` 或该仓的仓一页。
- work4ai：按镜像目录 `README.md` 的命令同步；work4ai 是公开镜像，commit／push 须用户点名。
