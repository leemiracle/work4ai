# L1 Linux 内核驱动层（KMD / DRM / KFD / IOCTL / 内存管理 / 虚拟化）全厂商逆向报告

> 阶段：Phase 2 (L1) · 采集时间：2026-12-04 · 工具链：`modinfo` / `readelf` / `nm` / 驱动源码与 DKMS 静态剖析  
> 覆盖范围：6 套真实 Linux 内核驱动（NVIDIA `nvidia-590.48.01`、海光 `hycu.ko` 全家桶、沐曦 `metax.ko`、天数 `iluvatar.ko` / `corex-driver-5.0.0.run`、景嘉微 `mwv207` 混淆 DKMS 源码、凌久微 `ljmcore.ko`）

---

## 1. 六大厂商 Linux 内核驱动架构全景对照表

| 厂商 | 核心模块 | 架构范式 | 开源 / 闭源边界 | 设备节点 | 显存 & 页表模型 | 虚拟化 & 互联 | 机密计算 / 加密 IOCTL |
|---|---|---|---|---|---|---|---|
| **NVIDIA**<br>(`590.48.01`) | `nvidia.ko` + `nvidia-uvm.ko` + `nvidia-drm.ko` + `nvidia-modeset.ko` + `nvidia-peermem.ko` | **自研字符设备 + GSP-RM + 独立 UVM 模块** | 混合构建：开源 Linux OS 壳 (`nv.c` / `uvm`) + **17MB 闭源 `nv-kernel.o_binary`**（带未 strip 符号） | `/dev/nvidiactl`, `/dev/nvidia0..N`, `/dev/nvidia-uvm`, `/dev/nvidia-modeset` | 独立 `nvidia-uvm.ko` (84 个 `UVM_*` IOCTL) 管理 VA 预留/缺页迁移/通道绑定 | SR-IOV + `nvswitch` + `nvidia-peermem` (GPUDirect RDMA) | **SPDM (`libspdm_*` AES-GCM/X.509/ECC)** + CC GSP-RM (`confComputeIsSpdmEnabled_*`) |
| **海光 DCU**<br>(`6.4.0-V1.7.0`) | `hycu.ko` (**133MB 含 DWARF**) + `hykcl.ko` (9.5M) + `hsw.ko` (4.3M) + `hyttm.ko` + `hycu-sched.ko` + `hydrm_buddy.ko` + `hy-extra.ko` | **AMD `rock-dkms` (DRM + TTM + KFD) 深度演化版** | `GPL and additional rights`；全套带 `.debug_info` DWARF | `/dev/kfd`, **`/dev/mkfd`**, `/dev/dri/renderD*`, `/dev/hygon_psp_config`, `hsw` cdev | TTM + DRM Buddy + KFD GPUVM + **CRIU GPU 检查点 (`kfd_ioctl_criu`)** | `hsw.ko` PCIe Switch vSwitch + `hyuds` 连接 + XHCL 链路状态 | **国密 SM2/SM4 下沉 KFD**：`kfd_ioctl_get_sm2_pub_key`, `get_sm4_key`, `mp_install_sm4_key` |
| **沐曦 MetaX**<br>(`3.100.0` / `3.10.33`) | `metax.ko` (3.4MB arm64) | **类 AMD 双节点模型（DRM + 专属计算节点 `/dev/mxcd`）** | 预编译 `.ko` (`GPL`，多内核版本预置 `/opt/mxdriver/kernel_module/`) | `/dev/mxcd` + `/dev/dri/renderD*` + `/dev/dri/card*` | `mxcd_ioctl_init_vm_with_drm_fd` 绑定 DRM VM；**内核级 SHMEM** (`export_shmem`/`import_shmem`) | **MetaLink 训练** (`metalink_train_ops`) + RDMA peer_mem (`mxcd_query_peer_mem_interface`, `metax_rdma_dv_get_dbs_doorbell_va`) | **国密 SM2/SM4 下沉 MXCD**：`mxcd_ioctl_get_sm2_pub_key`, **`mxcd_ioctl_memcpy_sm4_decrypt`** |
| **天数智芯**<br>(`5.0.0`) | `iluvatar.ko` (`drivers/misc/`) + `itr_fs` | **纯自研 `misc` 字符设备（零 DRM 依赖！）** | **照搬 NVIDIA 混合模式**：开源 OS 壳 (`itr_drv.c`/`os_interface.c`) + **闭源 `itr_kernel.o_binary` 11.6MB** | `/dev/iluvatar0..N` | 自研 GPU 页表 (`clean_gpu_page_table`) + **VMM PA/VA 分离 (`AIP_VMM_*`)** + Linux IOMMU SVA/IOPF | **原生内置 `kvm`/`mdev`/`vfio` vGPU** (`vgpu_kvm.c`) + `__bi_peer_mem_*` RDMA + DMA-BUF | `AIP_LICENSE_TOOL_SET` (104) + `AIP_IXDEBUGGER` (108) |
| **景嘉微 JM9100**<br>(`1.6.7`) | `jmgpu.ko` (`mwv207-1.6.7-0kylin1` DKMS) | **DRM + Vivante Galcore 内核封装** | **词典随机替换混淆 DKMS 源码**（225 文件，`Dual MIT/GPL` + `GPL`） | `/dev/dri/card*`, `/dev/dri/renderD*` | `JM_GEM_*` 13 个 DRM IOCTL 包装 `jmk_GALDEVICE` (`gckGALDEVICE` 改名) | Xilinx FPGA (`10EE:8018/8019`) + HAPS 仿真板 ID 残留 | — |
| **凌久微 709 所** | `ljmcore.ko.xz` (365KB) | **DRM + VeriSilicon VPU/VCMD 融合** | 麒麟内核签名 `intree: Y`，`Dual MIT/GPL` + `GPL` | `/dev/dri/*` | DRM KMS + VCMD 指令环 (`_AllocateDescRingBuf`, `_CheckFlushMcfeMMU`) | 无计算互联 | — |

