# ewokos（MisaZhu/ewokos）详解与可用性评估

> 评估日期：2026-12-06 · 样本：`/usr-data/data1/reverse/ewokos`（commit `1907182`，2026-12-06 20:18 +0800，depth-1；子模块 `hardwares`/`projects` 已拉取）· 许可证：**Apache-2.0**
> 方法：通读 README.zh.md、`docs/wiki/27-gpu.zh.md`、`28-kuda.zh.md`、`hardwares/nvidia/orin.nano/docs/{ga10b-3d-handover,gpu-accel-research}.md`、`projects/kuda/libs/kuda/src/{cubin,qmd,fatbin}.c` 源码 + 全仓规模统计（`find`/`wc`）。数字均来自源码树或其文档自述（文档自带"已测/源码/推断"标注，本评估照抄其标注）。
> 配套实证：`work/EWOKOS-XCHECK/`（把其 cubin 解析器编译成 oracle 跑本工作区 Blackwell 样本的交叉验证，见 §5.1）。

---

## 1. 一句话

**ewokos 是一个从零手写、面向"AI 时代边缘计算"的微内核操作系统（不是 Linux 的分支），署名作者 Misa.Z（misa.zhu@gmail.com；作者身份与所属机构本评估未核实），仓库自述为 AI 辅助开发（文档中留有大量"本会话/并行会话"的 agent 工作痕迹），最大特色是"没有内核态 GPU 驱动"——四个真实 GPU 家族（博通 VideoCore VI/VII、高通 Adreno 690、**NVIDIA GA10B Ampere**）全部在用户态直接编程，并在其上提供 GLES2/EGL、Vulkan 1.0、OpenCL 1.2 和 **CUDA driver API 源码级兼容层 KUDA**，每个 API 都带"永远在场的 CPU 参照后端"。**它与本项目的关系：不是可部署的产品，而是一座把"GPU 从加电到发射 kernel 的每一层"写成可读代码的公开参考实现，恰好补上我们前九轮逆向里三块只有二进制没有可读源码的地方——cubin `.nv.info` 语义、QMD 发射描述符、Ampere 的 Falcon/PMU/ACR 点亮序列。**

## 2. 它做了什么（分层详解）

### 2.1 规模（本仓库实测）
| 顶层目录 | 文件数（.c/.h/.S/.cpp/.rs/.py） | 行数 | 内容 |
|---|---|---|---|
| `kernel/` | 178 | 33,094 | 微内核核心：`proc.c` 4,271 / `ipc.c` 1,973 / `svc.c` 1,343 / `semaphore.c` 603 / `irq.c` 584 / `cap.c` 468 / `mm/{mmu,dma,shm,kmalloc,trunkmem}.c` / `smp/core.c`；架构层 aarch64 / riscv（+各 BSP 内的 arm32/x86） |
| `system/` | 3,384 | 3,304,717 | 用户空间：`basic`（init/core/vfsd/sdfsd/libc `libewoksys`）、`gui`（显示守护 `displaymand`、`g2dd` GPU 守护）、`xwin`（类 X 窗口系统 + 4 个 WM）、`network`（sshd/telnetd/httpd）——**含 vendored 第三方**（mesa GLSL→NIR 前端、zlib/wolfssl/FreeType 等） |
| `hardwares/` | 1,633 | 969,723 | 13 个机器移植：`raspix`（Pi3/4）、`raspi5`、`qcom/8gen3`（Radxa Dragon Q8B/SC8280XP）、`nvidia/orin.nano`（Tegra234）、`x86`、`virt.riscv`、`miyoo`、`lego.ev3`、`orangepi`、`x2lite.rk3128`、`clockwork/picocalc` |
| `projects/` | 6,953 | 3,401,202 | 大项目：`kuda`、`opengl`、`vulkan`、`opencl`、`llm`、`browser`、`sdl2`、`imgui`、`re3`（GTA III 反编译工程）、`macemu`/`minivmac`/`nesemu`、`git` 等 |

内核本体只有 3.3 万行——"小到 AI agent 能通读"是其设计目标之一（README《为什么 EwokOS 适合 AI 时代》）。

