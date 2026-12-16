# RFP 5.4.1/5.4.2/5.4.3 验收标准 1130 v1.5 旁存修订版说明（2026-12-01）

- 原件（未动）：`…-验收标准-1130(1).xlsx`（2026-11-30 19:52，md5 a4467305，v1.5）
- 修订版：`…-验收标准-1130-修订版.xlsx`（md5 e5336592）——只改 sheet「四、RFP项目需求清单-逐点答复-验收标准」K21/K22/K23 三格（字号 12→11pt）+ 列 K 宽度 98.56→145.00 + 三行行高；其余 sheet/格逐字节未动（无公式）。版式原因：Excel 行高上限 409pt（12pt 宋体=26 行，原件 K21/K22 已顶格），修订文本在原字号原宽下需 39 行，故降字号并加宽列 K（其他行仅因列变宽而留白增多，不会裁切）
- 依据：`RFP-5.4-验收标准审计-20261201.md` §4/§7.6/§8.4 + 用户裁决 D-a（improve ≥33357d3）/ D-b（Qwen3.8-27B-AWQ）
- 生成器：`kccl-accept-20261130/rfp/revise_1130.py`（改文案后重跑即可）

## A. 改动清单（格内位置 → 改动 → 依据 → 级别）

| 格内位置 | 改动 | 依据 | 级别 |
| --- | --- | --- | --- |
| K21/K22 前置 1 | 追加 ib_core 身份前置：天数/沐曦节点须为 MLNX_OFED 构建的 ib_core（发行版 inbox ib_core 无 peer-memory 接口），天数 itr_peer_mem_drv 已加载且先于其他厂商 peer client 注册；srcversion/lsmod 留档 | 审计 §8.4（13:3x 订正）：.14 12-01 内核崩溃=OFED ib_core 无 itr；inbox ib_core=errno=14 | 🔴 必改 |
| K21/K22 前置 2 | 防火墙补对照臂 gloo TCP 数据连接放行口径 | §1.3 A3（D17 临时端口） | 🟡 |
| K21/K22 前置 3 | 回填 libkccl.so.2 / 编译入口（README §5.2/§5.4，-DHAVE_MACA，hipcc -DHAVE_HIP）/ kccl 版本须含 peermem 协商修复（improve-20261125 ≥33357d3） | §7.1/§7.2(4)/§7.6；D-a 用户已裁决 | 🔴 必改 |
| K21/K22 步骤 1 | 容器口径由“特权模式，挂载/dev及IB设备”改为非特权最小口径 + rdma-core 用户态前置 + kccl 构建口径（容器内/同 glibc）+ ibv_devinfo Active | §1.4 A4 / §7.3 A9（glibc 2.28 私有标签互载实证） | 🟡 |
| K21/K22 步骤 2 | KCCL_ORIGIN_COMM_LIB libnccl.so→libnccl.so.2（沐曦 .15 原厂为 libmccl.so）+“库文件名以 ls 实证为准” | §1.6 A6 | 🟡 |
| K21/K22 指标 1 | 判定范围收到节点 A（本厂商）三项 OK；节点 B 仅要求 host 项 OK，GPU/pinned 在对端 ib_core 不支持 peer-memory 时允许 FAIL（记录，不判失败）；加正则与退出码含义 | §1.5 A5 / §8.1（海光 .18、沐曦 .15 在 inbox ib_core 下 EXIT=3 实证）/ §8.4 | 🔴 必改（K22 的沐曦 inbox 口径待裁决） |
| K21/K22 指标 3 | 对照臂“IB 计数器无增量”加 IB_COUNTER 行 xmit_raw=0 rcv_raw=0 口径 | §1.7 A7 | 🟡 |
| K21/K22 指标 4 | peermem 未加载时的两条 WARN 明确为“预期降级，不判失败”，并给参考值 | §1.2 A2 / gloowrap.cpp:647 + comminitrank.h:198 | 🔴 必改 |
| K23 验收模型/步骤 5 | Qwen3.8-27B-AWQ（INT4，单卡可装）为主模型；Qwen3.5-35B-A3B 以量化版且单卡可装为前提 | §2.1 B1；用户 12:5x 令（同款 AWQ）；盘上 Qwen3.8-27B-AWQ-INT4 20 GB ✓，35B-A3B 无 AWQ | 🔴 必改（35B-A3B 量化版本待定） |
| K23 前置 1 | “两节点版本一致”→“大版本一致，以麒麟交付版本清单为准，实际组合记录于测试报告”；追加 kccl 构建口径 | §2.2 B2（vLLM 0.27.1/0.29.0/0.26.1 实证）/ §7.3 | 🔴 必改 |
| K23 前置 2 | “GPU显存注册均为OK”→“host 项 OK，GPU 项为加分项” | §2.3 B3 | 🔴 必改 |
| K23 前置 3 | 接管配方改 symlink + patchelf set-soname/add-needed 三步；指标 3 原文“maps 可见 libkccl.so.2”保留 | §2.4 B4 / §7.4（Stage-2 P1 maps 实证 libkccl-takeover ×6） | 🔴 必改 |
| K23 前置 3 | 追加“天数节点 kccl 须含 ixccl* 兼容门面” | §2.5 B5 / §7.5（WP-21 #4 单机铁证，已合入 db7e551） | 🔴 必改 |
| K23 前置 4 | 固定请求集口径（输入/输出长度、prefill占比预先定义）；脚本能力要求（多轮中位数/预热/全文比对/TTFT-TPOT）未写入格内，见 B | §3 mz_vllm_bench.py 功能缺口 / D-d | 🟡 待裁决（脚本改造时机） |
| K23 步骤 2 | 并行策略加 TP=2 或 PP=2；预注册两卡速比 r 与 η_max=2/(1+r)（仅记录，不改指标 2） | §2.6 B6 / D-c（用户令 η≥70% 真测） | 🟡 待真测 |
| K23 步骤 3/指标 1 | “逐条比对”→保存全部输出文本并记录首个分歧 token 位置 | §2.7 B7 | 🟡 |
| K23 指标 3 | “maps 可见 libkccl.so.2”加括注“接管副本文件名” | §7.4 | 🟡 |

