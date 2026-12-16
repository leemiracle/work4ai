# L0 硬件层、PCIe 总线拓扑与固件架构全厂商逆向报告

> 阶段：Phase 1 (L0) · 采集时间：2026-12-04 · 工具链：`lspci -nnvv` / `readelf` / `nvidia-smi` / `mx-smi` / `ixsmi` / `hy-smi` / Python 容器解析器  
> 覆盖范围：8 家 GPU/AI 芯片厂商（NVIDIA、海光 DCU、沐曦 MetaX、天数智芯 Iluvatar、摩尔线程 Moore Threads、昆仑芯 Kunlunxin、景嘉微 JingjiaMicro、凌久微 LJM）  
> 约束说明：全部观测均为只读采集，零 MMIO 写、零模块卸载、零干扰在产业务（节点 14 N260 vLLM、节点 18 K100_AI）。

---

## 1. 跨厂商 PCIe 硬件拓扑与 BAR/能力位全景矩阵

从 5 台真机宿主机（本机 `greatwall-pc`、`node13`、`node14`、`node16`、`node18`）直接读出的 PCIe Configuration Space 与 BAR 映射表，直接揭示各厂商的底层硬件血统与微架构设计派系：

| 厂商 / 型号 | PCIe VID:DID | 宿主机 / 数量 | Class | PCIe 链路 | BAR 布局（MMIO / VRAM / Doorbell / ROM） | 中断模型 | 高级能力位（SR-IOV / Atomic / ATS·PRI·PASID / ReBAR） |
|---|---|---|---|---|---|---|---|
| **NVIDIA RTX 5090 D**<br>(Blackwell GB202) | `10de:2b87`<br>Sub `10b0:2067` | node13 ×2 | `0300` VGA | Gen5 `32GT/s ×16`<br>(idle 2.5GT/s) | **BAR0=64M** MMIO (`0xd8000000`)<br>BAR1=256M VRAM aperture (64b pref)<br>BAR3=32M RAMIN (64b pref)<br>BAR5=128B I/O · ROM=512K | **MSI-X 9 向量**<br>(BAR0+`0xb90000`, PBA+`0xba0000`) | **AtomicOps 32b+/64b+**<br>SR-IOV `Total VFs=1` (消费卡锁死)<br>ReBAR + VF ReBAR · L1SS |
| **NVIDIA RTX 4090**<br>(Ada AD102) | `10de:2684`<br>Sub `10de:16f3` | node16 ×4<br>node14 ×1 (arm64) | `0300` VGA | Gen4 `16GT/s ×16` | **BAR0=16M** MMIO<br>BAR1=256M VRAM aperture<br>BAR3=32M RAMIN<br>BAR5=128B I/O · ROM=512K | **MSI 1 向量** | AtomicOps 32b-/64b- (全关)<br>无 SR-IOV · Virtual Channel |
| **海光 K100_AI**<br>(DCU KONGMING, 120 CU) | `1d94:6210`<br>Sub `1d94:6210` | node18 ×2 | `0b40` Co-proc | Gen4 `16GT/s ×16` | **BAR0=64G** VRAM (64b pref)<br>**BAR2=2M** Doorbell (64b pref)<br>**BAR5=512K** MMIO<br>ROM=128K | **MSI 1 向量**<br>(IH Ring 模型) | **ATS + PRI (Cap=0x100) + PASID (10b=1024)**<br>**AtomicOps 32b+/64b+**<br>无 SR-IOV · ACS · LTR |
| **沐曦 MetaX C500**<br>(Chip MXC500, 64GB HBM2e) | `9999:4001`<br>Sub `9999:4001` | node13 ×4<br>node18 ×1 | `0380` Display | **Gen5 `32GT/s ×16`**<br>(idle 2.5GT/s) | **BAR0=64G** VRAM (64b pref)<br>**BAR2=8M** Doorbell (64b pref)<br>**BAR5=1M** MMIO<br>ROM=2M | **MSI 1 向量** (Enable+)<br>MSI-X 3 向量 @ BAR5+`0x1000` (未启) | **AtomicOps 32b+/64b+**<br>ReBAR + VF ReBAR · LTR · ARI<br>3× Vendor Specific Cap (`0x2c0/0x3c0/0xe90`) |
| **沐曦 MetaX N260**<br>(**同芯 MXC500** 64GB HBM2e) | `9999:4083`<br>Sub `9999:4083` | node14 ×1 (arm64) | `0380` Display | Gen4 `16GT/s ×16` | **BAR0=64G** VRAM<br>**BAR2=8M** Doorbell<br>**BAR5=1M** MMIO | **MSI 1 向量** (Enable+) | 同 MXC500 硅片，TDP 225W vs C500 350W |
| **天数智芯 BI-V150**<br>(双芯板卡 32GB/Die) | `1e3e:0003`<br>Sub `0000:0001` | node16 ×6 (3板)<br>node14 ×4 (2板)<br>node18 ×2 (1板) | `1200` Accel | Gen4 `16GT/s ×16` | **BAR0=32G** VRAM (64b pref)<br>**BAR2=256K** MMIO (32b non-pref)<br>（极简双 BAR，无 BAR5/ROM） | **MSI-X 1 向量**<br>(BAR2+`0x1600`, PBA+`0x1700`) | **AtomicOps 32b+ / 64b-**<br>无 SR-IOV · 无 ATS/PASID<br>Vendor Cap `ID=0002 Rev=4 Len=100` |
| **摩尔线程 MTT**<br>(64GB Gen5 计算卡) | `1ed5:0327`<br>Audio `1ed5:03ff` | node16 ×1 | `0300` VGA | **Gen5 `32GT/s ×16`**<br>(当前槽位 16GT/s) | **BAR0=32M** MMIO (32b)<br>**BAR2=64G** VRAM (64b pref)<br>ROM=2M | **MSI-X 8 向量**<br>(BAR0+`0x7c4000`, PBA+`0x7c5000`) | **SR-IOV `Total VFs=48` (VF DID `03aa`)**<br>ReBAR + VF ReBAR · ARI<br>AtomicOps 32b-/64b- (不支持) |
| **景嘉微 JM9100** | `0731:9100`<br>Sub `0731:9101` | greatwall-pc ×1 | `0300` VGA | PCIe (Phytium Root) | BAR0=128M · BAR1=32M · BAR2=256M(64b) · BAR4=1M · BAR5=256B I/O · ROM=256K | IRQ 109 (jmgpu) | 传统多 BAR 图形显卡设计 |
| **昆仑芯 Kunlunxin** | `1d22:*` (`kl_fota` 实证) | node13 SDK+镜像<br>(无插卡) | — | — | `kl_fota` 读 `/sys/bus/pci/devices/%s` BAR 直接走无驱动模式烧录 | — | 见 §4.5 KL1 / KL2 MCU 架构 |

