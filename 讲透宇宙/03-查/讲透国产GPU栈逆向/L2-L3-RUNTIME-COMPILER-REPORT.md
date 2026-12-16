# L2-L3 用户态驱动 / HAL / 运行时 / 编译器层全厂商逆向报告

> 阶段：Phase 3 (L2-L3) · 采集时间：2026-12-04 · 工具链：`nm -D` / `readelf` / `strings` / `objdump` / 厂商 SMI 与 `*info` 工具 / `craft-anything-cli native_function_study`（aarch64 伪 C）/ `rea v7.0.0 inspect-gpu-code-objects`
> 覆盖范围：NVIDIA 590.48.01+CUDA 12.4~13.1、海光 DTK 26.04.1、沐曦 MACA 3.9.1、天数 CoreX 5.0.0、昆仑芯 XPU 4.31.0、景嘉微/凌久微/摩尔线程/芯动/JARI/ARISE/XDX/GenBu/IMG（本机麒麟 OS 自带用户态栈）；**第十轮增补**：摩尔线程 MUSA SDK 5.2.0（官方 devel 镜像）/ 昇腾 CANN 9.2.2 用户态 / 寒武纪开源面（见 §5）
> 前置成果：第七轮已钉版 fatbin 容器（天数 `.nv_fatbin` 自研 magic `0x20160329`、沐曦 `.mc_fatbin` ClangOffloadBundle v7【第七轮初判 bitcode-JIT，§4.2 勘误为 AOT+bc 双轨】、海光 `.hip_fatbin` v6 五架构 AOT）、hyptxas、corex `nvcc` stub/`libdynamiccompile`、TileIR/devcode；本报告只补**未做过的边界层**。

---

## 1. L2 用户态驱动（UMD）与内核态交接协议对照

| 厂商 | UMD 入口库 | 导出规模 | 与内核的交接方式 | 关键实证锚 |
|---|---|---|---|---|
| **NVIDIA** | `libcuda.so.590.48.01`（98MB） | **695 个 `cu*` T 符号**：`cuGraph`×97 / `cuStream`×75 / `cuMem`×75 / `cuMemcpy`×74 / `cuDevice`×37 / `cuCtx`×37 / `cuTex`×36 / `cuLibrary`×10 / `cuMulticast`×8 / `cuGreen`×7 / `cuCheckpoint`×6 | `ioctl(/dev/nvidiactl, NV_ESC_*)` + `NV_ESC_IOCTL_XFER_CMD` 多路复用 RM Control/Alloc + `mmap` BAR | 本地 `bin/libcuda.so.1`（`nm -D`）；第一~四轮已破译 `cuModuleLoadFatBinary` 三层链与 PTX JIT 命令行协议 |
| **海光 DTK** | `libcuda.so.560.35.03`（CUDA 兼容 shim）→ `libgalaxyhip.so.5`（`libamdhip64.so.5` 的真身，HIP 6.3.26255）→ `libhsa-runtime64.so.1.11.0` → `libhsakmt`（`/dev/kfd`/`/dev/mkfd`） | shim **523 个 `cu*`**；`libgalaxyhip` **770 T（hip×674 + du×23 私有 AQL 族）** | `ioctl(/dev/kfd)` KFD 协议（AMD 血统）+ 海光私有 `du*`/`hyuds`/XHCL 扩展 | `readelf -d libcuda.so.560.35.03` → `NEEDED libgalaxyhip.so.5`（**不经过 libcudart，直接 HIP 化**）；第七轮 hyhal 三层栈实证 |
| **沐曦 MACA** | `libmcruntime.so`（79MB）+ `libmxsml.so.2.3.4`（MX-ML，对应 NVML） | `libmcruntime` **890 T**（`mc*` 前缀 1:1 映射 `cu*`：`mcMemcpy*/mcMemset*/mcMalloc/mcOccupancy*/mcGetProcAddress`）；`libmccompiler` **86 T**（`mccLink*/mccModule*` JIT 链接器） | `ioctl(/dev/mxcd, MXCD_*)` + DRM render node（`mxcd_ioctl_init_vm_with_drm_fd`） | `macainfo` 走 **HSA 属性模型**（Agent/Profile/`Accelerator Processors`/`PEUs per AP`/`Wavefront Size`）= ROCm `rocminfo` 血统；`mxsmi --show-sysinfo`：`driver gpu id 64198 / render id renderD130 / card3` |
| **天数 CoreX** | `libcuda.so.1`（aarch64 15MB / x86 15.4MB，**469 个 `cu*` T**）+ `libixml.so`（IX-ML，对应 NVML，`ixmlDevice*` 命名） | 468/469 与 NV 590 同名，**仅 `cuMemcpyHtoHAsync_v2` 一枚私有**；NV 590 多出 227 个新 API（Graph/Multicast/Green Context 等） | `ioctl(/dev/iluvatarN, AIP_*)` magic `0x82` | **craft-anything-cli 伪 C（aarch64）`cuInit` 实证**：`pthread_once` → `ToolsCallbackEnabled(…,6,0xaf)` → **`cixdrvInit(flags)`**（CUPTI 风格 tools callback 包裹）→ `globalState::Ctx()`；与 NVIDIA `cuInit` 结构同构 |
| **昆仑芯 XPU** | `libxpurt.so.4.31.0`（171,232 B，**57 T**；paddle 镜像另有 195,288 B 构建） | `xpu_{malloc,free,memcpy,memcpy_peer,launch_async,launch_config,stream_*,event_*,set_device,mmap}` + **`xpu_create_sd_func`（SINGLE）与 `xpu_create_cl_func`（CLUSTER）双核函数模型** + `xpu_get_ccix_peer_id`（**CCIX 互联**） | `/dev/xpu%d`（计算）+ `/dev/xpuctrl`（控制面）+ `/dev/mem`（寄存器兜底）；**ioctl cmd 非标编码**：type 字节 `0xce`（常规通道）/`0xcf`（ctrl 通道），nr 0x01..0x92（SDK 构建；paddle 构建另见 nr 至 142），size14 字段=`0xEED` 基值 + `0x10`/`0x100` 标志位（非结构体大小）；**43 个调用点全表见 §4.3** | `runtime.h`（`nclusters × ncores` 启动配置）/`runtime_ex.h`（`xpu_br/bw/rr/rw` 裸寄存器读写 + `xpu_cg_set_hs_mem_limit` **cgroup 级 HBM/主存配额**）；`version.h`：`XPURT 4.31.0, commit 9961634a, BranchPipeline, 2023-10-29` |
| **景嘉微 JM9100** | `mwv207/libJmgpuOpenCL30.so`（OpenCL 3.0 ICD）+ `libgbm_jm.so`（3 T）+ `libSPIRV_jm.so`（**自研 `jmgpu_spirv_to_jmir.c` → JMIR 中间表示**）+ `libdrm_jmgpu.so` + `jmgpu_dri.so`（Mesa） | `$VERSION$1.6.10:483317$` | DRM `JM_GEM_*` IOCTL（见 L1） | `/etc/OpenCL/vendors/jmgpu.icd`、`/usr/share/glvnd/egl_vendor.d/10_mwv207.json` |
| **凌久微 LJM** | `libLjmicroOpenCL30.so`（OpenCL 3.0）+ `libdrm_ljm.so` + `libKFE.so`/`libGLSFE.so`/`libMCG.so`/`libJMC.so`/`libSPIRV_ljm.so`/`libapidec.so`（`/usr/lib/aarch64-linux-gnu/ljm/`）+ `ljm_dri.so` | — | DRM | `/etc/OpenCL/vendors/709.icd`；`ljm_dri.so` 含 `Ljmicro Corporation` |