## B. 仍待裁决（修订版按“建议文本”写入，可按裁决回退）

- **K22 指标 1 沐曦 inbox ib_core 口径**：修订版写为“GPU/pinned 项 FAIL——记录，不判失败”；若验收现场沐曦节点已装 OFED ib_core 则三项 OK 应作硬指标。
- **D-c η 条款**：用户令 η≥70% 真测，指标 2 原文未动；步骤 2 只加预注册 r/η_max 记录项，η/η_max≥0.9 备选未写入，待真测结果。
- **D-d mz_vllm_bench.py 改造**：前置 4 只写「随交付件提供」（能力要求未入格，见下条），脚本本身待改造（--rounds/预热/全文/TTFT-TPOT）。
- **D-f 附录B 换版**：K21/K22/K23 的“参见附录B”保留；附录B (3)(4) 仍是 origin/main 口径，须随基线 improve 换版。
- **D-g 容器口径**：步骤 1 写容器口径 + kccl 构建口径；若不补容器内 kccl_cross 真机，建议改“裸机或容器”。
- **Qwen3.5-35B-A3B 量化版本**：无 AWQ；GPTQ-Int4 候选（需单卡可装 + 三家 vLLM 可加载实证）。
- **版式**：三格 12→11pt + 列 K 加宽（脚本自动取最小可用宽），为行高上限所迫；若坚持 12pt 原宽，需删减约 1/3 文本（审计 §4 建议文本的 🔴 项已全保留，🟡 项仅保留零成本的几条）。
- **未写入格内的 🟡 建议**（格内为版式从简，细节见审计稿）：容器 --device 明细（/dev/infiniband/uverbs*、rdma_cm、umad*）→ 格内写「挂载/dev/infiniband设备」；mz_vllm_bench.py 能力要求（--rounds 中位数/预热/全文比对/TTFT-TPOT）→ 格内只写「随交付件提供」，改造另行排队（D-d）。

## C. 逐格 diff（原件 → 修订版，按行）

### K21

