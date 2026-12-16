# 第九轮战役任务书：国产厂商 × NVIDIA 全软硬件栈全方位逆向（2026-12-04）

> 续接第八轮（2026-11-11~12 通信库逆向全清）与第一至七轮（NVIDIA/海光/天数/沐曦 fatbin·编译器·PTX-JIT·SASS 线）。
> 本轮升级目标：**横向扩至 8 家可触达厂商，纵向打通 L0 硬件/PCIe/固件 → L1 Linux 内核驱动/DRM/IOCTL → L2 用户态驱动/HAL → L3 运行时/编译器/ISA → L4 数学库/SHMEM/通信/框架全栈**，并接入更新至最新的 **`rea v7.0.0`（含全新 `src/gpu` 模块）** 与 **`craft-anything-cli`（纯 Rust 反汇编/伪 C/固件/diff 引擎）**。

## 1. 盘点矩阵（5 台主机 × 8 家厂商真机/真栈）

| 厂商 | 硬件真卡（PCIe） | 宿主机/镜像载体 | L0 固件 | L1 内核驱动 | L2-L4 用户态与工具链 |
|---|---|---|---|---|---|
| **NVIDIA** | 节点13: 2× RTX 5090 D (`10de:2b87`, GB202)<br>节点16: 4× RTX 4090 (`10de:2684`, AD102)<br>节点14: 1× RTX 4090 (aarch64) | 节点13/14/16 + 本地 NVIDIA 645 开源仓 | `/lib/firmware/nvidia/590.48.01/` (GSP RISC-V) | `/usr/src/nvidia-590.48.01` + `nvidia*.ko` | `libcuda` 590.48.01 / CUDA 12.4-13.1 / NCCL / TileIR / PTXJIT |
| **海光 Hygon DCU** | 节点18: 2× K100_AI (`1d94:6210`, KONGMING) + Hygon C86 CPU/PSP | 节点18 + 节点13 `/opt/dtk` `/opt/hyhal` | `/opt/hyhal/firmware/` (`driver`/`hsw_firmware`/`vbios`) + `asic_bin/{BW3000,NMZ}` | `/opt/hyhal/dkms/` (`hycu.ko` 133MB, `hykcl.ko`, `hsw.ko`, `hycu-sched.ko`, `hyttm.ko`) + `/dev/{kfd,mkfd,hygon_psp_config}` | DTK 25.04 / 26.04.1 / `libgalaxyhip` / `hyptxas` / `dccturing` / `dushmem` / `librccl` |
| **沐曦 MetaX** | 节点13: 4× C500 (`9999:4001`, 64GB Gen5)<br>节点14: 1× N260 (`9999:4083`, 64GB Gen4)<br>节点18: 1× C500 | 节点13/14 `/opt/mxdriver` + `/opt/maca-{2.31.0,3.9.1}` + vLLM 镜像 | BIOS 1.37.2.0 / 1.23.1.0 + 驱动内嵌固件 | `/opt/mxdriver/kernel_module/` + `extra/metax.ko` + `/dev/mxcd` | `libmxsml` / `libmcruntime` / `mxgpu_llvm` / `libmccompiler` / `libmccl` / `libmxshmem` |
| **天数智芯 Iluvatar** | 节点16: 6× BI-V150 (`1e3e:0003`, 32GB)<br>节点14: 4× BI-V150 (aarch64)<br>节点18: 2× BI-V150 | 节点13/14/16 `/usr/local/corex-{4.3,4.4,5.0}` + `ix-driver:5.0.0` 镜像 | 驱动/镜像固件 | `iluvatar.ko` + `ix-driver:5.0.0` + `/dev/iluvatar*` | `libcuda` / `libixml` / `libdynamiccompile` / `ixccl` / `ixattnbkd` / LLVM-22 bi |
| **昆仑芯 Kunlunxin** | 无插卡（SDK + 容器全在） | 节点13 `/usr/local/xpu-4.31.0` + `paddle-xpu-kylinos-dev:2.5` 镜像 | `kl_fota` / `kunlun1` / `kunlun2` 工具 | `xpu_modprobe` + 容器内驱动/头文件 | `libxpurt.so.4.31.0` / `libxpuml.so.4.31.0` / `include/xpu/` / `rr`/`rw`/`dump_mem`/`klprof` / XDNN / BKCL |
| **摩尔线程 Moore Threads** | 节点16: 1× 真卡 (`1ed5:0327`, Gen5 ×16, BAR2=64GB, BAR0=32MB, ROM=2MB) | 节点16 PCIe 硬件层 + 排查本地/镜像 MUSA 包 | 2MB Expansion ROM（只读检查） | 待查是否已有 `mtgpu.ko` | 待查 MUSA SDK |
| **景嘉微 JingjiaMicro** | 本机 greatwall-pc: 1× JM9100 (`0731:9100`) | 本机 `/usr/src/mwv207-1.6.7-0kylin1` + `/usr/lib/aarch64-linux-gnu/` + 节点14 `/opt/mwv206/207` | 查 `/lib/firmware` 与驱动固件表 | **本机 DKMS 词典混淆源码 `mwv207-1.6.7-0kylin1`** + `jmgpu.ko` + `mwv206.ko` | `libdrm_jmgpu.so` / `libgbm_jm.so` / `libSPIRV_jm.so` |
| **凌久微 / 709 所 (LJM)** | （驱动与用户态栈预装） | 本机 `/usr/lib/aarch64-linux-gnu/ljm/` + 节点13/14 `ljmcore.ko.xz` | — | `ljmcore.ko.xz` | `libdrm_ljm.so` / `libGLES_CL.so` / `libapidec.so` |

