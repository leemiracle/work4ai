# RFP 5.4.1 / 5.4.2 / 5.4.3 验收标准审计 + 三脚本审查（2026-12-01）

> 审计对象：`操作系统攻关RFP项目需求清单-逐点答复-验收标准-1128-修订版-main分支.xlsx`（md5 cfcb70f7，sheet「四」K21/K22/K23，下称 **1128main**）；对照最新 `…-1130.xlsx`（v1.5，md5 02a0dab0）与 `…-1129-1.xlsx`。
> 证据来源：kccl 三分支源码（`origin/main` a765214 / 本地 `main` f1cdcdd / `improve-20261125` 6e5a177）+ 11-30→12-01 三厂商真机验收记录（`ACCEPTANCE-RECORD.md`、`DECISIONS.md`、`runs/infer/PROGRESS-STAGE{1,2}.md`）。
> 纪律：所有"实测"数字均带环境锚；η 预估为理论估算，**非实测**。
> 判定图例：🔴 必改（照原文执行会失败/不可执行）· 🟡 建议改（口径不严或环境相关，验收现场易生争议）· 🟢 可选。
> **11:xx 死机恢复后增量见 §7**：1128「main分支」实有两版（本文对象为 21:16 简化版）；1130 v1.5 为现行版且把脚本口径指向《技术建议书》附录B（已对账）；5.4.1/5.4.2 PASS 证据为裸机口径；B4/B5 结论有修正。

---

## 0. 结论速览

| 项 | 判定 | 一句话 |
| --- | --- | --- |
| K21/K22 步骤 2+4（默认口径 kccl_cross） | 🔴 | **两个 main 都会卡死**：peermem 跨 rank 协商修复 `33357d3` 只在 `improve-20261125`（`git branch --contains 33357d3` → 仅 improve 及其 wp20/wp21 分叉），`origin/main` a765214 与本地 main f1cdcdd 均无；对端为沐曦/海光时第 3 次 Broadcast 必卡（真机 .14×.15 实证，exit 6/134）。 |
| K21/K22 指标 4（peermem 记录项） | 🔴 | "无 WARN 且耗时下降"在验收硬件上**不可达**：直连需两端都能 ibv_reg GPU 显存，C500（inbox ib_core，errno=14）与 K100_AI（无海光 peer-memory）都不行 → 协商必然降级 host 中转并打两条 WARN。 |
| K21/K22 指标 1 / K22 前置 1 | 🟡 | 字面 `ibv_reg_mr  : OK` 漏 pinned 行（冒号前单空格）；**沐曦节点 GPU/pinned 注册在 inbox ib_core 下 FAIL** → 要么前置写明 ib_core 须 peer-memory capable（OFED），要么指标 1 对沐曦只要求 host 项。 |
| K21/K22 前置 2（防火墙） | 🟡 | gloo TCP `connectFullMesh` 每 rank 在**临时端口**监听（D17），只放 29520/tcp 时步骤 5 的 TCP 对照臂在 firewalld 节点会卡。 |
| K21/K22 步骤 1（容器） | 🟡 | 特权模式非必需（.18 非特权 `--device` 实证）；但**容器内必须有 rdma-core 用户态 + `/etc/libibverbs.d` + provider**，原文未提（.15 镜像整缺、.18 镜像缺 `.d` 目录，两次真机踩坑）。 |
| K23 前置 4/指标 2（模型） | 🔴 | **Qwen3.5-35B-A3B-FP8 ≈35 GB > 天垓150 单卡 32 GB** → 步骤 1"节点 A 单卡 TP=1"不可执行；1130 版删 FP8 后 Qwen3.5 BF16 ≈70 GB 三卡都装不下、Qwen3.8-27B BF16 ≈54 GB 天垓150 装不下 → 1130 的 K23 模型行**比 1128 更不可行**。 |
| K23 前置 1（版本一致） | 🔴 | 真机 vLLM 0.27.1(.14 天数)/0.29.0(.15 沐曦)/0.26.1.dev12(.18 海光)，torch 2.10.0-corex/2.10.0-metax/2.9.0-ky → 各厂商 fork **不可能一致**；sheet 七 写 pytorch 2.4.1/vllm 0.8.4 与真机 2.10/0.27 不符。 |
| K23 前置 2（两端 GPU 注册 OK） | 🔴 | 沐曦侧 FAIL；但 kccl 有 host 中转回退且 5.4.1/5.4.2 已按中转 PASS → 应降为"host 项 OK，GPU 项 OK 为加分项"。 |
| K23 前置 3 + 指标 3（接管证明） | 🔴 | "libkccl.so.2.0.0 替换原厂文件"不充分：接管副本必须 `patchelf --set-soname <原厂 soname>` + `--add-needed <原厂备份>`（海光 torch 需 `ncclGroupSimulateEnd`；海光 vLLM `find_nccl_library()`→`librccl.so.1`）；接管后 maps 显示的是**原厂路径**，不会出现 `libkccl.so.2` 字样 → 指标 3 照原文必判 FAIL。 |
| K23（天数 torch PG 旁路） | 🔴 | `.14` torch UND 36 个 `ixccl*`、0 个 `nccl*` → `gather(logits)`/`broadcast_tensor_dict`/`barrier` 走 torch PG 时**不经 kccl** → 跨厂商 TP 结构性挂死（Stage-1 TS rank0 hang exit 124）。前置须加"天数侧 kccl 为含 ixccl* 门面的版本（WP-21 ≥ f160b7d）"。 |
| K23 指标 2（η≥70% 可达性） | 🟡 | 按 kccl 实测小消息延迟 0.21–0.27 ms/次（TS×MX IB）估：35B-A3B 80 次/步 → 通信 17–22 ms/步；27B 128 次/步 → 27–35 ms/步；η≥0.7 要求单节点步时间 ≥ 80–100 ms / 125–160 ms，而 batch 8 解码典型 5–60 ms → **预估 η 0.1–0.6**（估算）。必须在测试方案预注册 η_max=2/(1+r) 与通信预算，并考虑 PP 备选。 |
| `ibv_reg_mr_test` | 🟢🟡 | 在 origin/main ✓；CLI/输出/退出码与 K21/K22 对应；nits：pinned 行空格、头注释漏退出码 4、按厂商编译、**无 HIP 分支**（海光只能 host-only）。 |
| `kccl_cross` | 🟢🔴 | 在 origin/main ✓；用法/输出与 K21/K22 对应；但**库侧 main 卡死**（见上）。HEAD 版为超集，向后兼容。 |
| `mz_vllm_bench.py` | 🔴🟡 | **不在 origin/main**（本地 main 8d8103d 起，属未 push 的 34 commits）；K23 前置 4 点名它 → 必须 push 或随交付件提供。功能缺口：无 `--rounds`（同 tag 覆盖 JSON）、无显式预热、不存全文（只有 sha16 → 无法"逐条比对"）、无 TTFT/TPOT、8 条短提示 ×128 token = 纯解码微负载、3 轮同提示词命中前缀缓存致轮间不独立。 |

---

## 1. K21 / K22（5.4.1 天数 / 5.4.2 沐曦 RDMA 异构通信）逐条审计

### 1.1 🔴 A1 默认口径在 main 上必卡死（最严重）

**原文**（步骤 2/4）：节点 A 导出 `KCCL_GPU_TYPE=TS、KCCL_GPU_RUNTIME_LIB=libcudart.so、KCCL_ORIGIN_COMM_LIB=libnccl.so、KCCL_COMM_ID=节点A以太网IP:29520`；节点 B 导出对端变量 → `kccl_cross 0 2 0 16777216` / `1 2 0 16777216`。未设 `KCCL_USE_GPU_PEERMEM`（默认开）。

**问题**：派发器按**本地** peermem 能力分叉——天数侧（有 `itr_peer_mem_drv`）走 GPU 直发，对端（沐曦/海光不能 ibv_reg GPU 显存）走 host 中转 → G2 协议错配 → 第 3 次 Broadcast `Read timeout`，exit 6/134。修复 `33357d3`（"peermem 能力跨 rank 协商"）**只在 improve 分支**。

**证据**：
- `ACCEPTANCE-RECORD.md:41`：历史（修复前）f1cdcdd(main)/a765214(origin/main)/3598d72 默认口径均在第 3 次 Broadcast 卡死；两端 `KCCL_USE_GPU_PEERMEM=0` 则全过。
- `git branch -a --contains 33357d3` → `improve-20261125`、`-wp20`、`-wp21`；`git merge-base --is-ancestor 33357d3 main` → 否；`origin/main..main`=34、`main..improve`=38。
- `git grep "disabled by negotiation" origin/main -- src/` → 无；improve 的 `src/funcs/comminitrank.h:198` 有。
- 验收环境对端只可能是 C500（.15：`ibv_reg_mr` gpu/pinned FAIL errno=14，`ACCEPTANCE-RECORD.md:26/49`）或 K100_AI（.18：无海光 peer-memory）→ 两种对端都触发。

