# CUDA 软件栈逆向分析 · 进度台账

任务：逆向分析 CUDA 软件栈（多工具线：cuobjdump/nvdisasm + Ghidra 12.2 + rea v7.0.0 + craft-anything-cli）。
开工 2026-11-03 18:10。工作区 `/usr-data/data1/reverse/cuda-stack/`。

## ⚠️ 第九轮认领公告（2026-12-04 09:33，TASK-fullstack.md 新令：国产厂商 × NVIDIA 全软硬件栈全方位逆向）

- **本会话认领**：将逆向范围扩展为 **8 厂商（NVIDIA / 海光 DCU / 沐曦 MetaX / 天数 CoreX / 昆仑芯 XPU / 摩尔线程 MUSA / 景嘉微 JM / 凌久微 LJM）× 5 层全栈（L0 硬件 PCIe·固件 → L1 内核驱动·IOCTL → L2 用户态驱动·HAL → L3 运行时·编译器·ISA → L4 数学库·SHMEM·通信·框架）**。
- **新增工具接入**：`/usr-data/data1/reverse/craft-anything`（已更新至 `0d0d6c47`，纯 Rust `craft-anything-cli` 构建至 `/home/lwz/.cache/craft-anything-target`）+ `/usr-data/data1/reverse/rea`（已更新至 **v7.0.0** `d0e94a19e`，含全新 `src/gpu/` CUDA/ROCm/OffloadBundle 解析器，`node_modules -> /home/lwz/.rea-nm` 已构建完成）。
- **生产保护红线**：节点 14（MetaX N260 跑 vLLM 56GB）、节点 18（海光 K100_AI VRAM 74-79%）在产——严禁动内核模块/MMIO 写/重启容器，全程只读观测+样本拷贝本地分析。
- **产出布局**：`reports/L0-HW-FIRMWARE-REPORT.md`、`reports/L1-KERNEL-DRIVER-REPORT.md`、`reports/L2-L3-RUNTIME-COMPILER-REPORT.md`、`reports/L4-MATH-COMMS-FRAMEWORK-REPORT.md`、`reports/MASTER-GPU-FULLSTACK-REPORT.md`，最终归档 `~/ai/work4ai/讲透宇宙/03-查/讲透国产GPU栈逆向/`。

### 第九轮 Phase 0-2 战果（2026-12-04 09:22-09:55）

- **工具链更新全绿**：`craft-anything` `52f1daa→0d0d6c47`（12-03）+ `rea` `1bd5c5c87→d0e94a19e`（**v7.0.0**，12-04 09:18）；两者均已本机编译验活：
  - **rea v7.0.0**：编译须 Node ≥24.22.1（`.nvmrc` 钉版；本机 22.23.2 被 `EBADENGINE` 拒）+ **`@tsrs` 原生包要 glibc ≥2.34（本机 20.04 glibc 2.31 → `run-typescript.mjs` 崩）→ 绕行=纯 JS `tsc -p tsconfig.build.json` 手动跑 `compile` 流水**；源码在 noexec 盘，构建必须走 exec 分区 worktree `/home/lwz/.cache/rea-work`（`node_modules -> ~/.rea-nm` 软链不够，esbuild 仍 EACCES）；入口=`node /home/lwz/.cache/rea-work/scripts/rea.mjs <cmd>`。**新 `inspect-gpu-code-objects` 命令实测**：vectorAdd.fatbin 7 对象（sm_75/80/90/100/110/120 cubin + PTX zstd `0x8011`）全中；librccl.so 五 gfx 成员全中；**对沐曦 `.mc_fatbin` 与天数 `.nv_fatbin`(自研 magic `0x20160329`) 返回 `unsupported`（rea 盲区=自研容器，自研 `tools/fatbin_parser.py`/`tilebc_parser.py` 仍是主力）**；`inspect` 命令需要 Ghidra/Hopper/IDA/Kuna provider（本机 arm64 无 Ghidra → 用 craft-anything 原生引擎补位）。
  - **craft-anything-cli 0.7.0**：rustc 须 ≥1.97（本机 stable 1.95 → `rustup update` 后 1.100.1，**`rustup update` 默认自更新被 rsproxy 卡死，必须 `--no-self-update`**）；**`aws-lc-sys` 拒 GCC 9.3（memcmp bug 95189）→ `CC=clang CXX=clang++` 编译通过**；产物 `/home/lwz/.cache/craft-anything-target/release/craft-anything-cli`（38MB，`--deep` 模式开放全部 native 工具）。
- **Phase 1 (L0) ✅** `reports/L0-HW-FIRMWARE-REPORT.md`：8 厂商 PCIe BAR/能力位矩阵 + 四大 BAR 血统派（AMD 三 BAR：海光/沐曦；NV 控制优先；MTT 48-VF SR-IOV；天数极简双 BAR 双芯板）+ **三家国产卡共享同源 PCIe Vendor Cap `ID=0002 Rev=4 Len=100`**（沐曦/天数/摩尔线程）+ **沐曦 N260 与 C500 同硅片 MXC500 分档**（`mx-smi` Chip Name 实证）+ 沐曦片上 **RISC-V 系统控制核**（`GLB_RISCV_APBCLK`）+ **NVIDIA GSP 固件=明文 RV64 ELF `.fwimage`+10 签名节覆盖 gb20x/gb20y/gb10x/gb10y/gh100/ad10x/ga10x**（590.48.01 首见 `gb10y`/`gb20y`）+ **海光六代 VBIOS 路线图 `$PSP` 目录表解析（与 AMD PSP 目录同构）**+ MEC/RLC/SDMA/SMC 微码 + ASIC 分阶段镜像 + **HSW PCIe Switch 固件 `ps3_image_package`**；昆仑芯 KL1/KL2 MCU FOTA；证据 `work/L0-hw/`。
- **Phase 2 (L1) ✅** `reports/L1-KERNEL-DRIVER-REPORT.md`：6 套内核驱动全景——NVIDIA（14 NV_ESC + **84 UVM IOCTL** + `nv-kernel.o_binary` 17,481,944 B 符号未 strip + SPDM）；**海光 `hycu.ko` 133MB 全 DWARF + 29 PCI DID 三代路线图（6210 K100→63xx K200→64xx BW3000）+ KFD 私有增量（CRIU/`/dev/mkfd`/hyuds/国密 SM2/SM4）+ `hsw.ko` vSwitch + `hy-extra.ko` AER**；**沐曦 `metax.ko` 85 PCI DID + C600/C600U 新代符号（`mxc600_*` 292 > `mxc500_*` 251）+ DNOC 邮箱通 RISC-V SMP/CCX + `/dev/mxcd` 双节点 + 内核 SHMEM/MetaLink/RDMA doorbell + 国密 SM2/SM4**；**天数=纯 misc 零 DRM + `itr_kernel.o_binary` 11.6MB 混合闭源 + 6 枚微码 + 50+ `AIP_*` IOCTL 全表（VMM/P2P/SVA/IOPF/KVM vGPU）+ Xilinx FPGA 原型 ID 化石**；**景嘉微 mwv207 双层混淆拆穿（Vivante Galcore `gck→jmk` 前缀改名 + 词典随机标识符）+ 13 DRM IOCTL + JM9100→9300 谱系 + HAPS 仿真 ID**；凌久微 VeriSilicon VPU/VCMD 融合；证据 `work/L1-kmd/`。
- **生产保护零违规**：全程只读（`lspci/modinfo/nm/readelf/mx-smi/hy-smi`），未动任何模块/容器/MMIO；节点临时解包目录 `/tmp/ixdrv_ro*` 均即用即删。
- **Phase 3 (L2-L3) ✅** `reports/L2-L3-RUNTIME-COMPILER-REPORT.md`：CUDA Driver API 克隆光谱（天数 469/695 同名仅 `cuMemcpyHtoHAsync_v2` 私有 / 海光 shim 523 cu*→`libgalaxyhip` 770 T hip×674+du×23 / 沐曦 `mc*` 890 T / 昆仑芯 `xpu*` 57）；craft-anything-cli aarch64 伪 C 读出 CoreX `cuInit→cixdrvInit`；沐曦 `macainfo` HSA 画像（104AP×4PEU/wavefront64/L2 8MB）+ mxcc=Clang19+MLIR；海光 `dccturing`/`dushmem`/`hydmi_mig`；昆仑芯 SINGLE/CLUSTER 双模型 + CCIX + cgroup HBM 配额 + **ioctl cmd 非标编码（type 0xce/0xcf，SDK 构建 nr 至 0x92、paddle 构建至 142）**；本机麒麟 ≥10 家国产 GPU 用户态栈（MT.icd/INNO.icd/IMG 双品牌等 10 个 OpenCL ICD）；**rea v7.0.0 `inspect-gpu-code-objects` 盲区=沐曦 v7 bitcode 与天数自研 magic 容器**。
- **Phase 4 (L4) ✅** `reports/L4-MATH-COMMS-FRAMEWORK-REPORT.md`：五家数学库规模矩阵（沐曦 `libmcblasLt` 1.5G/`mcFlashAttn` 1.4G bitcode 税 vs NV AOT 480M；天数 cuBLAS 同名再实现内嵌 `ivcore-1-1-0`+NVVM sreg 串+`libdynamiccompile` 23,320 导出；海光 hipdnn+MIOpen 双轨）；SHMEM 血统单一（dushmem 1475 T/mxshmem 1072 T 皆 NVSHMEM 架构复刻）；**BKCL=自研环形非 NCCL fork**（`baidu::xpu::bkcl`，41 T+333 W C++ mangled）；框架适配两哲学（vllm-metax 分叉镜像 vs `vllm_iluvatar` 猴子补丁 Triton→ixtral/xformers→ixformer）；FlagCX=NCCL 内核+MUSA/HCCL/CNCL 插件（nccl×519/musa×12）。
- **Phase 5（总报告）✅** `reports/MASTER-GPU-FULLSTACK-REPORT.md`（执行摘要/全栈矩阵/十大交叉洞察/反哺清单 5 条/遗留清单 7 项/两轮抽验记录）。
- **独立抽验两轮闭环（生成/评估分离，councillor×2）**：
  - 第一轮 16 条硬结论 → 7 好 / 1 坏（`NV_ESC_*` 14 个的文件归属：实为 `nv-ioctl-numbers.h` 12 + `nv-ioctl-numa.h` 2）/ 8 不可验——**根因=证据只在主会话上下文未落盘（MR-1.1 违例），审查者无 Bash 无法复采**。
  - 整改：补落盘 `work/L0-hw/{node13-gsp-verify,node13-mxsmi-verify,node14-mxsmi-verify,node18-hygon-verify}.txt` + `work/L1-kmd/{nv-ioctl-verify,hygon-kmd-verify,corex-driver-verify}.txt`（GSP 全节表、`$PSP` 四代目录 dump、hy-smi 固件版本、hycu/metax 精确 `nm` 符号+地址、ix-driver `firmware/` md5、`aip_ioctl_nr.h` 关键行、C500/N260 时钟树与功耗墙）。
  - 第二轮清单 10/10 VERIFIED + 一致性扫描零残留；另揪出 7 处清单外残留（ix-driver 双 md5 口径、C500/N260 时钟采样对象、`nv-kernel.o_binary` 精确 17,481,944 B/16,358 符号、`.run` 字节数 8,943,206）→ 已全部整改并回写。
  - 整改中新增发现：`mkfd_ioctl_create_hyuds_conn@0xd32a0`（mkfd 侧 UDS 入口）；天数 `AIP_IOCTL` 实到 232（`AIP_DEBUG_IMAGE_*` 204~213 直操 JPU 寄存器/Huffman 表）+ 第二枚举 `ITR_CTL_IOCTL`（`ITRCTL_MEMLINK_{FILL,GET}_PFN_LIST`/`ITRCTL_XID_OCCUR`），头注"ioctl num cannot exceed 255"；GSP `.fwversion` 节 ASCII=`590.48.01`。
