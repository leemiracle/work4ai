# OpenAI Spinning Up 仓库入门指南（ONBOARDING）

> 仓库：`/usr-data/data2/repos/agent-repos/openai/spinningup`（commit 038665d6，v0.2.0）
> 图谱：278 节点 / 555 边 / 15 层 / 14 步 tour。所有行号锚均经源码核实。

## 一、项目定位与教育哲学

Spinning Up 是 OpenAI 2018 年的深度 RL 教育项目（作者 Joshua Achiam，TRPO 一作），`readme.md` 写明 Maintenance 状态。它不是生产级 RL 库，而是五类学习资产：RL 入门教程、成长指南（`spinningup.rst`）、关键论文清单、六算法参考实现、习题体系。

一切取舍的钥匙在 `docs/user/introduction.rst`：**代码为教学而写，可读性优先于性能**——无观测归一化/正则化/环境向量化，"实现短"是特性，主文件均在 300 行上下。技术栈 2018 钉版（`setup.py:29-30`：`tensorflow>=1.8.0,<2.0`、`torch==1.3.1`）。**双后端并排实现同一算法本身就是教学设计**：对照动态图（PyTorch）与静态图（TF1）两种范式下的同一份 RL 数学。方法论核心：学 RL 靠"读代码—抄代码—改代码"，习题就是"改"的脚手架。

## 二、仓库地图：双后端对称布局

```
spinningup/
├── setup.py/.travis.yml        # 根配置
├── spinup/{__init__,run,user_config,version}.py
│   ├── algos/pytorch/{vpg,trpo,ppo,ddpg,td3,sac}/
│   ├── algos/tf1/{vpg,trpo,ppo,ddpg,td3,sac}/
│   ├── examples/{pytorch,tf1}/   # 教学示例
│   ├── exercises/{pytorch,tf1}/  # 习题体系
│   └── utils/                    # 共享基础设施
├── docs/    # 教学站 36 篇 rst
└── test/test_ppo.py
```

`algos/` 下**完美对称**：六算法×双后端=12 个同名目录，可逐文件对照。但内容物不同——**tf1 每目录三件套**（`__init__.py`+`core.py`+主文件），**pytorch 只有两件、无 `__init__.py`**（靠 Python3 命名空间包导入，盘点时别按 tf1 模板要求它）。`spinup/__init__.py:6` 起 barrel 把 12 入口别名为 `vpg_pytorch`/`vpg_tf1` 等（tf1 6-11 行、pytorch 13-18 行）并静默 TF1 弃用告警。配置单点 `user_config.py`：`DEFAULT_BACKEND`（`user_config.py:6`）——**五算法默认 pytorch，唯独 `trpo:'tf1'`**（PyTorch 版未实现，见第七节）；`DEFAULT_DATA_DIR`（`:16`）定输出根目录。图谱最高枢纽是 `run_utils.py`（fanIn 21）与 `logx.py`（fanIn 19）：12 个算法入口全汇于此。

## 三、核心架构：core.py + 算法主文件二分模式

全仓唯一组织模式：**core.py 只放网络构件**（actor-critic+搭网，无训练逻辑；PyTorch 侧 nn.Module 类，`Actor` 抽象基类在 `spinup/algos/pytorch/vpg/core.py:47`；TF1 侧 placeholder 进符号图出的函数族），**主文件只放训练循环**（Buffer+损失+update）。

以 VPG 为标本：`vpg()`（`vpg.py:88`）里策略损失即教科书一行 `-(logp*adv).mean()`（`compute_loss_pi`，`vpg.py:211`），`VPGBuffer`（`:12`）算 GAE-Lambda。其余算法在此原型上做增量，增量恰是论文贡献点：

- **PPO**=VPG+多轮小批量+clip：`ppo.py:233` 直译 clipped surrogate，`:237` approx_kl 早停。
- **TD3**=DDPG+三件套三行锚：target 平滑噪声 `td3.py:192`、双 Q 取 min `:200`、延迟更新 `:238`。
- **SAC**=最大熵：backup 含熵项 `sac.py:194`，策略损失 `:216`。
- **DDPG**=TD3 前身（确定性+单 Q，无防过估计），故成习题 2.2 的 bug 载体。