### 2.2 内核与系统模型
- **微内核**：内存管理（MMU + 动态 DMA/连续共享内存 `sys_dma`/`shm_contig` 按需分配）、调度、中断、IPC、信号量、信号、capability（`cap.c`）、SMP；架构层 ARM32/AArch64/RISC-V/x86。
- **用户空间服务**：`init` → `core`（服务注册表，允许驱动进程退出后被替换进程**重新注册同一服务 id**）、`vfsd`、`sdfsd`（ext3 带日志根文件系统，ext2 回退）、`displaymand`、`xserverd`、`netd/sshd/telnetd/httpd`。
- **原生 libc** `libewoksys`（叠在 newlib+libgloss 交叉运行时上，openlibm/softfloat）；AArch64 上有 `dlopen`/`dlsym`（内核强制按页 W^X）。

### 2.3 图形/计算栈：无 DRM/KMS、无内核模块的 GPU 驱动
```
应用: GLES2/EGL · Vulkan 1.0 · OpenCL 1.2 · KUDA          (projects/*)
      │ CPU 后端永远在场；GPU 后端按机器提供；着色器在设备上编译
      ▼
g2dclient ── IPC (/dev/g2d) ──► g2dd 守护进程（system/gui，2330 行，机器无关）
      │ bsp_g2d_*(2D)  bsp_g3d_*(3D)  bsp_cl_*(compute)
      ▼
机器 BSP 库 libvideocore(Pi) / libadreno(8gen3) / libga10b+VIC(Orin) ──► GPU 寄存器
```
三条不变量（27.1）：**零拷贝**（GPU 直接用调用者缓冲的物理地址；Adreno CB0 恒等映射；GA10B 有 GMMU 但喂 DMA 池）、**粘性诚实的回退**（GPU 路径一旦拒绝即锁存回 CPU，已提交的派发绝不重放）、**缓存纪律**（V3D L2+TMU / Adreno UCHE / GA10B FB 各自 clean/invalidate）。
着色器编译器**在设备上运行**：Pi 5/4 = mesa V3D 后端（NIR→VIR→QPU）；Adreno 690 = mesa freedreno/ir3 后端；**GA10B = 手写纯 C 的 NIR→sm_87 SASS 后端 `nvcompiler`（3,233 行，含编码器/寄存器分配/结构化控制流，"与 nvcc 13.5 输出逐位对齐 + 宿主差分 warp 模拟器 oracle"）**。

### 2.4 KUDA：CUDA driver API 源码级兼容层（核心 ≈4,088 行）
- **契约**：同样的 `CUresult/CUcontext/CUmodule/CUstream` 类型、错误码、`_v2` 别名，只把前缀 `cu*`/`CU_*` 机械改名为 `ku*`/`KU_*`；`KUDA_VERSION 12000`；M0 子集 = init/device/context/module/函数属性/显存/launch/stream/event/occupancy。**不做**：PTX JIT、array/纹理、图形互操作、统一内存、IPC、graph（一律 `KUDA_ERROR_NOT_SUPPORTED`）。偏差：进程级 current context、非线程安全、销毁上下文级联释放。
- **分层**：`libkuda.a`（机器无关：句柄存活判定走侵入式链表、参数打包 `pack_params`、occupancy）+ `struct kuda_backend` 虚表 + `libkudabsp.a`（每机器：镜像解析/设备模型/硬件提交）+ 弱符号兜底 `bsp_default.c`；**内置 CPU 模拟后端**（显存=带跟踪头的 malloc；kernel=算子的 C 孪生体，按 grid×block 逐线程调用，喂与 GPU 路径相同的打包参数窗口；真 cubin 可绑定孪生体做 ABI 交叉校验）。
- **Adreno 690 BSP**：模块是宿主端预编译的 `ops.q8b` 镜像（magic `"KUDQ"`，GLSL compute → mesa ir3 → 序列化 ir3 blob）；显存来自 64MB 物理连续 shm 池；发射延迟批处理（≤128 workgroup 攒 8 条一批，一个 doorbell 一个 fence）+ 链式 IB + ring 排队。算子集 = 一套 LLM decode 栈（gemv/rmsnorm/silu_mul/rope/attention_decode_gqa/q4k·q6k 量化 GEMV）。**实测**：Llama-3.2-1B Q4_K_M ≈50.7 tok/s、Qwen3-4B Q4_K_M ≈15.6–15.9 tok/s、量化 GEMV 42–45 GB/s（流式参照 46.69 GB/s）。
- **Orin Nano（GA10B）**：解析真实 nvcc sm_87 cubin → GMMU v2 上传 → GR compute 通道 **QMD v3.0** 发射（`ga10b_compute.c`，与 KUDA 共用 `cubin.c`/`qmd.c`），`vectorAdd`（1024 元素，4 block×256 线程）板级验证。

