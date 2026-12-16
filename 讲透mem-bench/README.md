# 讲透mem-bench（memory 线 W8 · 2026-11-18）

> 任务源：memory-line/TASKPOOL.md W8。七仓 DeepWiki 全量，通道 mcp.deepwiki.com（dw_fetch_mcp.py，10 并发内 7 并发 ~90s 零限流），全 exit0 一次过。

| 仓 | commit | 页数 | 大小 | 状态 |
|---|---|---|---|---|
| getzep/graphiti | 4ef979c | 55 | 1.4M | ✅ TRUE_100 exit0 |
| getzep/zep | 5e9f35d | 23 | 728K | ✅ TRUE_100 exit0 |
| mem0ai/mem0 | fff8a64 | 81 | 1.7M | ✅ TRUE_100 exit0 |
| memodb-io/memobase | 358c16b | 47 | 1.2M | ✅ TRUE_100 exit0 |
| MemTensor/MemOS | 3a16e5f | 79 | 1.8M | ✅ TRUE_100 exit0 |
| Mirix-AI/MIRIX | 9077e4b | 47 | 2.2M | ✅ TRUE_100 exit0 |
| topoteretes/cognee | e6b5b5b | 103 | 2.5M | ✅ TRUE_100 exit0 |
| letta-ai/letta | 8479864（门面仓） | 10 | — | ✅ TRUE_100 exit0（11-19 晨补：DeepWiki 索引的是门面前旧快照，源码分析以 archive 分支为准=[REPOS-letta.md]） |

合计 445 页 ≈11.5MB+（11-19 晨补 letta 后 8+1 仓全齐）。台账：_batch/{status,logs,w8_worker.sh}。源码深挖产物在 memory-line/（REPOS-*.md）；本目录是 DeepWiki 基座。
