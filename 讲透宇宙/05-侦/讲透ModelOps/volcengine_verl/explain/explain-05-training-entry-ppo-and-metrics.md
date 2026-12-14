# explain-05 · 训练主入口、PPO 与指标（图谱层 8，46 文件）

## 1. 角色定位

`verl/trainer/` 是训练的控制平面：`main_ppo.py` 从 Hydra 配置组装资源池与全部 worker，`ppo/core_algos.py`（2595 行）承载 PPO 系全部数学（策略损失、优势估计、KL 控制），`ppo/v1/` 是当前主线的三类 trainer 与 transfer queue 流式数据设施，`metric_utils.py`（1076 行）负责指标聚合，另有 distillation/skip/checkpoint 三个子包。这一层是全仓层内互引最密的一层（72 条）；向下取图谱层 3 工具 41 条、图谱层 5 分布式与日志 19 条；4 条 import 上探图谱层 16 的 `engine_workers.py` 取 worker 类。README 钉明 2026/11 起 V0 训练器已移除、主线 PPO 只走 V1。

## 2. 内部结构

**入口与工厂**：`TaskRunnerV1`（`verl/trainer/main_ppo.py:119`）的 `run`（`verl/trainer/main_ppo.py:166`）按 `config.trainer.v1.trainer_mode` 经 `get_trainer_cls`（`verl/trainer/main_ppo.py:174`）选 trainer 类——该工厂在 `verl/trainer/ppo/v1/trainer_base.py:1998`，从 `TRAINER_REGISTRY`（`verl/trainer/ppo/v1/trainer_base.py:1977`）查表；`register_trainer`（`verl/trainer/ppo/v1/trainer_base.py:1980`）登记时校验必须是 `PPOTrainer` 子类。三个注册的实现：`PPOTrainerSync`（`verl/trainer/ppo/v1/trainer_sync.py:25`，同步批式）、`PPOTrainerColocateAsync`（`verl/trainer/ppo/v1/trainer_colocate_async.py:20`，训练 rollout 同卡混布异步）、`PPOTrainerSeparateAsync`（`verl/trainer/ppo/v1/trainer_separate_async.py:46`，分池异步），共同基类是抽象类 `PPOTrainer`（`verl/trainer/ppo/v1/trainer_base.py:112`，类体 1,863 行、所在文件 2,004 行；`init` 的 docstring 列六件组件装配——WorkerGroup、LLM server 管理器、权重同步管理器、奖励环管理器，外加可选的教师模型管理器与流式数据加载器——并承载训练全流程骨架）。注意 `run` 里 `config.transfer_queue.enable = True`（`verl/trainer/main_ppo.py:176`）是**强制赋值**——V1 线恒走 transfer queue，配置里写 false 也没用。

**PPO 数学中枢**：`core_algos.py` 双注册表——`POLICY_LOSS_REGISTRY`（`verl/trainer/ppo/core_algos.py:50`）配 `register_policy_loss`（`verl/trainer/ppo/core_algos.py:53`），注册即写入 `POLICY_LOSS_REGISTRY[name] = func`（`verl/trainer/ppo/core_algos.py:64`，**不查重、后注册覆盖先注册**）；优势估计器的 `register_adv_est`（`verl/trainer/ppo/core_algos.py:116`）则拒绝同名不同函数——两个注册表容错语义故意不同。KL 控制器两型：`AdaptiveKLController`（`verl/trainer/ppo/core_algos.py:153`）是乘法更新（`value *= 1 + clip(kl/target−1, ±0.2)·n_steps/horizon`），`FixedKLController`（`verl/trainer/ppo/core_algos.py:177`）常数。旧接口 `compute_policy_loss`（`verl/trainer/ppo/core_algos.py:1216`）已挂 `@deprecated`。

**V1 数据设施**：`StreamingDataloader`（`verl/trainer/ppo/v1/streaming_dataloader.py:107`，1376 行）每个训练作业一个 CPU Ray actor 持有 dataloader 与缓存（模块 docstring `verl/trainer/ppo/v1/streaming_dataloader.py:14`），异步子类 `StreamingDataloaderAsync`（`verl/trainer/ppo/v1/streaming_dataloader.py:761`）；TransferQueue 的键与标签协议钉在 `tq_schema.py`（docstring `verl/trainer/ppo/v1/tq_schema.py:14`，77 行）；agent loop 的 TQ 版 worker 把每条 prompt 的多会话生成拆成 fire-and-forget asyncio 任务，多输出列表仅对末元素算 teacher logprobs（`verl/trainer/ppo/v1/agent_loop_tq.py:218-224`）。

**指标与角色工具**：`metric_utils.py` 的弃用转发 `reduce_metrics`（`verl/trainer/ppo/metric_utils.py:40`）、响应信息提取（`verl/trainer/ppo/metric_utils.py:60`）、MoE 负载均衡两族（`verl/trainer/ppo/metric_utils.py:274`、`verl/trainer/ppo/metric_utils.py:313`）。`ppo/utils.py` 的 `Role` 枚举九成员（含 TeacherModel）——`_get_role_string`（`verl/trainer/ppo/utils.py:45`）映射 8 项含 `"teacher"`，`from_string`（`verl/trainer/ppo/utils.py:59`）只认 7 项不含 teacher，**互转不对称**。`constants_ppo.py` 模块级探测设备代际设 GB200 NCCL WAR（`verl/trainer/constants_ppo.py:33` 起）与 Megatron 专属 `CUDA_DEVICE_MAX_CONNECTIONS=1`（注释 `verl/trainer/constants_ppo.py:168`）。

