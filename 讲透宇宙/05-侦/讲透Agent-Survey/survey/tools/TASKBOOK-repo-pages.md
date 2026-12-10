# TASKBOOK · 仓一页（repo-pages/，全量档 A 块 47 篇；2026-12-09）

> 派发：主会话（glm-5.4）规划，两个写作工人（glm-5.3）分 P／Q 执行；fixer 另行实现机检 `--check-repo-pages`。任务书原文即本文件。

## 0. 一句话

给 47 个「本机有深资产、但还没有导航页」的 agent 仓各写一页 **`repo-pages/<owner>__<repo>.md`**（slug 里的 `/` 换成 `__`）：让另一个 agent 不读上万字的 ONBOARDING／explain／CAPABILITY 就能判断「这个仓值不值得看、关键机制是什么、有什么坑、去哪读」。**只转述本机已有材料，不做新研究。**

## 1. 清单与分工

清单＝`/usr-data/data2/aiplus/agent-survey/seed/repo-pages-list.tsv`（47 行，竖线分隔：`slug | 批 | 深资产目录 | DeepWiki 目录 | 备注`）。批号 A1–A6，每批 8 篇（A6 是 7 篇）。**第 3 列「深资产目录」就是带 onboarding／explain／CAPABILITY 的讲透单元（相对 `/data/usershare/ai/work4ai/`），第 4 列是 DeepWiki 所在目录——主会话已替你 `ls` 过，直接去读，不必再逐个目录找。** **工人 P 写 A1、A3、A5；工人 Q 写 A2、A4、A6。** 按批内顺序写。

## 2. 每页从哪取材（按这个顺序，别做全盘搜索）

1. **仓表现取**：`grep -P '^<slug>\t' /usr-data/data2/aiplus/agent-survey/REPOS.tsv`（制表符分隔）。用到的列：第 4 列 ★、第 12 列 clone_kind、第 14 列 dw_pages、第 15 列 w4ai_unit（多个目录用 ` ; ` 分隔）、第 16 列 extras、第 18／19 列 kg_nodes／kg_edges、第 20 列 kg_path、第 21 列 depth。
2. **定位目录**：用清单第 3、4 列（深资产目录／DeepWiki 目录，相对 `/data/usershare/ai/work4ai/`）；写「（无：用 DeepWiki）」的仓只有 DeepWiki 知识层。只在清单与 `REPOS.tsv` 的 `w4ai_unit` 对不上时才自己 `ls` 核对。
3. **读源件**（只读这些，每页合计读 4–8 个文件）：
   - 深资产目录里的 `README.md`（状态表、勘误精选；没有就跳过）与 `onboarding/ONBOARDING*.md`（约 6000 字，全读）；
   - `explain/*.md` 12 篇里**按文件名挑 3–4 篇最像「核心机制」的**读（文件名就是机制名）；
   - `CAPABILITY.md`（能力卡，25 条）与 `CAPABILITY-SKILL-CANDIDATES.md`（有就读）；`/data/usershare/ai/work4ai/讲透宇宙/05-侦/讲透Understand队列/CAPABILITY-INDEX.md` 里该仓那一行；
   - DeepWiki 目录里的 `deepwiki/INDEX.md`（只看章节清单）与最多 3 个 DeepWiki 页（优先 `1-overview`／`*architecture*`）；
   - 图谱元信息：`<kg_path>/.understand-anything/meta.json`（很小；**不要打开 `knowledge-graph.json`**）。
   - 清单写「（无：用 DeepWiki）」的三个仓（langchain／smolagents／openwork）：读最多 5 个 DeepWiki 页；有 `kg_path` 的再读图谱元信息。
4. **不在白名单**：仓的源码目录（`local_path`／`kg_path` 下除 `meta.json` 外一律不读）、任何 `PROGRESS.md`、`_` 开头的文件、联网。

## 3. 每页的固定结构（六节，顺序与标题不许改）

