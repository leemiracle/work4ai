# 04 · csrc 实现层：损失/调度器/模型工厂与异常桥

## 角色定位

`src/csrc/`（34 个文件）是 C ABI 与算法核心之间的实现带：`torchfort.cpp` 实现监督侧公共 API，`rl/{off_policy,on_policy}/interface.cpp` 实现 RL 侧，`setup.cpp`+`lr_schedulers/scheduler_setup.cpp` 组成 YAML→对象的工厂层，`losses/` 与 `lr_schedulers/` 是可插拔组件库，`training.cpp` 装配训练循环，`exceptions.h` 充当 C++ 异常到 C 返回码的翻译官。这一层的组织原则：**C API 函数只做"查表+转发+翻译异常"三件事，所有真实逻辑下沉到 internal**。

## 内部结构

**C API 实现骨架**（`torchfort.cpp`）：全局模型表 `std::unordered_map<std::string, ModelPack> models`（`torchfort.cpp:47`）是整个监督侧的名字空间。每个导出函数一个固定模板——try 块干活、catch `BaseException` 调 `e.getResult()` 翻译返回码（`torchfort.cpp:135` 起的模式在 142/158/172/204/231 等 catch 点反复出现）。`torchfort_create_model`（`torchfort.cpp:71`）最厚：读 YAML→逐组件装配→存入 models 表，内部还嵌套 try 处理 yaml 解析异常（76-78）。工具四函数最薄（`torchfort.cpp:50-66` 一行透传 torch 全局设置）。训练/推理入口把重活委托给 `training.cpp`：`train_multiarg` 在 `training.cpp:119`，其中 `training.cpp:138-139` 给"配置缺 loss 块"抛 InvalidUsage（对应测试 `tests/supervised/configs/missing_loss.yaml` 专门验证此路径）；前向在 `training.cpp:94`，extra_loss_args 搬运到模型设备在 `training.cpp:164-176`。

**工厂层**（`setup.cpp`+`scheduler_setup.cpp`）：五入口——`check_params`（`setup.cpp:38`，supported 与 provided 求差集，未识别参数即报错，这是配置防呆第一闸）、`get_params`（`setup.cpp:73`，YAML 子树→ParamMap）、`get_model`（`setup.cpp:92`）、`get_loss`（`setup.cpp:131`）、`get_optimizer`（`setup.cpp:156`/162 双 overload）与 `get_state`（`setup.cpp:260`）。`get_model` 的分叉：type=="torchscript" 时取 filename 参数构造 wrapper（`setup.cpp:98`），否则查 `model_registry`（`setup.cpp:108` 的 `.at()`），未命中时错误消息枚举全部可用类型（`setup.cpp:113-115`）。注册表本体是宏展开的静态 map：模型注册表 `BEGIN_MODEL_REGISTRY` 落在 `models.h:85`（MLP/CriticMLP/SACMLP/ActorCriticMLP 四键），损失注册表 `BEGIN_LOSS_REGISTRY` 落在 `losses.h:60`，三条 `REGISTER_LOSS` 在 `losses.h:66-68` 注册 L1/MSE/torchscript。宏定义本体在 `defines.h:97-111`——`REGISTER_MODEL(name, cls)` 展开为 `{sanitize(#name), []{...new cls()...}}` 的 lambda 工厂对（`defines.h:100`）。调度器工厂 `get_lr_scheduler`（`scheduler_setup.cpp:34`）按 type 字符串五分支：step（48）/cosine_annealing（58，缺 T_max 报错 65）/polynomial（75，缺 total_iters 报 83）/multistep（93，milestones 需非负且单调递增，校验在 109/113）/linear（119）。