### 1.1 本机麒麟 OS 自带的国产 GPU 用户态全景（10 套 OpenCL ICD + 20+ DRI）
`/etc/OpenCL/vendors/`：`709.icd`(凌久微) · `arise.icd` · `genbu.icd`(`libGenBuOpenCL.so.1`) · `IMG.icd`/`RXV-IMG.icd`(`libPVROCL.so`，**Imagination PowerVR 双品牌 ICD**) · `INNO.icd`(`libINNOOCL.so`，**芯动科技 Innosilicon**，`innogpu_dri.so` 构建路径 `/home/jenkins_135/workspace/G0M_DDK_V116RTM_RELEASE_OPENSOURCE_BUILD_PIPELINE/umd/binary_innogpu_xorg_release/` = Mesa Gallium 三维驱动) · `jari.icd`(`libjari*GLSLCompiler/bec/keinterface_v2`，Mesa，`com.powervr.OGLES3ParticleSystem` 字符串) · `jmgpu.icd`(景嘉微) · **`MT.icd`(`libOpenCL_MUSA.so`，摩尔线程)** · `xdxgpu_cl.icd`(`libCL_xdxgpu.so`)。
`/usr/lib/aarch64-linux-gnu/dri/` 另含 `musa_dri.so`/`swrast_musa_dri.so`（Mesa + `musa_glapi_*`）、`xdxgpu_drv_video`、`loongson-drm`、`icube`、`genbu`、`innogpu`、`arise`、`jari`、`rxview`（76MB Mesa NIR 编译器）——**麒麟 OS 一套用户态图形栈适配 ≥10 家国产 GPU**（厂商中文名归属除芯动/凌久/景嘉/摩尔/IMG 外标注 UNVERIFIED）。

---

## 2. L3 运行时属性模型与编译器/ISA 分发

### 2.1 沐曦 MACA 3.9.1（node13 `/opt/maca`）
- **HSA 血统硬件画像**（`macainfo` Agent 3 `XCORE1000`）：`Chip ID 0x4001`、**104 个 Accelerator Processor × 4 PEU、Wavefront 64、L1 32KB / L2 8192KB、1600MHz、Work-group ≤1024、Max waves/AP 32、8 个 DPC、Fast FP16**；`Profile BASE_PROFILE`、`Feature KERNEL_DISPATCH`、`Queue 1000~20000 ×12`。
- **编译器**：`mxgpu_llvm/bin/mxcc version 1.0.0 (568b911cc9)` = **Clang 19 fork + MLIR（mlir-opt/mlir-translate）+ flang-new + ld.lld**，`dlink-fix` 设备链接修补器；无 PTX 层（第七轮钉版）。
- **运行时/JIT**：`libmccompiler` 86 导出（`mccInit/mccAddDevice/mccLinkCreate/AddData/Complete/mccModuleGetFunction/GetRelocationEntry*` + `mccLockRecompileProbe`）——运行时链接/重编译兜底（**勘误**：`.mc_fatbin` 实为三架构 AOT ELF 为主 + bitcode 兜底的双轨，见 §4.2；第七/八轮"bitcode-JIT"结论更正）。
- **平台服务**：`metax-fabricmanager`（`FabricManager::init/training`，MetaLink 版 NV Fabric Manager）、`mxgdrcopy`（GDRCopy 克隆）、`mxvs`、`mcclras`、`mx-diagease`、`mxmaca-sdk-install.sh`；驱动包 `/opt/mxdriver` 三件套（`mx-smi`+`libmxsml`+`kernel_module/` 25 个内核版本预编译 `.ko`）。
- **双代 SDK 并存**：`/opt/maca-2.31.0` 与 `/opt/maca-3.9.1`（`Version.txt 3.9.1.6`）。

### 2.2 海光 DTK 26.04.1（node18）
- **工具链**：`clang-17`（内网 `<内网地址>/dcutoolkit/driverruntime/llvm-project.git@ff5bf917`，与第八轮 librccl 内嵌串同源）+ `hycc`/`hyptxas`/`hyfatbinary`/`dccobjdump`（"dcc fat binary tool release 1.0.0"）/`dccturing`（SASS 级反汇编→重编译，NVIDIA 无此能力）/`hipgdb-11/13/15` 三代调试器并存。
- **运行时分层**：`libcuda.so.560.35.03`(shim, 523 cu*) → `libgalaxyhip.so.5.2.26255.2090-a7edde3d`(hipamd fork) → `libhsa-runtime64.so.1.11.0` → `libhsakmt.a` → KFD；**CUDA 兼容层年度零漂移**（第七轮钉版 560.35.03/12.6.77 不变）。
- **私有库族**：`libhydmi.so`/`libhydmi_mig.so`（DCU 管理接口 + **MIG 分区**）、`libhydrm.so`、`libhyhal_commit.so`、`libamd_smi.so`、`libhyptxas-{codegen,driver,parser}.a`（hyptxas 静态库三件套）、`libhsa_tool.so`。
- **工具层**：`/opt/hyhal/bin/{hyckptd,hycoredump,hycapture,hiplogdump,hlinkmanager,hybandwidth,drvdiag,hfm/hfmtool,hdms,mmio_rw,dcufwloader_{x86,arm,sw},run_pushAsic_and_HslLink.sh,update_ids}`。

### 2.3 天数 CoreX 5.0.0（node16 `corex-toolkit` 镜像）
- **工具链**：`clang-22`（`libclang.so.22.1git`）+ `nvcc`（LLVM 驱动）+ `fatbinary` + **`ixobjdump`/`ixsan`/`ixkn-cli`/`ixsys`/`ixgdb`**（对标 `cuobjdump/compute-sanitizer/nsight/nvprof/cuda-gdb` 的自研工具族）；JIT=`libdynamiccompile.so.22.1git`（第七轮钉版 NVVM→ivcore 翻译层）。
- **数学库全 CUDA 命名克隆**：`libcublas.so.10.2.3.254`、`libcublasLt`、`libcufft/cufftw.so.10.1.2.89`、`libcurand.so.10`、`libcusolver.so.10.3.0.89`、`libcusparse.so.10`、`libcupti.so.10.2.89`、`libcudart.so.10.2.89`、`libnvrtc.so.10.2.89`、`libcufile.so.1`、`libixjpeg.so`、`libixgdb.so`。
- **驱动包**：`corex-driver-linux64-5.0.0_x86_64.run`（8,943,206 B；Makeself 2.3.0-iluvatar，整文件 md5 `854af4c16358b1283a1d1171d5423aaf`，头部声明归档 md5 `d2d70ecca8dce85d63913e24a7129be1`）→ `kernel/itr/`（开源壳 + `itr_kernel.o_binary` 11.6MB + `weak_symbols`/`mask_weak_symbols` 弱符号掩码机制）+ `firmware/`（6 枚微码，md5 见 `work/L1-kmd/corex-driver-verify.txt`）+ `corex/{bin/ixsmi, lib64/libcuda.so.1 15.4MB, libixml.so 519KB}`；`corex-driver-installer` 1.2MB + `corex-driver-uninstaller` 1.1MB。

