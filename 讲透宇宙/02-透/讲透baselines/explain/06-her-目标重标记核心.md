# 06 · her/her_sampler.py —— 目标重标记核心与 DDPG 训练机

> 源码：`baselines/her/her_sampler.py`（63 行）+ `baselines/her/ddpg.py`（448 行）。HER 论文（Andrychowicz et al. 2017, arXiv:1707.06347）的全部思想浓缩在前者 63 行里：**失败的重试也值得写进 replay——只要把"想达到的目标"换成"实际达到的目标"，失败即成功**。后者是承载它的 DDPG 训练机，两文件是"一个算法点子 × 一台工程机器"的组合典范。

## 一、角色定位

her 子系统是仓内唯一面向**稀疏奖励机器人环境**（Fetch/Hand 系列，goal-conditioned dict 观测）的算法线，结构上自成一体：`her.py`（训练循环）、`rollout.py`（采集）、`ddpg.py`（agent）、`replay_buffer.py`（按整条 episode 存的 buffer）、`her_sampler.py`（采样策略）。her_sampler 的独特身份是**它不是独立模块，而是作为函数注入 ReplayBuffer 的采样策略**（`her/ddpg.py:104`），buffer 存什么它管不着，出什么它说了算——HER 的"重标记"恰好只发生在采样时刻。

## 二、内部结构

**her_sampler.py：闭包工厂 + 单个内嵌函数，全文件就这两层**

- `her_sampler.py:4 make_sample_her_transitions(replay_strategy, replay_k, reward_fun)`：工厂。`replay_strategy` 二选一（'future'/'none'），`replay_k` 是 HER 样本与普通样本的比例。
- `her_sampler.py:15` 一行定乾坤：`future_p = 1 - (1. / (1 + replay_k))`——k=4 时 80% 的采样会被重标记；'none' 时 `future_p=0`（`:17`），整个 HER 退化成普通 DDPG 均匀回放，这就是论文消融实验的开关。
- 内嵌 `_sample_her_transitions`（`her_sampler.py:19`）五步走：
  1. **两级随机索引**（`:27-28`）：先抽 episode 号再抽时间步 `t_samples`，`:29-30` 用 `episode_batch[key][episode_idxs, t_samples]` 花式索引一次取出整个 transition dict。
  2. **伯努利选重标记子集**（`:34`）：`her_indexes = np.where(np.random.uniform(size=batch_size) < future_p)`。
  3. **抽"未来时刻"**（`:35-37`）：`future_offset = uniform * (T - t_samples)` 取整，`future_t = t_samples + 1 + offset`——加 1 保证**严格未来**。这是 HER 的灵魂：future_t 时刻的 achieved goal 天然可达（它被达到过），拿它当新目标，负样本瞬间翻正。
  4. **换目标**（`:42-43`）：`future_ag = episode_batch['ag'][episode_idxs[her_indexes], future_t]`，`transitions['g'][her_indexes] = future_ag`——63 行文件的核心就这两行。注意换的只是被选中的那部分，其余保持原目标。
  5. **重算奖励**（`:52-54`）：目标变了奖励必须重算，`reward_fun(ag_2, g, info)` 调的其实是 `her/experiment/config.py:131-132` 里包着 `env.compute_reward` 的闭包（Fetch 系即"距离<ε 则 0 否则 -1"的二值奖励）；`:46-49` 顺手把 `info_*` 键剥前缀重组成 info dict。最后 `:56-57` 把 (T, batch, dim) 展平成 (batch, dim)。

**her/ddpg.py：DDPG agent，按职责分五块**