---

## 2. 硬件级核心逆向发现（四大架构血统分水岭）

### 2.1 PCIe BAR 布局直接暴露芯片总线血统
1. **AMD/RTG 三 BAR 血统派（海光 DCU + 沐曦 MetaX）**：
   - `BAR0` = 全容量 64GB 预取显存直映 + `BAR2` = 2MB/8MB 独立 Doorbell 窗口 + `BAR5` = 512KB/1MB MMIO 寄存器空间 + MSI 单向量（对应 AMD Interrupt Handler Ring 机制）。
   - `[node18-l0.txt:07:00.0]` 与 `[node13-l0.txt:08:00.0]` 实证：海光（64G/2M/512K）与沐曦（64G/8M/1M）的 BAR 编号与语义完全同构，仅 Doorbell 和 MMIO 窗口尺寸不同；沐曦在 `0x2c0`/`0x3c0` 携带与天数/摩尔线程高度相似的 **Synopsys DesignWare PCIe 控制器 Vendor Specific Cap**（注意三家国产芯片都在扩展能力链表里出现 `Vendor Specific Information: ID=0002 Rev=4 Len=100`！实证：`[node13-l0.txt:165]` 沐曦 `@0x2c0`、`[node16-l0.txt:138]` 天数 `@0x200`、`[node16-l0.txt:76]` 摩尔线程 `@0x2b4`；对照 NVIDIA 5090D `[node13-l0.txt:93]` 为 `ID=0001 Rev=1 Len=014`、海光 K100_AI `[node18-l0.txt:44]` 为 `ID=0001 Rev=1 Len=010`——三家国产大算力卡的 PCIe PHY/Controller IP 极可能共享同源第三方硬核（UNVERIFIED 推断）！）。
2. **NVIDIA 经典控制优先派（BAR0 MMIO + BAR1 Aperture + BAR3 RAMIN）**：
   - Ada 4090 → Blackwell 5090D 的跨代硬件升级在 PCIe Config Space 上一目了然：
     - **BAR0 MMIO 从 16MB 暴增 4 倍至 64MB**（`[node16-l0.txt:152]` vs `[node13-l0.txt:14]`），反映 Blackwell 寄存器空间与硬件子系统（GSP/TMA/tcgen05/加密引擎）大幅扩张；
     - **中断从 1 向量 MSI 跃升为 9 向量 MSI-X**（BAR0+`0xb90000`）；
     - **消费卡首次开启 PCIe AtomicOps 32b+/64b+**（4090 全关 vs 5090D 全开）；
     - **SR-IOV 硬件存在但被熔丝/固件锁定 `Total VFs: 1`**（`[node13-l0.txt:80]`，VF Device ID 仍为 `2b87`）。
