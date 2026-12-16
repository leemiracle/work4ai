---
unit: doc-readme
title: 产物总索引（四线弹药速览＋关键钉版速查）
type: doc
source: README.md
level: 工程
topics: [开源宇宙弹药库, 产物总索引, 四线弹药 finance/gameai/shortdrama/writing, 三真评级, 验证记录, 周报 cron, 关键钉版速查, 恢复协议, awesome-universe]
related: [doc-brief, doc-questions, doc-inventory, doc-report-universe, card-rating, record-practice, ledger-progress]
---
# awesome-universe 语料的入口页：产物总索引＋四线弹药速览＋关键钉版＋恢复协议（36 行）
这是「开源宇宙弹药库」的 README：一页列出八层产物及其状态（L8-17）、四线各自的弹药清单（L21-24）、一行关键钉版速查（L28）、开放项与恢复协议（L30-36）。对 agent 的用处是「先看这一页知道语料里有什么、状态如何，再去对应文件」，以及直接抄走面向无人值守的恢复协议（L34-36）。

## 根本价值
解决「这个语料库里有什么、各自什么状态、从哪进」。独特之处是全语料里唯一把测绘／盘点／问题空间／评级／验证／成片／工具／运营八层汇成一张带状态列的表（L8-17）的文件，并在末尾给了三条故障处置（1308/死机、冻结窗、周报失败）（L34-36）。它不含验证细节，细节按其自述在各 verify 文档与 `PROGRESS.md`（L26、L36）。

## 关键结论
- 定位：2026-11-12 建库、11-18 战役收官、12-07 知识打包（人类手册＋`_kb/`＋skill，镜像合入 work4ai `讲透宇宙/05-侦/讲透Awesome-Universe/`）（L3）；是四线的「需求→项目→三真评级→验证→接入」供给线（L4）。
- 自述战果：22 项验证全绿（`verify/1-19`）、四线管线全部实证闭环（L4）；两个 cron 自 11-23 起因本目录无常驻会话未再自动产出（L4）。
- 测绘与盘点层：`REPORT.md`+`topics-universe.tsv`(482)+`indexed-universe.tsv`(74,093)+`readmes/`(44MB)（L10）；`INVENTORY.md`（10 资产群+三层执行环境+索引速查）（L11）。
- 问题空间与评级层：`QUESTIONS.md`（根问题+H1-H5 全对账）（L12）；`catalog/` 四线目录共 34 需求条目，`catalog/RATING.md` 为★60+验证进度 14 行+放弃/悬置终判+消费状态四态盘点（L13）。
- 验证层：`verify/1-19`（19 份记录、22 项验证）+`verify/potie/`（六章连载+伏笔账）+`verify/weekly/`（周报归档，现仅一份）（L14）。
- 成片与工具层：四版本谱系＝口型片×3→整集 56.5s→立绘版→I2V 动态版（L15）；`tools/` 29 个脚本＝10 py＋19 sh（L16）。
- 运营层：周报 cron（周一 08:12）与周扫（周一 08:37，原 cron 56269a4f 已不在 durable 任务表）；两者 11-23 后都未再自动产出——durable cron 只对本目录的空闲会话触发，恢复自动须用户点名（L17）。
- finance 线六件：akshare(新浪源钉版)、backtesting 0.6.6、vectorbt、quantstats、TradingAgents、ai-hedge-fund，分数据/回测/决策/运营四层（L21）。
- gameai 线：CCGS、godot 系、novel-to-game 桥、T2I（L22）；shortdrama 线：huobao 双 SKILL、GPT-SoVITS、Wav2Lip（L23）；writing 线：screenwriting-skills、webnovel-craft(QC 闸门)（L24）。
- 关键钉版速查八条：智谱 reasoning 计入 max_tokens(≥16000)、pkill -f 三形态、Content-Length 对账法、HF_HUB_OFFLINE=1 决定性、本机→scp 模型通道、akshare 新浪=stock_zh_index_daily、env -u 国内源直连、冻结窗前先落盘（L28）。
- 开放项：立绘层 2026-11-18 已闭环；现行开放项＝常态化 cron 停摆、gameai 选型倒挂（L30、L32）。
- 恢复协议：1308/死机恢复＝读 `PROGRESS.md` 最新日志行→盘上 verify/ 对账→断点续跑（L36）；找知识：`_kb/INDEX.tsv`→digest→源件，《开源弹药库手册.md》给人读（L36）。

## 去哪查
- L1-4 文首：建库/收官/打包日期、总任务书与方法论指针、一句话定位
- L6-18 产物总索引：八层产物与状态（测绘/盘点/问题空间/评级/验证/成片/工具/运营）
- L19-25 四线弹药速览：finance／gameai／shortdrama／writing 各一行
- L26-29 关键钉版速查：八条跨线钉版，一行一条竖线分隔
- L30-33 待协同：立绘层已闭环，现行开放项两项
- L34-36 恢复协议：1308/死机、冻结窗、周报失败三条处置＋知识入口

## 何时来查
- 问「awesome-universe 语料里有哪些文件、各自什么状态」→ 先读本 digest，再读 L6-18
- 问「finance／gameai／shortdrama／writing 某线有哪些已验证的开源件」→ 读 L19-25，再进 `catalog/` 对应线（card-finance／card-gameai／card-shortdrama／card-writing）
- 问「会话被 1308 或死机打断后怎么续」→ 读 L34-36，再按其指向读 `PROGRESS.md` 最新日志行
- 问「周报 cron、周扫现在还在不在跑」→ 读 L17

## 局限与勘误
- 2026-12-07 回填：验证层索引原只写到 `verify/1-15`，已更新为 `verify/1-19`（L14）；运营层原标「在跑」，已按核查改为停摆（L17）。
- 成文时立绘层曾是开放项，现已闭环（L30-32）。
- 关键钉版只有一句话结论、无上下文与适用条件（L26-29），本页自述「全量见各 verify 文档」（L26）。
