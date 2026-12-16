# 02 · PyTorch 算法栈共同骨架（vpg / ppo / sac / td3 / ddpg 五目录一条脉络）

## 一、角色定位

`spinup/algos/pytorch/` 是 Spinning Up 的现代后端，五个算法目录（vpg/ppo/trpo/sac/td3/ddpg 六目录，trpo 除外）共享同一套"core.py 定义网络 + 主文件写训练循环"的二分模式。读通 vpg 这对文件，其余算法全是它的变奏：ppo 加 GAE 与 clip，sac/td3/ddpg 换成 replay buffer 与目标网络。目录里没有 `__init__.py`——靠 Python 3 隐式命名空间包导入，这与 tf1 线（有 0 字节 `__init__.py`）是最直观的结构差异。包级导出表在 `spinup/__init__.py:14-19`：六算法均以 `<algo>_pytorch` 别名暴露。

## 二、内部结构

core.py 的骨架四件（`spinup/algos/pytorch/vpg/core.py`）：`combined_shape`（:11-14）、`mlp` 逐层拼 `nn.Sequential`（:17-22）、`discount_cumsum` 用 `scipy.signal.lfilter` 算折扣累计和（:29-44，注释自称 "magic from rllab"）、`count_vars`（:25-26）。网络层是三层继承：抽象基类 `Actor` 用模板方法定契约——`_distribution(obs)` 与 `_log_prob_from_distribution(pi, act)` 两个钩子（:47-63）；`MLPCategoricalActor` 处理 Discrete 动作（:66-77），`MLPGaussianActor` 处理 Box 动作（:80-94）。`MLPActorCritic` 按 action space 类型装配（:118-121）并附 `step/act` 双入口（:126-135）。

训练循环主文件全部同构：`def algo(...)` 一个大函数装下 buffer、update、主循环三段，超参全在签名里（`vpg.py` 349 行、`ppo.py` 377 行、`sac.py` 370 行）。off-policy 三兄弟的差异只在 core.py 的 actor：ddpg 是确定性 `MLPActor`，td3 的 core 继承 ddpg 加双 Q，sac 换成 `SquashedGaussianMLPActor`（`pytorch/sac/core.py:29`）。

## 三、外部连接

每个主文件都吃同一套基础设施：`EpochLogger`（`spinup/utils/logx.py:71` 是 Logger 基类）记录训练曲线与 checkpoint；`mpi_tools` 的 `proc_id/num_procs/mpi_statistics_scalar` 做 MPI 汇聚；`mpi_pytorch` 的 `sync_params`+`average_grads` 把多进程训练变成数据并行的批量放大。命令行侧由 `spinup/run.py:32` 的 `BASE_ALGO_NAMES = ['vpg','trpo','ppo','ddpg','td3','sac']` 驱动——pytorch 后端正是这个清单的消费者之一。tests 只有 `test/test_ppo.py` 一个，说明 pytorch 线的 CI 冒烟锚点就压在 ppo 上。

## 四、数据流

on-policy（vpg/ppo）：环境交互写入 `VPGBuffer`/`PPOBuffer`（分别在 `pytorch/vpg/vpg.py:12`、`pytorch/ppo/ppo.py:12`）→ epoch 末 `get()` 吐全量数据 → `update()` 里算 loss、梯度下降 → 下一 epoch 重新采样。核心张量形状约定贯穿始终：critic/Q 网络输出必须 `torch.squeeze(..., -1)`（`pytorch/vpg/core.py:104`、`pytorch/sac/core.py:78`、`pytorch/td3/core.py:43`、`pytorch/ddpg/core.py:43`，四处注释同写 "Critical to ensure q has right shape"）——exercise2_2 埋的静默 bug 正是漏这一步。

off-policy（sac/td3/ddpg）：交互写入 `ReplayBuffer`（`pytorch/sac/sac.py:12`）→ 每 `update_every` 步抽 `batch_size` 小批 → 算 TD target（sac 在 `pytorch/sac/sac.py:194`：`backup = r + gamma*(1-d)*(q_pi_targ - alpha*logp_a2)`）→ 更新后 polyak 平均同步目标网络（`pytorch/sac/sac.py:263-264` 用 `mul_/add_` 原地操作绕开 autograd）。

## 五、设计决策

- **log_std 两种流派**：vpg 的 `MLPGaussianActor` 用状态无关的全局参数 `log_std = -0.5 * np.ones(act_dim)`（`pytorch/vpg/core.py:84-85`）；sac 的 actor 用状态相关的网络层 `log_std_layer` + clamp 到 [-20,2]（`pytorch/sac/core.py:35,42`，常量定义在 :27）。同一库内并存，是教学对比的活教材。
- **alpha 固定**：sac 的熵系数是签名默认 `alpha=0.2`（`pytorch/sac/sac.py:47`），`loss_pi=(alpha*logp_pi - q_pi).mean()`（:216）——没有原论文 v2 的自动温度调节，这是刻意简化。
- **td3 的三件防过估计**：`target_noise=0.2/noise_clip=0.5/policy_delay=2`（`pytorch/td3/td3.py:48-49`），目标策略平滑在 :192 `epsilon = torch.randn_like(pi_targ) * target_noise`。
- **trpo 缺席**：`pytorch/trpo/trpo.py` 全文 3 行，打印 "TRPO has not yet been implemented in PyTorch" 后 `raise NotImplementedError`——TRPO 的完整实现只在 tf1 线。
- **ppo 的 core 复用**：`pytorch/ppo/core.py` 与 `pytorch/vpg/core.py` 逐行相同（diff 零输出），变奏全在 ppo.py 主文件里。

## 六、新人提示

入门顺序建议 vpg→ppo→sac：先读 `pytorch/vpg/core.py:47-135` 把 Actor 继承链吃透，再对照 `ppo.py` 的 `compute_loss_pi` 看 clip 如何包住同一骨架，最后用 sac 体会 off-policy 的 buffer/polyak 世界观。改实验先看 `spinup/user_config.py`（FORCE_DATESTAMP 等 logger 默认值），跑批用 `run_utils.py` 的 ExperimentGrid。凡是自己写 Q/v 网络，先默念 squeeze——全库四处 "Critical" 注释与 exercise2_2 的反例就是为什么。
