# 08 · HCQ 命令队列协议：hcq2.py 基座与 NV/QCOM 实现

> 锚点基于 commit `8e4d972b` 逐行核实；路径省略 `tinygrad/` 前缀。06 篇把 hcq2.py 当 runtime 拼图，本篇把它当**协议规范**读：命令如何表示、批次如何规划、提交如何被认领（kind 命名）、后端如何实现，及"延迟 import 解环"。

## 一、角色定位

`runtime/support/hcq2.py`（594 行）定义了从"一批 kernel 调用"到"可提交命令缓冲"的编译流水线，与 04/05 篇 kernel 编译器同构——都是 PatternMatcher graph_rewrite，对象换成命令流。它不含任何硬件知识（NV 的 QMD、AMD 的 PM4、QCOM 的 kgsl packet 全在 ops_* 后端），只提供四层服务：**prep**（:163-211，跨设备 CALL 整理）、**batch**（:213-370，分批、算依赖、织入 wait/signal/barrier/timestamp）、**encode**（:372-453，HWQueue 把命令翻成字节流+补丁表）、**link**（:517-594，地址落地、常量折叠、直写 host 内存）。后端对接全靠字符串协议：hcq2 用 `to_name(dev, queue, "submit")` 生成形如 `nv_compute_submit` 的 kind（:60 注释 "the backend matches the kind"），后端 import 时向 `Compiled.pm_encode` 注入按 kind 精确匹配的规则——ops_nv:559-562 三条、ops_qcom:299-301 一条、amd/cl/metal/null/cuda/hip 同款。hcq2 对"世界上有哪些硬件"零感知。

## 二、内部结构

### 命令构造原语（:49-161）

`make_submit`（:59-62）是协议核心节点：`UOp.sink(*cmds, arg=KernelInfo(kind)).call(q)`，队列实例本身是 `UOp.param`（:61）——**队列是图里的一个参数**；`ins`（:88）把 wait/copy/memory_barrier 等封装成 custom_function CALL。周围工具：自旋 fence（:71-77）、多流对齐 lockstep（:90-101）、流式拷贝编码 copy_submit（:103-117）、补丁器 patch（:128-140）。

### split_rdma 与 stage_copy：延迟 import 解环（:178-211）

`pm_insert_copy_staging` 两条规则开在 STORE CALL 上（:208-211）。`split_rdma`（:178-188）判跨节点（双侧有 iface 且 `peer_group` 不同 :180），**函数体内**才 `from tinygrad.runtime.ops_rdma import rdma_nic_for`（:182）；命中时为两网卡各造 wire 占位（:186），把跨节点拷贝拆成 send/recv 两个 CALL（:187-188）。`stage_copy`（:190-206）处理同节点但源不可达，同样函数体内 `from tinygrad.runtime.ops_disk import is_disk_read`（:196）；目标无 copy queue 时（:203，QCOM 即如此）现场把逐字节 copy 编成 kernel 并 `lower_and_compile`（:204-206）——**拷贝被升格为一次编译**。函数内 import 是解环必需：ops_rdma:10/ops_disk:8 顶层 import hcq2，反向即循环；延迟到规则触发——与 01 篇 ops.py 对 mixin 的"文件中部 import"同解法。

### 批规划：DepsTracker 与 BatchCtx（:213-347）

`DepsTracker`（:215）按 `(base, lane)` 维护读写区间表：写等所有重叠读写、读等重叠写（:225-226），**写获主权后裁剪早访问者区间**（:229-231）。`BatchCtx.__post_init__`（:245-262）算 touched 集合（USB GPU 够不到 host 内存，:247）、队列首用序、每设备 slots buffer（`[队列 signal][timeline][每调用 2 格 profiling]` :260-262）。`_build_queues`（:274-325）织命令序列：同队列依赖触发 `exec_barrier`（:283-287）；跨队列等待每队列只留最新 tag（:290）；**NV 特判**（:292-296，"NV waits break QMD chaining"）让带等待的 NV 计算 call 额外等前一个启动——协议层为硬件买单；closers 推进 timeline（:301-304）。`_finalize_batch`（:327-347）：fence → 逐队列 submit（:333）→ announce bump timeline（:84-86）→ 打包 `HCQInfo` 挂 CALL arg（:343-347）。`skip_wait`（:26 TODO：RDMA 一次拷贝是两批，等第一个死锁）多批时只对非最后一批置位（:368）。`sched_batches`（:349-370）入口：COPY 队列环 AMD 可开 8 条（:354）；`queue_for`（:357-360）PROGRAM→COMPUTE:0、encdec→ENCDEC:0、STORE→COPY:N。

### HWQueue 基座与编码（:374-453）

