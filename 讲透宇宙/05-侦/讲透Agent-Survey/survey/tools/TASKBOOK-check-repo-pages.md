# TASKBOOK · `--check-repo-pages`（仓一页机检；2026-12-09 全量档 A 块）

> 派发：主会话规划，fixer（glm-5.3）实现。只动 `tools/build_landscape.py`；运行后只多写 `repo-pages/_INDEX.tsv`。页面规格见 `tools/TASKBOOK-repo-pages.md` §3，清单 `seed/repo-pages-list.tsv`（竖线分隔：`slug | 批 | 深资产目录 | DeepWiki 目录 | 备注`）。

## 硬约束

纯标准库、python3.8；不联网；只读页面、`REPOS.tsv`、清单与被引用的源件（只数行数）；默认生成与 `--selftest`／`--check-topics` 行为不变；幂等；不检查 `repo-pages/_*`。

## 检查项（对清单里每个 slug → 文件 `repo-pages/<owner>__<repo>.md`）

| 类 | 规则 | 级别 |
|---|---|---|
| 缺页 | 文件不存在：打印 `MISSING: <slug>（批 A?）`，不计 FAIL；加 `--expect-all` 时计 FAIL | —／FAIL |
| 结构 | 五个二级标题按序各一次：`## 1 · 为什么值得看`、`## 2 · 关键机制`、`## 3 · 已知问题与边界`、`## 4 · 去哪读`、`## 5 · 口径` | FAIL |
| 标题 | 一级标题须为 `# <slug 原样大小写>（仓一页）` | FAIL |
| 引言块 | 第 3 行匹配 `> ★ <x> · 深度 <d> · 图谱 <n> 节点／<e> 边（空写 —） · 知识层 <p> 页（空写 —） · 克隆 <k>`，五个值与 `REPOS.tsv` 该 slug 行逐字比对（★＝第 4 列、深度＝第 21 列、节点／边＝第 18／19 列、页数＝第 14 列、克隆＝第 12 列；REPOS 里为空的写「—」） | FAIL |
| 篇幅 | 字节不在 3,000–6,800 | WARN |
| 禁词／层号 | 含「待补」「TODO」「FIXME」「桔」，或 `L0` 行锚 | FAIL |
| 条目数 | 第 1 节 3–6 条、第 2 节 4–8 条、第 3 节 3–6 条、第 4 节 4–8 行，条数＝以 `- **` 或 `| ` 开头的行；越界 | WARN |
| 路径行锚 | 复用 `--check-topics` 的解析器与八步解析：`/data/usershare/ai/work4ai/` 根优先；解析不到 WARN；行号超过文件行数 FAIL；`meta.json` 这类无行号路径只查存在性（不存在 WARN） | FAIL／WARN |
| 源件清单 | 第 5 节「本页读过的源件清单」里列的路径至少 3 个能解析到真文件 | WARN |

## 输出

- 每页一行：`<slug>  <字节>B  <行数> 行  锚 <n>  FAIL x  WARN y`；明细行同 `--check-topics` 格式。
- 末行：`REPO-PAGES CHECK result=PASS|FAIL FAIL=n WARN=m files=k missing=j`。
- 写 `repo-pages/_INDEX.tsv`（带表头）：`slug	batch	file	lines	bytes	anchors	fail	warn`（`batch` 取清单第 2 列）。

## 回执

改动点；对盘上已有页面跑一次的原样输出；`repo-pages/_INDEX.tsv` 行数；任务书里说不通的地方。
