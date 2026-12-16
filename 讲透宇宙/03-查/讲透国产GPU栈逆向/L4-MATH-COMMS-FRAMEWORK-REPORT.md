# L4 数学库 / SHMEM / 集合通信 / 框架适配层全厂商横评报告

> 阶段：Phase 4 (L4) · 采集时间：2026-12-04 · 工具链：`nm -D` / `strings` / 镜像清单 `docker images` / Python 适配层源码审读
> 前置成果：第八轮已完成四家通信库血统链（NCCL 2.27.3/2.28.9/2.29.7/2.30.7/2.32.6、ixccl=NCCL 2.28.9 vanilla fork、MCCL 2.16.5=NCCL→RCCL→MSCCL、海光 RCCL 2.22.3 内建、`du*` 独立数据面），本报告 L4 只做**增量**：数学库规模矩阵、SHMEM 族、昆仑芯 BKCL、框架适配层。

---

## 1. 数学库规模矩阵（T 符号导出数 / 体积）

| 库族 | NVIDIA CUDA 13.1 (node13) | 海光 DTK 26.04.1 | 沐曦 MACA 3.9.1 | 天数 CoreX 5.0.0 | 昆仑芯 |
|---|---|---|---|---|---|
| **BLAS** | `libcublas` 756 / 52M · `libcublasLt` 186 / 480M | `librocblas` 1274 / 659M · `libhipblas` 2003 / 1.6M（薄封装） | `libmcblas` 824 / 67M · **`libmcblasLt` 1197 / 1.5G** | `libcublas.so.10.2.3.254` **681 / 425M** · `libcublasLt` 171 / 368M（**同名克隆**） | `libxpuapi` 323（算子层，含 `gemm_int8`） |
| **DNN / Attention** | `libcudnn.so.9.10.2`（NGC 镜像）+ pip `cudnn 9` | `libhipdnn` 425 / 716K + `libMIOpen` 2051 / 20M（**新 hipdnn 薄层 + MIOpen 双轨**） | **`libmcdnn` 4069 / 304M**（`mcdnn::conv::Solver`/`batchnorm::ProblemDesc`/`MemoryLayoutManagerRnnBiDir`）· **`libmcFlashAttn` 352 / 1.4G** | `libcudnn.so.7`（仅 corex-4.3.0 目录有 `libcudnn.so`/`.so.7`；5.0.0 toolkit 镜像未见 cudnn 命名库——`ixattnbkd` 走 vLLM 插件） | `libxpuapi`（`roi_align`/`reduce_ew`/`sum_batch`） |
| **FFT** | `libcufft` 73 / 286M | `librocfft` 35 / 8.7M | `libmcfft` 1033 / 340M · `libmcfftw` | `libcufft.so.10.1.2.89` + `libcufftw` | — |
| **RAND** | `libcurand` 27 / 127M | `librocrand` 44 / 72M | `libmcrand` 69 / 65M | `libcurand.so.10` | — |
| **SPARSE** | `libcusparse` 430 / 162M | `librocsparse` 777 / 721M | `libmcsparse` 1556 / 28M | `libcusparse.so.10` | — |
| **SOLVER** | `libcusolver` 832 / 136M | `librocsolver` 1124 / 1.1G | `libmcsolver` 1151 / 81M + `mcsolverIt`/`mcsolverMg` | `libcusolver.so.10.3.0.89` 643 / 5.9M | — |
| **特有** | `libnvJitLink 13.1.115`、`libnvrtc-builtins`、TileIR | `libhydmi_mig`（MIG 分区） | `libmctlassEx`（TASL 类扩展）、`libmcimage/mcjpeg`、`libmcfile`、`libmxccl_21605plugin` | `libcufile.so.1`、`libixjpeg`、`libixgdb`、`libcupti.so.10.2.89` | `libbkcl` 41 T + 333 W |

