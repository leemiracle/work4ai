# awesome-universe — 开源宇宙弹药库（aiplus 基础设施层）

> 2026-11-12 建库 → 11-18 战役收官 → 11-19 深度分析／trending 周扫上线／AI×star≥10k 统计（`DEEP-ANALYSIS-20261119.md`、`trend-snap/`、`ai-10k/`）→ 12-07 知识打包（人类易读《开源弹药库手册.md》＋智能体导航 `_kb/`＋skill `ammo-library`，镜像合入 work4ai `讲透宇宙/05-侦/讲透Awesome-Universe/`）。总任务书 `BRIEF.md`；方法论 `QUESTIONS.md`（问题空间）+`~/.claude/skills/question-methodology`；复盘 `PRACTICE-RECORD.md`、`PRACTICE-RECORD-20261119-deep-analysis.md`。
> **一句话**：四线（finance/gameai/shortdrama/writing）的「需求→项目→三真评级→验证→接入」供给线——**22 项验证全绿（`verify/1-19`），四线管线全部实证闭环**；周报管线首跑通过并常态化的设计已验证（verify/15），但两个 cron 自 11-23 起因本目录无常驻会话未再自动产出（见下表「运营」行与 `PROGRESS.md` 12-07 节）。

## 产物总索引

| 层 | 产物 | 状态 |
|---|---|---|
| 测绘 | `REPORT.md`+`topics-universe.tsv`(482)+`indexed-universe.tsv`(74,093)+`readmes/`(44MB) | ✅ 11-12 |
| 盘点 | `INVENTORY.md`（10 资产群+三层执行环境+索引速查） | ✅ 11-13 |
| 问题空间 | `QUESTIONS.md`（根问题+H1-H5 全✅对账） | ✅ |
| 评级 | `catalog/{gameai,shortdrama,writing,finance}.md`（34 需求条目）+`catalog/RATING.md`（★60+验证进度 14 行+放弃/悬置终判+消费状态四态盘点） | ✅（RATING 消费状态表补于 11-19） |
| 验证 | `verify/1-19`（19 份记录、台账口径 22 项验证：从 TradingAgents 全链到周报 cron、成片四版本）+`verify/potie/`（六章连载+伏笔账）+`verify/weekly/`（周报归档，现仅 2026-11-17 一份） | ✅ 全绿 |
| 成片 | 四版本谱系：`verify/13-assets/poTie_S01_{final,v11,v12_dualvoice}.mp4`（10-12s 口型片×3）→ `16-assets/poTie_ep1_{final,v2_shots}.mp4`（56.5s 整集）→ `18-assets/poTie_ep3_portrait.mp4`（立绘版）→ `19-assets/poTie_ep4_dynamic.mp4`（I2V 动态片头 62.6s）；另 `17-assets/poTie_ep2_final.mp4` | ✅ |
| 工具 | `tools/`（29 个脚本＝10 py＋19 sh：回测/周报/连载/成片组装/多 skill×智谱管线/n13 部署链/周扫/引文先验） | ✅ |
| 运营 | finance 周报 cron（周一 08:12，任务 2f05c7e1，登记在本目录 `.claude/scheduled_tasks.json`）；trending 周扫（周一 08:37，原 cron 56269a4f 已不在 durable 任务表） | ⚠ 两者 11-23 后都未再自动产出：durable cron 只对本目录（cwd）的空闲会话触发，而本目录已无常驻会话；W50 为 12-07 手动补跑。恢复自动须用户点名 |

## 四线弹药速览（详见 catalog/）

- **finance**：akshare(新浪源钉版)·backtesting 0.6.6·vectorbt·quantstats·TradingAgents·ai-hedge-fund——四层：数据/回测/决策/运营
- **gameai**：CCGS(49 agents+scaffold)·godot 系·novel-to-game 桥·T2I(SD-Turbo fp32，n13)——「AI 做游戏」双层供给
- **shortdrama**：huobao 双 SKILL(剧本/分镜)·GPT-SoVITS(九层修复配方)·Wav2Lip·「一句话到成片」全环节实证
- **writing**：screenwriting-skills·webnovel-craft(QC 闸门)·长文/剧本/游戏化/连载四层

## 关键钉版速查（全量见各 verify 文档）

智谱 reasoning 计入 max_tokens(≥16000)｜pkill -f 三形态(杀/启动分离)｜Content-Length 对账法｜HF_HUB_OFFLINE=1 决定性｜本机→scp 模型通道｜akshare 新浪=stock_zh_index_daily｜env -u 国内源直连｜冻结窗前先落盘

## 待协同（立绘层已闭环，留作记录）

立绘层 2026-11-18 已闭环（`verify/18-portrait-ep3.md` SD-Turbo 立绘版、`verify/19-i2v-ep4.md` Wan2.2 动态版）。现行开放项两项：①常态化 cron 停摆（见上表「运营」行）；②gameai 线选型倒挂——★ 清单约 30 项几乎零消费、实际落地用的是清单外的 Ren'Py（见 `catalog/RATING.md`「消费状态盘点」）。

## 恢复协议

1308/死机恢复：读 `PROGRESS.md` 最新日志行→盘上 verify/ 对账→断点续跑；冻结窗 14-18 点：产物先落盘文档后补；周报失败：查 verify/15 三坑钉版；找知识：智能体先查 `_kb/INDEX.tsv`（主题词→digest→源件行区间），人读《开源弹药库手册.md》。