- **归档完成**：`~/ai/work4ai/讲透宇宙/03-查/讲透国产GPU栈逆向/{MASTER,L0,L1,L2-L3,L4}-*-REPORT.md + TASK-fullstack.md + evidence-r9/（21 文件 + EVIDENCE-MANIFEST.md5 + tar.gz）`，README 已追加第九轮索引。
- **第九轮钉版坑**：①**证据必须当场落盘**——主会话上下文里的输出对独立审查者等于不存在，长战役每条硬结论配一个 `work/` 文件；②councillor/Explore 类只读代理无 Bash，复审任务书只能指向磁盘证据；③rea v7.0.0 构建=Node 24.22.1 + glibc≥2.34（或手动 `tsc` 绕 `@tsrs`）+ exec 分区 worktree；craft-anything=rustc≥1.97 + `CC=clang`（GCC 9.3 被 `aws-lc-sys` 拒）；④`rustup update` 走 rsproxy 必须 `--no-self-update`；⑤`LANG=C readelf` 才能英文 grep；⑥f-string 内禁反斜杠——远程 python 片段写临时文件而非 `python -c` 嵌套引号。

### 第九轮续（2026-12-04 11:45 起，用户令"继续"——遗留清单四项只读深挖）

- **认领**：摩尔线程驱动安装属非只读生产操作未动；A 昆仑芯 ioctl 表 / B 海光 DWARF / C MUSA 用户态+沐曦 IR / E 天数闭源核四线推进，第三轮 councillor 复审 + 归档同步收尾。
- **A 昆仑芯 ✅**（glm-5.3 `fixer` 写 `tools/xpu_ioctl_map.py`，capstone）：`libxpurt` 43 个 ioctl 调用点全部解出 `%esi`（PLT 桩 0x54b0），31 个 nr / 36 个唯一 cmd；编码定版=`[dir:2][size14:14][type:8][nr:8]`，type `0xce` 常规通道（`/dev/xpu%d`）/`0xcf` ctrl 通道（`/dev/xpuctrl`），size14=基值 `0xEED`+`0x10`（搬运/分配类）+`0x100`（启动类）标志位（非结构体大小）；nr→API：`0x29` SingleLaunch/`0x2a` Wait/`0x2b` BatchLaunch/`0x2c` ProfLaunch（≥驱动 2.0）、`0x33-36` 事件族/`0x3f` QDevInfo（≥3.0）、`0x07/08` malloc/free、`0x0b/0c/0d/0e/13/14` memcpy 族、`0x15` set_numvfs；死代码簇 `0x40/41`。**两版 libxpurt 并存**：SDK 4.31.0（171,232B，43 站点）vs paddle 镜像（195,288B，45 站点多 4 枚 cmd）。`defs.h` 型号枚举：K100/K200→R100/R200/R200-8F/8FS/R300/R420→RG800/RG800-PRO/RM80 + SR-IOV PF/VF 一分一/二/三（`*_SRIOV_VF_ONE_OF_{ONE,TWO,THREE}`，`defs.h:158-216`）+ **KL3 新型号**。
- **B 海光 ✅**：`hycu.ko`（md5 对账 5 个 .ko 全中）拷本地，**`llvm-dwarfdump --name -c`（LLVM 10，2.8s/次）直出 49 个 KFD `_args` 结构体 + 11 个 mkfd 结构体**（本机 gdb 读该 DWARF core dump）；头文件血统 `rock-6.4.0-V1.7.0.20260810/build/gpgpu.x-0/include/uapi/linux/kfd_ioctl.h`，海光私有块 L1664–L1870：SM4 `{key_addr,key_len,gpu_id}`、`mp_install_sm4` 成对 `{enc,dec}_key_{cipher,handle}`、`coredump`、`ttrace`、`create_hyuds_conn{fd}`、`set_process_vgpu_vrambind{gpu_id,vgpu_id_mask}`、`flush_hdp`；**`/dev/mkfd` = 管理面**（24 处理器：vGPU=CU 掩码+VRAM 限额+分组、`regs_op` 经 SE/SH/instance bank 或 ME/pipe/queue ring、`security_cmd` 固件命令透传 + `fw_err`）。
- **C1 摩尔线程 MUSA 用户态 ✅**：本机麒麟 `/usr/lib/aarch64-linux-gnu/musa/` = **Imagination PowerVR Rogue DDK 血统**（`libsrv_um` 的 `BridgeRGX*`、`libusc` 的 `compiler/usc/volcanic/backend`、`libufwriter` 37.7MB 内嵌 LLVM/Clang、`librogue2d_api`）+ Mesa GL；内核驱动与 MUSA 计算运行时仍无样本。
- **C2 沐曦 `.mc_fatbin` ✅ + 勘误第八轮**：532 个 ClangOffloadBundle v7（各 7 成员）全量索引；**AOT ELF 614MB（69%）+ bitcode 274MB（31%）双轨**（"bitcode-JIT 单轨"作废，metax/dtk/corex/L4/MASTER 五处已打勘误标记）；最大 bundle xcore1600 ELF 11.35MB（`e_machine 0xfd`、ET_DYN、`.note` owner MetaX type 0x30 MessagePack=HSA v4 元数据同型、1951 FUNC：`_Z19_AllReduce_HPFC32…<FuncSum,mccl_bfloat16>` 等）；bc→`llvm-dis` 49MB IR（989 define）：**`llvm.mxc.{barrier 13153,sethwreg 5473,gethwreg,cvt.pk.*f8*,dispatch,wb.l2,arrive}` + `metaxgpu_kernel`/`metaxgpu-*` 属性族 = AMDGPU 后端 fork**；addrspace(3) 59,674/(5) 21,345/(4) 20,084/(1) 963；内核单参数 `fcinfo`（264B）。
- **E 天数闭源核 ✅（符号/DWARF 级）**：开源壳 `itr_ioctl.c:57-78` 做 `cmd` 整字精确匹配（"maybe umd and kmd are not compatiable"[sic]）→ 闭源 `itr_lib_ioctl`；闭源核自带 DWARF，1744 FUNC/240 OBJECT，**58 `itr_ioctl_*` + 2 `itr_sub_ioctl_tool_*` + 10 `itrlink_ioctl_*`（IXLink）**；ops 表族 `{mr,qs,cq}_dcpu_pkt_ops`/`{bi,mr}_cp_pkt_ops`/多级页表 `l3pt/lxpt/l0pt_ops`/P2P 三路径；Ghidra 反编译未开。
- **⚠️ 事故记录（诚实，证据 `work/INCIDENT-20261204-node13-oom.md`）**：12:10:13 **节点 13 发生全局 OOM**——由在产 `VLLM::Worker` 进程触发 oom-killer，被杀的是本会话的失控脚本（`python3` PID 2811401，anon-rss 660,935,832 kB ≈ 627GiB；另一只 PID 2812740 ≈ 331GiB 由我 12:11 手动 `kill -9`）。根因=沐曦 bundle 解析脚本把 24 字节魔数当 16 字节 → 条目数读到 `"LE__"`（≈15 亿）→ 列表爆炸；第二版（上界校验在但偏移仍错）与第一版并存致 ~940GiB。**影响**：被杀进程是本会话脚本而非业务进程，12:47 复查在产 GPU 进程（`VLLM::EngineCore` 9462 / `VLLM::Worker_TP0_EP0` 10440 / `VLLM::Worker_TP1_EP1` 10513 等）全部仍在、load 0.06；**但在产 vLLM Worker 在 12:10:13 前后经历了主机级内存耗尽（OOM 由其分配触发），是否出现请求卡顿/超时未知，需业务侧回看 12:09–12:11 日志**。纠正：远程解析器一律 `ulimit -v` + 头字段上界校验 + 先打单样本诊断再全量 + ssh 超时后立即查遗留进程；大文件优先 scp 本地解析。
- **本轮钉版坑**：⑦`clang-offload-bundler --list/--unbundle` 只认**首个** bundle——多 TU 串接的 fatbin 节必须自解析（v7 条目头 24B：`Offset/Size/IDLength/reserved`，ID 紧随无对齐，全零条目=表尾，数据区 0x1000 对齐），否则得出"只有 bitcode"的错误结论（第八轮勘误即此坑）；⑧节点 13 root 的 PATH 无 `python3`（dnf 损坏）→ 用 `/opt/py311/bin/python3`；⑨本机 gdb 读 133MB DWARF 直接 core dump → `llvm-dwarfdump --name`（LLVM 10 有名索引）；⑩`objdump` 把 strip 库的调用点归到前一个动态符号标签，不可据此命名函数——用 capstone + 导出符号 ∪ 直接 call 目标切函数；⑪`readelf` 中文 locale 下 grep "Type/Machine" 全空 → `LANG=C`。

### 第十轮（2026-12-06 20:28–22:10，周日，用户三令："找相应的容器 / 结合 MisaZhu/ewokos 详解做了什么、能用上吗 / 为什么没继续完成所有 → 继续完成所有"）

