# 06 · cart_pole 全栈：C++ 训练 × Python 模型工厂 × pybind11 可视化桥

## 角色定位

`examples/cpp/cart_pole/` 是 TorchFort 的门面示例：用离策略 TD3 在自写 C++ 倒立摆环境上训练连续控制策略，展示一个完整 RL 闭环如何在"零 Python 运行时"下跑起来——Python 只在两端出现（训练前用 PyTorch 导出 TorchScript 模型、训练后做 pygame 可视化），中间训练循环全是 C++。它也是 RL C API 的官方用法示范：env.h/env.cpp 是环境，train.cpp 是训练驱动，py_env.cpp 是把环境反向导回 Python 的 pybind11 桥。README 明确设计动机：离散动作空间没法用 TD3，所以把经典 CartPole 改成连续动作 a∈[-1,1]（力度 10|a|），cost 函数带越界罚项 20。

## 内部结构

**环境**（`env.h`）：`CartPoleEnv` 类（`env.h:26`）状态是四元组 StateVector=std::array<float,4>（`env.h:24`：x, ẋ, θ, θ̇）；三接口 reset（`env.h:33`）/getStateBounds（34）/step（36，返回 tuple<state,reward,terminated>）。实现细节在 env.cpp：力度系数 force_mag_=20.f（`env.cpp:39`）、失败罚项 penalty_=20.f（`env.cpp:42`）、终止角阈值 20°换算弧度（`env.cpp:45`）；step 的终止判定（`env.cpp:112-116`）与 reward 计算（`env.cpp:124` 调 cost_continuous_fn，127 起越界加罚）。`env.h:68` 附近还留着一行被注释的 `py::class_<CartPoleEnv>` 代码——pybind11 绑定从 env.h 挪去 py_env.cpp 的遗迹。

**模型工厂**（python/）：`models.py:22` 的 weight_init 用 sqrtk 均匀初始化；PolicyFunc（`models.py:31`）是 4→128→64→1+Tanh 的 MLP（Tanh 输出天然匹配 [-1,1] 动作域），ValueFunc 同构双输入。`initialize_models.py:44` 用 `torch.jit.script` 脚本化后 `torch.jit.save(jpmodel, "policy.pt")`（`initialize_models.py:49`，value.pt 在 59）——这两份文件就是训练侧 `config.yaml` 里 torchscript filename 指向的模型。

**配置双文件**：`config.yaml` 是 TD3 系统配置——algorithm.type: td3（第 9 行）、num_critics: 2、policy_lag: 2（策略延迟更新）、nstep: 1+nstep_reward_reduction: sum_no_skip；actor 段 space_noise 带 a_low/a_high/sigma_train=0.1/sigma_explore=0.2 双噪声强度；replay_buffer uniform max 50000/min 1024；policy_model/critic_model 都是 torchscript（`config.yaml:37-40` 起 filename: policy.pt / value.pt）。`config_sim.yaml` 管仿真：num_episodes 50000/max_steps_per_episode 2500/eval_frequency 25。

**训练驱动**（train.cpp）：`CHECK_TORCHFORT` 宏（`train.cpp:32`）封装"调 C API+失败打印返回码"。环境实例化后先做状态定标（`train.cpp:74-79` 用 getStateBounds 算 x/theta 的 mean/width——喂网络前手工归一化，因本示例未启用 RunningNormalizer）。建系统分 GPU/CPU 双路（`train.cpp:83-87`：GPU 版模型放 0 号卡、回放缓冲放 CPU，README 解释"环境太小，CPU 跑环境 GPU 训练"）。主循环四步：exploit 或 explore 预测动作（`train.cpp:148` 的 predict / 151 的 predict_explore）、env.step、update_replay_buffer（`train.cpp:183`）、is_ready 后 train_step（`train.cpp:197-199`）；wandb 指标（episode reward/mean reward）经 `train.cpp:208-209` 两行；每 eval_frequency 存 checkpoint（`train.cpp:213`）；评估回合撑满 500 步即成功收工（`train.cpp:217` 的终止消息）。

