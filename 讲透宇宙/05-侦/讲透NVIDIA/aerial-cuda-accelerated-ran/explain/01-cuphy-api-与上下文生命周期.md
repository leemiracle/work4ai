# cuPHY 公共 API 面与上下文生命周期

## 一、角色定位

cuPHY 是 aerial 栈中 5G 物理层（L1）计算的 CUDA 加速库，对上承接 cuPHY-CP（fapi 到 CUDA 的控制面适配器），对下直接驱动 GPU kernel。它对外的全部契约收敛在两个头文件里：`cuphy.h` 定义类型与枚举（错误码、上下文、张量描述符），`cuphy_api.h` 定义 67 个 `CUPHYWINAPI` 导出函数（本仓 grep 实测计数）。这套 API 是纯 C 接口——`extern "C"` 包裹（cuPHY/src/cuphy/cuphy_api.h:42），句柄全部是不透明指针，内部实现却是 C++ 对象（异常、RAII、继承）。本主题回答：这个「C 皮 C++ 骨」的分层如何构造，句柄如何生灭。

## 二、内部结构

分层从两个方向看。**纵向**：`cuphy.h` 只见 `struct cuphyContext;` 前向声明（cuPHY/src/cuphy/cuphy.h:1215）与 `typedef struct cuphyContext* cuphyContext_t;`（cuphy.h:1219）；真正的空基类定义在内部的 `cuphy_context.hpp:30-32`——一个显式留空的 `struct cuphyContext {}`，注释明言「用于 cuphy.h 中的前向声明」。派生类 `cuphy_i::context` 公有继承它（cuphy_context.hpp:47），缓存四项设备属性：deviceIndex、compute capability（`(major<<32)|minor` 打包成 uint64_t，cuphy_context.hpp:37-40）、max shared memory per block optin、SM 数（cuphy_context.hpp:72-75），外加一个 soft demapper 上下文（cuphy_context.hpp:76）。构造函数逐项调 `cudaDeviceGetAttribute` 而非 `cudaGetDeviceProperties`，注释写明「无需全量属性」（cuPHY/src/cuphy/cuphy_context.cpp:36-38）。

**横向**：API 面按对象分组，grep 统计出 14 组 create/destroy 对——PuschRx/PucchRx/SrsRx/PrachRx（上行四大接收机）、PdschTx/PdcchTx/SsbTx/CsirsTx/BfwTx（下行发射链）、以及 BatchPrm 批量参数对象（如 cuphy_api.h:725 的 `cuphyCreatePuschRx`、cuphy_api.h:916 的 `cuphyDestroyPuschRx`）。每组生命周期固定为四拍：`Create`（静态参数定型+资源预分配）→ `Setup`（每 slot 动态配置）→ `Run`（入队 CUDA stream）→ `Destroy`。静态参数结构体如 `cuphyPuschStatPrms_t` 明确是「资源供给上限」语义：nMaxCells/nMaxTbs/nMaxCbsPerTb/nMaxTotCbs/nMaxRx/nMaxPrb 一整排 max 字段（cuphy_api.h:295-299），还有 CUDA stream 优先级 `stream_priority`（cuphy_api.h:292）——Create 时即定死资源包络，Setup 只在包络内填量，这是 GPU 资源「一次分配多次复用」的典型 RAN 手法。

## 三、外部连接

C API 的消费方有三层。最直接的是 `cuPHY/examples/common/cuphy.hpp` 的 C++ RAII 薄壳：`cuphy::context` 构造函数调 `cuphyCreateContext` 失败即抛 `cuphy_fn_exception`（cuphy.hpp:238-247），配合 `context_deleter` 与 `unique_ctx_ptr`（cuphy.hpp:217-229）把裸句柄纳入 `std::unique_ptr`。第二层消费方是 cuPHY-CP 与 testBenches，它们直接吃 C API。第三层是 pyaerial（Python 绑定），经由更底层封装间接到达。反向依赖上，`cuphy.cpp`/`cuphy_common.cpp` 等 3000+ 行实现文件 include `cuphy_internal.h`（859 行）——内部工具箱：`CUDA_BOTH` 宏、round_up/div_round_up 模板（cuphy_internal.h:187-211）、half2x2/half8 对齐向量类型（cuphy_internal.h:280-303）、texture object 包装（cuphy_internal.h:563）以及 CUDA_CHECK 宏（cuPHY/src/cuphy/common_utils.hpp:27）。