### 2.5 NVIDIA GA10B（Orin Nano）无 Linux 点亮——`libga10b`（9,798 行）
`hardwares/nvidia/orin.nano/docs/ga10b-3d-handover.md`（2026-11-24）记录的链路（**全部真板实测**）：
```
BPMP 电源/时钟/复位 → chip_id 0x17b、priv_sec_en 熔丝=1 → 熔丝拓扑 1 GPC/4 TPC/8 SM
→ ACR-GSP HS 启动（WPR1 carve-out）→ PMU RTOS 启动 + FBQ RPC(INIT_WPR_REGION, BOOTSTRAP_GR_FALCONS)
→ FECS/GPCCS HS 签名(0xaf88) → FECS ctxsw INIT_DONE → golden context 保存
→ compute 通道 → C7C0 QMD launch 真 sm_87 SASS → vectorAdd PASS
```
四个"根因级"卡点（对理解 NVIDIA 固件行为极有价值）：
1. **0x98 halt**：FECS/GPCCS 应用首件事是校验 HS 签名（falcon io 0x280/0x284 期望 `0xaf88`），签名由 **PMU bootstrap** 时写入——没有 PMU 的 ACR 直接 bootstrap 必卡。
2. **PMU RTOS 的调试打印是阻塞的**：日志环在 DMEM 末尾（元数据 `{read,write,size,magic=0xf007ba11}` 在 DMEM 最后 16 字节，实测 off=0xfc00 size=0x3f0），发布写偏移到 `queue_head(7)`(0x10a81c)、置 swgen1，**等 host 回写读偏移到 `queue_tail(7)`(0x10a83c)**；Linux nvgpu 的 ISR（`CONFIG_NVGPU_FALCON_DEBUG`）会服务它，纯轮询驱动不排空就永远等不到 FBQ 初始化。
3. **golden ctx**：非 MIG 路径必须先提交 4 个全局 ctx buffer（pagepool 0x20000 / bundle cb 0x3000 / attrib cb / rtv cb 0x80000）再走 sw bundle；每通道用 patch buffer 把 golden-VM 地址改写为通道 VM 地址。
4. **首次 compute launch**：CE 必须先于第一条通道 init；GR FE 的 class 按固定 subchannel 绑（3D=0，compute=1，i2m=2，2D=3）；最小方法序列取自 Mesa NVK：`SET_OBJECT → SET_SHADER_LOCAL_MEMORY_A/B → …NON_THROTTLED_A/B/C → SEND_PCAS_A(qmd>>8) → SEND_SIGNALING_PCAS2_B(3)`；**第一次 class error 后引擎进 faulted（engstat0 bit30），后续方法全被丢弃**——一次 boot 只能观察到一个坏方法。**cbank0 头部运行时布局**（nvcc SASS 从这里读运行时状态，cubin 里为 0，驱动 launch 时填）：`c[0x0][0x0]` blockDim.xyz、`c[0x0][0xc]` gridDim.xyz、`c[0x0][0x28]` R1 初值（线程栈指针）、`c[0x0][0x118]` 64 位全局地址基（.E 寻址），参数从 `param_base=0x160` 起。
路线依据（`gpu-accel-research.md`，2026-11-22）：唯一可行的开源驱动 = **OE4T/linux-nvgpu**（MIT 核心 + GPLv2 胶水，`include/nvgpu/hw/ga10b/hw_*_ga10b.h` 是"事实上的 TRM"）；open-gpu-kernel-modules 无 Tegra iGPU 支持；nouveau 无 GA10B。固件来自 L4T `nvidia-l4t-firmware` deb（NVIDIA 专有，不入 git）；"加密的 netlist 实为明文 region 表"。原估 6–10K LOC、M0 2–4 人月 + M1 3–6 人月；实际 11-22 调研 → **11-24 compute 与 3D 同时打通**（AI agent 会话开发）。

