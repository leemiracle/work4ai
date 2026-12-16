# 06 · Runtime：ops_* 后端、HCQ 命令队列与 am/nv 裸金属栈

> 锚点基于 commit `8e4d972b` 核实；路径省略 `tinygrad/` 前缀。

## 一、角色定位

`runtime/` 是"每设备一文件"的硬件适配层：`ops_cuda/ops_metal/ops_amd/ops_nv/ops_qcom/ops_webgpu/ops_cpu/ops_python/ops_disk/ops_nvme/ops_npy/ops_rdma/ops_null/ops_dsp/ops_cl/ops_hip` 十六个后端文件，由 `device.py:24` 的 `_Device` 在 `__getitem__` 时扫描 `runtime/ops_*.py` 文件名惰性 import（`:25` 的列表推导即注册表）——**加后端=加一个文件，无中央注册表**。图谱 L09 层 17 文件；每个后端 Device 类都继承 `device.py:334` 的 `Compiled` 组装点（扇入 17）。

本层两条主线：常规后端走厂商 SDK（CUDA/Metal），HCQ 后端（nv/amd/qcom）走 `support/hcq2.py`（594 行）的自研命令队列——HWQueue 把 04/05 篇的编译产物编码成硬件命令缓冲，kernel 启动不经过厂商 runtime；NV 线更进一步，`ops_nv.py`（838 行）经 sysfs/PCI BAR/RM-GPFifo 直驱 GPU，配合 `support/nv/` 与 `support/am/` 裸金属栈和 `support/elf.py` 自研装载器，构成"用户态 GPU 驱动"。

## 二、内部结构

**Compiled 组装点**（device.py:334-357）：`__init__(device, allocator, runtime, arch)` 四件套拼出一个设备；类属性里有 HCQ 的四个挂点 `pm_encode/pm_lower/pm_link: PatternMatcher` 与 `link_bufs: dict`（:347-350）——注意它们**先是空壳**。

**monkey-patch 注入总线**：`hcq2.py:500-501` 把空表挂上 `Compiled.pm_encode = PatternMatcher([])`，`:519-520` 补 `Compiled.link_bufs |= {"timeline": ...}`；随后 `ops_nv.py:559` 的 `Compiled.pm_encode += PatternMatcher([...])` 在模块 import 期向基类表**追加** NV 编码规则（AMD 同款）。这不是散乱的运行时 patch：**类属性即插件总线**，后端 import 的副作用就是注册。"空表起步、import 时 += 注入"让 Compiled 不依赖任何具体后端就能定义协议（:507-508 的 encode/lower 两段 graph_rewrite 用 `Compiled.pm_encode/pm_lower`，enter_calls=True 穿透调用图）。ops_nv.py:5 还从 hcq2 import 现成的 `patch` 辅助函数。

**HWQueue**（hcq2.py:374）：类级 `q_rewrite`（:375-395）是 03 篇机制的又一次复用——UPat 把 `Ops.CALL` 按语义分派到 `ctx.exec/copy/encdec/memory_barrier/exec_barrier/wait/wait_eq/timestamp/signal(write)/loop` 十余个方法，子类按硬件实现这些方法。`DepsTracker`（:215）的 `access_resources`（:220）按 (base, lane) 记录 (start, end, is_write, tag) 区间做缓冲区依赖追踪——多 queue 间同步的判据。周围一圈设施：`timeline`（:51）、`hcq_fence`（:72，等上一轮同 schedule）、`lockstep`（:90，多流步进对齐）、`LinkCtx`（:523，跨设备 kernel 链接）。

**ops_nv 裸金属**：`NVQueue(HWQueue)`（:105）分出 Compute/Copy/EncDec 三队列（:130/:188/:203）；`QMD`（:48）是 NV 硬件的 kernel 启动描述块；`nv_submit`（:98，"the ring gets a gpfifo entry for the cmdbuf"）把命令缓冲挂上 GPFifo 环（`GPFifo:333`）；`NVKIface:335` 有 `PCIIface`（:530）与 `MOCKIface`（:557，MockGPU 测试用）两个实现；`NVDevice(Compiled):565` 收口。寄存器访问靠 `nv_flags`（:38）与 `nv_iowr`（:41，ioctl 直写）。`support/nv/nvdev.py`（160 行）import `autogen.nv_regs`（:2——23.7 万行 autogen 寄存器定义的入口）并接 `NV_FLCN/NV_GSP`（ip.py:689 行，falcon/GSP 固件接口）；AMD 对称地有 `support/am/amdev.py`（424 行）+ `ip.py`（765 行），队列侧 `AMDComputeQueue:87`、AQL 变体 :427（注释：64 字节 aql packet 一 kernel）、`AMDSDMAQueue:469`、`KFDIface:554`（ROCm KFD）。

