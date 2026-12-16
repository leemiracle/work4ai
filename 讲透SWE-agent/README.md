# 讲透SWE-agent：DeepWiki 抓取状态（2026-12-02）

抓取：`dw_fetch_mcp.py`（MCP 端点直连、不走代理，4 并发），台账 `/usr-data/data2/aiplus/clone-20261128/`（`dw_batch.tsv`、`deepwiki-status/`、`logs/deepwiki-batch.out`）。终判：`dw_reconcile_dir.py --write`（全层级对账，结论写在各仓 `deepwiki/_coverage-check.md` 末尾）。

| 仓 | 首跑 | 终判 | 页数（结构全层级＝落盘） | 说明 |
|---|---|---|---|---|
| SWE-agent/SWE-agent | DONE | ✅ TRUE_100 | 37＝37 |  |
| SWE-agent/mini-swe-agent | EXIT1_INCOMPLETE | ✅ TRUE_100 | 53＝53 | 首跑 exit 1＝三级页假阴性，全层级对账后 100% |
| SWE-agent/SWE-ReX | DONE | ✅ TRUE_100 | 43＝43 |  |
| SWE-agent/minimal-agent-tutorial | NOT_INDEXED | — | — |  |

**3/4 真 100%**（2026-12-02 21:56:00 记）。未收录的仓：repo-docs 兜底未做；understand／onboard／explain 未做。本组仓是 11-28 克隆线的 16 仓＋SWE-agent 主仓。
