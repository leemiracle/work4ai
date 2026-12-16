# 09 · 裸金属栈：userspace 直驱、自研 ELF loader、PCI 基座与 comgr3 重绑定

> 锚点基于 commit `8e4d972b` 逐行核实；路径省略 `tinygrad/` 前缀。本篇进入 `runtime/support/` 四基座——system.py（PCI/vfio/远程）、elf.py（自研装载器）、nv/+am/（固件驱动）、compiler_amd.py（comgr3 重绑定）——看 tinygrad 如何不写内核模块就把 GPU 从 PCI 枚举带到能跑 kernel。

## 一、角色定位

这层回答一个问题：**没有厂商 runtime 时，用户态进程离 GPU 有多远？** 答案"只隔一层 syscall"：sysfs 枚举设备（system.py:129-134）、mmap BAR 得寄存器窗口（:271-274）、vfio/裸 sysfs 直写配置空间（:246/:255-256）、eventfd 收 MSI 中断（:239-245）。在此之上 `nv/nvdev.py` 用寄存器位域唤醒 falcon/GSP 固件、手工建页表，`am/amdev.py` 对称装载 PSP/SOS/SMU/SDMA 固件——两家 GPU 的"开机自检"全在用户态。`elf.py`（89 行）是同一哲学在装载器侧的延伸：kernel ELF 要进 GPU 可见内存，系统 dlopen 帮不上，于是自己解析 section、自己做重定位。`compiler_amd.py` 展示第三种武器：**对厂商库 ABI 漂移做运行时自适应**。

## 二、内部结构

### system.py：从 sysfs 到远程节点（475 行）

`_System`（:54）系统服务单例：`write_sysfs`（:57-60）是 "sudo sh -c echo" 包装；`pagemap`（:69-71）打开 `/proc/self/pagemap` 前先禁 locked page 迁移——**物理地址一旦翻译给 GPU 用页就不能动**；`reserve_va`（:74-76）预约 GPU MMU 的 VA 巨窗；vfio 线（:84-101）绑设备、映射 DMA（iova 分配器即 04 篇 TLSFAllocator，:56）。`PCIDevice.__init__`（:214-246）是设备接管的完整剧本：flock 独占（:216）、写 enable 测权限（:219-220，失败提示 setup_python_cap.sh）、unbind 原驱动（:222-223）、**删除 GPU 的兄弟 PCI function**（:227-228）、IOMMU 场景改绑 vfio-pci（:230-234，AMD 特判 bus reset——"no flr on amd"）、配 eventfd+poll 的 MSI 通道（:237-245）。`region`（:262-264）双路径：vfio 下 BAR 是 fd 内偏移（`idx << 40`），否则 mmap sysfs `resource{N}`；`map_bar`（:271-274）设 `MADV_DONTFORK`——子进程不该继承寄存器窗口。

`PCIIfaceBase`（:305-375）实现 07 篇 Allocator 协议：`__init__`（:312-318）探测设备、预留 VA、试 resize BAR；`alloc`（:320-335）按 `host/cpu_access` 与 BAR 大小选 sysmem 或 VRAM，大分配对齐 2MB huge page 降 TLB 压力（:324-325 注释）；`map`（:356-375）三来源：host 内存（mlock+pagemap 翻译物理页，:357-366，"nv semaphores only reach 40 bits" :366 是 VA 重映射动机）、同 peer_group 的 P2P（:346-347）、否则拒绝；`is_bar_small`（:310）以 256MB 判 small-BAR——这类卡 cpu_access 内存必须走 sysmem。远程线（:377-473）：`RemoteMMIOInterface`（:385-403）**读是往返 RPC、写是 posted 保序**（:386 注释）；`RemotePCIDevice`（:405-473）用 TCP 把整套 PCIDevice 搬到远端，`peer_group="remote:host:port"`（:450）正是 08 篇 split_rdma 判跨节点的依据。文件尾 :475 条件 import 把 `FileIOInterface` 换成 MockGPU 版——测试靠**模块名劫持**获得与生产相同的代码路径。

### elf.py：89 行装载器

`elf_loader`（:16-53）：校验 ELFMAG（:18），按 EI_CLASS 分派 Elf32/Elf64（:19，两 ABI 共用一套代码）；分拣 REL/RELA/SYMTAB/PROGBITS（:29-33）；镜像先铺固定地址段（:36-38），无地址段对齐 append 回填 sh_addr（:40-41）；`st_shndx==0` 的外部符号经 `link_sym`（:9-14）从 ctypes CDLL 或显式表取址。`jit_loader`（:55-89）处理重定位：x86_64 `PLT32` 超 rel32 范围时**自动在镜像尾追加 `JMP [RIP+0]; .quad target` trampoline**（:64-68）；AArch64 `CALL26/JUMP26` 超 ±128MB 追加 `LDR x17, 8; BR x17` trampoline（:79-83）；:86 注释点明动机——处理 object file 而非内部引用已解析的 .so。

### nv/ 与 am/：IP 级固件驱动