**三个子包**：distillation（损失注册 `verl/trainer/distillation/losses.py:77`、设置类 `verl/trainer/distillation/losses.py:49`、尾桶 KL `verl/trainer/distillation/tail_kl.py:18`）；skip（跳过框架四件，动作枚举 `verl/trainer/utils/skip/base_skip.py:19`、fail-closed 的异步预取校验 `verl/trainer/utils/skip/rollout_skip.py:155`、三层嵌套装饰器 `verl/trainer/utils/skip/skip_manager.py:55`）；checkpoint（`verl/trainer/ppo/checkpoint_callback.py` 82 行按配置类实例化回调，`verl/trainer/utils/checkpoint_handler.py` 237 行）。

## 3. 外部连接

- `apply_kl_penalty`（`verl/trainer/ppo/trainer_utils.py:29`）与 `compute_advantage`（`verl/trainer/ppo/trainer_utils.py:138`）是 trainer 每步消费的批级共享计算，向 `core_algos` 取 KL 控制器；`compute_spec_decode_metrics`（`verl/trainer/ppo/trainer_utils.py:89`）聚合投机解码统计。
- 训练器从图谱层 16 的 `engine_workers.py` 取 actor/critic worker 类（sft_trainer 两条＋v1 trainer 两条），实际引擎实现分居图谱层 10/11。
- `rollout_corr_helper.py`（1153 行）离线修正管线以 `SAFETY_BOUND = 20.0`（`verl/trainer/ppo/rollout_corr_helper.py:74`）钳指数——但 `compute_offpolicy_metrics` 里 `k3_kl_matrix = torch.exp(log_ratio) - log_ratio - 1`（`verl/trainer/ppo/rollout_corr_helper.py:1012`）**未做 clamp**，极端 log_ratio 可能溢出 inf。
- `score_centering.py`（610 行，论文 2609.20807）的自定义 autograd `_TopKLogProbsFromLogits`（`verl/trainer/ppo/score_centering.py:104`）、logits processor（`verl/trainer/ppo/score_centering.py:416`）与 PPO 损失变体（`verl/trainer/ppo/score_centering.py:550`）——processor 只支持 thd 格式。

## 4. 数据流

一次同步训练步：StreamingDataloader 产出 prompt 批 → 经 transfer queue（按 `tq_schema` 键协议分区）送 rollout worker 生成 → trainer 回收生成批与 rollout 侧 logprob → `apply_kl_penalty` 施加 KL 惩罚并推进自适应控制器 → `compute_advantage` 按配置的优势估计器算优势 → actor/critic worker 前向反向 → `metric_utils` 出训练指标 → checkpoint 回调按步数落盘。异步两态的区别在 rollout 与训练的重叠方式：colocate 在同卡借闲时、separate 在独立资源池常驻。指标流独立成线：MoE 负载均衡指标在算之前先剔每序列最后一个有效响应 token（该 token 只被采样从未回喂、路由槽位是填充零，不剔会给专家 0 记幻影分配）。

## 5. 设计决策

- **数学可插拔靠字符串注册**：新策略损失/优势估计器以装饰器注册、配置里按名字引用——`core_algos` 不需要 if-else 链。代价是两个注册表的容错语义不齐（一个静默覆盖、一个拒绝重复），扩展时先想清楚要哪种。
- **优势估计器族各有精确口径**：GRPO 单样本组均值取 0 标准差取 1（优势即原分数）；RF++ 用组均值、RLOO 才是留一；OPO 组基线按响应长度加权；GPG 优势=α·(分数−组均值)/f_norm 且算了组标准差但没用——引用这些算法的 verl 实现时按源码口径，不按论文记忆。
- **Clip-Cov/KL-Cov 的 docstring 陷阱**：两者 docstring 都写 Clip-Cov（上游照抄），实际 Clip-Cov 是按协方差区间随机抽 token 把损失置零、KL-Cov 是按协方差取前比例 token 换含 KL 惩罚的损失——不是「放宽裁剪范围」。
- **V1 强制 transfer queue**：入口直接覆写配置（`verl/trainer/main_ppo.py:176`），想关掉只能改代码——这是架构决定不是默认值。
- **skip 框架 fail-closed**：异步流式预取让稀疏缓存命中变含糊，故缓存步必须是连续前缀、要么全缓存要么全无，部分缓存直接 ValueError（`verl/trainer/utils/skip/rollout_skip.py:155` 的校验）——宁可不跳，不可跳错。
- **kl_penalty 的 "+" 后缀**：`k2 − sg(k2) + sg(前向)` 直通梯度返回——数值上等于前向 KL 但梯度走 k2，这类「+」变体是 verl 的通用手法。

## 6. 新人提示

1. 读训练流程从 `PPOTrainer`（`verl/trainer/ppo/v1/trainer_base.py:112`）基类入手，三个子类只看差异部分；1,863 行的基类是全仓最长单类（图谱里第二长的类 1,568 行）。
2. 加自定义算法：策略损失用 `register_policy_loss` 装饰器注册（注意它会静默覆盖同名）、配置 `algorithm.policy_loss_mode` 引用名字即可，无需改 trainer。
3. `Role.from_string("teacher")` 会抛 ValueError（`verl/trainer/ppo/utils.py:59` 只映射 7 项）——教师模型角色只能出、不能进。
4. 指标突然多出专家 0 的幻影分配，先查是否漏剔每序列最后有效 token 的 MoE 指标预处理。
5. 离线修正诊断里 k3 KL 出 inf，看 `verl/trainer/ppo/rollout_corr_helper.py:1012`——该处无 SAFETY_BOUND clamp，与 `verl/trainer/ppo/rollout_corr_helper.py:264`、`verl/trainer/ppo/rollout_corr_helper.py:1044` 等六处带钳位的写法不一致。
6. 开了 score centering 但没跑 logits processor 会直接 RuntimeError（两件套必须成对，仅 V1 trainer 支持该微批标志）。
