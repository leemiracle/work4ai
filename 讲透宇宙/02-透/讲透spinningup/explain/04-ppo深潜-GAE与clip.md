# 04 PPO 深潜：GAE 与 clip surrogate

## 角色定位

`spinup/algos/pytorch/ppo/ppo.py`（377 行）是 Spinning Up 教学链的顶点。它不是独立写出的新文件，而是 `spinup/algos/pytorch/vpg/vpg.py`（349 行）的三处手术：重要性采样比 clip、多步梯度更新、近似 KL 早停。教学价值恰恰在这 28 行净差里——逐行 diff vpg 与 ppo，等于亲手推导"PPO 为什么比 VPG 稳"。它自称 `Proximal Policy Optimization (by clipping), with early stopping based on approximate KL`（ppo.py:93-95）。

## 内部结构

**PPOBuffer（ppo.py:12-84）**与 VPGBuffer（vpg.py:12-84）逐字相同，仅类名不同，docstring 自述用 GAE-Lambda（ppo.py:14-16）。核心是 `finish_path`（ppo.py:42-69）：先把 `last_val` 追加到奖励与值序列尾部做 bootstrap（ppo.py:59-60），然后两行完成 GAE——TD 残差 `deltas = rews[:-1] + gamma*vals[1:] - vals[:-1]`（ppo.py:63），再用 `core.discount_cumsum(deltas, gamma*lam)` 折合（ppo.py:64）。注意折扣因子是 **gamma×lam** 而非 gamma：λ-回报中相邻残差的权重按 (γλ)^l 衰减，这正是 GAE 公式的几何本质。`discount_cumsum` 实现在 `spinup/algos/pytorch/ppo/core.py:29`（scipy lfilter 加速）。值函数目标则是奖励-to-go：`ret_buf = discount_cumsum(rews, gamma)[:-1]`（ppo.py:67），`[:-1]` 剥掉追加的 last_val。`get()`（ppo.py:71-84）做跨 MPI 进程的优势归一化（ppo.py:80-81，`mpi_statistics_scalar`）并转 torch tensor（ppo.py:84）。

**compute_loss_pi（ppo.py:227-243）**是 clip surrogate 本体：`ratio = torch.exp(logp - logp_old)`（ppo.py:232）用对数差加指数代替概率除法（数值稳定）；`clip_adv = torch.clamp(ratio, 1-clip_ratio, 1+clip_ratio) * adv`（ppo.py:233）；`loss_pi = -(torch.min(ratio * adv, clip_adv)).mean()`（ppo.py:234）取未截断与截断两式的悲观下界——ratio 越界时梯度归零，策略单步最多赚 clip_ratio（默认 0.2，ppo.py:89）。副产品指标：approx_kl（ppo.py:237）、clipfrac（ppo.py:239-240）。对照组 vpg.py:216 是纯策略梯度 `-(logp * adv).mean()`，没有 ratio——因为 vpg 只对旧数据走一步，无需修正分布偏移。

**update（ppo.py:257-291）**：`data = buf.get()`（ppo.py:258）一次取出全批；策略循环 `for i in range(train_pi_iters)`（ppo.py:265，默认 80）每步都在**整个 epoch 数据**上算损失（ppo.py:267）并做一次梯度步（ppo.py:272-274），近似 KL 经 `mpi_avg` 跨进程平均后超过 `1.5 * target_kl` 即早停（ppo.py:268-271，target_kl=0.01 在 ppo.py:91）。**甄别要点**：这**不是** mini-batch 多 epoch——仓库自己的 `docs/algorithms/ppo.rst:43` 都写 "usually minibatch SGD"，PPO 论文惯例也是切 minibatch 多轮遍历；Spinning Up 有意省掉采样循环，用"全批 80 步 + KL 早停"等价地约束每次更新的总步幅，属教学取舍而非笔误。值函数随后全批走 80 步（ppo.py:279-284）。

## 外部连接

上游依赖 `ppo/core.py`（MLPActorCritic、`combined_shape` core.py:11、`discount_cumsum` core.py:29）、`mpi_pytorch.mpi_avg_grads`（ppo.py:273/283 同步多进程梯度）、`logx.EpochLogger`。与姊妹算法的关系全是"减法"：vpg.py:216 无 clip、vpg.py:246-250 策略只更新一步；signature 差异集中在 ppo.py:89-91（多出 clip_ratio、train_pi_iters、target_kl，vpg.py:89-91 无此三参）。日志也多两列 ClipFrac/StopIter（ppo.py:351-352）。

## 数据流

主循环（ppo.py:298-329）：`ac.step` 采样动作并顺带得 v 与 logp（ppo.py:300）→ `buf.store(o, a, r, v, logp)`（ppo.py:307）——**logp 必须在采集时落盘**，它就是后面 compute_loss_pi 里的 `logp_old`，是重要性采样的锚点；更新后策略已变，无法补算。终局或 epoch 截断时（ppo.py:313-317），若非真终局则重估 V 做 bootstrap（ppo.py:321-322），`buf.finish_path(v)`（ppo.py:325）触发 GAE。epoch 末 `update()`（ppo.py:337）消费整批数据。

## 设计决策

三件事决定了"PPO 味"：ratio 形式让旧数据可被多步复用；clip 是悲观下界而非惩罚项，保证更新单调不炸；早停阈值取 1.5×target_kl 而非 target_kl 本身，留出统计噪声余量。另一个易错默认值：Buffer 构造器签名里 lam=0.95（ppo.py:19），但算法默认 lam=0.97（ppo.py:90）并在实例化时覆盖（ppo.py:224），实际生效 0.97。

## 新人提示

推荐读法：先读 vpg 再开 ppo 做 diff，28 行差异就是全部增量。跑 `python -m spinup.algos.pytorch.ppo` 默认 HalfCheetah-v2（ppo.py:359）。想复刻论文级 PPO 需自行加 minibatch 采样循环；想知道自己吃透没有，去做 exercise1_2（见篇 6）。警告：logp_old 存 numpy float32（ppo.py:26），与更新期 `ac.pi(obs, act)` 的 logp 必须同分布定义——换策略参数化（如 state-dependent log_std）时两者要一起动。
