---
unit: doc-ai10k-report
title: AI×star≥10k 统计报告
type: doc
source: ai-10k/REPORT.md
level: 工程
topics: [AI×star≥10k 统计, 两级宇宙, 核心 AI 与生态认可, slug 词元匹配, canonical 改名去重, ungh.cc star 补抓, DeepWiki 三层分流, awesome-universe, star 通胀]
related: [doc-report-universe, doc-deep-analysis, record-practice-deep-analysis, ledger-progress]
---
# AI×star≥10k 统计报告：两级宇宙里 AI 相关且 star≥10k 的仓共 1,008 个（核心口径 432）
这是 2026-11-19 当日闭环的一份统计报告（L3）：给出 482 索引仓与 74,093 被索引项目两层里 AI 相关、star≥10k 的终版数字（L9-10）、Top 15 头部（L20-34）、五条方法与口径钉版（L38-42）、产物清单（L46-49）与 DeepWiki 知识层收割终态（L53-57）。对 agent 的用处是引用这批数字时带上正确口径（核心 432 vs 宽口径 1,008），以及复用「假阳性级联坑」「改名去重两段法」两条方法。

## 根本价值
解决「这个语料覆盖的开源宇宙里，AI 相关的高星仓到底有多少、是谁」。独特之处是把「AI 相关」拆成核心（slug 词元匹配）与生态（被强 AI 索引引用）两个口径并说明各自盲区（L38、L41）；它是 doc-report-universe 测绘之后的 star 补抓与改名去重终版数字出处（L3、L40）。

## 关键结论
- 起因与做法：用户令「awesome-universe 和 AI 相关、star≥10k、先统计下」（L3）；做法＝两级宇宙＋ungh.cc 全量 star 补抓＋canonical 改名去重，当日闭环（L3）。
- Layer 1＝482 索引仓本体（star 原生全），AI 相关 81、star≥10k 34（L9）；Layer 2＝74,093 被索引宇宙，AI 相关 8,051（核心 4,036 ∪ 生态 6,149）、star≥10k 1,008（核心 432＋生态 576）（L10）。
- 1,008 仓的 star 段位：≥100k 63、50k-100k 145、30k-50k 185、10k-30k 614（L12）。
- 8,051 AI 宇宙全貌：star 已知 7,562（ungh 新抓 7,069＋agent-repos 账本 493）（L14）；1k-10k 2,174、<1k 4,254、无数据 489（改名/删库/私有）（L14）。
- 头部 Top 15（canonical 去重后）：首位 sindresorhus/awesome 538,861（eco，通用名录混入）（L20）；第二 morluto/rea 467,468（eco）（L21）；表内 core 层最高为 deepseek-ai/deepseek-harness 283,506（L20-34）。
- 口径一：核心 AI＝slug 词元匹配＋无歧义复合词（L38）；生态认可＝被强 AI 索引（Layer1 严格判定 ∪ 37 个精选 AI 名录）引用（L38）。
- 口径二（假阳性级联坑）：Layer1 裸 ai 子串匹配 desc 会误报（h4cker/MyIP/tailwindcss）（L39）；Layer1 假阳性会污染 Layer2 的被引判定（redis 经 awesome-data-engineering 混入）（L39）；修复＝词元严格＋白名单（L39）。
- 口径三（改名去重两段法）：先按 (stars,pushedAt) 签名分组抓同快照对，得 14 组（L40）；再全量 ungh canonical 字段归一（L40）；1,134 → 1,008，合并 110 个旧名（L40）。
- 口径四：生态层含通用名录混入（sindresorhus/awesome、vinta/awesome-python 被 AI 索引「see also」引用）（L41）；严格口径取核心 432，宽口径 1,008（L41）；2026 新一代 AI 工具普遍不带 ai/agent 词（claw/ponytail/rea/ECC），slug 词元法系统性低估，生态层正是为它们设的（L41）。
- 口径五：ungh.cc 免限额通道（L42）；rea 467k/openclaw 395k 与 ars2 轮 core API 验真口径一致（L42）。
- 产物清单：`A-10k-ONLY.tsv`＝1,008 仓终版（L46）；`ai-10k-FINAL.tsv`＝8,051 AI 宇宙全量（L47）；`ai-universe.tsv`、`stars-au.tsv`、`renamed-dup.txt`、`stars-au-miss.txt`（120 miss）（L48）；`fetch_stars_ungh.py` 可复跑（L49）。
- DeepWiki 知识层：三层分流终态 DeepWiki TRUE_100=997（42,244 页 / 1015.8 MB）、repo-docs=11、空仓=0（L53）；抓取为 MCP 通道 10 并发 12 分钟全量派发（738 一次过 exit0）（L54）；dw_reconcile_dir.py --write 终判 257 假阴性全 TRUE_100（L54）；2 仓手工终判（重音符号归一化盲区致假 MISSING）（L54）；产物根在 work4ai `讲透宇宙/05-侦/讲透AI-10K/`（L55）；understand/onboard/explain 未做（1,008 仓体量）（L57）。

## 去哪查
- L1-3 文首：用户令与做法概述
- L5-15 终版数字：两层表、star 段位分布、8,051 AI 宇宙全貌
- L16-35 头部（canonical 去重后 Top 15）：15 行表，逐行标 eco/core
- L36-43 方法与口径（钉版）：核心/生态定义、假阳性级联坑、改名去重两段法、通用名录混入、ungh 通道
- L44-50 产物清单：五个数据文件＋一个可复跑脚本
- L51-57 DeepWiki 知识层：三层分流终态、抓取过程、产物根、台账、未做项

## 何时来查
- 问「awesome-universe 里 AI 相关、star≥10k 的仓有多少」→ 先读本 digest，再读 L9-12；引用时必须区分核心 432 与宽口径 1,008（L41）
- 问「这 1,008 仓里 star 最高的几个是谁、哪些是 core」→ 读 L16-35
- 问「按 slug 判断 AI 相关为什么不准、改名仓怎么去重」→ 读 L38-42
- 问「这批仓的 DeepWiki/repo-docs 知识产物在哪」→ 读 L51-57

## 局限与勘误
- 源件未见验收 caveat。源件自述的口径边界：核心/生态两口径并存（L41）；slug 词元法系统性低估 2026 新一代 AI 工具（L41）；改名去重受缓存时差影响，Auto-GPT/AutoGPT 一对差 264 star 漏网（L40）。
- Top 15 含通用名录混入（L20、L23 均标「通用名录混入」），不是纯 AI 项目榜。
- L14 的「无数据 489」与 L48 的「stars-au-miss.txt（120 miss）」是两个数字，前者自述该文件为 miss 样本（L14、L48）。
- DeepWiki 抓取有 2 仓靠手工终判（L54），属机器终判的盲区。
- understand/onboard/explain 未做（L57），图谱层知识本语料没有。
