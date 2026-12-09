---
unit: doc-notes-art-merge
title: NOTES-D-art-merge · ART merge 链收口
type: doc
source: NOTES-D-art-merge-20261202.md
level: 工程
topics: [merge 链收口, E3 悬空边回补, importMap 回补边剪枝, 同词干假阳性, imports_truth_rootfix, finalize 收口, PageRank 枢纽, understand 流水线]
related: [unit-art, doc-taskbook-gate-addendum, doc-notes-hf-merge, doc-proposal-d-queue]
---
# ART（adversarial-robustness-toolbox）understand 图谱 merge→finalize 全链收口笔记：每步带工具现算读数
2026-12-02 主会话对 ART 仓（HEAD 691f253）做批产物 merge 与 finalize 收口的操作台账。复用这条流水线时按 §1 八步读数表 → §2 边口径 → §4 LT→finalize 的顺序读：merge 前要清 E3 悬空边与 `__init__` 节点名，merge 后要把 importMap 回补边逐条回源剪枝。

## 根本价值
解决「批产物合成终图时边与节点怎样才算干净」：每一步给工具现算读数＋快照文件名，数字可复现。独特之处是把两类最容易静默失真的边都摆上台面——merge 会静默 drop 的悬空边用 E3 最小节点闭合、merge 自动回补的推断边用真值工具逐条剪枝，且诚实记录量具自身的 bug。

## 关键结论
- merge 前清理：①unify_nodes.py 把 85 个 `__init__.py` file 节点 name 改成目录名，verify N4 WARN 85 是预期项（L11）；②E3 回补补 3 个「不足建点门槛」的最小节点（PoisoningAttackWhiteBox／ExtractionAttack／get_default_framework）＋7 边＋3 锚，悬空边 10→0、没让 merge 静默 drop（L12、L23）；任务书锚行号差 1 由 fixer 抓出——def poison／def extract 实际在该源码文件的第 400／419 行（L12）。
- merge 与回补边处置：merge-batch-graphs.py 从 importMap Recovered 37 条 imports 边（411 entries scanned）→ assembled 4144 边（L13）；37 条逐条经 imports_truth_rootfix 判 TRUE 23／FALSE 12／REV 2，剔 14 条假阳性留 23，终图 4130 边（L14）。
- 假阳性模式：14 条全是「同词干 import: numpy」——源文件写 `import numpy`，扫描器配到同目录的 numpy.py（randomized_smoothing 8 条、l_filter 1、image_square_pad 2、standardisation_mean_std 3）（L14）。
- 悬空复查：dangling_edges.py 判 id set equal True、batch edges not in assembled 0／assembled not in batch 23（＝保留的真回补边）、悬空 0（L15）；imports 边 1320 条全部 TRUE、零 FALSE/REV/DYN/MISSING（L16）。
- 终图构成：2500 节点／4130 边＝contains 2091／imports 1320／inherits 353／calls 324／depends_on 24／documents 17／configures 1（L19）。
- 量具 bug 记录：$PB 的 imports_truth.py 对包根＝仓根的仓失准（resolve() 在 r=='' 时多出前导斜杠），本轮全程用加一行修正的拷贝件 imports_truth_rootfix.py，原件未动（L24）。
- calls 边口径：各批 calls_check UNVERIFIED 均为 0；b5/b13 的 11 条 target-not-symbol 里 4 个工厂节点与 1 个 Evaluation 节点已由工人补建（L25）。
- LT→finalize：LT 工人首派撞 1302 死（零落盘）后 SendMessage 复活交件，16 层 411 节点全归层（L34）；finalize validate issues=0 warnings=0，knowledge-graph.json 2,584,859 B、fingerprints 411 文件@691f253e、节点类型 function 1677／class 412／file 390（L36）。
- 主会话回源核 LT 文本：16 层摘要＋16 步描述逐条对目录树全部对上、零更正（L35）；community_layers 审计 8 个自然社区与 16 人工层方向一致（L37）；PageRank 前五＝art/utils.py 0.077／estimator.py 0.057／config.py 0.053／preprocessor.py 0.051／classifier.py 0.035（L38）。
- 收口时 DOCS（ONBOARDING 八节＋explain 12 篇按层分工）任务书已写、排在 LF-H 之后（L41）；intermediate/ 264 条目保留到 DOCS 落盘（L40）。

## 去哪查
- L1-3 文头：对象仓／HEAD／执行者／数字口径
- L5-19 §1 步骤与读数：八步表（验收齐→快照→unify→E3→merge→剪枝→悬空→对源→压缩）
- L21-26 §2 边口径备注：E3／imports 量具 bug／calls／已知局限
- L28-30 §3 下一步（写于 merge 收口时）：LT 与 DOCS 排程
- L32-41 §4 LT→finalize 收口：复活实录／回源核验／finalize 读数／审计与 DOCS 任务书

## 何时来查
- 复用 understand merge 链、要按步骤对读数 → L5-19 八步表照抄流程
- 问「importMap 回补的边能不能直接信」→ L13-15：必须逐条回源，本轮 37 条剔 14
- 遇 imports 边真值判定怪异 → L24 量具 bug 与一行修正
- 查 ART 图谱终态数字（节点/边/层）→ L19、L36

## 局限与勘误
- 已知口径局限（源件自记）：85 个 `__init__.py` 节点 name 是目录名、id 不变，取节点一律用 id；复核覆盖＝b1/b10/b11 工人逐节点、其余主会话抽样（L26）。
- 85 个 N4 WARN 属预期项（L11）；骨架 L10 层名超 20 字符是主会话自己骨架的问题、已改（L34）。
- $PB 原件 imports_truth.py 未修，是否回灌由用户裁决（L24）。
