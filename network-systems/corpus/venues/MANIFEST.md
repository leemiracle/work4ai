# MANIFEST — data/venues/

生成：2026-12-13

## 方法
- 元数据：Crossref 精确 container-title/ISSN 过滤逐年穷举（fetch_meta.py）；NSDI 为 USENIX 站点 TOC（fetch_nsdi.py）。
- 富集：Semantic Scholar batch/match（引用数、arXiv id、开放 PDF 指针）。
- 选取：priority.py select_floored，target=1000，quotas/floors 见 tools/venues/venues.json。
- 下载：curl + %PDF magic 校验，台账 ledger.jsonl 支持断点续传。

## 对账
| venue | year | 库内 | 选中 | downloaded | manual | failed |
|---|---|---|---|---|---|---|
| infocom | 2024 | 259 | 92 | 34 | 58 | 0 |
| infocom | 2025 | 272 | 73 | 26 | 47 | 0 |
| infocom | 2026 | 351 | 35 | 14 | 21 | 0 |
| jsac | 2024 | 297 | 59 | 40 | 19 | 0 |
| jsac | 2025 | 317 | 37 | 18 | 19 | 0 |
| jsac | 2026 | 387 | 24 | 19 | 5 | 0 |
| mobicom | 2024 | 139 | 76 | 24 | 52 | 0 |
| mobicom | 2025 | 76 | 26 | 13 | 13 | 0 |
| mobicom | 2026 | 0 | 0 | 0 | 0 | 0 |
| nsdi | 2024 | 112 | 40 | 40 | 0 | 0 |
| nsdi | 2025 | 83 | 38 | 38 | 0 | 0 |
| nsdi | 2026 | 150 | 50 | 50 | 0 | 0 |
| sigcomm | 2024 | 62 | 53 | 8 | 45 | 0 |
| sigcomm | 2025 | 74 | 43 | 6 | 37 | 0 |
| sigcomm | 2026 | 140 | 54 | 7 | 47 | 0 |
| sigmetrics | 2024 | 45 | 19 | 8 | 11 | 0 |
| sigmetrics | 2025 | 63 | 19 | 5 | 14 | 0 |
| sigmetrics | 2026 | 52 | 22 | 4 | 18 | 0 |
| tmc | 2024 | 941 | 96 | 33 | 63 | 0 |
| tmc | 2025 | 885 | 48 | 23 | 25 | 0 |
| tmc | 2026 | 1629 | 6 | 6 | 0 | 0 |
| ton | 2024 | 385 | 90 | 19 | 71 | 0 |
| ton | 2025 | 0 | 0 | 0 | 0 | 0 |
| ton | 2026 | 1 | 0 | 0 | 0 | 0 |
| **合计** | | 6720 | 1000 | 435 | 565 | 0 |

## 已知缺口（如实记录，不硬凑）
- TON vol.33 (2025) 与 vol.34 (2026) 未入 Crossref（双 ISSN 无 type 过滤均 0），TON 池仅有 vol.32 (2024) 299 篇。
- MobiCom 2026 (32nd) 容器在 Crossref 无 deposit，该年缺失。
- 2026 年各 venue 为 Crossref/USENIX 当前已 deposit 部分，非会议终版目录。