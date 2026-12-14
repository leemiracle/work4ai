# corpus/ · 语料地图（元数据入库；语料本体不保留本地副本）

> 本目录只放**关于语料的知识**——精选决策、对账清单、下载台账快照。语料本体约 7 GB，因版权与体积红线**不入公开仓**；收编时（2026-12-13）曾留在本地，**2026-12-14 按用户裁决删除**。下列规模与路径均为删除前的实测口径（2026-12-13），用于日后重建与对照。

## 两个语料库

| 语料库 | 规模 | 语料库内位置 | 清单 |
|---|---|---|---|
| **RFC 全量** | 索引 10035 条 / 已发布 9847（txt 9840 + PDF-only 7），约 545 MB | `data/rfc/txt/rfcN.txt` · `data/rfc/pdf/` | [rfc/MANIFEST.md](rfc/MANIFEST.md) |
| **顶会顶刊 PDF** | 8 venues × 2024–2026：元数据池 6720 篇 → 精选 1000；库内 PDF 1751 篇（精选轮 435 + 全池轮 1316），约 6.5 GB | `data/venues/pdf/<venue>/<year>/` | [venues/MANIFEST.md](venues/MANIFEST.md) · [venues/INDEX.md](venues/INDEX.md) |

venues：SIGCOMM · NSDI · MobiCom · INFOCOM · SIGMETRICS · JSAC · TMC · ToN。

## 笔记里的路径怎么读

知识库笔记（如 [knowledge/frontier/papers/](../knowledge/frontier/papers/README.md) 各篇的「本地 PDF」行）里出现的 `data/venues/pdf/...`、`data/rfc/txt/rfcN.txt`，都是**相对语料库根**（下称「语料库根」下的 `data/`）的路径——它们不在本仓磁盘上；**本地语料库已删除，这些路径目前无处解析**。笔记本身自足：每篇的数字均已对原文核过并写明 arXiv / DOI 链接，可在线取原文。

## 元数据文件（入库快照）

| 文件 | 规模 | 用途 |
|---|---|---|
| [venues/selection_all.csv](venues/selection_all.csv) | 6720 行 | 全池打分表（rank / venue / year / title / citations / score / doi / arxiv_id / oa_pdf_url）——「哪些论文值得读」的决策依据 |
| [venues/selection.csv](venues/selection.csv) | 1000 行 | 精选轮（配额与地板见 [tools/venues/venues.json](../tools/venues/venues.json)） |
| [venues/missing.csv](venues/missing.csv) | 565 行 | 无开放源的精选篇目（state = manual），供机构访问手动补齐 |
| [venues/ledger.jsonl](venues/ledger.jsonl) | 3207 条 | 下载台账快照（ok 1751 / failed 771 / deadlink 685；`path` 已改为相对语料库根）——**重建语料库时的断点清单** |
| [venues/INDEX.md](venues/INDEX.md) | — | 每 venue-year 按分数序前 20 篇 + 库内状态标记 |
| [venues/MANIFEST.md](venues/MANIFEST.md) · [rfc/MANIFEST.md](rfc/MANIFEST.md) | — | 获取方法、对账表、已知缺口 |

从未入库的原始转储（`data/venues/metadata/*.jsonl` 约 13 MB、`data/rfc/rfc-index.txt`、`data/captures/`）已随本地语料库一并删除，重新采集时再生。

## 工具与验收

[`tools/venues/`](../tools/venues/) 与 [`tools/rfc/`](../tools/rfc/) 的语料根默认是 `<知识库根>/data`；本仓不含该目录，用环境变量 `NET_DATA_ROOT` 指向语料库目录。**语料库已删除，下面这条验收命令要等重新采集之后才能通过**：

```bash
# 在 network-systems/ 目录下执行；<语料库 data 目录> 为重新采集后的位置
NET_DATA_ROOT=<语料库 data 目录> python tools/venues/verify.py
# 采集完整时的期望输出（2026-12-13 删除前实测）：selected=1000 downloaded=435 manual=565 failed=0  →  ALL-CHECKS-PASSED
```

- **重建（从零开始）**：顶会走 `fetch_meta.py`（Crossref）/ `fetch_nsdi.py`（USENIX）→ `enrich_s2.py` → `select.py` → `fetch_pdf.py`（断点续传靠台账；无开放源的 565 篇需机构访问）→ `verify.py`；RFC 按 [rfc/MANIFEST.md](rfc/MANIFEST.md)「获取方式」整库拉取、此后用「增量再同步」三步。全程数小时。
- `verify.py` 每次运行会重写语料库内的 `MANIFEST.md` / `INDEX.md` / `missing.csv`；重建后与入库快照不一致时以语料库内为准，再把变化同步回本目录。

## 已知缺口（如实记录，不硬凑）

- TON vol.33（2025）与 vol.34（2026）未入 Crossref，池内仅有 vol.32（2024）。
- MobiCom 2026（32nd）在 Crossref 无 deposit，该年缺失。
- 2026 年各 venue 为 Crossref / USENIX 当前已 deposit 部分，非会议终版目录。
- 精选 1000 中 565 篇无开放源（机构访问清单见 `missing.csv`）；全池另有判死落地页条目（`ledger.jsonl` 中 `status = deadlink`）。
