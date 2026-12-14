---
unit: unit-verl
title: verl ONBOARDING（volcengine/verl @24385f9）
type: audit
source: ../volcengine_verl/onboarding/ONBOARDING.md
level: 工程
topics: [verl, HybridFlow, RLHF, PPO, GRPO, Ray, FSDP, Megatron, 权重同步, 注册表]
related: [card-01a-peft-align-edit-unlearn, doc-00-overview, unit-openrlhf, unit-trl]
---
# verl ONBOARDING（volcengine/verl @24385f9）
ByteDance Seed 初创、社区维护的 LLM 强化学习训练库，HybridFlow 论文的开源实现（L7）；「多训练后端 × 多推理后端 × 多硬件」的 RLHF/GRPO 训练框架（L9）。图谱 3,106 节点／5,949 边／16 层／16 步、413 文件入图（L3）。

## 根本价值
三条主线读全仓：训练入口与 Worker（L23）、rollout 与权重同步（L25）、Hydra 配置（L27）（L21）；一切行为由 `ppo_trainer.yaml`（540 行）单一入口驱动（L15）；§7 坑清单是二次开发前必读（L77-81）。

## 关键结论
- 后端形态三轴：训练后端六套（FSDP/Megatron/VeOmni/TorchTitan/Automodel/MindSpeed）经 `EngineRegistry` 按 `(model_type, backend, device, vendor)` 注册分发（L11）；推理后端三套（vLLM/SGLang/TensorRT-LLM）按 `(engine, mode)` 字符串路由（L12）；硬件三族（NVIDIA/昇腾/ROCm）由 `PlatformBase` 34 方法契约拉平（L13）。
- 版本 `0.11.0.dev` 只写在 `verl/version/version:1` 单行文件、三处独立读取（L7）；2026/11 起主线 PPO 只走 V1，V0 的 `RayPPOTrainer` 已移除，fully-async 与 one-step-off 训练器迁去独立仓 verl-recipe（钉在 v0.9.1）（L17）。
- 主线一：`TaskRunnerV1.run` 调 `get_trainer_cls` 取 `PPOTrainer` 三子类（Sync/ColocateAsync/SeparateAsync）（L23）；`main_ppo.py:176` 无条件开 transfer queue——v1 线恒走（L23）；`@register` 把 Worker 方法升级为 WorkerGroup 级 RPC（L23）。
- 主线二：路由器 `GlobalRequestLoadBalancer` 做 LRU 粘性会话＋最小在飞路由（L25）；`prefix_cache_salt` 防旧权重命中外部 KV 缓存（L25）；权重通道 `checkpoint_engine/` 9 个可选引擎类、`model_merger/` 三后端合并回 HF（L25）。
- 主线三：`ppo_trainer.yaml` defaults 14 条（13 组件＋`_self_`），以 `model_engine: dp` 为轴插值切换引擎变体（L27）；`_generated_ppo_*_trainer.yaml` 四件是展平快照、头部钉明 never used（L27）。
- 最大的坑（静态核实）：`delta_checkpoint_engine.py:710` 无平台守卫的顶层注册把同文件 `:240` 的 `DeltaShardedCheckpointEngine` 覆盖成昇腾 HCCL 版——CUDA 环境导入即被覆盖，读注册名会被骗（L51、L79）。
- 其余真 bug（静态核实）：`sequence_parallel.py:50` 对 int 属性 `ndim` 加括号调用；`megatron_merge_lora.py:58` 的 `device` 实参是字面量 `"device"`、param offload 开启时断言必失败；`protocol.py:1001` 漏判 `split_keys is None`；`torch_dtypes.py:41` 调用即 TypeError（全仓零调用方）（L79）。
- 行为陷阱：`RateLimitedRewardManager` 三层限流（信号量/RPM/TPM）全是类级全局资源——先建锁定，后到的真限流配置只告警被忽略（L55）；MoE 负载均衡指标每序列最后一个有效响应 token 必剔除——只被采样从未回喂、不剔给专家 0 记幻影分配（L81）；`EngineRegistry` docstring 漂移＋断言文案笔误 `registed`（`base.py:507`／`:459`）（L81）。
- 注释与实现打架（源件列六处，此处择五，均须双锚对读）：`platform_cuda.py:51` 注释 vs `:66-67` 实际 `return False`；`fs.py:74` 写 base64、`:75` 实际 `md5_encode`；`math_dapo.py:257` 注解 float、`:278` 实返三键字典；`lce_kernel.py:38` 钉 `==0.8.4`、`:53` 写 `>=0.8.4`；`FLAH_ATTN_…` 常量拼写少 S（L77）。
- 环境面：`pyproject.toml` 13 个 PEP 621 extras、互斥集 4 组、trtllm 整组 DEFERRED（RC sdist 会让 `uv lock` 爆炸）（L73）；`transformers` 排除 5.6.0（flash-attention 无 sink 模型崩溃，窗口 `>=5.5.3,!=5.6.0,<5.19`）（L73）。

## 去哪查
- L1-4 头部：提交与图谱口径
- L5-18 §1 这是什么项目：定位／三轴形态／入图范围与 V0/V1 分界
- L19-28 §2 五分钟架构：三条主线
- L29-42 §3 目录地图：16 层归并七组
- L43-58 §4 核心子系统深读：协议／引擎／rollout／权重同步／实验线
- L59-70 §5 新人第一周路线：16 步导览排 5 天
- L71-74 §6 构建、测试与发布：extras／uv 锁／pre-commit 校验
- L75-82 §7 设计哲学与坑：注释打架／真 bug／行为陷阱
- L83-88 §8 深入索引：explain 篇目／图谱位置
- explain/ 12 篇：01 仓根与单控制器／02 数据与分布式／03 采集器／04 Hydra 配置／05 训练入口与 PPO／06 workers 配置／07 FSDP 系／08 Megatron 系／09 rollout 与路由／10 权重同步与合并／11 agent 与奖励循环／12 kernel 量化与运维；图谱＝本地克隆 `/usr-data/data2/repos/verl/.understand-anything/knowledge-graph.json`

## 何时来查
- 问「verl 一次 RLHF/PPO 训练内部怎么走」→ 先读本 digest，再读 L23-27
- 问「训练/推理后端怎么选、新引擎怎么注册」→ L11-13 与 L25
- 问「权重同步引擎行为为何不对」→ L51 与 L79（注册表撞键）
- 问「环境装不上／extras 冲突」→ L73

## 局限与勘误
- 锚口径：`tests/` 375／`examples/` 183／`docs/` 181／`docker/` 86 未入图、不给行号锚（L17）。
- §7 真 bug 均为静态核实（L79 钉「静态核实」口径）。
- 单元 README（次源，不挂行锚）钉：验收 2026-12-13～14——28 批 151 片、双 validator 0/0、文档锚 628 坏=0；`intermediate/` 保留未清；批 8 段 `vLLMReplica.snapshot` 记错已勘误；覆盖缺口另有 `.github/` 61 与未入库 `hf_replica.py`；verl 是 D 阶段最后一个全链仓、L 档清零；更多坑（`train_time` 恒 0 等）见单元 README。