`q_rewrite`（:375-395）构成**命令词表**：三个高层入口（exec/copy/encdec）+ 七个 ins 语义 + write + loop。编码器 `q()`（:404-415）逐 word 流式写入：int 打包 `I`、BINARY 原样进 blob、CONST 按 dtype fmt 打包、**其余一切（运行时才知的地址/值）记为 patch 并占位**（:412-413）。`loop()`（:417-423）把循环体命令**物理展开**：patch 按 trip 偏移重定位拆 dword（:422），blob 自复制 `vmax` 份（:423）。`encode_cmdbuf`（:430-453）收尾：同值多 patch 合并成表+range 索引（:435-439），嵌套 linear 合并成独立 buffer（:444-449）。

### lower 与 link（:455-594）

`lower_call`（:503-515）三段重写 pm_encode→pm_lower→pm_lift（`lift` :483 把 alloc/getaddr 提为参数重编 slot）；:500-501 挂空表（06 篇总线起点）。link：`Compiled.link_bufs |= {"timeline": ...}`（:519）；`pm_resolve_link`（:550-568）把 ALLOC 变真 Buffer（:525）、EXTERN 查 link_bufs（:531）、GETADDR 落常量（:536）；`_write_host`（:541-545）**直接往 host memoryview 写定值**——链路终点是裸内存写；`hcq_compile`（:574-586）带 eager 模板缓存（:572）。

### NV 与 QCOM 实现侧

`NVQueue`（ops_nv.py:105）先扩词表——`q_rewrite = HWQueue.q_rewrite + PatternMatcher([...])`（:107-109）加私有 `nv` 直通。`NVComputeQueue`（:130）实现 **QMD 链**——`prev_qmd`（:140）让相邻启动零间隔链接，wait/内存屏障主动断链（:141-144/:156-159），release 优先挂 prev QMD（:145-148）；`NVCopyQueue`（:188）与 `NVEncDecQueue`（:203）分管拷贝与编解码。QCOM 是极简对照：`QCOMComputeQueue`（ops_qcom.py:59）只有一个队列类（:74 四种 cache flush 全开）；`QCOMDevice.has_copy_queue = False`（:308-309）——正是 stage_copy :203 手工编 copy kernel 分支存在的理由；`timestamp_divider=19.2`（:305）是 Adreno 时钟换算。

## 三、外部连接

- **上游**：`engine/realize.py` 的 exec_hcq 调 hcq_compile/hcq_link（hcq2 反向 import 其 `lower_and_compile`，:13——runtime 与 engine 双向咬合）；`arg.hcq`（HCQInfo）是调度器与运行时的数据接口。

## 四、数据流

两个 kernel（A 在 GPU:0、B 在 GPU:1 读 A 的输出）：realize 产出 PROGRAM CALL → `sched_batches` 分批 → BatchCtx 算出 GPU:1 队列 touched={GPU:0} → DepsTracker 发现 B 读 A 写重叠 → B 队列得到 `ins("wait", gpu0_signal, tag+1)`（:269），B signal（:312），closers 推 timeline（:316）→ `_finalize_batch` 产出 kind=`nv_compute_submit` 的 submit → pm_encode 命中 ops_nv → `NVComputeQueue` 把 exec 翻成 QMD patch 序列，q() 产出 blob+patches → `hcq_link` 落地址、直写 host（:541）→ GPFifo doorbell 一响，硬件按 blob 开跑。

## 五、设计决策

- **kind 字符串协议**：无接口类、无注册函数，代价是 kind 拼错无静态检查——匹配失败意味着 submit 永不被编码，错误很晚才以"图里剩了个 CALL"爆发。
- **命令也是 UOp**：wait/signal/copy 是 custom_function CALL，循环是 Ops.RANGE——命令流与 kernel IR 同一节点类型，patch/fold/loop 展开整体复用 03 篇机制。
- **为硬件缺陷让路**：NV QMD 断链特判（:292-296）写死在通用批规划器里——抽象纯洁性向正确性让步，让步被显式记录。
- **延迟 import 解环**：函数级 import 把环压到调用瞬间，附带"没配硬件不付 import 代价"；encode_cmdbuf 产出的仍是 UOp 图、link 才写死——命令缓冲生成也享受缓存（:572）与 viz（:511）。

## 六、新人提示

1. 读源顺序：:375-395 词表 → :59-62 make_submit（kind 从哪来）→ ops_nv.py:559-562（谁认领）→ 再回批规划。从 DepsTracker 起读会迷失在区间代数.
2. QCOM 无 copy queue 不是缺陷：stage_copy 会为它现场编译 copy kernel（:203-206）；`q()` 遇非 CONST 就留 patch（:412-413），想让值进 blob 静态部分，先让它在 link 前折叠成 CONST。

---
*understand 流水线 explain 工人 · 外围与工具链组 2/6 · 2026-11-18*