- **对"为什么没完成所有"的归因（④条件与假设不一致）**：上一轮把"装驱动=非只读"错误外溢成"整条线不能动"，没先找只读替代路径（容器/软件源）。本轮纠正。复盘见 `PRACTICE-RECORD-r10.md`（十六字段）。
- **R10-A 找容器 ✅**（证据 `work/L2-l3/registry-survey.txt`）：四节点本地镜像 146 个零命中；麒麟内部 Harbor 12 关键词零仓库；Docker Hub 直连不通、daocloud 白名单拒 `cambricon/*`；**打通两条匿名渠道**——`registry.mthreads.com/mcconline/*`（SDK 三层镜像 5.2.0、PyTorch 37 tag、TrainingSuite 12 tag 含 `_hygon` 变体）与 `swr.cn-south-1.myhuaweicloud.com/ascendhub/cann`（700 tag）；本机 docker socket 无权限 → glm-5.3 子代理写 `tools/oci_pull_extract.py`（registry v2 匿名 token + blob sha256 校验 + OverlayFS whiteout 选择性解包、去可执行位）解出 **MUSA SDK devel 6,469 条目/15.2GB** 与 **CANN 9.2.2-a3 73,339 条目/11.2GB**（MANIFEST `extracted_files` 口径含目录，各层文件计数之和 5,981 / 64,985）（`samples/musa/`、`samples/ascend/`，MANIFEST 每层 sha256 通过）。寒武纪/壁仞无匿名渠道（登录墙/403）→ 取开源面 `mlu-ops`（82 个 BANG C kernel 源）+ `torch_mlu`，顺带 `torch_musa`（`/usr-data/data1/reverse/cambricon-oss/`）。
- **R10-B 本机 MUSA 包 ✅**（`work/L2-l3/musa-kylin-pkg.txt`、`samples/musa/kylin-musa-deb-2.7.1/FILES.md`）：麒麟 `musa` 包=纯用户态图形/媒体驱动（Vulkan ICD `libVK_MT`、OpenCL、Mesa DRI、Xorg `mtgpu_drv`、GBM、`mthreads-gmi`+`mtml`、ALSA UCM），内核驱动名 `mtgpu`（仍无渠道）；`/usr/lib/kgc` 是麒麟多厂商图形编译器插件目录（icube/inno/xdxgpu）非 MUSA；2.7.1 deb 新增 VPU 编解码栈（`libvideo/libencode/libcapture_musa`，内嵌 `mfx_lib/_studio/MTDecodeAPI` + `mediasdk_build_info` = Intel Media SDK 目录结构同源）与 `libMT_SPIRV-Tools`（Khronos SPIRV-Tools v2024.2）。
- **R10-C ewokos ✅**（`reports/EWOKOS-ASSESS.md`，仓库+子模块克隆至 `/usr-data/data1/reverse/ewokos`）：从零微内核 OS（内核 3.3 万行、13 机器移植、Apache-2.0），无 Linux 内核驱动的用户态 GPU 栈（VideoCore VI/VII/Adreno 690/**NVIDIA GA10B**）+ GLES2/Vulkan/OpenCL/**KUDA**（CUDA driver API `cu*→ku*` 源码兼容，核心 4,088 行）；Adreno 690 LLM decode ≈50 tok/s（文档自述）；**无 Linux 点亮 Ampere**（ACR-GSP HS→PMU RTOS→FECS/GPCCS→golden ctx→QMD v3.0 发射真 sm_87 cubin）。**交叉验证（只用自有 readelf + 第一轮 SASS dump，`work/EWOKOS-XCHECK/`）**：EI_ABIVERSION 8→sm 在 e_flags[15:8] 的规则在本工作区 7 个 cubin 全部成立（解释第二轮量到的 12.9=7→13.1=8）；cbank0 头部布局（`c[0x0][0x28]`=R1、`[0x0]`=blockDim、参数 `0x160/0x168/0x170`）在 `work/dumps/vectorAdd.sass.txt` 逐项印证；**新线索** `.nv.capmerc.text.*`+`.nv.merc.*` 节组自 sm_100 起出现。**未做（权限门控）**：编译运行其 `cubin.c/qmd.c` 作 oracle——权限分类器判定需用户显式授权"运行外部仓代码"。
- **报告回写**：L2-L3 §5（容器渠道/本机 MUSA 包/寒武纪开源面/ewokos 交叉验证/MUSA SDK 5.2.0 全解剖/CANN 9.2.2 全解剖）、L4 §6（通信库血统三分型定型：**摩尔线程 MCCL 2.30.4 = NCCL 2.30 fork + 机械改名**；昇腾 HCCL 自研 C++）、MASTER §4 遗留表更新 + §8 第十轮、EWOKOS-ASSESS.md 新建。
- **本轮失败与异常（四义归因）**：①子代理被 1302 击杀（④外部限流）→ SendMessage 复活失败"No transcript found"→ 主会话接手盘点；②子代理 INVENTORY 路径解析 bug 把全部关键库误报"无解出"（②设计缺陷）→ 主会话独立复核纠正并在文件头加警示；③"编译运行 ewokos 代码"被权限分类器拒绝（④条件不一致：用户未显式点名）→ 挂起待授权，不绕过；④多次 Bash 调用撞分类器瞬时限流（③）→ 稍后重试；⑤本机无 `xxd`、mawk 无 `strtonum`（③）→ 改 python 解析；⑥python 替换脚本因中文引号撞 ASCII 双引号语法错（②）→ 改用 Edit 工具精确替换；⑦`mcclras` 先误判为汇编器，经 strings 纠正为 "MCCL RAS client"（①假设不成立，已改）。
- **钉版坑**：匿名拉 OCI 镜像不依赖 docker——registry v2 `Www-Authenticate` 取 token、manifest list 选平台、逐层 blob 校验 sha256、按前缀解包并处理 `.wh.` whiteout；`registry.mthreads.com` 目录列表被禁但按仓库名可查、项目名是 `mcconline`；Ascend Hub 只有南向 `swr.cn-south-1` 可匿名；`dpkg -c` 路径带 `./` 前缀、第 6 列才是路径；`dpkg -L` 输出是单字段路径（awk `$3` 为空）；`dpkg-deb --fsys-tarfile | tar -xO ./path` 可免解包读单文件。

## ⚠️ 第八轮认领公告（2026-11-11 18:25，TASK-vendor.md 新令：国产三厂商通信库逆向主线）

- **本会话认领**：天数 corex / 沐曦 metax / 海光 dtk 三厂商**通信库+runtime** 样本拉取（→ `samples/<厂商>/`）与逆向（→ `reports/<厂商>-REPORT.md`，[file+偏移] 锚规范）；NVIDIA 对照线（节点 13 ghidra）低优先续推。
- 与第七轮（11-06 已收官）无重叠：第七轮=工具链/fatbin/编译器线，本轮=**通信库线**（libnccl 国产对应物：ixccl/mccl/hccl 血统链+ABI diff+能力探测面+协议常量）。
- 其他实例若计划动 node14/<内网地址> 的国产镜像或本工作区 samples/reports，请读此公告避让。本会话节点操作**只读优先**（docker create+cp 提取，不改镜像；/tmp 临时提取物用完即清）。
- 台账纪律：每发现立即落盘（reports 增量写）；每阶段完成即回写本文件。

### 第八轮进度（2026-11-11 晚，18:20-18:26 首段 → **18:26 整机死机 21:29 恢复** → 21:4x 断点续跑）

- **首段战果（死前 18:23-18:26）**：①node14/node18 摸底完成（corex 5.0.0 镜像 558e5793eb4c / metax 镜像 a93d0eadb7f1 / dtk 宿主 /opt/dtk-26.04.1；UCCL provider 表对照=ts:libnccl.so.2+libcudart.so.10.2 / mx:libmccl.so+libmcruntime.so / hg:librccl.so.1+libamdhip64.so）；②corex 关键发现：**ixccl=NCCL 2.28.9 源码 fork+nccl→ixccl 机械改名**（NVIDIA 版权头保留+版本戳链 v21700/v22200+ar 238 成员=上游源文件名+net_v6-v11/tuner_v2-v5/profiler_v1-v5 插件面+DOCA GPUNetIO）；**nccl.h(406B)=shim→ixccl.h+IX/mapping_nccl.h 编译期宏映射**（IX/ 19 头=CUDA→IXSDK 全工具链映射）；SONAME 保留 libnccl.so.2+双命名空间（nccl\* 53 兼容导出+ixccl\* 57+pixccl\* 55 探桩=pnccl\* 国产对应，pnccl\* 0 个）；私有扩展 ncclTeam\*/LLA2A/GinBarrier/LsaBarrier 以 nccl\* 原生前缀导出；libixsysnccl.so=profiler v5 插件宿主（ixcclProfiler_v5@0x20160）。
- **死机损失=零**（libmccl/libnccl/librccl 三个 .so 均死前传完且 md5 对上；截断的 libmcruntime 与漏件 21:49 续传补齐全 md5 验收）。**教训：corex 发现死前未落盘，靠会话摘要重建**——「每发现立即落盘」执行不严，本轮起每 2-3 个发现强制写盘。
- **样本终态（samples/，全 md5 验收 ✅）**：corex/（libnccl.so.5.0.0.2289 146MB+libixsysnccl.so+ixccl.h/nccl.h/IX 4 头+libcudart.so.10.2.89+libnvrtc.so.10.2.89+host/{libcuda.so.1 15MB,libixml.so,ixsmi}+ar 清单）；metax/（**libmccl.so 815MB**+libmcruntime.so 76MB+libmxshmem_host.so 46MB+mccl.h 653 行+cu-bridge-nccl.h+driver/libmxsml.so.2.3.4）；dtk/（librccl.so.1.0 173MB+libgalaxyhip.so.5+hy-smi+rccl.h shim(AMD 2022 版权)+rccl-real.h 1183 行）。
- **reports/corex-REPORT.md v0.1 已落盘**（血统链 CONFIRMED+ABI 导出面+能力探测面+libixsysnccl 定性；待办：gin/enhcompat/ce_coll 上游归属甄别——上游 v2.32.3 仓也有 src/gin/，死前"天数私有"初判存疑）。
- **21:5x 起新令（用户）**：断点续跑 NVIDIA 栈逆向线。国产三厂商报告（#4 metax/#5 dtk）转为后续线。

### 第八轮夜段（2026-11-11 22:0x-22:4x：三厂商报告全落盘 + NVIDIA 线重启）

- **reports/ 三报告 v0.1 齐落盘**（四标准动作血统链/ABI/探测面/协议常量全绿+反哺初版）：
  - **corex-REPORT**：血统链 CONFIRMED=NCCL 2.28.9 vanilla fork+改名层（**§1.1 归属反转**：GIN/Team/Lsa/GDAKI/DOCA 全为上游 2.28 代件——NV 2.27.3 零 GIN 串 vs 上游 2.32.3 有 src/gin/ 全套 ncclGinProxy 对称内存 RDMA 代理；天数真实私有增量收缩为改名+IXCCL_/NCCL_ 双前缀 env+CONFIG_ENUM）；版本品牌串未清洗（"NCCL version 2.28.9+cuda10.2"@0x189a48）；env 231 个四库最多。
  - **metax-REPORT**：**血统链=NCCL→RCCL(AMD)→MSCCL(Microsoft)→MCCL(沐曦 2026)**（mccl.h:1-5 版权栈一行钉死，任务书预判 100% 命中）；MCCL 2.16.5；208 导出（mccl\* 43+165 C++ STL 污染）；**pmccl\* 头声明二进制零导出**；Ext 族+AllToAll{,v,d} 独有 API；DT_NEEDED 四 MACA 私有库；CUBE_RINGS/AllToAllPivot 私有算法。
  - **dtk-REPORT**：血统链=NCCL→RCCL(AMD 2.22.3)→海光内部构建（未加版权戳，工程痕迹=内网 LLVM17 fork `<内网地址>/dcutoolkit/.../llvm-project.git@ff5bf91`）；**导出全 nccl\* 原生前缀（rccl\* 0 个）+du\* 族 12 集合操作第二命名空间**；私有面 XHCL 通道/ROME model dump/XDP GDR 写。
