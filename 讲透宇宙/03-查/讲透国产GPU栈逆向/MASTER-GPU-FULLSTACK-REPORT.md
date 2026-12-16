# 国产厂商 × NVIDIA 全软硬件栈逆向总报告（MASTER）

> 战役：第九轮（2026-12-04）· 工作区 `/usr-data/data1/reverse/cuda-stack/` · 任务书 `TASK-fullstack.md`
> 分层子报告：`L0-HW-FIRMWARE-REPORT.md`（硬件/PCIe/固件）· `L1-KERNEL-DRIVER-REPORT.md`（内核驱动/IOCTL）· `L2-L3-RUNTIME-COMPILER-REPORT.md`（用户态驱动/运行时/编译器）· `L4-MATH-COMMS-FRAMEWORK-REPORT.md`（数学库/SHMEM/通信/框架）
> 前序：第一~七轮 NVIDIA 栈（fatbin/libcuda/PTX-JIT/devcode/TileIR/SASS 六代）+ 国产 fatbin 容器三模式；第八轮四家通信库血统链 + UCCL 反哺。
> 方法：全程只读采集（`lspci/modinfo/nm/readelf/strings/objdump/*smi`）+ 节点样本拷贝本地分析 + 工具链 `rea v7.0.0` / `craft-anything-cli 0.7.0` / Ghidra 12.2 / 自研解析器；所有结论带证据锚，未验证项显式标注。

---

## 0. 一页结论（执行摘要）

1. **覆盖面**：11 家厂商（8 家有硬件/内核驱动面 + 第十轮纯用户态 3 家：昇腾 CANN 用户态、寒武纪仅开源面、壁仞无样本）、5 台主机（本机 greatwall-pc + node13/14/16/18）、6 套真实内核驱动、**7 套完整用户态工具链**（第十轮 + 摩尔线程 MUSA SDK 5.2.0、昇腾 CANN 9.2.2）、≥10 套麒麟 OS 自带国产 GPU 图形/计算用户态栈。
2. **硬件血统三分**（由 PCIe 配置空间直接读出）：
   - **AMD/RTG 三 BAR 派**：海光 DCU（64G VRAM + 2M Doorbell + 512K MMIO + ATS/PRI/PASID）与沐曦 MetaX（64G + 8M + 1M）；
   - **NVIDIA 控制优先派**：Ada→Blackwell 把 BAR0 MMIO 从 16M 扩到 64M、MSI 1 向量→MSI-X 9 向量、首次在消费卡开启 PCIe AtomicOps，SR-IOV 硬件锁 1 VF；
   - **云化/极简派**：摩尔线程 `1ed5:0327` 48 VF SR-IOV 全开（VF DID `03aa`）；天数 BI-V150 仅双 BAR（32G + 256K）单板双芯。
   - 三家国产大算力卡（沐曦/天数/摩尔）共享同源 PCIe Vendor Cap `ID=0002 Rev=4 Len=100` → 第三方 PCIe 硬核 IP 同源（UNVERIFIED 推断）。
3. **固件层**：NVIDIA 590.48.01 GSP = 明文 RV64 ELF `.fwimage`（73MB）+ 10 个 4KB 逐架构签名节（`gb20x/gb20y/gb10x/gb10y/gh100/ad10x/ga10x` + CC 变体），**`gb10y`/`gb20y` 为本版本首见新代号**；海光 VBIOS = AMD PSP 目录表同构（`$PSP`@0x2000，六代 ZF→ZD→KM→YY→NMZ→BW3000 路线图）+ MEC/RLC/SDMA/SMC 微码 + ASIC 分阶段镜像 + HSW PCIe Switch 固件；沐曦片上 **RISC-V 系统控制核**（`GLB_RISCV_APBCLK`）+ SMP×2/CCX×3/VR×2/MCU 固件树；天数 6 枚微码（CP/DCPU/VDEC/VENC，含智铠 zk100）；昆仑芯 KL1/KL2 MCU + 无驱动 FOTA；景嘉微 256KB Option ROM。
4. **内核驱动三派**：① 自研字符设备 + 闭源核（NVIDIA 17MB `nv-kernel.o_binary` + GSP-RM + 84 UVM IOCTL；天数 11.6MB `itr_kernel.o_binary` 零 DRM + KVM/MDEV vGPU + 50+ `AIP_*` IOCTL + IOMMU SVA/IOPF）；② AMD rock-dkms 演化（海光 `hycu.ko` 133MB 全 DWARF + 29 PCI DID 三代 + CRIU + `/dev/mkfd` + 国密 SM2/SM4；沐曦 `metax.ko` 85 PCI DID + C600/C600U 新代 + DNOC 邮箱 + `/dev/mxcd` + 内核 SHMEM/MetaLink + 国密 SM2/SM4）；③ VeriSilicon/Vivante IP + DRM（景嘉微双层混淆 Galcore；凌久微 VPU/VCMD）。
5. **用户态/编译器光谱**：天数 CUDA Driver API 469/695 同名克隆（LLVM 22 + NVVM→ivcore，`libdynamiccompile` 81MB/23k 导出，cuBLAS 同名再实现）> 海光 523 `cu*` shim 版本冻结 560.35.03（hipamd fork `libgalaxyhip` + clang 17 内网 fork + `dccturing` SASS 往返）> 沐曦 `cu*→mc*` 1:1（Clang 19 + MLIR，HSA 属性模型，104 AP×4 PEU/wavefront 64；xcore LLVM 后端=AMDGPU fork，分发=三架构 AOT ELF 69% + bitcode 31%）> 昆仑芯全自研 `xpu*` 57 导出（SINGLE/CLUSTER 双执行模型 + CCIX + cgroup HBM 配额 + 裸寄存器 API，clang 10.0.1）；**第十轮补**：摩尔线程 `musa*` 运行时 API（`musa→cuda` 改名后 299/352 与 cudart 同名，mcc = Clang 14 fork，JSON 数据表映射）与昇腾 CANN 9.2.2（自研 ACL/HCCL C++ API，GE + TVM 图编译）。
6. **L4 生态**：SHMEM 已成国产标配且血统单一（海光 dushmem 1475 T / 沐曦 mxshmem 1072 T，皆 NVSHMEM 架构复刻）；BKCL 自研环形（非 NCCL fork）；昇腾 HCCL 自研 C++；**摩尔线程 MCCL 2.30.4 = NCCL 2.30 源码 fork**（L4 §6）；框架适配两哲学（官方 vLLM 分叉镜像 vs 天数上游 vLLM + Python 猴子补丁 `vllm_iluvatar`：Triton→ixtral、xformers→ixformer）；跨厂商通信框架三国杀（UCCL/KCCL dlopen 派、FlagCX NCCL 内核+插件派、BKCL 飞桨内置）。
7. **工具链增量**：`rea v7.0.0` 新 `inspect-gpu-code-objects` 对 CUDA fatbin / ClangOffloadBundle v6 全中，**对沐曦 v7 bitcode 与天数自研 magic 容器两眼一抹黑**（自研 `tools/fatbin_parser.py`/`tilebc_parser.py` 仍为主力）；`craft-anything-cli` aarch64 伪 C 可直接读 CoreX `cuInit`（`cixdrvInit` + CUPTI 风格 tools callback）。