## 2. 工具链（五路协同）

1. **`rea v7.0.0`**（`/usr-data/data1/reverse/rea`，commit `d0e94a19e`，`node_modules -> ~/.rea-nm`）：全新 `src/gpu/`（CUDA fatbinary/PTX/ClangOffloadBundle/AMDGPU Metadata）+ ELF/firmware/目录 diff/Ghidra bridge。
2. **`craft-anything-cli`**（`/usr-data/data1/reverse/craft-anything`，commit `0d0d6c47`，二进制在 `/home/lwz/.cache/craft-anything-target/release/craft-anything-cli`）：纯 Rust 原生反汇编、伪 C、固件解析、字节检索、二进制对比。
3. **Ghidra 12.2**（节点 13 `/opt/ghidra_12.2_PUBLIC` + `/opt/jdk25`，headless 批量分析大二进制与内核模块）。
4. **CUDA 官方工具链 + binutils/capstone**（`cuobjdump`/`nvdisasm`/`ptxas` 12.9 & 13.1 + `tools/xdis.py` + `readelf`/`nm`/`pahole`/`modinfo`）。
5. **系统底层只读观测工具**（`lspci -nnvv`, `/sys/bus/pci/devices`, `dmesg`, `lsmod`, `/proc/iomem`, `/sys/kernel/debug` 只读快照）。

## 3. 分阶段交付物与验收标准（冲刺合同）

- **Phase 0（工具就绪）**：`rea v7.0.0` CLI 与 `craft-anything-cli` 均在本机真实样本（fatbin + `.ko`/`.so`）上实测通过，命令固化至 `PROGRESS.md`。
- **Phase 1（L0 硬件 & 固件）** → `reports/L0-HW-FIRMWARE-REPORT.md`：全 8 厂商 PCIe ID/BAR/ReBAR/Link/DMA/IOMMU 拓扑对照表 + NVIDIA GSP RISC-V / 海光 VBIOS·hsw·asic_bin / 沐曦 / 天数 / 昆仑芯 / 景嘉微固件格式与加载架构，全部带 `[设备/文件+偏移]` 锚。
- **Phase 2（L1 内核驱动）** → `reports/L1-KERNEL-DRIVER-REPORT.md`：全 6 真实内核驱动（NVIDIA open vs closed + UVM / 海光 hycu+hykcl+hsw+mkfd / 沐曦 metax.ko+mxcd / 天数 iluvatar.ko+ix-driver / 景嘉微 mwv207 词典混淆还原 / 凌久微 ljmcore.ko）的模块架构、DRM/KFD/char 字符设备模型、IOCTL 协议家族、页表/显存管理、命令提交与中断机制全景对照。
- **Phase 3（L2-L3 用户态驱动/HAL/运行时/编译器）** → `reports/L2-L3-RUNTIME-COMPILER-REPORT.md`：用户态→内核态边界（ioctl 封装/HSA/DRM）、新纳入厂商（昆仑芯 XPU 4.31.0 全解剖、景嘉微 SPIR-V/DRM 栈、凌久微 OpenCL/GLES 栈）及四大厂运行时/编译器闭环（含 `rea v7.0.0` GPU 容器横向实证）。
- **Phase 4（L4 数学库/SHMEM/通信/框架层）** → `reports/L4-MATH-COMMS-FRAMEWORK-REPORT.md`：BLAS/DNN/Attention 库分发策略、SHMEM（NVSHMEM/dushmem/mxshmem）与通信库（NCCL/RCCL/MCCL/ixccl/BKCL）及 vLLM/PyTorch 适配层横评。
- **Phase 5（总报告与归档）** → `reports/MASTER-GPU-FULLSTACK-REPORT.md` + 全锚抽验 + 同步归档至 `~/ai/work4ai/讲透宇宙/03-查/讲透国产GPU栈逆向/` + 更新 `PROGRESS.md` 与记忆。

## 4. 硬约束

- **只读优先 & 生产零干扰**：节点 14 的 MetaX N260 有在跑 `VLLM::EngineCor`（56GB）、节点 18 的海光 K100_AI VRAM 74-79% 在用——严禁卸载/重载内核模块、严禁写 BAR/MMIO 寄存器、严禁杀生产容器或重置 GPU！一切采集均为只读读取与拷贝样本至本地分析。
- **架构研究红线**：聚焦软硬件系统架构、总线/BAR/固件加载、内核驱动与 IOCTL 模型、ABI/ISA/编译器/库互操作性；不做漏洞利用、不做安全启动/签名/DRM 绕过。
- **增量落盘 & 证据锚**：每完成一个阶段/厂商立即写入对应 `reports/*.md` 并回写 `PROGRESS.md`；所有硬结论必须带 `[文件/命令+偏移/行号]` 证据锚，未验证项显式标注 `UNVERIFIED`。
- **并发与分工**：主会话（glm-5.4）管规划、勘察与审查；如需编写/修改分析脚本交由 glm-5.3（`fixer`/`model: "fable"`）；子代理并发 ≤ 2（多会话共享账户防线）。