---

## 2. 逐厂商深度内核逆向实证

### 2.1 NVIDIA (`nvidia-590.48.01` @ node13 `/usr/src/nvidia-590.48.01/`)
1. **闭源 RM 与 GSP-RM 交界**：
   - `/usr/src/nvidia-590.48.01/nvidia/nv-kernel.o_binary`（**17,481,944 B ≈16.7MiB**，`ELF64 ET_REL x86-64`，16,358 个 `T/t` 符号，`work/L1-kmd/nv-ioctl-verify.txt`）保留完整符号表：
     - GSP RPC 传输层：`_allocRpcMemDesc@0x3547b0`、`_allocRpcMemDescSysmem@0x352620`、`clSyncWithGsp_IMPL@0x30c130`、`CliGetSystemP2pCaps_GSPCLIENT@0x323590`、`clearCePceCacheAndForwardCtrlToGsp@0x1966b0`；
     - 机密计算 SPDM：开源侧包含整套 `libspdm_{aead_aes_gcm,ecc,hkdf,hmac_sha,rsa,x509}.c`，闭源侧由 `confComputeIsSpdmEnabled_{3dd2c9,88bc07}` 门控；
     - 模块开关：`NVreg_EnableGpuFirmware`、`NVreg_EnableGpuFirmwareLogs`、`NVreg_OpenRmEnableUnsupportedGpus`。
2. **双层 IOCTL 协议族**：
   - 控制面：**14 个 `NV_ESC_*` 基础转义码 = `common/inc/nv-ioctl-numbers.h:31-42` 的 12 个**（`CARD_INFO=0`, `REGISTER_FD=1`, `ALLOC/FREE_OS_EVENT=6/7`, `STATUS_CODE=9`, `CHECK_VERSION_STR=10`, `IOCTL_XFER_CMD=11`, `ATTACH_GPUS_TO_FD=12`, `QUERY_DEVICE_INTR=13`, `SYS_PARAMS=14`, `EXPORT_TO_DMABUF_FD=17`, `WAIT_OPEN_COMPLETE=18`）**+ `common/inc/nv-ioctl-numa.h:44-45` 的 2 个**（`NUMA_INFO=15`, `SET_NUMA_STATUS=16`）（`work/L1-kmd/nv-ioctl-verify.txt`：`grep -c` = 12），其余数百种 RM Control/Alloc 命令经由 `NV_ESC_IOCTL_XFER_CMD` 与 RM 对象句柄（`RmControl`）多路复用；
   - 统一虚拟内存面 (`nvidia-uvm/uvm_ioctl.h`)：**共 84 个 `UVM_*` IOCTL**（`UVM_RESERVE_VA=1`, `UVM_REGION_COMMIT=3`, `UVM_CREATE_EVENT_QUEUE=14`, `UVM_REGISTER_GPU_VASPACE=25`, `UVM_REGISTER_CHANNEL=27` 等），完全独立于 RM 驱动处理异构缺页与页面迁移。

