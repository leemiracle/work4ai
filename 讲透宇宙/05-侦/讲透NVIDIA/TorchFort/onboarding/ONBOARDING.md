# TorchFort ONBOARDING（NVIDIA/TorchFort v0.4.0）

## 1. 一句话定位：给 HPC 仿真代码用的 PyTorch 训练库

TorchFort 是 NVIDIA 开源的** Fortran/C/C++ 多语言训练库**：让一份正在跑的 HPC 仿真代码（CFD、物理仿真、MeshGraphNet 类图网络）不必迁往 Python，就能直接调用 PyTorch 的模型训练、强化学习（RL）与分布式数据并行。名字 = Torch（PyTorch 后端）+ Fort（Fortran 门面）。它不是 Python 包，而是一层 `extern "C"` 的 C ABI：C++ 侧包装 LibTorch，Fortran 侧用 `bind(c)` 全量复刻接口，MPI communicator 贯穿三语。核心卖点：**零拷贝裸指针接口**（`torchfort.h:115` 的 `torchfort_train` 直接吃用户缓冲区指针+shape，Fortran ColMajor 布局由 `utils.h:66` 的 `MemoryLayout` 枚举处理）；**YAML 配置驱动装配**（模型/损失/优化器/调度器从 yaml 节点工厂化构造，见 `src/csrc/setup.cpp:92`）；**四种 RL 算法内置**（PPO/TD3/SAC/DDPG，含 PER 回放与在线归一化）。版本宏 `torchfort.h:31-33`（0.4.0），Apache-2.0。

## 2. 代码地图：八层结构

图谱 336 节点，分八层：

| 层 | 内容 | 关键文件 |
|---|---|---|
| L01 治理 | CMake/CI/docker | `CMakeLists.txt`、`docker/Dockerfile` |
| L02 C API | 三公共头+模板 | `src/csrc/include/torchfort.h`、`torchfort_rl.h`、`torchfort_enums.h`、`torchfort_config.h.in` |
| L03 RL 核心 | internal 25 头 | `src/csrc/include/internal/rl/` 下 ppo/td3/sac/ddpg+replay_buffer+running_normalizer |
| L04 实现 | csrc 25 cpp | `src/csrc/torchfort.cpp`、`setup.cpp`、losses/、lr_schedulers/ |
| L05 Fortran | 绑定模块 | `src/fsrc/torchfort_m.F90`（10788 行、409 包装函数） |
| L06 示例 | 三线 | `examples/cpp/cart_pole/`、`examples/fortran/{graph,simulation}/` |
| L07 测试 | 三群 | `tests/rl/`（4 配置）、`tests/supervised/`（13 配置）、`tests/general/`（8 配置） |
| L08 文档 | Sphinx | `docs/api/{c_api,f_api,config}.rst` |

## 3. C API 公共面：三头一模板

`torchfort.h` 是主入口（`#pragma once` 于 `torchfort.h:18`）：模型创建三变体——单机 `torchfort_create_model`（`torchfort.h:65`）、MPI_DDP `torchfort_create_distributed_model`（`torchfort.h:78`）、Fortran communicator 版 `_F` 后缀吃 `MPI_Fint`（`torchfort.h:93`）。训练/推理各两套：裸指针版（`torchfort.h:115`/`158`）与 `tensor_list` 多参数版（`torchfort.h:137`/`176`），后者经不透明句柄 `torchfort_tensor_list_t`（`torchfort.h:48` typedef void*）支持多输入多输出+extra_loss_args。保存分两档：`save_model` 只存权重（`torchfort.h:188`），`save_checkpoint` 存全套训练状态（`torchfort.h:209`）。`torchfort_rl.h` 按离策略（`torchfort_rl.h:67` create_system / `129` train_step / `260` update_replay_buffer）与在策略（`torchfort_rl.h:403`/`464`）两族展开。`torchfort_enums.h` 定义 7 种返回码（`torchfort_enums.h:31-39`）与负值 dtype 枚举（`torchfort_enums.h:25`）。`torchfort_config.h.in` 只有一行 `#cmakedefine01 TORCHFORT_ENABLE_GPU`（`torchfort_config.h.in:21`），构建时生成——无 GPU 时 `cudaStream_t` 退化为 `typedef void*`（`torchfort.h:24`）。

