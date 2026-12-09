---
unit: unit-openrlhf
title: OpenRLHF ONBOARDING（@2649449 / v0.11.3）
type: audit
source: ../OpenRLHF_OpenRLHF/onboarding/ONBOARDING.md
level: 工程
topics: [RLHF 框架, Ray 分布式, vLLM 采样引擎, DeepSpeed ZeRO, PPO GRPO RLOO, 异步训练, Agent RL 执行器, 经验流水线, 工程规约]
related: [card-01a-peft-align-edit-unlearn, unit-mergekit, unit-bitsandbytes]
---
# OpenRLHF：Ray＋vLLM＋DeepSpeed 三支柱 RLHF 框架的图谱
OpenRLHF（v0.11.3）的 understand 图谱单元。要选型 RLHF 训练框架、研究分布式 PPO 经验流水线、或接多轮 Agent RL 时先读这里；AGENTS.md 工程规约与 7 条坑是生产化前的避雷清单。

## 根本价值
把 RLHF 流水线拆成 Policy/Reference/Critic/Reward 四类模型进程＋vLLM 引擎组、Ray 调度、DeepSpeed ZeRO 显存优化，专吃「训练 80% 时间在采样生成」的瓶颈。独特之处是同步/异步两套 PPO 拆分与 Agent 执行器框架同仓齐备，且把「字符串挂载的隐藏扩展点」（WorkerWrap、agent_func_path）这类静态分析看不见的真代码路径钉了出来。

## 关键结论
- 自我定位（README.md:31）：首个把 Ray＋vLLM 分布式架构与统一 agent 范式结合的高性能、生产级开源 RLHF 框架（L7）；Ray 把 Actor/Reward/Reference/Critic 分到不同 GPU（L7）；用 vLLM 吃掉「RLHF 训练 80% 的时间花在采样生成上」的瓶颈（L7）。
- 两条训练路径入口完全不同（L20）：单线＝deepspeed --module openrlhf.cli.train_sft（L22）；Ray 线＝ray job submit … python3 -m openrlhf.cli.train_ppo_ray，建 placement group（PACK）＋四组模型 actor＋vLLM 引擎组（L24）。
- 算法谱系：RL 线 PPO/REINFORCE++/GRPO/RLOO 及变体（L11）；监督线 SFT（packing）/RM/DPO 及 IPO/cDPO 变体（L12）。
- DeepspeedStrategy 是全仓训练侧与 DeepSpeed 的唯一桥（752 行）（L64）；建 dp/sp/tp 三维 3D device mesh（L64）；save_ckpt 按 metric.json 轮换逐出——best 受保护、regular 按「无 metric 优先删→metric 最差→最旧」、metric 文件在存盘成功后才写（L64）。
- PPO 经验流水线：_dispatch_prompts_to_vllm 用最小堆按各引擎未完成请求数做负载均衡（L66）；RemoteExperienceMaker 持四个 RayActorGroup 异步四路 forward（L66）；动态 batch 跨 DP 用 all_reduce 对齐步数并按 seqlen 均衡分桶（L66）。
- 同步/异步拆分：异步线把生成与训练拆成两个子 actor、Queue＋rollout_slots 信号量背压编排，VLLMLock 互斥保证生成与权重广播不重叠（L70）；README 性能表 Async＝Highest throughput（L70）；README 自警 Asynchronous training may affect training stability（L108）。
- 隐藏扩展点：WorkerWrap 以点分字符串挂进 vLLM worker_extension_cls，在图谱里没有常规 import 入边、但是权重广播的真接收端（L68、L107）。
- Agent RL：单轮是默认（README 称 99% 用例）、多轮靠 --train.agent_func_path 挂自定义执行器（L14）；两个 ABC——AgentExecutorBase（execute）与 AgentInstanceBase（reset/step），MultiTurnAgentExecutor 同步构造实例跑 obs→generate→step→feedback 循环（L72）。
- 工程规约（AGENTS.md）：Human readability first、coding-agent 可追溯是最低闸（L95）；过度复杂即 bug、helper 需 ≥3 个真实调用点、已发布 recipe 下触发不了的 bug 不值得修（L96）；不许隐式 import deepspeed 以免 vLLM 进程环境被污染（L97）。
- 坑精选：README 顶部横幅推荐的是 NVIDIA Molt——别的框架推荐、别当成本仓组件（L16、L103）；serve_rm 只能 python -m 起（L104）；gem 多轮示例按原样跑不起来（L105）；--eval_dataset 校验文案的 flag 名与真实参数名不符、照抄报 unrecognized argument（L106）；onboard-input.json 图谱层摘要行号普遍差 1、用前 nl -ba 对齐（L109）。
- 环境：Python ≥3.10、精确 pin deepspeed==0.19.6/flash-attn==2.8.3/ray[default]==2.55.0/transformers==5.15.0、vllm extras ==0.29.0（L86）；tests/ 16 文件被图谱有意裁掉未入图、验证走 compileall＋pytest（L3、L88）。

## 去哪查
- L1-3 文首：知识源与裁剪口径
- L5-17 §1 这是什么项目：定位／算法谱系／Agent RL／成熟度
- L18-47 §2 五分钟架构：两条路径装配链
- L48-61 §3 目录地图：15 层归并五组
- L62-73 §4 核心子系统深读：Strategy／经验流水线／Ray 基座／同步异步／Agent 执行器
- L74-83 §5 新人第一周路线：5 天路线与硬件前提
- L84-90 §6 构建与测试：pin 清单／打包／pre-commit
- L91-109 §7 设计哲学与坑：AGENTS.md 规约＋7 条坑（最重要）
- L111-126 §8 深入索引：explain 八篇表格与图谱入口
- explain/ 8 篇（总览打包／CLI 与数据集／模型／单线 trainer 与 serving／DeepSpeed 与 utils／PPO trainer 与 ppo_utils／Ray-vLLM 与 PPO actors／agent 框架与示例）；图谱＝本地克隆 `.understand-anything/knowledge-graph.json`（路径见源件 L126）；DeepWiki 快照 46 文件（见单元 README）

## 何时来查
- 问「RLHF 框架选型、OpenRLHF 架构是什么」→ 先读本 digest，再读 L7＋L18-47
- 问「PPO 经验怎么在 vLLM/DeepSpeed 间流转」→ L66＋L68（权重广播两条路）
- 问「多轮 agent 训练怎么接、工程红线与已知坑」→ L14＋L72（gem 示例跑不起来 L105）＋L95-109

## 局限与勘误
- 见单元 README：371 个行号锚全部界内（anchor_verify.py：ONBOARDING 79＋explain 292），裸 L 锚 0，explain 六节×8 篇 48 节齐全；主会话另抽 18 条源码级结论回源码整行核对全中。
- 源件自标可信度：设计哲学节「（推断）」者为源件推断（L97-99）；坑 7 标「新发现」（L109）；README 架构图 svg 未入图（docs/ 被裁，L46）。