注意教学性重复：`pytorch/ppo/core.py` 与 `vpg/core.py` **逐行相同**（diff 零输出）——目录自包含便于学员单目录读全，代价是重构需多点同步。

## 四、共享基础设施：logx / MPI 三件套 / run_utils

**logx.py 记录中枢**：`Logger`（`logx.py:71`）管输出目录/config.json/双格式存档；子类 `EpochLogger`（`:303`）管 epoch 节奏：`store()`（`:332`）存标量→`log_tabular()` 声明列→`dump_tabular()` 落盘 progress.txt 一行。统计口径 **MPI 全进程**，多进程时 EpRet 均值天然涵盖所有 worker，算法代码零并行统计。

**MPI 数据并行底座**：`mpi_fork`（`mpi_tools.py:6`）以 `mpirun -np N` **重启自身**派生 worker（`:31` 组命令行，借自 Baselines）——`--cpu 4` 实为进程树换血；`mpi_statistics_scalar`（`:70`）供全局统计。PyTorch 侧 `mpi_pytorch.py` 三函数：`setup_pytorch_for_mpi:8`（均分线程）、`mpi_avg_grads:20`（Allreduce 均梯度）、`sync_params:29`（广播参数），用法 `zero_grad→backward→avg→step`。TF1 侧 `mpi_tf.py:29` `MpiAdamOptimizer` 把梯度平均埋进 `compute_gradients`、同步埋进 `apply_gradients`——静态图下并行长在优化器里，与 PyTorch 显式三步是范式对照。

**run_utils.py 实验编排**：`setup_logger_kwargs`（`:25`）生成 seed/时间戳目录；`ExperimentGrid`（`:240`）把 `add()`（`:306`）多值参数笛卡尔展开、shorthand 命名、逐变体 `run()`（`:480`）；`call_experiment`（`:89`）是隔离执行器——thunk 经 `cloudpickle.dumps`（`:165`）+base64/zlib 成字符串，交 `run_entrypoint.py` 子进程反序列化执行，**一次实验一个进程**，杜绝全局状态在网格实验间泄漏。

## 五、docs 教学体系：rl_intro 四讲+算法页+练习

36 篇 rst 的 Sphinx 站（`index.rst` 五 toctree；`conf.py` Mock 重依赖可建站）。理论主干 **rl_intro 四讲**：Part1 `rl_intro.rst`（451 行）MDP/V/Q/优势/Bellman；Part2 `rl_intro2.rst` 算法族谱分支图；Part3 `rl_intro3.rst`（476 行）策略梯度→VPG 实操，衔接 `examples/pytorch/pg_math/` 两脚本（`1_simple_pg.py` 整条回报和→`2_rtg_pg.py` reward-to-go，两步演进演示降方差）；Part4 前沿收尾。**算法页**六篇统一结构：动机→关键方程→伪代码→双后端 autofunction。**练习**：Set1 填空式（1.1 高斯 log 似然、1.2 策略构件、1.3 TD3 骨架挖空计算图），跑文件自动对照 solutions 判分；Set2 诊断式（2.1 调参救 Hopper、2.2 见勘误二）。另有 `extra_pg_proof1/2.rst` 推导补遗、`bench.rst` 五算法对照页（vs Stable Baselines）与 `keypapers.rst` 论文清单。

## 六、数据流：一次 `python -m spinup.run` 调用的完整旅程

以 `python -m spinup.run ppo --env HalfCheetah-v2 --cpu 4` 为例，七站：①**CLI 解析**：`run.py` 的 `--key[val]` 糖语法，值经 `process`（`run.py:65`）**eval 求值**（`--hid '[32,32]'` 可传列表），`:111` 起短旗标糖展开。②**网格展开**：单值也是单变体，多值笛卡尔积，各占输出目录。③**进程派生**：`run_utils.py:159` 触发 `mpi_fork(4)`，mpirun 重启自身成 4 进程。④**子进程隔离**：注入 seed/logger_kwargs 的 ppo 调用序列化（`:165`）后 subprocess 执行。⑤**算法主循环**：`ppo()`（`ppo.py:88`）采样→GAE→多轮小批量 clip 损失（`:233`）→`mpi_avg_grads`→step→`sync_params`。⑥**落盘**：EpochLogger 每 epoch 写 progress.txt 一行；config.json 存超参；`pyt_save/`（TF1 为 `tf1_save/`）周期存 checkpoint。⑦**消费回放**：`plot` 画曲线；`test_policy` 走 `utils/test_policy.py:11` `load_policy_and_env`——自动嗅探存档格式分派 `load_pytorch_policy:92`/`load_tf_policy:67`，恢复环境渲染回放。