---

## 1. 全栈矩阵（厂商 × 层）

| 层 | NVIDIA | 海光 DCU | 沐曦 MetaX | 天数 CoreX | 昆仑芯 XPU | 摩尔线程 | 景嘉微 | 凌久微 |
|---|---|---|---|---|---|---|---|---|
| **L0 硬件** | 5090D GB202 `10de:2b87` / 4090 AD102 `10de:2684` | K100_AI KONGMING `1d94:6210` 120CU | C500/N260 **同芯 MXC500** `9999:4001/4083` 104AP | BI-V150 `1e3e:0003` 双芯板 | `1d22:*`（SDK 在，无卡） | `1ed5:0327` 64GB Gen5 48VF | JM9100 `0731:9100` | `0709:0201..0301` |
| **L0 固件** | GSP RV64 ELF 73MB + 10 签名节 | `$PSP` VBIOS 六代 + MEC/RLC/SDMA/SMC + HSW | RISC-V SMP/CCX 固件树 + BIOS 1.37 | 6 枚微码 + VBIOS 2.0.0 | MCU/SBL≥18/OTP | 2MB ROM（未解） | 256KB ROM | — |
| **L1 内核** | `nvidia.ko`+UVM+闭源 17MB | `hycu.ko` 133MB DWARF + `hsw`/`hy-extra` | `metax.ko` 3.4MB `/dev/mxcd` | `iluvatar.ko` misc + 闭源 11.6MB | `kunlun` + `/dev/xpu%d` | 无驱动（仅硬件） | `jmgpu.ko` 双层混淆 | `ljmcore.ko` VeriSilicon |
| **L2 UMD** | `libcuda` 695 cu* | shim 523 cu*→`libgalaxyhip` 770 | `libmcruntime` 890 mc* + `libmxsml` | `libcuda` 469 cu* + `libixml` | `libxpurt` 57 xpu* | MUSA 用户态（本机 MT.icd） | `mwv207` OpenCL3 + JMIR | `libLjmicroOpenCL30` |
| **L3 编译器** | nvcc/nvrtc/ptxas/TileIR | clang 17 + hyptxas + dccturing | mxcc (Clang 19+MLIR；xcore=AMDGPU fork，AOT 69%+bc 31% 双轨) | clang-22 + NVVM→ivcore | XPU CC (clang 10.0.1) | **mcc = Clang 14 fork + libmtrtc + musify-text（SDK 5.2.0，第十轮）** | libSPIRV_jm→JMIR | — |
| **L4 生态** | NCCL/NVSHMEM/cuDNN 9/NGC | RCCL 2.22.3 + dushmem + MIOpen/hipdnn + vllm_dtk | MCCL 2.16.5 + mxshmem + mcdnn/mcFlashAttn + vllm-metax | ixccl 2.28.9 + cuBLAS 克隆 + vllm_iluvatar | BKCL 自研 + libxpuapi + 飞桨 | **MCCL 2.30.4（NCCL 2.30 fork）+ muBLAS/muDNN 8 库/muPP 12 库** + FlagCX MUSA 插件 | — | — |