### 2.2 海光 DCU (`hycu.ko` 全家桶 @ node18 `/opt/hyhal/dkms/`)
1. **133MB `hycu.ko` 的真相与模块血统映射**：
   - 整组 8 个 `.ko` 均携带完整 `.debug_info`/`.debug_aranges` DWARF 调试节，版本号 `6.4.0-V1.7.0.20260810`（与安装包 `rock-6.4.0-V1.7.0.20260810.run` 一致），与 AMD `rock-dkms` 1:1 映射：
     - `amdgpu.ko` → `hycu.ko` (`C-3000 HCU`, 133MB)
     - `amdkcl.ko` → `hykcl.ko` (9.5MB，内核版本兼容层)
     - `amdttm.ko` → `hyttm.ko` (3.9MB) + `hydrm_ttm_helper.ko` + `hydrm_buddy.ko`
     - `amd-sched.ko` → `hycu-sched.ko` (1.4MB)
     - **海光独有扩展**：`hsw.ko` (4.3MB，PCIe Switch 芯片驱动，含 `hsd_ioctl_create_hswuds_conn` / `hsw_xhcl_get_char_link_{state,width}` / `hsw_read_reg_pcie`) + `hy-extra.ko` (3.9MB，AER RootPort 拓扑诊断 `gpu_aer_*` / `gpu_da_scan_ports` / `gpu_fence_mgr_*`)。
2. **全量 PCI DID 路线图（29 个 `1D94:*` ID）**：
   - `51B7..59B7`, `61B7`, `62B7`（早期/虚拟化/特殊 SKU）
   - `6210/6211/6220/6221`（**K100_AI / KONGMING 现役代**）
   - `6310/631A/6320/632A/6360/636A/6370/637A`（**K200 / DCU-3G 代，含 `A` 结尾变体**）
   - `6410/6420/6430/6440/6450/6460`（**BW3000 最新一代**）。
3. **海光对 KFD IOCTL 的核心私有增量**（`nm hycu.ko` 实证）：
   - 原生支持 CRIU GPU 检查点：`kfd_ioctl_criu@0xa6b00`（配合 `/opt/hyhal/bin/{criu,hyckptd}`）；
   - **国密安全栈**：`kfd_ioctl_get_sm2_pub_key@0xa5820`、`kfd_ioctl_get_sm4_key@0xa5920`、`kfd_ioctl_mp_install_sm4_key@0xa3a90`；
   - **互联与内存扩展**：`kfd_ioctl_create_hyuds_conn@0xa2740`（UDS 互联）、`mkfd_ioctl_create_hyuds_conn@0xd32a0`（mkfd 侧同名入口）、`kfd_ioctl_gpuvm_pte_prot_set@0xa2820`、`kfd_ioctl_flush_hdp@0xa2700`、`kfd_ioctl_coredump@0xa4310`，并在 `/dev/` 下同时暴露 `/dev/kfd`（234,0）与 `/dev/mkfd`（511,0）（多实例/隔离 KFD 节点）。**注意与 `hsw.ko` 的 `hsd_ioctl_create_hswuds_conn@0xd600`（HSW 交换芯片 UDS，`hswuds`）是两个模块的两套不同符号，勿混**（`work/L1-kmd/hygon-kmd-verify.txt`）。

