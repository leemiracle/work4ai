---
unit: card-01b-compress-merge-context
title: 01b · 压缩与合并：量化／剪枝／蒸馏／低秩／合并／上下文扩展（深研卡）
type: card
source: research/01b-compress-merge-context.md
level: 进阶
topics: [模型压缩, 量化 PTQ, 模型合并, mergekit, 剪枝与稀疏, 知识蒸馏, 低秩压缩, 上下文扩展, GGUF, 压缩选型]
related: [card-01a-peft-align-edit-unlearn, card-02-mapping-family, card-06-deploy-acquire, unit-mergekit, unit-bitsandbytes]
---
# 压缩与合并六子家族（merge/quant/prune/distill/lowrank/context）选型与勘误深研卡
回答「不重训怎么改变模型的体积、速度、能力构成或上下文容量」。52 仓分六个子家族横评＋40 条 arXiv 引用 abs 页核实（2026-11-28），给要压缩/合并模型的 agent 当选型字典与归类勘误源。

## 根本价值
把原清单平铺的 52 行重组成三层量化切分、稀疏三形态、蒸馏归类核查等结构结论；蒸馏子家族「四行三行归类错位、独立 KD 工具箱客观缺位但框架内蒸馏件不缺」的正面回答是本卡独有的高密度勘误区。

## 关键结论
- 量化生态三层切分成立且各层正交：算法层（GPTQ/AWQ/SmoothQuant/AQLM/QuIP#/HQQ/EETQ/AutoRound）只产量化权重+缩放参数；运行时内核层（bitsandbytes/llm-compressor/TorchAO/AutoGPTQ/AutoAWQ）；交换格式层（GGUF/llama.cpp）——选型第一问不是「哪个算法」而是「部署到哪个运行时」（L9、L154-162）
- 合并谱系＝任务向量空间的一路去噪：Soup→Task Arithmetic→TIES→DARE，mergekit 统一成 YAML 方法枚举；与 02 卡 Mapping 族的界＝merge 处理同基座同构检查点、mapping 处理跨初始化/跨架构（L10、L108-117）
- 蒸馏子族四行里三行归类错位：distilabel 是合成数据/AI feedback 平台、Distil-Whisper/DistilBERT 是模型产物非方法；清单内无以 KD 为主业的独立工具箱（torchao 全仓 grep distill 零命中），方法级 KD 散在框架内——LMOps 的 MiniLLM、llm-compressor 的 QAD modifier、TRL experimental 的 MiniLLMTrainer/gkd（审收修正）（L11、L280-299）
- 稀疏三形态与硬件落差：非结构化 50% 剪枝在稠密 GPU 上零加速（只省盘不省时）；2:4 有 Ampere+ sparse tensor core 背书但 PTQ 式产出精度损失大，torchao 以 PAT 约束式接口支持；结构化通道/头剪枝唯一真加速但必须配恢复训练（L12、L254-258）
- 压缩可组合但顺序敏感：SVD-LLM 内置 svdllm_gptq.sh（先白化 SVD 再 GPTQ）是低秩→量化组合一手实证（L13、L339）；合并必须全精度/反量化域做，GGUF 与 GPTQ checkpoint 互不兼容（L202）；Sheared LLaMA 二阶段是继续预训练非蒸馏（L13、L234、L425）
- 量化工程栈收敛：AutoGPTQ/AutoAWQ 双双归档后，活跃维护的 PTQ 封装事实收敛到 llm-compressor/TorchAO/auto-round 三家（L197、L437）
- 非结构化剪枝的 2026 工程现实是「已死路线+学术存量」（⚡）：Neural Magic 2025-01 被 Red Hat 收购后，DeepSparse/SparseML/SparseZoo/Sparsify 于 2025-06-02 同批弃用（L256）
- Position Interpolation 官方无仓：Meta 从未发布 PI 代码，事实实现是 HF transformers `rope_scaling="linear"`，docstring 署名 Reddit 用户 /u/kaiokendev（L373、L427）
- DARE 易引错两处：会议是 ICML 2024 非 2023；arXiv ID 是 2311.03099，常被误引的 2311.03054 实为 AnyText（L428）

## 去哪查
- L1-5 头部：核实口径＋审收记录
- L7-13 §0 结论速览：5 条
- L15-45 §1 问题地图：六子家族「操作对象」坐标系＋与 01a/02/06 卡的接口
- L47-103 全景表：52 行仓清单（slug/★/许可/推送/本地/知识源）
- L104-148 §2 合并：谱系直线＋六仓横评（mergekit 唯一「工具」）＋批判＋选型
- L150-219 §3 量化：三层切分＋算法谱系＋横评＋失效模式＋选型
- L221-270 §4 剪枝：两线谱系＋三形态硬件落差（必答③）＋选型
- L272-325 §5 蒸馏：逐行归类核查＋「KD 工具箱缺位」正面回答＋选型
- L327-363 §6 低秩：LoRA（增）vs SVD 压缩（减）＋低秩×量化关系（必答⑤）
- L365-413 §7 上下文：位置编码/内核/MoE 三线分层（必答⑥）＋选型
- L415-430 §8 与原清单的勘误（内容级 12 条，各带证据）
- L432-440 §9 开放问题与 2025-2026 趋势
- L442-493 §10 引用清单：40 条 arXiv abs 核实＋3 条 URL 类
- L495-511 §11 下一步
- L513-518 §12 〔图谱补核〕：mergekit／bitsandbytes 的源码级实证

## 何时来查
- 问「量化选哪个仓/什么格式」→ 先读本 digest，再读 L154-162 三层切分＋L208-219 选型表
- 问「模型怎么合并、mergekit 能干什么」→ L104-148；跨架构缝合去 02 卡（L117 划界）
- 问「蒸馏/KD 有什么工具」→ L272-325（归类核查＋框架内蒸馏件清单）
- 引用本族论文/仓前查勘误 → L415-430（12 条：SmoothQuant 归属/MQBench 定性/PI 无仓/DARE ID 等）

## 局限与勘误
- 审收记录：主会话 2026-11-28 通过，内容级修正 6 处（TRL experimental 蒸馏件实存/llm-compressor 有 QAD/Distil-Whisper 分布外/Model Soups 最佳论文已删/KD 缺位收紧/PI 补锚）＋行号修正 3 处；升级 2 处（pytorch/ao BSD-3-Clause、Neural Magic 被 Red Hat 收购，⚡→✅）（L5）
- Model Soups「ICML 2022 最佳论文」经审收复抓 icml.cc 奖项页无该文，已删（L110）
- YaRN 的 ICLR 2024 OpenReview 版 ⚠️ 未能独立核实（验证页拦截，仅 yarn README:7 转引）（L493）
- 2-bit 段四连更替每代差距在 1 个 ppl 点内，「研究领先≠工程可用」，llama.cpp 生态默认不超 4-bit 主流（L204）
- 待核实项（源件自记）：tinker-cookbook distillation、upcycling 反驳论文、LMOps/dpkd 论文出处、distilabel-ai org 404 原因（L430、L503-509）
