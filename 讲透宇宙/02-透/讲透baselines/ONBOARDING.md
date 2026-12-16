# openai/baselines 上手指南（ONBOARDING）

> 图谱基座：`.understand-anything/knowledge-graph.json`（561 节点 / 1424 边 / 16 层 / 16 步 tour，validator 0 issues，fingerprints 169 文件 @ea25b9e8）。本文锚全部源码核实（2026-11-16）。

## 1. 一句话定位与全局地图

openai/baselines 是 OpenAI 官方强化学习基线算法库（TensorFlow 1.x 实现，2017–2019 活跃，现处维护模式），收录 DQN/PPO（两代）/A2C/ACER/ACKTR/TRPO/DDPG/HER/GAIL 全算法族，是后世 stable-baselines、stable-baselines3 的直系祖先。全仓 169 文件 3.3 万行 Python，一张图看懂分层：

- **L01–L02 工程根与入口**：setup.py 打包、run.py 统一训练 CLI、logger.py 日志中枢
- **L03–L07 common 基础设施**：数值/MPI 基座（L03）→ TF 网络构建件（L04）→ 环境包装（L05）→ vec_env 向量化执行（L06）→ bench 度量绘图（L07）
- **L08–L15 八大算法族**：按世代分四组——MPI 老世代 PPO1（L08）、同步双生代 A2C/PPO2（L09）、样本效率/二阶系 ACER/ACKTR+TRPO_MPI（L10–L11）、值函数与连续控制 DQN/DDPG（L12–L13）、子系统级 HER 与 GAIL（L14–L15）
- **L16 测试矩阵**：玩具环境族 + 端到端训练断言 + 序列化回归

## 2. 快速上手：一条命令训练

安装（README.md 安装节，Python 3.6 + TF≥1.14）后，所有算法共用一个入口：

```bash
python -m baselines.run -a ppo2 --env=CartPole-v0 --num-timesteps=1e6
```

入口 main（run.py:202）三段式：argparse 解析 → train（run.py:53）装配 logger 与 env → get_learn_function（run.py:166）按算法名动态 import 对应模块的 learn 函数。**三个关键约定**：①`--alg`（get_alg_module，run.py:154）定位 `baselines/<alg>/`；②环境类型分 atari/classic_control/robotics 三类（get_env_type，run.py:121），缺注册环境直接 usage 报错；③未知参数经 parse_cmdline_kwargs（run.py:180）透传给算法层——这就是各算法 README 里 `--lr 3e-4` 等自由参数能直达 learn() 的机制。

## 3. 日志与度量：先学会看结果

logger.py（502 行）是全仓共享的观测中枢：模块级全局 Logger 单例（logger.py:296），logkv/dumpkvs 键值流式输出，make_output_format（logger.py:174）工厂产出四种格式——HumanOutputFormat（stdout 对齐表格，logger.py:27）、CSV、JSON、TensorBoard（logger.py:139），输出目录可同时挂多通道。训练完后 bench/monitor.py 的 Monitor 包装器已把每 episode 统计落成 progress.csv，common/plot_util.py 的 load_results+plot_results 聚合多 seed 曲线。**HER 专用旧绘图已废弃**：her/experiment/plot.py:1 首行 `# DEPRECATED, use baselines.common.plot_util instead`。

## 4. common 基础设施：算法无关的四大件

**环境构造**（cmd_util.py）：make_vec_env（cmd_util.py:22）/make_env（cmd_util.py:62）按 env_id 前缀路由——Atari 走 make_atari（atari_wrappers.py:266）+wrap_deepmind（atari_wrappers.py:275，WarpFrame 84×84 灰度+ClipReward+FrameStack 的 DeepMind 标准链），MuJoCo/robotics 各有专用工厂，set_global_seeds 全局种子在此注入。

**向量化执行**（vec_env/）：VecEnv 抽象基类（vec_env.py:29）定义 step_async/step_wait 两段式并行接口，三实现——DummyVecEnv 串行、SubprocVecEnv 多进程管道、ShmemVecEnv 共享内存（图像观测免 pickle）；VecEnvWrapper（vec_env.py:140）装饰器链上叠 VecNormalize/VecFrameStack。A2C/PPO2 的并行吞吐全靠这套。

**策略分布**（distributions.py）：make_pdtype（distributions.py:278）按 gym action space 分发 Categorical/DiagGaussian/Bernoulli/MultiCategorical 四分布族，所有策略梯度算法的 sample/logp/entropy/kl 走这套抽象。

**网络构建**（models.py + tf_util.py）：get_network_builder（models.py:257）注册表分发 nature_cnn（models.py:15，DQN 论文 CNN）/mlp/impala_cnn 等；tf_util.py 管 TF1 会话单例（get_session，tf_util.py:51）与参数 flat 读写（TRPO 依赖）。现代形态的 PolicyWithValue（common/policies.py:13）把策略+价值头封装成 act(obs) 单接口，A2C/PPO2/ACER 共享。

## 5. 算法谱系：三代演化主线

