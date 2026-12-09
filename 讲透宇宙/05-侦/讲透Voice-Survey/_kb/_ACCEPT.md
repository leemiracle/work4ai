# `_kb` 验收记录（2026-12-09；主会话 pts/4 验收，工人 VA-A / VA-B 生成）

> 对象：本组 `_kb/`（KB-PACKAGE-SPEC v1）——13 个单元 digest + `SECTIONS.tsv` / `INDEX.tsv`。原则：**生成者不自评**——digest 由工人写，验收由主会话做；机器闸（`kb_tool.py check`）与人工闸（逐锚回源、整行读）都过才算收。
> 时间口径：机器闸最后一次跑在 19:41（路径替换之后）。两份台账是活文档，提交后主会话还会在文末追加「收口结果」，届时行号会漂、`INDEX.tsv` 会重算；digest 里的「记账时」「行锚以现查为准」即指此事。

## 1. 机器闸

- `CHECK result=PASS FAIL=0 WARN=0`
- digest 13 / 13 份，合计 75,526 B，全部在 800–6000 B 内；行锚全部界内，无 `L0` 类假锚；「去哪查」行段起点全部落在源件标题行。
- `support` 筛（分句级词面支撑，只出报告）：flagged 共 8 处，逐条人工判定见 §3b，全部有支撑。

| id | 类型 | 字节 | 源件行数 | 行锚数 | 已核分句 | flagged |
|---|---|---:|---:|---:|---:|---:|
| `survey-readme` | doc | 5967 | 413 | 96 | 28 | 0 |
| `survey-playbooks` | doc | 5945 | 156 | 84 | 24 | 1 |
| `survey-learning-path` | doc | 5959 | 172 | 86 | 27 | 2 |
| `detail-readme` | doc | 5971 | 110 | 67 | 25 | 1 |
| `detail-knowledge` | doc | 5950 | 229 | 79 | 23 | 0 |
| `detail-selection` | doc | 5914 | 131 | 80 | 27 | 0 |
| `detail-repos` | doc | 5745 | 369 | 70 | 14 | 0 |
| `detail-engine` | doc | 5940 | 140 | 85 | 25 | 0 |
| `detail-pitfalls` | doc | 5887 | 59 | 88 | 27 | 3 |
| `detail-open` | doc | 4762 | 54 | 58 | 19 | 0 |
| `survey-ledger` | ledger | 5931 | 199 | 81 | 22 | 0 |
| `detail-ledger` | ledger | 5985 | 131 | 80 | 27 | 1 |
| `detail-concepts` | doc | 5570 | 227 | 53 | 22 | 0 |

## 2. 人工闸（逐锚回源，整行读、不截断）

| 批次 | 范围 | 结果 |
|---|---|---|
| 12-09 12:2x–12:4x | 11 份 doc 类 digest（VA-B 4 份 + VA-A 7 份） | 全部有支撑；发现源件自身一处写法不一（`README.md` 的 W3 审查轮数：L27 写 review1–review8，L249 写「七轮审查定稿」），已记入 `survey-readme` 的「局限与勘误」 |
| 12-09 19:1x–19:3x | `detail-ledger`（新写）、`survey-ledger`（按 199 行版刷新） | 全部有支撑；发现 1 处写法问题（见 §3 第 1 行），退回工人改写后复核 |
| 12-09 19:3x | 源件订正后失效的 3 句（`detail-readme` 2 句、`detail-open` 1 句） | 工人改写后，主会话对读现行源件行（`detail/README.md` L5 / L83 / L108、`detail/06-open.md` L54）通过 |
| 12-09 19:4x | `support` 筛 flagged 8 处 | 逐条读源件整行，全部有支撑（见 §3b） |

## 3. 验收中发现并已处置的问题

| # | 问题 | 处置 |
|---|---|---|
| 1 | `survey-ledger` 用等号连写「核心 188 = DeepWiki 148 仓 / … / 明确判级 58 / 仅克隆 1」，读起来像穷举（各项互相重叠，不可加总） | 退回工人，改为「核心 188（现算）：有 DeepWiki 的 148 仓…，明确判级 58，仅克隆 1」 |
| 2 | `detail-readme`「文首称本包多出 37 行、对账表写 35 行，两处口径不一」——源件 L5 已订正，该句失效 | 工人改写为「两处现已一致（公开版 35 行；私有版 37 行）」 |
| 3 | `detail-readme`「拼接脚本放在会被清理的临时目录」——脚本已拷到活语料根 `_work/oneoff-scripts/` | 工人改写 |
| 4 | `detail-open`「未登记进 work4ai 索引 / kglab」——已登记五处索引、kglab 图侧已入库 | 工人改写，余向量侧待批 |
| 5 | `detail-ledger` 首稿被分类器限流与禁跑窗两次拦下、未落盘 | 窗后由同一工人续写，行号全部现查（源件已从 129 行变 131 行） |

## 3b. `support` 筛 flagged 的逐条判定（均为「分句无数字 / ASCII 词元 / 引号串」的假阳性）