### 2.3 沐曦 MetaX (`metax.ko` @ node14 `3.100.0`, 3.4MB aarch64)
1. **多代硬件路线图实证（85 个 `9999:*` PCI DID alias，去重后亦 85；符号频次见 `work/L0-hw/node14-mxsmi-verify.txt`）**：
   - `modinfo metax.ko` 覆盖 `9999:0011`, `0A01..0A19`, `4000..40B8` (C500/N260 代), `4100..41FF` (中间/衍生代), **`4200..42AB` (新一代)**；
   - 芯片系列符号计数直接曝光 **C600 / C600U** 新代已进主线驱动：`mxc600_*` (292) > `mxc500_*` (251) > `mxc600u_*` (240) > `c600u_*` (62) > `c600_*` (61) > `c500_*` (58) > `n100_*` (45)；
   - 宿主机驱动通过 **DNOC 寄存器邮箱** 与片上 RISC-V `SMP0/SMP1` 及 `CCX` 通信（`c500_smp{0,1}_{req,res}_dnoc_reg`, `c600u_ccx_{req,res}_dnoc_reg`）。
2. **`/dev/mxcd` 协议架构（类 AMD KFD 重构版）**：
   - 双设备协同：`mxcd_ioctl_init_vm_with_drm_fd@0xed5f0` 将 `/dev/mxcd` 计算上下文绑定至 DRM render node（`renderD130`）；
   - 命令提交与事件：硬件 RingBuffer（`mxcd_ioctl_bind_ringbuf`, `get_hw_rb_status_offset`）+ BPF tracepoint（`metax_mxcd_int`, `mxcd_evt_wait_{enter,exit}`, `mxcd_evt_wakeup`）；
   - **内核级 SHMEM & MetaLink & RDMA**：`mxcd_ioctl_{export,import}_shmem`（支撑 `libmxshmem_host.so`）、`mxcd_ioctl_metalink_train_ops@0xf5178`（MetaLink 物理层训练）、`mxcd_query_peer_mem_interface` + `metax_rdma_dv_get_dbs_doorbell_va`（直通 RDMA Doorbell VA！）；
   - **国密硬件加速**：`mxcd_ioctl_get_sm2_pub_key@0xebe58` + **`mxcd_ioctl_memcpy_sm4_decrypt@0xec210`**（显存拷贝路径内联 SM4 解密）。

### 2.4 天数智芯 Iluvatar (`iluvatar.ko` 5.0.0 + `corex-driver-linux64-5.0.0_x86_64.run`)
1. **纯自研 `misc` + 混合闭源核架构（完全独立于 DRM/ROCm 内核树！）**：
   - `iluvatar.ko` 位于 `drivers/misc/iluvatar.ko`，`depends: kvm,mdev,vfio`（**零 `drm`/`ttm` 依赖**），设备节点为 `/dev/iluvatar0..N`；
   - 驱动包结构**精准复刻 NVIDIA 模式**：开源 Linux 适配壳（`itr_drv.c`, `itr_ioctl.c`, `itr_pcie.c`, `itr_dma.c`, `os_interface.c`, `vgpu_kvm.c`, `itr_fs/`）+ **闭源核 `itr_kernel.o_binary` 11,615,384 B（≈11.1MiB，含 `itr_ioctl_*`/`__dcpu_fw_error_handler` 等 FUNC 符号）** + `weak_symbols` / `mask_weak_symbols` 链接机制（`work/L1-kmd/corex-driver-verify.txt`）；
   - **驱动包内含 6 枚片上微码**（`firmware/`，md5 已落盘）：`iluvatar_cp.bin` (33,632 B Command Processor)、`sd_dcpu.bin` (77,908 B)/`sd_vdec.bin` (1.23MB)/`sd_venc.bin` (999KB)（BI/SD 系列）、`zk100_dcpu.bin` (44,876 B)/`zk100_vdec.bin` (1.23MB)（智铠 100）；
   - **IOCTL 号空间上限 255 的两套枚举**：`AIP_IOCTL`（0~232，含 `AIP_DEBUG_IMAGE_*` 204~213 直接操作 JPU 寄存器与 Huffman 表、`AIP_DEBUG_PORT_*` 230~232 P2P 调试）+ `ITR_CTL_IOCTL`（`ITRCTL_VMM_EXPORT/IMPORT_HANDLE=19/20`、`ITRCTL_MEMLINK_{FILL,GET}_PFN_LIST=21/22`、`ITRCTL_XID_OCCUR=200`），头文件原注 `/*NOTICE! do not change ioctl number,just append*/`。
