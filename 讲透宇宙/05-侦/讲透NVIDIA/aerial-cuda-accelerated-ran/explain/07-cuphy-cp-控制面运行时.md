# 07 · cuPHY-CP 控制面运行时：cuphycontroller、cuphydriver 与时隙命令协议

## 角色定位

cuPHY-CP 是 aerial 仓的控制面大本营：cuPHY 只管"一个时隙的比特怎么算"，cuPHY-CP 管"谁来调度、何时启动、如何与 L2/前传/O-RU 交接"。三类核心组件：

- **cuphycontroller**：进程入口。`cuphycontroller/examples/cuphycontroller_scf.cpp:124` 的 `main()` 是 L1 高层应用的装配现场——解析 YAML、装配 `context_config`、初始化 CUDA/nvlog、拉起 driver，最后进入 SCF FAPI 或 standalone 自环模式。
- **cuphydriver**：驱动层，源码按 `src/common`/`src/downlink`/`src/uplink` 切分，核心状态汇聚在 `PhyDriverCtx`。
- **gt_common_libs/slot_command**：跨组件协议头。`slot_command.hpp:60` 的 `slot_command_api` 命名空间，是 FAPI 解析器、driver、前传共用的时隙命令词汇表。

配套角色：**ru-emulator**（O-RU 仿真器，`ru-emulator/ru_emulator/main.cpp:38`）用于无真实射频的端到端验证；**e3agent-standalone** 让 dApp 在无 GPU 环境调试 E3AP 遥测（`README.md:3`），用 `E3RT` trace 回放替代 Data Lake。

## 内部结构

### 时隙命令协议（slot_command.hpp）

1993 行几乎全是结构体与类型别名：

- **时序层**：`oran_slot_ind`（`slot_command.hpp:148`）是 O-RAN 前传格式，`slot_indication`（`slot_command.hpp:161`）是 3GPP 格式（SFN+slot+tick）；`to_oran_slot_format()`（`slot_command.hpp:188`）的 `slot_/2`、`slot_%2` 换算隐含 30kHz SCS 假设。
- **信道层**：`channel_type` 枚举（`slot_command.hpp:213`）以 DL 在前、UL 在后固定编号（PDSCH_CSIRS=0 … BFW=13），`type_traits` 特化（`:1095`）把枚举映射到 per-channel 参数结构。
- **容量层**：容量常量普遍带 `ENABLE_64C` 双档（`slot_command.hpp:71-77`），一份头文件服务两套部署形态。
- **命令层**：`slot_command`（`slot_command.hpp:1990`）= 时隙时序 + per-cell 子命令数组 + 跨小区共享的 `cell_group_command`；**回调层** `ul_slot_callbacks`（`slot_command.hpp:2124`）以 C 函数指针+context 裸形式声明 UL 各信道完成回调。

### PRACH offload 重配置（前置声明甄别）

`cuphydriver/include/prach_offload_reconfig.hpp:84` 的 `PrachOffloadReconfig` 是控制面最精致的状态机，解决"其它小区正在跑时如何无中断重配活动小区的 PRACH"。注意 `prach_offload_reconfig.hpp:31-34` 只有 `class PhyPrachAggr; class Cell; struct cell_phy_info;` 等**前置声明**——头文件刻意不引入完整定义，把依赖压到 .cpp，是编译防火墙手法。

生命周期五步在 `reconfigure()` 模板（`:125`）编排：`stage → create temp handles → commit_static_config → commit → arm`。commit 前失败即 `discard()` 回滚；arm 后不阻塞，交接在后续 SLOT.INDICATION 的 `tryCommit()`（`prach_offload_reconfig.cpp:131`）里逐聚合器排干，挂起交换用 64 位掩码跟踪（`:36` 守住不上溢）。

### controller 装配流程

main 装配带：读配置（无参默认 `cuphycontroller_F08.yaml`，`cuphycontroller_scf.cpp:144-160`）→ PTP 检查与 green contexts 设置（`:205`、`:263`）→ 装配 `context_config` → `pc_init_phydriver`（`:525`）→ `mlockall` 锁页（`:545`）→ 分叉：standalone 自环或 SCF 模式（`scf_5g_fapi::init()` + `PHY_group::start()`，`:616-632`），最后关闭 CuphyOAM（`:660-662`）。

## 外部连接

