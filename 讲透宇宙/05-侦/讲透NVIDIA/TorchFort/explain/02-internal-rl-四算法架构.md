# 02 · internal RL 核心：PPO/TD3/SAC/DDPG 四算法架构

## 角色定位

`src/csrc/include/internal/rl/` 是 TorchFort 的算法心脏：25 个头文件实现四套 RL 训练系统，对外统一收口到两个抽象基类——离策略 `RLOffPolicySystem`（`off_policy.h:42`）与在策略 `RLOnPolicySystem`（`on_policy.h:42`），`rl.h` 作为 barrel 头只 include 这两个。C API 层（`torchfort_rl.h`）经 `interface.cpp` 把请求转发到全局 registry 里按名字查找的 system 实例。这层的关键判断：**算法差异封装在 system 子类+自由函数 train_*，缓冲/归一化/噪声等共享件横向复用**，四种算法共用同一套 replay/rollout 基础设施。

## 内部结构

**抽象基类**：`RLOffPolicySystem` 定死 13 个纯虚接口——单/多环境 updateReplayBuffer 双签名（`off_policy.h:54-56`）、explore/predict/predictExplore/evaluate 四种前向（61-64）、trainStep（65）、saveCheckpoint/loadCheckpoint/loadModel（68-72）、isReady（58）、setSeed（57）；拷贝构造显式 delete（`off_policy.h:47`）。每个具体 system 都配 `enable_shared_from_this`（如 `td3.h:276`）以便 wandb 回调拿自身 state。

**TD3**（`td3.h`）：自由函数 `train_td3`（`td3.h:52`）实现 SpinnerUp 伪代码（注释引 spinningup 链接于 44 行附近）。三个签名级设计：双 critic 目标取 `torch::minimum`（`td3.h:89`，悲观下界抑制过估计）；`update_policy` 布尔参数（`td3.h:56`）配合 `TD3System` 的 `policy_lag_`（`td3.h:350`）实现延迟策略更新——critic 每 lag 步才带动 actor 一次，触发点在 `td3.h:218`（grad accumulation 完成窗口）与 156；gamma 是张量以支持 n-step 变长折扣（头注释明言"gamma is a tensor here to support multi-step delayed learning"）。IS 权重加权 MSE+td_errors 只取第一 critic（与策略更新用 `q_models[0]` 一致）。

**SAC**（`sac.h`）：核心是可训练温度——`AlphaModel` 小助手类（`sac.h:44`）持 `log_alpha_` 张量（51）与布尔 `alpha_coeff_`（50），`train_sac`（56）在提供 alpha_optimizer 时先更新温度：alpha_loss=-mean(log_alpha·action_log_prob)（`sac.h:115-116`），target_entropy 为正数时用 `-prod(action_dim)` 的启发式（98 行附近分支）；Q 软目标里减去 alpha·log_prob（160），策略损失同理（250）。`SACSystem` 类在 `sac.h:374`。

**DDPG**（`ddpg.h`）：最简单的单 critic 版本，`train_ddpg`（`ddpg.h:52`）无 min/延迟机制；探索靠双噪声 actor：`noise_actor_train_` 与 `noise_actor_exploration_` 分离训练噪声与探索噪声（`ddpg.h:305-306`），噪声配置由 `noise_actor.h` 的 space_noise 类型驱动（cart_pole 的 `config.yaml` actor 段即其消费者，a_low/a_high/sigma_train/sigma_explore 四参数）。