- 构造（`:22-107`）：`@store_args`（`her/util.py:14`）把 24 个入参自动存成实例属性；`:68` 用 `import_function` 按字符串 `'baselines.her.actor_critic:ActorCritic'` 动态导入网络类；`:88-95` 建 `StagingArea`（TF contrib 暂存区，host→device 传输与计算重叠的输入管线）；`:98-101` 定 buffer 形状——**'o' 和 'ag' 存 T 步、'u'/'g'/info 存 T-1 步**（o 多一步是为了构造 o_2）；`:103` buffer_size 向下取整到 rollout_batch_size 的倍数；`:106-107` 全局 `DEMO_BUFFER`——模块级全局变量（声明在 `:20`），行为克隆演示数据专用，后文的坑。
- 动作（`:123-158`）：`get_actions` 支持高斯噪声（`:146-147`）+ ε-greedy 随机动作（`:149`）+ 可选用目标网；`_preprocess_og`（`:112-121`）做相对目标换算与 ±clip_obs 裁剪。
- 入库与统计（`:217-240`）：`store_episode` 除了存 buffer，还**用采样器自己**从新 episode 抽一批 transition 更新 o/g 的 running normalizer（`:226-240`）——归一化统计与 HER 重标记后的分布保持一致，细节讲究。
- 采样与训练（`:263-295`）：`sample_batch` 在 bc_loss 开启时混入演示 buffer 样本（`:264-272`，mask 在 `_create_network` 的 `:336` 预构）；`train`（`:290-295`）三拍子：stage_batch 喂数据 → `_grads` 取梯度和 loss → `_update` 走 `MpiAdam`。
- 建网（`:315-404`）：两个 Normalizer（`:320-327`）；main/target 两份 ActorCritic（`:339-352`，target 侧把输入换成 o_2/g_2 即 `:347-349`）；critic 损失 `:356-359`——target 套 `stop_gradient` 再与 `main.Q_tf` 做平方差，`clip_range = (-clip_return, 0.)`（`:357`）**只裁上界为 0**（机器人 return 全负）；actor 损失三分支（`:361-377`），纯 DDPG 分支在 `:375-377`：最大化 Q_pi + 动作 L2 正则；**不用 `tf.train.Optimizer`** 而是手动 `tf.gradients`+`flatten_grads`（`:379-386`）+`MpiAdam`（`:389-390`），为的是 MPI 进程间 allreduce 梯度；polyak 软更新算子 `:398-399`（`polyak*target + (1-polyak)*main`，默认 0.95）。

## 三、外部连接

- **注入点**：`her/experiment/config.py:142` `make_sample_her_transitions(**her_params)` 造出采样器 → `config.py:170` 塞进 ddpg_params → `ddpg.py:104` 传给 ReplayBuffer。`her/replay_buffer.py:50` 在 `sample()` 里调用它——先在 `:47-48` 派生出 `o_2/ag_2`（下一时刻观测与已达目标）再交棒。
- **上游循环**：`her/her.py:38-46` —— 每 cycle：`rollout_worker.generate_rollouts()`（`her/rollout.py:50`）→ `policy.store_episode(episode)` → `n_batches` 次 `policy.train()` → `update_target_net()`。rollout 产出的 time-major episode 经 `her/util.py:114 convert_episode_to_batch_major`（`:122` swapaxes）转 batch-major 后入库。
- **网络与依赖**：`her/actor_critic.py:5 ActorCritic`——输入 `[o_norm, g_norm]` 拼接（`:29-31`），actor 是 `max_u*tanh(mlp)`（`:35-36`），critic 吃 `[o, g, u/max_u]`（`:39-44`）；`her/normalizer.py:10 Normalizer`（TF 变量版 running mean/std）；`common/mpi_adam.py` 的 MpiAdam。
- **配置源**：`config.py:100` `T = env._max_episode_steps`、`:103` `gamma = 1 - 1/T`、`:167` `clip_return = 1/(1-gamma)`（数值上=T）——三个量全部由 T 派生，一环扣一环。

## 四、数据流

