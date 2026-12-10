---
unit: card-p8-minimind-deepdive
title: P8 MiniMind 源码级详解卡
type: card
source: projects/p8-minimind-deepdive.md
level: 工程
topics: [MiniMind, 从零训练 LLM, Agentic RL, GRPO/CISPO, 可验证奖励 RLVR, loss mask, 训推分离 rollout, 教学代码库, 贴文核实, 对齐税]
related: [card-p9-minimind-panorama, doc-agent-methodology]
---
# MiniMind 训练基座源码级详解＋65 条贴文核实账本
中文 LLM 教学库 MiniMind 源码级深读：结构／数据／训练链路／四 RL 算法／Agentic RL／评测＋贴文核实账本。给要逐行读「多轮工具 RL 最小实现」或核实 MiniMind 说法的 agent 当导航。三判断：当框架用不合适、借模块合适、学习价值极高（L322）。

## 根本价值
解决「想逐行读一个多轮工具 RL 端到端实现」。独特之处是**源码级核实密度**：一切锚到本仓文件行号，贴文只作待核实条目不作证据（L37）；README 口径与源码逐处对撞，抓出文档漂移（DPO ref 缓存说法与源码不符，L120）与「约 10 个工具」类数字失真（L110）。

## 关键结论
- 定位钉版：MiniMind 不是 agent harness，而是把「中文 LLM 从零训练全链路（tokenizer→pretrain→SFT→蒸馏→LoRA→DPO/PPO/GRPO/CISPO→Agentic RL）」压到单卡 3090、2 小时、3 元成本的教学库；train_agent.py 是全仓唯一「多轮工具环境+RL」实现（L3）。
- 版本口径：主仓 HEAD 96de892（2026-11-26）、71,389 stars（L11、L15）；minimind-v/-o 都停在 2026-10-27 `[fix] port main fixes`，滞后约一个月（L12-13、L212）；实证代差只有 warmup off-by-one 一处（L218）。
- 极端自研：单人维护、全仓仅 22 个 .py，模型/数据集/训练循环/RL/rollout 全手写不依赖训练框架（trl 残留但零 import、peft 注释）（L41）。
- 「对齐 Qwen3」最硬证据：convert_model.py 默认导出直接构造 Qwen3ForCausalLM 官方类加载 state_dict——同一份权重可被官方类直接吃下（L54）；MoE top-1 用 straight-through `top1 - top1.detach() + 1.0`，前向恒 1.0、梯度直通门控（L65）。
- 「模板即 mask」：SFT label 在渲染后 token 流里扫 bos_id..eos_id 区间，只有 assistant 段计入 label（L85）；「模板即开关」：open_thinking 决定留 `<think>` 开口还是预填空段，开关在模板层（L104）；agent RL 时 thinking_ratio=0.1 即 90% 轨迹不思考——工具×思考同开不稳定（L106）。
- Agentic RL 奖励是**互斥双分支**而非 README 公式的五项相加（L160）：RM 分仅在无 tool_call 分支（L163）、GT 命中分（2.5×len(verified)/len(gt)，最高单项）仅有 tool_call 分支（L164）——两者永不同时出现在一条轨迹（L166）。
- marker 技巧解决环境 token 的 credit 边界：assistant 尾插唯一标记后重渲染模板 diff 出观测段，工具回包 token 以 mask=0 拼进上下文——「上下文里有它们，loss 里没有」（L156）。
- 训推分离最小抽象：RolloutEngine ABC 两方法＋torch/SGLang 两实现（L174-175）；SGLang 权重同步走磁盘文件（/update_weights_from_disk）而非 NCCL（L176）；rollout 是两层串行 for 的同步模式、无异步 buffer（L178）。
- 评测口径：agent（CISPO）17/20=85% vs full_sft 12/20=60%，但样本仅 20、测试集未随仓发布、无多种子（L186）；0.06B 客观分长期在随机线附近、「本质上没有信息量」（L192）；RL 后事实问答稳定性下降即「对齐税」，作者注明所有后训练模型共性（L188）。
- 贴文账本 65 条：✅56 · ⚠️9 · ❌0 · ❓0（L292）；Top 勘误＝「约 10 个模拟工具」与源码不符（训练 6 个/评测 8 个且 mock 语义不一致）（L296）、CISPO 非独立脚本是 train_grpo.py 的 loss_type 且默认即 cispo（L297）。

## 去哪查
- L1-3 文首定位
- L5-37 §0 版本口径：三仓 HEAD/星标、判定图例、短名映射
- L39-54 §1 项目画像与模型家族表
- L56-68 §2 模型结构：RMSNorm/YaRN/GQA+QK-Norm/SwiGLU/MoE/手写 generate
- L70-87 §3 数据体系：tokenizer、六数据集表、loss mask
- L89-98 §4 训练链路上半段：pretrain/SFT/蒸馏/手写 LoRA
- L100-110 §5 工具调用与自适应思考：chat_template、工具口径勘误
- L112-125 §6 RL 四算法与奖励模型
- L127-182 §7 Agentic RL（重点）：工具环境/轨迹采样/奖励双分支/信用分配/训推分离
- L184-194 §8 评测：85%/60%、对齐税、lm-eval、YaRN
- L196-208 §9 交付物：权重命名、三推理入口、GGUF/MNN
- L210-218 §10 扩展仓 minimind-v/-o
- L220-299 §11 贴文核实账本：65 条表＋Top 5 勘误
- L301-322 §12 D1-D14 定位表＋三判断
- L324-341 §13 方法论启示：可迁移机制/反模式/局限/未覆盖
- L343-356 验收记录

## 何时来查
- 问「多轮工具 RL 的环境 token 怎么不进 loss／奖励怎么设计」→ 本 digest 后读 L127-182、L327-328
- 问「DPO/PPO/GRPO/CISPO 在小模型上的差异」→ L112-125
- 问「贴文关于 MiniMind 的说法真假」→ L220-299
- 问「能否当 agent 框架用、能借什么」→ L301-322

## 局限与勘误
- 卡自身验收（L343-356）：173 键 0 坏、约 150 处锚逐条对读；主会话 5 项更正已就地改写（attention `.float()` 方向记反、tool 对齐分「封顶」误写、DPO 超参出处错挂 README 等）。
- 未覆盖（L341）：README_en 未逐行核、minimind-o model_omni.py 仅读前 150 行、权重存在性未联网验、实机推理未跑。
- 内容局限（L339）：训练环境是静态字典（时间恒 2025-03-07），学到的工具使用是格式流程非真实 API 能力；轨迹级均匀 credit 长轨迹会稀释信号；同步 rollout 批量吞吐不可用。
