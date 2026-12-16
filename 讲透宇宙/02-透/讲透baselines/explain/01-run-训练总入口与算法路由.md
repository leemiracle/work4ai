# run.py — 训练总入口与算法路由

> 仓内路径 `baselines/run.py`（250 行）。所有行号锚经源码逐条核实。

## ① 角色定位

`run.py` 是整个仓库唯一的 CLI 总入口（`python -m baselines.run --alg=ppo2 --env=PongNoFrameskip-v4 --num_timesteps=1e7`）。它自己不含任何算法，是纯胶水层，职责三件：(1) 把命令行解析成 `args` + `extra_args` 字典；(2) 把 env_id 归类成 env_type（atari/mujoco/classic_control…）；(3) 用字符串动态 import 路由到对应算法包的 `learn()` 并搭好向量化环境。九个算法包（deepq/ppo1/ppo2/a2c/acktr/acer/ddpg/her/trpo_mpi）都以同一签名 `learn(env, seed, total_timesteps, **kwargs)` 暴露能力，run.py 就是这套约定的集中兑现处。

## ② 内部结构

**模块级环境倒排表**（run.py:32-50）：`_game_envs` 是 defaultdict(set)，import 时扫 gym registry 把 env id 按入口模块名聚成 env_type→{env_id} 映射（run.py:33-36；run.py:34 作者自注 TODO 想换正则）。retro 因为 import 会崩 Ubuntu 上的 TF，索性硬编码 8 个游戏名（run.py:38-50）。

- `train(args, extra_args)`（run.py:53-83）：编排主体，get_env_type → 取 learn 函数与默认超参 → build_env → `learn(...)`（run.py:76-81）。
- `build_env(args)`（run.py:86-118）：环境工厂，按 env_type 二分叉（见④）。
- `get_env_type(args)`（run.py:121-145）：env_id→env_type 的多级查找——`--env_type` 显式覆盖（run.py:124-125）→ 重扫 registry 增量更新倒排表（run.py:128-130，因为 pybullet/roboschool 可选依赖（run.py:22-30）可能中途注册新环境）→ env_id 本身是类型名则取该类型第一个 env（run.py:132-134）→ 倒排表反查（run.py:137-140）→ 带 `:` 的直连入口取前缀当类型（run.py:141-142）→ 查不到 assert 报错（run.py:143）。
- `get_default_network(env_type)`（run.py:148-152）：atari/retro→cnn，其余→mlp。
- `get_alg_module(alg, submodule)`（run.py:154-163）：动态 import。先试 `baselines.<alg>.<submodule>`（run.py:158），ImportError 再退 `rl_algs.<alg>`（run.py:161）——rl_algs 是 baselines 合仓前的 OpenAI 上游算法仓，此退路是兼容史遗存。
- `get_learn_function(alg)`（run.py:166-167）：`get_alg_module(alg).learn`，一行完成路由。
- `get_learn_function_defaults(alg, env_type)`（run.py:170-176）：import 算法包的 defaults 子模块，`getattr(alg_defaults, env_type)()` 取该环境族的默认超参表（run.py:173），取不到静默退空 dict（run.py:174-175）。
- `parse_cmdline_kwargs(args)`（run.py:180-192）：把 `--lr=3e-4` 这类未知参数逐个 eval 成 Python 对象（run.py:188），失败退化为字符串。eval 图省事但也是注入面。
- `configure_logger(log_path, **kwargs)`（run.py:195-199）：logger.configure 的薄包装。
- `main(args)`（run.py:202-247）：解析 → MPI rank 分级配 logger → train → 存盘 → play 回放 → env.close()。

## ③ 外部连接

**上游依赖**：cmd_util 四件套 common_arg_parser/make_env/make_vec_env/parse_unknown_args（run.py:12；定义在 cmd_util.py:155/62/22/187）、vec_env 的 VecEnv/VecFrameStack/VecNormalize（run.py:10）、VecVideoRecorder（run.py:11）、tf_util.get_session（run.py:13）、logger（run.py:14）；mpi4py/pybullet_envs/roboschool 全部 try-import 可缺省（run.py:17-30）。
**下游契约**：入口由 `__main__` 直接触发（run.py:249-250）；它消费各算法包的 learn/defaults 对；它拿到的 model 必须满足 play 协议——`model.step(obs, S=state, M=dones)` 返回四元组（run.py:232）、可选 `model.initial_state`（run.py:226）、VecEnv 的 `num_envs` 属性（run.py:229）。