3. **摩尔线程 MTT (`1ed5:0327`)：原生云虚拟化硬件设计**：
   - BAR0=32MB MMIO（MSI-X 8 向量 @ `+0x7c4000`）+ BAR2=64GB 预取显存，不走 AMD BAR5 模式而更接近独立现代图形+计算 GPU 布局；
   - **SR-IOV 硬件规格全开：`Initial VFs: 48, Total VFs: 48, VF Device ID: 0x03aa`**（`[node16-l0.txt:69-74]`），并支持 VF Resizable BAR，说明该卡是面向云渲染/数据中心多租户切分的 **64GB Gen5 旗舰算力卡（MTT S4000/S5000 级）**，但硬件未实现 PCIe AtomicOps。
4. **天数智芯 BI-V150 (`1e3e:0003`)：极简双 BAR + 单板双芯架构**：
   - 仅 BAR0=32GB 显存 + BAR2=256KB MMIO + 1 向量 MSI-X（BAR2+`0x1600`），去除了 VGA/ROM/独立 Doorbell BAR；
   - `[node16-l0.txt:208]` `MultiGPU Board: Yes, Board ID: 0x8800, GPU Position: 1` 与 `[node14 ixsmi topo]` `GPU0↔GPU1 = INTE (single on-board PCIe bridge)` 交叉实锤：**BI-V150 为单板双芯架构**（两颗 32GB Die 共享板载 PCIe Switch，节点 14 为 2 板 4 芯，节点 16 为 3 板 6 芯）。

### 2.2 芯片身份实证反转：沐曦 N260 与 C500 同硅片
- 设备 `9999:4083`（`Model Name: MetaX N260`, `48W / 225W` 功耗墙, PCIe Gen4 ×16, `work/L0-hw/node14-mxsmi-verify.txt`) 的 **`Chip Name` 赫然为 `MXC500`**，同样配置 64GB HBM2e、`SMP0/1 + CCX0/1/2 + VR0/1 + MCU` 完整微控制器集群。
- 区别仅在板卡料号（`702-M05101` vs C500 `702-M01301`）、PCIe 速率限制（16GT/s vs 32GT/s）、功耗墙（**N260 `48W / 225W`**，`work/L0-hw/node14-mxsmi-verify.txt:17` vs **C500 `42W / 350W`**，`work/L0-hw/node13-mxsmi-verify.txt:18`）与 PCI DID（`4083` vs `4001`）——典型的**单硅片多 SKU 分档策略**。
- **C500 时钟域树**（`[work/L0-hw/node13-mxsmi-verify.txt:36-62]`，`mx-smi -i 0 --show-clocks all`，采样对象 **node13 C500**）完整暴露片上微架构模块：
  - `CSC`（Chip System Controller）含 **`GLB_RISCV_APBCLK: 160 MHz`** → **实锤沐曦片上系统控制核采用 RISC-V 处理器**（N260 同值，`node14-mxsmi-verify.txt:40`）；
  - 计算核 `XCORE_CLK 428 MHz` + 3 个 `CCX`（`CCX_CLK 535 MHz`）+ 片上数据网络 `DNOC_CLK 1200 MHz` + 双 HBM2e 控制器 `MC0/MC1`（**C500 `DFICLK 1800 MHz`/`BYPASSCLK 642 MHz`**；**N260 为 `DFICLK 1600 MHz`/`BYPASSCLK 666 MHz`**，`node14-mxsmi-verify.txt:48-49`）+ 1 编码 `VPUE` + **4 解码 `VPUD` (`VPU_DECCLK0..3`)**。
  - 注：厂商信息中存在拼写笔误 `MetaX Integrated Circuites`（`[node13-l0.txt:232]`）。

---

## 3. 固件架构逆向（L0 Firmware）

