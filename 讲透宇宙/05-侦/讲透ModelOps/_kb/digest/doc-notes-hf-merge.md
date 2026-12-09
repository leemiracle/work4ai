---
unit: doc-notes-hf-merge
title: NOTES-D-hf-merge · huggingface_hub merge 链收口
type: doc
source: NOTES-D-hf-merge-20261130.md
level: 工程
topics: [merge 链收口, importMap 假阳性全删, E3 回补前置, calls 假边更正, imports 对源, LT 逐字段更正, finalize 收口, understand 流水线]
related: [unit-huggingface-hub, doc-taskbook-gate-addendum, doc-notes-art-merge, doc-proposal-d-queue]
---
# huggingface_hub understand 图谱 merge→finalize 全链收口笔记：每步带工具现算读数
2026-11-30 主会话对 huggingface_hub（HEAD 1092497，2026-09-29，`__init__.py:49` 版本 2.1.0.dev0）做批产物 merge 与 finalize 收口的操作台账。复用这条流水线时按 §1 七步读数表 → §2 边口径 → §4 LT→finalize 的顺序读：merge 前要清 E3 回补与 calls 假边，merge 后要把 importMap 回补边逐条回源。

## 根本价值
解决「批产物合成终图时边怎样才算干净」：每步给工具现算读数＋快照名。与 ART 轮对照最有教益——HF 的 42 条 importMap 回补边逐条回源后全是假阳性（removed 42／added 0），说明回补边一条都不能直接信；且 LT 文本被主会话逐字段回源更正 12 个字段，印证「工人产物必须回源核」。

## 关键结论
- merge 前清理：①E3 回补（11-29 11:41 验收）13 条边＋1 条悬空边改目标已在批文件里，merge 自动带上（L21）；②calls 假边更正（11-29 11:44–11:57）删 7 补 6，边数 3856→3855（L22）；③unify 把 12 个 `__init__.py` file 节点 name 改成目录名（name 改 12／tags 改 7），35 个批文件节点集合与边数与快照逐件一致（L9）。
- merge 与回补边处置：merge-batch-graphs.py 从 importMap Recovered 42 条 imports 边（227 entries scanned）→ assembled 3897 边（L11）；42 条逐条回源，源文件并不 import 目标模块，全属扫描器 importMap 推断边假阳性——按目标分布 dataclasses.py 37／cli/collections.py 2／utils/logging.py 2／inference/_generated/types/__init__.py 1 → removed 42／added 0，终图 3855 边（L12）。
- 悬空复查：id set equal True、batch edges not in assembled 0／assembled not in batch 0（入图后与批文件并集完全一致）、悬空 0（L13）；imports 边 766 条全部 TRUE，作用域 module 661／TYPE_CHECKING 63／函数内 42（L14）。
- calls 未证实边口径：56 条＝b4 48＋b16 2＋b1 3／b2 1／b8 1／b9 1，此前均已逐条回源为真（b4 明细在 NOTES-D-hf-calls-b4.md；其余 6 条＝别名导入／继承／私有方法）（L23）。
- 终图构成：2226 节点／3855 边＝contains 2015／imports 766／calls 737／inherits 272／depends_on 40／documents 23／configures 2（L17）。
- 结构闸复跑：TOTAL 批 17｜nodes 2226 edges 3855｜FAIL 0 WARN 14，WARN＝N4 ×12（改名后 name≠basename，预期）＋N3 ×2 行（共 7 个节点）（L10）。
- LT→finalize：LT 骨架 16 层合计 227、未归层 0（L31）；LT 工人 06:28:49 交件后主会话逐字段回源更正 12 个字段（layers 3 处＋tour 9 处，快照＋hf_lt_fix.py 留档）（L35）；finalize validate issues 0／warnings 0，knowledge-graph.json 2,206,919 B、fingerprints 227 文件@1092497a、onboard-input 282,416 B（hubs 30）（L36）。
- 收口时后续＝DOCS 工人→验收→notes_digest.py→清理归档→单元 README＋UNDERSTAND.md 行（L38）；intermediate/ 保留到 DOCS 落盘（L37）。

## 去哪查
- L1-3 文头：对象仓／HEAD／版本锚／数字口径（/tmp 快照会清空、结论已抄正文）
- L5-17 §1 步骤与读数：七步表（unify→结构闸→merge→剪枝→悬空→对源→压缩）
- L19-25 §2 边口径备注：E3／calls 假边／未证实边／复核覆盖／已知局限
- L27-31 §3 下一步（写于 merge 收口时）：LT 排程与 16 层骨架名单
- L33-38 §4 LT→finalize 收口：12 字段更正／finalize 读数／后续队列

## 何时来查
- 问「importMap 回补的边能不能直接信」→ L11-12：HF 轮 42 条全假阳性全删；与 ART 轮（37 条留 23）对照读 doc-notes-art-merge
- 复用 understand merge 链要按步骤对读数 → L5-17 七步表
- 查 huggingface_hub 图谱终态数字（节点/边/层/fingerprints）→ L17、L36
- 问「复核覆盖到什么程度」→ L24：1651 节点逐节点＋575 节点抽样

## 局限与勘误
- 复核覆盖局限（源件自记、且声明须写进该仓 README）：H1–H14 逐节点复核 1651 节点；附录后产出的 575 节点为抽样验收（22 代码＋6 文档节点逐条读整段源码，事实错 0）（L24）。
- 已知口径局限：同一全路径同名的多个定义（闭包／重复 `def _` 注册）只建首个节点；12 个 `__init__.py` 节点 name 是目录名、id 不变（L25）。
- LT 文本初版有 12 个字段被主会话回源更正（L35），非零更正交付。