2. **完整 IOCTL 空间（`common/include/aip_ioctl_nr.h`, magic `0x82`）**：
   - `0..14`：基础 UMD 队列与同步（`AIP_CONTEXT/QUEUE/MEM_CREATE`, `AIP_QUEUE_SUBMIT=9`, `AIP_WAIT/SIGNAL_FENCE=12/13`）；
   - `15..23`：**现代 VMM 虚拟内存分离管理**（`AIP_VMM_CREATE_PA=15`, `AIP_VMM_MAP=17`, `AIP_VMM_EXPORT/IMPORT_HANDLE=19/20`，对应 CUDA `cuMemCreate`/`cuMemMap`）；
   - `30..36`：编解码器通道（`AIP_VIDEO/IMAGE_DECODER_*`）；
   - `50..56`：P2P & DMA-BUF（`AIP_MEM_EXPORT/IMPORT`, `AIP_EXPORT/IMPORT_DMABUF`）+ 独立 `itr_peer_mem.h`（`__bi_peer_mem_*` GPUDirect RDMA）；
   - `80..81`：VA Space 管理（支持 Linux IOMMU SVA `iommu_sva_bind_device` 与 IOPF `IOMMU_DEV_FEAT_IOPF`！）；
   - `101..150`：管理工具与虚拟化（`AIP_LICENSE_TOOL_SET=104`, `AIP_IXDEBUGGER=108`, `AIP_IXSMI_VGPU=150`）；
   - `201..203`：中断 `eventfd` 注册（`AIP_REGISTER_INTR_EVENTFD=202`）。
3. **芯片家族化石**：`modinfo` 保留流片前 Xilinx FPGA 原型 ID (`10EE:8028`, `10EE:9028`) + 15 个 `1E3E:*` 真卡 ID（`0000..000F`, `0103`, `0210..0238`）。

### 2.5 景嘉微 JM9100 (`mwv207-1.6.7-0kylin1` 混淆源码逆向还原)
1. **双层混淆机制彻底拆穿**（`/usr/src/mwv207-1.6.7-0kylin1/` 225 个文件）：
   - **第一层（前缀改名）**：底层内核对象保留了 **Vivante / VeriSilicon Galcore** 架构符号，仅把前缀 `gck`/`gct` 机械替换为 `jmk`/`jmt`（实证：`jmgpu_garbage.c:1157`/`:1164` `jmk_GALDEVICE`, `jmkKERNEL_AttachProcessEx`, `jmtUINT32`, `jmtINT`，以及 `Makefile` 中 `USE_VDK=1` [Vivante Development Kit]）；
   - **第二层（英文词典随机标识符混淆）**：所有文件名（`jmgpu_accessible.c`, `jmgpu_garbage.c`, `jmgpu_calendar.c`）、函数名（`j9_handle_j_penthouses`, `j9_greenheaded`, `j9mirror_toiletries`, `j9_debamboozle`）、宏名（`J9MIRROR_IMMATERIAL`, `J9_VENTRODORSALLY`）均被脚本随机替换为生僻英文词典词。锚点：`jmgpu_garbage.c:1157`（`jmk_GALDEVICE`）/`:1164`（`jmkKERNEL_AttachProcessEx`）。
2. **去混淆关键锚点（DRM 边界无法混淆）**：
   - `jmgpu_garbage.c:1126-1152` 完整暴露 13 个私有 DRM IOCTL：`JM_GEM_{CREATE,LOCK,UNLOCK,CACHE,QUERY,TIMESTAMP,SET_TILING,GET_TILING,ATTACH_AUX,REF_NODE,XFER_RECT}` + `JM_J2D_{SEND_CMD,WAIT_IDLE}`；
   - `jmgpu_insert.c:192-215` 暴露完整芯片谱系：`0731:9100/910a` (JM9100)、`0731:9200..9250/930a/930b` (JM9200/9300 系) + `jmgpu_9200_fpga_info` (Xilinx `10EE:8018`) + `jmgpu_9200_haps_info` (Synopsys HAPS `10EE:8019`)。