**修法（三选一，推荐 ①+② 并列写入）**：
① 验收基线改为 **improve-20261125 ≥ 33357d3**（合入 main 并 push 后，K21/K22 原文步骤可原样通过：真机 `59297a3` 复验 bcast×3/allreduce/out/fp16/bf16/sendrecv 全 OK，`avg_ms=19.72`，`ACCEPTANCE-RECORD.md:39`）；
② 若基线仍为 main：步骤 2 两端加 `KCCL_USE_GPU_PEERMEM=0`（代价：指标 4 的 peermem 对比失效，删之）；
③ 前置 1 追加"节点 B 的 ib_core 支持 peer-memory 且对端 GPU 显存可注册"——验收硬件不满足，**不可取**。

### 1.2 🔴 A2 指标 4 记录项不可达

**原文**：`4.记录项：TIMED行avg_ms（64MiB AllReduce耗时）；加载天数peermem模块（itr_peer_mem_drv，ib_core须支持peer-memory）时无[WARN] Can't registe gpu memory且耗时下降。`（K22 同构，沐曦 metax 版）

**问题**：peermem 直连是**两端条件**（33357d3 起显式协商）。对端为 C500/K100_AI 时天数侧也必然降级，日志固定出现：
- `[WARN] Can't registe gpu memory by ibv_reg_mr. `（`src/tools/gloowrap.cpp:647`，对端打印；typo "registe" 是源码原文）
- `[WARN] rank%d: gpu peermem disabled by negotiation (peer rank%d cannot ibv-reg GPU memory; falling back to host staging)`（`src/funcs/comminitrank.h:198`，天数侧打印）

**实测记录值**（供改写参考）：TS×MX 64 MiB allreduce IB `avg_ms` 17.57/17.57（33357d3，`ACCEPTANCE-RECORD.md:37`）→ 19.72/19.72（59297a3，:39）；HG×TS 34.3 ms / HG×MX 33.7/33.1 ms（IB）vs TCP 138.5/171.3 ms（:127）；1024 元素小消息 IB 0.21–0.27 ms vs TCP 0.33–0.50 ms（:127）；三厂商 64 MiB IB 52.1 ms vs TCP 244 ms，1024 元素 IB 0.70 ms 反而慢于 TCP 0.30 ms（:166）。

**修法**：改为两臂记录项——"主臂日志含上述协商降级 WARN 属预期（对端 GPU 显存不可注册时）；记录 `TIMED allreduce … avg_ms`（参考：TS×MX IB 17.5–19.7 ms、TCP 对照臂见步骤 5）；若两端均能注册 GPU 显存则 WARN 消失、耗时下降（加分项，验收硬件不满足）"。

### 1.3 🟡 A3 前置 2 防火墙口径不足

**原文**：`防火墙放行节点A以太网IP的29520/tcp端口（建链用）`。
**问题**：IB 臂只需 29520 建链；但步骤 5 TCP 对照臂（`KCCL_DISABLE_IB=1`）走 gloo TCP，`connectFullMesh` 每 rank 在**临时端口**监听 → firewalld 开启节点（.18 实证）必须按源地址放行（D17：`firewall-cmd --add-rich-rule='rule family=ipv4 source address=<内网地址> accept'`，运行时规则，收官移除）。
**修法**：`防火墙放行节点A以太网IP的29520/tcp（建链）；对照臂（步骤5）另需放行两节点间gloo TCP数据连接（按源地址互信，或测试期间两节点间关闭防火墙）`。

### 1.4 🟡 A4 步骤 1 容器口径

**原文**：`创建测试容器（特权模式，挂载/dev及IB设备）…LD_LIBRARY_PATH含kccl及GPU运行库目录`。
**实证**：
- 特权非必需：.18 `docker run --network host --ipc host --device /dev/infiniband/uverbs0..2 --device /dev/infiniband/rdma_cm --device /dev/infiniband/issm0 --device /dev/infiniband/umad0 --cap-add IPC_LOCK --ulimit memlock=-1:-1 …`（无 privileged）→ `ibv_devices 3`、`ibv_open_device(mlx5_0) OK`（`PROGRESS-STAGE2.md:26-29`）。
- **容器内 IB 用户态栈是隐藏前置**：.15 vLLM 镜像整缺 `/etc/libibverbs.d` + `/usr/lib64/libibverbs`（Stage-1 stress IB 臂 INIT_FAIL 根因）；.18 镜像有 provider `libmlx5-rdmav34.so` 但 `/etc/libibverbs.d` 为空 → `docker cp /etc/libibverbs.d/. <ctr>:/etc/libibverbs.d/`（注意 `/.` 内容形式，否则嵌套成 `libibverbs.d/libibverbs.d/`）。
- `--network host`（或至少 KCCL_COMM_ID 可达 + IB 设备直通）是前提。
**修法**：`创建测试容器（无需特权：--network host --ipc host，--device 直通 /dev/infiniband/uverbs*、rdma_cm、umad*，--cap-add IPC_LOCK --ulimit memlock=-1）；镜像内须含 rdma-core 用户态（libibverbs.so.1 + /etc/libibverbs.d/*.driver + 对应 provider 如 libmlx5-rdmav34.so），容器内 ibv_devinfo 端口 Active；LD_LIBRARY_PATH 含 kccl 及 GPU 运行库目录`。

### 1.5 🟡 A5 指标 1 字面与退出码

**原文**：`ibv_reg_mr_test输出host/gpu/pinned三项ibv_reg_mr  : OK，退出码0（GPU显存可被IB直接注册）`。
**实证**（`test/ibv_reg_mr_test.cpp`，origin/main 与 HEAD 同）：三行分别是 `"host ibv_reg_mr  : %s"`(:287)、`"gpu  ibv_reg_mr  : %s"`(:289)、**`"pinned ibv_reg_mr: %s"`**(:299，冒号前单空格) → 按原文字面（双空格）grep 会漏 pinned。退出码：0 全成功 / 1 init(:164-222) / 2 host(:310) / 3 GPU(:311) / **4 pinned**(:312)；头注释只列到 3。
**K22 专属**：沐曦节点在 inbox ib_core 下 gpu/pinned FAIL errno=14（`ACCEPTANCE-RECORD.md:26/49`，裁决①：`.15 rmmod metax` + OFED 涉他人服务，不自行执行）→ **K22 指标 1 在验收现场能否通过取决于 ib_core 是否 peer-memory capable**。K22 前置 1 必须写明"沐曦节点 ib_core 须支持 peer-memory（OFED 或等价），metax 内置 peer client 在其后加载"，否则 K22 指标 1 应对沐曦只要求 host 项 OK（GPU 项记为记录项）。
**修法**：`指标1：ibv_reg_mr_test 三行 "host ibv_reg_mr  : OK"、"gpu  ibv_reg_mr  : OK"、"pinned ibv_reg_mr: OK"（按正则 ibv_reg_mr\s*: OK 计 3 行），退出码 0（退出码 2/3/4 分别=host/GPU/pinned 注册失败）`。

### 1.6 🟡 A6 步骤 2 变量值与设备名"以实证为准"

- `KCCL_ORIGIN_COMM_LIB=libnccl.so` → CoreX 实际文件 `libnccl.so.2`（裸机 `/root/corex-5.0.0-runtime/lib64/libnccl.so.2`，容器 `/usr/local/corex-5.0.0/lib64/libnccl.so.2`）；`KCCL_GPU_RUNTIME_LIB=libcudart.so` → 容器内 `libcudart.so.10.2`。真机 5.4.1 用的就是 `.so.2` 全路径（`ACCEPTANCE-RECORD.md:30`）。
- IB 设备名：天数 `ibp13s0` / 沐曦 `ibp23s0` / 海光 `mlx5_0`（端口 1）。
- `GLOO_SOCKET_IFNAME`：天数 `enp48s0f0` / 沐曦 `enp16s0f0` / 海光 `p38p1`(.18)、`p12p1`(.20)。
**修法**：步骤 2 加括注"库文件名以 ls 实证为准（如 libnccl.so.2 / libcudart.so.10.2）"。

### 1.7 🟡 A7 指标 3"对照臂 IB 计数器无增量"在共享 HCA 上不严

`port_xmit_data/port_rcv_data` 是**设备级**计数器；验收现场若 HCA 被他人共用（.18 为 14 个常驻容器的生产节点），对照臂期间他人流量也会造成增量。
**修法**：`对照臂：两端 kccl 日志 IBCOUNTER xmit_raw=0 rcv_raw=0，且两端端口计数器增量不构成与数据量对应的镜像`（真机 TCP 臂：全 OK、零增量、exit 0，`ACCEPTANCE-RECORD.md:51`）。

### 1.8 🟢 A8 AllGather 跳过开关

`CROSS_SKIP_ALLGATHER=1` 对 main 是必需（跨厂商 AllGather 要求每组 ≥2 卡）。improve ≥ bcb10e5 起跨组 gloo 全算子统一 host 中转，三厂商 AllGather TCP/IB 全通（FEATURES `6e5a177`）→ 若基线取 improve，可去掉该开关并把 `bcast rep=N / allreduce_fp16 / allreduce_bf16 / sendrecv -> OK` 纳入指标 2 的字面行集（HEAD `kccl_cross.cpp:217/332/343/437`）。