## 四、数据流

以一次上下文生灭走完整链路：用户调 `cuphyCreateContext(&ctx, 0)` → `cuphy_common.cpp:109` 入口先空指针检查、置 `*pcontext = nullptr`，然后 `new cuphy_i::context` 并 `static_cast<cuphyContext*>` 上抛句柄（cuphy_common.cpp:119-120）；构造期抛出的任何异常被 catch 块翻译回 C 状态码——`bad_alloc`→`ALLOC_FAILED`、其余→`INTERNAL_ERROR`（cuphy_common.cpp:122-129）。**这就是「C 皮 C++ 骨」的关键缝合点：异常边界**。examples 侧的通用版是 `tryCallableAndCatch` 模板（cuphy.hpp:161），八层 catch 链把 cuda/cuda_driver/cuphy/cuphy_fn/bad_alloc/out_of_range/invalid_argument/兜底逐类映射回 `cuphyStatus_t`，且每层用 `NVLOGE_FMT` 记事件日志（cuphy.hpp:171）。销毁是对称的 `static_cast` 下转 + `delete`（cuphy_common.cpp:135-144）。张量描述符同构：`cuphyCreateTensorDescriptor` 内部 `new tensor_desc`（cuphy_common.cpp:158），销毁即 delete。运行期数据以 `cuphyTensorPrm_t {desc, pAddr}` 二元组传递（cuphy.h:1289-1293）——描述符定形，指针定址，二者分离使同一描述符可复用于多块缓冲。

## 五、设计决策

四个可圈可点的取舍。其一，**空基类 + 继承**而非 void*：`cuphy_i::context : public cuphyContext`（cuphy_context.hpp:47）让 `static_cast` 在类型系统内闭环，比 `reinterpret_cast<void*>` 安全，代价是多一个空基类——零开销（空基类优化）。其二，**状态码全集只有 17 个**（cuphy.h:363-380 的 `CUPHY_STATUS_SUCCESS` 到 `CUPHY_N_STATUS_CONFIGS`），细粒度失败信息靠 PUSCH 专用状态枚举（cuphy.h:389 起，二十余种 SETUP_ERROR）与 nvlog 事件补充，避免公共枚举膨胀。其三，**属性缓存而非每次查询**：context 只取 4 个属性（cuphy_context.cpp:51-61），SM 数与 shmem optin 是 kernel 启动配置（occupancy、动态共享内存）的决策输入，缓存后热路径零 CUDA runtime 调用。其四，**异常只活在边界内**：库内部用 `cuphy_err.hpp` 的四个异常类（cuda_exception cuphy_err.hpp:35、cuphy_exception cuphy_err.hpp:83、cuphy_fn_exception cuphy_err.hpp:100 等），资源管理用 `unique_device_ptr`/`make_unique_device`（cuphy_internal.h:415-418）与 pinned/array deleter 家族（cuphy_internal.h:385-409），全部在 C 边界内消化。

## 六、新人提示

第一，读 API 先读 `cuphy.h` 的 doxygen `\defgroup` 分区（CUPHY_CONTEXT cuphy.h:1207、CUPHY_TENSOR_DESC cuphy.h:1272），那是官方目录。第二，找实现别在 `cuphy.cpp` 里死磕——create/destroy 分散在 `cuphy_common.cpp`，PUSCH 链在独立文件；用 grep `CUPHYWINAPI` 定位。第三，注意 `cuphy.hpp`（examples）与 `cuphy_context.hpp`（src）是两个世界的同名物：前者是给示例/测试的 RAII 门面（含显存足迹统计 cuphy.hpp:79 `cuphyMemoryFootprint`），后者是库内部对象。第四，调 Create 失败先查静态参数的 max 字段是否互相矛盾（nMaxCellsPerSlot ≤ nMaxCells，cuphy_api.h:299 注释），这类配置错误占新手问题大半。第五，改内部代码时守住「C 边界无异常外泄」铁律——任何新 throw 必须确认被 tryCallableAndCatch 式边界捕获，否则直接进程崩溃。第六，tree-sitter 对这套 `typedef struct` 不透明指针模式提取良好，但对 `.cu` 盲区意味着 PUSCH Run 的真正 kernel 逻辑要去 error_correction 等目录看（见第 03 篇）。