### 2.6 凌久微 / 709 所 (`ljmcore.ko.xz`, 365KB)
- `modinfo` 实证：**双驱动融合单模块**（`description: Verisilicon VPU Driver` + `Ljmicro Graphics Driver`，PCI VID `0x0709`，DID `0201/0202/0203/0301`）；
- 符号表实锤采用芯原 VeriSilicon VCMD 命令缓冲架构（`asicVcmdRegisterDesc`, `allocate_cmdbuf`, `_AllocateDescRingBuf`, `_CheckFlushMcfeMMU`, `CheckDecIrq`）叠加标准 Linux DRM KMS 框架。

---

## 3. L1 内核层跨厂商洞察总结

1. **大算力 GPU 内核驱动三派鼎立**：
   - **自研字符设备 + 闭源核 `.o_binary` 派**：NVIDIA（+GSP-RM + 独立 UVM）与 天数智芯（零 DRM，纯 `misc` + VMM + KVM/VFIO MDEV，架构思路高度对标 NVIDIA）；
   - **AMD DRM + TTM + KFD 演进派**：海光 DCU（最完整 `rock-dkms` 分支，保留完整 DWARF、CRIU、`/dev/mkfd` 与 `hsw.ko` 交换机驱动）与 沐曦 MetaX（`/dev/mxcd` + DRM render node 绑定 + DNOC 邮箱直通 RISC-V SMP/CCX + 内核级 SHMEM/MetaLink）；
   - **VeriSilicon / Vivante IP + DRM 派**：景嘉微 JM9（双层混淆 Galcore 封装）与 凌久微 LJM（融合 VeriSilicon VPU/VCMD）。
2. **国产机密计算已从硬件走向内核 IOCTL**：海光与沐曦均在各自计算驱动 IOCTL 层原生落盘 **SM2 公钥 + SM4 密钥/解密拷贝**，与 NVIDIA 的 SPDM + CC GSP-RM 形成中美双轨对照。

---

## 4. 增补（2026-12-04 午后续挖）

### 4.1 海光 `hycu.ko` DWARF 直出：KFD 数据面 / MKFD 管理面 IOCTL 参数结构体

- **方法**：`hycu.ko`（md5 `01ae16910cb51ccfa25bf5c98e8549ec`，与 node18 `/opt/hyhal/dkms/` 一致）拷至本地 `samples/hygon/`，用 `llvm-dwarfdump --name=<struct> -c`（LLVM 10，按名索引 2.8s/次；本机 gdb 读该 DWARF 直接 core dump）。60 个 `kfd_ioctl_*` 处理器符号 → 49 个同名 `_args` 结构体命中（11 个在 DWARF 中查无 DIE：调试族 `dbg_register/dbg_address_watch/dbg_wave_control/dbg_unregister/dbg_set_debug_trap_deprecated/set_debug_trap` 6 个 + `cross_memory_copy_deprecated/get_sm2_pub_key/gpuvm_pte_prot_set/rlc_spm/set_process_run_mode` 5 个——原因未验证，疑与调试功能编译开关/未引用类型剔除有关，见 `work/L1-kmd/hycu-kfd-ioctl-args-dwarf.txt` + `.tsv`）。
- **头文件血统**：`DW_AT_decl_file = /tmp/tmp.jMgvylhWkA/rock-6.4.0-V1.7.0.20260810/build/gpgpu.x-0/include/uapi/linux/kfd_ioctl.h`（`work/L1-kmd/hycu-kfd-declfile.txt`：get_sm4_key/create_hyuds_conn/criu/svm 四结构体同一路径）——海光 KFD uapi = AMD `include/uapi/linux/kfd_ioctl.h` 改造版；上游件行号在前（`svm_args` L952、`criu_args` L727），**海光私有块集中在 L1664–L1870**：