**第一代 MPI 世代**：ppo1/pposgd_simple.py:80 learn——整批 GAE 优势+minibatch 裁剪 SGD，梯度经 MpiAdam 跨进程平均（common/mpi_adam.py）；trpo_mpi/trpo_mpi.py:89 learn——共轭梯度（common/cg.py）解 Fisher 向量积+回溯线搜索。

**第二代同步双生代**（OpenAI 性能博客世代）：a2c/a2c.py:119 与 ppo2/ppo2.py:21 共享 model/runner 形态。A2C 大批一步更新，PPO2 minibatch 多轮+ratio 裁剪+lr 线性衰减。vec_env 进程并行取代了 MPI，Adam 取代 MpiAdam。

**样本效率系**：acer/acer.py:275 learn（381 行，q_retrace 离线校正+信任域裁剪+序列回放 Buffer）；acktr/acktr.py:95 learn 骨架同 A2C，优化器换 kfac.py 的 KfacOptimizer（kfac.py:13，928 行 K-FAC 二阶，Fisher 矩阵 Kronecker 因子近似）。

**值函数与连续控制**：deepq/deepq.py:95 learn（ε-greedy 衰减+target 周期同步），计算图在 build_graph.py 组装（double-q/dueling/prioritized 三开关），ReplayBuffer（replay_buffer.py:7）与 PrioritizedReplayBuffer（replay_buffer.py:71，消费 common/segment_tree.py）；ddpg/ddpg.py:21 learn（actor-critic+OU 噪声+软更新）。

## 6. 子系统级：HER 与 GAIL

**HER**（L14，全仓唯一自给自足子系统）：核心就一个函数——make_sample_her_transitions（her_sampler.py:4）：future 策略把失败轨迹目标事后替换为实际到达状态、用 is_success 重算奖励，稀疏奖励变稠密。her/ddpg.py（448 行）是与顶层 ddpg.py 完全独立的第二份 DDPY 实现（episode 级缓冲+批重标记）；rollout.py RolloutWorker 目标条件采样；experiment/config.py 提供 CLISP 风格配置。**注意 her/util.py:88 有自己的 mpi_fork**。

**GAIL**（L15）：adversary.py TransitionClassifier 判别器 logit 直接充当 reward，注入 gail/trpo_mpi.py:105 learn 的 TRPO 循环；behavior_clone.py 可选专家预训练热启动；dataset/mujoco_dset.py 管专家轨迹。

## 7. 勘误与死代码清单（源码实证）

1. **acer/policies.py 是必炸死文件**：第 3 行 `from baselines.common.policies import nature_cnn`，但 common/policies.py 根本没有 nature_cnn（真身在 common/models.py:15）——import 即 ImportError，全仓零消费者（grep 实证），属从 a2c 拷贝后未跟随迁移的化石。
2. **mpi_fork 同名双实现**：common/mpi_fork.py:3（bind_to_core 版）与 her/util.py:88（extra_mpi_args 版），语义相近参数不同，HER 子系统用自己的那份。
3. **.benchmark_pattern 是 1 字节空占位**（仅一个换行），仓库根的基准占位符遗迹。
4. **ddpg 双实现并存**：ddpg.py（275 行主力）与 ddpg_learner.py（396 行早期变体，训练/测试双回放），后者是历史化石非主路径。
5. **her/experiment/plot.py 已废弃**：首行 DEPRECATED 注释指向 common/plot_util。
6. PPO1 的 cnn_policy/mlp_policy 是旧策略类形态，与 common/policies.py 的 PolicyWithValue 构成演化对照，勿混用。

## 8. 新人路线图与图谱使用指南

**推荐阅读序**（对应 tour 16 步）：run.py 入口（T01）→ logger（T02）→ cmd_util+atari_wrappers 环境管线（T03–T04）→ vec_env（T05）→ distributions+models 数学地基（T06–T07）→ 从 PPO2/A2C 读起（T09，最易懂）→ DQN（T12）→ ACER/ACKTR/TRPO（T10–T11，难度递增）→ HER/GAIL 子系统（T14–T15）→ bench+测试（T16）。

**易踩坑**：①TF1 时代库，TF2 需 `tf.compat.v1.disable_eager_execution()`；②MuJoCo/robotics 环境需另装二进制，机器人族 envs 缺失时 run.py 直接报 usage；③PPO1/GAIL/TRPO_MPI 依赖 MPI（mpi4py），容器里跑先装 openmpi；④本库已维护模式，生产选型请看 stable-baselines3（同任务书口径的 SB3 三仓图谱可交叉对照：本仓是 SB3 的 TF1 直系祖先，API 形态如 learn(env,...) 与 Monitor 包装器一脉相承）。

**图谱用法**：knowledge-graph.json 的 16 层即本仓架构纵切；tour 16 步是导览动线；explain/ 六篇精讲覆盖入口/日志/vec_env/atari/DQN/HER 六个关键部位。定位文件先看 layers，理解调用链看 edges 的 calls/imports 类型。
