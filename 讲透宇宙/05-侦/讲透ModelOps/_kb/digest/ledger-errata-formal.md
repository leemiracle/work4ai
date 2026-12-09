---
unit: ledger-errata-formal
title: ERRATA-FORMAL · 形式勘误（阶段 A′ 产出）
type: ledger
source: ERRATA-FORMAL.md
level: 工程
topics: [形式勘误账, 改名仓 RENAMED, stale_2y 停更标注, 更新状态列核实, 论文 ID 一手核实, flags 计数对照, NOASSERTION 三态口径]
related: [doc-00-overview, audit-license, card-01a-peft-align-edit-unlearn, card-02-mapping-family]
---
# 原清单 314 条的九类形式错误勘误账（重复／改名／停更／声明失实等），每条给证据
对另一 AI 的模型操作汇编（原清单 314 条）做纯形式层勘误的账本，带 F／F2／F3 三轮事后修正。要查本线 catalog 里某仓的 slug／活跃度判读／许可口径为什么这样记，从这里进。

## 根本价值
解决「二手清单的元数据哪些能信」：每条勘误挂证据（catalog flags、GitHub API 字段、git ls-remote、arXiv abs 一手），计数随补录链路滚动更新而非一次定稿；修正过程本身也记账——复核改数与「不下归因」的克制口径都留在账里。

## 关键结论
- 范围：只纠原清单本身的形式错误，归类争议、方法好坏一概不写、归 C 阶段研究卡（L3）；数据来源＝resolved-final.tsv（315 行）＋catalog.tsv（19 列）＋`_raw/{arxiv,a2}/` 原始响应（L4）。
- 去重：同 slug 多次出现 14 组（L7）；原清单 315 行 → 去重 299 条目（252 slug＋47 无 slug）（L28）。
- 改名仓 19 行（L45），证据＝GitHub core API full_name 301 链＋note renamed_from=（2026-11-27 核）（L47）；captum/opacus/flower/botorch 4 行在 work4ai 有旧名单元、catalog 标 EXISTS_OLD（L71）。
- 停更 68 行（pushed_at 早于 2024-11-27）族分布 A 改造 32／M Mapping 14／B 理解 6／C 安全 10／D 管理 4／E 部署 2（L99）；论文配套仓停更≠失效，仅形式标注（L103）。
- hints 纠错：主会话凭知识写的 hints 候选与检索终 slug 对照 41 行全部不一致（L107），分三类＝拼写/owner 记错 17（L109）／同名异物或 404 6（L110）／无候选纯检索补出 18（L111）。
- 更新状态列核实：声明行 203、可对照 202（L137）；含「2026-11」的 70 行判 ✅63／⚠️2／❌5（L138）——主会话复核把工人初稿 71/✅64 改准（差 1 行无法复现）（L139）；❌5＝SparseML/Deepchecks/pyvene/PyRIT/Magpie，声明 11 月活跃但停更≥6 个月或已归档（L141-149）。
- 版本声明走 ls-remote 镜像、0 API 配额（L153）：llama.cpp v1.1.0 为最大标签，但「26 日」精确日无法独立证实（L155）；Langfuse 最大 v4.88.0，v4 前缀标签行 131 个里严格三段式 98 个（L156）。
- 论文 ID 一手核实（mapping 六支线 4 个）：4/4 全部真实且指向正确论文、无一捏造（L163、L174）；2505.22697 标题不含 TransFusion、原清单用的是方法别名（L170）。
- 计数滚动：F 批改判 3 行＋清单外新增 9 仓（L178），catalog 299→308（L184）、非空 slug 252→262（L185）；F2 把 Magpie 两行并一行后 308→307（L222、L232）。
- F3 许可三态：license.spdx_id＝SPDX id／NOASSERTION（有许可文件未归类）／null，曾把 NOASSERTION 折叠成 none 致两套口径（L246）；修正 19 slug 合计 22 行还原 NOASSERTION（L248）、no_license 74→55（L260）；深研卡「license=none」涉及该 19 仓的应读作 NOASSERTION（L266）。
- 悬案复查 4 件一手复核、两表与 catalog.tsv 未改动（L270）：onnxruntime 远端不可达原因仍未证实（L274）且不下归因结论（L281）；GradDiff 没有单一原始论文（L275）；LLM Foundry 归档日期是 2026-10-23 不是 2026-03（L276）；muse_bench 是共同一作间 fork、官方入口就是已入表的 swj0419/muse_bench、不改表（L277）。
- 过程教训：WebSearch 摘要会被引导性提问带偏，文献归属只认 arXiv abs／API 一手（L284）。

## 去哪查
- L1-5 文头：范围声明／数据来源
- L7-29 §1 重复条目：14 组对照表＋去重后计数
- L30-44 §2-§3 泛称与商业：22 条无 slug／6 条商业
- L45-72 §4 改名仓：19 行旧 slug→现 slug 表＋EXISTS_OLD 4 行
- L73-104 §5-§6 归档与停更：17 行／68 行全表＋族分布
- L105-112 §7 仓名线索纠错：41 行三类
- L113-132 §8 未解析条目：15 行（MUSE/MorphNet 等）
- L133-152 §9 更新状态列核实：203 条声明＋❌5/⚠️2 明细
- L153-162 版本与数字声明：ls-remote 三条＋计数口径
- L163-175 §10 论文 ID 一手核实：4 个对照表
- L176-217 §11-11.2 计数变更与逐行变更：补录引言＋flags 对照＋改判/新增表＋勘误两则
- L218-243 §11.3 F2 验收修正：5 处修正＋重跑计数
- L244-267 §11.4 F3 许可列口径修正：三态口径＋读数说明
- L268-284 §11.5 悬案复查：4 件一手复核＋读法与保留

## 何时来查
- 问「某仓 slug 为什么与直觉不同／是不是改名了」→ 读 L45-72 改名表，再看 L105-112 hints 纠错
- 问「原清单说某仓 2026-11 活跃，可信吗」→ L138-151 的 ✅/⚠️/❌ 判读
- 问「catalog 许可列为什么有 none 与 NOASSERTION 两种」→ L244-267，再转 audit-license
- 引用本线仓数／slug 数 → 以 L229-240（F2 后）与 L252-264（F3 后）最新表为准

## 局限与勘误
- 自声明不做内容评判（L3）；非 11 月声明的 133 条不逐行核（L138）。
- llama.cpp「26 日」精确日无法独立证实（L155）；「651 篇论文」是仓自述口径、非独立计数，本机粗计 688 口径不同（L161）。
- onnxruntime「全站不可见」与「区域性屏蔽」无法区分、不下归因（L281）；GradDiff 四篇「用了梯度差目标」属背景知识、摘要不可证（L282）。
- F3 读数说明末句由主会话验收时收紧（L266）；悬案四件就地更正落在 00-overview／01a 卡／LICENSE-AUDIT（L270）。
