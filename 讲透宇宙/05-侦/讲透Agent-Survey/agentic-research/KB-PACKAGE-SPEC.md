# 知识打包规格 KB-PACKAGE-SPEC v1（2026-12-06；agent 线首用，模型线复用同一配方）

> 用户令：12-04「agent 研究已经做完，迁移最新知识（先把 agent 研究这块全部做成智能体易用的内容）」；12-06「模型研究、真实项目、转智能体易用、提高个人能力；最后综合生成模型研究及应用的 agent」。档位（12-04 裁决）＝**精简：索引＋digest＋路由 skill**。
> 原则：**原件不动**（已验收的书／卡／审计／主文档／账本只读）；一切导航信息机算（章节→行区间）；digest 的每条结论可回源（行锚）；agent 三步定位——索引 → digest → 源件行区间（镜像 book-library 四步配方）。

## 1. 布局

```
<语料根>/_kb/
  units.tsv        单元清单（手维护）：id · type · path · title
  SECTIONS.tsv     机算：每个标题（H1–H3）的行区间与字节
  INDEX.tsv        机算：单元统计 ＋ digest 指针 ＋ topics 触发词
  digest/<id>.md   每单元一份根本价值摘要（工人写，主会话抽验）
  _progress/       工人进度行（收官清）
<语料根>/KB-PACKAGE-SPEC.md   本规格
~/.claude/skills/<name>/SKILL.md   路由 skill（只放导航，不放内容）
aiplus/tools/kb_tool.py            通用工具（sections / index / check）
```

## 2. units.tsv（制表符分隔，无表头注释行）

`id <TAB> type <TAB> path <TAB> title`；`path` 相对语料根；`type ∈ book|card|audit|paper|doc|ledger|record`。agent 线 41 个单元＝book 15／card 14／audit 5／paper 2／doc 2／ledger 2／record 1。

## 3. 机算件（`kb_tool.py`，系统 python3.8 与 miniforge 3.12 都能跑）

- `sections --root R --units units.tsv --out SECTIONS.tsv` → `id, level, heading, line_start, line_end, bytes`；行区间＝本标题行到下一个同级或更高级标题的前一行；行数口径＝按 `\n` 切分后的物理行（末行无换行也算一行）。
- `index --root R --units units.tsv --out INDEX.tsv` → `id, type, title, path, lines, bytes, h2, digest, digest_bytes, anchors, level, topics, related`（前七列是单元与源件统计；后六列是 digest 派生列——`digest`／`digest_bytes`／`anchors` 取自 digest 文件本身，`level`／`topics`／`related` 取自其 front-matter；缺 digest 则六列全空）。
- `check --root R --units units.tsv` → 末行 `CHECK result=PASS|FAIL FAIL=n WARN=n`。FAIL＝单元缺 digest／源件文件不存在／front-matter 缺键（unit/title/type/source/topics；未闭合的 front-matter 按全键缺失算）或 unit、source 与 units.tsv 不符／行锚越界（`L<n>` 的 n、`L<a>-<b>` 的 b 超过源件行数，或 a>b，或起点 <1）／含「待补」「TODO」「FIXME」。WARN＝digest <800 B 或 >6000 B／topics 少于 5 个（v1.1 起与 §4 写作规矩对齐）／`related` 指向不存在的单元／源件没有 H2／非 ASCII 连字符写法的行锚（`L5–18`、`L12～34` 等，机器核不了，每份按原串只报一次；v1.1 起）。
- 单测 `aiplus/tools/kb_tool_test.py`（unittest，标准库）：至少覆盖行区间边界、末行无换行、越界锚、缺键、禁词、空 digest 目录。

## 4. digest 模板（`digest/<id>.md`，目标 1.5–4KB，上限 6KB）

```
---
unit: <id>
title: <标题>
type: <type>
source: <相对语料根的 path>
level: 入门|进阶|前沿|工程
topics: [关键词, 关键词, 关键词]
related: [<别的单元 id>, ...]
---
# <一句话定位>
<这是什么 + 对 agent 设计／审计／学习有什么用，1–2 句>

## 根本价值
<2–4 句：解决什么问题、与同类单元相比的独特之处>

## 关键结论
- <结论>（L120-134）
<6–10 条，每条带源件行锚>

## 去哪查
- L1-40 <节名>：<一句话>
<按章节地图列全：文首约定／各章或各节／启示或速查表／验收记录>

## 何时来查
- 问「…」→ 先读本 digest，再读 L…–…
<2–4 条>

## 局限与勘误
- <源件文末「验收记录／主会话补注／勘误与版本差／未覆盖项」的要点；没有就写「源件未见验收 caveat」>
```