### 2.4 昆仑芯 XPU 4.31.0（node13）与 BKCL/XDNN（paddle 镜像）
- **编译器**：`Baidu XPU C/C++ Compiler Version 2.0, based on clang version 10.0.1 (ssh://git@icode.baidu.com:8235/baidu/xpu/llvm 84764926232f2f0c8857e07c5077f0822ef7ba38)`（libbkcl 内嵌串）。
- **运行时模型**：**SINGLE（SD）/CLUSTER（CL）双执行模型** + `nclusters × ncores` 显式启动配置 + **cgroup 级 HBM/主存配额 API** + **裸寄存器 `xpu_br/bw/rr/rw` 公开导出**（ISA 开发者接口 `runtime_ex.h`）+ 调度模式 `SINGLE/BATCH/PROFILING`；错误码 `XPU_ERRNO_BASE=700`（100+ 枚举）。
- **BKCL**：`libbkcl.so`（1.3MB，41 T + 333 W）：`bkcl_init_rank/get_unique_id/all_reduce/broadcast/reduce/group_start/group_end/destroy_context`，**C++ 命名空间 `baidu::xpu::bkcl`（`kl1::RingSyncMessage`）→ 自研环形通信库，非 NCCL 源码 fork**。
- **XDNN/libxpuapi**：`libxpuapi.so`（45MB，323 T，`baidu::xpu::api::*`，含 `gemm_int8`/`roi_align`/`reduce_ew`/`sum_batch`）= 昆仑芯算子库层。

### 2.5 `rea v7.0.0` / `craft-anything-cli` 在本轮的能力边界实测
| 工具 | 能解析 | 不能解析 |
|---|---|---|
| `rea inspect-gpu-code-objects` | CUDA fatbin（7 对象全中，含 zstd PTX `0x8011`）、`.hip_fatbin` ClangOffloadBundle v6（gfx906/926/928/936/938） | **沐曦 `.mc_fatbin`（v7 bitcode）→ `objects: []`**；**天数 `.nv_fatbin`（自研 magic）→ `inspection: unsupported`**；`.nv_fatbin` 104 cubin 的 libnccl 2.27.3（411MB）在默认预算下返回 summary 视图需 `--detail complete` |
| `craft-anything-cli --deep` | ELF 布局/函数表/伪 C/调用图（aarch64 CoreX libcuda 15MB，57036 符号）；`triage` 自动推荐工具链 | 无 GPU 容器概念（当普通 ELF 处理） |

---

## 3. L2-L3 层跨厂商洞察总结

1. **CUDA Driver API 克隆的光谱**：天数（469/695 同名、直接 `cu*`）> 海光（523 `cu*` shim，但底层整体 HIP 化、版本冻结 560.35.03）> 沐曦（`cu*`→`mc*` 1:1 改名，HSA 属性模型）> 昆仑芯（完全自研 `xpu*` 57 导出、SINGLE/CLUSTER 双模型、CCIX 互联）。
2. **HSA/ROCm 血统在国产两侧独立复现**：海光 `libgalaxyhip`（hipamd fork）与沐曦 `macainfo`（HSA Agent/Profile/Wavefront 属性）均以 HSA 为运行时抽象层，但海光走 KFD/`/dev/mkfd` + AQL `du*` 族，沐曦走 `/dev/mxcd` + DNOC 邮箱 + RISC-V SMP/CCX 固件。
3. **"工具链全家桶"对标 NVIDIA 的完整度排序**：天数（`ixobjdump/ixsan/ixgdb/ixkn-cli/ixsys` + cuBLAS/cuDNN 命名克隆）> 海光（`dccobjdump/dccturing/hipgdb×3/hyckptd/hycoredump`）> 沐曦（`mcanalyzer/mcpti/mcToolsExt/mx-report/mx-diagease`）> 昆仑芯（`kl_fota/mcu_*/xdinfo/hbm_debug_tool`）。
4. **跨厂商能力反超点**：海光 `dccturing`（SASS 反汇编→重编译往返）、海光 `hyckptd`+CRIU（进程级 GPU 检查点）、昆仑芯 cgroup 级 HBM 配额与裸寄存器 API、天数内核态 KVM/MDEV vGPU（NVIDIA 消费卡 SR-IOV 被锁 1 VF 的对照）。

---

## 4. 增补（2026-12-04 午后续挖）

### 4.1 摩尔线程 MUSA 用户态（本机麒麟 OS）= Imagination PowerVR Rogue 血统

- 证据：`work/L2-l3/musa-local-userspace.txt`。目录 `/usr/lib/aarch64-linux-gnu/musa/`（ICD `/etc/OpenCL/vendors/MT.icd → libOpenCL_MUSA.so`，清单见文件末 Supplementary 段）：

| 库 | 体积 / 导出 | 血统证据（内嵌串） |
|---|---|---|
| `libOpenCL_MUSA.so.1.0.0` | 553,624 B / 119 T | "Moore Threads OpenCL"、"CBUF:USC_FRAG"/"CBUF:USC_VERT"、"Failed to initialise llvm"、"Couldn't disconnect from services"、"MemHeap:USC_CODE"；NEEDED `libsrv_um_MUSA`、`libusc_MUSA` |
| `libsrv_um_MUSA.so.1.0.0` | 8.9MB / 372 T | **services 用户态驱动**：导出 `SRV_RGXServices{Init,DeInit}`、"PVR Services initialisation failed"、`BridgeRGX*`（AcquireHWPerf/BeginTimerQuery/CreateComputeContext…，见证据文件末 Supplementary 段）、"Disconnect from services:"；NEEDED `libdrm` |
| `libusc_MUSA.so.1.0.0` | 8.4MB / 30 T | **USC 统一着色器编译器**：源码路径 `compiler/usc/volcanic/backend/{asm,brlt}.c`、`USC_REGTYPE_*`、`USC_SHADERTYPE_HULL` |
| `libufwriter_MUSA.so.1.0.0` | 37.7MB / 80 T | **UF writer**：内嵌 LLVM/Clang 前端串（"'%0': unable to pass LLVM bit-code files to linker"、"alpha.llvm"…） |
| `librogue2d_api_MUSA.so` / `libmusa_gbm` / `libmusa_dri_support` / `libmusa_mesa_wsi` | 97K/64K/438K/673K | "rogue2d"；Mesa 侧 `libGL_MESA`、`libGLESv2_MESA`、`musa_glapi_*`、`musa_dri.so` |

- **结论**：MUSA 的图形/计算编译栈 = Imagination **PowerVR Rogue DDK**（RGX services bridge、USC "Volcanic" 后端、UF writer）+ Mesa GL 胶合，OpenCL 走 Rogue compute；本机仅有此用户态层——**MUSA 计算运行时（musa runtime/muBLAS/muDNN/muCC）与内核驱动（`mtgpu`）本机与节点 16 均未安装**（节点 16 真卡无驱动绑定，L0 实测 BAR 全 disabled）。

### 4.2 沐曦 `libmccl.so` `.mc_fatbin` 全量解析 —— 勘误第八轮"bitcode-JIT 单轨"结论

