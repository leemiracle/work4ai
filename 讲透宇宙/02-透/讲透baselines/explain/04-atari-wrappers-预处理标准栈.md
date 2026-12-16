# 04 · atari_wrappers.py —— Atari 预处理标准栈

> 源码：`baselines/common/atari_wrappers.py`（290 行）。这是整个 baselines 乃至深度 RL 史上被复刻最多的文件之一——从 DQN Nature 论文到 IMPALA、从 stable-baselines3 到 CleanRL，"84×84 灰度 + 跳帧 + 帧堆叠"这套组合的全部出处都在这 290 行里。

## 一、角色定位

Atari 2600 游戏的裸输出是 210×160×3 的彩色帧，直接喂给任何算法都不可训。本文件把裸 ALE 环境逐层包装成深度 RL 可消费的标准形态，是**所有 Atari 实验的公共入口**：`make_atari()` 负责"物理层"（起手随机化 + 跳帧），`wrap_deepmind()` 负责"语义层"（生命截断、奖励裁剪、图像缩放、帧堆叠）。仓内 deepq/ppo1/a2c/acer/acktr 五大算法族的 Atari 入口最终都汇聚到这两个工厂函数。

## 二、内部结构

**入口工厂（先记住调用顺序）**

- `atari_wrappers.py:266 make_atari` —— 三步：`gym.make` 后 **`assert 'NoFrameskip' in env.spec.id`**（`atari_wrappers.py:268`）强制使用无跳帧版本（跳帧逻辑必须自己控制而非交给 ALE 内置的非确定性跳帧）；套 `NoopResetEnv(noop_max=30)`；套 `MaxAndSkipEnv(skip=4)`；可选套本仓自带 `TimeLimit`（`atari_wrappers.py:9` 从 `.wrappers` 导入，`common/wrappers.py:3`）。
- `atari_wrappers.py:275 wrap_deepmind` —— 语义层五连：`EpisodicLifeEnv` → 有 FIRE 键则套 `FireResetEnv`（判定在 `atari_wrappers.py:280`）→ `WarpFrame` → 可选 `ScaledFloatFrame` → `ClipRewardEnv` → 可选 `FrameStack(4)`。

**九个构件逐个看**

1. `atari_wrappers.py:12 NoopResetEnv`：reset 时执行 1~30 次动作 0（`atari_wrappers.py:29` 用 `np_random.randint(1, noop_max+1)`），把固定开局打散成数千个起手状态，否则 agent 只会背板。`atari_wrappers.py:21` 断言动作表首位必须是 `NOOP`。
2. `atari_wrappers.py:41 FireResetEnv`：Breakout 等游戏开局必须按 FIRE 才发球。`atari_wrappers.py:50` 执行动作 1，若触发 done 则重开；`atari_wrappers.py:53` 再补一步动作 2——这是沿用原版 DQN 代码的历史写法（对应"发球后再按一次方向/发射键"的场景），读代码时别当成 bug。
3. `atari_wrappers.py:61 EpisodicLifeEnv`：**丢一条命=episode 结束**。`atari_wrappers.py:75` 直接读 `env.unwrapped.ale.lives()`，`atari_wrappers.py:76-80` 检测命数下降即置 `done=True`（`lives > 0` 条件防 Qbert 那种在 lives==0 停留几帧的游戏重复触发）。reset 侧（`atari_wrappers.py:84-95`）更妙：`was_real_done` 为假时不真 reset，只 `step(0)` 推进一帧——真游戏状态没动，learner 眼里却是独立新局。
4. `atari_wrappers.py:97 MaxAndSkipEnv`：动作重复 4 次、奖励求和（`atari_wrappers.py:113`），并只缓存**最后两帧原始帧**（`atari_wrappers.py:111-112` 的 `skip-2`/`skip-1` 条件），`atari_wrappers.py:118` 逐像素取 max。Atari 硬件每帧只能画有限个 sprite，物体会隔帧闪烁，取 max 才能把"上一帧有、这一帧没有"的子弹拼回来。
5. `atari_wrappers.py:125 ClipRewardEnv`：`atari_wrappers.py:131` 一行 `np.sign(reward)` 把奖励压到 {+1,0,-1}。各游戏分值从 0.1 到上千不等，取符号统一了梯度量级。
6. `atari_wrappers.py:134 WarpFrame`：`atari_wrappers.py:173` cv2 灰度化 + `atari_wrappers.py:174-176` INTER_AREA 缩放到 84×84（Nature DQN 标准尺寸）；`atari_wrappers.py:164` 断言输入必须是 uint8 三维帧。`dict_space_key` 参数是给 dict 观测环境开的旁门。
7. `atari_wrappers.py:188 FrameStack`：`atari_wrappers.py:200` 用 `deque(maxlen=k)` 滚动缓存，reset 时（`atari_wrappers.py:204-208`）用同一帧填满 k 格。单帧无速度信息、不满足马尔可夫性，堆 4 帧补回运动信息。观测空间通道维 ×k（`atari_wrappers.py:202`）。
8. `atari_wrappers.py:219 ScaledFloatFrame`：除以 255 转 float32。`atari_wrappers.py:225-227` 的注释自曝其短——它会击穿 LazyFrames 的省内存机制，所以只在 buffer 较小时用。
9. `atari_wrappers.py:229 LazyFrames`：FrameStack 返回的不是 ndarray 而是这个惰性容器，相邻观测共享的帧只存引用，`_force()`（`atari_wrappers.py:241-245`）到建模前才真正 concatenate。DQN 百万级 replay buffer 下省 ~4 倍内存。`atari_wrappers.py:237` 的 docstring 玩笑值得一看："You'd not believe how complex the previous solution was."

