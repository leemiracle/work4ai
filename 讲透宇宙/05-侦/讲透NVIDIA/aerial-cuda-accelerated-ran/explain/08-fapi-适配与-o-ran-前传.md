# 08 · FAPI 适配与 O-RAN 前传：scfl2adapter 协议栈与 aerial-fh-driver

## 角色定位

本篇覆盖 cuPHY-CP 里两段"翻译"工作。**scfl2adapter** 把 L2 说的小基站论坛 FAPI 方言（SCF 222 规范）翻译成仓内通用的 slot_command；**aerial-fh-driver** 把 slot_command 再翻译成 O-RAN 前传的 eCPRI C-Plane/U-Plane 报文。两者一进一出，构成 L2 ↔ PHY ↔ 射频单元的完整协议链。

scfl2adapter 的核心是 `lib/scf_5g_fapi/` 目录：`scf_5g_fapi.h` 是纯 C 声明头（FAPI 消息与 TLV 内存布局），`scf_5g_fapi.cpp` 把 `mac`/`phy` 实例注册进工厂，其余按信道拆成 per-PDU parser（`scf_5g_fapi_pdsch_pdu_parser.hpp` 等约 30 个文件）。aerial-fh-driver 是独立 C++ 库，公共 API 全收在 `include/aerial-fh-driver/api.hpp` 的 `aerial_fh` 命名空间，以不透明句柄（`FronthaulHandle`/`NicHandle`/`PeerHandle`/`FlowHandle`，`api.hpp:49-67`）隐藏 DPDK/DOCA 细节。

## 内部结构

### scf_5g_fapi.h：零长数组的协议头

这份 1749 行的纯 C 声明头是 FAPI 消息的"可执行规范"。标志性惯用法是 **GNU 零长数组尾随 payload**：结构体最后一个成员声明为 `uint8_t payload[0]`（`scf_5g_fapi.h:371`）或 `data[0]`（`:379`）、`tlvs[0]`（`:477`）、`val[0]`（`:397`）——结构体不占 payload 空间，收到 FAPI 缓冲后直接把指针 cast 成头结构，尾部紧贴变长数据，配合 `__attribute__((__packed__))` 消除填充；代价是 tree-sitter 对它零提取（图谱阶段靠源码补录）。

最精巧的是 TLV 头 `scf_fapi_tl_t`（`scf_5g_fapi.h:389`）：`tag` + 条件编译的 `length`（`SCF_FAPI_10_04` 下 32 位、否则 16 位，`:392-396`）+ `val[0]`。它内嵌 C++ 方法但仍保持 packed C 布局：`AsValue<T>()`（`:409-415`）用 `std::memcpy` 而非解引用 reinterpret_cast——注释明说 10.04 布局把 val 放在 offset 6，不保证按 T 自然对齐；`As<T>()`（`:418`）裸 cast 只用于已验证对齐场景。`Set()`（`:449-458`）写入后按 SCF 222 §3.3.1.4 前进到下一个 TLV：`((length+3)/4)*4` 四字节对齐。

### uci_config_parser：整文件条件编译的甄别

`scf_5g_fapi_uci_config_parser.hpp` 从 `:21` 的 `#ifdef SCF_FAPI_10_04` 到 `:67` `#endif`——**整个文件**包在条件编译块内。该宏由 `cuPHY-CP/CMakeLists.txt:167` 的 OPTION 控制（默认 OFF）并经 `:210` 注入。默认构建里这个翻译单元是空的，静态扫描看不到它引用同目录的 `scf_5g_fapi.h`（`:24` 的 quoted include 在 scanner 盲区）。

它导出的唯一函数 `parse_uci_config_tlv()`（`scf_5g_fapi_uci_config_parser.hpp:61`）把 UCI CONFIG TLV 解析成 CSI-2 map 缓冲，返回 `uci_config_parse_result`（`:34`）。实现是"先验证后拷贝"：边界检查全过才写目标缓冲，失败则目标原样不动。`.cpp` 的失败清单：payload 截断（`scf_5g_fapi_uci_config_parser.cpp:89`）、sigma 位移超 size_t 位宽（`:105`）、trailing bytes（`:127`）、map 尺寸乘法溢出（`:48` 的 static_assert）。

### aerial-fh-driver api.hpp：七组 API

api.hpp 按功能分组：Setup 走 `open()`→`add_nic()`→`add_peer()`→`add_flow()` 四级句柄树（`api.hpp:125`/`:173`/`:430`/`:672`）；`FronthaulInfo`（`:82-98`）携带 DPDK 线程核、精确发送调度粒度（500ns~1ms）、rivermax 开关；`PeerInfo`（`:399-416`）描述对端 DU/RU 的 MAC/VLAN/压缩方式。Tx 侧 `CPlaneSectionInfo`（`:878-913`）用 union 承载 O-RAN section type 0/1/3/5，`UPlaneMsgMultiSectionSendInfo`（`:1082-1092`）支持单消息多 section（上限 `kMaxSectionNum=273`，`:69`）；Rx 侧 `rx_queue_sync`（`:1265-1274`）是 GPU order kernel 的同步结构。

## 外部连接