---

## 2. K23（5.4.3 双节点异构推理 η≥70%）逐条审计

### 2.1 🔴 B1 验收模型装不进单卡（步骤 1 不可执行）

**原文**：`验收模型：Qwen3.5-35B-A3B-FP8、Qwen3.8-27B-FP8`；步骤 1 `节点A以单卡启动vLLM服务（张量并行度=1）`。
**事实**：验收环境（sheet 三）每厂商 **1 卡**——天垓150 32 GB（.14 实测 32768 MiB）/ K100_AI 64 GB / C500 64 GB。
- Qwen3.5-35B-A3B-FP8 ≈35 GB > 32 GB → 天数单卡装不下（`ACCEPTANCE-RECORD.md:58 (e)`）→ vA 无法测。
- Qwen3.8-27B-FP8 ≈27 GB → 天垓150 勉强（KV/激活余量 ≤5 GB，须 `--max-model-len` 小、`--gpu-memory-utilization 0.9`）。
- **1130 版 K23 删去 FP8**（"Qwen3.5-35B-A3B、Qwen3.8-27B"）：BF16 口径 35B ≈70 GB（三卡都装不下）、27B ≈54 GB（天垓150 装不下）→ **1130 比 1128 更不可行，FP8 不能删**。
- 两模型三节点均无权重（.14 有 Qwen3.6-35B-A3B-FP8、Qwen3.8-27B-W8A8 他人服务占用；`ACCEPTANCE-RECORD.md:58 (b)`）；各厂商 vLLM 对 Qwen3.5 MoE（hybrid 线性注意力）的支持未验证。
**修法**：验收模型以"**单卡可装（≤ 最小卡显存 − 推理开销）**"为硬约束：① 保留 FP8 口径并换/减为 Qwen3.8-27B-FP8（紧）；② 或加一款 ≤14B BF16 dense（如 Qwen3.8-8B 类）作保底；③ 或甲方为天数节点配 2 卡（TS 侧 TP=2 + 对端 1 卡 = 2+1，kccl 支持 G2 两组，但 K23 "张量并行度=1"口径要改）。同时在 1130 版回退 FP8。

### 2.2 🔴 B2 前置 1"两节点版本一致"不可满足

真机：`.14 kccl-lab` vLLM 0.27.1 / torch 2.10.0(corex)；`.15` vLLM 0.29.0（镜像 vllm-metax 0.28.0-…-zzq-test）/ torch 2.10.0+metax3.9.0.8；`.18 kylin_vllm_dtk:v0.26.1-1127` vLLM 0.26.1.dev12 / torch 2.9.0+ky（`ACCEPTANCE-RECORD.md:186`、`PROGRESS-STAGE1.md` P0、`PROGRESS-STAGE2.md:17-18`）。各厂商 PyTorch/vLLM 是独立 fork，"版本一致"只能是**大版本一致**。sheet 七 开源清单写 pytorch 2.4.1 / vllm 0.8.4，与真机 2.10/0.27 不符，需同步。
**修法**：`…银河麒麟定制的对应厂商 PyTorch 框架及基于其上的 vLLM（两节点 PyTorch/vLLM 大版本一致，以麒麟交付版本清单为准，实际版本组合记录于测试报告）`；sheet 七 版本号对齐交付版本。

### 2.3 🔴 B3 前置 2"两端 GPU 显存注册均 OK"过严

`2.节点间通过IB网卡互联，两端ibv_reg_mr_test的GPU显存注册均为OK（支持卡间直接内存访问）` → 沐曦 inbox ib_core 下 FAIL，但 kccl 走 host 中转功能正确（5.4.1/5.4.2 已 PASS）。
**修法**：`两端 ibv_reg_mr_test 的 host 项 OK；GPU 项 OK 为加分项（决定 kccl 走 GPUDirect 直连还是 host 中转，两者均为合法路径）`。

### 2.4 🔴 B4 前置 3 + 指标 3：接管配方不充分、证明口径错误

**原文**：`3.异构通信库kccl以文件级接管方式部署（libkccl.so.2.0.0替换 原厂商的库文件）`；指标 3 `两节点推理进程maps可见libkccl.so.2`。
**实证配方**（`test/vllm_arms.sh:90-100` takeover()，Stage-1/2 沿用）：
1. 原厂库改名备份（`libnccl.so.2 → libnccl-origin.so` / `libmccl.so → libmccl-origin.so` / `librccl.so.1 → librccl-origin.so.1`）；
2. kccl 副本 `patchelf --set-soname <原厂 soname>`（vLLM pynccl 与 torch 都按原厂 soname dlopen/链接）+ `patchelf --add-needed <原厂备份>`（兜底解析 kccl 门面没有的符号：海光 torch 需 `ncclGroupSimulateEnd`，`PROGRESS-STAGE2.md:17`）；
3. 原厂路径符号链接指向 kccl 副本；`KCCL_ORIGIN_COMM_LIB` 指向备份。
接管后 `/proc/<pid>/maps` 显示的是**原厂路径**（如 `/usr/local/corex-5.0.0/lib64/libnccl.so.2`），`libkccl.so.2` 字样不会出现 → 指标 3 照原文必判 FAIL。
**修法**：前置 3 写上述三步；指标 3 改为 `maps 中原厂通信库路径对应文件的 md5 与 kccl 接管副本一致（或 kccl 调试日志出现 [DEBUG] Call ncclAllReduce/… 行），且测试期间 IB 端口计数器增长`。

### 2.5 🔴 B5 天数 torch PG 旁路（含天数配对的硬前置）

`.14` torch 2.10.0(corex) 的 `libtorch_cuda.so` UND **36 个 `ixccl*`、0 个 `nccl*`**；原厂 `libnccl.so.2` 同时导出 nccl* 53 + ixccl* 120。vLLM TP 路由：all_reduce/all_gather/reduce_scatter/send/recv → pynccl（走 kccl ✓）；`gather(logits)`/`broadcast_tensor_dict`/`barrier` → torch PG → **原厂 ixccl（绕过 kccl）** → 跨厂商 TP 在这些调用上结构性失败（Stage-1：TS rank0 hang，exit 124；`PROGRESS-STAGE1.md` P0）。沐曦侧 torch UND 40 个 `mccl*`，全在 kccl 50 门面内 ✓。
**修法**：K23 前置加 `天数节点部署的 kccl 须包含 ixccl* 兼容门面（WP-21，≥ f160b7d；.14 已建 T ixccl=36 / nccl=43 / mccl=50，`PROGRESS-WP21.md:13`），确保 torch ProcessGroup 调用同样落入 kccl`。WP-21 合入 improve 后才具备含天数配对的 K23 条件。

### 2.6 🟡 B6 指标 2 η≥70%：可达性预注册

**理论**（说明册 B.3/B.5）：等速 TP=2，η = (t/2)/(t/2 + C)，C = 每步通信总耗时 = 2L·c_ar；η≥0.7 ⇔ C ≤ 0.2143·t；异构速比 r=vA/vB 时即使通信为零 η_ideal=2/(1+r)，r≤1.857 才可能 70%。

**kccl 实测通信代价**（TS×MX IB，host 中转）：小消息（1024 元素）allreduce 0.21–0.27 ms/次；64 MiB 17.5–19.7 ms ≈ 3.8 GB/s algbw；三厂商小消息 0.70 ms。

**估算**（c_ar=0.21–0.27 ms，等速，batch 8 解码）：

| 模型 | 2L | C（ms/步） | η≥0.7 需单节点步时间 t≥ | 典型 t（估） | 预估 η |
| --- | --- | --- | --- | --- | --- |
| Qwen3.5-35B-A3B-FP8（active ≈3.5 GB/步） | 80 | 17–22 | 80–100 ms | 5–15 ms | **0.1–0.3** |
| Qwen3.8-27B-FP8（27 GB/步） | 128 | 27–35 | 125–160 ms | 30–60 ms | **0.3–0.5** |
| Qwen3.8-27B BF16（54 GB/步，仅 64 GB 卡可跑） | 128 | 27–35 | 125–160 ms | 55–110 ms | 0.45–0.65 |

prefill 重负载同样受带宽面限制：8×2k token×h=5120×2 B ≈160 MiB/次 → ≈42 ms/次（按 3.8 GB/s 线性外推）。

**结论**：按当前 kccl（host 中转 + 同步 gloo）的延迟，TP=2 对两个验收模型在 batch 8 下**预估达不到 70%**——约束在 kccl 每次集合通信的固定开销（200+ µs vs 说明册预算 17–54 µs@t=10–20 ms），这是工程攻关目标而非文本问题。验收文本应：
- (a) 测试方案**预注册** η_max = 2/(1+r)（由实测 vA/vB 得 r）与通信预算 C；
- (b) 并行策略明示：TP=2（默认）或 **PP=2**（每微批仅切分点 1 次 P2P，对延迟不敏感，理论 η 上限 (p−1)/(m+p−1) 气泡后 88.9%@m=8；但 vLLM 跨节点 PP 需 ray/multiproc executor 跨厂商编排，**未验证**）；
- (c) 备选判定条款：`若 η_max < 0.70（由两卡速比决定），以 η/η_max ≥ 0.9 判定`；
- (d) 工作负载钉死：请求集（输入/输出长度、prefill 占比）、并发 8、预热次数、3 轮是否禁用 prefix caching（同提示词重复 3 轮会命中前缀缓存，轮间不独立）。

