# 01 · C API 三头：torchfort.h / torchfort_rl.h / torchfort_enums.h 与 config.h.in 模板

## 角色定位

这一组文件是 TorchFort 对外的全部承诺面：四个头文件构成 `extern "C"` 的 C ABI，任何语言（C/C++/Fortran/未来 Rust）只要能调 C 符号就能训练 PyTorch 模型。`torchfort.h`（309 行）管监督学习全流程+通用工具；`torchfort_rl.h`（733 行）管强化学习双族 API；`torchfort_enums.h`（39 行）定义跨语言共享的枚举；`torchfort_config.h.in`（22 行，有效内容一行）是构建期模板。它们是仓内 fanIn 最高的公共面（图谱 hub fanIn=20），所有下游——Fortran 绑定、csrc 实现、examples、tests——都锚定在这里。设计哲学是"薄 API 厚实现"：头文件只声明，不定义任何逻辑，全部实现压在 `src/csrc/`。

## 内部结构

`torchfort.h` 的 include 区暗藏可移植性机关：`torchfort.h:19` 先引构建生成的 `torchfort_config.h`；`torchfort.h:21-25` 在 `TORCHFORT_ENABLE_GPU` 为假时把 `cudaStream_t` typedef 成 `void*`——这使 CPU-only 构建无需 CUDA SDK 就能编译所有含 stream 参数的签名。版本宏三连在 `torchfort.h:31-33`（MAJOR 0/MINOR 4/PATCH 0）。wandb 日志用宏生成三个 dtype 变体：`WANDB_LOG_FUNC`（`torchfort.h:35`）与 `WANDB_LOG_PROTO`（`torchfort.h:42`）拼出 `torchfort_wandb_log_{int,float,double}`。

函数分五组：模型创建三变体——单机 `torchfort_create_model`（`torchfort.h:65`）、MPI 通信器版 `torchfort_create_distributed_model`（`torchfort.h:78`，吃 C 侧 `MPI_Comm`）、Fortran 通信器版 `torchfort_create_distributed_model_F`（`torchfort.h:93`，吃 `MPI_Fint`）。训练两套：裸指针 `torchfort_train`（`torchfort.h:115`，input/label 各带 dim+shape）与 Fortran 布局版 `torchfort_train_F`（`torchfort.h:119`，走 ColMajor 包装）；多参数版 `torchfort_train_multiarg`（`torchfort.h:137`）吃 `extra_loss_args`。推理对称：`torchfort_inference`（`torchfort.h:158`）/`_F`（162）/`_multiarg`（176）。持久化两档：`torchfort_save_model` 只存权重（`torchfort.h:188`），`torchfort_save_checkpoint` 存优化器/调度器/步数全套（`torchfort.h:209`），load 侧 `torchfort_load_checkpoint` 回填 step_train/step_inference 两个出参（`torchfort.h:222-223`）。工具四函数（cudnn benchmark `torchfort.h:231`/tf32 238/host seed 245/cuda seed 252）。tensor_list 五件套在 `torchfort.h:278-305`：create/destroy/add_tensor/add_tensor_F，句柄是 `torchfort.h:48` 的 `typedef void* torchfort_tensor_list_t`。

`torchfort_rl.h` 按算法家族分两段：离策略族前缀 `torchfort_rl_off_policy_*`——create_system（`torchfort_rl.h:67`）/create_distributed_system（86）/`_F`（106）/train_step（129）/predict_explore（153，加噪探索）/predict（185，无噪利用，注释在 166-167 明确区分）/evaluate（221，Q 值评估）/update_replay_buffer 单环境版（260）与 multi 版（304）/checkpoint 三件（327/340/357，其中 load_model 注释 344-345 说明只恢复权重留新优化器给 fine-tune）/is_ready（371）。在策略族 `torchfort_rl_on_policy_*` 同构展开（create_system `torchfort_rl.h:403`、train_step 464、predict_explore 488、predict 520）。

`torchfort_enums.h` 两枚举：dtype 负值编码（`torchfort_enums.h:25`：FLOAT=-1/DOUBLE=-2/INT32=-3/INT64=-4，负值避开与合法 device index 冲突）；返回码七值（`torchfort_enums.h:31-39`：SUCCESS=0 到 NCCL_ERROR=6），`TORCHFORT_DEVICE_CPU=-1` 在第 20 行。`torchfort_config.h.in:21` 唯一一行 `#cmakedefine01 TORCHFORT_ENABLE_GPU` 由 CMake configure 时替换成 `#define ... 1/0`。

## 外部连接

向上：被 `src/fsrc/torchfort_m.F90` 的 interface 块逐函数复刻（bind(c) name 对准这里的符号名）；被 `src/csrc/torchfort.cpp` 实现监督侧、`src/csrc/rl/{off_policy,on_policy}/interface.cpp` 实现 RL 侧。向下：依赖 `mpi.h`（`torchfort.h:26`）与可选 `cuda_runtime.h`（21-22）。`exceptions.h:24` 反向 include `torchfort.h` 是全仓唯一 internal→public 的 include 边（为拿 `torchfort_result_t` 枚举做异常映射）。

## 数据流

以一次 C++ 训练调用为例：用户给 `torchfort_train(name, input, dim, shape, label, ..., dtype, stream)` → 实现层查全局 models 表拿 ModelPack → `get_tensor` 按 dtype 模板把裸指针包成 torch 视图（Fortran 变体加 ColMajor strides）→ 前向/损失/反传 → loss_val 写回用户指针。tensor_list 路线则是用户先 create 句柄（`torchfort.h:278`）、逐个 add_tensor 挂内存（302，按引用不拷贝，文档 290-291 明示），再交给 `_multiarg` API——多输入多输出与 graph 示例的 extra_loss_args 都走这条路。

## 设计决策

一、**_F 后缀族**而非统一 MPI_Comm：Fortran 的通信器是整数句柄，`MPI_Fint` 与 `MPI_Comm` 类型不同，于是每个分布式入口都克隆一个 `_F` 变体（`torchfort.h:93`、`torchfort_rl.h:106`），代价是 API 表面积翻倍，收益是 Fortran 侧零转换胶水。二、**dtype 显式参数+模板实现**：C 无法泛型，所以 `torchfort.h:117` 让用户报 dtype，实现层 dispatch 到 float/double 模板；Fortran 侧再用 generic interface 把 409 个包装函数折叠回统一名。三、**两级持久化**（model vs checkpoint）精确对应"部署推理"与"断点续训"两种需求，RL 侧还加第三级 load_model 支持微调（`torchfort_rl.h:357`）。四、**CPU 构建可移植性**：`torchfort.h:24` 的 void* 退化让无 GPU 环境也能链接全部符号。

## 新人提示

改公共头=改 ABI，Fortran 绑定 409 个函数里凡涉及你改动的签名都要同步 `torchfort_m.F90`；新加函数记得三件事——进 `torchfort_enums.h` 的返回码体系（若可能新错误类）、在 `docs/api/c_api.rst` 补条目、examples 至少一处真实调用。`WANDB_LOG_PROTO` 三连（`torchfort.h:266-268`）与 Fortran 侧 `_c` 后缀原型一一对应，漏一个变体会让 Fortran 链接失败。测试 `_F` 与非 `_F` 的等价性可参考 `tests/supervised/test_distributed_training.cpp` 的模式。