> 第十轮新增三家（矩阵未加列，以 L2-L3 §5–§5.6 为准）：**昇腾** CANN 9.2.2 用户态（HCCL 自研 C++、GE+TVM 图编译、opp 20,734 内核；内核驱动/固件需企业账号）；**寒武纪** 仅开源面（`mlu-ops` 82 个 BANG C kernel 源、`torch_mlu`）；**壁仞** 无样本。

---

## 2. 十大交叉洞察

1. **"CUDA 兼容"的四种实现深度**（第四档 = 摩尔线程的 JSON 数据表映射 + `musify-text` 自动迁移，见 §8-3）：天数 = 源码级克隆（符号名/SONAME/库版本号全照抄，`libcublas.so.10.2.3.254`）；海光 = 二进制 shim（`libcuda.so.560.35.03` 523 导出 → HIP，年度零漂移）；沐曦 = 改名映射（`cu*→mc*`，`cu-bridge` 733 符号）。麒麟 AIOS/KCCL 要同时伺候三种"CUDA"，dlopen 探测面设计必须区分（第八轮 UCCL `UCCL_CAP_DU_FASTPATH` 经验的推广）。
2. **国密已下沉到内核 IOCTL**：海光 `kfd_ioctl_get_sm2_pub_key/get_sm4_key/mp_install_sm4_key` 与沐曦 `mxcd_ioctl_get_sm2_pub_key/memcpy_sm4_decrypt`——两家在**计算驱动层**内联 SM4 解密拷贝，与 NVIDIA SPDM+CC GSP-RM 形成中美双轨；这对麒麟做整机密态方案是可直接复用的内核能力。
3. **RISC-V 成为国产 GPU 片上管理核的共同选择**（沐曦 `GLB_RISCV_APBCLK`、昆仑芯 MCU），NVIDIA GSP 亦为 RV64——固件架构收敛但各家私有。
4. **海光 `hycu.ko` 133MB 带 DWARF 未 strip** = 国产内核驱动中可调试性最高；沐曦/天数预编译 `.ko` 无调试节；NVIDIA 闭源核符号保留。
5. **PCIe DID 路线图即产品路线图**：海光 29 DID（6210 K100→63xx K200/DCU-3G→64xx BW3000）、沐曦 85 DID（4001 C500→41xx→42xx 新代 + 符号 C600/C600U）、天数 17 DID（含 Xilinx `10EE:8028/9028` 流片前原型 ID 化石）、景嘉微 13 DID（JM9100→JM9300 + HAPS/FPGA ID）。
6. **SR-IOV 虚拟化鸿沟**：摩尔线程 48 VF 硬件全开 vs NVIDIA 消费卡锁 1 VF vs 天数无 SR-IOV 但内核内置 KVM/MDEV vGPU（`vgpu_kvm.c` + `AIP_IXSMI_VGPU`）。
7. **IOMMU 高级特性只有两家落地**：海光（ATS/PRI/PASID 硬件能力）与天数（`iommu_dev_enable_feature(IOMMU_DEV_FEAT_IOPF)` + SVA bind）——这是 GPU SVM/P2P DMA 安全隔离的硬件前提。
8. **设备分发的"双轨税"**：沐曦 `.mc_fatbin` = 三架构 AOT ELF（614MB，69%）+ bitcode（274MB，31%）双轨（**第九轮续勘误**：此前"bitcode-JIT 单轨"系只看了 `--list` 的首个 bundle；bc 三架构同一份 IR、triple 不含架构），`libmcblasLt` 1.5GB / `libmcFlashAttn` 1.4GB 的体积来自三架构 AOT 冗余 + bc 兜底；海光五架构 AOT（`.hip_fatbin` 172MB）零运行时编译器依赖；天数 AOT fatbin + `libdynamiccompile` 兜底；NVIDIA wheel 亦带 `device.bc`——**双轨是全行业惯例，差异只在比例**。
9. **工具链完整度反超点**：海光 `dccturing`（SASS 反汇编→重编译）、海光 CRIU GPU 检查点（`hyckptd`+`kfd_ioctl_criu`）、昆仑芯 cgroup 级 HBM/主存配额 API 与裸寄存器 `xpu_rr/rw`、天数 `ixsan/ixgdb/ixkn-cli`——均为 NVIDIA 公开工具链没有或不开放的能力。
10. **麒麟 OS 已是国产 GPU 用户态"活化石层"**：本机一套 `/usr/lib/aarch64-linux-gnu/dri/` 覆盖 musa/xdxgpu/innogpu/arise/jari/rxview/genbu/loongson/icube/jmgpu/ljm + 10 个 OpenCL ICD（含 Imagination `libPVROCL.so` 双品牌）——OS 厂商视角的"多厂商 GPU 适配矩阵"本身就是最大的逆向成果库。

---

## 3. 对麒麟 / UCCL / KCCL 的可执行建议（反哺清单）