```diff
-1.两台服务器：节点A装天数GPU（如天垓150），节点B装另一厂商国产AI加速卡，均安装银河麒麟高级服务器操作系统（工业版）V11，GPU/IB驱动及原厂通信库正常（ibstat端口Active）；
-2.两节点经IB网卡互联，防火墙放行节点A以太网IP的29520/tcp端口（建链用）；
-3.两节点部署异构通信库kccl及测试程序ibv_reg_mr_test、kccl_cross。
+1.两台服务器：节点A装天数GPU（如天垓150），节点B装另一厂商国产AI加速卡，均安装银河麒麟高级服务器操作系统（工业版）V11，GPU/IB驱动及原厂通信库正常（ibstat端口Active）；天数节点IB内核栈须为MLNX_OFED构建的ib_core（含peer-memory接口，发行版inbox版无），且天数peermem模块itr_peer_mem_drv已加载并先于其他厂商peer client注册（两者非OS自带，须随开机加载；srcversion与lsmod清单随测试报告留档）；
+2.两节点经IB网卡互联，防火墙放行节点A以太网IP的29520/tcp端口（建链用）；对照臂（步骤5）另需放行两节点间gloo TCP数据连接（按源地址互信，或测试期间两节点间关闭防火墙）；
+3.两节点部署异构通信库kccl（libkccl.so.2）及测试程序ibv_reg_mr_test、kccl_cross（kccl仓库test/源码现场编译，见README第5.2、5.4节，沐曦侧加-DHAVE_MACA、海光侧hipcc加-DHAVE_HIP；kccl版本须含peermem跨rank协商修复，improve-20261125 ≥33357d3）。
-1.创建测试容器（特权模式，挂载/dev及IB设备），进入容器，用ixsmi查询GPU卡正常，LD_LIBRARY_PATH含kccl及GPU运行库目录；
-2.节点A导出KCCL_GPU_TYPE=TS、KCCL_GPU_RUNTIME_LIB=libcudart.so、KCCL_ORIGIN_COMM_LIB=libnccl.so、KCCL_COMM_ID=节点A以太网IP:29520；节点B导出对端厂商对应变量；
+1.创建测试容器（非特权：--network host --ipc host，挂载/dev/infiniband设备，--cap-add IPC_LOCK --ulimit memlock=-1；镜像含rdma-core用户态库；kccl在容器内或同glibc工具链构建），进入容器，用ixsmi查询GPU卡，ibv_devinfo端口Active，LD_LIBRARY_PATH含kccl及GPU运行库目录；
+2.节点A导出KCCL_GPU_TYPE=TS、KCCL_GPU_RUNTIME_LIB=libcudart.so、KCCL_ORIGIN_COMM_LIB=libnccl.so.2、KCCL_COMM_ID=节点A以太网IP:29520（库文件名以ls实证为准）；节点B导出对端厂商对应变量；
-1.ibv_reg_mr_test输出host/gpu/pinned三项ibv_reg_mr  : OK，退出码0（GPU显存可被IB直接注册）；
+1.节点A（天数）ibv_reg_mr_test输出host/gpu/pinned三项ibv_reg_mr  : OK（按正则ibv_reg_mr\s*: OK计3行），退出码0（2/3/4分别=host/GPU/pinned注册失败）；节点B的host项须OK，GPU/pinned项在对端ib_core不支持peer-memory时允许FAIL（记录，不判失败，步骤4由kccl协商降级为host中转）；
-3.64MiB用例两端IB计数器增量互为镜像（本端xmit增量≈对端rcv增量），证明数据面走RDMA；对照臂结果同样正确且IB计数器无增量；
-4.记录项：TIMED行avg_ms（64MiB AllReduce耗时）；加载天数peermem模块（itr_peer_mem_drv，ib_core须支持peer-memory）时无[WARN] Can't registe gpu memory且耗时下降。（测试脚本参见“技术建议书”附录B章节）
+3.64MiB用例两端IB计数器增量互为镜像（本端xmit增量≈对端rcv增量），证明数据面走RDMA；对照臂结果同样正确且IB计数器无增量（IB_COUNTER行xmit_raw=0 rcv_raw=0）；
+4.记录项：TIMED行avg_ms（64MiB AllReduce耗时）；天数peermem模块已加载时无[WARN] Can't registe gpu memory且耗时下降；未加载时出现该WARN及"gpu peermem disabled by negotiation … falling back to host staging"属预期降级（参考值：天数×沐曦IB 17.5–19.7ms），不判失败。（测试脚本参见“技术建议书”附录B章节）
```

### K22

