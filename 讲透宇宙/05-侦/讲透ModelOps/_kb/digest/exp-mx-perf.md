---
unit: exp-mx-perf
title: 经验卡 · 沐曦 C500 算子+量化双引擎性能 agent：契约化晋升门＋零 LLM judge＋自我提升回路
type: card
source: experience/exp-mx-perf.md
level: 工程
topics: [沐曦 C500, MUSA MACA, KernelBench, judge 评估隔离, speedup 口径, 经验账本, 自我提升回路, 性能优化 agent, 模型分工]
related: [exp-kccl, exp-hetero-inference, card-06-deploy-acquire, doc-00-overview]
---
# 沐曦 C500 上「算子+量化」双引擎性能 agent 的实战经验（mx-perf）
在国产 GPU（MUSA/MACA 栈）上做 kernel/量化优化时，怎么把「评估权」从执行 agent 手里拿走、怎么让经验可退役、限流死机怎么零损失续跑——本卡收束该线 24 条决策与四轮 oracle 审查的实测结论。

## 根本价值
这条线是「无 GPU 本机＋远端算力节点」形态下最完整的 agent 工程样本：零 LLM 确定性 judge、append-only 经验账本四态状态机、锚定元评测（episode 0 基线闸）都先经 oracle BLOCK 再逐条封口；台账把每条决策的「否决方案」一并记下（DECISIONS.md D1–D24），可直接当同类系统的设计判例集用。

## 关键结论
- 模型分工＝执行者 glm-5.3 写码／审查 oracle glm-5.4／judge 零 LLM 确定性脚本——judge 确定性才可复现，「judge 用 LLM 判读」被否决（L20）。
- 评估权外部化（D11）：agent 只 `--submit` 交源码快照，评估参数全在 judge 面；候选隔离＝远端 `trial.py` 子进程＋held-out 经 stdin 用后即删（D12）＋agent/judge 远端目录互不读写（D13）（L16、L28）。
- speedup 口径（D16）＝独立参考解按 shape 组合计时／trial kernel 计时取 median，trial 内 `ref_runtime` 只做漂移哨兵——防候选拖慢参考解抬高 speedup（L29）。
- HMAC 不做（D17）：同机同用户密钥无处藏＝安慰剂，真防线是 OS 级隔离；v1 只用 `source_sha` 核验堵「同名换源记功」（L30）。
- v2 自我提升三件套（D19–D22）：append-only 事件账本＋四态状态机（退役要 2 条独立反例）、A 表住 `_judge/` 且 judge 只复测数值、meta-track 元评测＋episode 0 先于第一条 lesson（L31）。
- 代码批 C+D 收官实证：249 passed、E2E-OK、231→249、15 commit、HEAD=9902557；oracle 审查链 BLOCK→PASS-with-conditions→R-1..R-16 落 v2.2（L37-38）。
- 五问探针抓出 10 对文档矛盾（最典型＝退出码写反：`queued` 实为 exit 0）；S 表 41 行逐行回源出 MISMATCH 2／锚不符 2（L41-42）。
- 死机/限流处置分叉：冻屏丢页缓存＝死前零落盘不可复活只能重派（L46）；1302 瞬时限流＝`SendMessage` 复活保留 transcript（L47）。
- 孤儿实验量具坑：capture_output 让孤儿 trial 继承管道写端，ctrl 臂也读成「已死」——测量管道把结论写反，须 stdio 重定向到文件（L48）。

## 去哪查
- L8 标题＋L10 读法：线的身份（进行中）与线内锚约定
- L12-16 §1 目标与约束：C500/MUSA 栈、节点 13 环境、外部化晋升门
- L18-23 §2 模型与引擎：glm 分工、`mxp` stdlib、KernelBench `ModelNew` 入口、镜像/卡数实证
- L25-33 §3 关键决策：七条（不 fork QDA／隔离／speedup／HMAC／v2 账本／负向证据白名单／真值表）
- L35-42 §4 结果与证据：审查链数字、FEATURES 24 passing、五问与 S 表回源
- L44-53 §5 坑与教训：死机/1302/量具三坑/PDEATHSIG 缺口
- L55-60 §6 可复用资产：METAX-STACK-FACTS、judge-runbook、lessons-vocab、两份规格
- L62-68 §7 未决与边界：v2 批收工未记、GPU 三档待裁决、台账自矛盾两处

## 何时来查
- 问「国产 GPU 上怎么做防作弊的 kernel 评估」→ 先读本 digest 再读卡 L27-29（D12/D13/D16/D17）
- 问「agent 经验账本怎么设计才不被刷」→ 卡 L30-31（D19–D23 四态＋白名单）
- 问「worker 被限流/死机杀了怎么救」→ 卡 L46-48（重派 vs 复活的判据＋量具坑）
- 问「沐曦栈有哪些已核实硬件/镜像事实」→ 卡 L22-23＋§6 的 METAX-STACK-FACTS

## 局限与勘误
- v2 代码批（fixer#2）12-07 派出后无收工回报节，F25–F29 仍 not_started——收工与否台账未说明（L64）。
- GPU 战役三档与 `luowz-dev` 点火均待用户裁决；开 GPU 任务前必须先 `heldout init --meta --episode 0`（L65-66）。
- 台账自矛盾两处均采信 12-07 勘误行：S 表实为 S-41 条；`luowz-dev` 容器在但停（L67）。
- vllm-metax 量化格式支持面与 2026-09 真值表现状未验证，不得编造（L68）。