1. **UCCL/KCCL 探测层**：昆仑芯走 `bkcl_init_rank`（C++ mangled，`dlsym` 须用 `_Z15bkcl_init_rankPPviiPK12BKCLUniqueId` 原名）+ `/dev/xpuctrl` 存在性；摩尔线程走 FlagCX `musa_*` 插件 + `libOpenCL_MUSA.so`；海光 `/dev/mkfd` 与 `/dev/kfd` 并存时优先 `mkfd`。
2. **CET/安全启动**：NVIDIA wheel 无 ENDBR 已钉（第八轮）；国产 `.ko` 均带 PKCS#7 签名（`ljmcore.ko` 为麒麟内核签名密钥），DKMS 重编译需进 MOK/内核签名链。
3. **SM4 路径**：若做密态推理，海光/沐曦可走内核 `SM4` 解密 IOCTL 直通显存，无需用户态解密再拷贝。
4. **vGPU**：天数 `AIP_IXSMI_VGPU`+KVM/MDEV 已可用于麒麟虚拟化产品线；摩尔线程 48 VF 需等其内核驱动；NVIDIA 消费卡 SR-IOV 锁死不可用。
5. **SHMEM 互操作**：dushmem（建于 CUDA shim）/mxshmem（建于 `/dev/mxcd`）/NVSHMEM 三者 bootstrap 协议同构（`bootstrap_uid`），跨厂 SHMEM 域可复用 FlagCX/NIXL 思路。

---

## 4. 遗留与后续（诚实清单）

| 项 | 状态 | 说明 |
|---|---|---|
| 摩尔线程 | **计算栈用户态 ✅ / 内核驱动 ✗** | 第十轮从官方 `registry.mthreads.com/mcconline/musa_sdk:5.2.0-devel` 匿名解包全套 SDK（`mcc`=clang 14 fork、musart/muBLAS/muDNN 8 库/muFFT/muPP 12 库/MCCL 2.30.4、JSON 映射表）+ 本机麒麟 `musa` 包（图形/Vulkan/OpenCL/Xorg/VPU 编解码）+ `torch_musa` 开源仓；**仍缺** `mtgpu.ko` 与用户态驱动库（随宿主驱动包分发，无匿名渠道）、节点 16 真卡 2MB Expansion ROM |
| 昆仑芯真卡 L0 数据 | 无卡 | 节点 13 仅 SDK+镜像；ioctl 命令表见 L2-L3 §4.3（`libxpurt` capstone 对齐）；`defs.h` 曝光全型号枚举（K100/K200/R200/R300/R420/RG800/RM80 + SR-IOV PF/VF 1/2/4 切分 + **KL3 新型号**） |
| 景嘉微 JMIR / Vivante 指令集 | 仅容器层 | `libSPIRV_jm` 的 `jmgpu_spirv_to_jmir.c` 已定位，未反编译 |
| 天数 `itr_kernel.o_binary` 11.6MB 深挖 | **符号级完成** | 58+2+10 个 IOCTL 处理函数、ops 表族、开源壳精确匹配分派（L1 §4.2）；闭源核自带 DWARF，反编译级未开 |
| 沐曦 `.mc_fatbin` 全量 + bitcode 反汇编 | **✅ 已解** | 532 bundle 全量索引 + 最大 bundle `llvm-dis` 49MB IR（`llvm.mxc.*` intrinsic 族、`metaxgpu_*` 属性族 = AMDGPU 后端 fork），并勘误"AOT+bc 双轨"（L2-L3 §4.2） |
| 海光 `hycu.ko` 133MB DWARF | **✅ 已解** | 49 个 KFD args 结构体 + mkfd 管理面 11 结构体字段级直出（L1 §4.1）；Ghidra 反编译未开（DWARF 已够） |
| 昇腾 | **计算栈用户态 ✅ / 内核驱动 ✗** | 第十轮从 Ascend Hub 匿名解包 `ascendhub/cann:9.2.2-a3`（CANN 9.2.2：HCCL 自研 C++、GE 图引擎、TVM、opp 20,734 内核、TSD 客户端）；**仍缺**宿主驱动包（`davinci` 内核模块与固件，需企业账号） |
| 寒武纪 / 壁仞 | 寒武纪 **仅开源面**（无二进制样本）/ 壁仞 **无样本** | 寒武纪无匿名容器（developer.cambricon.com 504），已取 `mlu-ops`（82 个 BANG C kernel 源）与 `torch_mlu`；壁仞无任何公开渠道（developer.birentech.com 403） |
| Blackwell 新节组 `.nv.capmerc.text.*`/`.nv.merc.*`（sm_100+） | **✅ 定性（第十一轮 12-07）** | Capsule Mercury：架构中立的变长编码流（sm_100/110/120 样本逐字节相同）＋平行 `.nv.merc.*` 元数据命名空间，驱动加载期重建最终 SASS（外部 S1/S2 已回源，与本地结构实测逐条相容）；**编码格式仍 UNVERIFIED**（L2-L3 §6，证据 `work/sm103/capmerc/`） |
| ewokos `cubin.c`/`qmd.c` 主机 oracle 对拍 libnccl 104 cubin | **待用户授权** | 权限分类器要求显式授权编译运行外部仓代码；工具规格已备（EWOKOS-ASSESS §4-A1） |

---

## 5. 证据与工具索引