一轮训练的数据之旅：`rollout.py:50 generate_rollouts` 走 T 步收集 `{o, u, g, ag, info_*}`（关键约定：`rollout.py:94-98` 任一并行环境 done 即 break——依赖环境 TimeLimit 恰为 T，保证 o/ag 恰好多一步）→ batch-major 化 → `ddpg.py:223` 按 episode 整条入 buffer（HER 必须**按 episode 存**，因为未来目标只能从同一条 episode 里找）→ `train()` 触发 `her/replay_buffer.py:37 sample` → 交给 `her_sampler.py:19` 的采样器：两级抽索引 → 80% 换成"本 episode 内未来某步实际达到的目标" → 用环境奖励函数重算 r → 返回 batch → `ddpg.py:278-279` 归一化/裁剪 → StagingArea → 图内 critic 拟合 `r + γ·Q_target(o_2, g_2, π')`、actor 朝提升 Q 爬坡 → MpiAdam 跨 19 个 MPI 进程均梯度 → polyak 软更新目标网。注意奖励计算发生在 **Python 侧采样时**而非图内——这是 HER 与普通 DDPG 数据管线最大的不同点。

## 五、设计决策

- **闭包而非类**：采样器只需要三个只读参数，用闭包烘焙 `future_p` 零开销；对比 deepq 的 PER（sum-tree 类），这里"策略"薄到不值得建类。
- **future 策略独此一家**：论文还提了 final/episode 两种重标记策略，本实现只做了 future 与 none——future 是论文报告里最稳的那个，也最容易实现（只需 ag 数组与 T）。
- **replay_k 连续化**：k 不是"每条普通样本配 k 条 HER 样本"的整数比，而是经 `:15` 融成 80% 这样的连续概率——采样器保持无状态、单次调用完成混合。
- **按 episode 存储是前提**：换 goal 需要访问同 episode 的任意未来步，transition 式 buffer（deepq 那种环形数组）做不到这一点——数据结构跟着算法走的教学案例。
- **手动梯度+MpiAdam**：19 进程 CPU 并行是论文的实验形态，TF 原生 optimizer 无法 allreduce，于是把梯度拍平成向量自管 Adam 状态（`:385-390`）；`her.py:128-138` 那段"单进程会跑但复现不了论文"的警告是配套伏笔。
- **return 只裁上界**（`:357`）：距离型奖励恒负、success 得 0，裁 `(-T, 0]` 既定界又不吃掉成功信号；`clip_pos_returns=True` 由 `config.py:166` 强制。
- **坑：模块级 DEMO_BUFFER**（`:20,:106-107`）：多 agent 实例会共享同一个演示缓冲区，是 BC 扩展（DDPG+ demonstrations, arXiv:1709.10089）仓促集成的痕迹——读代码时当反面教材。

## 六、新人提示

1. **上手顺序**：先读 her_sampler 63 行（配论文 Algorithm 1），再读 `replay_buffer.py`（40 行的 sample），最后带着"数据形状"问题进 ddpg.py。
2. **坑一：off-by-one 形状约定**。o/ag 是 T 步、u/g/info 是 T-1 步（`ddpg.py:98-101`），全靠 `rollout.py:94-98` 的 break 与环境 TimeLimit==T 的隐式契约维持；换环境时 T 对不上会得到费解的形状错误而非清晰报错。
3. **坑二：需要机器人环境包**。默认 env 是 `FetchReach-v1`（`her.py:181`），依赖 gym-robotics 独立安装；`configure_dims`（`config.py:186-201`）靠真实 step 一次探出 dict 观测维度，环境装不上会在更早处崩。
4. **坑三：pickle 策略别用于续训**。`__getstate__`（`ddpg.py:418-428`）剥掉了 buffer/优化器/图，注释明言 load 后只能推理。
5. **调参直觉**：`replay_k=4`（future_p=0.8）是论文推荐；稀疏奖励+HER 对 `n_batches`（每 cycle 训练批数）与 rollout 数的比值敏感，优先扫这两个。
6. **与后世库对照**：SB3 的 `HerReplayBuffer` 把本篇闭包做成了类，且支持 final/future/episode 三策略与 `handle_timeout_termination`；但"按 episode 存+采样时重标记+环境函数重算奖励"三要素与这 63 行完全一致。读懂它，T-DMAGIC/Demo-HER 等后续工作都是直线推广。
