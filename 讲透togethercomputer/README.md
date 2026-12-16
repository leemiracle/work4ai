# 讲透togethercomputer：DeepWiki 抓取状态（2026-12-02）

抓取：`dw_fetch_mcp.py`（MCP 端点直连、不走代理，4 并发），台账 `/usr-data/data2/aiplus/clone-20261128/`（`dw_batch.tsv`、`deepwiki-status/`、`logs/deepwiki-batch.out`）。终判：`dw_reconcile_dir.py --write`（全层级对账，结论写在各仓 `deepwiki/_coverage-check.md` 末尾）。

| 仓 | 首跑 | 终判 | 页数（结构全层级＝落盘） | 说明 |
|---|---|---|---|---|
| togethercomputer/OpenChatKit | DONE | ✅ TRUE_100 | 17＝17 |  |
| togethercomputer/RedPajama-Data | EXIT1_INCOMPLETE | ✅ TRUE_100 | 11＝11 | 首跑 exit 1＝三级页假阴性，全层级对账后 100% |
| togethercomputer/MoA | DONE | ✅ TRUE_100 | 12＝12 |  |
| togethercomputer/together-cookbook | DONE | ✅ TRUE_100 | 29＝29 |  |
| togethercomputer/HybridAgent | EXIT1_INCOMPLETE | ✅ TRUE_100 | 26＝26 | 首跑 exit 1＝三级页假阴性，全层级对账后 100% |
| togethercomputer/stripedhyena | DONE | ✅ TRUE_100 | 20＝20 |  |
| togethercomputer/open_deep_research | DONE | ✅ TRUE_100 | 17＝17 |  |
| togethercomputer/tev1 | EXIT1_INCOMPLETE | ✅ TRUE_100 | 24＝24 | 首跑 exit 1＝三级页假阴性，全层级对账后 100% |
| togethercomputer/open-data-scientist | DONE | ✅ TRUE_100 | 21＝21 |  |
| togethercomputer/OpenDataHub | DONE | ✅ TRUE_100 | 14＝14 |  |
| togethercomputer/EinsteinArena-new-SOTA | NOT_INDEXED | — | — |  |
| togethercomputer/finetuning | NOT_INDEXED | — | — |  |
| togethercomputer/redpajama.cpp | NOT_INDEXED | — | — |  |

**10/13 真 100%**（2026-12-02 21:56:00 记）。未收录的仓：repo-docs 兜底未做；understand／onboard／explain 未做。本组仓是 11-28 克隆线的 16 仓＋SWE-agent 主仓。