### 2.6 可复用的三个"纯 C 小解析器"（`projects/kuda/libs/kuda/src/`）
| 文件 | 行数 | 内容 | 与本工作区的关系 |
|---|---|---|---|
| `fatbin.c` | 93 | fatbin 容器遍历：16B 头（magic@0、header_size@6、payload_size@8）、条目 kind@0/ehsize@4/padded@8/**sm@28/flags@40**、压缩位 0x8000、cubin 条目头 64B / PTX 80B，"对照 nvcc 13.5 -fatbin 输出验证" | **与我们第一至四轮逆向出的布局逐字段一致**——独立第三方公开佐证 |
| `cubin.c` | 543 | cubin ELF64 解析：`EM_KUDA=190`；**EI_ABIVERSION ≤7 时 sm 在 e_flags[7:0]，≥8 时在 [15:8]**；`.text.<kernel>` + `sh_info` 高字节=寄存器数；`.nv.info` 属性解码（PARAM_CBANK 0x0a/FRAME_SIZE 0x11/MIN_STACK_SIZE 0x12/KPARAM_INFO 0x17/CBANK_PARAM_SIZE 0x19/EXIT_INSTR_OFFSETS 0x1c/CRS_STACK_SIZE 0x1e/REGCOUNT 0x2f；KPARAM_INFO 三元组：ordinal/offset/size 位域）；`.nv.shared.<k>`、`.nv.constant<N>[.<k>]`（≤64KB）、`.nv.global{,.init}` | 我们前七轮解到容器与 ELF 节层，**从未解过 `.nv.info` 属性语义**；它解释了我们第二轮量到的 `EI_ABIVERSION 12.9=7 → 13.1=8` 的含义 |
| `qmd.c` | 247 | QMD v3.0 位域打包（`NVC7C0_QMDV03_00`）：grid/block 字段、程序地址、寄存器数、barrier 数、local memory、cbuf 描述符（addr lo/hi、size>>4）、SMEM carveout、release0 semaphore、依赖 QMD、失效位；字段位宽取自 Mesa `clc7c0qmd.h`，语义取自 Mesa NAK `qmd.rs` | 我们从未触及的"launch 描述符"层的可读实现 |

---

## 3. 与本战役结论的对照

| 本战役结论（第九轮） | ewokos 的对应事实 | 关系 |
|---|---|---|
| NVIDIA GSP 固件 = 明文 RV64 ELF + 10 签名节（`gb20x/gb10x/gh100/ad10x/ga10x…`），Turing+ dGPU 把 RM 迁到 GSP-RM | Tegra GA10B **不走 GSP-RM**，而是 ACR-GSP（RISC-V）HS 启动 → PMU RTOS + FBQ RPC → FECS/GPCCS（经典 Falcon 引擎模型），零售片 `priv_sec_en=1` 必须走完整安全链 | 两种固件治理模型并存：dGPU = GSP-RM 集中治理；Tegra = PMU/FECS/GPCCS 分布治理。我们的 L0 报告"GSP 统一接管"应加此限定（见 §5.2 修订） |
| CUDA 兼容三档：天数源码级同名克隆 / 海光二进制 shim / 沐曦 `cu*→mc*` 改名 | **KUDA = 同一光谱之外的"最小实现"极限样本（"第四档"一词在 MASTER §8-3 专指摩尔线程 JSON 数据表映射，勿混）：源码级前缀改名 `cu*→ku*` + 核心/BSP 分层 + CPU 参照**，核心仅 ≈4K 行 | 证明"最小 CUDA driver API 兼容层"可以很小——KCCL/UCCL 做跨厂商 kernel 级测试时，这层比 dlopen 厂商 runtime 更可控 |
| `.nv_fatbin`/`.mc_fatbin`/`.hip_fatbin` 容器三模式 | `fatbin.c` 94 行走通 NVIDIA 容器；不处理压缩 cubin（0x8000 → 返回 ERR_COMPRESSED） | 格式互证；压缩路径仍以我们第七轮结论为准 |
| SASS 六代指令统计（sm_75→sm_120） | `nvcompiler` 手写 NIR→**sm_87 SASS** 编码器（Ampere 子集），与 nvcc 位精确对齐 | 为 Ampere SASS 编码提供一个公开的纯 C 对照实现（可用于校验我们对 sm_80/87 指令编码的理解） |
| 国产 GPU 适配靠厂商 SDK | Adreno 路径 = **GLSL compute → mesa ir3 → CUDA 形态算子**；即"没有原生类 CUDA 工具链的 GPU 也能拿到 CUDA driver API 门面" | 对**景嘉微/凌久微（Vivante/VeriSilicon + OpenCL 3.0 ICD）**与 MUSA 图形栈（Imagination Rogue compute）是可行的技术路线 |
| 报告纪律：结论带 [file+偏移] 锚、UNVERIFIED 标注 | 文档三标 **已测/源码/推断** + **"已排除假设表"（18 条，每条注明验证方式）** + 根因证据链（寄存器值） | 其"已排除假设表"是值得引入我们报告模板的实践（避免后来者重试死路） |

---

## 4. 能用上吗（分档结论）

**A. 立即可用（零风险，Apache-2.0，纯 C 无依赖）**
1. **cubin/fatbin 解析器 → 本工作区的独立 oracle**：编译 `cubin.c`+`fatbin.c` 做主机工具，对我们的 vectorAdd 六架构 cubin、sm_103 切片、libnccl 104 cubin 解出 `.nv.info` 属性（寄存器数/帧尺寸/参数窗口/cbank 尺寸），与第一轮 `cuobjdump -elf/-res-usage` 输出交叉验证，并检验 ABI 8 规则在 Blackwell 上是否成立（本轮已做，结果见 §5.1）。
2. **NVIDIA 固件/点亮知识地图**：`ga10b-3d-handover.md` + `ga10bd-audit/`（FIFO/runlist/CE、GR/FECS/golden ctx、ACR/Falcon/PMU、MM/FB init 四篇逐模块对照 nvgpu 的审计）是我们解读 `nv-kernel.o_binary` 符号（`_allocRpcMemDesc`/`clSyncWithGsp`/`confCompute*`…）与 GSP 固件行为（如"PMU 调试环需 host 排空"这类会卡死驱动的契约）的最佳公开导读。
3. **QMD v3.0 + 最小 compute 方法序列**：补上我们 NVIDIA 线缺失的"launch 描述符"层；公开源头是 Mesa `clc7c0qmd.h`/NAK `qmd.rs`，ewokos 给了纯 C 可读版。
4. **cbank0 运行时头部布局**（blockDim@0 / gridDim@0xc / R1@0x28 / .E 基址@0x118 / 参数@0x160）：可直接用来注释我们 NCCL/libtorch SASS 里的 `c[0x0][…]` 常量bank 读取。

**B. 可借鉴（中期，设计层面）**
5. **KUDA 的"核心 + 虚表 BSP + 弱符号兜底 + 永远在场的 CPU 参照"**与 UCCL/KCCL 的 provider 抽象同构：可借其思路做"同一 kernel 在 NV/MX/TS/HG 上语义对拍"的 driver-API 级测试夹具（CPU 孪生体作 oracle，无 GPU 也能跑 CI）。
6. **"GLSL compute → 厂商着色器编译器 → CUDA 形态算子"**：给无原生计算工具链的国产 GPU（景嘉微 JM9 系列、凌久微，均带 OpenCL 3.0 ICD）做一层 CUDA-driver-API 门面的现实路线；性能预期应按 Adreno 690 的量级（LLM decode 数十 tok/s）而非数据中心卡来估。
7. **文档方法论**：已测/源码/推断三标 + 已排除假设表 + "一次 boot 只能观察一个坏方法"式的实验设计，建议吸收进本战役报告模板（对应实践记录的"竞争解释/失败异常"字段）。

**C. 用不上 / 不要用**
8. **不能作为产品 OS**：无 Linux ABI、驱动与应用全是自有服务模型、13 个移植全是开发板/手机 SoC；麒麟的诉求是 Linux 栈内的多厂商 GPU 适配，ewokos 的内核与用户空间不可直接移植。
9. **固件再分发风险**：GA10B/Adreno 固件均为 NVIDIA/Qualcomm 专有 blob（仓库明确不带，用户自取 L4T deb / 从手机固件分区打包）——复用其驱动代码可以，随附固件不可以。
10. **覆盖面有限**：Orin 侧只验证了 FADD/LDG/STG/IMAD，无栈帧/共享内存/WMMA；KUDA 无 PTX JIT/graph/UMA/IPC；GPU 单进程独占（尚无常驻 daemon）。它不是"可跑 vLLM 的 CUDA 替代品"。

---

## 5. 本轮实证

### 5.1 交叉验证（只用本工作区自有工具 `readelf` + 第一轮 SASS dump；证据 `work/EWOKOS-XCHECK/cubin-abiver-flags.tsv`）
- **EI_ABIVERSION→SM 规则在本工作区 7 个 cubin 上全部成立**：nvcc 13.1（ABI 8）产物 `e_flags = 0x600SS04`（sm_75/80/90）/`0x600SS02`（sm_100/110/120），**高字节 = SM 号**；旧工具链（ABI 7）sm_52 `e_flags = 0x0340534`，**低字节 0x34 = 52**。这解释了本工作区第二轮量到的 `EI_ABIVERSION 12.9=7 → 13.1=8`——变的是 sm 字段位置（低字节 4→2 的语义 UNVERIFIED）。
- **cbank0 运行时头部布局在第一轮 `vectorAdd.sass.txt` 上直接印证**：首条指令 `R1 = c[0x0][0x28]`；`c[0x0][0x0]` = blockDim.x；参数指针 `c[0x0][0x160]/[0x168]/[0x170]`（`param_base = 0x160`）。
- **意外收获**：`.nv.capmerc.text.<kernel>`（`LOPROC+0x16`）+ 镜像节 `.nv.merc.*` **自 sm_100 起出现**（sm_90 仅新增 `.nv.compat`）——Blackwell cubin 的第二代码/元数据节组，语义待解（已列入遗留清单）。
- **未做（权限门控）**：把 `cubin.c`/`qmd.c`/`fatbin.c` 编译成主机 oracle 跑 libnccl 104 cubin 与 `cuobjdump` 对拍——权限分类器判定"运行外部仓代码"需用户显式授权；获授权后即可执行（工具规格已备好）。

### 5.2 对本战役报告的修订
- L0 报告 §3.1："NVIDIA 自 Turing 起把 RM 迁入 GSP" → 限定为 **dGPU（Turing 及之后的独立卡/数据中心卡）**；Tegra/Orin 的 GA10B 仍是 ACR + PMU RTOS + FECS/GPCCS 的 Falcon 引擎模型（依据：ewokos `gpu-accel-research.md` §3.2 引 nvgpu `nvgpu_init.c:933 finalize_poweron`；GSP 固件签名节 `ga10x` 指 Ampere dGPU 家族 GA100/102 而非 GA10B——此句为推断，UNVERIFIED）。
- L2-L3 报告 §1"GPU 厂商用户态驱动"表可增一行：ewokos `libga10b` = 公开可读的无 Linux 用户态 NVIDIA Ampere 驱动（9,798 行），作对照实现。

### 5.3 证据索引
- 仓库：`/usr-data/data1/reverse/ewokos`（302MB + 子模块 hardwares 260MB / projects 272MB）
- 关键文件行数：`projects/kuda/libs/kuda/src/{cubin.c 543, qmd.c 247, fatbin.c 93, backend_sim.c 396, api.c 341, module.c 303, launch.c 172}`；`hardwares/nvidia/orin.nano/system/libs/ga10b/*.c|*.h` 合计 9,798 行（`ga10b_gr.c` 1,816 最大）；`nvcompiler/*.c` 3,233 行
- 文档：`docs/wiki/27-gpu.zh.md`、`28-kuda.zh.md`；`hardwares/nvidia/orin.nano/docs/{ga10b-3d-handover.md 466 行, gpu-accel-research.md 194 行, nvcompiler-handover.md 253 行, vic-2d-handover.md 254 行, display-4k-handover.md 329 行}`、`ga10bd-audit/{01-fifo-runlist-ce,02-gr-fecs-golden-ctx,03-acr-falcon-pmu,04-mm-fb-init-order}.md`；`hardwares/qcom/8gen3/docs/{q8b-kuda-test-flow, q8b-kuda-gemv-optimization, q8b-rebuild-llm-report-20261201}.md`