```
# <owner>/<repo>（仓一页）

> ★ <★，空写 —> · 深度 <A|B|C> · 图谱 <kg_nodes> 节点／<kg_edges> 边（空写 —） · 知识层 <dw_pages> 页（空写 —） · 克隆 <clone_kind>
> **一句话定位**：<这个仓是什么、在本机 agent 版图里的位置>。
> 数据截止 2026-12-09。本页是导航与转述，引用前回源件核对；锚的写法见文末「口径」。

## 1 · 为什么值得看
- **<一条>**（<锚>）
<3–6 条：它解决了什么别人没解决好的问题、在本机被谁当先例引用>

## 2 · 关键机制
- **<机制名>**：<一两句怎么运转>（<锚>）
<4–8 条；机制名、枚举、数字一律照抄源件，不凭记忆改写>

## 3 · 已知问题与边界
- **<问题>**：<一两句>（<锚>）
<3–6 条：源件里的勘误、局限、未覆盖项、口径陷阱；没有就写「源件未列」并说明读的是哪些件>

## 4 · 去哪读
| 你要… | 读什么 |
|---|---|
<4–8 行：上手→ONBOARDING；某机制→explain 第 N 篇；可复用模式→CAPABILITY.md 第几类；章节全貌→deepwiki/INDEX.md；路径写全（相对 /data/usershare/ai/work4ai/）>

## 5 · 口径
- ★／深度／图谱数／页数来源：`REPOS.tsv`（第 4／21／18-19／14 列）。深度档：A 深研（审计卡／模式卡／能力卡）· B 图谱 · C 知识层 · D 仅克隆。
- 本页读过的源件清单（逐个列路径）。
- 锚的写法：`<路径> L起-止`（行号取自 Read 或 `grep -n`）。转述声明：未重跑任何基准。
```

## 4. 硬约束

1. **每条结论必须带锚**，锚＝源件真实行号（Read 工具或 `grep -n`），长行整行看（`sed -n 'Np'`，别 `cut -c`）。几个分句各挂各的锚；数字、引语、**枚举名**（N 步循环／N 元组／N 类／第 N 篇）照抄原文——上一批分册出的 P0 全是凭记忆写枚举名。
2. 只写你负责的 `repo-pages/<owner>__<repo>.md` 与你自己的进度文件 `tools/_progress-repo-pages-<P|Q>.txt`；不动别人的文件、不动根下机算件与种子。
3. **篇幅 3,000–6,500 字节**（`wc -c` 现数）；禁「待补」「TODO」「FIXME」；不写 `L0` 这类层号。
4. 第 3 行引言块的事实（★／深度／图谱数／页数／克隆类型）**必须与 `REPOS.tsv` 逐字一致**，空的写「—」。
5. **每写完一页立即 Write 落盘**，再往进度文件追加一行（`date '+%F %T'` 现取｜文件名｜字节｜锚数）。每页控制在 10–18 次工具调用。
6. 被限流打断后继续前先 `ls repo-pages/`：自己名单里已落盘且完好的不重写。超过 30 分钟没落第一页 → SendMessage 向 main 报一句。
7. 写完一批（8 页）在进度文件写一行「批 A? 完成」，然后直接写下一批，不必等主会话。
8. **路径写全到能解析**（机检按相对「深资产目录」解析）：`README.md`（单元根）可直接写；其余带子目录前缀——`onboarding/ONBOARDING.md`、`explain/05-xxx.md`、`CAPABILITY.md`；DeepWiki 页写 `deepwiki/1-overview.md`。裸写 `ONBOARDING.md` 解析不到。
9. **即使转述源码标记也不要写出「TODO」「FIXME」字样**：源件里的 `TODO(v2)` 这类标记，写成「待办标记（v2）」之类，不照抄那四个字母。
10. 第 3 节条数保持 3–6 条（多了并条或删次要的）；每条结论的锚要落在**本身有内容的行**上，别落在标题行或空行。
11. 收工前自己跑一遍 `python3 /usr-data/data2/aiplus/agent-survey/tools/build_landscape.py --check-repo-pages`，你名下的页面应 FAIL 0（WARN 里的「节名未命中」「源码路径未解析」可留，「路径未解析 ONBOARDING.md」「禁词」「第 3 节条数」三类要修）。

## 5. 回执（最后一条消息）

每页一行：文件｜字节｜锚数｜读过的源件数；每批 1 条你最有把握的结论＋锚（主会话抽验用）；哪些仓材料薄（只有 README／DeepWiki）；任务书里说不通的地方（没有写「无」）。
