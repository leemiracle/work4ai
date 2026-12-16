# 05 · deepq/build_graph.py —— 值函数族计算图与训练循环

> 源码：`baselines/deepq/build_graph.py`（449 行）+ `baselines/deepq/deepq.py`（332 行训练循环）。前者是"DQN 的一切数学"——ε-greedy、Double Q、Huber 损失、目标网络全部织进一张 TF1 静态图；后者是把这张图转起来的驱动代码。两文件合起来就是现代 DQN 的完整骨架，SB3 的 `dqn.py` 至今仍是它的 PyTorch 翻译版。

## 一、角色定位

deepq 家族（deepq/acer 等离线值方法）的"图工厂"。本仓是 TF1 时代"先建图后编译"哲学的典范：`build_train()` 一次性把 act/train/update_target 三组操作编译成三个可调用函数返回，训练循环里**再无任何图构造代码**。`deepq/__init__.py:2` 将 `build_act, build_train` 导出为公共 API；`deepq/deepq.py:201` 是它的唯一仓内主消费者，`deepq/experiments/custom_cartpole.py:30` 演示了绕过 learn 直接使用三件套的姿势。文件头 1-95 行的 docstring 是极好的算法文档（Bellman 公式在 `build_graph.py:55`，目标网络滞后策略在 `build_graph.py:91-93`）。

## 二、内部结构

**build_graph.py 四个工具 + 三个 builder**

- `build_graph.py:100 scope_vars` / `:121 scope_name` / `:126 absolute_scope_name`：按变量域收集变量的三件套，参数噪声用。
- `build_graph.py:131 default_param_noise_filter`：只扰动名字含 `fully_connected` 的变量（`build_graph.py:135`）——卷积层是特征提取器不扰动，全连接层才是策略本体。
- `build_graph.py:146 build_act`：ε-greedy 采样图。三个反直觉设计：①ε 不是 placeholder 而是**图内变量**（`build_graph.py:181` `tf.get_variable("eps", ...)`），更新 ε 走 `build_graph.py:192` 的条件 assign 操作，免得每次调用都传参；②ε-greedy 的随机性全部织进图（`build_graph.py:186-189`：随机动作、随机掩码、`tf.where` 选择）；③`build_graph.py:193-196` 用 `U.function`（定义于 `common/tf_util.py:137`，Theano 风格的 function 编译器）+ `givens` 绑默认值，返回一个普通 Python 函数。
- `build_graph.py:202 build_act_with_param_noise`：参数空间噪声探索（Plappert et al. 2017）。图里并存**三份 Q 网络**：原版 `q_func`（`build_graph.py:251`）、扰动版 `perturbed_q_func`（`:254`，rollout 实际用它）、自适应版 `adaptive_q_func`（`:277`）。`perturb_vars`（`:258-272`）把原版变量加高斯噪声赋给扰动版；自适应机制在 `:279-287`——用 softmax 后的 KL 散度度量扰动强度，KL 低于阈值就 ×1.01 加码、超过就 ÷1.01 收敛（`:283-286`）。
- `build_graph.py:317 build_train`：核心。逐段看：
  - 占位符组 `:380-385`：obs_t/action/reward/obs_tp1/done/weight 六件套。
  - **参数共享**：`build_graph.py:388` `q_t = q_func(..., scope="q_func", reuse=True)`——与 build_act 时代码建出的 q_func 是**同一批变量**，这是 reuse 语义的关键一环。
  - 目标网络独立域 `:392` `target_q_func`；取已执行动作的 Q 值用 one_hot 点积技巧 `:396`（`reduce_sum(q_t * one_hot(act_t_ph))`，等价于 gather 但免动态索引）。
  - **Double Q** `:399-404`：在线网选动作（`:401` argmax）、目标网估值（`:402`），解耦选择与评估抑制过估计；`double_q=False` 时退化为 `:404` 的普通 max。
  - done 掩码 `:405` `(1.0 - done_mask_ph) * q_tp1_best`——终止状态的 bootstrap 值清零。
  - Bellman 右端 `:408`、**td_error 套 `tf.stop_gradient`**（`:411`，目标不回传梯度）、Huber 损失（`:412`，实现于 `tf_util.py:39`）、重要性权重加权 `:413`。
  - 梯度裁剪 `:416-421`：逐变量 `clip_by_norm` 后再 `apply_gradients`。
  - 目标网络硬拷贝 `:427-430`：**两侧变量按 name 排序后 zip**——排序保证 main 与 target 逐一对齐，删掉 sort 就会静默错位。
  - 编译返回 `:433-449`：train（输出 td_error）、update_target、debug 字典 `{'q_values': ...}`。

**deepq.py 训练循环骨架**

- `deepq.py:23 ActWrapper`：act 函数的可序列化外壳。`save_act`（`:55-72`）把 TF checkpoint 打成 zip 再与构造参数一起 cloudpickle——`load_act`（`:30-44`）靠 `deepq.build_act(**act_params)` 重建图后灌权重。`step()`（`:49-53`）特意弹掉 `S`/`M` 两个 RNN 专用参数，让 DQN 假装兼容向量化策略接口。
- `deepq.py:95 learn`：默认超参（lr=5e-4、buffer 5 万、train_freq=1、target 更新 500）是**小车杆量级**的，Atari 脚本必须整体覆盖。
- `deepq.py:194-199`：`make_obs_ph` 闭包先捕获 `observation_space` 再关闭——注释明说是防 cloudpickle 连环境对象一起序列化。
- `deepq.py:201-209`：build_train + `grad_norm_clipping=10`；`:220-229` 按开关建普通/优先级 buffer（α=0.6、β₀=0.4）；`:231-233` 线性 ε 退火（1.0→0.02，前 10% 步数走完）；`:236-237` 初始化后**立刻硬拷一次目标网**。
- 主循环 `:259-330`：`:278` 动作采样（注意 `np.array(obs)[None]` 升维成 batch=1）；`:283` `float(done)` 入库；`:292-303` 每 train_freq 步采 batch 训练，优先级模式下 `:302` 用 `np.abs(td_errors)+eps` 回写优先级；`:305-307` 每 500 步硬拷目标网；`:318-326` 只存"百局均分创新高"的 checkpoint，训练结束 `:327-330` 回读最优模型。

