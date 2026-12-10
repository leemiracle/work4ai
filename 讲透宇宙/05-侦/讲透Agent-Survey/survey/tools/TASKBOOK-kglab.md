# TASKBOOK · kglab 联动（全量档 D 块；2026-12-10）

> 派发：主会话规划，一个工人执行。只写一个文件 `KGLAB.tsv`。

## 0. 一句话

查清「仓表里研究最深的仓，在本机知识图谱 kglab 里有没有节点」，产出机读对照表 `KGLAB.tsv`，给 skill 加一条「概念级追问走 kglab」的入口。

## 1. 输入与工具

- 仓表 `/usr-data/data2/aiplus/agent-survey/REPOS.tsv`：取 `scope=core`（第 9 列）且 `depth`（第 21 列）为 A 或 B 的全部行（约 150 个 slug）。
- kglab 的 MCP 工具（会话已配）：`mcp__kglab__kglab_repo`（参数 `slug`，一个仓在本机知识资产的全景）、`mcp__kglab__kglab_search`（按名模糊搜图节点，`q`、`limit`）、`mcp__kglab__kglab_query`（只读 Cypher）。**先各调一次确认工具可用**；工具不在你的工具集里就停下，在回执里说明，不要编结果。

## 1.5 工具实返样例（主会话 12-10 01:5x 实调 `kglab_repo("openai/codex")`）

```
slug=openai/codex | tier=A | stars=131583 | commit=None | graph_nodes=None | graph_edges=None | local_path=/usr-data/data2/repos/agent-repos/openai/codex | groups=['05-侦', 'agent-repos'] | doc_units=1 | doc_samples=['codex']
slug=openai/codex | tier=A | stars=131583 | commit=None | graph_nodes=None | graph_edges=None | local_path=/usr-data/data2/repos/agent-repos/openai/codex | groups=['05-侦', 'agent-repos'] | doc_units=1 | doc_samples=['openai_codex']

-- 图谱形态 --
(无)
```

一个 slug 可能返回多行（每个文档单元一行）；`graph_nodes`／`graph_edges` 多为 None，真正的节点／边数看「-- 图谱形态 --」之后那段（有则记）。`KGLAB.tsv` 的「图谱节点与边」以「图谱形态」段为准，「DeepWiki 页数」没有就直接取仓表第 14 列并注明来源。

## 2. 做法

1. 对每个 slug 调一次 `kglab_repo(slug)`；返回空或报「查无」再调一次 `kglab_search(q=<仓名>, limit=5)` 看是否有同名异物（记录候选但不算命中）。
2. 每行记：`slug | depth | in_kglab（Y/N/alias） | kglab_slug（命中节点实际用的 slug） | 图谱节点与边（有则填） | DeepWiki 页数（有则填） | ABOUT 概念数（有则填） | 代表概念（最多 3 个，分号分隔） | 备注`。
3. 节流：每次调用之间不必等待，但连续遇到工具报错（限流）就 sleep 45–60 秒重试一次，仍不通就把已得的行写盘、在回执里报断点。
4. 写盘：`/usr-data/data2/aiplus/agent-survey/KGLAB.tsv`（制表符分隔，带表头）；每查完 30 个 slug 就把当前结果写盘一次（覆盖写整文件）。
5. 只读其余一切；不改仓表、不改 skill、不联网（kglab 是本机 Neo4j，不算联网）。

## 3. 回执

- `KGLAB.tsv` 行数；命中／未命中／别名命中各多少；未命里的 slug 按深度档分组列出（A 档未命中的逐个列，B 档未命中的给计数与前 20 个）。
- 同名异物候选（仓表的 slug 与 kglab 命中节点疑似不是同一个仓的）逐个列出。
- 工具异常与断点（没有写「无」）。