文件头两处防御：`atari_wrappers.py:3` `os.environ.setdefault('PATH', '')` 防 cv2 误加载系统 Qt 插件；`atari_wrappers.py:8` 关闭 OpenCL 保证确定性。

## 三、外部连接

**被谁调用**：总入口是 `common/cmd_util.py:75`（`make_env` 中 `env_type=='atari'` 分支调 `make_atari`）和 `cmd_util.py:93`（`wrap_deepmind(env, **wrapper_kwargs)`）——a2c/acer/acktr/ppo2 的向量化环境都从这里出厂；直接调用者还有 `ppo1/run_atari.py:23,30`、`deepq/experiments/train_pong.py:9`，以及 `deepq/__init__.py:6-8` 的 `wrap_atari_dqn`（**frame_stack=True, scale=False 是 DQN 的标准姿势**）。`common/retro_wrappers.py:212 wrap_deepmind_retro` 是同款思想的 Retro 游戏变体。

**调用了谁**：gym 的 Wrapper/RewardWrapper/ObservationWrapper 三件套（三种包装基类的语义分工本身就是本文件的教科书点）；cv2；本仓 `.wrappers.TimeLimit`。

**下游消费者**：84×84×4 的 uint8 帧正好对上 `baselines/common/models.py:15 nature_cnn` 的输入约定——注意 `models.py:19` 里 `tf.cast(...)/255.` **在网络内部做缩放**，这就是 `scale=False` 的底气：buffer 保持 uint8+LazyFrames 省内存，缩放留给计算图。

## 四、数据流

以 DQN 训练一步为例：agent 发出动作 → `FrameStack.step`（`atari_wrappers.py:210-213`）→ `ClipRewardEnv`（+3 分变 +1）→ `WarpFrame`（210×160×3 → 84×84×1）→ `MaxAndSkipEnv.step`（底层连走 4 帧、奖励求和、末两帧取 max）→ ALE。观测反向穿过同一条链，最终 `FrameStack._get_ob`（`atari_wrappers.py:215-217`）交出 `LazyFrames([f1..f4])`——它进 replay buffer 时还是引用语义，只有被采样进 batch、经 `np.array()` 物化时才膨胀成 84×84×4 数组喂给 nature_cnn。

一个易忽略的细节：`cmd_util.py:87` 的 `Monitor`（记录真实得分曲线）套在 `wrap_deepmind` **之内**，所以 Monitor 看到的是未裁剪、按真局（整条命）结算的世界——日志里的"mean 100 episode reward"是真实游戏分数，而 learner 感知的是裁剪奖励+伪 episode，两套账并行不悖。

## 五、设计决策

- **为什么断言 NoFrameskip**：ALE 内置 frameskip 模式在重复动作间有随机闪烁语义，学术对照要求人人自建确定性 skip 栈，`atari_wrappers.py:268` 从源头堵死混用。
- **EpisodicLife 的价值传播账**：伪 episode 把几百步的游戏拆成几十步的"命"，TD 误差传播距离大幅缩短，`atari_wrappers.py:64` 的注释直说 "it helps value estimation"；代价是丢掉跨命策略（Breakout 多命彩蛋场景），所以**评测时通常关掉它**（`episode_life=False`）。
- **奖励裁剪的哲学**：牺牲分数信息换取跨游戏可迁移的超参（一套 lr/batch_size 通吃 57 游戏），这是"基准库"身份的决定。
- **LazyFrames 而非预物化**：接口层面用 `__array__`（`atari_wrappers.py:247`）伪装成 ndarray，调用方零改动——用协议而非继承换内存，是本仓最漂亮的一处工程。
- 已钉版勘误旁证：`acer/policies.py:3` 从 `baselines.common.policies` 导入 `nature_cnn`，但该符号实际住在 `models.py:15`——acer 这条从 a2c 拷贝的代码是断链死代码（本仓工人已实证），读 Atari 相关 import 时以 `models.py` 为准。

## 六、新人提示

1. **上手顺序**：先跑 `make_atari('PongNoFrameskip-v4')` 观察 wrapper 链（`env.unwrapped` 层层下钻），再逐个注释掉一层看训练崩成什么样——比读十篇博客都直观。
2. **坑一：忘了 NoFrameskip**。用 `Pong-v4` 会在 `atari_wrappers.py:268` 直接 assert 失败，这是特性不是 bug。
3. **坑二：观测类型**。stack 后拿到的是 LazyFrames，直接 `assert obs.shape` 会隐式物化（没问题），但拿它做 `obs == obs2` 比较永远为 False。
4. **坑三：评测口径**。训练要 `episode_life=True, clip_rewards=True`，评测享受 `episode_life=False`（否则分数不可比）；官方 enjoy 脚本就是这么切的。
5. **与后世库对照**：SB3 的 `AtariWrapper`（gymnasium 版）逐条对应本文件九个构件，差异主要在灰度系数（ITU-R BT.601 权重 vs cv2 默认）与 terminal-on-life-loss 的默认值；CleanRL 的 `AtariPreprocessing` 同源。看懂这 290 行，等于拿到了半个深度 RL 预处理史的地图。