- **§4.5/§4.6 四库导出面 diff 总表+T/W 探桩机制普查（NVIDIA 线反哺国产线核心产物）**：NV 2.27.3=37 对 pnccl(T)/nccl(W) 同地址别名；corex 保留机制改名 pixccl/ixccl（0x67178 同地址实证）但 **nccl\* 兼容层 53 个升强符号**；metax/dtk 全 T 零 W（AMD 系头文件抄 p 声明无实现）。
- **NVIDIA 线重启（21:51）**：节点 13 活（up 22 天，982G 闲）；**ghidra headless 导入 libnccl.so.2.27.3 411MB 已启动**（/root/ghidra-proj3，JDK25，import 已成功/analysis 进行中，日志 /root/nccl-ghidra-import.log）。
- 钉版坑（本轮新增）：①后台 scp 大件+会话被杀=截断文件（libmcruntime 65M/76M）——续跑必须 md5 对账重传；②`mkdir -p <dir>` 类命令受会话 cwd 影响落错位（dtk 落进 samples/corex/dtk）——脚本一律绝对路径；③`mv A /tmp/x && mv /tmp/x B` 在 B 已存在时嵌套（mv 进目录）——先 rmdir 目标或用 mv -T；④ssh 里 nohup 后台+disown 仍会挂住会话——拆成独立验证 ssh。

### 第八轮收官（2026-11-11 22:15——TASK-vendor.md 收官定义全项达成 ✅）

- **reports/ 四报告齐**（全部 [file+偏移] 锚规范+反哺清单）：
  1. corex-REPORT（血统链 CONFIRMED=NCCL 2.28.9 vanilla fork+改名层；§1.1 GIN/Team/GDAKI/DOCA 归属反转=上游件；§4.5 四库导出面 diff 总表；§4.6 T/W 探桩机制普查）
  2. metax-REPORT（血统链 NCCL→RCCL→MSCCL→MCCL 版权栈钉死；pmccl 头/二进制失配；Ext+AllToAll{,v,d} 族；DT_NEEDED 四 MACA 私有库）
  3. dtk-REPORT（NCCL→RCCL(2.22.3)→海光内建；nccl\* 原生前缀 36 强符号碰撞极值；du\* 12 集合操作第二 API 族；XHCL/ROME/XDP 私有面；内网 LLVM17 fork 构建痕迹）
  4. **nvnccl-REPORT（NVIDIA 对照线深报告）**：Ghidra 12.2 全量分析 411MB（节点 13 /root/ghidra-proj3，40min）；**pnccl=强符号探桩机制**（37 对同地址 GLOBAL/WEAK 别名，pncclAllReduce 反编译=完整实现非薄桩）；**对称窗口 2MiB baseAddr/baseSize 双对齐硬契约**（register/register.cc:0xdd 错误串全文）；NCCL_LOCAL_REGISTER env；CUDA 间接调用走 cudawrap 函数指针表（vs corex 直接链 libcudart=加载顺序差异）；**NV 2.27.3 源码树底图**（transport/register/ras/plugin/misc 路径普查→corex ar 238 成员零无法归位=血统判定最后一环闭合）
- **归档完成**：~/ai/work4ai/讲透国产GPU栈逆向/{四报告+README.md}
- Ghidra 资产：节点 13 工程 nccl-re 全量分析可 -process 复用；脚本 tools/ghidra_decomp_force.java（GhidraScript 内建 createFunction 规避 12.2 API 坑）+ /root/ghscripts 专属脚本目录（/root 杂散 java 连坐编译坑）
- 本轮钉版坑追加：⑤Ghidra x86-64 so 基址 +0x100000 第二犯（0x1011e0 误算 0x1111e0 浪费两轮）；⑥Ghidra 12.2 SourceType 静态引用/CreateFunctionCmd 构造器编译失败→内建 createFunction(a,null)；⑦本机 objdump 单架构（x86 反汇编 UNKNOWN）——跨架构一律走节点 13 ghidra
- **后续待办**（各报告 §6/§待办节）：corex GIN 实现侧调优 env 归属精核、metax Ext 族签名精读+AllToAllPivot 反汇编、dtk du\* 与 nccl\* 关系+XHCL 深挖、nvnccl proxy/bootstrap 段；NVIDIA 线 ghidra 工程可长期复用

### 第八轮续夜段（2026-11-11 23:0x-23:4x，用户令"继续完成所有"——全部 §6 待办清账 ✅）

- **corex 深挖**：①私有项终判（上游 2.32.3 源码树 grep）：Get/SetAttribute+NCCL_RBUFF+MIX_NV **上游零命中=天数私有 CONFIRMED**，ncclCommRevoke/ResetDebugInitInternal=上游 2.28 面；corex fork 点精确钉 2.28.9（上游 2.29+ 新面 Config 变体族/CommGrow/Suspend/Resume/Encryption/HostCft 均未吸）；②**GDAKI 实现层**（静态符号 4328 直供）：ixcclGinIbGdaki+ixcclCudaMemcpy<ixcclGinGdaki{MemHandle,GPUContext}>（IXDRVstream_st）——GIN-IB 之上的 GPU 发起异步拷贝层；③上游 libnccl.map 通配 `nccl*;pnccl*`（私有扩展自然导出机制）；④**§5.1 WindowRegister Ghidra+DWARF 对照**（corex lib=debug build 带 DWARF，类型直解析）：天数=**异步 devr 任务队列架构**（ixcclDevrRegTask 入队+devrState 状态机+IXDRVmemAllocationProp）vs NV=同步前置 2MiB 检查，源锚 dev_runtime.cc vs NV register/register.cc——**API 照抄实现重构**。
- **metax 深挖**（静态符号 14574）：①AllToAlld=指针数组语义（sendbuff[]/recvbuff[] 每 peer 独立缓冲无 displs）；②Ext 与非 Ext **签名逐参相同**=内部路径变体非 ABI 差异；③算法调度表 mcclFC_\<Coll\>_\<ALGO\>_\<PROTO\>（EOAM16/EOAM16_LL/EOAM16_R/FC2/FC2_DIRECT/CUBE_HFC32）数据段实存+device stub；④**拓扑=Dragonfly16**（parseDragonfly16CubeRing+ReverseCubeRing 可禁）。
- **dtk 深挖**（静态符号 2148）：①**du\* 族=独立数据面 CONFIRMED**（capstone 调用集对比：du 区间共享 helper 0xa475f00 与 ncclAllToAll 调用集零交叉）；②**XHCL 定性**：RCCL_COLL/P2P_XHCL_CHANNEL_NUM→rsmi_dev_xhcl_link_{number,remote_bdfid,remote_dev_type,state}_get 四元查询族（librocm_smi64 导入）+rocm_hsa_ext_get_xhcl_link_count——海光互联链路拓扑查询层；③**ROME 定性**：rome_models.cc+rome_model_22/23 两版内嵌+parseRome4P2HP+permuteGpu/NetIds——按机型预置拓扑画像；④**25.04.2→26.04.1 演进**（node18 镜像对照）：版本串冻结 2.22.3、导出清洗 353→120、内核参数槽 4096→1024B、XDP GDR 写=26.04 新增。
- **nvnccl 深挖**：①ncclMemAlloc 精读（allocator.cc 源锚+粒度上取整语义+800/801 降级重试）；②proxy.cc/bootstrap.cc 代码簇定位（本地 rip-lea 字节扫描 157/160 处引用→socketRecv@0x145d80 实证）；③**互操作三元组四库钉版**：COMM_ID(`<ipv4>:<port>` 上游 bootstrap.cc:117 权威锚)+SOCKET_IFNAME+IB_GID_INDEX 语义同构——NV/TS/HG=NCCL\_ 原名、MX=MCCL\_ 前缀（UCCL 跨厂商 bootstrap 只需 env 前缀适配）。
- **工具资产新增**：tools/xdis.py（capstone 跨架构 vaddr 片段反汇编+符号注释——本机 objdump 单架构的替代）+ tools/ghidra_xref_strings.java（串→引用函数 xref）。
- **坑钉版续**：⑧Ghidra OSGi 脚本缓存陈旧会报已修复源码的旧错——清 ~/.config/ghidra/ghidra_12.2*/osgi 或改类名；⑨-scriptPath 目录内杂散 .java 连坐编译——专属脚本目录隔离；⑩Ghidra 12.2 DataIterator.next() 返回 Object 需强转。
- **终态**：四报告全部待办清账（唯 corex MIX_NV 反汇编级语义+nvnccl proxy 全文精读两项低优先遗留已注明），反哺清单各七条终版，work4ai 归档已刷新。

### 第八轮终章（2026-11-11 23:5x，用户令"继续完成所有"第二发——零遗留收官 ✅）

- **MIX_NV 机制级 CONFIRMED**：CONFIG_ENUM 族全在命名空间 **`legacy::env`**（ixcclParamMixNv@0xb8fb8 等六访问器）=遗留调度调优面；env `IXCCL_MIX_NV`@0x18eaa8+INT64_MIN 哨兵+零 BL 直接调用（param 注册表函数指针间接）；GetAttribute@0xb90c8（T/W 别名）=**comm 级覆盖表（comm+0x841e0→int64[9]）优先→env 默认回落**双层机制（capstone 本机 aarch64 反汇编）。
- **两处归属核对关闭**：NCCL_GIN_ENABLE 上游零命中=**GIN env 族天数私有**（GIN 本体上游件）；ncclDevCommCreate=上游件（2.32.3 dev_runtime.cc+host.h 在场）。
- **nvnccl proxy 精读 CONFIRMED**：FUN_00182160=**64×512B op 槽位暂存队列**（每 plan ~40 字段复制+组内 tuner/protocol/buffSize 一致性校验+控制块@+0x8000）——proxy 数据面结构级锚。
- **multivendor-gpu-comms skill 回灌完成**（任务书§3 要求）：ABI 陷阱表扩至 10 条（+#7 探桩 T/W 机制/+#8 版本串冻结/+#9 WindowRegister 异步语义反转/+#10 海光同名碰撞极值）+四栈能力表二进制级复核刷新（NV 2.27.3 Window 符号在/MX CommSplit 2.16.5 已有/MX 对称内存走 libmxshmem/HG du\* 独立数据面）+血统链钉版+bootstrap 互操作三元组（仅 MX 改 MCCL\_ 前缀）+探测模板 du\* 快路径位。
- **跨会话记忆重建**：~/.claude/projects/-usr-data-data1-reverse-cuda-stack/memory/{MEMORY.md,cuda-stack-re-pipeline.md}（11-03 那份未落住，本轮重写=台账指针+终态+工具坑五条）。
- **战役全闭环**：TASK-vendor.md 收官定义全项+全部 §6 待办清零（唯 MIX_NV 调度器级操作语义注明遗留——机制已 CONFIRMED 属深水区）。

### 第八轮补全章（2026-11-12 0:0x，用户令"继续完成所有"×N——任务书动作 6 通信库部分+全部遗留清零 ✅）