| 结构体（`kfd_ioctl_` 前缀省略） | 大小 | decl_line | 字段布局（偏移） | 语义 |
|---|---|---|---|---|
| `set_sm4_key_args` | 0x10 | 1664 | `key_addr@0`(u64) `key_len@8`(u32) `gpu_id@0xc` | 按 GPU 下发 SM4 密钥缓冲 |
| `get_sm4_key_args` | 0x10 | 1679 | 同上 | 读回 SM4 密钥 |
| `set_sm2_pub_key_args` | 0x10 | 1695 | 同上 | SM2 公钥下发（处理函数 `kfd_ioctl_set_sm2_pub_key`@0xa5a20；配套 `kfd_ioctl_get_sm2_pub_key`@0xa5820 的 `_args` 查无 DIE，get/set 是否同布局 UNVERIFIED） |
| `mp_install_sm4_key_args` | 0x20 | 1722 | `enc_key_cipher@0` `enc_key_handle@8` `dec_key_cipher@0x10` `dec_key_handle@0x18` | 成对加/解密密钥密文+句柄安装（`mp` 语义 UNVERIFIED） |
| `coredump_args` | 0x20 | 1766 | `type@0` `value@4` `gpu_id@8` `wave_count@0xc` `buffer@0x10` `buffer_size@0x18` | GPU wave 级 coredump |
| `ttrace_start_args` / `ttrace_stop_args` | 0x108 / 0x88 | 1800 / 1806 | `gpu_id@0` `start@8` … | 硬件 trace（ttrace）启停 |
| `create_hyuds_conn_args` | 0x04 | 1826 | `fd@0` | UDS 互联连接（传入 fd） |
| `set_process_vgpu_vrambind_args` | 0x08 | 1853 | `gpu_id@0` `vgpu_id_mask@4` | 进程绑定 vGPU VRAM |
| `flush_hdp_args` | 0x08 | 1859 | `gpu_id@0` `response_mode@4` | 刷 HDP（同 AMD `amdgpu_flush_hdp`） |
| `get_available_internal_memory_args` | 0x18 | 1865 | `available@0` `total@8` `gpu_id@0x10` `pad@0x14` | 内部（片上）存储余量查询 |

- **`/dev/mkfd` = 管理面设备**（24 个 `mkfd_ioctl_*` 处理器；9 个同名 `_args` 有 DIE，struct decl_line 36–328、成员行至 343，decl_file 全部指向 `mkfd_ioctl.h`，证据 `work/L1-kmd/hycu-mkfd-ioctl-args-dwarf.txt`）：
  - **vGPU 分区**：`create_vgpu_args`(0x30) = `gpu_id@0 vgpu_id@4 group_id@8 indentifier@0x10[sic] vram_limit@0x18 num_cu_mask@0x20 cu_mask_ptr@0x28`；`update_vgpu_args`(0x28)、`query_vgpu_info_args`(0x60)、`query_vgpu_se_info_args`(0x38: …`se_mask@0x18`)；配套 `create_group_args`(0x18: `indentifier, vram_limit, group_id`)/`update_group`/`query_group_info{,_by_id}` → **海光 vGPU = CU 掩码 + VRAM 限额 + 分组** 三元模型（L0 实测 K100_AI 无 SR-IOV，故为软件分区式 vGPU）。
  - **寄存器操作**：`regs_op_args`(0x30) = `gpu_id@0 read@4 pm_pg_lock@5 use_bank@6 use_ring@7 se_bank@8 sh_bank@0xc instance_bank@0x10 me@0x14 pipe@0x18 queue@0x1c vmid@0x20 reg@0x24 value@0x28 bdf@0x2c`——经 **SE/SH/instance bank** 或 **ME/pipe/queue ring** 两种寻址读写寄存器，词汇表即 AMD GCN（SE/SH/CU、ME/pipe/queue、VMID）。
  - **固件安全命令通道**：`security_cmd_args`(0x38) = `gpu_id@0 cmd_id@4 version@8 request_data@0x10 request_size@0x18 response_data@0x20 response_size@0x28 fw_err@0x30`（通用 request/response 透传固件，PSP/Tee 类）。
  - 其余：`get_atc_vmid_pasid_mapping_info`（ATC/VMID/PASID 映射查询，SVM/IOMMU 调试）、`get_cu_busy`/`get_cu_status`/`get_wage_info`[sic]（wave 信息）、`set_user_sched`/`get_user_sched`（用户态调度）、`kill_process_on`、`reset_action_args`(0x14: `gpu_id, cmd, (匿名联合@8), result@0xc, bdf@0x10`)、`register_hyuds_space`。

