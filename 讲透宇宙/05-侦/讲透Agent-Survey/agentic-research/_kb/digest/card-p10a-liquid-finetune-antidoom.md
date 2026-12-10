---
unit: card-p10a-liquid-finetune-antidoom
title: P10a Liquid4All 训练侧双仓深读
type: card
source: projects/p10a-liquid-finetune-antidoom.md
level: 工程
topics: [Liquid4All, liquid-finetune, GRPO, TRL 薄封装, vLLM rollout, 奖励插件, LLM-as-judge, antidoom, FTPO, doom loop, 偏好数据]
related: [card-p10b-liquid-cookbook-leapsdk, card-p8-minimind-deepdive, doc-agent-methodology]
---
# Liquid4All 训练侧双仓深读：liquid-finetune（GRPO/奖励/agentic 环境）＋antidoom（FTPO 反 doom loop）
Liquid AI 官方微调底座 liquid-finetune 与偏好数据工厂 antidoom 的源码级深读。给要做 GRPO 选型、LLM-as-judge 奖励设计、或治模型复读死循环（doom loop）的 agent 当导航。

## 根本价值
解决「Liquid AI 后训练栈能做什么、边界在哪」。独特之处是**能力边界实证钉版**：GRPO 算法本体在 TRL 1.9.0 不在本仓（L83）、「agentic」环境默认只有单轮（L218）、judge 奖励五个可 hack 面（L181-186）；加 antidoom「从模型自身失败模式造偏好数据」零标注闭环源码（L259-339）。

## 关键结论
- liquid-finetune＝TRL v1 训练器（SFT/DPO/KTO/GRPO）＋vLLM rollout＋奖励插件＋多执行后端（本地/Modal/SLURM/KubeRay）封装成单一 YAML 入口的微调仓；antidoom＝doom loop 的「生成→检测→过滤→FTPO」闭环小工具；两者都不是 agent harness，是训练侧基础设施（L5）。
- GRPO 是薄壳包 TRL：优势/loss/KL/裁剪等算法本体不在本仓（TRL 未 vendored），本仓做配置透传＋LFM 特化＋奖励注入＋rollout 适配（L83）；MoE 不支持 GRPO，直接 raise（L36、L134）。
- 默认 colocate：vLLM 引擎活在训练 worker 进程内（L89）；server 模式仅单节点（L91）；DEFAULT_GRPO 的 beta=0.0 即默认无 KL 惩罚、不加载参考模型，loss_type=dapo（L105-107）。
- 奖励是插件式纯函数：`<path>::<name>` 协议＋三级路径回退（config_dir→CWD→仓根 rewards/）（L140、L143）；同名函数恰好一个匹配才通过，多个报 ambiguous error（L144）；每 worker 独立重跑 resolve 而非跨进程传闭包——与 rewards/README 说法矛盾，以代码为准（L146）。
- Judge 奖励五个可 hack 面：注入面（completion 原文进 judge prompt、零防御）（L182）、解析面（兜底取全文第一个数字）（L183）、失败面（HTTP 非 200 抛异常 vs 解析失败静默 0 分）（L184）、无缓存（L185）、min/max 配错时 clip 饱和（L186）。
- 「Agentic Environments」名实差：README 第一句「You probably don't need this」，能打分就别用环境（L192）；默认只支持 max_turns: 1，多轮直接 NotImplementedError——开箱「agentic」＝单轮 bandit，无轨迹切分代码（L218）；环境加载 trust_remote_code 默认 True，HF Hub 任意 repo 即远程代码面（L234）。
- antidoom 成熟度：全仓 2 个提交（HEAD 2026-07-07）、无测试无 CI；415 stars 配 2 commits＝「研究代码的一次性发布快照」（L249）。
- FTPO 数据构造：检测用字符级采样指纹（每 128 字符取 16 字符指纹找重现），repeats≥4 且 repeats×period≥60 判命中（L296）；rejected＝循环重启位单 token（L278），chosen＝同位置 top-logprobs 过滤后**按概率升序取 20 个**即概率最低幸存者（L278、L304）。
- FTPO 目标函数＝单点 logit 裕度铰链＋双 MSE 锚：非目标词表强锚 λ_mse=0.4、目标词死区弱锚 λ_tgt=0.05/τ=0.5——chosen/rejected 位可大幅移动而其余分布贴住基座（L326-328）；参考模型＝关掉 LoRA 的同一基座，不加载第二份模型（L324）；compute_loss 不读 β，继承 DPOTrainer 纯为复用基建（L330）。
- 双轨默认值漂移：antidoom 的 config.py dataclass 与 default.yaml 是两套数，README 超参建议与 YAML 一致而非代码默认（L254）；验收又补出 9 个漂移字段（L415）。
- 两仓代码零依赖、互补非嵌套：antidoom 是独立 CLI（L357）。

## 去哪查
- L1-22 §0 头部：定位、版本口径、图例、短名
- L24-51 §1 liquid-finetune 画像：体量、训练矩阵、执行后端、成熟度
- L53-70 §2 数据与配置契约：YAML→Pydantic→extends、resume、最小改动
- L72-134 §3 GRPO 源码级：三种 rollout、算法配置、VLM 六特化、QAT、坑
- L136-169 §4 奖励体系：插件加载、原语、四个任务 recipe
- L171-186 §5 Judge LLM Reward：链路、模板、解析降级、可 hack 面
- L188-234 §6 Agentic Environments：契约、单轮限制、安全注记
- L236-243 §7 评测与导出：指标表、Async Eval 三模式、GGUF/QAT
- L245-257 §8 antidoom 画像：默认配置、双轨漂移、README 不符
- L259-339 §9 FTPO 机制（重点）：检测、Final Token 精化、过滤闸、目标函数
- L341-361 §10 两仓与生态：LFM 模型用途表
- L363-382 §11 D1-D14 定位表
- L384-406 §12 方法论启示＋局限＋未覆盖
- L408-415 验收记录

## 何时来查
- 问「liquid-finetune 能不能跑我的 GRPO/agentic RL 任务」→ L72-134、L188-234
- 问「LLM-as-judge 奖励的坑」→ L171-186
- 问「doom loop 怎么检测和治」→ L259-339
- 问「FTPO 与 DPO 差别／零标注偏好数据」→ L320-330、L388

## 局限与勘误
- 卡自认局限（L404）：全部静态判断未运行；Antislop（arXiv:2510.15061）原文不在本机，FTPO 与原法差异未核实；TRL 内部未核实——对 liquid-finetune 仅覆盖配置层与 LFM 特化层。
- 验收（L408-415）：332 个行号锚 0 坏；就地更正 20 处（无一推翻结论）；核心结论清单见 L414。
- README 漂移三条（L402）：rewards/README 加载器说明与代码矛盾、antidoom README 的 datasets/ 目录不存在（L255）、双轨默认值。
- 未覆盖（L406）：antidoom-mix-v1.0 数据集本体、tests/e2e 与 numerics、Modal/SLURM manifests 细节等。