- **内嵌 device 容器层分析（任务书标准动作 6 的通信库部分，此前唯一未做项）**：
  - corex `.nv_fatbin`=114.4MB（146MB 的 78%）——**127 个天数自研 fatbin 单元**（magic 0x20160329@+0/fat_size@+8，14.8KB~8.2MB，合计=节大小精确吻合）——第七轮 magic 结论在通信库 VERIFIED；
  - metax `.mc_fatbin`=**803MB（815MB 的 98.6%）**——ClangOffloadBundle **v7**（海光 v6——LLVM fork 版本差的容器投影），成员 {host-x86_64, **xcore1000/1500/1600-bc**}——~~device 以 LLVM bitcode 分发（JIT）~~【勘误 2026-12-04：三架构 AOT ELF 69% + bitcode 31% 双轨，见第九轮续】；xcore1500 中间代实证；DT_NEEDED 含 libmccompiler.so 与 bitcode 兜底轨一致【“根因=JIT 分发”作废】；
  - dtk `.hip_fatbin`=**172MB（99.2%）**——bundle v6 成员 {host-x86_64, hipv4-amdgcn-gfx{906,926,928,936,938}}——**五架构全 AOT**（与第七轮 hyptxas 输出表精确一致）+`.hipFatBinSegment` HIPF v1×2 VERIFIED；零运行时编译器依赖。
  - **跨厂商三模式定型：天数 AOT-fatbin / 沐曦 bitcode-JIT【勘误 2026-12-04：实为三架构 AOT ELF 69% + bitcode 31% 双轨，见第九轮续】/ 海光五架构 AOT**——已回灌 skill 陷阱 #11（沐曦域性能测试必须预热+内存按 device 镜像估）。
- **proxy 主循环 CONFIRMED**（corex ixcclProxyProgress@0xa0718 DWARF 版反编译）：sched_yield 自旋+op 链表 vtable 回调（op+0x4000）+双链摘除（+0x40d0/0x40d8）+profiler v5 埋点闭环；**线程名 "NCCL Progress%2d" 未改名**（vanilla fork 再证）；新可观测后门 `NCCL_PROXY_DUMP_SIGNAL`（信号→ixcclDumpProxyState）。
- **MIX_NV 三层闭环终判**：ADRP 普查 41 处指向参数页但零处直接加载 0x3f0——**库内无内部消费者，仅经 GetAttribute 暴露外部调优器，本构建无激活调度路径**（遗留项清零）。
- **du 数据面传输层定性**（dtk）：librccl 导入面=纯 hip\*（hipExtLaunchKernel/hipEvent/P2P）零 du\*/hsa\* 导入——du 层构建于标准 HIP 之上，与 galaxyhip du\* AQL 族为上下两层。
- skill 回灌升级：陷阱表 10→**11 条**（+#11 device 分发三模式）。
- 归档与四报告同步刷新。**第八轮至此真·全清（任务书六动作+全部报告待办+skill 回灌+记忆，零遗留）。**

### 第八轮反哺落地章（2026-11-12 0:2x——反哺建议 → UCCL 代码 patch ✅）

- **UCCL 四处外科手术**（/usr-data/data2/kylin/uccl，+15/-3，未 commit 留开发线审）：
  1. `include/uccl/uccl_types.h`：新能力位 **UCCL_CAP_DU_FASTPATH（bit 9）**（duNccl\* 12 符号族）+逆向证据注释；
  2. `src/providers/nccl_family.cpp`：du raw 名探测行（`dlsym("duNcclAllToAll")`——不随 prefix 拼名）+mx 注记（mccl 2.16.5 已含 mcclCommSplit 旧表过时/SYMM_WIN 不置位是正确语义非缺陷）；
  3. `src/device/device_cuda_family.cpp`：hg runtime 探测链追加 `libgalaxyhip.so.5` 回退（symlink 缺失环境）；
  4. `tests/l1/t_types.cpp`：bits[] 数组+popcount 9→10（新位不变式）。
- **验证全绿**：cmake host-debug 构建 100% + **L1 九套件 33 测试 0 失败**（含新位）+ **L2 fake 四套件 17 测试 0 失败**（du 探测对 fake 库正确保持 0——零回归）。
- **KCCL 顺检**：仅 nv/mx adapter（src/adapter/{nvlib,mxlib}.h），零 libamdhip64 引用——无 hg 线，无需改动。
- 反哺闭环达成：四报告 §7 建议 → skill（方法层）+ UCCL patch（代码层）双落地。

### 第八轮同版本终审章（2026-11-12 晨——开发线 SIGSEGV 情报闭环 ✅）

- **触发**：UCCL 开发线在本人 patch 基础上落地真机修复（nccl_family.cpp:23-40 p 探桩面探测，注释引用 "REVERSE-202611 符号学"=本轮逆向结论）并暴露新情报："NV nccl 2.29.7 的 ncclGetVersion 是无 ENDBR 的 WEAK 桩，dlsym 间接调用必崩 SIGSEGV 139（CET/IBT）"。
- **验证链**（aidp-vllm-nv-v024 镜像双样本，均 2.28.9+cuda13.0）：sys 版（189MB）T/W 同地址别名+ENDBR✓；**pip wheel 版（218MB）T/W 同地址但无 ENDBR✗**——桩体 16B 全解码=完整 GetVersion 实现（版本码 0x5919=22809 内联），非薄桩。
- **机制终判**：T/W 同地址别名结构三代稳定（2.27.3/2.28.9 双构建）；**"弱桩"真身=wheel 构建缺 -fcf-protection，CET 兼容性由分发渠道决定（apt 有保护/wheel 无）**，非 NCCL 机制变化。
- **⚠️ UCCL 修复预警**（已写报告+skill 陷阱 #12）：2.28.9 pip 实测 **pncclGetVersion 与 ncclGetVersion 同地址且同无 ENDBR——换 p 面规避在 IBT 强制机器上不解决崩溃**；稳妥方案=dlsym 后查首字节 `f30f1efa`，无 ENDBR 走直连/IBT=Permissive。2.29.7 实体（开发线真机）未采，其 p 面是否独立带 ENDBR 待验。
- **同版本对照终审**（NV sys 2.28.9 vs 2.27.3 增量恰 16 符号=GIN/Team/LLA2A/Lsa 全家+AlltoAll/Gather/Scatter/Revoke/DevComm）：corex §1.1 GIN 归属从"交叉推断"升"同版本二进制逐字实证"；corex 额外导出收缩为 11 符号（Attribute 对+DevKernel/Symk/GetExportTable 内省族——NV 2.28.9 sys 不导出，天数提前开放或自加）。
- 样本新增：samples/nv-sys-libnccl.so.2.28.9（189MB）+ nv-pip-libnccl.so.2.28.9（218MB）+节点 13 /root 双份。skill 陷阱表 12 条。

### 第八轮 PyPI 终章（2026-11-12 09:5x——2.29.7 实体采集完成，预警实锤 ✅）

- **2.29.7 x86_64 wheel 到手**（PyPI 直下 400MB，samples/nv-pip297-libnccl.so.2.29.7，与开发线真机同渠道同版本）：**pncclGetVersion(T)@0xa8f3f ≡ ncclGetVersion(W) 同地址且同无 ENDBR**（桩体=完整实现版本码 0x597b=22907 内联；pncclAllReduce 同构@0x74ea0）——**"换 p 探桩面规避 IBT 崩溃"无效实锤**（p 面与普通面同一地址同一函数体）。若开发线换 p 面后真机不崩=原 SIGSEGV 根因存疑（疑双 libnccl 共存 dlsym 句柄错配而非 IBT），建议其复核。
- **wheel 全版本线定型**：2.28.9/2.29.7/2.30.7（x86_64+aarch64）全部无 ENDBR/BTI；sys/deb 带保护；源码侧互证=上游 Makefile/CMake 零 cf-protection 强制+pnccl\* 独立函数声明（nccl.h.in:263-284 非宏）。
- 附带情报：**NV wheel 也带 libnccl_device.bc**（2.30.7 本机安装实见）——bitcode 分发不是沐曦独有，NV 同样以 bitcode+容器双轨。
- aarch64 坑钉版：CET 检查需架构对应（x86=ENDBR `f30f1efa`，aarch64=BTI `d503245f`——本机 2.30.7 wheel 是 aarch64 版，按 ENDBR 查出假阴性）。
- skill 陷阱 #12 终版化（三版本数据+架构对应标记+device.bc 情报）。**第八轮所有开放项清零（含外部依赖项经 PyPI 通道自行解决）。**

### 第八轮实证章（2026-11-12 10:1x——dlopen 本机三连+开发线合入确认 ✅）

- **dlopen 本机实证三连**（2.30.7 aarch64 wheel，tools/dlopen_probe.c 已固化）：①dlsym 两名返回**同一指针**（T/W 别名 dlsym 语义层实证）；②**经指针间接调用成功**（ret=0/23007/null=4）——无 BTI 前缀在非强制环境完全可用；③推论：x86 Linux 默认 IBT 不强制，SIGSEGV 139 仅在显式 CET 进程发生。
- **UCCL patch 合入确认**：56da648（"IBT 探测修"commit）包含本人 DU_FASTPATH patch（git log -S 命中）——反哺代码已进开发线主干。
- **开发线修复归因疑点（已写报告）**：56da648 的"p 面优先"与铁数据矛盾（p/普通面同地址同函数体），最可能=同 commit 其他修复（版本配对/CPU 池收束）真起效而 p 面搭车；**一分钟复核法已交付**（tools/dlopen_probe.c 模式：崩溃现场打印 dlsym 两名指针值，相等即证根因非 W 弱桩 IBT，转查双 libnccl 共存句柄错配）。
- **2.32.6 最新版补全（2026-11-12 10:4x）**：pncclGetVersion(T)@0xf839b ≡ ncclGetVersion(W) 同地址仍无 ENDBR（420MB 归档 samples/nv-pip326-libnccl.so.2.32.6）——**wheel 无 CET 保护贯穿四版本点（2.28.9/2.29.7/2.30.7/2.32.6），NVIDIA 未修属常态**；2.32 面 Window 族在、du 族无（符合预期）。
- **⚠️ 归档路径变更（2026-11-12 10:5x 钉版）**：work4ai 被另一实例"讲透宇宙物理重组"（其仓 git a3f8f17a2，277 单元收五区）——本战役归档新路径=`~/ai/work4ai/讲透宇宙/03-查/讲透国产GPU栈逆向/`（内容五文件完好，最新版已同步；记忆文件路径已更新）。老顶层路径失效，后续归档一律走新路径。

### 第八轮测试完善章（2026-11-12 11:0x——du 探测正负样本补全 ✅）