**结论**：海光 DCU 内核接口 = **KFD 数据面（队列/内存/事件/SVM/CRIU + 国密）+ MKFD 管理面（vGPU/分组/寄存器/安全命令/调度策略）** 双节点架构；两套 IOCTL 的 ABI 可直接由 DWARF 机器读取，是 UCCL/KCCL/麒麟虚拟化做海光适配的一手结构体来源。

### 4.2 天数 `itr_kernel.o_binary`：调度胶水与处理函数族（符号级，未反编译）

- **开源壳分派**（`kernel/itr/itr_ioctl.c:57-78`，证据 `work/L1-kmd/itr-kernel-dispatch.txt`）：`itr_ioctl()` 校验 `nr < ARRAY_SIZE(itr_ioctl_tbl) && itr_ioctl_tbl[nr].cmd == cmd`（**整字精确匹配**，失配打印 `"ITR ioctl cmd: %#x, nr: %#x is not supported. maybe umd and kmd are not compatiable."`[sic] 返回 `-ENOTSUPP`）→ `itr_lib_ioctl(&ctrl_params)`（闭源核内再按 nr 分派）。表由 `ITR_IOCTL_DESC(_ioctrl, _func)` 从 `common/include/itr_ioctl_tab.h` 生成（宏粘贴 `_ioctrl##_IOCTL`），表项只含 `.name`/`.cmd`。
- **闭源核统计**：ET_REL x86-64 **自带 DWARF**（`.debug_info` 0x24d106），1744 FUNC / 240 OBJECT；**58 个 `itr_ioctl_*` + 2 个 `itr_sub_ioctl_tool_*` + 10 个 `itrlink_ioctl_*`**（IXLink 互联：`get_device_info`/`get_link_states`/`get_device_link_states`/`get_discovered_conns`/`get_{,add_,remove_,set_node_id,}conn`/`discover_link_direct_conns`/`link_cmd_set`）；58+2 个处理函数合计 75,360 B，最大 `itr_ioctl_tool_real_dev_query` 11,982 B（次为 `itr_ioctl_mem_create` 3,362 / `itr_ioctl_mem_import` 3,151；`itr_ioctl_ixdebugger` 3,042 列第四）。
- **引擎与 ops 表族**（OBJECT 符号）：`__{mr,qs,cq}_dcpu_pkt_ops`（5832/2016/5832 B，DCPU = 跑 `sd_dcpu.bin` 微控的包操作）、`__{bi,mr}_cp_pkt_ops`（432，CP = 跑 `iluvatar_cp.bin` 的命令处理器）、`{cp,qs_cp,codec,cq_codec}_ring_ops`（各 104 B）+ `{mr,qs,cq}_codec_ops`（各 56 B）、`{mr,qs,cq}_vm_ops` 与 `*_kern_vm_ops`（72，用户/内核 VM 两套）、**`itr_mr_l3pt_ops` / `itr_qs_lxpt_ops` / `itr_qs_l0pt_ops`**（72，多级页表 L0/LX/L3 的 ops）、`{bi,qs}_pcie_p2p_ops`/`{qs,cq}_link_p2p_ops`/`{qs,cq}_switch_p2p_ops`（48，P2P 三路径：PCIe/IXLink/板载 switch）、`jpu_dispatcher_frame`（9787 B，FUNC，非 ops 表）。三个引擎域 `mr`/`qs`/`cq` 的全称 UNVERIFIED。
- 对照 NVIDIA：天数把"RM+UVM+mdev"压进单一 `misc` 设备，用 IXLink 专有 IOCTL 族（`itrlink_*`）承担 NVLink/`nvswitch` 角色。