**规模洞察**：
1. **沐曦 `libmcblasLt` 1.5GB 与 `libmcFlashAttn` 1.4GB 是五家中单库体积之最**——三架构 AOT ELF + bitcode 双轨分发带来的体积冗余（**第九轮续勘误**：AOT 占 69%、bc 占 31%，见 L2-L3 §4.2；第八轮 `.mc_fatbin` 803MB 为 node14 样本口径），与 NVIDIA `libcublasLt` 480MB（AOT SASS 多架构）形成分发策略对照。
2. **天数 CoreX 5.0.0 的 cuBLAS 是"同名再实现"**：`libcublas.so.10.2.3.254` 内嵌串 `bi-iluvatar-ilurt--ivcore-1-1-0`（**ivcore11 = BigIsland 架构目标三元组**）+ `clang version 22.1.0git (590.0 dfce698b…)` + `llvm.nvvm.read.ptx.sreg.ctaid/tid`（**NVVM IR 内建函数直接出现在 cubin 元数据**）+ 源码路径 `/home/corex/sw_home/sdk/ixblas/src/dev/ixblas_helper_im.cu`——实锤 ixBLAS 走 **CUDA C++ → NVVM → ivcore 后端** 编译流（与第七轮 `libdynamiccompile`=NVVM→ivcore 翻译层结论闭环），且 `libdynamiccompile.so.22.1git` **23,320 个 T 导出（81MB）** = LLVM 22 全静态链入。
3. **天数 `libnvrtc.so.10.2.89` 仅 30 导出**（`nvrtcGetPTX`/`nvrtcGetCUBIN`/`nvrtcGetLoweredName`），与第七轮"nvrtcGetPTX≡nvrtcGetCUBIN"结论一致。
4. **海光 DNN 走双轨**：`libhipdnn`（425 导出/716K，新前端）+ `libMIOpen`（2051/20M，AMD MIOpen 血统）。
5. **昆仑芯无独立 BLAS/DNN 库**——全部折叠进 `libxpuapi.so`（45MB，`baidu::xpu::api`，C++ 符号未 C 封装，**不可 ABI 稳定复用**）。

---

## 2. SHMEM / 对称内存族

| 厂商 | 库 | 导出/体积 | 血统与结构 | 证据锚 |
|---|---|---|---|---|
| NVIDIA | NVSHMEM（镜像内）/ NCCL Window+Symk | — | 上游事实标准（`nvshmem_bootstrap_uid`、`transport_ibgda/ibrc` 插件式） | 第八轮 nvnccl 报告 |
| **海光** | `libdushmem_host.so.3.2.5` **1475 T / 162M** + `libdushmem_device.a` + `dushmem_bootstrap_{mpi,pmi,pmi2,uid}.so.3` + **`dushmem_transport_{ibgda,ibrc}.so.3`** | 1475 T | **NVSHMEM 架构 1:1 克隆**（bootstrap 四后端 + IBGDA/IBRC 双传输插件）；内嵌串 `Disable use of CUDA VMM for P2P memory mapping…CUDA VMM feature in DUSHMEM requires CUDA RT ≥11.3`——**dushmem 构建于 DTK 的 CUDA 兼容层（libcuda shim）之上而非 HIP**，`amdhsa.version`+内网 clang 17 串 | `/opt/dtk-26.04.1/dushmem/lib/` |
| **沐曦** | `libmxshmem_host.so` **1072 T / 74M** + `libmxshmem_device.{a,bc}` | 1072 T | `mxshmem_{int,uint,float,double,…}`（115/109/22…）+ `mxshmemx_*` 扩展族；内核侧 `mxcd_ioctl_{export,import}_shmem` 对称内存 IOCTL 直通（L1 报告）；**device 端以 bitcode `.bc` 分发**（`.mc_fatbin` 同样携带 bc 成员；主载荷为 AOT ELF，见 L2-L3 §4.2 勘误） | `/opt/maca/lib/` |
| 天数 | ixccl Window/Symk（`ncclDevKernel/Symk/GetExportTable` 内省族） | — | NCCL 2.28 Window API 照抄+异步 devr 队列（第八轮） | 第八轮 corex 报告 |
| 昆仑芯 | 无 SHMEM；`xpu_memcpy_peer` + CCIX peer | 57 T 中 2 枚 | **`xpu_get_ccix_peer_id`** = CCIX 缓存一致性互联 | `runtime.h` |

---

## 3. 集合通信增量（昆仑芯 BKCL，第八轮四库之外的新样本）