- **容器结构**（证据 `work/L2-l3/mccl-bundles-index.tsv`、`mccl-per-target-totals.txt`、`mccl-bundle-v7-layout.txt`、`metax-xcore1600-bigbundle.txt`、`metax-xcore1600-elf-ir-sample.txt`；node13 `/opt/maca/lib/libmccl.so` 867MB，`.mc_fatbin` 896,778,397 B；第八轮样本为 node14 815MB/803MB，口径不可混引）：**532 个 `__CLANG_OFFLOAD_BUNDLE__` 串接**，全部 **v7、7 成员**；条目 = 24B 头（`Offset u64 + Size u64 + IDLength u32 + reserved u32`）+ ID（无对齐填充，全零条目=表尾，数据区按 0x1000 对齐）；成员 `host-x86_64-unknown-linux-gnu`（空）+ `maca-mxc-metax-macahca--xcore{1000,1500,1600}`（AOT ELF）+ 同名 `-bc`（LLVM bitcode wrapper `0x0B17C0DE`）。
- **载荷占比（勘误核心）**：AOT ELF = xcore1500 214,278,760 + xcore1000 214,251,208 + xcore1600 185,582,184 ≈ **614MB（69%）**；bitcode = 91.27+91.10+91.27MB ≈ **274MB（31%）** → **沐曦 device 分发 = 三架构 AOT 为主 + bitcode 兜底的双轨**（第八轮"以 LLVM bitcode 分发（JIT）"系只看了 `--list` 首个 bundle 的 3,872B bc 成员所致，更正）；与 NVIDIA wheel 携 `device.bc` 同构。
- **最大 bundle**（off `0x04a5f000`，59.6MB，对应 MCCL AllReduce 主 TU）：xcore1600 ELF 11,352,312 B；bc 6,249,792 B → `llvm-dis` 得 49.3MB `.ll`、989 个 `define`。
- **xcore AOT 代码对象**：ELF64 LE **ET_DYN，`e_machine = 0xfd`（MetaX 私有），`e_flags = 0x1`**，15 节/9 程序头，`.text` 0x8e51d0（9,327,056 B ≈ 8.9 MiB）、`.rodata` 0xf000、**`.note` owner "MetaX" type 0x30 大小 0x151ea8 = MessagePack 元数据（`macahca.kernels`/`.args`/`.arg_offset_by_…`）——与 AMDGPU HSA code object v4 元数据同型（`NT_AMDGPU_METADATA` 亦为 type 32）**；1951 个 FUNC 符号（`readelf -sW | grep -c " FUNC "`）：`_Z19_AllReduce_HPFC32…<Func{Max,Min,Sum,Prod}, {mccl_bfloat16,__maca_fp8_e4m3,__maca_fp8_e5m2,__half}>`、`_Z22_AllReduce_HPFC32_LL`、`mcclKernel_AllReduce_FC2_R_{Max,Min,Sum}`、`FC4`、`FC2_DIRECT`（与第八轮算法调度表 `mcclFC_<Coll>_<ALGO>_<PROTO>` 对号）。
- **LLVM IR 层 = AMDGPU 后端 fork 范式**：
  - triple `mxc-metax-macahca`（**不含架构 → bc 三架构同一份 IR，JIT 时定 target**）；datalayout 7 个地址空间（`p:64 p1:64 p2:32 p3:32 p4:64 p5:32 p6:32`，向量到 `v2048`，`-n32:64`，栈对齐 `A5`）。
  - **私有 intrinsic 族 `llvm.mxc.*`**（频次）：`barrier` 13,153 · `cvt.pk.f8tof16` 10,945 · `cvt.pk.bf8tof16` 6,769 · `sethwreg` 5,473 · `cvt.pk4.f16tobf8` 3,217 · `gethwreg` 2,737 · `cvt.pk4.f16tof8` 2,737 · `thread.id.x`/`block.id.x`/`dispatch` 各 961（每内核一次）· `wb.l2`/`arrive` 各 385 · `inv.l2` 193 —— 与 `llvm.amdgcn.{s_barrier,s_setreg,s_getreg,v_cvt_pk_*,rsq…}` 一一对应设计。
  - **属性族 `metaxgpu_*`**（clang AMDGPU 属性改名）：`metaxgpu_kernel`（↔ `amdgpu_kernel`）、`"metaxgpu-max-block-size"="512"`、`"metaxgpu-implicitarg-num-bytes"="80"`、`"metaxgpu-bsm-direct-address"="true"`（BSM = block shared memory，LDS 对应物）、`"fixed-function-abi"="true"`、`"metaxgpu-sched-select"`、`"metaxgpu-new-streg-abi"`、`"metaxgpu-pk-fma"`、`"metaxgpu-inline-scope"="2"`。
  - 地址空间使用：`addrspace(3)` 59,674（疑 BSM/共享）、`(5)` 21,345（私有/溢出）、`(4)` 20,084（常量/内核参数）、`(1)` 963（全局）；内核签名统一 `define protected metaxgpu_kernel void @…(ptr addrspace(4) byref(%struct.fcinfo) align 8)`，参数结构 `fcBuffer` 264 B（类型元数据 `!7`）。
  - FP8 原生支持：`__maca_fp8_e4m3/e5m2` 类型 + `cvt.pk.*f8*` 内建 ≈2.3 万次调用（MCCL 内核即重度使用）。

### 4.3 昆仑芯 XPU 运行时 ioctl 命令表全解（`libxpurt` capstone 对齐，glm-5.3 子代理产出 + 主会话核读）

- **样本两版并存**：SDK `/usr/local/xpu/lib64/libxpurt.so.4.31.0`（171,232 B，md5 `9d2302b64900ac8c9f6e0fc978641593`，`XPURT 4.31.0 / commit 9961634a / BranchPipeline / 2023-10-29`）与 paddle 镜像 `site-packages/paddle/libs/libxpurt.so`（`samples/kunlunxin/libxpurt-paddle.so`）是**两个不同构建**——前者 43 处 ioctl 调用、后者 ≥45 处且多出 `0x8fedce3e`/`0x8eedce65`/`0xceedce8e`/`0xcefdce4f` 四枚命令（主会话 `objdump` 实测），做 ABI 对接须按构建区分。
- **方法**：`tools/xpu_ioctl_map.py`（capstone，`<elf> <outdir>` 可重跑）——`ioctl` PLT 桩 `0x54b0`（`.rela.plt` 仅 1 条 JUMP_SLOT）；43 个 `E8 rel32` 调用点全部回溯出 `%esi` 立即数（无一需寄存器拷贝链）；函数边界 = 导出符号 ∪ 直接 call 目标；静态函数身份由 `xpu_ll*` 日志串（`__func__` 风格参数）认定；反向直接调用图把每个调用点挂到公开 API。产物：`work/L2-l3/xpu-ioctl-table.tsv`（43 行）与 `xpu-ioctl-decode.md`（全表 + 交叉表 + 局限）。
- **编码语义（定版）**：cmd = `[dir:2][size14:14][type:8][nr:8]`；`dir` 2=`_IOR`（内核回写，查询类 15 条全在此）/ 3=`_IOWR`（28 条）；`type` `0xce` = 常规通道（35 条，走 `/dev/xpu%d`），`0xcf` = ctrl 通道（8 条，全走 `/dev/xpuctrl`）；**`size14` 非结构体大小，是基值 `0xEED` + `0x10`（搬运/分配/寄存器类）+ `0x100`（内核启动类）的标志编码**：`0xEED` 28 条、`0xEFD` 13 条（全部 `xpu_llmemcpy*`/`llmalloc`/`llrr`/`llbw`/`llbr`/profiler/p2p_direct）、`0xFFD` 2 条（SingleLaunch/ProfLaunch）；`0xFED` 仅见于 paddle 版构建。
- **nr → 功能（SDK 4.31.0 构建，31 个 nr / 36 个唯一 cmd）**：

