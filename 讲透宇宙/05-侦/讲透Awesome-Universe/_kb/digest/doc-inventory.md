---
unit: doc-inventory
title: 本地资产清单（10 资产群＋三层执行环境）
type: doc
source: INVENTORY.md
level: 工程
topics: [本地资产清单, 执行环境, 无 CUDA, 沐曦 C500, 海光 K100_AI, 智谱媒体 API, agent-repos 集群, manifest, inventory-master, 索引的索引, 数据口径]
related: [doc-questions, doc-brief, doc-readme, doc-report-universe, ledger-progress]
---
# 本地开源资产清单：十个资产群的路径／规模／权威索引，外加六行执行环境硬约束（47 行）
这是 2026-11-13 盘点的「索引的索引」（L4）：先用六行表写清接入建议的硬约束（本机 GPU、集群 GPU 主力、智谱媒体 API、OS、数据盘、LLM）（L8-15），再列十个资产群（L19-30），最后给「问题→查哪个文件」速查（L34-41）与三条数据口径注记（L45-47）。对 agent 的用处是动手前先知道「哪些能在本机跑、某类问题该 grep 哪个清单」，避免重复盘点。

## 根本价值
解决「家里有什么、去哪个文件查」。独特之处是全部条目以盘上实证为准（ls/wc 实测）（L3），并且只做指针不做重复盘点（L4）；执行环境一节把「硬件就位、torch 前端缺位」与生成类 API 按量付费陷阱钉在一张表里（L11-12）。

## 关键结论
- 定位：弹药库的第一层，知道家里有什么（L3）；所有条目以盘上实证为准（ls/wc 实测，2026-11-13）（L3）；不重复盘点已有索引，本文件是「索引的索引」（L4）。
- 本机 GPU＝景嘉微 JM9100（lspci，无 nvidia-smi）（L10）；含义＝无 CUDA，本机只做 CPU 轻量任务与编排（L10）。
- 集群 GPU 主力＝节点 13 沐曦 MetaX C500×4（64G×4 全闲）＋1TB 内存（L11）；节点 18 海光 K100_AI（已有业务，二级）（L11）；节点 13 的内网地址见源件 L11。
- 成文时硬件就位、torch 前端缺位（torch-maca 需沐曦官方渠道；DTK 无 wheel）（L11）；短期 CPU 先行（1TB 内存跑 TTS 足够）（L11）；原「本地生成不可行」结论作废（L11）。
- 智谱媒体 API：cogview-4/cogvideox-3/cogvideox-flash 在 coding 端点可用但钱包另扣（2026-11-13 实证 ~¥23 耗尽；flash 免费档 1305 拥堵零窗口）（L12）；生成类 API＝按量付费陷阱，非订阅内含（L12）。
- 其他硬约束：数据盘 /usr-data/data1、data2 为 noexec 挂载，xargs 派发一律 `bash worker.sh` 解释器执行（L14）；LLM＝智谱 coding plan（glm-5.3），唯一大模型文本通道（L15）。
- 资产群 1：aiplus 四线项目仓 113+96+81+141＝431 仓（全克隆✓）（L21）；权威索引＝各线 `manifest-*.tsv`（slug/cat/star/license/depth/note 全字段）＋总台账 `../PROGRESS.md`（L21）。
- 资产群 2：四线知识库（DeepWiki 全量）112+87+78+140＝417 目录（L22）；资产群 3：agent-repos 全量集群 2,549 唯一 GitHub slug（3,063 .git 含嵌套）（L23），权威索引＝`inventory-master.tsv`（3,025 行）＋`SYNTHESIS/REPORT.md`（主题版图 18 类）（L23）。
- 资产群 4：开源宇宙索引层（本目录）482 索引仓＋74,093 被索引项目（L24）；索引件＝`topics-universe.tsv`／`indexed-universe.tsv`／`REPORT.md`（L24）。
- 资产群 5-10：data2/repos 其余仓群（78 顶层，~500 仓，无统一索引）（L25）；data1 仓群 9 群（L26）；usershare/ai 主体数百仓、无索引（L27）；work4ai 知识库全域 40+ 组（L28）；工具库 `pipeline-bin/` 3 子目录（L29）；trending 快照 19 个月度仓（L30）。
- 索引速查：某仓是否被 agent 集群收录／有无 DeepWiki／图谱→`inventory-master.tsv`（L36）；社区被引次数→`indexed-universe.tsv` 第 2 列（L37）；四线某需求的候选仓→各线 `manifest-*.tsv` 按 cat 列过滤（L38）；某仓 DeepWiki 深度情报→讲透宇宙/05-侦/讲透{线}/{org}_{name}/deepwiki/（L39）。
- 索引速查续：哪些仓值得 understand 图谱→各线 README「understand 队列」＋inventory-master 的 graph 列（L40）；索引层生态结构／双宇宙发现→本目录 `REPORT.md`（L41）。
- 口径注记：finance/writing/drama manifest 内嵌 star 列（2026-11-12 search API 实测），gameai 无 star 列、用 `gameai/stars-game.tsv`（L45）；被引次数来自 482 awesome 索引仓的 README 链接聚合（L46）；克隆深度看 manifest depth 列（depth1=浅克隆/full=全量）（L47）。

## 去哪查
- L1-4 文首：Phase 编号与日期、盘上实证原则、索引的索引定位
- L6-16 0. 执行环境：本机 GPU／集群 GPU 主力／智谱媒体 API／OS／数据盘／LLM 六行
- L17-31 1. 资产群总表：十个资产群的路径／规模／主题分布／权威索引
- L32-42 2. 关键索引速查：六个问题各查哪个文件
- L43-47 3. 数据口径注记：star、被引次数、克隆深度三条

## 何时来查
- 问「某仓有没有被收录、有没有 DeepWiki 或图谱」→ 先读本 digest，再读 L36、L40
- 问「四线某需求有哪些候选仓、star 多少、克隆深度」→ 读 L38、L45-47，再进各线 manifest
- 问「没有 CUDA 时什么能跑、节点 13／18 什么配置」→ 读 L6-16
- 问「被引次数（共识度）怎么来的、为什么 agent 仓普遍偏低」→ 读 L46

## 局限与勘误
- 源件未见验收 caveat。自身边界：成文时 torch 前端缺位、GPU 适配列调研队列（L11）；后续结果本件未回填，见 verify-03-torch-maca。
- 原「本地生成不可行」结论已作废（L11）。
- agent 生态仓普遍不被经典索引收录，共识度低≠价值低，需按线分别解读（L46）。
- 资产群 5、7 分别标「无统一索引」「无索引」，资产群 6 只写「各群内文档」（L25-27），这几群的逐仓清单本件不提供。
- 盘点口径截至 2026-11-13（L3），之后的增减本件未回填。
