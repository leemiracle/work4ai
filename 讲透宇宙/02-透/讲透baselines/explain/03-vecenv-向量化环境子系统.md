# vec_env — 向量化环境子系统

> 仓内路径 `baselines/common/vec_env/`。核心 vec_env.py（223 行）+ 三实现对照 dummy_vec_env.py（81 行）/subproc_vec_env.py（138 行）/shmem_vec_env.py（141 行）。所有行号锚经源码逐条核实。

## ① 角色定位

vec_env 包是仓库的采样引擎：把 N 份环境副本并成单个对象，让策略一次前向产 N 个动作、一次 step 收 N 份转移——这是 a2c/ppo2 这类同步 on-policy 算法吞吐量的根基。核心契约是 vec_env.py:29 的 VecEnv 抽象类；三实现按通信介质分档：DummyVecEnv（同进程串行，调试基线）、SubprocVecEnv（每环境组一进程，管道传数据）、ShmemVecEnv（多进程+共享内存，图像观测优化档）；再叠 VecEnvWrapper 装饰器族（VecNormalize/VecFrameStack/VecMonitor 等，包 `__init__.py` 统一导出 13 个名字）。

## ② 内部结构

**vec_env.py 骨架**：AlreadySteppingError/NotSteppingError（vec_env.py:7/18）是异步契约的防重入守卫异常——但全树无人 raise，属早期设计遗存（`__init__.py` 仍导出）。VecEnv(ABC)（vec_env.py:29）三个抽象方法 reset（48）/step_async（60）/step_wait（72）定义两段式步进；具体方法 step=async+wait 直连（101-108）兼容同步习惯；close 幂等（93-99）委托 close_extras（86）给子类清理子进程；render 借 tile_images 拼九宫格（110-119）；unwrapped 属性穿透 wrapper 链（127-132）；get_viewer 懒 import 渲染器（134-138）。

**三个装饰器件**：VecEnvWrapper（140）持 self.venv，显式转发 step_async（152-153）/close（163-164）/render/get_images，其余靠 `__getattr__` 透传（172-175），私有属性显式 AttributeError（173-174）防 pickle 递归；VecEnvObservationWrapper（177）抽 process() 钩子，reset/step_wait 统一过观测变换（182-188）——VecNormalize/VecFrameStack 的基类；CloudpickleWrapper（190）在 `__getstate__` 换用 cloudpickle 序列化（198-200），让 lambda/闭包环境工厂能进 multiprocessing，反序列化端用普通 pickle.loads（202-204）。clear_mpi_env_vars（207-223）在起子进程前摘掉 OMPI_/PMI_ 前缀环境变量（216-219），防子进程 MPI_Init 挂死。

**DummyVecEnv**（dummy_vec_env.py:5）：构造期在本进程把 env 全建好（18），按 obs_space_info（util.py:28）预分配 obs/dones/rews/infos 四组缓冲（24-28）；step_async 只存动作，附带"标量动作当单环境列表"的 listify 启发式（31-43）；step_wait 串行 for 循环逐环境 step（46-51），done 即地 reset 覆盖 obs（52-53），最后整批 np.copy 拷出（55）；_save_obs（64）/`_obs_from_buf`（71-72，走 dict_to_obs）处理 dict 观测；num_envs==1 时 render 直通内层 env（77-81）。

**SubprocVecEnv**（subproc_vec_env.py:39）：模块级 worker（7-36）是子进程主循环——recv 命令字分派 step/reset/render/close/get_spaces_spec（19-31），step_env 内封 done→reset（10-12），KeyboardInterrupt 优雅收尾（32-33）。主类把 env_fns 按 in_series 分组（44-58：12 env×每进程 3 串行=4 进程，56 行整除断言），每组一对 Pipe（60），daemon=True+clear_mpi_env_vars 启动（61-66），父侧关闭 work_remotes（67-68）；observation_space 不在本进程造 env，而是向 worker 0 发 get_spaces_spec roundtrip 拿回（70-71）；step_async 把动作 np.array_split 发各管道（75-80），step_wait 收包 _flatten_list 后 np.stack 成批（82-88）；close_extras 先排干在途包再关进程 join（98-106）；`__del__` 兜底关闭（119-121）。_flatten_obs（123-131）兼容 dict 观测（127-129）。

**ShmemVecEnv**（shmem_vec_env.py:20）：SubprocVecEnv 的带宽优化版。构造期按观测 dtype 查 _NP_TO_CT 映射（13-17）用 ctx.Array 预分配每环境共享缓冲（42-44）；不传 spaces 时先造 dummy env 探空间（31-39，期间用 logger.scoped_configure 静音 35 行）；worker 的 _write_obs 用 np.copyto 把观测直写共享内存（112-117），管道里只传 `(None, reward, done, info)` 标量元组（125-130）；父进程 step_wait 后 _decode_obses 用 np.frombuffer 零拷贝解码（97-104）；reset 带 waiting_step 守卫先排干在途步（61-64）。

## ③ 外部连接

