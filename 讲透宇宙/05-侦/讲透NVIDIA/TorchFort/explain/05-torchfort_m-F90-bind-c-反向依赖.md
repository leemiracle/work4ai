# 05 · torchfort_m.F90 与 bind(c)：Fortran 反向依赖链

## 角色定位

`src/fsrc/torchfort_m.F90`（10788 行）是全仓最大的单文件：以一己之力把整个 C ABI 复刻成 Fortran 模块，357 个包装函数、339 条 module procedure 展开。它存在的理由是依赖方向的反转——TorchFort 主库（C++/LibTorch）不需要懂 Fortran，Fortran 侧自己"反向"声明 C 接口再包装：**F90 模块 →（interface 声明的 C 原型）→ torchfort.h 导出符号 → torchfort.cpp/rl 实现 → LibTorch**。MPI 通信器沿同一条链传下去：Fortran 整数句柄 → `MPI_Fint` → `MPI_Comm`。构建上它独立成 `torchfort_fort` 共享库（`CMakeLists.txt:259` 的 add_library），只有开 `TORCHFORT_BUILD_FORTRAN`（`CMakeLists.txt:249`）才编。

## 内部结构

文件骨架四段：

**枚举复刻段**：`module torchfort`（`torchfort_m.F90:19`）开头 `use, intrinsic :: iso_c_binding`（20 行）与 iso_fortran_env（21），`#ifdef _CUDA` 引 cudafor（22-24，设备指针变体的前提）。随后三个 `enum, bind(c)` 逐值复刻 C 枚举——dtype（`torchfort_m.F90:25-30`，TORCHFORT_FLOAT=-1 起四个负值）、device（33-36）、result（38-46，七返回码）。bind(c) 保证 C/Fortran 底层整数表示一致，这是跨语言枚举安全的唯一机制。不透明句柄 `type, bind(c) :: torchfort_tensor_list`（`torchfort_m.F90:49-51`）只包一个 `c_ptr`——Fortran 侧永远不解引用。

**C 原型 interface 段**（`torchfort_m.F90:54` 起）：每个 C 函数一个 `bind(C, name="...")` 声明，如 `torchfort_wandb_log_int_c` 挂名 `torchfort_wandb_log_int`（55-61 附近）。字符串参数全部按 `type(*)` 假形状+调用侧 `trim(mname)//C_NULL_CHAR` 拼接传 NUL 终止——Fortran 字符串本身不带终止符，这是 C 边界的硬规矩。MPI 通信器在 Fortran-2008 风格下用本地 `type, bind(c) :: MPI_Comm` 包一个整数 MPI_VAL（`torchfort_m.F90:1104-1106`，同样的模式在 7383/8712 重复三次给 RL 侧）。

**包装函数段**：357 个函数体，样板即 `torchfort_train_float_2d_2d`（`torchfort_m.F90:4323`）：拿假定形状数组 → `size(shape(input))` 求 dim（4334 附近）→ block 块里把 Fortran shape 拷进 `integer(c_int64_t)` 数组（C 侧要 int64_t shape）→ 调 `torchfort_train_c` 传 `TORCHFORT_FLOAT` 枚举与 stream。每个 dtype×秩组合一个函数；`_dev` 变体（`real(real32), device` 声明，`torchfort_m.F90:4323` 后紧跟的 `_dev` 版本）承接 CUDA Fortran 设备数组，498 行 `_dev` 相关代码全靠 `#ifdef _CUDA` 条件编译。

**generic interface 段**：`interface torchfort_train`（`torchfort_m.F90:727`）到 `end interface`（`torchfort_m.F90:830`）把 {float,double}×{1d..5d 输入}×{1d..5d 标签} 全组合折叠回统一名 `torchfort_train`——编译器按实参的 dtype 与秩自动选择具体过程。inference/update_replay_buffer 等同样处理。用户侧因此获得与 C 几乎等价的调用体验。

## 外部连接

向上：三个 example 程序 `use torchfort`（`examples/fortran/graph/train.f90:71`、simulation 同款）；graph 示例直接声明 `type(torchfort_tensor_list)` 四件套（`graph/train.f90:91-92`）走 multiarg 路线。向下：全部符号锚在 `torchfort.h`/`torchfort_rl.h` 的导出名。构建链的勘误钉版：`CMakeLists.txt:250`（fortran 库属性）与 263 行给 NVHPC 加 `-cpp -cuda`，而 265 行 GNU 分支写的是 `CMAKE_Fortrain_COMPILER_ID`（拼写少一个 a）——条件永假，gfortran 构建永远拿不到 `-cpp` 预处理 flag（`CMakeLists.txt:266`）。实际影响被两个事实缓解：`.F90` 大写扩展名本身触发 gfortran 预处理、GNU 路径也不需要 `-cuda`；但若未来 Fortran 侧 `#ifdef` 依赖 `-cpp` 显式打开，这行笔误就会变成真 bug。

## 数据流

以 graph 示例的 OpenACC 零拷贝链为例：`acc_map_data` 后的设备指针留在 tensor list（`graph/train.f90:151-165` 的 create+add_tensor 四连）→ `torchfort_train_multiarg("mymodel", inputs, labels, loss_val, extra_loss_args)`（`graph/train.f90:180`）→ F90 包装拆 shape → C 符号 → `training.cpp` 的 multiarg 实现 → extra_loss_args（node_types）直达损失函数。监督侧 simulation 示例则更简单：`acc_set_device_num` 分配仿真 GPU（`simulation/train.f90:152`）后 `torchfort_create_model("mymodel", configfile, model_device)`（`simulation/train.f90:202`）建立训练系统，宿主数组经 `torchfort_train` 的 float/double×秩 generic 分派进 C。tensor_list 生命周期四步闭环：create（151）→ add_tensor（157-165）→ 训练循环反复用 → destroy（`graph/train.f90:227-230`）。

## 设计决策

一、**生成式重复而非泛型**：Fortran 没有 C++ 模板，409 个包装（dtype×秩×CPU/GPU）只能机械展开——单文件 10788 行是语言限制的直接代价，换来的是编译期类型检查完整、调用点零装箱。二、**枚举 bind(c) 复刻而非数值硬编码**：若 C 侧改枚举值，F90 重编即对齐；硬编码整数则会静默错位。三、**shape 在包装层转 c_int64_t**：C ABI 只认 int64_t，转换收在边界函数，用户数组仍用自然 Fortran 假定形状。四、**_dev 变体独立成函数而非运行时分支**：CUDA Fortran 的 device 属性是编译期属性，条件编译是最诚实的表达。

## 新人提示

给 C API 加函数时，F90 侧要同步四处：C 原型 interface、至少 float/double×常用秩的包装、generic interface 追加 module procedure、必要时 `_dev` 变体——漏一处是链接错或调用歧义。字符串参数记得 `trim(...)//C_NULL_CHAR`，漏 C_NULL_CHAR 是最经典的段错误来源。`use torchfort` 前确认链接的是 `torchfort_fort` 库；排查符号缺失用 `nm -D libtorchfort_fort.so | grep train_c`。测试侧 Fortran 没有独立单测，examples 即集成测试，CI 脚本 `.github/scripts/run_ci_tests.sh` 内有运行入口。