- 原始采集：`work/L0-hw/*.txt`、`work/L1-kmd/*.txt`、`work/tools-verify/*`
- 工具：`/home/lwz/.cache/rea-work/scripts/rea.mjs`（rea 7.0.0，需 Node 24.22.1）、`/home/lwz/.cache/craft-anything-target/release/craft-anything-cli`（0.7.0，`--deep`）、`tools/xdis.py`、`tools/fatbin_parser.py`
- 构建坑钉版：见 `PROGRESS.md` 第九轮 Phase 0 节

---

## 6. 独立抽验记录（生成/评估分离）

- **第一轮**（councillor 子代理，仅凭落盘证据）：16 条硬结论 → 7 好 / 1 坏 / 8 不可验。坏项=`NV_ESC_*` 14 个的文件归属（实为 `nv-ioctl-numbers.h` 12 + `nv-ioctl-numa.h` 2）；不可验全部源于"证据只在主会话上下文、未落盘"（MR-1.1 违例）。
- **整改**：补落盘 `work/L0-hw/{node13-gsp-verify,node14-mxsmi-verify,node18-hygon-verify}.txt`、`work/L1-kmd/{nv-ioctl-verify,hygon-kmd-verify,corex-driver-verify}.txt`（含 `readelf -SW` GSP 全节表、`$PSP` 四代目录 dump、hy-smi 固件版本、hycu/metax `nm` 精确符号与地址、ix-driver `firmware/` md5 + `aip_ioctl_nr.h` 关键行、`itr_kernel.o_binary` 精确字节数 11,615,384）；修正 4 份报告共 9 处（NV_ESC 归属、`hyuds`/`hswuds` 两模块符号区分、`itr_kernel.o_binary` 字节数、metax alias 85、锚点行号 ×3、N260 功耗墙来源）。
- **新增发现（整改中顺带）**：`mkfd_ioctl_create_hyuds_conn@0xd32a0`（mkfd 侧 UDS 入口）；`AIP_IOCTL` 枚举实到 232（`AIP_DEBUG_IMAGE_*` 204~213 可直接读写 JPU 寄存器/Huffman 表）+ 第二枚举 `ITR_CTL_IOCTL`（`ITRCTL_MEMLINK_{FILL,GET}_PFN_LIST`、`ITRCTL_XID_OCCUR`），头注明示"ioctl num cannot exceed 255"。
- **第二轮复审**：见 PROGRESS.md 第九轮收官节。
- **第二轮复审**（councillor）：清单 10/10 VERIFIED、一致性扫描零残留；另揪出 7 处清单外残留，已全部整改：① ix-driver `.run` 双 md5 口径（整文件 `854af4c1…` vs Makeself 头部归档 md5 `d2d70ecc…`，均已落盘并注明）② C500（node13，`DFICLK 1800MHz`/`350W`）与 N260（node14，`DFICLK 1600MHz`/`225W`）时钟树采样对象分清 ③ `nv-kernel.o_binary` 精确 17,481,944 B / 16,358 符号 ④ `.fwversion` 节经 `readelf -x` 解出 ASCII **`590.48.01`**（与驱动版本号逐字相同，`work/L0-hw/node13-gsp-verify.txt`）。
- **证据文件说明**：`work/L1-kmd/nv-ioctl-verify.txt` 与 `work/L0-hw/node13-gsp-verify.txt` 互为副本；`work/L1-kmd/hygon-kmd-verify.txt` 与 `work/L0-hw/node18-hygon-verify.txt` 互为副本（跨阶段各引用一份，内容相同）。

---

## 7. 续挖增补（2026-12-04 午后，遗留清单四项深挖）

> 本节全部结论的原始证据：`work/L1-kmd/hycu-kfd-ioctl-args-dwarf.txt`(+`.tsv`)、`hycu-mkfd-ioctl-args-dwarf.txt`、`itr-kernel-dispatch.txt`、`work/L2-l3/{musa-local-userspace,metax-xcore1600-bigbundle,metax-xcore1600-elf-ir-sample,xpu-defs-ioctl}.txt`、`mccl-bundles-index.tsv`、`mccl-per-target-totals.txt`、`mccl-bundle-v7-layout.txt`、`xpu-ioctl-{table.tsv,decode.md,map.txt}`、`samples/kunlunxin/{defs.h,version.h,MANIFEST.md}`、`work/L1-kmd/hycu-kfd-declfile.txt`。

