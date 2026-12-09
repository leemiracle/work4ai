---
unit: audit-license
title: 许可审计 · catalog license 列的三态与逐仓实况
type: audit
source: research/LICENSE-AUDIT.md
level: 工程
topics: [许可审计, SPDX, NOASSERTION, GitHub API 口径, AGPL, BSL 源码可得, Elastic License, CC BY-NC, 社区许可, 合规红线]
related: [doc-00-overview, ledger-errata-formal, card-06-deploy-acquire, card-05-automation-management]
---
# catalog license 列三态审计（41 行逐仓实况＋合规红线 14 行）
主会话 2026-11-28 零 API 调用独立核对：`catalog.tsv` 的 license 列把「未归类」折叠成「无许可」的口径事故，逐仓还原 41 行真实许可。给要引用任何仓许可、或判断能否商用的 agent 当第一查。

## 根本价值
回答「license=none／NOASSERTION 到底是什么许可」：GitHub API `license.spdx_id` 有三态（标准 id／NOASSERTION＝有文件未归类／null＝未检出），F3 前 `resolve.py:180-181` 把后两态折叠成 none（L9）；41 行逐仓给出仓根 LICENSE 原文实况与行锚（L26-93）；按仓内原文重算 262 行＝宽松 234（89%）／非宽松 11／无许可文件 17（L11）。

## 关键结论
- 37 个 none 的真实构成＝19 行被折叠的 NOASSERTION（本地 19/19 有 LICENSE 文件）＋15 行 API null（本地 15/15 无）＋3 行没有 /repos 响应记录（onnxruntime／otfusion／MergeLM）（L10）；「无许可」被高估一倍——真无许可文件的是 17 行不是 37（L11）。
- 四分法读数：**宽松**＝标准 SPDX 221 行（Apache-2.0 114／MIT 95／BSD 两式 7／CC-BY-4.0 1，L18）＋折叠 19 行中 13 个宽松（L54），合计 234/262≈89%；**非宽松**（copyleft）11 行——deepchecks=AGPL-3.0＋API 已归类 GPL-3.0×2／LGPL-3.0×2 等在列（L11、L12）；**附条件／例外**＝合规要单独看的 ★ 14 行（L12）；**无许可文件**＝17 行（L11），其中 neptune-client 在 `pyproject.toml:39` 声明 Apache-2.0（L21、L76）。
- 合规红线 14 行（★，L12）：非商用 2（stylegan2 NVIDIA-NC、StyleMapGAN CC BY-NC）；源码可得 3（lakeFS、alibi＝BSL 1.1、phoenix＝Elastic License 2.0）；copyleft 5（deepchecks AGPL-3.0 等）；社区许可 1（PurpleLlama＝Llama 3.2 Community License）；主体宽松但有例外 3（RobustBench 部分模型权重、litellm `enterprise/`、langfuse `ee/`）。其中 deepchecks／StyleMapGAN／alibi／PurpleLlama 四条此前无任何卡片记录（L12）。
- 读数规则：NOASSERTION＝有许可文件但归不成单一 SPDX（混合／双重／附加条款），不等于没有许可；引用任何仓的许可前以仓内 LICENSE 原文为准（L97）；无 slug 的 45 行挂 no_license 是「没有仓」而非「没有许可」，读数时排除（L24）。
- 已做 F3 修复（fixer glm-5.3）：去掉折叠、19 slug（22 行）还原 NOASSERTION、重跑两脚本；预期重跑后 none 37→18、NOASSERTION 4→23、no_license 标记 74→55（L98）；各卡里「license=none」表述是 F3 前列口径、仓内实况陈述不受影响（L100）。
- 方法教训：元数据空值要问是哪种空（本例 none 混三种状态）；粗关键词分类器 41 行错 4 行（BSL 含 "Change License: Apache" 被判 Apache、deepchecks 判 GPL、TensorRT-LLM 判 MIT）——许可判定必须读到条款首行（L101）。

## 去哪查
- L1-5 头部：起因（五个明显有许可的仓记成 none）＋适用范围（262 slug 行中 41 行入审）
- L7-12 §0 结论：4 条（三态／37 构成／重算分布／红线 14 行）
- L14-24 §1 三态对照表：API 返回×slug 行数×本地文件×catalog 前后
- L30-54 §2-A 被折叠 19 行：逐仓实况＋证据锚；★ 8 行在此（litellm L36／langfuse L37／RobustBench L45／phoenix L47／lakeFS L48／alibi L49／deepchecks L50／stylegan2 L51／PurpleLlama L52）
- L56-63 §2-B 未折叠 4 行：含 StyleMapGAN CC BY-NC（L63）
- L65-83 §2-C API null 15 行：克隆实况＋元数据声明列
- L85-93 §2-D 无 /repos 响应 3 行：onnxruntime 有 MIT（L91）；L93 行号口径注（slug vs 行）
- L95-101 §3 读数与处置：F3 改动／不做边界（人工判定不回写 SPDX，L99）／方法教训

## 何时来查
- 问「某仓 license=none／NOASSERTION 实际什么许可」→ 先按 slug 查 L30-93 四张表，读法见 L97
- 问「哪些仓不能商用／有合规红线」→ L12 ＋ §2 ★ 行（L36-52、L63）
- 问「262 行宽松／严格分布、'80% Apache+MIT' 怎么读」→ L11、L18
- 问「catalog 计数 F3 前后口径」→ L98、L100（细节见 ledger-errata-formal）

## 局限与勘误
- 审计零 API 调用，证据三类：归档原始响应／本地仓根 LICENSE 原文／打包元数据（L3）。
- 软链仓本地 HEAD 可能早于 API 读数日（phoenix 05-28、Megatron-LM 09-07），其间许可变更读不到——本审计未发现此情形，但口径已写明（L101）。
- H2O 仅 README 徽章写 MIT、仓内无 LICENSE 文件（L72）；muse_bench 上游身份系 11-28 已核（共同一作 fork、论文官网指向本 fork，L82）。
- §2 人工判定不回写成 SPDX id（避免混口径），§2-C/D 18 行保持 none（L99）。