- `libbkcl.so`（1.3MB，**41 T + 333 W**，C++ 符号未 `extern "C"`）：`_Z15bkcl_all_reducePvPKvS_m12BKCLDataType6BKCLOpS_`（void* recv, const void* send, size_t count, BKCLDataType, BKCLOp, stream）、`bkcl_broadcast`、`bkcl_reduce`、`bkcl_init_rank(void**, int nranks, int rank, const BKCLUniqueId*)`、`bkcl_get_unique_id`、`bkcl_group_start/end`、`bkcl_destroy_context`。
- **血统判定：自研**——命名空间 `baidu::xpu::bkcl`、`kl1::RingSyncMessage`（KL1 代环形同步消息）、`NetSocketHandle`/`QueueItem` 自有类型；无任何 `nccl`/`NCCL version` 串。API 形状刻意对齐 NCCL（`init_rank/unique_id/group_start`），便于 Paddle 飞桨 `bkcl_context` 直接替换。
- 编译器串：`Baidu XPU C/C++ Compiler Version 2.0, based on clang version 10.0.1 (ssh://git@icode.baidu.com:8235/baidu/xpu/llvm 84764926…)`。
- **Paddle 镜像分发形态**：`site-packages/paddle/libs/{libbkcl.so, libxpurt.so, libxpuapi.so}` 三件套（无独立 SDK 目录），与 PyTorch 生态厂商（pip `nvidia-*` 轮子）同构。

---

## 4. 框架适配层（vLLM / PyTorch / Paddle / SGLang）

| 厂商 | 适配形态 | 关键实证 |
|---|---|---|
| **天数 Iluvatar** | **Python 猴子补丁层 `vllm_iluvatar`（release/v0.27.1 `d2c6127a`）**：`ilu_patch/{import_hook,import_shims,patch_pynvml,patch_custom_ops,patch_import_compat,patch_platform_import_hooks}` + `platforms/ilu_platform.py` + `ilu_register`（`ilu_flash_attn`/`ilu_flashmla_sparse`/`ilu_mla`/`ilu_gdn_attn`/`ilu_communicator`） | 补丁目标统计：`custom_ops`×24、`cuda_extra`×8、**`ixtral`×5 / `ixformer`×5（Triton→ixtral、xformers→ixformer 改名层）**、`ixML`×4、`cuted/cutes/cutor`（CUTLASS DSL）；`torch.cuda.*` 内存 API 逐个重绑定；`pynvml→ixml`（`patch_pynvml.py` 对应 L2 的 `libixml`） |
| **沐曦 MetaX** | 官方 vLLM 分叉镜像 `vllm-metax:0.11.0-maca.ai3.3.0.11`→`0.28.0-maca.ai3.9.0.29`（torch 2.6→2.10，py310→py312）+ `vllm-omni-metax:0.22.0`（多模态）+ `sglang-0.5.14-minimax-h3`（MiniMax 定制）+ `mlperf-mx` | **三代 MACA SDK 并存于节点 13**（2.31.0/3.9.1 + 镜像内 3.3/3.8/3.9） |
| **海光 DTK** | `kylin_vllm_dtk:v0.26.1-{1020,1127}` + `vllm-0.26.0-moss` + `meeting_assistant_{moss,haiguang}_hg`；本地 `pytorch-v2.4.1+dcu.zip`（122MB） | vLLM 0.26 双构建；PyTorch DCU 版独立 zip 分发 |
| **昆仑芯** | `paddle-xpu-kylinos-dev:2.5` + `paddle-xpu:ubuntu20-x86_64-gcc84-py310`（百度 CCR）；Paddle 源内 `paddle/phi/backends/xpu/{xpu_context,xpu_header,enforce_xpu}.h` + `compute/datamover/functor_primitives_xpu2.h`（**XPU2 代算子原语**） | 走飞桨而非 PyTorch 主线 |
| **NVIDIA** | NGC `sglang-runtime:0.7.0`（CUDA 12.9 compat `libcuda.so.575.57.08` + pip `nvidia/{cublas 12,cudnn 9,cusolver 11,cusparse 12,nccl 2}`）、`aidp-vllm-nv`、`kylindla-*-nv` | **容器内 compat 驱动 575.57.08 < 宿主 590.48.01**（CUDA forward-compat 路径） |
| **跨厂商** | **FlagCX**（本地 `/usr-data/data2/flagcx-tmp`）：`adaptor_plugin/{ccl,device,net}` 三类插件 + `plugin/{nccl,interservice,nixl,torch}` + `core/{p2p_engine_*,c2c_algo,cost_model,gdr_visibility_topology,flagcx_hetero}` + `runner/{uni_runner,homo,hybrid,host}_runner` + `LICENSE-NCCL.txt`（**NCCL 派生许可**） | 插件符号统计 `nccl`×519、`musa_*`×12、`hccl`×2、`cncl`×1 → **NCCL 内核 + 摩尔线程 MUSA/昇腾 HCCL/寒武纪 CNCL 适配层**的异构集合通信框架（与 UCCL/KCCL 同一生态位） |

---