### 写作规矩（硬条款）

1. **只读源件**：不联网、不运行仓内任何脚本、不改源件、不写 digest 与 `_progress/` 以外的文件。
2. **行号以工具为准**：`grep -n` 或 Read 工具的行号；不凭印象、不估算。行锚只指**本单元源件**的行。
3. **结论可回源**：每条结论必须能在所引行区间找到支撑（主会话会整行回源抽验）；数字、引语照原文；源件没有的不写；拿不准写「源件未说明」，不编。**多分句的结论每个分句各挂各的锚**（12-06 全量复核实证：机器闸只查锚越界，查不出「事实在源件里、但所引行里没有」——5 份 digest 抓到 6 处，都是多分句共用一组锚造成的）。
4. **每写完一份立即落盘**（Write 到 `_kb/digest/<id>.md`）再写下一份；每份落盘后在 `_progress/<组名>.txt` 追加一行 `时间｜id｜字节｜行锚数`。
5. 禁「待补」「TODO」「FIXME」字样。`topics` ≥5 个（中文为主，含英文术语），`related` 只写 units.tsv 里存在的 id。
6. 源件最大 248KB：先 `grep -n '^#'` 取章节地图，再按行区间 Read（offset／limit），别想一次读完；需要脚本用 `~/miniforge3/bin/python`（系统 python3 是 3.8）。
7. 超过 30 分钟没写完第一份 → SendMessage 向主会话报进度；被限流打断 → 续写前先看盘上已有哪些 digest，不重写。
8. `level` 口径：书按内容判（入门／进阶／前沿），卡与审计写「工程」，论文写「前沿」，主文档／账本／实践记录写「工程」。

## 5. 工人分组（8 组，2 槽滚动；字节数为 12-06 盘上实测）

| 组 | 单元 | 字节 |
|---|---|---|
| KB-A | book：for-dummies／building-ai-systems-python／mastering-langchain-langgraph／data-engineering-genai-aws／agentic-ai-retail | 480K |
| KB-B | book：codex-cli-agentic-engineering／building-agentic-ai-systems／theories-practices／coding-claude-code／roadmap-agentic-ai-engineer-2026 | 490K |
| KB-C | book：agentic-mesh／enterprise-data-catalog／data-architectures／ai-security-engineering／new-sdlc-vibe-coding；paper：mapping-networks；audit：cross-compare | 321K |
| KB-D | card：p5a／p5b／p5／p6 | 267K |
| KB-E | card：p10a／p10b／p8／p9 | 311K |
| KB-F | card：p1／p2／p3／p4a／p4b／p7 | 324K |
| KB-G | audit：codex／deepseek-harness／pi-mono／qda；paper：qda | 312K |
| KB-H | doc：agent-methodology／agent-design；ledger：feedback／feedback-promote；record：practice-record | 256K |

## 6. 验收

- **机器**：`kb_tool.py check` → `PASS FAIL=0`；`sections`／`index` 重跑 md5 不变（幂等）。
- **主会话抽验**：每份 digest 抽 2–3 条行锚，把源件整行打印对读；任一组出现事实错 → 该组升格全量复核。工人自报计数不作数，以盘上现算为准。
- **盲测**：skill 定稿后派一个只带 skill 的工人答 8–10 个问题（覆盖书／卡／审计／论文／账本／学习路径），核对答案能否按「索引 → digest → 源件」定位并答对；盲测记录进台账。

## 7. 不进 digest 的件（路由 skill 里只留指针）

`audits/DISPATCH-AUDIT-TEMPLATE.md`（已在 skill `agent-project-audit/references/dispatch-template.md`）、各 `PROMPT-*.md` 任务书、`tools/*.py` 与 `*-TEST.md`、`drafts/_archive/`、`text/`（书全文抽取件）、`books/_archive/`、`projects/_archive/`、`papers/*.pdf`。
