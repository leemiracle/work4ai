---
unit: card-01a-peft-align-edit-unlearn
title: 01a · PEFT／对齐／知识编辑／机器遗忘（深研卡）
type: card
source: research/01a-peft-align-edit-unlearn.md
level: 前沿
topics: [PEFT, LoRA 谱系, RLHF 对齐, GRPO, 知识编辑, 机器遗忘, 训练框架选型, EasyEdit, open-unlearning, 评测陷阱]
related: [card-01b-compress-merge-context, card-04-safety-compliance, unit-openrlhf, unit-open-unlearning, ledger-errata-formal]
---
# 模型改造四子家族（PEFT／对齐／知识编辑／机器遗忘）选型与勘误深研卡
回答「如何不重训就把已训好的模型改造成另一个模型」：改行为（PEFT）、改偏好（对齐）、改事实（编辑）、删记忆（遗忘）。给要选训练/编辑/遗忘框架的 agent 当选型字典与文献勘误源。

## 根本价值
四子家族 39 个仓横评＋36 条 arXiv 引用全部现场核实（2026-11-28），并把原清单的 8 条内容级错误钉成勘误；「编辑↔遗忘是对偶操作」的视角（同一套偏好优化机制正向写入=编辑、反向压低=遗忘）是本卡独有的组织主线。

## 关键结论
- 八个训练框架不是并列竞品而是三层：方法库（PEFT 46 tuner／TRL 7 trainer）、应用框架（LLaMA-Factory/ms-swift/Axolotl）、生态原生栈（TorchTune=PyTorch 已停维护、Tunix=JAX/TPU），Unsloth 是跨层加速引擎（L9、L102、L104）
- 对齐栈的真正分野是后端耦合矩阵：训练引擎（FSDP vs Megatron）×rollout（vLLM vs SGLang）×编排（Ray vs 单进程）——OpenRLHF/ROLL=Ray 系，verl=HybridFlow 控制器，slime=Megatron+SGLang 直连，AReaL=全异步（L10、L163-175）
- TRL 已无 PPO trainer：`trl/trl/trainer/` 只有 sft/dpo/grpo/kto/rloo/reward/distillation 七个目录；GRPO 系成事实主流（L10、L116、L300）
- 知识编辑两路线合流于 EasyEdit：`easyeditor/models/` 34 个方法目录按机制三分——参数定位改写（rome/memit/alphaedit…）、外挂记忆（serac/wise/grace…）、微调式（lora/qlora/mend…）（L213-219）
- 编辑↔遗忘对偶：EasyEdit 任务定义显式含 Knowledge erase；UNKE 做负知识；遗忘侧 NPO 自述 alignment-inspired——同一套 DPO 机制正向=编辑、反向=遗忘，差异在评测与单元（L11、L223）
- 遗忘评测六性皆有陷阱：MIA 阈值与参考模型选择敏感、同一方法不同 MIA 下结论可反转（L275）；对抗提示可从「已遗忘」模型再抽出知识（2505.17160），行为遗忘≠latent knowledge 消失（L276）；GA 类基线在 forget/utility 间塌缩（L277）
- MUSE 有官方仓 `swj0419/muse_bench`（git ls-remote 验证 HEAD=fcd6651），修正 A 阶段「无官方仓」结论；AMNESIA 论文真实存在（arXiv 2605.30599 医疗遗忘基准）但无官方 GitHub 仓（L268、L278、L302-303）
- SSD 在遗忘语境疑为清单错记/捏造的方法名：lufficc/SSD 是目标检测同名异物、open-unlearning 18 方法表无 SSD（L278、L307）
- GradDiff「AAAI 2024 原始论文」判为 A 阶段错记：四篇最相关论文经 arXiv API 逐条核实均非 AAAI，它是多论文共用的朴素基线（L253、L319）
- PEFT 载体是「行为遗忘」的捷径、也是「知识遗忘」的天花板：LoRA 旁路使删除只发生在旁路，基座 latent knowledge 未动，恰被对抗提取攻击暴露（⚡ 推断机制归属，攻击证据一手）（L311）

## 去哪查
- L1-5 头部：核实口径＋审收记录（4 处行号修正）
- L7-13 §0 结论速览：5 条决策者 30 秒速读
- L15-46 §1 问题地图：四子家族分工＋对偶论证＋与 01b/04 卡/RAG 的接口
- L48-91 全景表：39 行仓清单（slug/★/许可/推送/本地/知识源）
- L92-146 §2 PEFT：LoRA→QLoRA→AdaLoRA→LOMO 谱系＋8 框架横评＋批判＋选型与判定链
- L147-200 §3 对齐：PPO→DPO→GRPO 谱系＋算法×后端横评＋批判（AIME 刷点/异步一致性/奖励供给链）＋选型
- L201-247 §4 知识编辑：ROME/MEMIT/SERAC→EasyEdit/WISE/AlphaEdit/UNKE＋三分表＋对偶＋选型
- L248-295 §5 机器遗忘：SISA/GA/NPO/RMU 谱系＋库与基准横评＋三大评测陷阱＋选型
- L296-308 §6 与原清单的勘误（内容级 8 条，各带证据）
- L309-320 §7 开放问题与 2025-2026 趋势（agentic 全异步/steering/遗忘 meta-评测）
- L321-363 §8 引用清单：36 条全部 ✅ 现场核实 abs 页＋未核实项处置
- L364-371 §9 下一步
- L373-381 §10 〔图谱补核〕：OpenRLHF／open-unlearning／LlamaFactory 的源码级实证

## 何时来查
- 问「微调/对齐选哪个框架」→ 先读本 digest，再读 L133-146 与 L188-200 两张选型表＋判定链
- 问「知识编辑/遗忘用什么仓、评测怎么看」→ L201-295；对偶机制与「表面遗忘」陷阱先读 L223、L273-281
- 引用本族论文前查勘误 → L296-307（8 条）＋L362（DUET/GradDiff/MEMIT-Merge 出处）
- 问「PEFT 能不能当遗忘载体」→ L311（必答⑤：捷径与天花板）

## 局限与勘误
- 审收记录：主会话 2026-11-28 通过，但修正 4 处行号（Unsloth/LLaMA-Factory/EasyEdit AlphaEdit/AdaLoRA）；`easyeditor/models/`「34 个方法目录」含公共模块 core 与 *_api 变体目录，严格方法目录 31（L5）
- 经典栈时间戳勘误：LLM Foundry 归档日以 GitHub 横幅与 API 为准＝2026-10-23（原写 2026-03 系最后推送月）；TorchTune README:4 自述 "wound down in 2025"（L182、L301、L315）
- MUSE 官方仓 `swj0419/muse_bench` 实为共同一作 `jaechan-repo/muse_bench` 的 fork，论文官网指向本 fork（L268）
- Unsloth「2× faster/70% less VRAM」是厂商自报口径，benchmark 自选模型、无第三方统一横评，选型时应打 ⚠️ 当上限看（L125）
- 引用清单未核实项已由审收/补核处置：DUET 2602.19612 升 ✅、GradDiff AAAI 判错记、MEMIT-Merge 无 arXiv（正式出处 ACL 2025 Findings）（L362）
