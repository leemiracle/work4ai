# 讲透Agent-Survey · agent 知识与仓库总汇（人类手册＋智能体导航＋方法论知识包）

> 建组 2026-12-09。本单元是 `/usr-data/data2/aiplus/agent-survey/`（agent 知识与仓库系统性汇总，2026-12-09 建线）的**知识镜像**，并首次把两份此前不在 work4ai 的核心知识包镜像进来：`aiplus/agentic-books/`（agentic 方法论知识包：15 本书详解／14 张项目卡／4 份源码级审计／AGENT-METHODOLOGY v1.6／回流账本／`_kb` 导航）与 `repos/agent-repos/SYNTHESIS/`（2549 仓生态综合报告）。数据截止 2026-12-09。
> **一句话**：本机从 2026-08 到 2026-12 调研过的 agent 知识与仓库散在五代资产、五个入口里；本单元把它们收拢成一张图——**已经知道什么**（十四条总律、D1–D14 逐项选择表、46 条反模式）、**仓库研究到哪一步**（统一机读仓表，四档深度）、**想学该怎么走**（四段路径＋练习）、**还缺什么**（盲区清单）。

## 怎么用（两种读者，两条路）

| 读者 | 入口 | 走法 |
|---|---|---|
| **人（提升个人能力）** | [survey/Agent知识总汇手册.md](survey/Agent知识总汇手册.md) | §0 十分钟上手（你想做什么 → 去哪查）→ §2–5 已知结论（十四条总律／D1–D14 速查／六条分化谱系／反模式精选）→ §6 仓库版图（十二层×四档深度）→ §7 四段学习路径＋练习 → §8 本机坑精选 → §10 盲区 |
| **智能体** | 路由 skill `agent-atlas`（本地 skill，不入公开仓）；没有 skill 时按下表三步 | ① 查仓：`grep -i <slug 或关键词> survey/REPOS.tsv`，看 `depth`（A 深研／B 图谱／C 知识层／D 仅克隆）与 `deep_units`／`w4ai_unit`／`local_path` 列 ② 查知识：`grep -i <主题词> survey/UNITS.tsv`，按 `path` 读 ③ 方法论证据：`grep -i <关键词> agentic-research/_kb/INDEX.tsv` → 读 `agentic-research/_kb/digest/<id>.md` → 按「去哪查」的行区间读 `agentic-research/` 下的源件 |

## 状态表

| 产物 | 状态 | 规模（2026-12-09 盘上实测） |
|---|---|---|
| 人类手册 | ✅ | `survey/Agent知识总汇手册.md`：11 节，上手表、五代全景、总律、D1–D14 速查、谱系与场景、反模式 24 条、十二层版图、学习路径、坑 18 条、自进化回路、盲区 |
| 机读仓表 | ✅ | `survey/REPOS.tsv`：2,029 行 × 25 列（核心 1,203 ＋ 相邻 826；深研 A 52／图谱 B 207／知识层 C 1,293／仅克隆 D 477） |
| 分层仓表 | ✅ | `survey/LAYERS.md`：十二层＋harness 七层＋按主题的核心仓表 |
| 知识单元表 | ✅ | `survey/UNITS.tsv`：201 个单元（讲透系列／实战案例／审计／书卡／主题分册／仓一页／索引／skill／自建项目） |
| work4ai 全量单元索引 | ✅ | `survey/W4AI-UNITS.tsv`：12,844 个知识单元（DeepWiki 页数／图谱配套／repo-docs），机算副产物 |
| 方法论知识包 | ✅ | `agentic-research/`：182 文件；`_kb` 41 个单元 digest，`kb_tool.py check` PASS FAIL=0（2026-12-09 补齐 KB-H 两份后 41/41） |
| 生态综合 | ✅ | `ecosystem/`：agent-repos 2549 仓综合报告（18 主题版图、收录规律、盲区）＋打分表 `DATA/repos-scored.tsv` |
| 主题分册 | ✅ | `survey/topics/`：15 篇（T01–T15），每篇五节（已知结论带锚／关键仓现算／按需求去哪读／未决／口径），合计约 15 万字节；机检 `build_landscape.py --check-topics` |
| 仓一页 | ✅ | `survey/repo-pages/`：47 篇（`<owner>__<repo>.md`，每页六节：为什么值得看／关键机制／已知问题与边界／去哪读／口径），286,713 字节、1,086 锚；三个独立审查员逐锚抽 657 条；源件间 8 处口径冲突已于 2026-12-10 回源码裁决（全部定论，见 `survey/repo-pages/README.md`「哪些页材料薄」）；机检 `build_landscape.py --check-repo-pages` |
| 仅图谱仓一览（B 块最省档） | ✅ | `survey/repo-pages/graph-only.md`：核心 B 档里没有 onboarding／explain 的 46 个仓，筛掉 8 个非 agent 仓后入表 38 个（是什么、图谱规模、去哪读）；点名 14 个值得升档写整页的与 4 个 A 块清单漏掉的；范围噪声的来源记在文内 |
| 选型证据索引（C 块最省档） | ✅ | `survey/SELECT-EVIDENCE.md`：11 个对象（四 harness／三框架／ZJU 四仓）的 D1–D14 逐维源件行号＋20 个只有仓一页的框架／agent 的「关键机制」条目维度归类（168 条次，条目标题经脚本断言存在）；只索引不新下结论 |
| kglab 对照表 | ✅ | `survey/KGLAB.tsv`：核心 A/B 档 157 仓 × kglab 知识图谱（命中 129／未命中 28，带图谱数、概念数、代表概念）；未命中的全是只有审计卡／模式卡覆盖的研究仓 |
| 路由 skill | ✅ | `~/.claude/skills/agent-atlas/SKILL.md`（本地 skill，不入公开仓）；盲测题库与记录在 `survey/tools/BLINDTEST.md` |