**elf.py 自研 loader**（89 行）：`elf_loader`（:16）校验 `ELFMAG`（:17）、按 Elf32/64 解析 section，`link_sym`（:9）用 ctypes CDLL 解析外部符号并重定位，`jit_loader`（:55）给 JIT 产物复用。自研而非 dlopen 的原因：HCQ 路线的 kernel ELF 要装载进 GPU 可见的设备内存，系统 loader 帮不上忙。

## 三、外部连接

- 上游：02 篇 `exec_hcq`（realize.py:184）按 `call.arg.hcq` 的 slots/kernels 调度执行；`get_runtime`（realize.py:107）构造 `Device[d].runtime(TinyELF.from_program(ast), links=...)`。
- 横向：hcq2.py:8 从 device.py 拿 `HCQ_RUNTIME_DEV/HCQ_DEVS/HOST_DEVS/UVM_DEVS` 分组开关；:14 反向 import realize 的 `lower_and_compile` 等——runtime 与 engine 的依赖是双向的（engine 定义 exec_hcq，hcq2 又要用 lowering）。
- 05 篇 renderer 的编译器封装住在本目录 `support/compiler_*.py`；`support/memory.py`（279 行）的 `TLSFAllocator/MMIOInterface/BumpAllocator` 同时服务 codegen 内存规划（04 篇）与裸金属 MMIO（ops_nv.py:7 import）。
- `ops_python.py` 的 PythonDevice（:187）是 CI 无 GPU 环境的语义基准（03 篇"living definition"）。

## 四、数据流

HCQ 后端一次 kernel 提交：02 篇 LINEAR → `lower_and_compile` 出 PROGRAM(BINARY) → hcq_link（:590-593，pm_link 走 walk 重写跨程序链接）→ 运行期 HWQueue 实例把 CALL 流经 `q_rewrite` 分派到语义方法 → 各实现把命令编码进自己的环形缓冲（NV：QMD+GPFifo entry，`nv_submit:98`）→ doorbell/信号量同步，DepsTracker 保证 queue 间 RAW 序 → 时间线（timeline/u64）供 exec_hcq 的 wait 分支回读耗时。裸金属初始化线：NVDevice 起动时经 PCIIface 枚举 BAR、nvdev.py 走 GSP/falcon 固件握手，全程用户态。kernel ELF 由 `TinyELF.from_program` 组织、elf_loader 装载进设备内存——dlopen 不出场。

## 五、设计决策

- **文件名即注册表**：`_Device` 扫 `ops_*.py`（device.py:25），零配置但意味着文件名是公共 API——重命名 ops_nv.py 等于删除 "NV" 设备。
- **monkey-patch 但有纪律**：注入只发生在 import 期、只 += 到预声明的挂点属性，Compiled 基类对这些表的存在与空态都有定义——比传统"运行中偷偷换方法"的 patch 可审计得多；代价是**后端 import 顺序影响表内容**，调试时要知道自己处在"哪些后端已 import"的状态。
- **q_rewrite 复用 IR 引擎**：命令编码也是 PatternMatcher，语义方法（exec/wait/signal…）构成稳定的"硬件 API 面"，新后端实现面小而清晰；代价是读 HWQueue 子类要在 IR 语义与寄存器细节间来回换脑。
- **自研 ELF loader + MockGPU**：`MOCKIface:557` 让无 NV 硬件的 CI 也能测命令编码正确性（MockGPU 线，DeepWiki 11.2 章有专述）——裸金属代码的可测性是设计出来的。
- **NV 与 AMD 双线对偶**：QMD/GPFifo vs PM4/AQL packet，两套硬件语汇映射到同一 HWQueue 协议——证明抽象选得对，也留下两份必须并行维护的硬件知识。

## 六、新人提示

1. 读后端顺序建议：ops_cpu → ops_cuda（厂商 SDK 直转）→ hcq2.py 的 HWQueue:374 与 DepsTracker:215 → ops_amd（HCQ 中等复杂度）→ ops_nv（最深）。一上来啃 ops_nv 会同时撞上 QMD/GPFifo/GSP 三个陌生领域。
2. 调命令流：`DEBUG=4` 打印生成代码后，HCQ 层再加 PROFILE 相关开关（exec_hcq 的 ProfileGraphEntry 链路）看时间线。
3. `Compiled.pm_encode +=` 这类注入只在后端模块**被 import 后**生效；自写工具脚本直接拼 Compiled 时若发现表是空的，先 `Device["CUDA"]` 触发惰性打开。
4. autogen 目录（23.7 万行寄存器定义）**统计与检索必须先排除**（ONBOARDING §7 勘误：27.2 万行 Python 中 autogen 占 87% 量级），否则任何代码统计都是幻觉。
5. 传家宝坑位：AGENTS.md 明言"别插内核模块"——ops_nv 的用户态路线是刻意的产品边界，动它之前先读 README 的相关章节与 docs。

---
*understand 流水线 explain 工人 · 核心链路组 6/6 · 2026-11-17*