两家对偶：`NV_IP`（nv/ip.py:16）与 `AM_IP`（am/ip.py:8）都是 `init_sw`+`init_hw` 两阶段模板。NVDev 起动（nvdev.py:73-86）：`include("nv_ref")` 系列把 autogen 寄存器包**动态注入 `self.__dict__`**（:158-160——23.7 万行定义按架构切块、用到才挂）；WPR2 已立起就 full reset 重来（:102-106）；chip_id 定架构与 MMU 版本（:111/:113）；falcon/GSP 依次 init，**falcon 失败则递归重调 `__init__`**（:85）。`_early_mmu_init`（:120-144）注释里的 UVM 层级表（:133-139，Hopper+ 五级 56 位 VA）是手工页表说明书；VRAM 尾部 64MB 留给 falcon（:142），物理分配按 512M/2M/4K 三档（:144）。`NVPageTableEntry`（:32-66）处理 dual-PDE（128 位表项拆两个 u64，:47-48）与 mmu_ver 2/3 字段差异（:39-45）。AMD 侧 `AMFirmware`（amdev.py:25-80）：SOS/SMU/SDMA/PFP/ME/MEC 固件全部来自 `autogen.am.fw`——**固件 blob 直接内嵌 Python 包**。

### compiler_amd.py：comgr3 运行时重绑定（:4-10）

文件头 7 行是对抗 ABI 漂移的范本：先探版本，`major>=3` 就 `import ...comgr_3 as comgr`——**变量名重绑定，后续 comgr 引用静默切到新版枚举**，assert `AMD_COMGR_LANGUAGE_HIP == 3`（:9，issue 链接 :7）；ROCm 未装放行（:10）。`set_options`（:26-31）处理另一坑：autogen stub 签名类型错了，调用点用 `comgr.dll.bind` **现场重声明正确原型**绕过 stub。`compile_hip`（:34-77）走四 data_set 流水线（src→bc→reloc→exec），HIP RTC 版本硬编码 6.0.32830（:60）；`HIPCCCompiler`（:89-108）走 hipcc 子进程——双轨并存。

## 三、外部连接

- **上**：ops_nv 的 `PCIIface(PCIIfaceBase)`（ops_nv.py:530）与 ops_amd 双 iface 以本层为地基；`PCIIfaceBase.alloc/free/map` 实现的就是 07 篇 Allocator 协议。
- **横**：`memory.py` 的 TLSF/MMIOInterface 同时服务 system（iova/vfio）与 nvdev（页表）——同一分配器内核服务三层。`usb.py` 的 CustomASM24Controller 支撑 USBPCIDevice（:280-300）——GPU 在 USB 桥后面时 PCI 配置靠 USB 协议转发（`pci_setup_usb_bars` :148-196 替桥做 bus 枚举和 REBAR）。
- **elf.py 消费方**：ops_cpu/QCOM 线用 jit_loader 装 JIT 产物；12 篇 viz 静态分析也复用它（serve.py:555）。
- **autogen**：nv_regs/am/comgr/vfio/pci 全由 `autogen.py` 从厂商头文件生成——ONBOARDING 勘误"autogen 占 87% 行数"的实体。

## 四、数据流

NV GPU 从冷机到跑 kernel：`NVDevice.__init__` → `_select_iface`（07 篇 :424，MOCK 永不回退）→ `PCIIfaceBase.__init__`（:312）→ sysfs 枚举+PCIDevice 接管 → `NVDev`：map_bar(0) 得寄存器窗口 → chip_id 定架构 → falcon/GSP init_sw（铺 RPC 队列与固件镜像 :146-156）→ init_hw 推固件 → 页表填 PDE/PTE、冲 TLB（:71）→ kernel ELF 由 elf_loader 装载重定位 → 08 篇命令队列接管。跨节点时 `REMOTE=host:port` 走 `RemotePCIDevice.scan`（:417-427）。

## 五、设计决策

- **用户态直驱而非内核模块**：AGENTS.md 明言"别插内核模块"。代价是 sysfs 提权、flock、MADV_DONTFORK 边角都要自己管；收益是崩溃不炸内核、部署免 DKMS、CI 里 MOCKIface 可整层替换。
- **双 ABI 共活**：elf.py 的 Elf32/Elf64、nvdev 的 mmu_ver 2/3、comgr 的 2/3——三个版本分叉都用运行时探测+单实现内分支解决。comgr 的模块名重绑定（:8）最干净：调用方零改动。
- **固件进 Python 包**：AMFirmware 从 autogen 读 blob，免依赖 `/lib/firmware`——与 12 篇零依赖主张一致。

## 六、新人提示

1. 读序：system.py 的 PCIDevice:214 → PCIIfaceBase:305 → nvdev.py:73（对照 :133 UVM 表）→ 再看 ip.py 固件细节。直接啃 689 行的 ip.py 会迷路。
2. 权限排障：:220 报错提示正解——`extra/amdpci/setup_python_cap.sh` 或 sudo；vfio 按 :231 提示 modprobe.
3. system.py:475 的 import 劫持意味着**测试态与生产态只差 FileIOInterface 一个符号**——加新 IO 途径必须同步 MockFileIOInterface，否则 CI 无 GPU 时代码路径分叉。

---
*understand 流水线 explain 工人 · 外围与工具链组 3/6 · 2026-11-18*