### 3.1 NVIDIA GSP（GPU System Processor）RISC-V 固件
- **位置**：节点 13 `/lib/firmware/nvidia/590.48.01/{gsp_ga10x.bin (70MB), gsp_tu10x.bin (29MB)}`。
- **容器格式**：**标准 ELF64 Relocatable (`ET_REL`, `e_machine = EM_RISCV (243)`)**，零外层加密壳（`readelf -SW` 全文落盘 `work/L0-hw/node13-gsp-verify.txt`）。
- **单镜像覆盖多代 GPU 的多签名节机制**（`readelf -SW gsp_ga10x.bin` 实证）：
  - `[1] .fwimage`：`off=0x40, size=0x45c7000`（73,166,848 B），开头 64B 反解码为**纯明文 RV64IMC 机器码**（`0x0006c297` = `auipc t0, 0x6c` / `0x08028293` = `addi t0, t0, 0x80` / `0x00028283` = `lb t0, 0(t0)` / `0x00028463` = `beq t0, zero, +8`）；
  - `[4..13]` 十个 4KB (`0x1000`) 逐芯片家族签名节：
    - Blackwell 消费级：`.fwsignature_gb20x`, **`.fwsignature_gb20y`**, `.fwsignature_cc_gb20x`
    - Blackwell 数据中心：`.fwsignature_gb10x`, **`.fwsignature_gb10y`**, `.fwsignature_cc_gb10x`
    - Hopper：`.fwsignature_gh100`, `.fwsignature_cc_gh100`
    - Ada / Ampere：`.fwsignature_ad10x`, `.fwsignature_ga10x`
  - `gsp_tu10x.bin`（29MB）：`.fwimage` (`0x1cd0ea0`) + `.fwsignature_{ga100,tu11x,tu10x}`。
- **架构意义**：NVIDIA 自 Turing 起在 dGPU（独立卡/数据中心卡）上把原宿主机内核态 RM（Resource Manager）迁入 GPU 片上 RISC-V 核心（GSP-RM）【第十轮限定（2026-12-06）：Tegra/Orin 的 GA10B 仍是 ACR + PMU RTOS + FECS/GPCCS 的 Falcon 引擎模型，无 GSP-RM，见 `EWOKOS-ASSESS.md` §5.2】，驱动加载时按当前 PCI 芯片代号仅抽取对应 4KB `.fwsignature_<arch>` 提交硬件 Secure Boot 校验；**590.48.01 中首次实见 `gb10y` / `gb20y` 两个新衍生代号**，且 CC（Confidential Computing）固件签名已下放至 `gb20x`。

### 3.2 海光 DCU 固件生态：六代路线图 + `$PSP` 目录表 + HSW 交换芯片
从节点 18 `/opt/hyhal/{firmware,asic_bin}` 完整还原出海光 DCU 跨越 6 个代号的硬件与固件体系：

1. **六代 VBIOS 路线图**（`/opt/hyhal/firmware/vbios/`）：
   - **ZF** (`hpc-5.701.*`, 2.1MB) → **ZD** (`K100_AI-6.314.001200r.889004.bin`, 2.0MB，节点 18 现役) → **KM**（孔明 `ai_k100-6.314.001200k.889004.bin`, 2.0MB）→ **YY**（**K200_AI** `6.314.001200r.890002.bin`, 2.0MB）→ **NMZ**（**DCU-3G Gen5** `6.314.0034001.990896.gen5.bin`, 4.0MB）→ **BW3000** (`6.314.002400Q.998013.bin`, 4.0MB)。
2. **VBIOS 二进制结构（全系统一，零 ATOM 显示表）**：
   - Offset `0x0000`：`55 aa 00 00 ef be ad de 00 02 00 00`（PCI Option ROM 签 + `0xDEADBEEF` 哨兵 + `0x200`）；
   - Offset `0x2000`：**`$PSP` 目录表**（16B 头 + N×16B 项 `<type:u32, size:u32, loc:u64>`），与 AMD PSP Firmware Directory Table 结构完全一致：
     - K100_AI / K200_AI：18 项，关键微码 `type=0x15` 位于 `0x1f180`/`0x1eeb0` (`0x21d68` B)；
     - DCU-3G / BW3000：扩展至 4MB Flash，`type=0x15` 扩容至 `0x84e6c`/`0x55304` B 并固定迁至 **`0x100000` (1MB)** 对齐边界，新增 `type=0x11/0x17/0x18/0x2f/0x30` 固件类型；
   - 全系均无 `ATOM` VBIOS 表（纯计算 Co-processor 裁掉显示引擎）。
