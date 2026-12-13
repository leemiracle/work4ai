# 全库统计快照（2026-09-23，最终 QA）

> 复现命令：`pwsh tools/decade-wordcount.ps1`（decade 字数）；各层计数见下表命令列。

| 层 | 位置 | 数量 | 达标口径 | 验证 |
|---|---|---|---|---|
| 经典书笔记 | knowledge/books/ | 15 | 每份 3000–6500 字，七段结构 | Get-ChildItem 计数 |
| 主题域详解 | knowledge/TOPICS.md | T1–T8 + 5 复习三角 | — | — |
| 前沿精读 | knowledge/frontier/papers/ | 19 份笔记（覆盖 22 篇论文） | 全文通读 12 / 摘要级 4 / 多源核验 3，证据等级均显式标注 | papers/README.md |
| 十年地图 | knowledge/frontier/decade/ | **143 篇**（sigcomm 38 / nsdi 35 / infocom 31 / journals 22 / mobicom 31 / systems 16） | **全部 ≥2000 汉字**（纯中文 regex） | tools/decade-wordcount.ps1 输出为空即达标 |
| 论文集 | knowledge/frontier/LLM-x-NETWORKING.md | ~40 篇核验条目 | 出处核验 + 待核验显式标注 | — |
| 综述层 | SYNTHESIS-*.md ×2 | AI 集群四路线 / LLM 工程化五路线 | — | — |
| venue 目录 | _sigcomm/_nsdi/_infocom/_journals/_mobicom/_systems-decade.md | ~160 条目 | 官方奖项名单为一等筛选器 | CCF-A-decade.md |

**git**：230+ 提交（自 2026-09-23 初始 commit 起）。

## 质量纪律（全库一致）

1. 证据分级显式：全文级 / 摘要级（标【实证】/【推断】/⚠）/ 谱系级，零编造；
2. venue 归属以各目录头部"易错归属更正"为准；
3. 三层互链：books ↔ TOPICS ↔ papers ↔ decade 交叉引用；
4. 字数口径统一为纯中文 regex `[一-鿿]`，复测脚本入库。

## 遗留维护项（不阻塞收官）

- ~~DOI 待查条目~~ **已清零（2026-09-24）**：SIGCOMM 10 条 Crossref 核验——8 条落定（含 3 处 DOI 纠错与 BBR/Solar 出处更正）、2 条（DetTrans/Lara）查无此文标 ⚠ 待裁决；其余 venue 此前已清零；
- ~~systems ⚠ 升级~~ **已完成（2026-09-24）**：CrystalNet 定谳 SOSP'17（全文核验，改 16 处，原 NSDI'19 误）；Ditto 定谳 SOSP'23 内存解聚缓存系统（摘要级，改 11 处，索引原描述不符）；Astraea『SOSP'24』与 CPR 题名均查无此文（真锚 ASPLOS'22 Astraea / NetPilot'12），标 ⚠ 留档待裁决——加上 sigcomm 的 DetTrans/Lara，**目录初编共 4 条虚构/错置条目已全部显形**；**⚠ 四条裁决已落定（2026-09-26，Semantic Scholar 元数据/摘要复核）**：Astraea 目录行改锚真文 ASPLOS'22 并勘误拼贴题名（"NFV Multi-Resource Interference-Aware Scheduling"→真名 towards QoS-aware multi-stage GPU services）；CPR/DetTrans/Lara 三条虚构条目剔除（目录划线留档），笔记均转主题综述；另勘误两处核验注——Concordia 真身为 vRAN 计算共享非核心网解耦（Lara 行原真锚指引有误）、DetTrans 行 "ExpressPress" 系 ExpressPass 拼写笔误；
- ~~arXiv watch 406~~ **已重建并验证可用（2026-09-24）**：两个 watch 重新注册（①"large language model" AND cs.NI；②"disaggregated inference"/"disaggregated LLM" in cs.DC/LG），check_alerts 接口本环境实测 success（此前的 406 未复现，疑为当时上游瞬时故障）。增量收录入口恢复。

> 2026-09-24 质量审计：内部链接扫描 0 断链（修复 12 处）；arXiv check_alerts 接口仍 406，watch 已清理避免误用。