```diff
-1.两台服务器：节点A装沐曦GPU（如C500），节点B装另一厂商国产AI加速卡，均安装银河麒麟高级服务器操作系统（工业版）V11，GPU/IB驱动及原厂通信库正常（ibstat端口Active）；
-2.两节点经IB网卡互联，防火墙放行节点A以太网IP的29520/tcp端口（建链用）；
-3.两节点部署异构通信库kccl及测试程序ibv_reg_mr_test、kccl_cross。
+1.两台服务器：节点A装沐曦GPU（如C500），节点B装另一厂商国产AI加速卡，均安装银河麒麟高级服务器操作系统（工业版）V11，GPU/IB驱动及原厂通信库正常（ibstat端口Active）；沐曦节点IB内核栈须为MLNX_OFED构建的ib_core（含peer-memory接口，发行版inbox版无），metax内置peer client在其后加载（两者非OS自带，须随开机加载；srcversion与lsmod清单随测试报告留档）；
+2.两节点经IB网卡互联，防火墙放行节点A以太网IP的29520/tcp端口（建链用）；对照臂（步骤5）另需放行两节点间gloo TCP数据连接（按源地址互信，或测试期间两节点间关闭防火墙）；
+3.两节点部署异构通信库kccl（libkccl.so.2）及测试程序ibv_reg_mr_test、kccl_cross（kccl仓库test/源码现场编译，见README第5.2、5.4节，沐曦侧加-DHAVE_MACA、海光侧hipcc加-DHAVE_HIP；kccl版本须含peermem跨rank协商修复，improve-20261125 ≥33357d3）。
-1.创建测试容器（特权模式，挂载/dev及IB设备），进入容器，用mx-smi查询GPU卡正常，LD_LIBRARY_PATH含kccl及GPU运行库目录；
-2.节点A导出KCCL_GPU_TYPE=MX、KCCL_GPU_RUNTIME_LIB=libmcruntime.so、KCCL_ORIGIN_COMM_LIB=/opt/maca/lib/libmccl.so、KCCL_COMM_ID=节点A以太网IP:29520；节点B导出对端厂商对应变量；
+1.创建测试容器（非特权：--network host --ipc host，挂载/dev/infiniband设备，--cap-add IPC_LOCK --ulimit memlock=-1；镜像含rdma-core用户态库；kccl在容器内或同glibc工具链构建），进入容器，用mx-smi查询GPU卡，ibv_devinfo端口Active，LD_LIBRARY_PATH含kccl及GPU运行库目录；
+2.节点A导出KCCL_GPU_TYPE=MX、KCCL_GPU_RUNTIME_LIB=libmcruntime.so、KCCL_ORIGIN_COMM_LIB=/opt/maca/lib/libmccl.so、KCCL_COMM_ID=节点A以太网IP:29520（库文件名以ls实证为准）；节点B导出对端厂商对应变量；
-1.ibv_reg_mr_test输出host/gpu/pinned三项ibv_reg_mr  : OK，退出码0（GPU显存可被IB直接注册）；
+1.节点A（沐曦）ibv_reg_mr_test输出host/gpu/pinned三项ibv_reg_mr  : OK（按正则ibv_reg_mr\s*: OK计3行），退出码0（2/3/4分别=host/GPU/pinned注册失败；沐曦节点若为发行版inbox ib_core则GPU/pinned项FAIL——记录，不判失败，裁决见测试方案）；节点B的host项须OK，GPU/pinned项在对端ib_core不支持peer-memory时允许FAIL（记录，不判失败，步骤4由kccl协商降级为host中转）；
-3.64MiB用例两端IB计数器增量互为镜像（本端xmit增量≈对端rcv增量），证明数据面走RDMA；对照臂结果同样正确且IB计数器无增量；
-4.记录项：TIMED行avg_ms（64MiB AllReduce耗时）；沐曦metax驱动（内置peer client，须在支持peer-memory的ib_core之后加载）时无[WARN] Can't registe gpu memory且耗时下降。（测试脚本参见“技术建议书”附录B章节）
+3.64MiB用例两端IB计数器增量互为镜像（本端xmit增量≈对端rcv增量），证明数据面走RDMA；对照臂结果同样正确且IB计数器无增量（IB_COUNTER行xmit_raw=0 rcv_raw=0）；
+4.记录项：TIMED行avg_ms（64MiB AllReduce耗时）；沐曦metax驱动（内置peer client，须在支持peer-memory的ib_core之后加载）时无[WARN] Can't registe gpu memory且耗时下降；否则出现该WARN及"gpu peermem disabled by negotiation … falling back to host staging"属预期降级（参考值：天数×沐曦IB 17.5–19.7ms），不判失败。（测试脚本参见“技术建议书”附录B章节）
```