## 5. L4 层跨厂商洞察总结

1. **数学库分发策略三分**：NVIDIA/海光 AOT 多架构 SASS/AMDGCN（单库 100~700MB）；沐曦 AOT（三架构）+ bitcode 双轨（单库 1.4~1.5GB；第九轮续勘误，非 JIT 单轨）；天数 CUDA 同名克隆 + NVVM→ivcore LLVM 22 全静态链（`libdynamiccompile` 81MB/23k 导出）。
2. **SHMEM 已成国产标配且血统单一**：海光 dushmem 与沐曦 mxshmem 均为 NVSHMEM 架构复刻（bootstrap 插件 + IBGDA/IBRC 传输 + device bitcode），差异在海光建于 CUDA 兼容层之上、沐曦建于 `/dev/mxcd` 对称内存 IOCTL 之上。
3. **框架适配层两种哲学**：沐曦/海光走**官方 vLLM 分叉镜像**（版本号进 tag）；天数走**上游 vLLM + Python 猴子补丁包**（`vllm_iluvatar`，Triton→ixtral/xformers→ixformer 源码级改名）；昆仑芯走**飞桨原生**。
4. **跨厂商通信框架三国杀**：UCCL/KCCL（dlopen 四栈适配）、FlagCX（NCCL 内核 + 插件适配 MUSA/HCCL/CNCL，含 NIXL 后端）、BKCL 自研环形——三者在"NCCL API 形状"上收敛，差异在插件边界（dlopen 符号 vs 源码插件 vs 飞桨内置）。

---

## 6. 第十轮增补（2026-12-06）：通信库血统补全——摩尔线程 MCCL 与昇腾 HCCL
| 库 | 版本 | 血统判定 | 证据 |
|---|---|---|---|
| **摩尔线程 `libmccl.so.2.30.4`**（85MB，T=67；SDK 包名 `mccl-s5000`=2.4.0） | 自报 `MCCL version 2.30.4pre` | **NCCL 2.30 源码 fork + 机械改名（与天数 ixccl 同模式）** | `mccl.h`：`MCCL_MAJOR 2 / MCCL_MINOR 30 / MCCL_PATCH 4`，`MCCL_VERSION(X,Y,Z)` 宏含 NCCL 特有的 `(X) <= 2 && (Y) <= 8` 分支；串 `"MCCL version %s compiled with MUSA MUSA_MAJOR.MUSA_MINOR"`（NCCL "compiled with CUDA" 模板）、`MCCL_MNMTL_ENABLE`（= NCCL NVLS/NXLS 多播对应物 "MNMTL"，IMEX 通道 `/dev/moore threads-caps-imex-channels`——`nvidia` 被整体替换为 `moore threads` 的改名痕迹）、`/var/run/moore threads-topologyd/virtualTopology.xml`；编译器同 SDK clang 14 fork + `GCC: (Moore Threads) 11.5.0` |
| **昇腾 `libhccl.so`/`libhccl_v2.so`/`libhcomm.so`** | CANN 9.2.2 | **自研 C++ API**（非 NCCL fork）：`libhccl.so` T=3,237 中 3,180 个为 mangled，`libhccl_compat.so` 另给 204 个 C ABI 入口；`libhcomm.so` 7,010 导出为底层通信原语层 | `work/L2-l3/ascend-cann-inventory.txt` |
重名提示："MCCL"是两家厂商各自的重名库——沐曦 2.16.5（NCCL→RCCL→MSCCL）与摩尔线程 2.30.4（NCCL 2.30 fork）无亲缘关系；`mcclras` 亦为两家重名工具（沐曦侧 `/opt/maca/bin/mcclras` 用途未分析；MUSA SDK 侧经 strings 实证为 "MCCL RAS client version 2.30.4pre"）。

至此五家国产通信库血统三分型定型：**NCCL 源码 fork 型**（天数 ixccl 2.28.9、摩尔线程 MCCL 2.30.4）/ **多级继承型**（沐曦 MCCL 2.16.5 = NCCL→RCCL→MSCCL）/ **自研型**（海光 RCCL 内建 + du\* 数据面、昆仑芯 BKCL、昇腾 HCCL）。昇腾生态：`opp` 9.2.2（`ascend910_93`/`ascend910b` 内核 20,734 文件）、图编译栈含 `libtvm.so`/`libge_compiler`/`atc`；寒武纪仅开源面（`mlu-ops` 82 个 BANG C kernel 源、`torch_mlu`），SDK/驱动二进制无样本。
