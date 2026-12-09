---
unit: doc-taskbook-gate-addendum
title: D 阶段批分析任务书附录：摘要质量闸
type: doc
source: TASKBOOK-D-GATE-ADDENDUM.md
level: 工程
topics: [摘要质量闸, summary_gate.py, 锚点表, calls 边自检, allow 表, 同名定义盲区, 未建清单对账, 只读体检]
related: [doc-proposal-d-queue, doc-notes-art-merge, doc-notes-hf-merge, unit-art, unit-huggingface-hub]
---
# understand 批产工人的质量闸附录：摘要怎么写、锚点表怎么交、三道机器闸各查什么
2026-11-29 起对所有批分析／复核工人适用的任务书附录，补「结构闸查不到摘要真假」的缺口。复用这条流水线时按 §1 写法规矩 → §2 锚点表 → §3 摘要闸 summary_gate.py（每片落盘前）→ §5 calls 边自检 calls_check.py（每批落盘前）→ §4 回执 → §7／§8 两个增补闸 → §6 主会话只读体检 的顺序读。

## 根本价值
解决「结构闸全绿但摘要大面积失真」：起因是 ART b1 part-2 的 40 个节点里 19 条摘要写错、HF b1/b4 行号差 2–50、异常类名写错、API 名写反、摘要断尾，而 verify_batches／py_symbol_coverage／imports_truth 三件套对此全盲（L3）。本件把「看过源码」变成可机检的锚点凭证＋三道闸＋两个事后增补，并诚实写明闸自身的盲区。

## 关键结论
- 硬规矩第一条是根本：摘要写之前把节点 lineRange 连真实行号打印出来看着写，行锚／函数名／异常类名／参数名一律照打印抄（L7）；机械闸只是兜底——抓得住名字不在仓里、行锚对不上，抓不住「用常见词把行为写错」（predict_proba 写成 predict）（L58）。
- 锚点表每片必交：每个带 summary 的节点给 `[行号,"字面子串"]` 条目，class/function ≥2 条、file ≥1 条、行号落在 lineRange 内（L25、L27）；锚点是「你确实看过这几行」的凭证（L28）。0 字节文件例外：不建锚点条目、摘要不引行号，规模 ART 33／HF 4／LlamaFactory 31（L26）。
- 摘要闸 summary_gate.py 每片落盘前必跑，末行固定 `GATE result=PASS|FAIL`、FAIL>0 退出码 1（L40）；FAIL 级五类＝IDENT_NOT_IN_REPO／LREF_MISS·LREF_OOB／RANGE_OOB·RANGE_INV／ANCHOR_MISSING·ANCHOR_BAD（L44-47），WARN 级含 ACRONYM_NOT_IN_REPO、NO_LINE_ANCHOR、LREF_NEAR 等（L48-54）。
- allow 表只登记仓外专名、一条一个理由；把写错的 API 名或「仓里没有却被说成仓内实现」的词登记进去属蒙混，主会话逐条抽验（L56）。
- calls 边自检起因：HF 入图前 63 条未证实 calls 边里 7 条假边——被调名字在源文件出现过，但调用方是同仓别的函数；已收官 9 仓终图另有 12 条同类假边（集中 interpret／bitsandbytes）（L66）。真边五形态＝装饰器／实例化／别名导入／子类名调父类方法／实例方法调用（L76）。
- 「未证实≠存疑」钉版：HF 批 4 的 48 条未证实边逐条回源全是真边（42 子类名调父类＋5 实例方法＋1 实例化后调用）；拿不准的边留着写进回执由主会话定；判读正则别用「名字前不能是点」，子类名调父类恰恰带点（L77）。
- 覆盖闸的同名定义盲区：同全路径多个同名定义只要有一个节点就算「已建」——bitsandbytes 7 个后端文件 66 个 `def _` 注册实现只有 7 个节点、interpret 50 个同名闭包只建首个（L88）；处置＝全路径相同且 ≥10 行的定义 ≥2 个时只建一个节点、摘要末尾写「同名共 N 个」与其余行段（L90）。
- 「未建」清单要对账：file/class 摘要里列的「未建小符号」不得与所有分片已建节点名集合相交，只写真没建的并写清原因，拿不准就不写「未建」二字（L98、L102）；起因＝HF b4 part-3 一处列 9 个其中 8 个其实已建（L96）。
- 工具参数两套别混：calls_check 等用 `--repo`，结构闸两件（verify_batches／py_symbol_coverage）是位置参数，带错 `--repo` 不报未知参数而是退出码 2 只打印用法——判读先看退出码再找 TOTAL 行（L84）。
- 只读体检四件（linerange_check／overload_stub_check／file_prefix_audit／symbol_gap_pool）主会话验收时跑、工人不必（L82）；HF 首跑行段 1999 个全对、桩 0、前缀离群 0、该建未建 0（L82）。

## 去哪查
- L1-3 文头：起因与结构闸盲区声明
- L5-11 §1 写摘要的硬规矩：五条
- L13-28 §2 锚点表：格式＋0 字节文件例外
- L30-58 §3 机械闸：命令＋flag 处置表＋allow 表＋闸的盲区
- L60-62 §4 回执必含内容
- L64-78 §5 calls 边自检：假边形态＋真边五形态＋正则坑
- L80-84 §6 只读体检：四件工具＋参数两套口径
- L86-92 §7 同名定义：盲区＋处置＋已知实例
- L94-103 §8 「未建」清单对账：命令与口径

## 何时来查
- 要派 understand 批产／复核工人 → 本件整份进任务书，按文首顺序读
- 问「summary_gate 报某 flag 怎么处置」→ L42-54 处置表
- 判读 calls_check 的未证实边 → L74-78 分支处置与真边五形态
- 问「结构闸为什么全绿摘要还是错」→ L3 起因＋L58 盲区声明

## 局限与勘误
- 源件自声明机械闸盲区：查不出「用常见词把行为写错」，靠第 1 条规矩兜底（L58）。
- 已收官 9 仓终图存在 12 条同类假 calls 边（集中 interpret／bitsandbytes），是加 §5 时发现的存量（L66）。
- §7 已知实例为主会话预扫快照、供工人核对非全量（L92）；0 字节文件规模计数（33/4/31）为当时盘点（L26）。