1. **海光内核接口 = KFD 数据面 + MKFD 管理面双节点**（`/dev/kfd` + `/dev/mkfd`）：MKFD 24 个处理器承担 vGPU（`create_vgpu` = CU 掩码 + VRAM 限额 + 分组）、寄存器操作（`regs_op` 经 SE/SH/instance bank 或 ME/pipe/queue ring 寻址）、固件安全命令透传（`security_cmd` request/response + `fw_err`）、调度策略与复位。硬件层级词汇表 = AMD GCN（SE/SH/CU、ME/pipe/queue、VMID）。国密 SM2/SM4 结构体字段级直出：`{key_addr u64, key_len u32, gpu_id u32}` 与成对 `{enc,dec}_key_{cipher,handle}`。海光私有块位于改造版 `kfd_ioctl.h` 的 L1664–L1870（构建路径 `rock-6.4.0-V1.7.0.20260810/build/gpgpu.x-0/include/uapi/linux/kfd_ioctl.h`）。
2. **天数闭源核的 IOCTL 面 = 70 个处理函数**（58 `itr_ioctl_*` + 2 `itr_sub_ioctl_tool_*` + 10 `itrlink_ioctl_*` IXLink 互联），开源壳做 `cmd` 整字精确匹配（UMD/KMD 兼容性硬校验）；引擎 ops 表族显示三引擎域（`mr`/`qs`/`cq`）× {DCPU 微控包, CP 命令处理器, 多级页表 L0/LX/L3, P2P 三路径 PCIe/IXLink/板载 switch}。
3. **沐曦 xcore = AMDGPU 后端 fork**：`llvm.mxc.{barrier,sethwreg,gethwreg,thread.id.x,block.id.x,dispatch,wb.l2,inv.l2,arrive,cvt.pk.*f8*}` ↔ `llvm.amdgcn.*`；属性 `metaxgpu_kernel`/`metaxgpu-max-block-size`/`metaxgpu-implicitarg-num-bytes`/`metaxgpu-bsm-direct-address` ↔ `amdgpu_*`；代码对象 `.note` owner "MetaX" type 0x30 MessagePack（HSA v4 元数据同型）；`e_machine=0xfd`、ET_DYN、内核单参数 `fcinfo`（`fcBuffer` 264 B，`addrspace(4)`）；**FP8（`__maca_fp8_e4m3/e5m2`）转换内建 ≈2.3 万次调用**。
4. **沐曦分发模式勘误**：`.mc_fatbin` = 532 个 ClangOffloadBundle v7（各 7 成员）串接；AOT ELF 占 69%、bitcode 占 31%（口径：node13 867MB `libmccl.so`，`.mc_fatbin` 896,778,397 B；第八轮样本为 node14 815MB/803MB，两样本不可混引）；bc 成员三架构同一份 IR（triple `mxc-metax-macahca` 不含架构）→ "AOT 为主 + bc 兜底"，与 NV wheel（`device.bc`）同构。**"bitcode-JIT 单轨"结论作废**（第八轮 §容器层 + PROGRESS 相应段落）。
5. **摩尔线程 MUSA 图形/OpenCL 栈 = Imagination PowerVR Rogue DDK 血统**（`libsrv_um` 的 `BridgeRGX*`、`libusc` 的 `compiler/usc/volcanic/backend`、`libufwriter` 内嵌 LLVM/Clang、`librogue2d_api`）+ Mesa GL；节点 16 真卡无驱动绑定，内核侧仍空。
6. **昆仑芯型号路线图**（SDK `defs.h` 枚举）：K100/K200 → R100/R200/R200-8F/8FS/R300/R420 → RG800/RG800-PRO/RM80，R200/R300/R200-8F/8FS/RG800/RG800-PRO 均带 SR-IOV PF + VF 一分一/二/三（`*_SRIOV_VF_ONE_OF_{ONE,TWO,THREE}`，`defs.h:180-223`；如 `R300-VF-32G/16G/10G`、`R200-VF-16G/8G/5G`）+ **`KL3` 新型号已入枚举**；ioctl 命令表见 L2-L3 §4.3。

### 7.1 方法论增补
- **DWARF 是国产内核驱动最被低估的金矿**：海光 `hycu.ko`（133MB）与天数 `itr_kernel.o_binary`（11.6MB）都带完整 DWARF，`llvm-dwarfdump --name=<struct> -c` 按名索引 2.8s/次即可机器读出 ABI（本机 gdb 读 133MB DWARF 会 core dump，用 llvm-dwarfdump 10）。
- **`clang-offload-bundler --list` 只读首个 bundle**：多 TU 串接的 `.mc_fatbin` 必须自解析（v7 条目头 24B、ID 无对齐、全零条目=表尾），否则得出"只有 bitcode"的错误结论——第八轮勘误即此坑。
- **远程 python 解析器的三条命**：①`bytes.find` 循环本身 O(n)，但对 payload 内伪 magic 的头字段不做上界校验 → `n` 为垃圾值时列表爆炸（本轮两个 python 各吃 ~600GB，按 PID 清掉）；②禁用 `python -c` 嵌套引号，写临时文件；③`ulimit -v` 兜底。
- **第三轮复审**（councillor，针对 §7 续挖增补，12 条）：核心结论全部站得住（KFD/MKFD 双面结构、Iluvatar 整字匹配分派、沐曦 AOT+bc 双轨、XPU ioctl 编码与 43 调用点表）；另给出 20 处修正——归因类（`BridgeRGX*` 串的库归属与证据缺口、`Couldn't disconnect`/`MemHeap:USC_CODE` 实在 `libOpenCL_MUSA`、最大处理函数为 `itr_ioctl_tool_real_dev_query` 11,982 B、`ring_ops` 104 B vs `codec_ops` 56 B、11 个查无 DIE 的结构体归因改为"原因未验证"）、行号类（`defs.h` 枚举 158–216、`ttrace_stop` L1806、mkfd decl_line 36–328）、证据缺口（kfd 侧 `DW_AT_decl_file`、per-target 合计、`MT.icd` 清单、bundle 条目头 hex → 已补 `hycu-kfd-declfile.txt`/`mccl-per-target-totals.txt`/`mccl-bundle-v7-layout.txt`/MUSA Supplementary 段）、残留类（metax-REPORT 正文两处与 PROGRESS 一处未标注的 JIT 表述、MASTER 的 `BridgeRGX`/`1/2/4 切分`/证据路径）→ **20/20 已按建议原句改写**。
- **口径说明**：69%/31% 来自 node13 867MB `libmccl.so`（`.mc_fatbin` 896,778,397 B）；第八轮样本为 node14 815MB（803MB），两样本不可混引。