## 目录

```
讲透Agent-Survey/
  README.md                    本文件（组索引）
  survey/                      aiplus/agent-survey/ 的镜像（同相对布局）
    README.md                  线入口（速览、导航、口径、维护）
    Agent知识总汇手册.md         人类易读版
    REPOS.tsv · LAYERS.md · UNITS.tsv · STATS.md · W4AI-UNITS.tsv
    topics/                    15 个主题分册 T01–T15 ＋ README.md（索引）＋ _INDEX.tsv（机算）
    repo-pages/                47 篇仓一页 ＋ README.md（按主题选页）＋ graph-only.md（38 个仅图谱仓一览）＋ _INDEX.tsv（机算）
    SELECT-EVIDENCE.md         选型证据索引（D1–D14 逐维行号＋20 个仓的条目维度归类）
    KGLAB.tsv                  仓表 × kglab 知识图谱对照（核心 A/B 档 157 仓）
    PROGRESS.md                台账（时间线、验收记录、下一步）
    tools/                     build_landscape.py（机算件生成器）· 任务书 · 盲测题库（答案钥匙与工人进度件不入公开版）
    seed/                      手维护种子（知识单元、卡片覆盖、扫描根）
  agentic-research/            aiplus/agentic-books/ 核心件镜像
    AGENT-METHODOLOGY.md       方法论主文档 v1.6（§1 世界观 14 条／§2 D1–D14／§3 场景矩阵／§4 反模式 46 条／§5 自进化回路）
    FEEDBACK.md · FEEDBACK-PROMOTE.md   回流账本与巡检报告
    books/ projects/ audits/ papers/    15 书卡 · 14 项目卡 · 4 审计＋横向对比 · 2 论文精读
    _kb/                       智能体导航：INDEX.tsv · SECTIONS.tsv · digest/<id>.md
  ecosystem/                   agent-repos 生态综合（REPORT／REPRESENTATIVE／BLINDSPOTS＋DATA）
```

## 同步（幂等；源目录更新后重跑，镜像即公开版）

```bash
U=/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Agent-Survey
rsync -a --delete --prune-empty-dirs --exclude='__pycache__/' --exclude='tools/_tmp*' \
  --exclude='tools/_blindtest-key.md' --exclude='tools/_progress-*' \
  /usr-data/data2/aiplus/agent-survey/ "$U/survey/"
rsync -a --delete --prune-empty-dirs \
  --exclude='/.claude/' --exclude='/drafts/' --exclude='/text/' --exclude='/_archive/' --exclude='/PROGRESS.md' \
  --exclude='/manifest.json' --exclude='/extract.py' --exclude='/extract.log' --exclude='/TASK.md' \
  --exclude='/*.anchors.txt' --exclude='/_kb/_progress/' --exclude='/_kb/_blindtest-key.md' --exclude='*.pdf' --exclude='*.pyc' --exclude='__pycache__/' \
  --include='*/' --include='*.md' --include='*.tsv' --include='*.py' --exclude='*' \
  /usr-data/data2/aiplus/agentic-books/ "$U/agentic-research/"
rsync -a --delete --prune-empty-dirs --exclude='repos-parsed.tsv' --exclude='*.log' --exclude='/PROGRESS.md' \
  --include='*/' --include='*.md' --include='*.tsv' --include='*.py' --exclude='*' \
  /usr-data/data2/repos/agent-repos/SYNTHESIS/ "$U/ecosystem/"
# rsync --delete 不删接收端被 exclude 的旧件：手工清；再把文档里的用户名路径换成 ~
rm -f "$U/survey/tools/_blindtest-key.md" "$U"/survey/tools/_progress-* \
      "$U/agentic-research/_kb/_blindtest-key.md" "$U/ecosystem/PROGRESS.md"
grep -rlF '/home/lwz' "$U" --include='*.md' | xargs -r sed -i 's#/home/lwz#~#g'
sed -i '2s#/home/lwz#~#' "$U/survey/seed/units-seed.tsv"
```