| nr | 功能（身份串/到达 API） | 最低驱动 | nr | 功能 | 最低驱动 |
|---|---|---|---|---|---|
| `0x01` | driver version（`/dev/xpu%d` 与 `/dev/xpuctrl` 双路） | — | `0x29` | **SingleLaunch** `xpu_lllaunch_async` ← `xpu_launch_async` | ≥2.0 |
| `0x02` | xpuctrl 设备计数（`xpuctrl_lldev_cnt`） | — | `0x2a` | **Wait** `xpu_llwait` ← `xpu_wait` | ≥2.0 |
| `0x04` | softreset（`xpu_llsoftreset`，两通道） | — | `0x2b` | **BatchLaunch** `xpu_llbatchlaunch_async` | ≥2.0 |
| `0x05` | driver changeset（cf）/ bus register read `xpu_llbr` ← `xpu_br`（ce） | — | `0x2c` | **ProfLaunch** `xpu_llproflaunch` | ≥2.0 |
| `0x06` | `xpu_llbw` ← `xpu_bw` | — | `0x2d` | `xpu_llstream_wait_event` | ≥3.0（Event） |
| `0x07` | `xpu_llmalloc` ← `xpu_malloc_ex` | — | `0x33`–`0x36` | event **create / destroy / record / wait** | ≥3.0 |
| `0x08` | `xpu_llfree` ← `xpu_free` | — | `0x3f` | **QDevInfo** `xpu_llquery_device_info` ← `xpu_device_get_attr` | ≥3.0 |
| `0x0b`/`0x0c` | `xpu_llrw`/`llrr` = memcpy **H2D / D2H** | — | `0x40`/`0x41` | 死代码簇（无入边，疑 ITest 遗留） | — |
| `0x0d`/`0x0e` | memcpy **D2D / P2P** ← `xpu_memcpy_peer` | — | `0x64` | **ProfClr** `xpu_llprofclr` ← `xpu_profiling_pause` | ≥2.0 |
| `0x13`/`0x14` | memcpy **H2D_EX / D2H_EX** | — | `0x8f`/`0x90` | host **register / unregister**（`xpu_llhost_free` 同号） | — |
| `0x15` | `xpu_llset_numvfs`（**SR-IOV VF 数设置**，对应 §型号枚举的 PF/VF 切分） | — | `0x91`/`0x92` | profiler start/stop；`xpu_llmemcpy_p2p_direct` | — |

- **设备节点分工**：`/dev/xpu%d` 由 `static@0x7690`（← `xpu_device_count/list`、`xpu_set_device`）与 `static@0x18fb0`（← `xpu_stream_create`、`xpu_device_get_attr`…）打开 = **每设备计算通道**；`/dev/xpuctrl` 仅 `static@0x19ba0`（← `xpu_get_driver_version/commit`、`xpu_stream_create`）= **全局控制通道**（版本/changeset/softreset/设备计数）；另有 `/dev/mem` 兜底路径串（无驱动模式寄存器访问）。
- **与 SDK 头文件的互证**：`defs.h` 的 `XPUERR_NOIOC="Unknown IOCTL command"`、`XPUERR_OLDFW="Firmware version too old (<15)"`、`XPUERR_MCUUNINIT` 与运行时的版本闸（≥2.0 启动/等待/批启动/剖析启动；≥3.0 事件/设备信息/剖析清除）吻合；`runtime_ex.h` 公开的 `xpu_br/bw/rr/rw` 四个裸寄存器 API 在表中一一对应 `0x05/0x06/0x0c/0x0b`。
- **型号枚举（`defs.h:158-216`，显示名函数 `xpu_device_model_str`:218-267）**：`K200/K100 → R100/R200/R200-8F/R200-8FS/R300/R420 → RG800/RG800-PRO/RM80`，`R200/R300/RG800/RG800-PRO/R200-8F/R200-8FS` 均有 `*_SRIOV_PF` 与 `*_SRIOV_VF_ONE_OF_{ONE,TWO,THREE}`（显示名 `R300-VF-32G/16G/10G`、`R200-VF-16G/8G/5G`）+ `R200_DEBUG_BOARD` + **`KL3`**（新型号已入枚举，`kl_fota` 自述"Only support KL2 ota"）。

---

## 5. 第十轮增补（2026-12-06）：容器渠道盘点、MUSA 包解剖、寒武纪开源面、ewokos 交叉验证

### 5.1 "找容器"——全渠道盘点结论（证据 `work/L2-l3/registry-survey.txt`）
| 渠道 | 结果 |
|---|---|
| 四节点本地镜像（13/14/16/18，共 146 个） | **无**摩尔线程/昇腾/寒武纪/壁仞镜像（`docker images` 关键词 grep 全空） |
| 麒麟内部 Harbor `registry.kylinos.cn`（匿名 search API） | `musa/ascend/cambricon/cann/mlu/neuware/biren/mtt/hygon/dcu/kunlun/xpu` **全部 0 仓库**；`harbor.kylincloudnative.com` 不可达；`registry.kylincloud.org` catalog 需认证 |
| **摩尔线程官方仓 `registry.mthreads.com`（本机直连可达，匿名 pull token 可取）** | `mcconline/musa_sdk`（3 tag：`5.2.0-{base,runtime,devel}-ubuntu22.04-s5000`，压缩 0.09/1.78/4.50GB）；`mcconline/musa-pytorch-release-public`（37 tag：`rc2.0.0-v1.1.0`…`rc5.2.0-v2.9.1.post1`，卡型 S80/S3000/S4000/S5000，py38/39/310/311）；`mcconline/training-suite`（12 tag，**含 `v2.1.7_hygon`/`v2.2.0_hygon` 海光 CPU 变体**）；`presale/devtech/tensorflow_musa`（3 tag）。目录列表被禁（`unauthorized to list catalog`），按仓库名可查 |
| **昇腾 Ascend Hub `swr.cn-south-1.myhuaweicloud.com/ascendhub/cann`（匿名可列 700 tag）** | CANN 8.x/9.x/9.3.0-beta.1 × {310p, 910, 910b, a3, 950} × {ubuntu22.04, openeuler24.03} × py3.10/11/12 × {runtime, devel}；多架构 manifest list（arm64+amd64）。`ascendhub/cann-runtime` 等其它仓库名 `DENIED`（北向 `swr.cn-north-4` 全部 DENIED） |
| Docker Hub 直连 | 不通（000）；镜像站 `docker.m.daocloud.io` 仅白名单（`cambricon/*`、`mthreads/*`、`birentech/*` 全拒）；`docker.1ms.run` 可列 `openmmlab/lmdeploy`（含 `ascend` tag），寒武纪社区镜像（`internlm/lmdeploy-mlu`、`cambriconknight/*`）回源失败 |
| 寒武纪 / 壁仞 | **无匿名可得的容器**：`developer.cambricon.com` 504、`archive.cambricon.com` 不可达、`developer.birentech.com` 403；SDK 仅经开发者社区登录下载。退而取其**开源仓**（§5.3） |
| 麒麟软件源（本机 apt，arm64 V10-SP1） | `musa` 包（"Moore Threads MUSA driver"，Maintainer: Moore Threads）：已装 2.5.0-0kylin1，仓内 **2.7.1-0kylin3**（77.6MB deb，已 `apt-get download` 存档 `samples/musa/kylin-musa-deb-2.7.1/`）；**无** `musa-dkms`/`mtgpu` 内核驱动包、无 MUSA 计算运行时包 |

提取方式：本机 docker socket 无权限 → 由 glm-5.3 子代理写 `tools/oci_pull_extract.py`（registry v2 API 匿名拉 blob + OverlayFS whiteout 感知的选择性解包，去可执行位），对 `musa_sdk:5.2.0-devel` 与 `ascendhub/cann:9.2.2-a3` 解包到 `samples/musa/`、`samples/ascend/`，盘点见各自 `INVENTORY.md`（§5.4）。