---

## 8. 第十轮增补（2026-12-06 晚，用户令"找相应的容器 + 结合 ewokos 详解 + 继续完成所有"）

> 证据：`work/L2-l3/{registry-survey,musa-kylin-pkg,musa-sdk-libs,ascend-cann-inventory,cambricon-musa-oss-inventory}.txt`、`work/EWOKOS-XCHECK/cubin-abiver-flags.tsv`、`samples/{musa,ascend,kunlunxin}/`、`reports/EWOKOS-ASSESS.md`。

1. **"无样本"的三家补齐两家半**（全程匿名、只读、未在节点上装任何东西）：
   - **摩尔线程**：官方仓 `registry.mthreads.com/mcconline/*` 可匿名 pull（SDK 三层镜像 5.2.0 / PyTorch 37 tag / TrainingSuite 含 `_hygon` 变体）。解包 devel 镜像（6,469 / 73,339 均为 MANIFEST 的 `extracted_files` **条目数**，含目录；各层文件计数之和 5,981 / 64,985）得完整 SDK：**编译器 `mcc` = Clang 14 fork（内网仓 `sw/mtcc.git`）+ GCC 11.5 fork**；`libmusart` 352 导出中 299 个与 cudart 12.9 改名同名；**CUDA→MUSA 映射层是数据驱动 JSON 表**（`tools/general.json` ≈3 万条、`ccl-naming.json`/`dnn-naming.json`）；muDNN 拆 8 库（`libmudnn_xmma` 2.03GB/27,977 导出）；**MCCL 2.30.4 = NCCL 2.30 源码 fork + 机械改名**（连 `nvidia→moore threads` 的设备路径替换痕迹都在）。本机麒麟 `musa` 包补齐图形侧（Vulkan ICD/OpenCL/Mesa DRI/Xorg/GBM/`mthreads-gmi`+`mtml`、2.7.1 新增 Intel-MediaSDK 式编解码栈）。内核驱动 `mtgpu.ko` 仍无渠道。
   - **昇腾**：Ascend Hub `ascendhub/cann` 700 tag 可匿名列；解包 `9.2.2-a3` 得 CANN 9.2.2 全套用户态（`innerversion=V100R001C12SPC003B201`）：HCCL 自研 C++（`libhccl`/`libhccl_v2`/`libhcomm`）、GE 图引擎 + `libtvm.so` + `atc`、opp 内核 `ascend910_93`/`ascend910b` 20,734 文件、`libtsdclient`/`libascend_hal`/`libruntime_v200`。宿主驱动包仍需企业账号。
   - **寒武纪**：无匿名容器（开发者社区登录墙），取开源面 `mlu-ops`（82 个 BANG C `.mlu` kernel：`__nram__`/`__wram__`/`__bang_*`/`__memcpy`）与 `torch_mlu`；**壁仞**：零公开渠道。