## 七、双后端差异与勘误表

结构性差异（范式对照非缺陷）：TF1 一切符号图、并行长在 MpiAdamOptimizer；PyTorch 一切命令式、显式三步并行。SAC 的 log_std 参数化也不同（PyTorch 网络内 Parameter vs TF1 独立变量，均裁剪 [-20,2]）。

**六条勘误钉版**（均源码实证）：

1. **PyTorch TRPO 是占位桩非实现**：`algos/pytorch/trpo/trpo.py` 全文 4 行，打印 "TRPO has not yet been implemented in PyTorch" 后 `raise NotImplementedError`（`trpo.py:2`）。完整 TRPO 仅 TF1 版（`tf1/trpo/trpo.py:92`）：共轭梯度解 Hx=g（`:246` hvp 建 Fisher 向量积）+回溯线搜索，`algo` 参数支持 `'trpo'/'npg'` 双模式（`:298`/`:302` 分叉，npg 无线搜索与硬 KL）。`trpo_pytorch(...)` 运行时直接炸。
2. **exercise2_2 题面即 "Silent Bug in DDPG"**（`exercise2_2.py:9`），教学设计非真 bug：`BuggedMLPQFunction`（`:36`）forward（`:43`）故意**不带 squeeze**；正品 `algos/pytorch/ddpg/core.py:43` 是 `torch.squeeze(q,-1)` 且注释 "Critical to ensure q has right shape"。机制：Q 输出 (N,1) vs 期望 (N) 广播不报错但学习曲线静默劣化，学员跑对照实验定位根因，无需写代码。
3. **SAC alpha 双后端均固定 0.2**：PyTorch（`sac.py:47`）与 TF1（`tf1/sac/sac.py:44`）签名默认值，**均无自动温度调节**，别当可学习参数。
4. **`pytorch/ppo/core.py` 与 `vpg/core.py` 逐行相同**（diff 零输出；TF1 侧 vpg/ppo 亦然），重构需同步多份。
5. **rl_intro 是四讲非三讲**（rl_intro.rst/rl_intro2/rl_intro3/rl_intro4 四文件齐备，Part4 短收尾常被漏数）。
6. **pytorch 算法目录无 `__init__.py`**（命名空间包）vs **tf1 三件套**——两侧目录结构不对称。

环境提醒：钉死的 `torch==1.3.1`/`TF<2.0` 在现代 Python 直接装大概率失败，MuJoCo 还需 150/200 授权；本仓主要作**阅读与教学资产**。

## 八、新人上手路线（tour 14 步）

t01 readme→t02 包全景（`__init__.py`）→t03 CLI（run.py）→t04 记录器（logx）→t05 MPI 三件套→t06 VPG 原型→t07 PPO（顺访 trpo 桩）→t08 off-policy 三兄弟（sac/td3/ddpg）→t09 TF1 对照（唯一完整 TRPO 在此）→t10 pg_math 演进→t11 练习体系→t12 rl_intro 四讲→t13 算法页+bench→t14 上手手册（installation/running/saving_and_loading）。

按背景切入：**RL 新人**t12→t10（跑通最简策略梯度）→t06→t11（Set1 自动判分闭环）→t07/t08；**工程师**t03→t04→t05→第六节数据流真跑一遍 CartPole，吃透 MPI 换血与子进程隔离；**研究者**t06-t09 双后端对照→`spinningup.rst` 方法论→`keypapers.rst`→Set2 的 2.2（静默 bug 诊断，从"会跑"到"会调"的分水岭）。

心法：此仓价值不在"又一份 PPO"，而在**每份实现短到能整体装进脑子、理论-代码-习题三线闭环**——开着 `docs/algorithms/ppo.rst` 伪代码页对照 `ppo.py` 逐行走，几乎每行伪代码在源码都有一一对应，这是它被无数 RL 课程选作教材的原因。