**组件库**：损失基类 `BaseLoss` 纯虚双接口（`base_loss.h:29-33`）。注意**勘误钉版：`base_loss.h:24` 是真 self-include**——`#include "internal/base_loss.h"` include 了自己，全靠 `base_loss.h:18` 的 `#pragma once` 才不成环；这多半是重构时的笔误，但无害且被 pragma 拦下。MSE 实现示范了组件写法：setup 检查 supported_params 后按 reduction 参数构造（`mse_loss.cpp:33`），forward 断言单输入单标签（`mse_loss.cpp:52`）并 flatten 后算损失（`mse_loss.cpp:56`）。调度器基类 `BaseLRScheduler`（`base_lr_scheduler.h:29`）继承 `torch::optim::LRScheduler`，自带通用 save/load 序列化 step_count+当前 lr（`base_lr_scheduler.h:33-53`）；**load 的实现注释值得读**（`base_lr_scheduler.h:56-57`）：`set_optimizer_lrs` 是基类私有方法，只能逐 param_group 手工 `set_lr` 恢复——LibTorch API 可见性逼出来的 workaround。CosineAnnealingLR 实现体在 `cosine_annealing_lr.cpp:30`（update_lr warm start）与 43（get_lrs）。

**异常桥**（`exceptions.h`）：`BaseException`（`exceptions.h:58`）拼装 "TORCHFORT:ERROR: file:line" 前缀消息（62-69），`getResult()` 纯虚（`exceptions.h:74`）由六子类实现——InvalidUsage（80）/NotSupported（87）/InternalError（94）/CudaError（101）/MpiError（108）/NcclError（115），各映射回 `torchfort_enums.h` 的返回码。七个 THROW 宏（`exceptions.h:27-54`）统一携带 `__FILE__`/`__LINE__`。**两处勘误**：其一，`exceptions.h:24` include 公共头 `torchfort.h`，形成 internal→public 的反向依赖（全仓唯一），动机是拿 `torchfort_result_t` 类型；其二，`exceptions.h:51-54` 的 `THROW_NVSHMEM_ERROR` 引用的 `NvshmemError` 类在本文件根本不存在——一旦有人使用该宏即编译错，属死代码陷阱。

## 外部连接

上游消费：`torchfort.cpp` 与两个 `interface.cpp` 是 C ABI 唯一实现方；`model_pack.h:36` 的 ModelPack 把工厂产物（model/optimizer/lr_scheduler/loss/comm/state）聚合成值对象流转。配置面：ParamMap（`param_map.h:84-88` 的 add/get_param 模板三件套+默认值重载 108）经 ParamMapConverter 做 string→类型转换，全部 yaml 键值先变成字符串向量再定型。测试：`tests/general/test_losses.cpp`（23 TEST）用直通 TorchScript 模型手算期望值验证损失数值；`tests/supervised/test_training.cpp`（45 TEST）覆盖工厂全分支含错误配置（`missing_loss.yaml`/`missing_opt.yaml` 两份负面夹具）。

## 数据流

一次 `torchfort_create_model` 的装配流水：YAML 文件 → get_model（model 段）→ get_loss（loss 段，可缺省则训练时抛错）→ get_optimizer（optimizer 段，params 从模型 parameters 注入）→ get_lr_scheduler（可选段）→ get_state（general 段，report_frequency 等）→ Comm（若 distributed）→ 打包 ModelPack 入全局表。此后 train/inference 全部按键查表，零重复解析。

## 设计决策

一、**注册表宏而非手写 switch**：新组件=一行 REGISTER+一个类，工厂零改动；代价是调试栈里多一层 lambda。二、**check_params 白名单制**：拼错参数名立即失败而非静默忽略，HPC 用户配置迁移时这是救命的设计。三、**异常翻译集中在 C API 边界**：internal 全层自由 throw，只有最外层 catch——避免 C ABI 泄漏异常跨语言崩 Fortran。四、**调度器 save/load 自带而不依赖优化器**：checkpoint 里 lr 进度独立成文件，恢复顺序解耦。

## 新人提示

加损失三步：类实现 forward+setup → `losses.h:66` 区块加 REGISTER_LOSS → 补 `tests/general/configs/` 一份 yaml。加模型同理但注册在 `models.h:85`。读 `torchfort.cpp` 抓 71/184/238/313 四个函数即可覆盖 90% 语义。`exceptions.h` 的 NVSHMEM 死宏别用也别删（删除要动 docs），真需要 nvshmem 错误码时应先补 NvshmemError 类与 `torchfort_enums.h` 枚举值。改 ParamMap 转换逻辑记得 `param_map.cpp` 有对应实现体。