2. **国产通信库血统三分型定型**（L4 §6）：NCCL 源码 fork 型（天数 ixccl 2.28.9、**摩尔线程 MCCL 2.30.4**）/ 多级继承型（沐曦 MCCL 2.16.5）/ 自研型（海光 RCCL+du\*、昆仑芯 BKCL、**昇腾 HCCL**）。
3. **CUDA 兼容"第四档"证据**：映射层从 CoreX 的编译期宏头、MetaX 的 `cu-bridge` 二进制符号表，到 **摩尔线程的 JSON 数据表 + `musify-text` 自动迁移工具**——数据驱动程度最高；ewokos KUDA（`cu*→ku*` 源码改名 + 核心/BSP 虚表 + CPU 参照）则是"最小实现"的极限样本（核心 ≈4K 行）。
4. **ewokos 评估**（`reports/EWOKOS-ASSESS.md`）：从零手写的微内核 OS（内核 3.3 万行；13 个机器移植），**无 Linux 内核驱动的用户态 GPU 栈**（VideoCore VI/VII、Adreno 690、NVIDIA GA10B）+ GLES2/Vulkan/OpenCL/KUDA；板级实测 Adreno 690 跑 Llama-3.2-1B Q4_K_M ≈50 tok/s；**无 Linux 点亮 Ampere（Orin Nano）**（ACR-GSP HS → PMU RTOS FBQ RPC → FECS/GPCCS → golden ctx → QMD v3.0 发射真 sm_87 cubin），Apache-2.0。**能用上**（A 档）：`cubin.c`/`fatbin.c` 佐证我们第一至四轮的 fatbin/cubin 布局并补上 `.nv.info` 属性语义与 **EI_ABIVERSION 8 = sm 字段挪到 e_flags[15:8]**（本工作区 7 个 cubin 实证成立）；cbank0 运行时头部布局在本工作区 SASS dump 上逐项印证；QMD v3.0 + NVK 最小 compute 方法序列补上"launch 描述符"层；GA10B 交接文档是解读 NVIDIA Falcon/PMU/ACR 与 `nv-kernel.o_binary` 的最佳公开导读。**用不上**（C 档）：产品 OS、固件再分发、Orin SASS 覆盖面。**B 档可借鉴**：KUDA 核心/BSP/CPU 参照结构用于 KCCL/UCCL 的 kernel 级 CI 夹具；"GLSL compute → 厂商编译器 → CUDA 形态算子"给无原生工具链的国产 GPU（景嘉微/凌久微）做 CUDA 门面；其"已测/源码/推断 + 已排除假设表"文档纪律。
5. **新线索**：sm_100+ cubin 的 `.nv.capmerc.text.*`（LOPROC+0x16）+ `.nv.merc.*` 镜像节组（sm_90 起新增 `.nv.compat`）。
6. **本修订对 L0 报告的限定**：GSP-RM 集中治理仅指 dGPU（Turing+）；Tegra GA10B 仍是 PMU RTOS + FECS/GPCCS 分布治理（EWOKOS-ASSESS §5.2）。
- **第四轮独立复审**（councillor，针对第十轮增补 10 条）：主干全部站得住（4 条全好、6 条带子项瑕疵）；6 处必改（"厂商 30 个"口径、麒麟 musa 包路径计数、两处库名笔误、fatbin.c 行数、L0 §3.1 的 GSP-RM 限定未落地）与 12 处措辞精度（UNVERIFIED 标注、重名提示、"四种实现深度"、矩阵摩尔线程格、昇腾/寒武纪/壁仞三家的状态区分）**全部整改**；复审者另给出"证据只在会话里"的落盘项（readelf 节表、T 计数、SPIRV-Tools 体积、mlu 总数、registry 原始输出、文件计数口径）已补落到 `work/L2-l3/*.txt` 与 `work/EWOKOS-XCHECK/`。**自查纠错一条**：我在补落盘时凭记忆写下了昇腾 tag 直方图的精确数字（"692 | 8"），随即发现未实测，已在证据文件中删除并标注 CORRECTION——精确计数必须来自命令输出。
- **复审者贡献的新线索（已复核）**：CANN 镜像 `x86_64-linux/simulator/` 下 **68 个 SOC 目录**（含 `Ascend950PR_*` 数十个 SKU）+ 五代达芬奇架构算子仿真引擎 `libpem_davinci.so`（L2-L3 §5.6）。

## 9. 第十一轮增补（2026-12-07 晚，用户令「继续 cuda-stack 以及沐曦等高性能计算 agent 的任务」）

> 本轮把「NVIDIA 栈逆向」与「沐曦等 HPC agent 线」接起来：只读、零节点操作。证据 `work/sm103/capmerc/`，详表 L2-L3 §6。

1. **遗留清单第 9 项（Blackwell 新节组）从「语义 UNVERIFIED」推进到「结构实测定性」**：`.nv.capmerc.text.<kernel>`＝变长编码流（非 SASS 槽）、架构中立（sm_100/110/120 逐字节相同）；`.nv.merc.*`＝平行的 per-kernel ELF 命名空间（symtab／nv.info／rela／debug_frame），`.nv.reservedSmem` 重定位由主表迁入；外部定性＝Capsule Mercury、驱动加载期 finalization（两处来源 12-07 回源）。
2. **跨厂商对照（新洞察）**：Blackwell 官方容器与沐曦 `.mc_fatbin` 是「一份源、多架构」的两种工程解——NVIDIA＝**架构中立 Mercury 流＋加载期 finalization**（容器小、驱动重）；沐曦＝**AOT 三架构 ELF（69%）＋bitcode 兜底（31%）**（容器大、运行时轻）。海光 `.hip_fatbin` v6 五架构 AOT、天数 `.nv_fatbin` 自研 magic 属后一派。
3. **工具情报**：F2Asm（arXiv 2608.20532v3）＝开源 NVIDIA SASS 汇编器，用「配对反汇编＋𝔽₂ 高斯消元」学出精确编码器；同日参考仓 `alesha-pro/llm.asm` 另有一套**手写** SM86/SM89 汇编器＋记分板/冒险静态审计器（`00-engine/tools/sass-toolchain/`，纯 Python stdlib；其 README「Rig results」记 base `97b9944` 时与 CUDA 12.8.90 `nvdisasm` 对拍 29,958 槽编码全中，同时记 08 引擎 61 处 error 级站点——与顶层 README 的「0 hazards」不是同一口径，引用须带版本）。两条路线（学习式／手写式）都可迁移到 **xcore**（沐曦 ISA＝AMDGPU 后端 fork）——是「沐曦手写内核＋静态审计」的可行性前提，列入 mx-perf 线后续方向（`/usr-data/data2/aiplus/mx-perf/PROGRESS.md`）。
4. **遗留清单其余项状态不变**：摩尔线程／昇腾内核驱动无渠道、昆仑芯无真卡、壁仞无样本、寒武纪仅开源面；景嘉微 JMIR 仅定位未反编译（本地静态可做，未派）；ewokos `cubin.c`/`qmd.c` 主机 oracle **仍待用户授权**（运行外部仓代码）。