| digest | 锚 | digest 说法 | 源件整行要点 | 判定 |
|---|---|---|---|---|
| `survey-playbooks` | L31 | 判据是答案里每个数字都能回指到「文件 + 节 / 行」 | `PLAYBOOKS.md` L31：「判据：答案里每个数字都能回指到「文件 + 节 / 行」…」 | 有支撑 |
| `survey-learning-path` | L12 | 「停嘴到出字」的延迟由哪几段组成、等待窗和静音窗是否相加 | `LEARNING-PATH.md` L12：第 4 题原文 | 有支撑 |
| `survey-learning-path` | L102 | 阶段 7 练习给一个未进清单的包做一次完整判旗 | `LEARNING-PATH.md` L102：给 `sherpa-onnx-whisper-turbo`（未进 L0 清单与 L0.5 转写）做一次完整判旗 | 有支撑 |
| `detail-readme` | L51-58 | 按需求入口 8 条 | `detail/README.md` L51–58 恰为 8 条 | 有支撑 |
| `detail-pitfalls` | L7 | 通则：「A + B 相加」类延迟算式，先查时间锚是否回溯 | `detail/05-pitfalls.md` L7 末句原文 | 有支撑 |
| `detail-pitfalls` | L12 | 生成式增强会「好听但改字」 | `detail/05-pitfalls.md` L12 原文 | 有支撑 |
| `detail-pitfalls` | L58 | 写作类任务带「每写完一篇 / 节立即写盘」条款 | `detail/05-pitfalls.md` L58 原文 | 有支撑 |
| `detail-ledger` | L57 | 修掉的坑 4 条 | `detail/PROGRESS.md` L57 列 ①–④ 四条 | 有支撑 |

## 4. 盲测（skill 层，由另一会话执行，记录在 `_selftest/TEST-LOG.md`）

三轮 13 题 13 / 13；工具调用 25 → 15 → 18；两轮带 skill 的测试共挑出 14 处文档缺陷，逐条回源核实后全部修订。**`voice-stack` skill 定稿；再改须再测。** 对 `_kb` 本身没有单独做过盲测——它的用法（`INDEX.tsv` → digest → 源件行区间）已写进组 `README.md` §9 与 skill。

## 5. 已知局限

- 两份台账 digest 是快照：提交记录、kglab 向量侧的后续进展不在其内；行锚以现查为准。
- 路径替换（共享盘根的绝对路径前缀改写成 `~/`，按公开仓既有口径）在 digest 写完之后做，不改行数，行锚不受影响；digest 与源件里的路径文本同步替换。
- digest 只覆盖 13 个源件；`detail/demos/`、`_selftest/`、`REPOS.tsv` 本体不在 `_kb` 内（读法见各自 README 或 `PLAYBOOKS.md`）。
- 数字全部转述自各线终局件，`_kb` 这一层没有重跑任何基准。

## 附录 A · 工人进度行（规格「收官清」：`_kb/_progress/` 原件已删，内容抄录于此）

字段：时间｜单元 id｜字节｜含锚行数（`survey-ledger` 那行是改单句前的 5910，现值见 §1 表）。
**VA-A.txt**

```
2026-12-09 11:35:38｜detail-open｜4673｜25
2026-12-09 11:41:40｜detail-pitfalls｜5887｜28
2026-12-09 12:30:21｜detail-engine｜5940｜35
2026-12-09 12:38:09｜survey-playbooks｜5945｜30
2026-12-09 12:38:56｜detail-selection｜5914｜32
2026-12-09 12:40:50｜survey-learning-path｜5959｜35
2026-12-09 12:42:26｜detail-readme｜5848｜33
2026-12-09 12:44:40｜survey-ledger｜5996｜31
2026-12-09 19:22:16｜detail-ledger｜5985｜含锚行数 33
2026-12-09 19:29:42｜survey-ledger｜5910｜含锚行数 35（按 199 行版源件刷新）
2026-12-09 19:29:42｜detail-readme｜5971｜含锚行数 33（订正局限两句）
2026-12-09 19:29:42｜detail-open｜4762｜含锚行数 25（订正局限一句）
```

**VA-B.txt**

```
2026-12-09 12:21:42｜survey-readme｜5967｜96
2026-12-09 12:29:31｜detail-knowledge｜5934｜79
2026-12-09 12:34:31｜detail-repos｜5751｜70
2026-12-09 12:36:39｜detail-concepts｜5568｜54
2026-12-09 12:41:40｜detail-knowledge｜5950｜79｜rev：support 筛 0 flagged
2026-12-09 12:41:40｜detail-repos｜5745｜70｜rev：support 筛 0 flagged
2026-12-09 12:41:40｜detail-concepts｜5570｜53｜rev：support 筛 0 flagged
```

## 附录 B · 复跑命令

见组 `README.md` §9「同步」代码块（`sections` → `index` → `check`，末行须 `PASS`）。本件不是单元，不进 `units.tsv`，不影响 `check`。