- **对 L2**：`scf_5g_fapi::init()`（`scf_5g_fapi.cpp:145`）把 creator 注册进 `nv::mac_factory`/`nv::phy_factory`，运行时按 YAML 的 adapter 名实例化；`get_fapi_msg_name()`（`:26`）覆盖 SLOT.ind/DL_TTI.req/RACH.ind 等二十余个消息号。
- **对 cuPHY**：parser 产出直接填 slot_command 的 per-channel 参数（见 explain 07），头文件 include `cuphy.h`（`cuPHY-CP/scfl2adapter/lib/scf_5g_fapi/scf_5g_fapi_uci_config_parser.hpp:23`）。
- **对 NIC**：api.hpp 前置声明 `rte_mbuf`/`rte_mempool`（`api.hpp:40-41`）并把 `doca_gpunetio.h` 收进公共头（`:36`）。
- **nvIPC 底座**：L2↔L1 消息走 gt_common_libs/nvIPC。`nvIPC/doca/nv_ipc_doca_if.c`（2331 行 C 大文件）的 DOCA 路径整体包在 `#ifdef NVIPC_DOCA_GPUNETIO`（`:40-43` include rte_eal.h/doca_gpunetio，`:1701` 调 `rte_eal_init`）；`:55` 的 `#include "nv_ipc_config.h"` 是全仓不存在的遗留 include（勘误钉版）。
- **对 ru-emulator**：`prepare_cplane()`（`api.hpp:946`）与 mbuf 直通接口（`:1411`）专为 RU 仿真器离线预制报文设计。

## 数据流

DL 方向：scfl2adapter 收到 DL_TTI.req → per-PDU parser 填 `cell_group_command` → cuphydriver 计算完 IQ 后调 `prepare_uplane()`（`api.hpp:1109`）把描述符转成 mbuf 链并挂 `UPlaneTxCompleteNotification`（`:1011`）→ 到点后 `send_uplane()`（`:1214`）触发网卡；C-Plane 走 `send_cplane()`（`:960`），mMIMO 换 `send_cplane_mmimo()`（`:974`）。GPU 直发路径由 `setup_uplane_gpu_comm()`（`:1555`）预置 TX request，`PreparePRBInfo`（`:299-334`）携带 per-cell PRB 指针与一串 CUDA event 做压缩/拷贝/触发同步。

UL 方向：`receive()`/`receive_until()`（`api.hpp:1285`/`:1308`）按 peer 收包，产出 `MsgReceiveInfo`（`:1251-1257`，buffer+长度+rx_timestamp），消费完调 `free_rx_messages()`（`:1330`）；多流乱序由 GPU order kernel 按 `rx_queue_sync` 重排后才进 cuPHY。

## 设计决策

- **纯 C 声明头+packed 零长数组**：FAPI 布局即结构体、报文即内存，实时路径只做指针运算；代价是放弃类型安全，故 TLV 读取严格区分 `AsValue`（memcpy 对齐安全）与 `As`（裸 cast）两条路。
- **协议版本用编译期开关而非运行时协商**：`SCF_FAPI_10_04` 改变 TLV length 位宽（16↔32 位），仓内选择整个 adapter 按版本重编译，换取零分支解析热路径；uci parser 整文件条件编译是同一决策的极端形态。
- **句柄化隐藏后端**：api.hpp 全用 `void*` 句柄+自由函数，DPDK/DOCA/Rivermax 后端（`FronthaulInfo::rivermax`，`api.hpp:92`）在同一 API 下切换；`doca_gpu_inline_cfg`（`:593-600`）预留 GPU inline 推理位。
- **多 NIC 安全的相位拆分**：`PreparePRBInfo::send_mode`（`api.hpp:300-304`）把 GpuComm::send 拆成 PrepareOnly/TriggerOnly 两相——注释（`:327-332`）说明多 NIC 共享 work queue 时 NIC0 先等压缩完成会阻塞 WQ，NIC1 来不及记录 PrePrepare 即死锁。
- **稳定 cell 索引戳**：`set_gpu_request_cell_idx()`（`:1624`）注释解释：GpuComm 的 per-cell ring 状态以稳定索引为键，请求数组位置会跨时隙漂移，不戳索引就写串账本。

## 新人提示

1. **读 scf_5g_fapi.h 别找函数定义**：它是声明+内联 helper 的协议字典，注释直接引用 SCF 222 表号（如 Table 3-2，`scf_5g_fapi.h:366`），对照规范读比对照代码读快。
2. **零长数组是 GNU 扩展**：`payload[0]` 在 `-pedantic` 下告警、C23 才有标准等价物；对这些结构 `sizeof` 得到的是头长度而非含 payload 长度，遍历必须用显式 length 推进。
3. **排查 FAPI 解析问题先看宏**：默认构建没有 SCF_FAPI_10_04，TLV 是 16 位 length；跑 10.04 spec 的 L2 必须重开 CMake 选项，否则 length 截断会伪装成"报文损坏"。
4. **api.hpp 的注释是前传协议课**：`section_id_lookback_index`（`api.hpp:895-912`）整段讲 CSI-RS compact signaling 里多逻辑端口共享 flow 须复用 section ID 的 O-RAN 合规细节。
5. **nv_ipc_config.h 不存在不是 bug**：nv_ipc_doca_if.c:55 的 include 是历史遗留（勘误钉版），grep 不到定义别试图"修复"。