- **UCCL fake 测试三处补全**（+7 行，未 commit 留审）：①nccl_fake.cpp FAKE_SM 块加 `duNcclAllToAll` raw 名导出（海光形状模拟）；②t_provider_fake base fake 加 DU_FASTPATH 负样本断言；③sm fake 加正样本断言——du 探测从"仅隐式覆盖"升正负双样本显式覆盖。
- **全量回归**：L1 九套件+L2 fake/api 全绿零失败。
- **开发线 IBT 修证据面补充审读**（56da648 PROGRESS 记录）：其回归=tp_cross 走 TCP mailbox 数据面（104.39ms）——不直接覆盖 NV GetVersion 调用路径；"三态矩阵"细节在另案（不在此 commit）。归因疑点维持（复核法已交付报告）。
- **第八轮至此真正收敛**：逆向+反哺+测试+实证四层全闭环。

## 节点资产盘点（2026-11-03 18:20 完成）

| 节点 | 地址/访问 | 架构 | 英伟达资产 |
|---|---|---|---|
| **13（主战场）** | `root@<内网地址>` 免密（lwz 被拒，root 可） | x86_64 麒麟 AIOS V10 | 宿主机 CUDA 12.9 + 13.1 完整 toolkit（cuda-10.2 目录为空壳）；驱动 libcuda.so.590.48.01（2026-02-28）；NGC 镜像 `nvcr.io/nvidia/ai-dynamo/sglang-runtime:0.7.0`（CUDA≥12.9）、`meeting_assistant_nvidia_5090`、`aidp-vllm-nv/aidp-parse-nv`、kylindla-nv 系 |
| 14 | `ssh node14`（<内网地址>） | aarch64 | 宿主机 /usr/local/cuda-10.2 空壳；镜像=天数 corex(5.0.0, clang 系自研 toolkit)、metax、kylin——**国产类 CUDA 栈，无 libcuda/cuobjdump** |
| 18 | `ssh <内网地址>`（dcu） | amd64 | kylin_dtk 系镜像（国产），无英伟达本体 |

- 节点 13 dnf 损坏（/usr/bin/python3 缺失）→ JDK21 走便携版部署 /opt/jdk21。
- node14/18 定位：国产 GPU 类 CUDA 栈对照素材（corex/maca/dtk），非主线。

## 工具链状态

| 工具 | 状态 | 位置 |
|---|---|---|
| cuobjdump/nvdisasm/ptxas 12.9+13.1 | ✅ 样本已拉回本机（x86_64 ELF，本机 ARM 跑不了，远程 ssh 节点 13 执行） | `bin/` |
| Ghidra 12.2（2026-10-22 发布，570MB 单包） | ✅ gh-proxy 通道下载成功；**官方单包只含 linux_x86_64 natives，无 arm64** → 部署到节点 13 `/opt/ghidra_12.2_PUBLIC`；等 JDK21 | 节点 13 |
| rea 6.5.0 | ⏳ npm ci 状态烂，npm install 重建中；**源码 grep 无 CUDA/fatbin 专属解析器，native/ 只有 windows**——其角色=通用 AI 逆向编排 | `/usr-data/data1/reverse/rea` |
| Python fatbin 解析（自研） | ✅ `tools/fatbin_parser.py` | `tools/` |

## 样本清单（samples/）

- `vectorAdd.fatbin`（47KB，nvcc 13.1 -arch=all-major：sm_75/80/90/100/110/120 六架构 + PTX sm_120）+ `work/dumps/`{sass 1111行, ptx, elf 3063行, res-usage}
- `CMakeCUDACompilerId.sm_52.cubin`（872B）、`CMakeCUDACompilerId.fatbin`、`a_dlink.fatbin`（NGC 镜像 nvshmem 构建残留）
- `libcudart.so.12.9.79`（741KB）、`libnccl.so.2.27.3`（411MB kernel 金矿）
- `bin/libcuda.so.1`（98MB，驱动 590.48.01 用户态库——ghidra 深挖对象）

## 本地 NVIDIA org 开源仓（645 个，/usr-data/data2/repos/agent-repos/NVIDIA）

逆向对照核心：**cuda-gdb**（GDB fork：`gdb/cuda/` 74 文件 + `libcudacore/elf.c` = 官方开源 CUDA ELF 解析器）、cuda-samples、CUDALibrarySamples、cutlass、cccl、AMGX、FasterTransformer、cuda-python、go-nvml、DCGM、gdrcopy、compute-sanitizer-samples。

## 发现（截至 18:30）

1. **CUDA 13.1 nvdisasm 拒绝 sm_52**（"deprecated. Please use CUDA toolkit 13.0 or earlier"）——老架构反汇编需 ≤12.x 工具；cuobjdump -sass 同样受制。
2. **CUDA 13.1 nvcc 拒绝 compute_52 编译**（Unsupported gpu architecture）；-arch=all-major 下限=sm_75。
3. cuobjdump 13.1 选项面变化：`--dump-elf-header` 已不存在（用 `-elf`）。
4. CMake CUDA 探测 cubin 的 .text 为空（CompilerId kernel 空 body），SASS dump 只有 header——dump 骨架照常输出。
5. fatbin 容器内 PTX 是压缩存储（cuobjdump --dump-ptx 自动解压）。

## 下一步

- [x] ~~JDK 部署~~（钉版：Ghidra 12.2 要 JDK 25 非 21；/opt/jdk25）
- [x] Ghidra headless 冒烟（cuobjdump-13.1：28667 符号导出，817 Function）
- [x] Ghidra 深挖 libcuda.so.1 完成：**384,525 符号 + cuModuleLoadFatBinary@0x40ec00 定位 + API 转发壳机制破译**（产物 work/ghidra-libcuda/；节点 13 工程 /root/ghidra-proj2）
- [x] rea 线收官（npx 全局 + pwntools 栈节点 13 部署；evidence 164KB 出货；实证无 CUDA 专属解析器）
- [x] libnccl 411MB：104 cubin/6475 kernel/7.3GB SASS 全量反汇编 + res-usage 全表 + sm_90 kernel 切片 + 全网 mnemonic 统计（sass.mn3）
- [x] 汇总报告 work4ai/讲透CUDA-Stack-RE/REPORT.md（**v1.1 完整版**，libcuda 章节已补）
- [x] 跨会话记忆已写 ~/.claude/projects/.../memory/cuda-stack-re-pipeline.md
- [x] 节点 13 产物归位 /root/cuda-samples（7.2GB 持久，含 7.3GB 全量 SASS；/tmp 大件已清）

## 首日会话终态（2026-11-03 19:25）

全部 6 任务完成。核心战果：fatbin 格式全破解（zstd 勘误）+ NCCL 7.3GB SASS 语料（6475 kernel/3260 万指令/Blackwell R2UR 信号）+ libcuda 38 万符号与 API 转发壳机制 + 三工具线全通（官方工具双代/Ghidra 12.2 节点化/rea evidence 化）+ 自研解析器与脚本资产。

## 第二轮（2026-11-04 晨，任务 #7-9 全完成）

- **A 线 ✅**：cuModuleLoadFatBinary 三层机制链破译（API 壳 0x8 步长指针槽位表 → CUPTI callback 层 FUN_005813c0 进入/退出 → 真实现 FUN_002d01f0）；产物 work/ghidra-libcuda/fatbin_path_decomp.c。
- **B 线 ✅**：5090 镜像 libtorch_cuda 470MB → 3320 cubin（sm_103×59 新架构冒头）；vllm 库=sm_80-only 发行策略（Blackwell 跨代 SASS 兼容）；torch two_shot_all_reduce sm_120 画像（76264 指令：HFMA2 打包求和/IADD.64/LDCU）；STO_CUDA_ENTRY 符号标记；**-fun 在 13.1 生产库失效 → -xelf+nvdisasm 正确路径 + 全局段计数对齐法**。
- **C 线 ✅**：cuda-gdb 对照报告（work/cudagdb-elf-compare.md）——fatbin 容器解析公开领域空白（0xBA55ED50 全仓零命中）；ABI 三元组官方语义；R_CUDA_CONST_FIELD22_37=runtime JIT 重定位族。
- **字节级勘误**：EI_OSABI 实测 65（LLVM 系）vs 源码 51（binutils 系）双定义并存；EI_ABIVERSION 12.9=7→13.1=8。
- 报告已升 v1.2（§6.5/§6.6/§7 重构）。
- 子代理 429 击杀 1 次 → SendMessage 复活零损失（钉版处置再验证）。

## 第三轮（2026-11-04 上午，任务 #10-12 全完成）

- **#10 ✅**：FUN_002d01f0 定性=API 管理层（校验日志/自适应锁/module+0x24|=0x40 标志位）；核心解析在 FUN_003dc5d0 子树待续。产物 work/ghidra-libcuda/fun2d01f0_decomp.c（1411 行）。
- **#11 ✅**：**fatbinary_section.h 官方头修正 C 线结论**（wrapper 层公开/entry 层闭源）；libnvfatbin 13 个 magic 函数定位（ghidra_xref_magic.java 新脚本）；**自研 16B 文件头+fat_size@8 布局获闭源库三重印证**（-0x45aa12b0=有符号 magic/`malloc(fat_size+0x10)`/`"__nv_relfatbin"` section 名）；zstd 写/lz4 兼容读铁证；zstd FHD 纯自实现还原。产物 work/nvfatbin/。
- **#12 ✅**：sm_103=CC10.3=B300/GB300 Blackwell Ultra（RTX PRO=sm_120/GB10=sm_121；家族后缀 12.8 引入）。
- 报告升 v1.3（§6.7）。
- 新钉版：Ghidra Java 脚本 Instruction.getOpObjects(int) 单索引非数组；Ghidra 显示 0xBA55ED50 为有符号 -0x45aa12b0（xref 时注意）。

## 第四轮收官（2026-11-04，任务 #13-15 全完成——用户令"全部做完"）

- **#13 ✅**：FUN_003dc5d0=驱动模块装载管理器（CU_JIT options 位/输入类型 1-2/spin+mutex 两级锁/FUN_003b33a0 装载核心/"Module illegal: 1793289" 合法性校验）。**架构级结论：libcuda 不做用户态逐字节容器解析；容器解析全在 libnvfatbin+cudart，libcuda 只管装载**。产物 work/libcuda3/。
- **#14 ✅**：FUN_00217300=**官方校验函数 19 行全文**——自研 magic@0/header_size@6/fat_size@8/16B 头布局 100% 字段级确认；FUN_002176a0=三路分发器（文件路径/宿主 ELF library+section 迭代器+回调/裸 fatbin）；offset2=0x11 记遗留项（不在关键路径）。
- **#15 ✅**：sm_120 vs sm_90 diff 表——IADD.64 硬件化 64 位/PLOP3.LUT+HFMA2 融合加深/MOV 3.7×跃升/LDL-STL 减半/R2UR 两代皆基线。
- 报告 v1.4（§6.8）。

## 第六轮（2026-11-05，三车道全绿收官——报告 §8 可选增量全做）