**上游工厂**：cmd_util.py:22 make_vec_env 是生产入口——并行分支产 SubprocVecEnv（cmd_util.py:57）、单环境分支产 DummyVecEnv（cmd_util.py:59）；her/util.py:17-18 另有一份 import 拷贝。run.py 在其上叠 VecFrameStack(4)（run.py:103，atari 帧堆叠）与 VecNormalize(use_tf=True)（run.py:116，mujoco 标准化），录像再包 VecVideoRecorder（run.py:66）。
**下游消费**：ppo2/runner.py:38 `self.env.step(actions)` 一次收 nenv 份转移喂 GAE；deepq 系不经过 vec_env（run.py:96-97 走单环境）。**ShmemVecEnv 在生产路径缺席**，现树只有测试用它（test_vec_env.py:47 与 test_video_recorder.py:16 的参数化三实现对照）。
**工具层**：util.py 提供 copy_obs_dict（11）/dict_to_obs（18）/obs_space_info（28）/obs_to_dict（56），Dummy 与 Shmem 两实现都靠它们处理 dict 观测。

## ④ 数据流

一次 PPO2 rollout 步：策略前向出 (nenv,) 动作 → runner 调 env.step(actions)（ppo2/runner.py:38）→ wrapper 链 VecNormalize.step_async 原样转发（vec_env.py:152-153）→ SubprocVecEnv.step_async 拆包发管道（subproc_vec_env.py:77-79），各 worker env.step、done 自动 reset、四元组 pickle 回传 → step_wait 收包 np.stack 成 (nenv,*obs_shape)（subproc_vec_env.py:84-88）→ VecNormalize.step_wait 用 running mean/std 变换观测与奖励再上抛 → runner 把转移塞进轨迹缓冲进 GAE。Shmem 版差异只在传输：观测 np.copyto 进共享数组（shmem_vec_env.py:115-117）、管道只过标量，父进程 frombuffer 解码（102-103）——图像观测时省掉每步每环境一整帧的 pickle 开销。

## ⑤ 设计决策

- **step_async/step_wait 两段式的存在理由**：把"下发动作"与"收取结果"拆开，实现方才有窗口做计算-采样重叠（发完动作即可去算下一批，回头再 wait）。DummyVecEnv 把 async 退化成纯存动作是合法实现；两个守卫异常（vec_env.py:7/18）本是给带锁实现防重入用的，现树无人触发。
- **done 即 reset 的自动续命**（subproc_vec_env.py:10-12、dummy_vec_env.py:52-53）：episode 边界只靠 done 标志传递，真 terminal 观测被 reset 观测覆盖丢弃——对 on-policy 无损（GAE 用 done 截断即可），对需要 terminal obs 的算法是坑。
- **CloudpickleWrapper 的必要性**：multiprocessing 默认 pickle 序列化不了 lambda/局部闭包构造的 env thunk，cloudpickle 按值序列化解决（vec_env.py:192-193 注释明说）。
- **in_series 分组**：轻环境（MuJoCo）单进程串行跑多个比一环境一进程省进程开销（subproc_vec_env.py:49-50 注释举例）。
- **Shmem 只省带宽不省延迟**：管道往返仍在（必须等 worker 算完），适合 84×84×4 帧这类大观测；_NP_TO_CT 只列 5 种 dtype（13-17），观测类型超出即 KeyError。
- **spaces 获取的两种策略并存**：Subproc 版不在主进程造 env、向 worker roundtrip（70-71）；Shmem 版却造了 dummy env（31-39）——历史层积，读码不必强求一致。
- **__getattr__ 透传 + 显式 override 并存**：wrapper 不必为每个方法写转发，但 step_async/close 等仍显式写（152/163）——那是子类常需挂钩的边界。

## ⑥ 新人提示

- **阅读顺序**：vec_env.py 抽象 → dummy_vec_env.py（80 行无并发最易懂）→ subproc_vec_env.py → shmem_vec_env.py，最后回看 cmd_util.py:22 make_vec_env 如何用 atari_wrappers 组装 env thunk。
- **numpy 版本地雷**：dummy_vec_env.py:25 与 shmem_vec_env.py:17 的 np.bool 在 numpy>=1.24 已删除，老仓配新环境的第一崩点；gym 钉 0.15.4（setup.py:34）同理。
- **调试选 Dummy、压测选 Subproc**：子进程里 env 的异常栈要经管道回传，断点调试几乎不可行——DummyVecEnv 的 docstring 自述为调试与 num_env==1 而生（dummy_vec_env.py:9-10）。
- **done 语义**：收到 done=True 时观测已是新 episode 首帧，别拿它当 terminal obs 用。
- **与后世对照**：gym.vector（Gymnasium）的 Sync/AsyncVectorEnv 直接继承 step_async/step_wait 词汇，并补上了丢 terminal obs 的缺陷（info 里加 'terminal_observation'）；SB3 的 stable_baselines3/common/vec_env 近乎原样搬运——DummyVecEnv/SubprocVecEnv/VecEnvWrapper/CloudpickleWrapper 四个类名一字未改。读通这 583 行等于同时拿下两个现代库的地基。