### 5.2 本机麒麟 MUSA 包解剖（`dpkg -L musa`，证据 `work/L2-l3/musa-kylin-pkg.txt`、`samples/musa/kylin-musa-deb-2.7.1/FILES.md`）
- **性质 = 纯用户态图形/媒体驱动包**（已装 2.5.0 的 `dpkg -L musa` 共 102 行 = 73 个非目录路径 + 29 个目录；2.7.1 deb 非目录路径 85 = 46 个常规文件 + 39 个符号链接；无内核模块、无计算运行时）：OpenCL ICD（`/etc/OpenCL/vendors/MT.icd → libOpenCL_MUSA.so`）、**Vulkan ICD**（`/etc/vulkan/icd.d/musaicdconf.json → libVK_MT.so`，`api_version 1.0.0`；库内串 "Moore Threads Vulkan Driver"、`VK_KHR_spirv_1_4`、`VK_KHR_sampler_ycbcr_conversion`；"驱动内含 SPIR-V 编译器"为推断 UNVERIFIED——2.7.1 另带 `libMT_SPIRV-Tools.so.0.0.0`，第九轮 C1 实证的编译器在 `libusc`/`libufwriter`）、GL/GLES/EGL（Mesa 派生 `libGL_MUSA_MESA.so.1.0.0` / `libGLESv{1_CM,2}_MUSA_MESA.so.1.0.0` / `libglapi_musa.so.0.0.0` / `libmusa_mesa_wsi.so.0.0.0`）、DRI（`musa_dri.so`、`swrast_musa_dri.so`；drirc 规则 `kernel_driver="mtgpu" → dri_driver="musa"`）、Xorg DDX（`mtgpu_drv.so`， glamor 加速，OutputClass 匹配 `MatchDriver "mtgpu"`）、GBM（`mtgpu_gbm.so`）、`mthreads-gmi`（2.9MB 管理 CLI：经 `mtml` 库（NVML 对应物）查询 "Driver Version"/"MtBios version"/"FB Memory Usage"/VPU 会话；内嵌**产品名表 MTT S10/S30/S50/S60/S70/S1000/S1000M/S2000/S3000/S4000**；构建路径 `/home/jenkins/workspace/ddk_management_build/RELEASE_aarch64/mt-management/src/mtml.cc`）、ALSA UCM（MooreThreadsGen1/2/3 音频配置）。
- **内核驱动名 = `mtgpu`**（Xorg OutputClass/drirc 的 `MatchDriver`、构建路径 `ddk_umd_build/arm64-mtgpu_linux-xorg-release-hw/gr-umd`）；用户态库只开 `/dev/dri/card%d` 与 `/dev/dri/renderD%d`（`libsrv_um`）= **标准 DRM render node 模型**（与第九轮节点 16 `1ed5:0327` 卡"无驱动绑定、BAR 全 disabled"相印证：缺的就是 `mtgpu.ko`）。
- **`/usr/lib/kgc` 不是 MUSA 组件**：是麒麟的**多厂商 GPU 编译器插件目录**（"内核图形编译器"之名与 `kgc_inno`=芯动的归属为按名推断，UNVERIFIED；`kgc_icube.so` 403,912 B T=5 / `kgc_inno.so` 10,248 B T=0 / `kgc_xdxgpu.so.1.1.945948` 92,936 B T=77）——musa 包只是目录属主。
- **2.5.0 → 2.7.1 差异**（非目录路径 69 个相同、16 个新增；仅 2.5.0 有的只有 `libxshmfence.{a,so,so.1,so.1.0.0}` 4 个文件——FILES.md "only in 2.5.0 (33)" 里的 29 个目录是 `dpkg -L` 输出含目录造成的比对口径产物，两版皆有）：新增**视频编解码栈** `libvideo_musa.so.1.2.10`（内嵌路径 `ddk_directstream_build/mt-video-release/DirectStream/MTCodec/src/MTDecode/_studio/mfx_lib/MTDecodeAPI/…/MTLinuxVideoAccelerator.cpp`、"mediasdk_build_info: Ubuntu | GNU 7.5.0 | glibc 2.27" → **Intel Media SDK（libmfx）目录结构同源的派生**，UNVERIFIED 其许可血统）、`libencode_musa.so.1.7.1`、`libcapture_musa.so.1.1.1`、`libMT_SPIRV-Tools.so.0.0.0`（自报 `SPIRV-Tools v2024.2 e01aa70d…`，含 glslang / LLVM-SPIR-V Translator / SPIR-V Tools Assembler-Linker 串；体积与 strip 状态 UNVERIFIED）、VA-API 驱动 `mtgpu_drv_video.so`、demo `MtCaptureDemo`/`MtCaptureToEncodeDemo`/`AppEncGL`、`/usr/local/include/musa/mtml.bc`。

### 5.3 寒武纪 / 摩尔线程开源面（`/usr-data/data1/reverse/cambricon-oss/`，证据 `work/L2-l3/cambricon-musa-oss-inventory.txt`）
- **`Cambricon/mlu-ops`**（MIT，2026-11-27，1514 文件）：82 个 **BANG C kernel 源（`.mlu`**，命名 `_union1`/`_block`/`_unionx`/`_union1_500` = 任务类型与目标型号后缀）；语言构件使用面：`__nram__` 73 文件 / `__bang_*` 内建 84 / `__memcpy(` 71 / `__wram__` 8 / `__mlu_entry__` 6；运行时 `cnrt` 328 文件、`cnnl` 55。这是寒武纪 ISA 级编程模型（NRAM/WRAM 分层 + `__bang_` 向量内建 + 任务区间）**唯一公开可读的实现面**——驱动/编译器二进制仍无样本。
- **`Cambricon/torch_mlu`**（2024-09-18，2267 文件）：PyTorch MLU 后端，`csrc/aten/cnnl/` 封装 CNNL 描述符/句柄/启发式结果；`cnclInit` 1 文件（集合通信走 CNCL）。
- **`MooreThreads/torch_musa`**（BSD-3，2026-12-05，1214 文件）：PyTorch MUSA 后端；`mudnn` 132 文件、`mublas` 18、`musaError_t` 15、`mucc` 0（集合通信由 torch 自带 MPI/gloo 路径承担）。

### 5.4 ewokos 交叉验证（只读，证据 `work/EWOKOS-XCHECK/`；评估全文 `reports/EWOKOS-ASSESS.md`）
- **EI_ABIVERSION → SM 规则在其 7 个样本上成立**（`cubin-abiver-flags.tsv`）：nvcc 13.1 产物 ABI 8——`e_flags = 0x600SS04`（sm_75/80/90）或 `0x600SS02`（sm_100/110/120），**高字节 = SM 号**；旧工具链 ABI 7 的 sm_52 `e_flags = 0x0340534`，**低字节 0x34 = 52**。这解释了本工作区第二轮量到的 `EI_ABIVERSION 12.9=7 → 13.1=8`：换的不是数字而是 **sm 字段的位置**；低字节 4（sm_75–90）→ 2（sm_100+）语义 UNVERIFIED。
- **cbank0 运行时头部布局在本工作区第一轮 SASS dump 上直接印证**（`work/dumps/vectorAdd.sass.txt`）：首条指令 `R1 = c[0x0][0x28]`（线程栈指针初值）、`IMAD R2, R6, c[0x0][0x0], R7`（blockDim.x）、kernel 参数指针在 `c[0x0][0x160]/[0x168]/[0x170]`（= `param_base 0x160` + 8 字节对齐三指针）——与 ewokos `ga10b-3d-handover.md §2.6#4` 逐项一致。
- **新线索：Blackwell 新节组**（`.nv.capmerc.text.<kernel>`，类型 `LOPROC+0x16`；镜像元数据 `.nv.merc.{nv.info,nv.shared,rela.text,symtab,debug_frame}`）**自 sm_100 起出现，sm_90 及以前没有**（TSV 计数列 0/0/0/10/10/10；sm_90 起新增的是 `.nv.compat`；sm_75/80 有 `.nv.rel.action` 而 90+ 无；ABI 8 cubin 带两个 note 节 `.note.nv.tkinfo`/`.note.nv.cuinfo`；节名与类型见 `work/EWOKOS-XCHECK/cubin-sections.txt` 的 readelf 节表（sm_75/80/90/100/120 + sm_52））。语义见 **§6**（第十一轮 2026-12-07 定性：Capsule Mercury——驱动在加载期由它重建最终 SASS 的架构中立编码流；本地结构实测＋两处外部来源交叉印证；编码细节仍 UNVERIFIED）。
- **未做（权限门控）**：把 ewokos `cubin.c`/`qmd.c`/`fatbin.c` 编译成主机 oracle 跑本工作区 libnccl 104 cubin——权限分类器判定"运行外部仓代码"需用户显式授权，已挂起待用户确认。