### 2.7 🟡 B7 步骤 3"逐条比对"无物料支撑

`mz_vllm_bench.py` 只落 `sha16`（各文本前 96 字符拼接哈希，:78），不存全文；TP=1 与 TP=2 归约顺序不同会让输出从首个分歧 token 起全异（sha 必不同）→ 需保存全文并记录"首个分歧位置"。`temperature=0` 之外建议固定 `seed`、greedy。
**修法**：步骤 3 改为 `保存双节点与单节点全部输出文本（基准脚本 --save-texts），逐条比对并记录首个分歧 token 位置（浮点归约顺序差异导致的分歧不计失败）`。

### 2.8 🟡 B8 其他

- "预热"未量化：建议 ≥1 轮并发 8 预热 + conc=1 轮。
- 验收模型在各厂商 vLLM 的支持需提前验证（Qwen3.5 MoE hybrid 线性注意力架构）。
- K23 只覆盖天数×沐曦；用户范围的海光×天数 / 海光×沐曦 / 三厂商推理不在 xlsx → 可作自选加分项，但 **海光×沐曦 跨机 TP=2 正在 Stage-2 验证**（`PROGRESS-STAGE2.md`）。

---

## 3. 三脚本审查

| 脚本 | origin/main | 本地 main | improve/HEAD | 与验收文本的对应 | 问题 |
| --- | --- | --- | --- | --- | --- |
| `test/ibv_reg_mr_test.cpp` | ✓（fb98bae，三处相同） | ✓ | ✓ 314 行 | `-d <IB设备名> -g 0` 用法一致(:125)；三行输出 :287/:289/:299；退出码 :310-313 | ① pinned 行空格（A5）；② 头注释漏退出码 4；③ 编译按厂商：`-DHAVE_CUDA`（天数 CoreX `-lcudart`）/`-DHAVE_MACA`（沐曦 `-lmcruntime`）；④ **无 `HAVE_HIP` 分支** → 海光节点只能 `--host-only`（K21/K22 不涉海光，三厂商范围需补） |
| `test/kccl_cross.cpp` | ✓ 221 行（a9bd058） | ✓ 435 行 | ✓ HEAD（+fp16/bf16/sendrecv/`CROSS_TEST_RS`） | 用法 `kccl_cross <rank> <size> [device] [count]`(:2/:80)；env `CROSS_SKIP_ALLGATHER`(:188)/`CROSS_TIMED_ITERS`(:152)/`IB_COUNTER_DEV`/`CROSS_HOLD`；输出 `broadcast h[0]=…`(:119，HEAD `bcast rep=N h[0]=…`:217)、`allreduce … -> OK`(:131)、`allreduce_out … -> OK`(:146)、`TIMED allreduce iters= count= bytes_per_rank= total_ms= avg_ms=`(:174)、`IBCOUNTER dev= xmit_raw= rcv_raw=`(:179)、`[rank] done`(:220) | 脚本本身正确；**风险全在库侧**（A1 卡死是 main 的 `comminitrank.h` 缺协商，不是脚本）。`16777216` float = 64 MiB ✓；步骤 5 "1024 元素用例" = `kccl_cross 0 2 0`（count 默认 1024）✓ |
| `test/mz_vllm_bench.py` | **✗ 不存在** | ✓ 87 行（8d8103d，2026-11-19） | ✓ 同 | K23 前置 4 点名 | 🔴 不在 origin/main → 必须 push（或随交付件）；🟡 无 `--rounds`（3 轮=跑 3 次且同 tag 覆盖 `mz_vllm_<tag>.json` :81）；无显式 `--warmup`；不存全文（:78 仅 sha16）；无 TTFT/TPOT；8 条短提示×128 token = 解码微负载（对 η 不利且不代表真实负载）；模型 id 取 `data[0]`(:58)；依赖 `requests` |
| `test/vllm_arms.sh`（K23 未引用，附带） | ✗ | ✓ 188 行 | ✓ | 文件级接管配方的理论来源（:90-100） | 硬编码 `.14`/TP=4/GLM-4-9B（:26/:32），单机；K23 跨节点编排脚本仓内**没有**（不要在验收文本宣称有） |

**`mz_vllm_bench.py` 建议改法**（派 fixer，排在 WP-21/Stage-2 之后；对外契约不变、旧 JSON 字段保留）：
- `--rounds N`：每轮独立 JSON（`mz_vllm_<tag>_r<k>.json`）+ 汇总行 `BENCH_SUMMARY tag= conc= median_tok_s= min= max=`（供 η 直接取用）；
- `--warmup N`：显式预热请求（默认 1 轮 conc=8）；
- `--save-texts`：全文落 `<tag>.texts.jsonl`（含 `prompt_id`、`text`、`completion_tokens`、`ttft_s`、`tpot_ms`）；附 `mz_vllm_diff.py`：两份 texts 逐条比对，输出首个分歧 token 位置；
- `--seed`（默认 0）；`--prompt-file/--num-prompts/--input-len` 定义 prefill 占比；
- 文档注明：3 轮同提示词会命中 vLLM prefix cache → 服务端 `--no-enable-prefix-caching` 或每轮换提示词。

---

## 4. 建议修订文本（可直接粘贴，按 origin/main 口径；若基线改 improve 则按 1.8 扩充）

**K21 前置条件**
1.两台服务器：节点A装天数GPU（如天垓150），节点B装另一厂商国产AI加速卡，均安装银河麒麟高级服务器操作系统（工业版）V11，GPU/IB驱动及原厂通信库正常（ibstat端口Active）；
2.两节点经IB网卡互联，防火墙放行节点A以太网IP的29520/tcp端口（建链用）；对照臂（步骤5）另需放行两节点间gloo TCP数据连接（按源地址互信，或测试期间两节点间关闭防火墙）；
3.两节点部署异构通信库kccl及测试程序ibv_reg_mr_test、kccl_cross（kccl仓库test/源码现场编译，见README第5.2、5.4节）。