**PPO**（`ppo.h`）：`train_ppo`（`ppo.h:46`）单函数实现完整更新：evaluateAction 一次拿 log_p/entropy/q 三输出（74-75）；ratio=exp(log_p_new-log_p_old)（78-79）；clipped surrogate 的两候选——`adv*ratio` 与 `adv*clamp(ratio,1-ε,1+ε)`（`ppo.h:82-83`），取逐元素 min 后变负号平均。**勘误钉版**：`ppo.h:84` 注释原文"the stable baselines code uses torch.min but I think this is wrong, it has to be torch.minimum"——`torch.min` 是归约（整批取一个最小值），`torch.minimum` 才是逐元素，NVIDIA 作者直接在注释里纠正了 stable baselines 的写法，85 行用的是 `torch::minimum`。value 裁剪（clip_q>0 时 q_pred=q+clamp(q_new-q,±clip_q)，`ppo.h:89-90`）；KL 安全阀在 backward 之前计算（111-117），超 1.5×target_kl 整步跳过（122-124），跳过时连梯度累积都不碰（注释 132-133 解释为何要整体跳过）；分布式下梯度 allreduce（139-146）。`PPOSystem`（`ppo.h:231`）持共享 encoder 的 ACPolicyPack（277）+GAELambdaRolloutBuffer（280）+双归一化器（289-292，state 与 return 各一个）+8 个超参成员（295-305）。

## 外部连接

上游：`rl/off_policy/interface.cpp` 与 `rl/on_policy/interface.cpp` 消费这些 system；`rl/setup.cpp` 从 YAML 的 algorithm.type 字段分发构造（td3/sac/ddpg/ppo 四值）。横向：全部依赖 `replay_buffer.h`/`rollout_buffer.h`（GAE 版在 `rollout_buffer.h:98`）、`running_normalizer.h`、`noise_actor.h`、`model_pack.h`（七件套聚合）。下游测试：`tests/rl/test_off_policy.cpp`（29 TEST）与 `test_on_policy.cpp`（10 TEST）直接实例化 system 验证收敛，`tests/rl/configs/{td3,sac,ddpg,ppo}.yaml` 四份配置是行为契约。

## 数据流

离策略循环（cart_pole 实证）：state → predict_explore（加噪，C 入口 `off_policy.h:150` 的模板，1D 张量自动 unsqueeze 于 167）→ env.step → update_replay_buffer（`off_policy.h:88-114`，裸指针经 `get_tensor` 包视图后 `.to(float32, copy=true)`）→ isReady 后 train_step：sample 批 → train_td3/sac/ddpg 更新双网络 → 目标网络软更新（rho）。在策略循环：整段 rollout 先进 GAELambdaRolloutBuffer（compute returns/advantages 在 finalize 时）→ normalizeAdvantages（`rollout_buffer.h:192` 断言 buffer 必须先 finalize）→ train_ppo 一口吃完。

## 设计决策

一、**train_* 是自由函数而非成员**：算法核心与 system 状态管理解耦，测试可以绕过 YAML 直接喂张量（`test_on_policy.cpp` 大量利用此点）。二、**目标网络经 ModelPack 数组传入**（`td3.h:52-53` 的 q_models/q_models_target 向量）而非 system 内部管理，让 num_critics 从硬编码变配置（TD3=2，cart_pole config `num_critics: 2`）。三、**KL 提前终止**（`ppo.h:106-124`）选择"跳过整步而非缩学习率"，实现最简单且与 grad accumulation 语义兼容。四、**算法名即 YAML type 值**：新算法接入=新头文件+setup.cpp 工厂注册，公共 API 零变化。

## 新人提示

读算法顺序建议 DDPG→TD3→SAC→PPO（复杂度递增，前三个共享 critic 结构）。改超参先看 `tests/rl/configs/*.yaml`——测试环境对 batch/gamma 极敏感，`test_off_policy.cpp` 的容差是按当前配置调的。`ppo.h:84` 的勘误注释是理解 surrogate loss 实现的钥匙，别跳过。所有 train_* 开头都有 nvtx rangePush（如 `td3.h:59` 附近、`ppo.h:53`），Nsight profiling 时按函数名过滤即可。加新算法务必同步：rl/setup.cpp 分支、configs 样例、test_off_policy/on_policy 用例三件套。