### K23

```diff
-验收模型：Qwen3.5-35B-A3B、Qwen3.8-27B
+验收模型：Qwen3.8-27B-AWQ（INT4量化，单卡可装）、Qwen3.5-35B-A3B（量化版，须单卡可装）
-1.两台服务器分别安装两款不同的国产AI加速卡（节点A：天数GPU，节点B：沐曦GPU，以验收环境清单为准），均安装银河麒麟高级服务器操作系统（工业版）V11及银河麒麟定制的对应厂商PyTorch框架（两节点版本一致），推理服务使用基于该框架的vLLM（两节点版本一致）；
-2.节点间通过IB网卡互联，两端ibv_reg_mr_test的GPU显存注册均为OK（支持卡间直接内存访问）；
-3.异构通信库kccl以文件级接管方式部署（libkccl.so.2.0.0替换 原厂商的库文件）；
-4.测试物料已就绪：同一份模型权重、固定请求集及基准测试脚本（mz_vllm_bench.py）。
+1.两台服务器分别安装两款不同的国产AI加速卡（节点A：天数GPU，节点B：沐曦GPU，以验收环境清单为准），均安装银河麒麟高级服务器操作系统（工业版）V11及银河麒麟定制的对应厂商PyTorch框架，推理服务使用基于该框架的vLLM（两节点PyTorch/vLLM大版本一致，以麒麟交付版本清单为准，实际版本组合记录于测试报告）；kccl在容器内或同glibc工具链构建；
+2.节点间通过IB网卡互联，两端ibv_reg_mr_test的host项OK（GPU项OK为加分项，决定kccl走GPUDirect直连还是host中转）；
+3.异构通信库kccl以文件级接管方式部署：原厂通信库改名备份，kccl接管副本（文件名保持libkccl.so.2）以patchelf继承原厂SONAME（libnccl.so.2/libmccl.so）并--add-needed原厂备份，原厂路径符号链接指向kccl副本，KCCL_ORIGIN_COMM_LIB指向备份；天数节点kccl须含ixccl*兼容门面（确保torch ProcessGroup调用同样落入kccl）；
+4.测试物料已就绪：同一份模型权重、固定请求集（输入/输出长度、prefill占比预先定义）及基准测试脚本（mz_vllm_bench.py，随交付件提供）。
-2.停止单节点服务；以跨节点分布式方式启动双节点服务（同一模型实例，模型参数分布于两节点，集合通信经kccl走IB链路；并行策略与切分方式预先在测试方案中约定），预热后执行同一请求集；
-3.逐条比对双节点输出与单节点结果（temperature=0）；
+2.停止单节点服务；以跨节点分布式方式启动双节点服务（同一模型实例，模型参数分布于两节点，集合通信经kccl走IB链路；并行策略（TP=2或PP=2）与切分方式预先在测试方案中约定，并预注册两卡速比r与η_max=2/(1+r)），预热后执行同一请求集；
+3.逐条比对双节点输出与单节点结果（temperature=0），保存全部输出文本并记录首个分歧token位置；
-5.对Qwen3.5-35B-A3B、Qwen3.8-27B分别执行步骤1-4。
+5.对两款验收模型分别执行步骤1-4。
-1.双节点服务正常启动并完成推理，输出文本与单节点结果一致（浮点归约顺序差异导致的个别token不同不计为失败，需记录）；
+1.双节点服务正常启动并完成推理，输出文本与单节点结果一致（浮点归约顺序差异导致的个别token不同不计为失败，需记录首个分歧位置）；
-3.两节点推理进程maps可见libkccl.so.2，且测试期间IB端口计数器增长，证明跨节点推理的集合通信经kccl走RDMA链路。（测试脚本参见“技术建议书”附录B章节）
+3.两节点推理进程maps可见libkccl.so.2（接管副本文件名），且测试期间IB端口计数器增长，证明跨节点推理的集合通信经kccl走RDMA链路。（测试脚本参见“技术建议书”附录B章节）
```