- **车道A ✅ libnvidia-ptxjitcompiler 32MB 深挖**（notes.md 203 行+decomp 15k 行+3 脚本入 tools/）：**__cuda_CallJitEntryPoint@0x2d8140 全 26 命令码语义表**（1=编译/7·0x14=建链 context，**0x14=libcuda nvJitLink in-memory-ELF 专用**/9=五段链接流水/**0x15=.nv.uidx 注入**/0xe·0xf·0x13·0x1a=ELF 校验 getter；nvPTXCompiler*/nvLinker* 全部映射到命令码）；input-as-string **零拷贝**进 ctx[4]，全库零 fork/exec 再证，/tmpxft_ 仅建目录；选项两段式注册器 150+ 选项→ctx 字段全表；**错误码三层破译**（内部码 7/8/10=异常描述符类与 nvPTXCompiler.h 枚举 1:1；libcuda 表 DAT_05ba2fc0 落值 [0,4,4,6,6,6,5,7,8]，**缺省 4 非 5=勘误第五轮**）；arch 三层表（导出 13 base+45 PTX 版本活体探测；内部 75 项枚举=sm_20…121+PTX34 洞 22/31；26 项 LTO profile；sm_89 串缺失但注册表在）。
- **车道B ✅ nvJitLink 链接上下文全景**（notes.md 358 行全锚定+decomp 632 行）：**ctx 全表**（0x118B/35 槽：magic@0/arch@+8/mode@+0xc/required-bits@+0x10/选中镜像@+0x68-78/__nv_module_id@+0x80/ptxas 产物@+0x88/解压缓冲@+0x90/obfuscation id@+0x98/选项历史@+0xa0/a-f 后缀@+0xb0；生命周期=FUN_005ba5d0 建一毁于 FUN_0039fc00 逐候选/FUN_005b6db0 终毁；16 处 magic 校验点）。**descriptor 0x0-0x40 全字段**：kind{1=PTX,2=ELF,8=NVVM,0x10=INDEX,0x40=dlink 成员,0x80=TileIR}；**flags2 逐位**：0xf000=压缩算法 nibble/0x10000=解压器位/0x100000·0x200000=a·f/0x1000000=代际位；+0x30=obfuscation id/+0x38=解压大小/+0x14=TLV 扩展。cmd 协议表{1,6,7,9,10,0x10,0x12,0x14,0x15}+NVVM("-link-lto")/**TileIR 全链**（libnvidia-tileiras.so.590 **93.9MB** 节点13实存+nvTileIR 11 函数 vtable=ctx[0x17..0x22]）。**重磅新发现**：**0x1ee55a01=加密 devcode 容器**（LCG+S-box 流密码+<exe>.devcode sidecar——第五轮嗅探第四型定性）；".nv.compat" ELF 节（SHT 0x70000086）=族兼容数据源；低 4 位 0x11 维持遗留但 **0x8000/0x2000=压缩 nibble 位推翻"无消费者"**（0x8011/0x2011/0x11 实测吻合）。勘误 4 条录 notes §9。
- **车道C ✅ sm_103 四代 ISA 对比**（notes.md+hist/ 9 TSV；语料勘误：libtorch 实含 2819 cubin 非 3320）：**sm_103f×59 与 sm_100a×59 同 TU 完美配对**（56/56 名集相等）→ **103 非 100→120 中间态而是 100a 双胞胎**（独立 tcgen05 加速集=CUTLASS 324+guardrail trap，34.3 万指令）；唯一实质 ISA 差=**UTCOMMA 4X→BLOCK16**（B300 tcgen05 编排变化指令级证据）。**六代趋势在生产库第二语料全部复现**（283 精确三元组铁证：IMAD.MOV.U32 4.2→4.1→0/MOV 6.2%/HFMA2 1.67%/RECONVERGENT 常态化）；**重要修正：R2UR"第一大指令"是 NCCL 负载特有**（torch 主集 0.05%，300× 差；tcgen05 集 uniform 族 19%）；**IADD.64=sm_120 消费级专属**（103/100a/100 全零）；two_shot 无 103 版→同内核三代 diff（360→352→328 条）逐条复现六代趋势（IMAD.MOV.U32 20→0/IADD.64 24 新/MOV 4→25/.EX 谓词族全灭）。坑钉版：nvdisasm -c 的 .byte 伪行须 `m!~/^\./` 过滤；f 后缀在 -xelf 文件名被剥；符号名集对齐不能按文件序号。

## 第五轮（2026-11-04 下午起，11-05 **四车道全绿收官**——曾于 14:33 遭 1308 五小时上限中断，18:03 重置后复活续跑）


用户令"继续任务+适当加大并行度"→四车道并行（3 子代理+主会话）。

- **车道4 ✅ 六代 ISA 演化**（主会话完成，**全量直方图交叉验证通过**）：sass.mn3 升格六代全景——64 位算术三步硬件化（IADD+X→IADD3+X 双进位→sm_120 IADD.64 原生 5.4%）、uniform datapath 一代封王（sm_80 ULDC.64 2.2% 发芽→sm_90 R2UR 18.8% 直接第一）、乘法三代三形态（XMAD 分块族→IMAD 族→IMAD.WIDE.U32）、溢出四代单调降（Ampere 峰 5.7%→sm_120 最低 1.9%）、sm_120 独有 top30：HFMA2/PLOP3.LUT/P4；a 变体=64-bit uniform 全家桶。**交叉验证**：全量直方图 arch_mn_full.tsv（2117 行）逐架构总量偏差 0.1-0.36%=top30 结论全成立；top30 外增量发现：**sm_120 独有 RELIABLE/RECONVERGENT 分支控制族**（BRA.CONV/BSSY.BSYNC.RELIABLE/CALL.REL.NOINC）+**sm_120 完全弃用 IMAD.MOV.U32**（与 MOV 3.7× 跃升互为因果）；sm_90 独有 HFMA2.MMA 族/ISETP.*.EX。产物 work/isa-evolution/{sixgen-notes.md,arch_mn_full.tsv}。坑钉版：**gawk split() 不跳前导空白→a[1] 恒空**（三版 0 行真因）。
- **车道1 ✅cudart 注册链**（11-05 收官，38 件反编译+notes.md+9 代脚本）：**注册链零解析零校验**——__cudaRegisterFatBinary 仅 malloc(0x68) 存 wrapper 指针（不查 magic 不遍历 section），与车道2 互证补全分层终态=容器解析全在驱动侧、cudart 纯记账转发。三层记账：handle 0x68B（func 链+0x50/var 链+0x40）+全局 state 3 张 FNV-1a 分离链接哈希+per-module kernel 表；**LAZY 双层开关**（cudart=CUDA_ENABLE_MODULE_LAZY_LOADING state+0xc8 vs 驱动=CUDA_MODULE_LOADING）；**交接=被动惰性**（首调用→dlopen libcuda.so.1 RTLD_NOW→dlsym cuGetProcAddress_v2→批量解析装载族三通道+stub 防护→LAB_1243d0 透传 wrapper，CUmodule 存 handle+0x8）；__cudaRegisterFunction 以 hostFunc 指针为 key 入 FNV 表，launch 经 FUN_1407f0 查表→cuLaunchKernelEx 槽。钉版：**Ghidra x86-64 so 基址 0x100000**（v1 全灭根因）；大函数反汇编 fallback 优于反编译。产物 work/cudart-reg/。
- **车道2 ✅libcuda 装载核心**（11-05 复活后收官，16,527 行树）：**PTX JIT=进程内"ptxas 命令行"API（非子进程非内核态）**——FUN_005b6f20 dlopen libnvidia-ptxjitcompiler.so.1（32MB）+dlsym __cuda_CallJitEntryPoint；FUN_0118c150 拼 argv={"ptxas","-arch",sm/compute_XXa/f,"--input-as-string",CU_JIT 选项…}→(cmd=1,argc,argv,&out)；树内零 fork/exec；NVVM/LTO 旁路 dlsym nvvmCompileProgram。module=FUN_003dbd30 calloc(600B)+id 计数器+kernel 链 0x480+__nv_module_id 名字 tag；架构选择 FUN_0039fc00（输入嗅探四型+新代 magic 0x100001ba55ed50 掩码兼容+kind4 家族回退 bsearch {7,5}→{7,0}+0xd1→JIT/0xdd 禁用）；JIT 磁盘缓存 FNV-1a+CUPTI 0x3e-0x40。**offset2=0x11 判定=entry+0x28 扩展 flags2**（0x100000='a'/0x200000='f'/0x1000000=代际位，消费者 FUN_005cc370；低 4 位标遗留）；**1793289=编译期烘焙源码引用 ID**（libnvidia-opencl 同款=共享源码，对外码 200）。**第四轮三勘误**：cudart 零 fatbin magic（解析在 libcuda 内嵌 nvJitLink 链接上下文 magic 0x1464243bc）/FUN_002167c0=ar 迭代器/libnvfatbin 写路径 FUN_0022b900 写新代 magic。新工具 ghidra_decomp_addr_tree.java。产物 work/libcuda4/（notes.md 139 行全锚定）。
- **车道3 ✅公开源码对照**（11-05 复活后收官，notes.md 165 行 5 节+hits.tsv 83 行）：**差集定型"两头公开、中间空白"**——16B 头/64B entry 链/kind/flags/offset2/zstd 全 647 仓零命中=逆向独有；CUBIN ELF 层=唯一全公开对照。**cccl hostjit=注册 ABI 决定性证据**（按名导入非弱符号/.init_array 与 .CRT$XCU/注册-注销不对称=模块表悬挂/-rdc 变体）；**cuda-gdb 对 wrapper/entry 零知识**（模块以 module_id+整枚 relocated cubin 到达；附赠驱动安全注入+LFL 增量重定位完整消费端）；CUDA_MODULE_LOADING 公开面（默认 LAZY+cuModuleGetLoadingMode+测试反打 EAGER）；CU_JIT_INPUT 枚举 1=PTX/2=FATBINARY 与逆向对号；nvfatbin 公开 builder API+pip 分发（fatbinary_section.h 随 nvcc wheel）。
- 恢复动作：①11-05 已重置→三连 SendMessage 复活（保留 transcript）或主会话自消化；②arch_mn 排查（awk 实现差异→改 grep 管道）；③集成 REPORT v1.5 §6.9+终态+记忆。
- 1308 钉版再验证：三车道同时团灭于 5h 上限（14:31-14:33），处置=查盘→checkpoint→收工等重置；1302 才是即时复活。主会话分类器同窗瘫，只读通道可用。

## 全战役终态（四轮 15 任务全绿）

四轮链路：盘点→工具链→样本→一轮格式实证→二轮深挖（A/B/C 线）→三轮 libnvfatbin 读写路径→四轮官方校验+分发架构+代际 diff。**核心叙事闭环：fatbin 格式从字节级逆向到闭源库官方代码三重印证；CUDA 栈解析责任分层（libnvfatbin 工具链侧/cudart 运行时侧/libcuda 管理装载侧）架构定型；NCCL+torch 3444 万条指令语料与 Blackwell 代际特性系统化。**

## 钉版坑（本轮新增，详见记忆文件）

Ghidra 12.2 JDK25/无arm64/无Jython→Java脚本+getCurrentProgram()/项目目录预mkdir/大库Xmx180g；rea 无 CUDA 能力+pwntools 精确版本栈+x64 only；data1 noexec→node_modules symlink home；ssh nohup 全重定向+disown；清华 miniforge 文件名带 -Linux-。

## 第七轮（2026-11-06 13:35 起，用户令"全力继续关机前 cuda 及国产gpu相关任务+加大并行度"——四车道+主会话五路）

- **车道A**：devcode 加密容器深挖（节点13 Ghidra；S-box 已 dump sboxes.txt 1.5KB，notes.md 进行中）→ work/devcode/
- **车道B**：海光 DTK 栈对照（节点18 hyhal/dtk 25.04+26.04；hyfatbinary/hyptxas not stripped）→ work/hyhal/
- **车道C**：天数 corex 工具链挖掘（节点14 镜像；1302 击杀一次已复活，死前战果=四代 arch 码 ivcore11/20/30/40→cubin 4/6/8/10 JIT 图 3/5/7/9+生产 .so 内嵌同 magic fatbin 坐实）→ work/corex/
- **车道D**：沐曦 metax/MACA 盘点（节点14 metax sglang 镜像，轻量线）→ work/metax/
- **主会话已收口**：①未消费命令码调用方=libnvidia-opencl（94.5MB 也消费 __cuda_CallJitEntryPoint+nvTileIR* 11 函数；GLVLowerKernelSpvToNVVMIR=SPIR-V→NVVM；NVVM 7.0.1 双库）；②TileIR/.tilebc 开源实证闭环（cuda-tile 仓 magic 吻合+容器全格式+双注释勘误 padding 0xCB/12B 头+解析器 tools/tilebc_parser.py 自测过）→ work/cross-vendor/notes.md
- REPORT v1.7 计划：§8 三遗留收口+新 §9 国产 GPU 四栈对照章（等车道数据回填）

## 第七轮（2026-11-06，海光 DCU 栈对照战役 ✅五任务全绿）

节点18（/usr/local/hyhal + /opt/dtk-26.04.1 + docker 三代镜像）。产物 **work/hyhal/**（notes.md 175 行全锚定 + samples/ 13 件 + tools/hyfatbin_parser.py）。
- **#1 fatbin 格式 CONFIRMED 字节级**：海光零复用 NVIDIA 容器（0xBA55ED50/0x466243B1 双零命中）——`.hipFatBinSegment`=HIPF(0x48495046,v1,24B)+`.hip_fatbin`=__CLANG_OFFLOAD_BUNDLE__(v6,6 成员,0x1000 对齐)；成员=AMDGPU ELF（gfx906 COv4 / gfx926+ COv5）；EF_AMDGPU_MACH 0x81-84 海光私有段。**自研 hyfatbin_parser.py 抽取与 dccobjdump --extract-官方抽取 md5 逐字节一致**。宿主注册 ABI 保留 NVIDIA cudart 同名符号族（__cudaRegisterFatBinary 等）。
- **#2 符号解剖**：hyptxas=PTX→AMDGCN 跨编译器（flex/bison+SSA/DCE passes+8675 LLVM 符号；API PtxTranslateText2AMDGCN）；hycc 桥=clang -x cu -ptx→hyptxas→offload-bundler；hyfatbinary 接口克隆 NVIDIA（-image3/cicc-cmdline）产物自产 HIP（emb.h 实证 __fatBinC_Wrapper_t+fatbinary_section.h 同名克隆）；cicc=前端占位名。**跨厂商端到端实测：NVIDIA PTX 8.5→gfx906 ELF 成功**（nv.ll 铁证 %ctaid→__hyd_sreg_ctaid 逐指令直译+hyptxas-device-gfx906.bc 私有 bitcode）。
- **#3 libcuda 对应物**：三层栈=libcuda.so.560.35.03（220KB shim,523 cu*,枚举 Tohip 转换器群）+libcudart 12.6.77（403 cuda*）→libgalaxyhip.so.5（12.4MB hipamd fork"galaxy",674 hip*+du* 私有 AQL 族）→HSA 1.11。vs NVIDIA 98MB 单体巨石。
- **#4 DTK 演进**：25.04.2(docker)→26.04.1(宿主)：HIP 6.3.25422→26255；CUDA 兼容层年度零漂移（同 560.35.03/12.6.77）；+dushmem/hipgdb-15 −gpufort(砍 Fortran)/roofline；勘误：kylindla_dtk:2.4.1 镜像内实为 DTK 25.04.2。
- **#5 架构码**：hyptxas 输入表 sm_10…sm_90+sm_persoH(UNVERIFIED)（无 Blackwell）；输出 gfx906/926/928/936/938；PTX 上限 8.5；dccobjdump --architecture 仅 3 arch（版本偏差）。
- 附赠：dccturing=SASS 级反汇编→重编译往返工具（NVIDIA 无此能力）；hy-smi 品牌词 HCU；rocminfo 仅 Hygon C86 CPU（全海光整机）。

## 第七轮（2026-11-06，任务 #16：type1 devcode 加密容器完整解密机制 ✅）

- **统一密码族破译（本轮最大成果）**：四个使用点=同一 CFB 流密码——加密 `c[i]=c[i-1]^SBOX_B[p[i]^k[i]]`、解密 `p[i]=SBOX_A[c[i-1]^c[i]]^k[i]`、IV=(~seed)&0xff、k=LCG(0x41c64e6d,0x3039) LSB-first。SBOX_A@0x5aa2bc0 与 SBOX_B@0x5b66540 互为逆置换（双向程序验证）。
- **载荷解密真身=FUN_005bbda0 入口段**（第六轮"解压器"勘误升级）：flags2 bit16=加密标志、entry+0x30=CFB 密钥种子、entry+0x10=密文长；解密后按 nibble 解压（0x1000=zstd 系/0x2000=lz4 系/0x4000=murmur3 fmix64 自研）。fatbin entry 级通用机制。公开 nvcc 产物 bit16 全零。
- **+0x70 obfuscation 密文**：固定密钥 0x00349822（逆推自密钥流首字 0x690b52b3，=MAC 种子 0x822349 的 hex 旋移）；FUN_011c8980 写/FUN_005cc370 读，roundtrip+交叉对拍 ×400 全过。bit26=标志位（MAC 路径恒置→ctx[0x13] 恒 0）。
- **MAC 定性**：FUN_011c8980 的 LCG 循环=源文件名→4B MAC（非解载荷，勘误第六轮）。
- **环境变量勘误**：CUDA_DEVCODE_PATH/CUDA_DEVCODE_CACHE（"Fat binaries search path"是日志串）。
- **.devcode 文件层=外部插件 libfat\*Driver.so**（dlsym "fatBinaryDriver"、接口 magic 0x2ee55a02）；节点13 无实例→文件格式 UNVERIFIED。FUN_0031cfe0=装载分派器（devcode 整包直装/0x466243b1 wrapper 展开+JIT 回退）。
- 复现工具 tools/devcode_decrypt.py（9 组自测全过）。产物 work/devcode/（notes.md 13 节全锚定+sboxes.txt+decomp 两波 141KB+工具）。

## 第七轮终态（2026-11-06 15:0x，四车道全绿收官——REPORT v1.7）

- **车道A ✅ devcode 全链还原**：统一 CFB 流密码族（IV=(~seed)&0xff，LCG 密钥流 LSB-first；SBOX_A/B 0x5aa2bc0/0x5b66540 互逆）；载荷解密真身=FUN_005bbda0（flags2 **bit16=载荷加密**，entry+0x30=CFB 种子；解压 nibble 0x1000=zstd/0x2000=lz4/0x4000=murmur3）；+0x70 密文固定密钥 0x00349822（=MAC 种子 0x822349 hex 循环移位）；MAC=源文件名→4B；env 真名 CUDA_DEVCODE_PATH/CACHE；.devcode 文件层=外部插件 libfat*Driver.so（dlsym fatBinaryDriver，接口 magic 0x2ee55a02，节点 13 零实例→UNVERIFIED）；FUN_0031cfe0=装载分派器；9 组自测全过（tools/devcode_decrypt.py）。勘误第六轮 3 条。
- **车道B ✅ 海光 DTK**：HIP 双层容器（"HIPF" 0x48495046+__CLANG_OFFLOAD_BUNDLE__+triple）；hyptxas=PTX→AMDGCN 跨编译器（**NVIDIA PTX 端到端实测成功**：%ctaid→__hyd_sreg_ctaid）；hyfatbinary 三处克隆 NVIDIA；三层 API 栈（220KB shim→libgalaxyhip 12.4MB hipamd→HSA）；dccobjdump md5 级印证；dccturing=SASS 往返（NVIDIA 无）；gfx926-938 私有 EF_AMDGPU_MACH 0x81-84；DTK 年度零漂移。
- **车道C ✅ 天数 corex**（1302 击杀一次复活零损失）：ROCm 内脏+CUDA ABI 外壳+LLVM-22 bi 后端；**无 PTX**；fatbin 布局照抄+自研 magic 0x20160329（修正死前"同 magic"初判）；cubin e_machine=0xf8/OSABI=0x42'B'(BigIsland)；nvcc=194B bash stub；JIT=libdynamiccompile.so 80MB（NVVM→ivcore 翻译层）；nvrtcGetPTX≡nvrtcGetCUBIN；四代演进+生产实态（libixattnbkd 全 AOT ivcore11）。
- **车道D ✅ 沐曦 MACA**：LLVM 19.1.3 fork 无 PTX；cu-bridge 733 CUDA 符号；ClangOffloadBundle 公开容器+.mc_fatbin 同名构；e_machine=0xfd+kd+MessagePack（HSA 血统）；xcore1000-2000/MXC280-600；勘误 llvm.xcore.*=上游 XCore CPU 目标撞名。
- **主会话 ✅**：opencl 收网（未消费码调用方=libnvidia-opencl，GLVLowerKernelSpvToNVVMIR，NVVM 7.0.1）；TileIR/.tilebc 开源闭环（cuda-tile magic 吻合+容器全格式+双注释勘误 0xCB/12B 头+tilebc_parser.py 双验证+无公开 C API 头钉版）；四栈对照总表+三大派系/兼容光谱/中间层光谱定型。
- **REPORT v1.7**：§8 三遗留全收口+§9 五节（9.1 devcode/9.2 TileIR+opencl/9.3 对照总表/9.4 天数）。PROGRESS 本条=战役终态。
- **第三轮独立复审 ✅**（councillor，12 条）：核心结论全部站得住；20 处修正（归因/行号/证据缺口/JIT 残留）**全部按建议原句改写**（metax-REPORT 正文 2 处 + PROGRESS 1 处 + L1 7 处 + L2-L3 9 处 + MASTER 3 处，`python` 精确替换 0 miss）；补证据 `work/L1-kmd/hycu-kfd-declfile.txt`、`work/L2-l3/{mccl-per-target-totals,mccl-bundle-v7-layout}.txt`、MUSA 证据 Supplementary 段。
- **续挖收官**：证据 38 文件（`work/EVIDENCE-MANIFEST.md5`）+ `work/INCIDENT-20261204-node13-oom.md`；归档同步见下一条。