- **L2 侧**：controller 经 `scf_5g_fapi::init()` 接入 scfl2adapter 的 FAPI 协议栈，L2 消息最终翻译成 slot_command（见 explain 08）。
- **PHY/前传侧**：`slot_command.hpp:37-41` 直接 include `cuphy_api.h`/`cuphy.h`/`aerial-fh-driver/oran.hpp`，per-channel 参数内嵌 cuPHY 动态参数结构；`prb_info_common_t_`（`:1117`）的 startPrbc/numPrbc/reMask 就是 O-RAN C-Plane section 原语。
- **OAM/E3**：`cuphyoam.cpp:44` 的 `CuphyOAM::getInstance()` 单例挂在 controller 尾部；`scf_fapi_oam_services.cpp:25` 提供 M-Plane 小区增删。E3 开关与 ZMQ 端口由 `ctx_cfg.e3_*` 注入（`cuphycontroller_scf.cpp:369-372`）；`l1_cell_update_cell_config_caller_runs`（`cuphydriver/src/common/cuphydriver_api.cpp:3576`）则是 OAM 触发活动小区重配的 API 入口，`l1_try_commit_prach_offload_handover`（`:3645`）每时隙排干挂起交接。

## 数据流

SCF 模式稳态（以 UL 为例）：L2 经 nvIPC 送 UL_TTI.request → scfl2adapter 解析 PDU 填充 `cell_group_command::get_pusch_params()` 返回的 `pusch_params`（`slot_command.hpp:1770`）→ 前传收 U-Plane IQ、order kernel 重排后，driver worker 启动 cuPHY pipeline → 结果经 `ul_slot_callback`（`:2055`）回传；输出缓冲 `ul_output_msg_buffer`（`:2019`）携带 nvIPC 句柄，`zero_copy` 标记 D2H 是否直写 nvIPC 缓冲。

PRACH offload 是"预演-换装"线：`stageCellConfig`（`prach_offload_reconfig.cpp:39`）把新配置写进每个聚合器的 staged 副本（不动活状态）；各聚合器对 occasion 起始索引必须一致，`:60` 用 `gsl_Expects` 断言——分歧意味着布局漂移，宁可崩溃不可静默。`createObjects()`（`:67`）造临时（PONG）句柄，`commit()`（`:82`）发布活向量，arm 后 `tryCommit()` 扫描空闲聚合器逐个 `changePhyObj()`、清 pending_mask 位（`:141-147`）。

## 设计决策

- **两套聚合模型并存**：`cell_sub_command`（`slot_command.hpp:1423`）是 per-cell 模型，参数按需惰性创建（`create_if`，`:1497`）；`cell_group_command`（`slot_command.hpp:1723`）构造函数**全量急切分配**九类参数（`:1937` 注释明说急切分配、create_if 只注册）。前者省内存、后者省时延，新代码走组命令。
- **无锁发布的内存序**：`slot_command::reset()`（`slot_command.hpp:2007`）末尾 `atomic_thread_fence(memory_order_release)` 的注释说明：ring 槽位复用时保证 reset 写入先序于消息处理线程的读取，acquire 侧是 `nv_phy_slot_dispatch.cpp` 的 `tasks_in_flight.fetch_sub`——为弱序 aarch64/Grace CPU 兜底。
- **类型化结果+模板注入**：`PrachReconfigOutcome`（`prach_offload_reconfig.hpp:40`）把六个生命周期阶段显式命名，`toReconfigOutcome()`（`:56`）把内部错误映射到对调用方有意义的结局；`commit_static_config` 以转发引用模板注入（`prach_offload_reconfig.hpp:125`）——它触碰 PhyDriverCtx/Cell 状态而非 PRACH 状态，不归本类持有。
- **前置检查先于提交**：`armable()` 在 `reconfigure()` 开头查（`prach_offload_reconfig.hpp:133`），保证永不出现"commit 已发布而 arm 失败"的半提交态。`cancel()` 则刻意不接线（`:178` 注释）：让 armed handover 自然排干是 legacy 等价行为。

## 新人提示

1. **先读 slot_command.hpp 注释密度最高的两处**：`pm_group::nCacheEntries` 的 DEPRECATED 块（`slot_command.hpp:1686-1693`）讲清"单一计数器无法正确索引三个不同容量的 cache 数组"这一并发坑；`MAX_DL_EAXCIDS 32` 的 TODO（`:44`）提示缩到 16 会引发 sendCplane 时序误报——魔法容量背后都有实机调优史。
2. **PRACH offload 只在 store-replay 构建里存在**：`ENABLE_FAPI_STORE_REPLAY` 宏门（`cuphydriver_api.cpp:3589`）之外，活动小区重配直接返回不支持（`:3614`）。读代码先确认构建形态。
3. **PDCCH 的 cell list 管理 per PDU 而非 per cell**（`slot_command.hpp:673-676` 注释），照搬其它信道的直觉会出错。
4. **ru-emulator 是理解前传的最短路径**：`oran.cpp`/`fh.cpp`/`pdsch.cpp` 按信道分文件实现 O-RU 行为，可当 O-RAN 报文的可执行规格书。
5. **E3 生态入口在 e3agent-standalone**：写 dApp 从其 README 入手最快。