### 5.5 摩尔线程 MUSA SDK 5.2.0（官方 devel 镜像解包；证据 `work/L2-l3/musa-sdk-libs.txt`、`samples/musa/musa_sdk-5.2.0-devel-s5000/INVENTORY.md`）
- **包面（dpkg status 139 包；厂商相关包按 INVENTORY §1.1 名匹配正则为 18 个，按前缀宽口径为 34 个——含 13 个 `-dev` 包与 `musa-repo-jammy`/`musa-toolkit-*` 元包）**：`musa-musart-5-2`=5.2.0（运行时，= cudart）、`musa-mupti`=1.3.0（= CUPTI）、`musa-mapping-5-2`=5.2.0 + `musify-5-2`=1.3.0（CUDA→MUSA 映射层与自动迁移工具，= hipify）、`mtcc-5-2`=5.2.0（编译器驱动）、`mccl-s5000`=2.4.0 包名（库自报 **2.30.4pre**）、`libmublas{,Lt}`=1.13.0、`libmudnn3`=3.4.0.0、`libmufft`=1.12.0、`libmupp`=1.13.0、`libmurand`=1.3.0、`libmusolver`=1.6.0、`libmusparse`=1.7.0、`libmtjpeg`=1.0.5、`libmthreads-mtml`=2.4.2（= NVML）、`moore-perf-compute`=1.3.0（= Nsight Compute，Qt6 GUI `mcu-ui`）、`moore-perf-system`=1.8.0（= Nsight Systems）。SDK 根 `/usr/local/musa-5.2`，**镜像内无内核驱动、无用户态驱动库**（全层清单 `_listonly_all.txt` 9,938 条零 `.ko`、零 UMD 库，仅链接桩 `lib/stubs/libmusa.so` 108,544 B；musart 内无 `/dev/` 串，只有 `MUSA_LOG`）——驱动库随宿主驱动包由 `mt-container-toolkit` 注入（推断）。
- **编译器 = Clang 14 fork**：`mcc version 5.2.0`，串 `clang version 14.0.0 (git@sh-code.mthreads.com:sw/mtcc.git 8a8cb2971e3084fc442baeacb7447e3d73263dc8)`，`bin/` 带全套 LLVM 14 工具（`clang-14`/`opt`/`llc`/`llvm-*`/`clang-offload-bundler`/`clang-nvlink-wrapper`/`clang-linker-wrapper`）；`libmtrtc.so` 189MB（NVRTC 对应物，T=37,451，内嵌 `/__mtrtc_headers`）；另有 **GCC fork 串 `GCC: (Moore Threads) 11.5.0`**（库由其编译）。device 侧 bitcode：`mtgpu/bitcode/{libdevice.bc, libdevice.31.bc, libdevice.mthg.bc}`；设备库 `libmtfft-device-{0,1,2,3}.so`（四代架构）。
- **五家编译器底座代差**（§2 表未增列，以本节为准）：昆仑芯 clang 10.0.1 < **摩尔线程 clang 14** < 海光 clang 17 < 沐曦 clang 19 < 天数 clang 22；NVIDIA 自研 nvcc/cicc/ptxas。
- **CUDA 兼容实现深度（第四档证据）**：`musa→cuda` 改名后 `libmusart` 352 导出中 **299 个与 cudart 12.9 同名**；53 个"多出"的名字其实是 cudart 已删除的老 API（`cudaBindTexture*`/`cudaGetTextureReference`/`cudaUnbindTexture`）与新 API（`cudaGraphAddMem*Node` 族、`cudaLogs*`、`cudaMemPool*`、`cudaMemoryAtomic*`）——即 musart 以 cudart 12.x 为蓝本 + 补回纹理旧 API；`cudart` 独有 137（族计数 `cudaMemcpy*` 25 / `cudaStream*` 22 / `cudaGraph*` 11…；其中仅 7 个名字含 `_v2`——"多为 `_v2` 别名"的旧推断不成立）。**映射层是数据驱动的 JSON 表**：`tools/general.json`（2.1MB，≈3 万条 CUDA→MUSA 符号映射）、`ccl-naming.json`（NCCL→MCCL 宏/枚举：`CUCALL→MUCALL`、`CU_DEVICE_ATTRIBUTE_HANDLE_TYPE_FABRIC_SUPPORTED→MU_…`）、`dnn-naming.json`（CUDNN→MUDNN）、`include.json`（头文件映射）、`torch-naming.json`（30 B，≈1 条，实为空表）。`musa_runtime_api.h` 含 471 处 `musaError_t`。
- **库规模**：`libmudnn_xmma.so.3` **2.03GB / T=27,977**、`libmudnn_tensor_reduce` 1.81GB、`libmudnn_tensor_binary` 814MB、`libmudnn_tensor_unary` 510MB、`libmudnn_tensor` 464MB、`libmudnn_ops` 642MB（muDNN 拆 8 库，XMMAs = Tensor Core 类矩阵核）；`libmublas` 460MB/925 T；`libmusolver` 645MB；`libmusparse` 222MB；`libmurand` 70MB；muPP（= cuPP）拆 12 库（ial/icc/dei/if/ig/il/im/ist/su/tc/c/s）。