## 三、外部连接

- **上游**：`deepq/models.py:5 build_q_func` 传入的 q_func——注意默认 `dueling=True`，value 流与 advantage 流在 `models.py:29-40` 分头建头再合成（`state_score + action_scores_centered`）；卷积主干默认 `models.py:15 nature_cnn`。占位符由 `deepq/utils.py:41 ObservationInput` 生成（uint8 帧的 /255 缩放藏在 `common/input.py` 的 encode 阶段）。
- **平级**：`deepq/replay_buffer.py:7 ReplayBuffer`（`:24 add`/`:45 sample`）与 `:71 PrioritizedReplayBuffer`（`:117 sample(beta)`/`:169 update_priorities`，sum-tree 采样+IS 权重）；`common/schedules.py:76 LinearSchedule`。
- **被谁调用**：`deepq/__init__.py:2-3` 导出；run 脚本经 `baselines/deepq` 包名走 `learn()`。
- **族内旁支**： categorical（C51）/quantile regression 变体在本目录各有实现，与 build_graph 共用 replay_buffer 与本篇的训练循环骨架。

## 四、数据流

一次典型步（t=1000 之后）：`obs` → `deepq.py:278` `act(np.array(obs)[None])` → 图内 `build_graph.py:184` argmax 与 `:188-191` ε-greedy 分支 → action → `env.step`（`deepq.py:281`）→ 五元组 `:283` 入 buffer。训练侧：`:295-298` 采样 batch（优先级模式带回 IS 权重与索引）→ `train()`（`:300`）→ 图内一次前向双网（在线 `:388`、目标 `:392`）→ Double Q 目标 `:399-405` → td_error（`:411`，即函数返回值）→ Huber+IS 加权 `:412-413` → 裁剪梯度+Adam `:416-421` → 返回 td_error → `:302-303` 回写优先级。每 500 步 `update_target()` 把在线网硬拷进目标网（`:427-430` 的 assign 组）。整条流水线中 ε 的最新值也随 act 调用经 `:192` 的 assign 操作流式更新，Python 侧无需管理。

## 五、设计决策

- **"图工厂"范式**：把算法数学与训练循环彻底分离，learn() 里没有一行 tf 代码。代价是 TF1 心智负担（session/scope/reuse 三座大山），收益是 act/train/update_target 编译后零开销、参数共享由 `:388` 的 `reuse=True` 一词完成。
- **ε 进图**（`:181`）：与其每步喂 placeholder，不如把超参做成变量、用 `givens={update_eps_ph: -1.0}` 的默认"不更新"语义（`:195`），调用面保持简洁。
- **Double Q 默认开**（`:318` 签名 `double_q=True`）：注释直言 "it is a good idea to keep it enabled"——2015 年后的共识。
- **Huber+IS 权重成对出现**（`:412-413`）：Huber 削离群 TD 误差，IS 权重矫正优先级采样的分布偏移；普通 buffer 时 `deepq.py:299` 传全 1 退化。
- **硬拷 vs 软更新**：DQN 每 500 步整网替换（`:427-430`），与 HER/DDPG 的 polyak 软更新（见 06 篇）是值方法两大流派的对照实验。
- **最优 checkpoint 策略**（`:318-330`）：只在高分时落盘、结束回读——把"早停"做成了默认行为，评测者拿到的永远是训练途中的最佳点。

## 六、新人提示

1. **上手顺序**：先读 `build_graph.py:51-95` 的 docstring（一份迷你 DQN 论文），再顺 build_train 的行号注释读数学，最后才碰 deepq.py 的循环。
2. **坑一：TF1 专属**。本文件重度依赖 `tf.contrib` 与 session 语义，TF2 下 `tf.compat.v1` 也救不全；想跑通请装 TF≤1.15。
3. **坑二：默认超参是玩具量级**。`deepq.py:98-110` 的 buffer 5 万/总步 10 万针对 CartPole，Atari 需要 buffer 1e6、exploration_fraction 0.1/总步 1e7、frame_stack=True（见 04 篇 `deepq/__init__.py:8`）。
4. **坑三：reuse 网络的变量域敏感**。自定义 q_func 时若忘记在 build_act 与 build_train 用同一 scope 名，`:388` 的 reuse 会抛 VariableNotFoundError——先想清楚"谁先建变量"。
5. **坑四：`save_act` 的 pickle 不跨版本**。cloudpickle 里封了 make_obs_ph 闭包，环境升级或代码改名后可能反序列化失败；长期存档用 `save()`（`:74-75`，纯 TF checkpoint）。
6. **与后世库对照**：SB3 DQN = 本篇骨架 + PyTorch（`q_target.next_parameters` 取代 update_target 硬拷，`batch_idxes` 回写优先级逻辑同形）；RB 的 sample 语义（无替换 vs 有替换）是复现差异的高发区。读通 build_train 的 399-413 十几行，DQN/Double-DQN/Dueling-DQN/PER 四篇论文的代码面就全部覆盖了。