## 4. internal RL 核心：四算法一缓冲一归一化器

RL 代码在 `src/csrc/include/internal/rl/`，命名空间 `torchfort::rl::{off_policy,on_policy}`。抽象基类 `RLOffPolicySystem`（`off_policy.h:42`）定死 13 个纯虚接口（updateReplayBuffer 单/多环境双签名在 `off_policy.h:54-56`）；`on_policy.h:42` 的 `RLOnPolicySystem` 对应 rollout 版。四个实现：**DDPG**（`ddpg.h:243`，双噪声 actor `ddpg.h:305-306`）、**TD3**（`td3.h:276`，双 critic 取 `torch::minimum` 于 `td3.h:89`，延迟策略更新经 `update_policy` 参数 `td3.h:56`/`156`）、**SAC**（`sac.h:374`，可训练温度 `AlphaModel` 持 `log_alpha_` 于 `sac.h:44-51`，熵温度损失 `sac.h:115`）、**PPO**（`ppo.h:231`，clipped surrogate 在 `ppo.h:83-85`，KL 安全阀超 1.5 倍目标即跳步 `ppo.h:122`）。配套三件：`model_wrapper.h:26` 三构造函数抹平内置模型与 TorchScript（`model_wrapper.h:28-32`）；`replay_buffer.h` 双实现——Uniform 环形+n-step 折叠（`replay_buffer.h:85`，六种归约模式分支 `replay_buffer.h:95-105`）与 PER sum-tree/min-tree（`replay_buffer.h:388`，重要性权重全局最小归一化注释块 `replay_buffer.h:369-373`）；`running_normalizer.h:51` Welford 在线归一化器，`scale_only` 模式保均值只除 std（动机注释 `running_normalizer.h:42-45`）。

## 5. csrc 实现层：工厂+损失+调度器+异常桥

`setup.cpp` 是 YAML 装配线：`check_params` 拒绝未识别参数（`setup.cpp:38`），`get_model` 分流 torchscript 文件与注册表内置模型（`setup.cpp:92-127`），注册表由 `defines.h:97-111` 的宏展开成静态 map。`torchfort.cpp:47` 持全局 `models` 表，每个 C API 函数体都是 try-catch 包 `BaseException` 转 C 返回码（如 `torchfort.cpp:71-140`）。损失可插拔：`BaseLoss` 纯虚双接口（`base_loss.h:29-33`），内置 MSE/L1/TorchScript+RL 内定损失。调度器基类 `base_lr_scheduler.h:29` 继承 `torch::optim::LRScheduler`，自带通用 save/load（`base_lr_scheduler.h:33-53`，load 因 `set_optimizer_lrs` 私有而逐组手工 set_lr，`base_lr_scheduler.h:50-51` 注释钉版），五个子类实现 get_lrs。异常体系 `exceptions.h:58` 的 `BaseException` 携带文件/行号，六个子类映射回 7 种错误码（`InvalidUsage` 于 `exceptions.h:80`，`NcclError` 于 `exceptions.h:115`）。

## 6. Fortran 侧：bind(c) 反向依赖链