**K21 操作步骤**
1.创建测试容器（无需特权：--network host --ipc host，--device直通/dev/infiniband/uverbs*、rdma_cm、umad*，--cap-add IPC_LOCK --ulimit memlock=-1；镜像内须含rdma-core用户态：libibverbs.so.1、/etc/libibverbs.d/*.driver及对应provider），进入容器，用ixsmi查询GPU卡正常，ibv_devinfo端口Active，LD_LIBRARY_PATH含kccl及GPU运行库目录；
2.节点A导出KCCL_GPU_TYPE=TS、KCCL_GPU_RUNTIME_LIB=libcudart.so、KCCL_ORIGIN_COMM_LIB=libnccl.so.2、KCCL_COMM_ID=节点A以太网IP:29520（库文件名以ls实证为准）；节点B导出对端厂商对应变量；【若kccl基线为main分支：两端加KCCL_USE_GPU_PEERMEM=0】；
3.两端执行ibv_reg_mr_test（-d <IB设备名> -g 0，测试host内存/GPU显存/锁页内存的IB注册）；
4.记录两端IB端口计数器初值（/sys/class/infiniband/<设备名>/ports/1/counters/port_xmit_data、port_rcv_data）；节点A先后台启动kccl_cross 0 2 0 16777216，节点B再启动kccl_cross 1 2 0 16777216（均带CROSS_SKIP_ALLGATHER=1 CROSS_TIMED_ITERS=10 IB_COUNTER_DEV=<设备名>）执行功能及64MiB AllReduce计时测试；
5.再次读取两端IB计数器差值；两节点加KCCL_DISABLE_IB=1 KCCL_USE_GPU_PEERMEM=0 GLOO_SOCKET_IFNAME=<以太网网卡>重跑步骤4的1024元素用例作对照臂。

**K21 验证指标**
1.ibv_reg_mr_test输出host/gpu/pinned三项"ibv_reg_mr : OK"（按正则ibv_reg_mr\s*: OK计3行），退出码0（2/3/4分别=host/GPU/pinned注册失败）；
2.kccl_cross两端日志含Broadcast结果h[0]=0.3000、allreduce h[0]=0.9000 -> OK、allreduce_out h[0]=0.9000 -> OK、TIMED行count=16777216、done，两端退出码0；
3.64MiB用例两端IB计数器增量互为镜像（本端xmit增量≈对端rcv增量），证明数据面走RDMA；对照臂结果同样正确，两端IBCOUNTER xmit_raw=0 rcv_raw=0且端口计数器增量不构成与数据量对应的镜像；
4.记录项：TIMED行avg_ms（64MiB AllReduce耗时）；对端GPU显存不可被IB注册时，日志出现"[WARN] Can't registe gpu memory by ibv_reg_mr."与"gpu peermem disabled by negotiation … falling back to host staging"属预期降级（参考值：天数×沐曦IB 17.5–19.7ms）；两端均可注册时WARN消失、耗时下降（加分项）。

**K22**：同 K21 结构，差异：`ixsmi→mx-smi`、`KCCL_GPU_TYPE=MX、KCCL_GPU_RUNTIME_LIB=libmcruntime.so、KCCL_ORIGIN_COMM_LIB=/opt/maca/lib/libmccl.so`；前置 1 追加"沐曦节点ib_core须支持peer-memory（OFED或等价），metax内置peer client在其后加载"；指标 1 追加"沐曦节点在inbox ib_core下GPU/pinned项可能FAIL（记录，不判失败，裁决见测试方案）"。

**K23 前置条件**
验收模型：Qwen3.5-35B-A3B-FP8、Qwen3.8-27B-FP8【或以单卡可装为准替换，见裁决 D-b】
1.两台服务器分别安装两款不同的国产AI加速卡（节点A：天数GPU，节点B：沐曦GPU，以验收环境清单为准），均安装银河麒麟高级服务器操作系统（工业版）V11及银河麒麟定制的对应厂商PyTorch框架（两节点PyTorch/vLLM大版本一致，以麒麟交付版本清单为准，实际版本组合记录于测试报告），推理服务使用基于该框架的vLLM；
2.节点间通过IB网卡互联，两端ibv_reg_mr_test的host项OK（GPU项OK为加分项，决定kccl走GPUDirect直连还是host中转）；
3.异构通信库kccl以文件级接管方式部署：原厂通信库改名备份，kccl副本以patchelf继承原厂SONAME（libnccl.so.2/libmccl.so）并--add-needed原厂备份，原厂路径符号链接指向kccl副本，KCCL_ORIGIN_COMM_LIB指向备份；天数节点kccl须含ixccl*兼容门面（确保torch ProcessGroup调用同样落入kccl）；
4.测试物料已就绪：同一份模型权重、固定请求集（输入/输出长度、prefill占比预先定义）及基准测试脚本（mz_vllm_bench.py，随交付件提供）。

**K23 操作步骤**（步骤 1 加"模型须单卡可装"；步骤 3 改"保存全部输出文本逐条比对并记录首个分歧token位置"；步骤 2 加"并行策略（TP=2或PP=2）与切分方式预先在测试方案中约定，并预注册η_max=2/(1+r)"）

**K23 验证指标**
1.双节点正常启动并完成推理，输出与单节点逐条比对（浮点归约顺序差异导致的分歧不计失败，需记录首个分歧位置）；
2.η=vAB/(vA+vB)，两模型并发8口径均η≥70%（3轮中位数）；若由两卡速比决定的η_max=2/(1+r)<0.70，则以η/η_max≥0.9判定【备选条款，见裁决 D-c】；
3.两节点推理进程maps中原厂通信库路径对应文件与kccl接管副本md5一致（或kccl调试日志出现[DEBUG] Call行），且测试期间IB端口计数器增长。

---

## 5. 需用户裁决

| # | 事项 | 选项 | 建议 |
| --- | --- | --- | --- |
| D-a | kccl 验收基线分支 | ① improve-20261125（≥33357d3，38 commits）合入 main 并 push；② 维持 main 口径 + 文本加 `KCCL_USE_GPU_PEERMEM=0` | **①**：5.4.1/5.4.2 原文默认口径才能真机通过，且 AllGather/三厂商能力一起交付；② 是过渡兜底。两者都需把本地 main 的 34 commits 先 push（`mz_vllm_bench.py`/`vllm_arms.sh`/`REPRODUCE.md` 都在其中）。 |
| D-b | K23 验收模型 | ① 保持 Qwen3.5-35B-A3B-FP8（要求数天 2 卡或换卡）；② 改 Qwen3.8-27B-FP8（天垓150 紧）+ 一款 ≤14B BF16 保底；③ 自定 | **②**；1130 版删 FP8 不可取，需回退。 |
| D-c | η 条款 | ① 原文 η≥70% 不动；② 加预注册 η_max 与 η/η_max≥0.9 备选；③ 并行策略加 PP=2 备选 | **②+③**：按当前 kccl 延迟 TP=2 预估 η 0.1–0.6（估算），文本不设退路则 5.4.3 几乎必败；同时 kccl 侧立项"小消息延迟"优化（目标 c_ar ≤ 50–100 µs）。 |
| D-d | `mz_vllm_bench.py` 改造 | ① 现在派 fixer；② 排在 WP-21/Stage-2 之后 | **②**（舰队并发 2 已满槽）。 |
| D-e | 1130 v1.5 是否为现行版 | ① 以 1130 为准（K21/K22 同 1128，K23 模型行需回退 FP8）；② 以 1128main 为准 | 以甲方最新版为准，但 K23 FP8 必须保留。 |

---

## 6. 证据索引

- 真机记录：`kccl-accept-20261130/ACCEPTANCE-RECORD.md` :18 IB 栈 / :26,:49 沐曦 errno=14 / :30 执行口径 / :34-37 5.4.1 四项 / :39 59297a3 复验 / :41 修复前卡死 / :51-52 5.4.2 / :58 5.4.3 阻塞 / :90-127 海光配对 / :166 三厂商 / :186 版本。
- 决策：`DECISIONS.md` D10(:14) / D11(:15) / D17(:21) / D19(:23) / D24(:28)。
- 推理线：`runs/infer/PROGRESS-STAGE1.md`（P0：torch UND ixccl 36 / mccl 40、TP 路由、hang exit 124）；`runs/infer/PROGRESS-STAGE2.md` :16-29（非特权容器、docker cp 坑、provider、`ncclGroupSimulateEnd`、`find_nccl_library`）；`runs/wp21/PROGRESS-WP21.md` :13-16。
- 源码：`test/ibv_reg_mr_test.cpp` :125/:287/:289/:299/:310-313；`test/kccl_cross.cpp`（HEAD）:2/:160/:217/:230/:245/:273/:278/:287/:427；（origin/main）:80/:102/:152/:174/:179/:188/:220；`test/mz_vllm_bench.py` :34-38/:50-55/:58/:78/:81；`test/vllm_arms.sh` :26/:32/:86/:90-100/:175/:183；`src/tools/gloowrap.cpp` :642/:647；`src/funcs/comminitrank.h` :198。
- git：`origin/main`=a765214（test/ 11 文件，无 mz_vllm_bench.py/vllm_arms.sh）；本地 main=f1cdcdd（领先 34，未 push）；improve=6e5a177（领先 main 38）；`33357d3` 仅 improve 系；`mz_vllm_bench.py`/`vllm_arms.sh` 首现 8d8103d（2026-11-19）。
- 前作：`work4ai/讲透宇宙/03-查/讲透KCCL/RFP-5.4-验收标准与70%依据-20261128.md`（A.4 origin/main 口径、B.3/B.5 η 理论）。本文修正其两处：A.3 "main 上 1+1 轻量用例是最稳路径"——**默认口径在 main 上卡死**（A1）；A.4 "peermem 由前置条件降为记录项"——记录项写法不可达（A2）。

---
## 7. 11:0x 增量（死机恢复后核验，死机时点 10:59:26）

### 7.1 「1128-main分支」实有两版，本文对象是后改的简化版

| 文件 | mtime | md5 | 性质 |
| --- | --- | --- | --- |
| `203_…-1128-修订版-main分支.xlsx` | 21:03 | cf615a0e | 11-28 交付版（含精确字面行/接管三步配方/编译入口指针） |
| `操作系统攻关RFP…-1128-修订版-main分支.xlsx`（**本文对象**） | 21:16 | cfcb70f7 | 上表 3 格手工简化后改名发出（§1–§4 全部引用均对此版） |

三格差异（203 版 → 简化版）及其后果：
- K21/K22 前置 3：删 `（libkccl.so.2）` 与 `（kccl仓库main分支test/源码现场编译，见README第5.2、5.4节，沐曦侧加-DHAVE_MACA）` → 编译入口指针丢失，复现性下降（🟡，建议回填）。
- K21/K22 指标 2：`含Broadcast结果h[0]=0.3000 (expect 0.3)、allreduce … -> OK、allreduce_out … -> OK、TIMED行count=16777216、done` → `结果 -> OK、done` → 对 origin/main 与 HEAD 两版输出都成立（HEAD 已把 `broadcast h[0]=…` 改成 `bcast rep=N h[0]=…`），简化反而更稳（🟢，可保留；若基线改 improve 建议按 §1.8 扩回）。
- K23 前置 3：三步接管配方 → `libkccl.so.2.0.0替换 原厂商的库文件` → **重新放大 🔴 B4**（缺 soname/add-needed；且"替换原厂文件"这个部署形态恰好是 maps 看不到 libkccl.so.2 的形态，见 7.4）。
- K23 前置 4：`基准测试脚本（固定提示词、输出长度上限128 token、temperature=0）` → `基准测试脚本（mz_vllm_bench.py）` → 脚本成为验收点名的物料（暴露面见 7.2）。

### 7.2 1130 v1.5 为现行版：异构相关改动只有四处，🔴 全部保留

1130 相对简化版：K21/K22 指标 4 与 K23 指标 3 末尾各加 `（测试脚本参见"技术建议书"附录B章节）`；K23 验收模型 **删 FP8**（`Qwen3.5-35B-A3B、Qwen3.8-27B`，B1 判定成立且更不可行）；E23 "多个节点"→"节点"并点名沐曦/天数（无害）。K21/K22 其余原文、K23 "两节点版本一致"/"GPU显存注册均为OK"/"maps可见libkccl.so.2"/η≥70% 全部未动 → **§1/§2 的 🔴🟡 对 1130 逐条有效**，修改目标应以 1130 为准。

**《技术建议书 20261130》附录B 对账**（`/home/lwz/文档/xwechat_files/…/面向视源CAE仿真场景的二期服务器操作系统攻关项目技术建议书 20261130.docx`，段落 521–1096，whitespace 归一后 difflib）：

| 附录B 条目 | 内容 | 与仓内版本对账 | 判定 |
| --- | --- | --- | --- |
| (1) 原理 | η=vAB/(vA+vB)≥70% + 逐条一致双判据；"η 每降 1 个百分点≈1% 耗时用于 allreduce；批越大 η 越高" | 等速 TP 下 η=1−通信耗时占比，推导正确；与 §2.6 可达性估算不矛盾（它是定义，不是可达承诺） | 🟢 |
| (2) `ibv_reg_mr_test.cpp` | 291 非空行 | **≡ origin/main fb98bae**（similarity 1.0000；三分支同 blob） | 🟢 与 §3 一致：pinned 行单空格、头注释返回码只列到 3、**无 HIP 分支** |
| (3) `mz_vllm_bench.py` | 71 非空行 | ≡ 本地 main 3d70727，仅 docstring 删去"多 arm/移植自 uccl/口径"6 行，**功能完全相同** | 🟡 附录B 即交付载体 → "不在 origin/main" 的暴露面降低（仍建议 push 保持仓/文档一致）；§3 的功能缺口（无 --rounds/预热/全文/TTFT-TPOT、同 tag 覆盖、前缀缓存）**原样进入附录B** |
| (4) `kccl_cross.cpp` | 204 非空行 | **≡ origin/main a9bd058**（similarity 1.0000）；对 HEAD 6e5a177 相似度仅 0.58 | 🟡 附录B 是 origin/main 口径（与 xlsx main 版自洽）；**HEAD 新增的 `#elif defined(HAVE_HIP)`（11-30）/fp16/bf16/sendrecv/`CROSS_UID_FILE`/三连 Broadcast 均未进附录B** → ① K21/K22 节点 B 若为海光，附录B 版无 HIP 分支编不过（HEAD 版才有）；② 若基线改 improve（D-a ①），附录B (4) 须同步换版 |

### 7.3 🟡 A9（新增）5.4.1/5.4.2 的 PASS 证据是裸机口径，xlsx 写的是容器口径

`ACCEPTANCE-RECORD.md:30`："执行方式：**裸机**，`LD_LIBRARY_PATH=/root/kccl-imp/build:<GPU 运行库>`"；`run_t1.sh:23` 同（ssh 直跑，无 docker exec）。K21/K22 步骤 1 却是"创建测试容器…进入容器"。容器路径多出两个从未在 kccl_cross 上验证过的前置：
- IB 用户态栈（§1.4 A4，.15 整缺 / .18 缺 `.d`）；
- **glibc 版本标签互载**（WP-21 #4 / Stage-2 P0 新钉版）：Kylin 宿主工具链构建的 kccl 引用 `pthread_cond_clockwait@GLIBC_2.28`（Kylin 回植私有标签，来自 gloo 静态对象），Ubuntu 厂商容器 glibc 2.39/2.35 只有 `@GLIBC_2.30` → verneed 失败（.18 59297a3 宿主构建必现；.14 WP-21 构建需 shim `libcw28.so`；.14 59297a3 构建在补 libibverbs + `LD_PRELOAD libmcruntime` 后可加载，`PROGRESS-STAGE1.md:57`——可加载性随构建而异，**不能假设宿主产物容器内可用**）。
**修法（二选一）**：① 步骤 1 改"裸机或容器内执行（容器口径须先在容器内验证 kccl 可加载、ibv_devinfo Active）"；② 保持容器口径，验收前补一次容器内 `kccl_cross` 真机（三厂商各一），并把 kccl 构建口径写进前置 3："kccl 在容器内或与容器同 glibc 的工具链构建"。

### 7.4 B4 修正：maps 显示的是 symlink 真实路径，指标 3 原文可保留

§2.4 写"接管后 maps 显示原厂路径"——只对"cp 覆盖原厂文件"形态成立。Stage-2 P1 铁证（`PROGRESS-STAGE2.md:39/§S2-P1`）：`/opt/dtk/lib/librccl.so.1 -> /work/tk/libkccl-takeover.so`，maps 出现 `libkccl-takeover` ×6 → **maps 记录的是 symlink 目标真实路径**。因此只要接管副本**文件名保留 `libkccl.so.2`**（如 `/opt/kccl/libkccl.so.2`，内部 `patchelf --set-soname librccl.so.1` + `--add-needed librccl-origin.so.1`），指标 3 "maps 可见 libkccl.so.2" **照原文成立**，不必改成 md5 口径。
**修法（替换 §2.4 的修法）**：前置 3 = `原厂通信库改名备份；kccl 接管副本（文件名保持 libkccl.so.2）以 patchelf 继承原厂 SONAME（libnccl.so.2/libmccl.so/librccl.so.1）并 --add-needed 原厂备份；原厂路径改为符号链接指向该副本；KCCL_ORIGIN_COMM_LIB 指向备份`；指标 3 原文不动（md5/[DEBUG] Call 作为争议时的佐证）。

### 7.5 B5 升级：torch PG → kccl 的单机铁证已成立（WP-21 #4，10:57）

`.14` 容器 `kccl-lab`，`LD_PRELOAD` WP-21 库（f160b7d→23eea18，`T ixccl=36/nccl=44/mccl=50`，`check_symbols.sh` RC=0，原型三重对账 36/36）：`init_process_group('nccl')`+`all_reduce` 臂 `PROBE_OK sum=1024` + `[DEBUG] Call CommInitRankConfig`/`Call AllReduce` + maps 含 libkccl；对照臂 0 条 DEBUG（`runs/wp21/torchpg_preload.log`/`torchpg_control.log`）。→ K23 "天数侧须含 ixccl* 门面" 的修法**已有单机实证**，剩跨机 TS×MX 复验（Stage-3）与合入（未做：#7/E/#6 待续）。附带两条对 K23 有用的钉版：`KCCL_COMM_ID` 不得与 torch `init_method` 同端口（TCPStore 与 NetStore 争用→ncclSystemError）；preload 模式下 kccl 须列在 libcudart 之前（文件级接管不涉及）。

### 7.6 对 1130 的最终修订清单（在 §4 基础上的增减）

| 格 | 改动 | 来源 |
| --- | --- | --- |
| K21/K22 前置 3 | 回填 `（libkccl.so.2；kccl 仓库 test/ 源码现场编译，见 README §5.2/§5.4，沐曦侧 -DHAVE_MACA；海光侧需 improve ≥ 1f7a3d1 的 kccl_cross）` | 7.1 / 7.2(4) |
| K21/K22 步骤 1 | 容器口径加"kccl 须在容器内或同 glibc 工具链构建；镜像含 rdma-core 用户态"（或改"裸机或容器"） | 7.3 / A4 |
| K21/K22 指标 4 / K23 指标 3 的"参见附录B" | 保留，但附录B (3)(4) 须随 D-a/D-d 换版同步 | 7.2 |
| K23 验收模型 | 回退 FP8 并按 B1 加"单卡可装"硬约束 | 7.2 / B1 |
| K23 前置 3 | 改 7.4 的 symlink 配方；**指标 3 原文保留** | 7.4 |
| K23 前置 1 | 追加 kccl 构建口径（容器内/同 glibc） | 7.3 |
| **K21/K22 指标 1（新增，13:3x 订正）** | 追加环境前置备注：「天数节点 ib_core 须为带 peer-memory 接口的 MLNX_OFED 构建（Kylin V10 inbox ib_core 无此接口，`/sys/module/ib_core/srcversion` 留档）且 `lsmod | grep itr_peer_mem_drv` 非空——两者均为现场构建、非 OS 自带、须随开机加载；且天数 peermem 先于其他厂商 peer client 注册；验收现场 `lsmod` 清单留档」；说明混插节点"有 OFED ib_core 但缺天数 peermem"时 gpu 项不是 FAIL 而是内核崩溃（12-01 .14 实证） | 8.4 |
| 其余 | 同 §4（K21/K22 步骤 2 `KCCL_USE_GPU_PEERMEM=0` 或基线 improve≥33357d3；指标 1 正则+退出码；前置 2 防火墙；K23 前置 1 版本/前置 2 host 项/ixccl 门面/η 预注册） | §4 |

### 7.7 裁决清单增补

| # | 事项 | 建议 |
| --- | --- | --- |
| D-f | 附录B (3)(4) 是否随基线/脚本改造换版 | 若 D-a 选 improve 或 D-d 改造脚本 → 附录B 同步换版（附录B 是验收点名的脚本来源，仓/文档/真机三处必须同版） |
| D-g | 5.4.1/5.4.2 容器口径 | 补一次容器内 kccl_cross 真机（三厂商各一），否则改文本为"裸机或容器" |
| D-e 修订 | 现行版 | 以 1130 为修改目标（7.2），本文 §4 文本按 7.6 增减后回写 |
| ~~D-h（12-01 12:5x）~~ → **D-h′（13:3x 订正）** | ~~`.14` 是否授权 `insmod itr_peer_mem_drv.ko`（+ 持久化）~~ → **`.14` 是否授权把 inbox IB 栈整体切换回 `/root/ofed-build/mlnx-ofa_kernel-23.10/` 的 OFED 13 模块 + insmod itr**（用户 13:3x「全部做完」按 D-h 原义可视作授权，但前置实测不成立：inbox ib_core 无 peer 接口，单 insmod 必 Unknown symbol；换栈是共享节点系统级操作，**未执行，重新请示**） | 两个选项：**(A) 现在换栈**（~15 条 rmmod/insmod，前提 `ib_uverbs` refcount=2 的使用者清零、同事容器不依赖 IB；不持久化、下次重启再丢；之后禁止 `rmmod/modprobe metax`）——解锁 K21/K22 指标 1 天数 gpu OK 与 TS 侧 IB 快路径；**(B) 不换**——以 11-30 三 OK 记录为历史证据、验收文本写明环境前置（8.4），`.14` 今天只跑 host-MR 臂。**建议 B**（在实验节点上复现一个会崩整机的手工环境，收益只有一条指标的证据复核，风险由同事容器承担；验收现场的环境前置应由驱动安装流程保证，而非手工 insmod）。持久化（OFED 正规安装或 `/lib/modules` 覆盖 + itr 开机加载）另立工单 |

---

*生成：2026-12-01 10:4x（§0–§6）· 11:1x 增量 §7（死机 10:59 恢复后核验）· 主会话（glm-5.4）· 用户令"结合整个过程验证验收标准是否正确/是否需要修改、三脚本是否正确"。未动 xlsx、未动源码；脚本改造与 xlsx 回写待裁决。*

---

## §8 按最新代码能否成功（improve-20261125 HEAD 6e5a177；WP-21 23eea18 未合入）——三问直答（12-01 12:xx，用户令"不限 main 分支、直接回答"）

### 8.1 逐项判定（✅ 可过 / ❌ 过不了 / 🟡 有条件）

| 项 | 最新代码 | 依据 | 改法 |
|---|---|---|---|
| K21/K22 步骤 4 + 指标 2 + 指标 3（kccl_cross 默认口径、IB 计数器镜像、TCP 对照臂） | ✅ | peermem 跨 rank 协商 33357d3 仅在 improve；真机默认口径 IB：TS×MX 17.5–19.7 ms / HG×TS 34.3 ms / HG×MX 33.7 ms，IB 计数器两端逐字节同值；**海光配对 IB 臂 `run_hg_pair.sh:21` TXP="" 即 xlsx 默认口径**（不是 PEERMEM=0 臂）；TCP 对照臂零增量 exit 0 | 不改；`CROSS_SKIP_ALLGATHER=1` 可删（bcb10e5 后三厂商 AllGather 全通） |
| K21 指标 1（天数端三项 OK） | ✅ 裸机 | ACCEPTANCE-RECORD:34 | 不改 |
| K22 指标 1（沐曦端 gpu/pinned） | ❌ | inbox ib_core 下 ibv_reg_mr gpu/pinned FAIL errno=14（EFAULT），代码无法改变 | 改"host 项 OK 且退出码 0 为必需，gpu/pinned 为记录项"；或前置要求 OFED ib_core + metax peer-memory |
| 节点 B=海光时指标 1 | ❌ 脚本层 | ibv_reg_mr_test.cpp blob fb98bae 三处同、无 HIP 分支 → 海光端只能测 host | 派 fixer 补 `-D__HIP_PLATFORM_AMD__` 分支（hipMalloc/hipMallocHost + libamdhip64）；或口径改 host 项 |
| K21/K22 指标 4（"加载天数 peermem 模块时无 WARN 且耗时下降"） | ❌ 不可达 | 对端 C500/K100_AI 不能 ibv_reg GPU 显存 → 协商降级两条 WARN 是预期（`gloowrap.cpp:647` + `comminitrank.h:198`）；host 中转路径下与天数 peermem 模块无关 | 改记录项："记录 TIMED avg_ms；两端均可注册 GPU 显存时无 WARN，否则记录协商降级 WARN（预期行为）" |
| 步骤 1 容器口径 | 🟡 | 5.4.1/5.4.2 PASS 是裸机（ACCEPTANCE-RECORD:30）；容器两坑：IB 用户态栈缺（.15 Stage-1 `ibp23s0 unusable`）、Kylin glibc 2.28 私有版本标签（.18 必现 / .14 随构建而异） | "裸机或容器（容器须 /dev/infiniband + libibverbs + provider；kccl 在容器内或同 glibc 工具链构建）"；特权模式非必需 |
| 步骤 2 裸名 `KCCL_ORIGIN_COMM_LIB=libnccl.so` / `KCCL_GPU_RUNTIME_LIB=libcudart.so` | ✅ 有条件 | nvwrap.h:46-47 原值直传 dlopen；天数容器 `/usr/local/corex/lib64/libnccl.so→libnccl.so.2`、`libcudart.so→.10.2` 符号链存在且目录在镜像默认 LD_LIBRARY_PATH；宿主 `/root/corex-5.0.0-runtime/lib64/libnccl.so` 同 | 加一句"指向原厂真实文件；**接管态容器里 libnccl.so.2 已指向 kccl-takeover（kccl-lab 11-30 23:01 现状）→ 会 kccl→kccl 递归**，验收环境须先 restore 或写全路径 libnccl.so.5.0.0.2289" |
| K23 前置 1 "两端 vLLM 版本一致" | ❌ 不可满足 | 0.27.1(TS)/0.29.0(MX)/0.26.1.dev12(HG) 厂商分支 | 改"以各厂商发行版为准，记录版本号" |
| K23 前置 2 "两端 GPU 显存注册均 OK" | ❌ | 同 K22 指标 1 | 改 host 项 |
| K23 前置 3 "libkccl.so.2.0.0 替换原厂库文件" | 🟡 配方不完整 | 字面 cp 覆盖不够：海光 torch 33 UND 含 `ncclGroupSimulateEnd`（kccl 无）→ 副本须 `--add-needed` 原厂备份；天数 torch 36 UND `ixccl*` → WP-21 合入前 torch PG 必旁路；沐曦/海光配方 Stage-1/2 P1 铁证已过 | 写三步配方：备份原厂 → 副本 `patchelf --set-soname <原厂 soname>` + `--add-needed <原厂备份/运行库>` → 符号链指向副本 |
| K23 前置 4 模型 | ❌ 装不下 | Qwen3.5-35B-A3B bf16≈70 GB、Qwen3.8-27B≈54 GB vs 天垓150 32 GB（TP=2 每卡仍 35/27 GB + KV） | 改 ≤14B（GLM-4-9B 18 GB → 每卡 9 GB 可行）或厂商量化版（FP8 支持未验） |
| K23 步骤 2 "跨节点分布式方式启动双节点服务" | ❌ 零对跑通 | Stage-1 TS×MX：torch PG init IB/TCP 双 FAIL（.14 ixccl* 旁路 + .15 IB 栈）；Stage-2 HG×MX：P1 接管铁证过、P2 TP=2 刚起即死机未验；WP-21 ixccl 门面仅单机铁证 | 先完成验证再写；天数侧依赖 WP-21 合入 + 跨机复验 |
| K23 指标 2 η≥70% | ❌ 未测 | 无任何跨厂商 TP=2 数据；按实测小消息 c_ar 0.21–0.27 ms 估 batch 8 下 η 0.1–0.6 | 预注册 η_max=2/(1+r)，门槛改 η/η_max≥0.9；或并发加大 / PP=2 备选 |
| K23 指标 3 "maps 见 libkccl.so.2" | 🟡 | symlink 态 maps 显示真实路径（`libkccl-takeover ×6`） | 副本命名 libkccl.so.2（set-soname 继承）或证据口径加 `[DEBUG] Call` |

### 8.2 三厂商 IB 异构推理现状（分层）
- **通信库层 ✅**：kccl 跨厂商集合通信走 IB（gloo ibverbs + host 中转）三对全通——TS×MX / HG×TS / HG×MX，1024 元素与 64MiB 双向 PASS，三厂商 AllGather 亦通。前提：两端 host 内存 ibv_reg_mr OK（三家都 OK）、HCA 可用、容器带 IB 用户态栈。
- **推理框架层 ❌**：vLLM 跨厂商 TP=2 **没有任何一对跑通，IB/TCP 均无**。阻塞点：天数 torch PG 走 ixccl* 绕过 kccl（结构性，WP-21 修）；沐曦容器缺 IB 用户态栈（Stage-2 已给 `docker cp /etc/libibverbs.d/.` 配方，.18 验证过）；海光接管配方已过 P1，P2 未验；再加版本不一致、模型装不下、η 未测。
- 结论：**"支持 IB 异构推理"目前只能在通信库层成立；推理层要等 WP-21 合入 + 跨机 TP=2 验证 + η 实测后才能写进验收。**

### 8.3 WP-22 实测回填（12-01 12:3x，fixer commit `ea9a394` @ improve-20261125-wp22，未合入）
- HIP 分支落地：`#elif defined(HAVE_HIP)`（hipSetDevice/hipMalloc/hipMallocHost/hipFree/hipFreeHost/hipGetErrorString），守卫扩为 MACA||CUDA||HIP；**字面输出行与退出码语义零改动**；无 `-D` 仍仅 host。
- 编译口径勘误：g++ 直编不过（`hip_runtime_api.h` 的 hipGetErrorString/hipFreeHost 在 `__HIP_PLATFORM_AMD__` 守卫内，17 errors）→ 海光须 `/opt/dtk/bin/hipcc -O2 ibv_reg_mr_test.cpp -o ibv_reg_mr_test -DHAVE_HIP -libverbs`（README §5.4 已按实改写）。
- **.18 K100_AI 实测**（`-d mlx5_0 -g 0`）：`host ibv_reg_mr  : OK` / `gpu  ibv_reg_mr  : FAIL`（errno=14 Bad address，LOCAL_WRITE-only 重试亦 14）/ `pinned ibv_reg_mr: OK`，退出码 3；host-only 版 EXIT=0。→ 海光端 **pinned 可注册（新正面事实）**，gpu 不可（无 peer-memory 客户端，环境事实）。
- .15 C500 复测：host OK / gpu FAIL / pinned FAIL errno=14，EXIT=3（与 ACCEPTANCE-RECORD 一致）。
- 结论对 K21/K22 指标 1 的影响不变：海光端有了 HIP 分支后不再是 SKIPPED，但"三项 OK"字面仍不达（gpu FAIL）→ 文本仍须改为"host（海光加 pinned）项必需，gpu 项记录"。
- .14 回归项（CUDA 版三 OK）BLOCKED：**.14 于 11:39 整机断网**（ping 100% loss、ssh 超时、.15 旁路不通），CUDA 构建 RC=0 已取证、运行未取证；合入 improve-20261125 暂挂，待 .14 恢复重跑后勾销。~~时间相关：WP-21 #7（kccl-lab 两卡）与 WP-22 .14 宿主 GPU0 用例同时在跑，因果无法远程判定。~~ → **12:5x 订正：断网 = 12-01 11:42:07 内核 Oops，触发者正是 WP-22 #3 那次 `ibv_reg_mr_test -d ibp13s0 -g 0`（kdump `Comm: ibv_reg_mr_test`），与 WP-21 无关（其 #7 从未启动）。根因与环境前置见 §8.4——#3 不能照原样重跑。**

### 8.4 .14 内核崩溃根因 → K21/K22 指标 1 的环境前置（12-01 12:5x，kdump 只读取证）
- **事实**：`vmcore-dmesg.txt`（`.14:/var/crash/127.0.0.1-2026-12-01-11:42:07/`）：`NULL pointer dereference at 0xa2` in `metax_mem_acquire+0x48/0x240 [metax]`，链 `ib_uverbs_reg_mr → ib_umem_get_peer → __ib_umem_get → ib_peer_umem_get [ib_core] → metax_mem_acquire [metax]`，`Comm: ibv_reg_mr_test`。`.14` 这台"天数节点"插有一块沐曦卡（PCI 31:00.0 `9999:4083`，同事用 `zzq-vllm-metax-*` 容器跑 vLLM），沐曦 KMD `metax` 3.100.0 由 `/etc/udev/rules.d/70-metax.rules` 开机加载并注册为 ib_core peer-memory client；对天数显存 VA 做 acquire 即空指针 → **整机挂死，连带拖垮同事容器**。
- **为什么 11-30 能过（13:3x 订正：ib_core 身份）**：~~ib_core（inbox 路径、带 OFED `peer_mem` backport）~~ → 崩溃 boot 的 `vmcore-dmesg:4719` 模块表为 `ib_core(OE) mlx5_ib(OE) mlx5_core(OE) ib_uverbs(OE) ib_umad(OE) ib_cm(OE) iw_cm(OE) rdma_cm(OE) rdma_ucm(OE) ib_ipoib(OE) mlxdevm(OE) mlxfw(OE) mlx_compat(OE)`——**整套 IB 栈是 `/root/ofed-build/mlnx-ofa_kernel-23.10/` 现场构建的 MLNX_OFED 23.10 模块（OE=树外）**，其中 `ib_core.ko`（srcversion `D192DA34…`，10-27 19:27）含 `ib_register_peer_memory_client`；而 inbox `kernel/drivers/infiniband/core/ib_core.ko.xz`（srcversion `6C793014…`，2024-04-25）**二进制里没有该符号**（`xz -dc | grep -ac` = 0；`~/.bash_history` 无换栈记录——10-27 换栈是他人手工操作）。OFED ib_core 的 client 链是 FIFO（`peer_mem.c:235 list_add_tail`，`:287-292` 顺序 acquire）。天数 peermem `itr_peer_mem_drv` 10-27 19:13 在 `.14` 现场构建（`/root/corex500-src/kernel/itr_peer_mem/itr_peer_mem_drv.ko`，depends `ib_core,iluvatar`；首次 17:xx insmod 对 inbox ib_core 报 Unknown symbol，换栈后才装上），排在链首先命中；metax 直到 11-27（`rmmod metax; modprobe metax`）才注册到链尾。**12-01 崩溃 = itr 的 acquire 对该 buffer 未命中落到 metax**（为何未命中随崩溃 boot 丢失不可再证）。**12:35 重启后整套 OFED 栈与 itr 一起丢失（均未持久化）**：当前 boot 跑的是 inbox ib_core（`/sys/module/ib_core/srcversion`=`6C7930…`），metax 12:35:36「interface was not detected」= **ib_core 根本没有 peer client 接口**（不只是加载顺序）；单独 `insmod itr` 必报 Unknown symbol（13:3x 实测前置不成立，未执行）。
- **对验收文本的硬含义（13:3x 订正）**：K21/K22 指标 1「天数端 `gpu  ibv_reg_mr  : OK`」不是 OS 默认能力，**前置 = ① ib_core 为带 peer-memory 接口的 MLNX_OFED 构建（Kylin V10 inbox ib_core 无此接口，GPU MR 一律 errno=14）＋ ② 天数 peermem `itr_peer_mem_drv` 已加载**；在沐曦卡共存节点上 ① 在而 ② 缺失时，gpu 项不是"FAIL errno=14"而是**内核崩溃**；①② 都缺时是 errno=14（fail-safe）。→ 1130 修订清单增补（K21/K22 指标 1 备注）：「环境前置：天数节点 ib_core 为带 peer-memory 接口的 MLNX_OFED 构建（`/sys/module/ib_core/srcversion` 留档）且 `lsmod | grep itr_peer_mem_drv` 非空——两者均为现场构建、非 OS 自带、须随开机加载（`.14` 两者皆未持久化，重启即丢）；节点不得混插其他厂商 GPU 或须保证天数 peermem 先注册。验收现场 `lsmod` 清单留档（与 §5 风险"V11 peermem 须现场重确认"合并）。」
- **对本次实验的影响（13:3x 按订正后事实重写）**：单独 `insmod itr_peer_mem_drv.ko` **不可行**（inbox ib_core 无 `ib_register_peer_memory_client`），恢复 11-30 环境 = D-h′：把 inbox IB 栈（`ib_core` 及其 12 个使用者：rpcrdma/ib_iser/ib_isert/ib_srpt/rdma_ucm/ib_umad/ib_ipoib/iw_cm/rdma_cm/ib_cm/ib_uverbs/mlx5_ib，加 mlx5_core/mlxfw）整体卸下，按依赖序 insmod `/root/ofed-build/mlnx-ofa_kernel-23.10/` 的 13 个模块，再 insmod itr——共享节点系统级操作、不持久化、且**不要** `rmmod/modprobe metax`（否则 metax 入链尾后 12-01 的崩溃向量重新上膛）。当前 inbox ib_core 下 **GPU 显存 MR 只会 errno=14、无崩溃路径**，`.14` 现在的安全口径放宽为：✅ kccl IB 臂（`KCCL_USE_GPU_PEERMEM=0`，host MR）重开；✅ WP-22 #3 可跑但结果只能到「host OK / pinned OK / gpu FAIL errno=14 / EXIT=3」（环境受限，三 OK 不可得）；❌ 原厂 ixccl over IB 仍 `IXCCL_IB_DISABLE=1`、一切要求天数 GPU MR 成功的用例 BLOCKED 到 D-h′。5.4.1/5.4.2 的 PASS 记录（11-30）仍有效，但其环境前提须补注。