同步后在镜像内复跑验收：`~/miniforge3/bin/python /usr-data/data2/aiplus/tools/kb_tool.py check --root "$U/agentic-research" --units "$U/agentic-research/_kb/units.tsv"`，末行应为 `CHECK result=PASS FAIL=0`；仓表自检：`python3 "$U/survey/tools/build_landscape.py" --selftest`（35 PASS）；分册机检 `--check-topics` 末行应为 `TOPICS CHECK result=PASS`；仓一页机检 `--check-repo-pages` 末行应为 `REPO-PAGES CHECK result=PASS`；概念级追问走 kglab MCP（`kglab_repo`／`kglab_search`），覆盖范围先查 `survey/KGLAB.tsv`。

## 不入镜像与脱敏

- 不入：`agentic-books/text/`（书全文抽取件，版权原文）、`drafts/`（中间层与归档）、`_archive/`、`PROGRESS.md`（25 万字节内部台账）、PDF、`agent-survey/tools/_tmp/`；本地 skill 目录（只列名字）；**公开版另不含 6 件内部件**——盲测答案钥匙两份（`agent-survey/tools/_blindtest-key.md`、`agentic-books/_kb/_blindtest-key.md`）与工人进度件四份（`agent-survey/tools/_progress-*.txt`）。
- **公开版口径（2026-12-10 定）**：①密钥与内网地址扫描 0 命中（唯一一处「10.1.1」是书卡里的节号）；②文档里的用户名路径 `/home/lwz` 已换成 `~`（`survey/tools/build_landscape.py` 里两处是代码常量，未改——改了镜像内自检会失效）；③数据盘绝对路径（`/usr-data/data2/…`、`/data/usershare/ai/work4ai/…`）按公开仓先例保留原样：锚要能回源核对，镜像内自检也依赖真实路径；前缀对照见 `survey/UNITS.tsv` 的 `path` 列（`aiplus:`／`w4ai:`／`repos:`／`skills:`）。

## 关联

- 教程与实战（G1 讲透系）：[01-学/讲透Agent](../../01-学/讲透Agent/README.md)、[01-学/讲透ClaudeCode-REA](../../01-学/讲透ClaudeCode-REA/README.md)
- 179 仓 DeepWiki 知识层：[讲透Agent](../讲透Agent/)；harness 生态：[讲透Harness](../讲透Harness/)；能力卡索引：[讲透Understand队列](../讲透Understand队列/CAPABILITY-INDEX.md)
- 各专题组：[讲透AAIF](../讲透AAIF/README.md) · [讲透browser-use](../讲透browser-use/README.md) · [讲透HKUDS](../讲透HKUDS/) · [讲透agent-projects](../../01-学/讲透Agent/讲透agent-projects/README.md) · [讲透ai-trending](../讲透ai-trending/README.md)
- 同配方先例：[讲透Awesome-Universe](../讲透Awesome-Universe/README.md)（开源弹药库）· [讲透Voice-Survey](../讲透Voice-Survey/README.md)（语音知识总汇）
- 顶层的被审计/精读仓：`讲透DeepSeek-Harness`（02-透）· `讲透minimind-panorama` · `讲透Liquid4All` · `讲透mapping-networks`

## 已知口径（引用前先看）

- 深度档由机器判定（A＝被审计卡／模式卡／论文精读覆盖或有能力卡；B＝有图谱；C＝有 DeepWiki 知识层或 repo-docs；D＝其余）；D 档里可能混有被别的线读过但没留产物的仓。
- star 多源（2026-11-13 实查与 2026-10-30～11-09 快照并存），`REPOS.tsv` 的 `stars_src` 列记来源；主题分类是关键词规则，约 ±10% 噪声。
- 讲透系与三镜全景是 2026-08 快照，SYNTHESIS 是 2026-11-09 快照——引用前看日期。
- 两个「讲透Agent」：`01-学/讲透Agent/` 是教程与实战，`05-侦/讲透Agent/` 是 179 个仓的知识层。