`torchfort_m.F90` 是单文件全量绑定：`module torchfort`（`torchfort_m.F90:19`）先 `use iso_c_binding`（第 20 行），再用 `enum, bind(c)` 逐值复刻三个 C 枚举（dtype 第 25 行/device 第 33 行/result 第 38 行），`type, bind(c) :: torchfort_tensor_list` 包一个 `c_ptr`（第 49 行）。展开逻辑全靠 generic interface：`interface torchfort_train`（`torchfort_m.F90:727`）把统一名展开成 {float,double}×{1d-5d 输入}×{1d-5d 标签} 全组合，仅 CPU 路径就是 50 个 module procedure，`_CUDA` 条件编译下再翻倍（733 行处 `#ifdef _CUDA` 开始的 `_dev` 变体）。注意依赖方向：F90 模块的 C 原型声明指向 `torchfort.h` 导出的符号，examples 侧 `graph/train.f90:71` `use torchfort` 后直接调 `torchfort_tensor_list_add_tensor`（`graph/train.f90:157-165`）——Fortran→C→C++ 的三层链。

## 7. examples 三线与 tests 三群

示例三线：**cart_pole**（C++ TD3：`train.cpp:83` 建 system，主循环 predict_explore/predict/update_replay_buffer/train_step 四步 `train.cpp:148-199`；连续动作空间改写见 README，cost 带 20 越界罚项；`py_env.cpp:25` pybind11 把 CartPoleEnv 导回 Python 仅做可视化）；**fortran/graph**（MeshGraphNet：OpenACC 设备指针直接挂 tensor list 零拷贝，`graph/train.f90:180` 调 `torchfort_train_multiarg` 传 extra_loss_args=node_types）；**fortran/simulation**（监督：`train.f90:152` `acc_set_device_num` 分离仿真 GPU 与训练 GPU，`train.f90:202` `torchfort_create_model`，10 万步在线训练+checkpoint 续训）。测试三群共 162 个 TEST：rl 群 4 份算法配置+六大测试文件（`test_off_policy.cpp` 29 个、`test_on_policy.cpp` 10 个、`test_checkpoint.cpp` 16 个），supervised 群 13 份配置（`test_training.cpp` 45 个覆盖 mlp/torchscript×grad accumulation×错误配置），general 群 8 份配置（`test_losses.cpp` 23 个数值断言）。共享 `tests/test_utils.h:47` 的 `get_config_path` 三级解析让测试任意 cwd 可跑。

## 8. 陷阱勘误（源码实证）与新人路线

1. **CMake 拼写笔误钉版**：`CMakeLists.txt:265` 写的是 `CMAKE_Fortrain_COMPILER_ID`（少个 a），GNU 分支条件永假，gfortran 构建时 `-cpp` 预处理 flag 永远拿不到；NVHPC 分支（250/263 行）拼写正确不受影响。
2. **ppo.h 注释勘误**：`ppo.h:84` 注释明言 stable baselines 用 `torch.min` 是错的、必须 `torch.minimum`（逐元素 vs 归约语义），第 85 行实际采用 minimum。
3. **base_loss.h 真 self-include**：`base_loss.h:24` `#include "internal/base_loss.h"` include 自己，全靠第 18 行 `#pragma once` 才不成环——复制该文件时别去掉 guard。
4. **exceptions.h 反向 include**：`exceptions.h:24` 内部头 include 公共头 `torchfort.h`（internal→public 反向依赖），且 `exceptions.h:51-54` 的 `THROW_NVSHMEM_ERROR` 宏引用的 `NvshmemError` 类全仓不存在，一旦使用即编译错。
5. **PER 全局最小归一化**：`replay_buffer.h:369-373` 注释钉版权重 w_i=(min_p^alpha/p_i)^beta 且等号 1 仅属于全局最低优先级样本——这是学术约束不是实现随意。
6. **armortization 陷阱**：`torchfort.h:290` 文档明说 tensor_list 按引用持有外部内存，add_tensor 后改外部缓冲=改张量数据。

新人路线：先跑 `examples/fortran/simulation`（监督最短路径）→ 读 `torchfort.h` 公共面 → cart_pole 理解 RL 四步循环 → 改算法从 `rl/off_policy.h:42` 纯虚表切入 → 测试从 `tests/general/test_losses.cpp` 起步（无环境依赖）。行号锚基于 HEAD 核实。
