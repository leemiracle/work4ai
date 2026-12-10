# TASKBOOK · `--check-topics`（主题分册机检；2026-12-09 精简档）

> 派发：主会话规划，fixer（glm-5.3）实现。只动 `/usr-data/data2/aiplus/agent-survey/tools/build_landscape.py`；运行后只多写一个机算件 `topics/_INDEX.tsv`。

## 0. 一句话

给 `build_landscape.py` 加一个子命令 `--check-topics`：对 `topics/T*.md`（15 篇主题分册）做结构、篇幅、仓表、锚的机器检查，末行给 `TOPICS CHECK result=PASS|FAIL FAIL=n WARN=m files=k`，并写出机算索引 `topics/_INDEX.tsv` 供 `topics/README.md` 引用。

## 1. 硬约束

- 纯标准库、python3.8 可跑；不联网；**只读** `topics/T*.md`、`REPOS.tsv`、`UNITS.tsv` 与被引用的源件（只数行数、不改）；只写 `topics/_INDEX.tsv`。生成五件的默认行为与 `--selftest` 不变。
- 不对 `topics/_*.md` 做 `T*` 检查（`_INDEX.tsv` 等下划线开头的不是分册）。
- 幂等：连跑两遍 `topics/_INDEX.tsv` 字节相同。
- 分册还在陆续落盘：缺篇不算 FAIL，在末行前打印一行 `MISSING: T…`（15 个编号以 `tools/TASKBOOK-topics.md` §3 的文件名清单为准，写死在配置区）。

## 2. 检查项

对每篇：

| 类 | 规则 | 级别 |
|---|---|---|
| 结构 | 五个二级标题按序出现且各一次：`## 1 · 我们已经知道什么`、`## 2 · 关键仓`、`## 3 · 按需求去哪读`、`## 4 · 未决与盲区`、`## 5 · 口径`（`## 2 · 关键仓（…）` 允许括注） | FAIL |
| 篇幅 | `len(bytes)` 在 6,000–12,500 之外 | WARN |
| 禁词 | 含「待补」「TODO」「FIXME」 | FAIL |
| 错字 | 含「桔」 | FAIL（打印次数） |
| 仓表 | 第 2 节里的表行（5 列）：T01–T14 每行第 1 列 slug 必须在 `REPOS.tsv` 第 1 列（精确匹配，找不到再试大小写不敏感并提示）；第 2 列 ★ 与第 4 列 `stars` 一致（表里空／「—」视为 REPOS 也为空）；第 3 列深度与第 21 列 `depth` 一致。任一不符 FAIL 并打印「表里值 → REPOS 值」 | FAIL |
| 仓表行数 | 不在 8–20 | WARN |
| T15 特例 | 第 2 节表第 1 列应对得上 `UNITS.tsv` 里 `kind=selfbuilt` 的行（id 或标题含该串）；对不上 WARN | WARN |
| 路径行锚 | 见 §3：路径解析不到 → WARN「路径未解析」；行号超过文件行数 → FAIL | FAIL／WARN |
| digest 锚 | `_kb/digest/<id>.md` 的行号超过该 digest 行数 → FAIL | FAIL |
| 节名锚 | `§<节名>`：在该文件里找不到含该串的标题行 → WARN | WARN |
| 手册当锚 | 锚路径是 `Agent知识总汇手册.md` 且后面跟着行号 → WARN（任务书规定手册只能定位不能当锚） | WARN |

## 3. 路径行锚的解析顺序

正则示例（自行写稳）：反引号或裸写的路径 ＋ 可选 `§节名` ＋ `L<n>` 或 `L<a>-<b>`／`L<a>–<b>`／`L<a>～<b>`。路径按下列顺序解析，命中即止：

1. 绝对路径。
2. 相对 `/usr-data/data2/aiplus/agentic-books/`（`AGENT-METHODOLOGY.md`、`FEEDBACK*.md`、`_kb/…`、`projects/…`、`audits/…`、`books/…`、`papers/…`）。
3. 相对 `/usr-data/data2/aiplus/agent-survey/`（`REPOS.tsv`、`LAYERS.md`、`STATS.md`、`UNITS.tsv`、`W4AI-UNITS.tsv`、`Agent知识总汇手册.md`、`topics/…`）。
4. 相对 `/usr-data/data2/repos/agent-repos/`（`SYNTHESIS/…`）。
5. 相对 `/data/usershare/ai/work4ai/`（`讲透宇宙/…`、`讲透*/README.md`、`透视GitHub-*.md`）。
6. 相对 `/usr-data/data2/repos/`（`deepseek-ai/distilled/METHODOLOGY.md`）。
7. 相对 `/usr-data/data2/aiplus/`（`agent/README.md`、`agent/PROGRESS.md`、`harness/PROGRESS.md`、`impersonator/README.md`）。
8. **短文件名兜底**（如 `CAPABILITY-INDEX.md`、`REPRESENTATIVE.md`、`METHODOLOGY.md`、`README.md`）：在任务书白名单的文件集合里按 basename 找，唯一命中才算解析到，多个命中算「歧义」（WARN，列出候选），零命中算「未解析」（WARN）。白名单集合写在配置区（照 `tools/TASKBOOK-topics.md` §4 展开）。

同一行里同一路径的多个行号各自检查。`L<a>-<b>` 要求 1 ≤ a ≤ b ≤ 行数。

## 4. 输出

- 每篇一行：`T01  11283B  76 行  锚 55（路径行锚 N／digest 锚 M）  表 20 行  FAIL 0  WARN 1`。
- 明细行：每条 FAIL／WARN 一行，写明文件、类别、原文片段（截 80 字符）、期望值。
- 末行：`TOPICS CHECK result=PASS|FAIL FAIL=n WARN=m files=k missing=j`。
- 写 `topics/_INDEX.tsv`（制表符，带表头）：`id	file	title	lines	bytes	anchors	table_rows	fail	warn`；`title` 取一级标题里「·」之后的主题名（去掉「（agent 知识分册）」）。

## 5. 顺手清理

上一轮 Pyright 提示：`build_landscape.py` 约第 1321 行「`sources` is not a known attribute of None」（selftest 里取行可能为 None）——加判空。

## 6. 回执

改动点；对当前盘上已有的分册跑一次 `--check-topics` 的**原样输出**；`topics/_INDEX.tsv` 的行数；你认为规则里说不通的地方（没有写「无」）。
