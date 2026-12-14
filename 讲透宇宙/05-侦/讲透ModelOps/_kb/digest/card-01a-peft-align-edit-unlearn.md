---
unit: card-01a-peft-align-edit-unlearn
title: 01a · PEFT／对齐／知识编辑／机器遗忘（深研卡）
type: card
source: research/01a-peft-align-edit-unlearn.md
level: 前沿
topics: [PEFT, LoRA 谱系, RLHF 对齐, GRPO, 知识编辑, 机器遗忘, 训练框架选型, EasyEdit, open-unlearning, 评测陷阱]
related: [card-01b-compress-merge-context, card-04-safety-compliance, unit-openrlhf, unit-open-unlearning, unit-trl, unit-peft, unit-verl, ledger-errata-formal]
---
# 模型改造四子家族（PEFT／对齐／知识编辑／机器遗忘）选型与勘误深研卡
回答「如何不重训就把已训模型改造成另一个模型」：改行为（PEFT）、改偏好（对齐）、改事实（编辑）、删记忆（遗忘），当选型字典与文献勘误源。

## 根本价值
四子家族 39 仓横评＋36 条 arXiv 引用全部现场核实（2026-11-28），8 条原清单内容级错误钉成勘误；「编辑↔遗忘是对偶操作」的视角是本卡独有的组织主线。

## 关键结论
- 八个训练框架是三层不是并列竞品：方法库（PEFT 46 tuner／TRL 7 trainer）、应用框架（LLaMA-Factory/ms-swift/Axolotl）、生态原生栈（TorchTune 停更、Tunix=JAX/TPU），Unsloth 是跨层加速引擎（L9、L102、L104）
- 对齐栈分野＝后端耦合矩阵：训练引擎（FSDP/Megatron）×rollout（vLLM/SGLang）×编排（Ray/单进程）——OpenRLHF/ROLL=Ray 系、verl=HybridFlow、slime=Megatron+SGLang、AReaL=全异步（L10、L163-175）
- TRL 已无 PPO trainer：`trl/trl/trainer/` 只有 sft/dpo/grpo/kto/rloo/reward/distillation 七个目录；GRPO 成事实主流（L10、L116、L300）
- 知识编辑两路线合流于 EasyEdit：`easyeditor/models/` 34 个方法目录按机制三分：参数定位／外挂记忆／微调式（L213-219）
- 编辑↔遗忘对偶：EasyEdit 任务定义显式含 Knowledge erase；UNKE 做负知识；NPO 自述 alignment-inspired——DPO 机制正向=编辑、反向=遗忘（L11、L223）
- EasyEdit 图谱补核（L382）：`ALG_DICT`（`alg_dict.py:31`）27 条分派到 apply_*_to_model 或 Executor 方法；五个专用编辑器不继承 BaseEditor；`hparams/TRAINING/KE/` 有 3 份配置但 `ALG_TRAIN_DICT` 没有 KE；不可 pip 安装、无 CLI
- 遗忘评测陷阱：MIA 阈值/参考模型敏感、同一方法不同 MIA 结论可反转（L275）；对抗提示可从「已遗忘」模型再抽知识（2505.17160）、行为遗忘≠latent knowledge 消失（L276）
- MUSE 有官方仓 `swj0419/muse_bench`（共同一作 fork、修正旧判）；AMNESIA 论文真实（arXiv 2605.30599）但无官方仓（L268、L278、L302-303）
- SSD 疑为错记/捏造：lufficc/SSD 是目标检测同名异物、open-unlearning 18 方法表无 SSD（L278、L307）
- GradDiff「AAAI 2024 原始论文」判为错记：arXiv 核实均非 AAAI、是多论文共用的朴素基线（L253、L319）
- PEFT 载体是「行为遗忘」的捷径、也是「知识遗忘」的天花板：LoRA 旁路删除不动基座 latent knowledge，恰被对抗提取攻击暴露（⚡ 推断机制归属，攻击证据一手）（L311）
- trl 图谱补核（L384）：§3 工具谱系＝「七条稳定训练线＋21 实验子包」双轨、稳定线与 CLI 七个子命令一一对应，新方法先在 experimental 孵化；坑＝GKD 默认配置被 `DistillationTrainer` 覆盖、教师上 server 两路径静默风险、vLLM 窗外只告警；选型＝「后训练库」默认落点、实验区 trainer 逐个核维护（L384）
- peft 图谱补核（L386）：45 算法子包按继承三分（38 BaseTuner＋6 BasePromptEncoder＋1 nn.Module）；量化后端两代——LoRA 走 9 件 `dispatch_*` 桥、新架构方法走统一 `QuantizationBackend` 协议；坑＝`_cpt_forward` 硬编码 default 适配器名、waveft 74 配置 vs 24 实现失配且 `waverec2d.py:4` 为 EUPL 非 Apache、`ia3` 不查 merge 布尔致量化 unload 抛异常；选型＝PEFT 是微调适配器默认基座，长尾方法先核配置默认值与许可（L386）
- verl 图谱补核（L388）：RL 训练侧＝「三张注册表＋一条 V1 主线」（引擎四元组／rollout 字符串／权重同步各一张；V0 `RayPPOTrainer` 已移除）；坑＝`delta_checkpoint_engine.py:710` 与 `:240` 同注册 `"delta_sharded"`、CUDA 被昇腾版静默覆盖；选型＝大规模 RL 训练「注册表驱动」默认落点、用 `delta_sharded` 前先核撞键（L388）

## 去哪查
- L1-5 头部：核实口径＋审收记录
- L7-13 §0 结论速览
- L15-46 §1 问题地图：分工＋对偶论证
- L48-91 全景表：39 行仓清单
- L92-146 §2 PEFT：谱系＋横评＋选型
- L147-200 §3 对齐：横评＋批判＋选型
- L201-247 §4 知识编辑
- L248-295 §5 机器遗忘：方法＋三大陷阱＋选型
- L296-308 §6 与原清单的勘误（8 条）
- L309-320 §7 开放问题与趋势
- L321-363 §8 引用清单
- L364-371 §9 下一步
- L373-389 §10 〔图谱补核〕：OpenRLHF／open-unlearning／LlamaFactory／EasyEdit／trl／peft／verl 源码级实证；verl＝三注册表＋V1 主线、撞键坑（L388-389）

## 何时来查
- 问「微调/对齐选哪个框架」→ L133-146 与 L188-200 选型表
- 问「知识编辑/遗忘用什么仓、评测怎么看」→ L201-295；「表面遗忘」陷阱先读 L273-281；EasyEdit／trl／peft／verl 源码补核 L382、L384、L386、L388
- 引用本族论文前查勘误 → L296-307（8 条）＋L362
- 问「PEFT 能不能当遗忘载体」→ L311

## 局限与勘误
- 审收：主会话 2026-11-28 通过、修正 4 处行号；「34 个方法目录」含公共模块与 *_api 变体，严格 31（L5）
- 时间戳勘误：LLM Foundry 归档日＝2026-10-23；TorchTune 自述 2025 停更（L182、L301、L315）
- Unsloth「2× faster/70% less VRAM」是厂商自报、无第三方横评，当 ⚠️ 看（L125）
- DUET 2602.19612 升 ✅、MEMIT-Merge 正式出处 ACL 2025 Findings（L362）