### 5.6 昇腾 CANN 9.2.2（Ascend Hub 匿名镜像解包；证据 `work/L2-l3/ascend-cann-inventory.txt`、`samples/ascend/cann-9.2.2-a3-amd64/INVENTORY.md`）
- **版本**：`Ascend-cann-toolkit version=9.2.2 innerversion=V100R001C12SPC003B201 compatible_version=[V100R001C15],[V100R001C23],[V100R001C10],[V100R001C11],[V100R001C12]`；`opp Version=9.2.2`（要求 `metadef/ge-executor/asc-devkit ≥ 8.5`——GE 图引擎与 asc-devkit 是独立版本组件）。安装根 `/usr/local/Ascend/{ascend-toolkit→latest, cann→cann-9.2.2, nnal/{asdsip, atb}}`；`cann-9.2.2/` 下 `asc bin compiler compat conf devlib fwkacllib include lib64 opp ops runtime toolkit tools x86_64-linux`。
- **lib64 452 个库**：通信 `libhccl.so` 15.8MB（T=3,237，C++ mangled 3,180）/ `libhccl_v2.so` 25MB（T=6,794）/ `libhccl_compat.so`（C ABI 204 个非 mangled 导出）/ `libhcomm.so` 19MB（T=7,010）——**HCCL 是自研 C++ API（非 NCCL fork）**，与 BKCL 同类；图引擎 `libge_compiler.so`/`libge_runner`/`libgert`（131 T）/ `libopapi.so`/`libopapi_transformer.so`（12.9MB）/ `libconstant_folding_ops.so`/`libmodel_deployer.so`/ **`libtvm.so`**（TVM 在 CANN 内承担图编译/pass）/ `libaihac_codegen.so`（HACL? AI codegen）/ `libnca.so`；运行时 `libruntime_v200.so` 7.9MB（T=17）、`libascendcl.so`（ACL，devlib x86_64 79KB stub，T=612）、`libtsdclient.so`（任务调度守护 TSD 客户端，T=979）、`libascend_hal.so`、媒体 `libdvpp_cmdlist_v100/v102`；工具 `tools/msdebug`、`tools/mssanitizer`（compute-sanitizer 对应物）、`atc`（图编译器，`x86_64-linux/bin/atc`）、`asc_opc`。
- **算子库**：`opp/built-in/op_impl/ai_core/tbe/kernel/{ascend910_93, ascend910b}`（20,734 文件）——a3 = **Ascend910_93 系列**（HCCL 型号串 `Ascend910_9362…9391`、`Ascend310P1/P3`），即"Atlas A2/a3"训练卡与 300I Pro 推理卡；本镜像无 `libaclnn*.so`（aclnn 在 devel/runtime 其它层）。HCCL 环境变量族 `HCCL_{ALGO,BUFFSIZE,CONNECT_TIMEOUT,DETOUR,…,IF_BASE_PORT,IF_IP,INTER_GROUP_SYNC,…}` + 指令枚举（`HCCL_ALLREDUCE/ALLGATHERV/REDUCE_SCATTER_V/BATCH_PUT/GET/WRITE…`）。**设备节点名 UNVERIFIED**（`/dev/davinci*` 类串未在 `libruntime_v200.so` / `libascend_hal.so` / `libtsdclient.so` / `libopapi.so` / `libhccl.so` / `libdavinci_executor.so` 中命中，疑由宿主侧驱动库拼接）。
- **附带线索（第四轮复审者从全层清单发现，主会话已复核）**：镜像含 `x86_64-linux/simulator/<SOC>/{conf,lib}` 共 **68 个 SOC 目录**（`ascend035`、`Ascend310`、`Ascend310B1–B4`、`Ascend310P1–P7`、`Ascend910_9362…9392`、`Ascend910A/B/B1–B4/B2C`、`Ascend910PremiumA/ProA/ProB`、`Ascend920A`、以及 **`Ascend950PR_950x/950y/950z/9571–9599/95A1` 等数十个 950PR SKU**——Ascend 950PR 家族的内部 SKU 路线图）；通用代际仿真引擎 `simulator/{Ascend310,dav_1001,dav_2201,dav_3002,dav_3510}/libpem_davinci.so`（4.5–30MB；dav_3510 另有 `camodel/`）= 各代达芬奇架构的算子仿真器（x86 上复现算子语义），**无真卡条件下研究 Ascend 算子行为的替代样本**（`work/L2-l3/ascend-cann-inventory.txt` 末尾）。

## 6. 第十一轮增补（2026-12-07）：Blackwell Capsule Mercury 节组定性（遗留清单第 9 项）

> 证据：`work/sm103/capmerc/capmerc-analysis-20261207.txt`（本地只读解析，标准库 struct，样本 `work/fatbin-extract/{e0..e6}_elf_sm{75,80,90,100,110,120}.cubin`＋`samples/CMakeCUDACompilerId.sm_52.cubin`，每文件带 md5）＋ `work/sm103/capmerc/SOURCES.md`（外部来源与交叉印证；原页纯文本快照同目录）。全程未动节点、未用外部工具。
> 证据层级：下面 1–6 条＝**原始｜实测**；7 条＝**外部来源**（S1 第三方逆向笔记、S2 arXiv 预印本，均已回源抓取）；8 条＝**推断（UNVERIFIED）**。

1. **只在 Blackwell 出现**：`.nv.capmerc.*`／`.nv.merc.*` 节在 sm_100／sm_110／sm_120 样本各 10 个，sm_52／75／80／90 为 0（节表全量在证据文件）。
2. **`.nv.capmerc.text.<kernel>`**：type `0x70000016`、flags `0x10000000`（SHF_EXCLUDE）、align 16、entsize 0、`sh_link`→`.nv.merc.symtab`、`sh_info`→主 `.text.<kernel>`。长度 294 B／258 B——**不是 16 的倍数**；按 16 字节切块在主 `.text` 里**零重合**（0/18、0/16）⇒ 不是 SASS 指令槽的另一份拷贝，是**变长编码流**。
3. **架构中立**：同一 kernel 的 capmerc 在 sm_100／sm_110／sm_120 三个样本间**逐字节相同**（md5 `4b3ff051…`／`1ba27966…`），而主 `.text` 因架构而异 ⇒ 架构差异不在胶囊里，是在加载期施加的。
4. **`.nv.merc.*` 是一套平行的 per-kernel ELF 命名空间**：`symtab`（type `0x70000085`，共用 `.strtab`）· `nv.info`（`0x70000083`）· `rela.text`（`0x70000082`）· `rela.debug_frame` · `debug_frame` · `nv.shared.reserved.0`（`0x70000015`）；全部 flags `0x10000000`。
5. **重定位搬家**：reduceKernel 的 `.nv.reservedSmem` 重定位在主 `.rela.text` 里 **0 条**，出现在 `.nv.merc.rela.text.<kernel>`（2 条，`r_info=0x700010003`，符号 3＝capmerc 的节符号；`r_offset` `0x12c`／`0x32c` 落在主 `.text` 长度 `0x380` 内、超出 capmerc 节长 `0x126`）。merc 符号表里两个 kernel 的 FUNC 符号 size 为 976／480。
6. **`.nv.merc.nv.info.<kernel>` 与 `.nv.info.<kernel>` 的属性差**（逐属性解析，全局版两者完全相同）：merc 版**多** attr `0x5a`（32 B，值 `8a9d22a4…0a2f0000`，两 kernel、三架构全同）；**少** attr `0x19`（寄存器数 20／28）、`0x0a`、`0x36`、并改写 `0x1c`；其余 9–10 个属性逐字节相同。
7. **外部语义定性**（回源日期 2026-12-07）：nvlink v13 对 SM100+ 默认输出 **Capsule Mercury**（`--binary-kind=capmerc`），这些节编码 Mercury 原生指令流／专用重定位／调试信息／ISA 元数据，**驱动在加载时由它们重建最终 SASS**，从而能施加扁平 SASS cubin 做不到的架构专属修正（S1）；SM100 语料 30,491 个 `.text.*` 全部配有 `.nv.capmerc.text.*`＋`.nv.merc.*`，F2Asm 对其「原样保留、不依赖未公开语义」（S2）。与 2／3／4／5 逐条相容（交叉印证表见 `SOURCES.md`）。
8. **推断（UNVERIFIED）**：SASS 资源属性（寄存器数等）是 finalization 的产物、不在胶囊里；attr `0x5a` 不是逐 kernel 摘要（全同），疑为编译单元／工具链级标识。**未解**＝Mercury 指令流编码格式、finalization 的具体变换、驱动是否用 capmerc 校验主 `.text`（二手说法未回源，不采信）。

**对沐曦线的旁证价值（跨厂商）**：NVIDIA 把「架构中立编码流＋加载期 finalization」做进了 Blackwell 的官方容器；沐曦 `.mc_fatbin` 走的是「AOT 三架构 ELF（69%）＋bitcode（31%）」双轨（§4.2）——两者是同一问题的两种工程解，对比见 MASTER §9。
**工具情报（S2 附带）**：F2Asm＝开源 NVIDIA SASS 汇编器（学习式 𝔽₂ 仿射编码器；SM90／SM100 族／SM107）——「从配对反汇编学习编码器」的方法可迁移到 xcore（需沐曦自家反汇编产出配对语料），留作后续方向。