3. **现役微码子系统**（`hy-smi --showfwinfo` 实证）：
   - `MEC` (50) / `MEC2` (50)（Micro Engine Compute）+ `RLC` (6)（RunList Controller）+ `SDMA`/`SDMA2` (14)（System DMA）+ `SMC` (`00.15.07.00`，System Management Controller），100% AMD Vega/CDNA 计算引擎微码划分。
4. **ASIC 初始化分阶段镜像**（`/opt/hyhal/asic_bin/{NMZ,BW3000}/`）：
   - 包含 `PspBootLoaderStage1` + `asic_init_stage{0,1,2,3,31..36}`；统一头部 `0x1234` @ `+0x10`、`payload_size` @ `+0x14`、`ver=1` @ `+0x18`。
5. **HSW 片外交换芯片固件**（`/opt/hyhal/firmware/hsw_firmware/{508,haibao,jinxi}/hsw_flash_4M_*.bin`）：
   - 容器名 `ps3_image_package.bin`（`+0x18` 偏移），内含完整嵌入式 Bootloader（`start_boot`/`bootm`/`bootloader header authentication`）与 PCIe Switch 控制面（`Upstream/Downstream Port of PCI Express Switch`、`enable vSwitch and specify vswid of groups`、`fanout_boot_config_pcie_port`）——用于多卡盒/超节点互连交换。

### 3.3 昆仑芯 Kunlunxin（KL1 / KL2）MCU + 无驱动 FOTA 架构
- 证据锚：节点 13 `/usr/local/xpu/tools/{kl_fota, kunlun1/*, kunlun2/*}`。
- PCI Vendor ID `0x1d22`（`lspci -d 1d22: -v`）；片上固件由独立 **MCU** 管理，具备心跳检测（`MCU heartbeat check`）、SBL（Secondary Boot Loader，要求版本 ≥18）、OTP 熔丝读写（`otp_rw`）、崩溃恢复（`crash_recovery_mcu`）。
- **`kl_fota` 支持无驱动模式直接操作 PCIe sysfs BAR 烧录**（`Try rmmod kunlun and then do kl_fota in the no-driver mode again`，通过 `/sys/bus/pci/devices/%s/%s` 映射）。

### 3.4 沐曦 / 天数 / 景嘉微固件概况
- **沐曦 MetaX**：C500/N260 具备多域独立固件树（`BIOS` + 双 `SMP` + 三 `CCX` + 双 `VR` + `MCU`；C500 `BIOS 1.37.2.0 / CCX 1.37.0.0 / MCU 1.2.6.0`（`node13-l0.txt:208-220`），N260 `BIOS 1.23.1.0 / CCX 1.38.0.0 / MCU 1.2.6.0`，`work/L0-hw/node14-mxsmi-verify.txt`），通过 `mx-smi -U/-u <bin>` 升级；驱动安装目录 `/opt/mxdriver` 仅含 `mx-smi`、`libmxsml` 与预编译 `kernel_module`，固件由板载 SPI Flash 持久化启动（节点 13/14 宿主机 `/lib/firmware` 无外置 MetaX `.bin`）。
- **天数智芯 BI-V150**：`VBIOS Version: 2.0.0`，节点 16 `ix-driver:5.0.0` 容器封装了 `corex-driver-linux64-5.0.0_x86_64.run`（**8,943,206 B**，整文件 md5 `854af4c16358b1283a1d1171d5423aaf`；Makeself 2.3.0-iluvatar 头部声明内嵌归档 `MD5="d2d70ecca8dce85d63913e24a7129be1"`——两者口径不同，前者是 `.run` 整文件、后者是归档载荷，`work/L1-kmd/corex-driver-verify.txt`）（详见 Phase 2 内核驱动逆向解包）。
- **景嘉微 JM9100**：256KB PCI Expansion ROM，宿主机 `/lib/firmware` 无外置固件，走板载 ROM + DKMS 驱动初始化（详见 Phase 2）。

---

## 4. L0 硬件层跨厂商总结与待续锚点

1. **三家国产大算力卡（沐曦 / 天数 / 摩尔线程）共享同源 PCIe Vendor Cap `ID=0002 Rev=4 Len=100`**，推测采用同类第三方 PCIe Gen4/Gen5 硬核 IP，而上层 BAR 与虚拟化分化明显：海光/沐曦走 AMD 三 BAR（大显存+Doorbell+MMIO），摩尔线程走 48-VF 云化 SR-IOV 路线，天数走极简双 BAR + 单板双芯路线，NVIDIA 则在 Blackwell 上把 BAR0 扩到 64MB 并由单颗 70MB 明文 RV64 GSP 固件统一接管五代架构+机密计算。
2. **已转交 Phase 2 (L1)**：深入剖析 6 套真实 Linux 内核驱动（`nvidia-590.48.01`、`hycu.ko` 133MB + `hykcl` + `hsw`、`metax.ko`、`iluvatar.ko`/`corex-driver.run`、`mwv207` 词典混淆源码、`ljmcore.ko`）。