## ④ 数据流

一次 `--alg=ppo2 --env=Pong... --play` 的完整旅程：main 解析已知参数进 args、未知参数 eval 进 extra_args（run.py:206-207）→ MPI rank 0 配全格式 logger、rank>0 子进程传 `format_strs=[]` 静音（run.py:209-214）→ train：查 env_type → import ppo2 拿 learn 与 defaults['atari']()，extra_args 覆盖进 alg_kwargs（run.py:62）→ build_env：atari/retro 分支 make_vec_env 建 ncpu（或 --num_env）份环境再叠 VecFrameStack(4)（run.py:100-103）；其余分支先把全局 TF session 钉成单线程（run.py:106-110）再 make_vec_env，mujoco 再叠 VecNormalize(use_tf=True)（run.py:115-116）→ `learn(env, seed, total_timesteps, **alg_kwargs)`（run.py:76-81）返回 model → rank 0 存 save_path（run.py:218-220）→ play 循环：model.step 出动作 → env.step 进环境 → 累计 episode_rew，done 打印后归零（run.py:236-243）→ env.close()（run.py:245）。

## ⑤ 设计决策

- **TF 单线程 session 的反直觉配置**（run.py:106-110）：非 atari 分支把 intra/inter_op 并行度都设 1——真正的并行来自 MPI 多进程或环境子进程，TF 内部线程池只会超额订阅 CPU 反而拖慢。此处在建图前调 get_session 锁定全局单例，之后所有 TF 算法共享这份配置。
- **env_type 而非 env_id 驱动一切**：网络默认（run.py:72）、默认超参表（run.py:173）、环境构建分叉（run.py:95/105）全按 env_type 走，env_id 只透传。代价是 get_env_type 里倒排表+多重特判的补丁堆（run.py:132-143）。
- **deepq/trpo_mpi 不走向量化**：atari 分支里 deepq 走单环境 make_env+frame_stack wrapper（run.py:96-97）、trpo_mpi 同理（run.py:98-99）——DQN 的经验回放不需要 on-policy 批量采样，MPI 算法已有进程级并行，向量化反而是开销。
- **字符串路由而非注册表**：get_alg_module 拼路径 import_module（run.py:158），新算法零改动 run.py，包内放 learn 即可被路由；defaults 缺失静默降级（run.py:174-175）。
- **MPI 探测的两套姿势**：run.py:209 直接 import MPI 查 rank；logger.py:363-369 则刻意不 import mpi4py、只嗅探 PMI_RANK/OMPI_COMM_WORLD_RANK 环境变量，避免在子进程触发 MPI_Init。配套的 mpi_fork 自重启工具在仓内有**两处同名实现**——common/mpi_fork.py:3（bind_to_core 参数版）与 her/util.py:88（extra_mpi_args 版，HER 为传 mca 参数内嵌复制了一份），acktr 早期版本还引用过第三处，读码引用时注意甄别来源。

## ⑥ 新人提示

- **阅读顺序**：main → train → build_env → get_env_type，再跳 cmd_util.py:22 make_vec_env 看它怎么落地成 SubprocVecEnv/DummyVecEnv。算法本体从这个文件看不到，去各算法包读 learn。
- **跑不起来先查版本**：setup.py:34 钉死 `gym>=0.15.4, <0.16.0`（新 gym 的 registry API 已变）、TensorFlow 是 1.x 专属，现代 numpy 还会踩 vec_env 里 np.bool 被移除的坑。建议 Python 3.6/3.7 + TF1.x 老环境。
- **--env 写错的现象**：不是报"env 不存在"，而是 run.py:143 的 assert `env_id ... is not recognized in env types`，新手容易懵。
- **extra_args 是 eval 出来的**：`--nenvs=8` 进去是真 int，但手滑的 `--nenvs=8,` 会变 tuple；二次封装脚本时警惕注入面。
- **与后世对照**：这份"总入口+算法路由"形态在 DLR-RM/rl-baselines3-zoo 的 train.py 里进化成"算法名→模型类注册表+YAML 超参文件"，--play 回放块（run.py:222-243）对应 zoo 的 enjoy.py，env_type 分叉被 gym.make+包装器约定取代，eval 未知参数的 hack 则被 YAML 全量超参消灭。