**可视化桥**（py_env.cpp+visualize.py）：`py_env.cpp:25` 的 `PYBIND11_MODULE(PyEnvironments, m)` 把 CartPoleEnv 用 `py::class_` 导出，仅暴露 init/step/reset 三方法（`py_env.cpp:26-29`）——注意方向：不是 Python 调 TorchFort，而是把 C++ 环境导给 Python。`visualize.py:132` 用 `torch.jit.load(args.policy_checkpoint)` 加载训练产物策略，`visualize.py:135` `from PyEnvironments import CartPoleEnv`（28 行 import）实例化同一个 C++ 环境，pygame 渲染（`visualize.py:31-33`）+moviepy 合成 gif/mp4——与 `media/cartpole.gif` 同源。

## 外部连接

训练链：train.cpp → `torchfort_rl.h` 的 off_policy 族 C API（create_system/predict_explore/predict/update_replay_buffer/is_ready/train_step/wandb_log/save_checkpoint，全部经 train.cpp:32 宏校验）→ `rl/off_policy/interface.cpp` → TD3System（`td3.h:276`）。模型链：`models.py` → torch.jit.script → policy.pt/value.pt → `setup.cpp:92` get_model 的 torchscript 分支 → ModelWrapper（`model_wrapper.h:32` 构造）。回放链：`config.yaml` 的 uniform 段 → UniformReplayBuffer（`replay_buffer.h:85`）。日志链：C++ wandb_log 写 report_file → `src/python/wandb_helper.py` 守护进程 tail 上报（C++ 侧无 wandb 依赖的实现技巧）。CI：`.github/workflows/build.yml` 编译 examples，`docker/Dockerfile` 把示例一并装进镜像。

## 数据流

一条完整样本的生命周期：CartPoleEnv.step 产出 (state_new, reward, terminated) → train.cpp 拼成 (state_old, action, state_new, reward, final_state) 五元组调 `torchfort_rl_off_policy_update_replay_buffer`（`train.cpp:183`）→ 环形缓冲存 5 万条 → train_step 从缓冲采 512 批 → TD3 双 critic 更新+延迟策略更新 → episode 级 reward 曲线进 wandb → save_checkpoint 落盘 → 训练后 visualize.py 拿 checkpoint+PyEnvironments.CartPoleEnv 回放渲染。三语言各司其职：Python 定义结构（models.py）与展示（visualize.py），C++ 跑全部数值循环，Fortran 在本示例缺席（它的等价物是 fortran/simulation）。

## 设计决策

一、**TorchScript 而非内置 MLP**：示例刻意不用 models.h 注册表里的 MLP，而是走 Python 导出路线——这正是目标用户（已有 PyTorch 模型的 HPC 团队）的工作流。二、**pybind11 只包环境不包库**：可视化需要环境精确复现（含 cost 函数），导出环境比在 Python 重写一遍物理更保真；这也解释了 `env.h:68` 注释遗迹——绑定代码被有意集中到 py_env.cpp。三、**手工状态定标**（`train.cpp:74-79`）：小示例不配 RunningNormalizer，展示"简单问题用简单工具"的分层。四、**GPU/CPU 双路编译**（`train.cpp:83-87`）：同一 main 函数用 `#if ENABLE_GPU` 切换设备参数组合，示例即可在无卡 CI 上跑。

## 新人提示

跑通顺序别乱：先 `python python/initialize_models.py` 生成 policy.pt/value.pt（没有它们 create_system 会在 get_model 的 filename 检查处抛错），再建 checkpoint 目录，最后 `./train_cart_pole`。改环境物理记得同步三处：env.cpp 的 cost/terminate、README 的公式说明、visualize.py 的渲染参数。想换算法只需改 `config.yaml` 的 algorithm.type（sac/ddpg 同配置结构可用），train.cpp 零改动——这正是 system 抽象（`off_policy.h:42`）的分红。探针技巧：把 `config.yaml` 的 report_frequency 设 1 可看每步损失。Python 侧 import PyEnvironments 需要把编译出的 .so 放进 PYTHONPATH 或当前目录。
