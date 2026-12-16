# RFP 5.4.x 异构通信 / 异构推理 验收标准修订 + 70% 指标科学来源（2026-11-28）

> 用途：视源 CAE 二期 RFP《需求清单-逐点答复-验收标准-1128.xlsx》第 5.4.1/5.4.2/5.4.3 三行 K 列「验收标准」的可操作化改写，以及答辩时解释"双节点推理速度 ≥ 各节点速度之和的 70%"的科学依据。
> 前提声明：**双节点异构分布式推理本项目尚无实测数据**，下文 70% 的全部论证基于并行计算理论与公开文献，不是内部实测结论。

## A. 验收标准修订（已落盘，两版）

- 原件：`~/文档/xwechat_files/wxid_8wy348v8l2bt21_4aa6/msg/file/2026-11/203_联合协议附件2：…-验收标准-1128.xlsx`（未动）
- **improve 版**：同目录 `…-1128-修订版.xlsx`——按 kccl `improve-20261125` 分支能力写（含 1+1 AllGather / kccl_suite 混合 1+1 / 15ms 门槛），口径见 A.1/A.2。
- **main 版**：同目录 `…-1128-修订版-main分支.xlsx`——用户 2026-11-28 裁定"按 main 分支做一版，improve 版怕过不了"。**现行文本按 GitLab 远端 `origin/main`（a765214，2026-10-28）口径重写（A.4）**，只引用远端 main 上存在的文件与字面输出，对本地 main（f1cdcdd）同样成立；首版按本地 main 写的口径（A.3，引用 kccl_cross_bw/REPRODUCE.md/sendrecv 行）在远端 main 上不存在，已被 A.4 取代。
- 两版均只改 sheet「四、…」K21/K22/K23 三个单元格（回读对账：其余单元格零差异；无公式，不需重算）；沿用原格体例（宋体 12 / 两端对齐 / 垂直居中 / 自动换行 / 黄底）。
- 行高：K21/K22 触及 Excel 行高上限 409pt（约 26–27 行），K23 357.9pt。若打开后末行被截，可把 K 列加宽或字号降 1 号。

### A.1 5.4.1 / 5.4.2（天数 / 沐曦 RDMA 异构通信）

体例：前置条件（环境/IB 互联/peermem/测试物料）→ 操作步骤（容器+smi → kccl 环境变量 → ibv_reg_mr_test → IB 计数器初值+kccl_cross → kccl_suite 混合模式+kccl_cross_bw/kccl_perf → 计数器差值+KCCL_DISABLE_IB=1 对照臂）→ 验证指标（五条）。

与 kccl 仓的对应关系（全部为仓内已有资产）：

| 验收步骤/指标 | kccl 资产 | 判定口径来源 |
| --- | --- | --- |
| 三类内存 IB 注册 | `test/ibv_reg_mr_test.cpp` | 字面输出 `host ibv_reg_mr  : OK` / `gpu  ibv_reg_mr  : OK` / `pinned ibv_reg_mr: OK`；返回码 0 全成功 / 1 init / 2 host / 3 GPU / 4 pinned（头注释漏 4，README §5.4 有）；前提 LD_LIBRARY_PATH 命中与驱动匹配的 libcuda（REPRODUCE T6） |
| 跨厂商冒烟 | `test/kccl_cross.cpp` | `bcast h[0]=0.3`、`allreduce h[0]=0.9 (expect 0.9) -> OK`、allgather 列表、退出码 0；REPRODUCE.md T2 |
| 全算子正确性 | `test/kccl_suite.cpp`（混合模式） | `SUMMARY pass= fail= skip= xfail=` 行，fail=0；RUNBOOK 三零判读（无 FATAL/Read timeout/terminat/Aborted/Segmentation） |
| 带宽 | `test/kccl_cross_bw.cpp`、`test/kccl_perf.cpp` | algbw/busbw（nccl-tests 同款公式） |
| 数据面证明确走 RDMA | IB 端口计数器 `port_xmit_data`/`port_rcv_data` 两侧镜像；`KCCL_DISABLE_IB=1` 对照臂 | README §5.3 / REPRODUCE.md T3（64MiB×10 次：xmit_raw=rcv_raw=178,606,690 ×4B） |
| 64MiB AllReduce ≤15ms 门槛 | 实验室实测 1+1：7.15ms（GPU 直连）/10.24ms（重叠中转）/22.11ms（host 中转） | **improve 版写入、main 版已降为记录项**：REPRODUCE §8 明文"性能受负载影响 ±30% 内正常，判定以数值正确性和退出码为主"，且 15ms 隐含两端 peermem 直连前提 |

### A.2 5.4.3（双节点异构推理 ≥70%）

- **验收模型按用户 2026-11-28 指定改为 Qwen3.5-35B-A3B-FP8、Qwen3.8-27B-FP8**（原格写 resnet152）。
- 口径：推理速度 = 固定请求集总输出 token 数 / 总墙钟（tokens/s），并发 8，预热后 3 轮取中位数；v_A、v_B 为各节点单卡单节点服务，v_AB 为同一模型实例参数分布于两节点的双节点服务；η = v_AB/(v_A+v_B) ≥ 70%，两个模型均需满足；正确性 = temperature=0 输出逐条比对；RDMA 证据 = IB 计数器增量 + `/proc/<pid>/maps` 可见 libkccl。
- 对应 kccl 资产：`test/vllm_arms.sh`（三 arm 编排，`--conc 1 8` 基准、GPU 空闲门禁）、`test/mz_vllm_bench.py`（固定 8 条提示、temperature=0、输出 tokens/s、sha16 确定性指纹）、`test/PYTORCH-INTEGRATION.md`（vLLM 接管面：`grep libkccl /proc/<pid>/maps`）。
- 测试方案里要预先钉死的三件事（否则指标不可比）：并行方式（TP/PP/EP 及切分点）、并发数与请求集、两节点框架/模型版本一致。

### A.3 main 分支版（`…-1128-修订版-main分支.xlsx`，2026-11-28）

**分支事实**：kccl `main`=f1cdcdd（2026-11-20），是 `improve-20261125` 的祖先（后者领先 29 commits）。两分支 `test/` 差异仅 kccl_suite.cpp（+120，XFAIL 机制等）/run_matrix.sh/ci-local/check_symbols/kccl_extprobe/t_unit；**kccl_cross / kccl_cross_bw / kccl_perf / ibv_reg_mr_test / REPRODUCE.md / PYTORCH-INTEGRATION.md / vllm_arms.sh / mz_vllm_bench.py 两分支完全相同**。库侧 `src/`+`include/` 差 2700+/909-（allgather/broadcast/sendrecv/comminitrank/gloowrap/netstore）。

**main 分支能力边界 → 验收文本的收缩**（源码/文档实证）：

| 项 | improve-20261125 | main（f1cdcdd） | main 版处置 |
| --- | --- | --- | --- |
| 1+1 单卡组 AllGather | WP-03 单卡组顺序协议（simmix31 同机全绿，跨机 1+1 复测挂账） | 不支持：跨厂商 AllGather 要求每组 ≥2 卡（REPRODUCE §5.3）；simmix31 上 r1 段错误 / r3 读超时 / r0 r2 卡死（IMPROVE-PLAN WP-01 验证③） | kccl_cross 必须 `CROSS_SKIP_ALLGATHER=1`；AllGather 不作判定项 |
| 混合域 Broadcast root≠0 | WP-04 root 泛化 | 方向硬编码 G0→G1，root 落对端组 → invalid argument + 45s 超时级联 + core dump | kccl_cross 默认 root=0 用例 |
| kccl_suite 混合 1+1 | simmix31 20/0/4 三组合全绿 | 主矩阵对 AllGather/Bcast 无跳过开关（`SUITE_OPS` 只控 AllReduce 的 sum/prod/max/min），1+1 必死在 AllGather 段；SUMMARY 无 xfail 字段 | suite 不作 1+1 判定项（lab 验证口径是 4+4：.14 TS×4 + .13 MX×4，须每组 ≥2 卡） |
| TCP 对照臂 | WP-02：tcp 模式强制 peermem=false | `comminitrank.h` tcp 分支不重置 `use_gpu_peermem`（默认 true）→ 可能向 gloo 递交 GPU 指针 | 对照臂写 `KCCL_DISABLE_IB=1 KCCL_USE_GPU_PEERMEM=0 GLOO_SOCKET_IFNAME=<以太网口>`（run_matrix mixed 臂同款：.14 enp48s0f0 / .13 p1p1） |
| 跨机混合域现状 | simmix31 全绿；跨机 mixed41 挂账 | 11-12 4+4 全绿（仅余 fp64 原厂族）；**11-19 起跨机混合域负载下流死锁**（main `docs/VENDOR-REPORTS.md` 报障三：IB/TCP 双口径 Read timeout，五窗 61→0 PASS，疑驱动/HCA 状态累积劣化，节点 10-26 起未重启） | 1+1 轻量用例（1024 元素 + 64MiB 单次）是 main 上最稳的跨机路径；**验收前必须在健康集群状态复测** |
| vLLM 跨机 TP | tp_cross pending | tp_cross blocked（报障三） | K23 只写测量协议，不宣称仓内已有跨节点编排脚本（vllm_arms.sh 单机 TP=4 硬编码） |

**main 版三格相对 improve 版的改动**：
- K21/K22：① 删 AllGather（步骤写明 `CROSS_SKIP_ALLGATHER=1`）；② 删 kccl_suite/kccl_perf，步骤改为 kccl_cross 全检查项 + kccl_cross_bw；③ ibv_reg_mr_test 指标改字面输出 `host/gpu/pinned … ibv_reg_mr  : OK` + 退出码 0；④ kccl_cross 指标改字面行（`bcast h[0]=0.3000 (expect 0.3)` / `allreduce h[0]=0.9000 -> OK` / `allreduce_out -> OK` / `sendrecv -> OK` / `done`，两端退出码 0）；⑤ 对照臂加 `KCCL_USE_GPU_PEERMEM=0 GLOO_SOCKET_IFNAME`；⑥ 15ms 门槛降为记录项；⑦ peermem 由前置条件降为记录项（host 中转路径功能判定不受影响）；⑧ `KCCL_COMM_ID` 明确"节点 A 以太网 IP"，防火墙只放行 29520/tcp；⑨ OS 名称对齐验收环境"银河麒麟高级服务器操作系统（工业版）V11"；⑩ 编译入口 `test/REPRODUCE.md` 第 4.3 节（沐曦侧 `-DHAVE_MACA`），`KCCL_ORIGIN_COMM_LIB=/opt/maca/lib/libmccl.so` 沐曦须显式指定，LD_LIBRARY_PATH 含 kccl 及 GPU 运行库。
- K23：① "vLLM 框架"→"银河麒麟定制 PyTorch 框架 + 基于其上的 vLLM"（对齐 RFP E23 原文）；② 接管证明改"文件级接管（PYTORCH-INTEGRATION §5 第 4 条：原厂改名 libnccl-origin.so + patchelf --add-needed + libkccl.so.2 顶替）+ maps 可见 libkccl.so.2"（vLLM PyNccl dlopen+dlsym 绕过 LD_PRELOAD）；③ 基准脚本描述改实况（8 条固定提示、输出上限 128 token、temperature=0、`--conc 1 8`、sha16 指纹，中位数事后算）；④ 输出比对保留容差条款；⑤ 跨节点并行策略"预先在测试方案中约定"。

**两版共同的核对结论（2026-11-28 源码逐条核对）**：脚本位置全部在 `kccl test/`，源码形态（main 有 test02 ELF，improve 已删；suite/perf 走 CMake `KCCL_BUILD_TESTS=ON` 或 run_matrix build14/build13，cross/cross_bw/ibv_reg_mr_test 手编）；KCCL_GPU_TYPE 取值 NV/MX/TS/HG；IB 计数器路径/单位（4 字节）/镜像与 README §5.3 一致；KCCL_DISABLE_IB 语义一致。

**验收环境级风险（与分支无关）**：验收硬件每厂商各 1 卡（天垓150 / K100_AI / C500）→ 只能 1+1 拓扑；lab 仅验证 天数×沐曦 配对，**天数×海光、沐曦×海光 跨厂商零实测**（海光只做过单厂商 2 卡 RCCL）；lab 全是 Kylin V10/4.19，**V11 上 ib_core 是否带 peer-memory 接口、peermem 模块能否加载须现场重确认**；两个 Qwen FP8 模型在天数/沐曦 vLLM 上能否起服务未验证（.15 现有沐曦 vLLM 跑的是非 FP8 qwen3.8-27b）。

### A.4 origin/main（GitLab 远端 main）口径修正——现行 main 版文本（2026-11-28 晚）

**触发**：用户核对发现"main 分支没有 kccl_cross_bw 脚本"。查证结论：**"main"有两个**——

| | 本地 `main` | 远端 `origin/main`（gitlab.kylincloud.org/chizhiwei/kccl） |
| --- | --- | --- |
| HEAD | f1cdcdd（2026-11-20），领先远端 **34 commits 未 push** | a765214（2026-10-28） |
| `test/` 内容 | 38 文件（含 kccl_suite/perf/cross_bw/REPRODUCE.md/PYTORCH-INTEGRATION.md/mz_vllm_bench.py/vllm_arms.sh/run_matrix.sh…） | 仅 11 文件：kccl_cross.cpp / ibv_reg_mr_test.cpp / kcclibv.cpp,h / nvlib.h / test01–05 / test02 ELF |
| `docs/` | 有（VENDOR-REPORTS/LEDGER…） | **无 docs/ 目录** |
| kccl_cross_bw | 有（6fb264f，2026-11-03，blob aee10022；提交说明仅"单机 4×CoreX 22.6GB/s@64MB"验证，**跨厂商 1+1 带宽从未实测**；文件 rendezvous `/tmp/kccl_cross_uid.bin`，rank1 轮询 60s；本地 REPRODUCE.md §4.3 也没有它的编译命令） | **无** |
| REPRODUCE.md / PYTORCH-INTEGRATION.md / mz_vllm_bench.py / vllm_arms.sh | 有（85aeecb `fix/netstore-fatal-and-reproduce` 分支衍生，未合入远端 main） | **无** |
| kccl_cross.cpp | 435 行（18226d3）：bcast/sendrecv/fp16/bf16 全检查项 | 221 行（a9bd058）：仅 Broadcast root=0 / AllReduce / AllReduce out-of-place / Timed / AllGather（可跳） |
| ibv_reg_mr_test.cpp | fb98bae | fb98bae（**三处相同**） |
| libkccl SONAME | `libkccl.so.2`（VERSION 2.0.0/SOVERSION 2） | 同 |
| README §5.2 跨厂商 kccl_cross / §5.3 IB 计数器 / §5.4 ibv_reg_mr_test / §4 环境变量 | 有 | **有，章节号相同** |
| `CROSS_SKIP_ALLGATHER` / `CROSS_TIMED_ITERS` / `IB_COUNTER_DEV` / `KCCL_DISABLE_IB` / `KCCL_USE_GPU_PEERMEM` / `GLOO_SOCKET_IFNAME` | 有 | **有**（README §4 + kccl_cross.cpp:152/158/188） |
| vLLM/torch 接管 | PYTORCH-INTEGRATION.md（LD_PRELOAD + 文件级接管 + 依赖链） | **无文档无脚本**（README:1376 仅一条 ncclGetAsyncError 开发备注） |

**现行 main 版（origin/main 口径）相对 A.3 的改动**：
- K21/K22：① 删 kccl_cross_bw，带宽/耗时记录项改用 kccl_cross 自带 `TIMED allreduce … avg_ms`（两处 main 都有）；② 启动命令改 `kccl_cross 0 2 0 16777216` / `1 2 0 16777216`（第 4 参 count，两处 main 用法相同），一次跑完功能 + 64MiB 计时；③ 编译入口改"仓库 README 第 5.2、5.4 节"（两处 main 同章节号；沐曦侧 `-DHAVE_MACA`）；④ 判定行改两处 main 的公共字面：`Broadcast结果h[0]=0.3000 (expect 0.3)`（远端打 `broadcast h[0]=…`、本地打 `bcast rep=N h[0]=…`，按值判）、`allreduce h[0]=0.9000 (expect 0.9000) -> OK`、`allreduce_out h[0]=0.9000 -> OK`、`TIMED行count=16777216`、`done`；**删 `sendrecv -> OK`**（远端 main 无此用例）；⑤ 物料只列 ibv_reg_mr_test、kccl_cross。
- K23：① 删 `PYTORCH-INTEGRATION.md` 引用，文件级接管写法内联（原厂库改名备份 + libkccl.so.2 顶替原厂文件名 + `KCCL_ORIGIN_COMM_LIB` 指向备份——`KCCL_ORIGIN_COMM_LIB` 在远端 README §4 有定义）；② 删 `mz_vllm_bench.py` 路径，基准脚本只写口径（固定提示词、输出上限 128 token、temperature=0）；其余（并发 8、3 轮中位数、η≥70%、maps 见 libkccl.so.2、输出比对容差）不变。
- 回读对账：仅 K21/K22/K23 差异、无公式、三行行高 407pt（估 26 行）。

**仍需注意**：远端 main 上 vLLM 文件级接管**没有任何实测记录**（接管验证全部在未合入分支的 PYTORCH-INTEGRATION/vllm_arms 里），5.4.3 的可行性风险在交付侧而非文本侧；远端 main 的 NetStore 连接失败路径未修（85aeecb 在旁支），`KCCL_COMM_ID` 填错时表现为崩溃而非干净退出——操作步骤里"以太网 IP、29520/tcp 放行"两条必须照做。

## B. "异构 70%" 的科学来源

### B.1 指标的数学形式

设节点 A 单节点推理速度 $v_A$（tokens/s），节点 B 为 $v_B$，双节点分布式推理速度 $v_{AB}$：

$$\eta \;=\; \frac{v_{AB}}{v_A+v_B}\;\ge\;0.7$$

$\eta$ 是**异构并行效率**（实际吞吐 / 速度之和），基线 $v_A+v_B$ 称为**加性基线**（additive / sum-of-speeds baseline）。

### B.2 为什么基线是"速度之和"而不是"n 倍"

同构系统的并行效率 $E=S/n$，分母是统一的单机时间。异构两节点没有公共单机基准（$v_A\ne v_B$），"2 倍加速"无从谈起。Sun & Chen (1990, *A better model of parallel speedup*, ICPP) 的异构固定负载模型给出标准答案：$n$ 台相对速度 $s_i$ 的处理器，负载按比例 $f_i$ 分配，执行时间

$$T_n=\max_i\frac{f_i\,T_1}{s_i},\qquad \sum_i f_i=1$$

最优分配 $f_i\propto s_i$ 时 $T_n=T_1/\sum_i s_i$，即**加速比上界 = 速度之和**。加性基线因此是"可分负载 + 完美均衡"的理论上界；要求 ≥70% 就是要求实际达到这个上界的七成。LLM 推理的负载（请求、token、层、专家）天然可分，前提成立。当 $v_A=v_B=v$ 时 $\eta=v_{AB}/(2v)$ 退化为普通并行效率 $E$。

### B.3 从 70% 反推开销预算（Amdahl → Karp–Flatt）

以等速两节点张量并行（TP=2，每卡半份参数）为例：单节点每步解码耗时 $t$，双节点每步 $=t/2+c$，$c$ 为每步总通信开销（含同步与不均衡）。

$$S=\frac{v_{AB}}{v_A}=\frac{t}{t/2+c},\qquad \eta=\frac{S}{2}$$

$$\eta\ge 0.7\iff S\ge 1.4\iff c\le\Big(\tfrac{1}{1.4}-\tfrac12\Big)t=0.2143\,t$$

Amdahl 形式 $S=\dfrac{n}{1+(n-1)s}$（$s$ = 串行占比）在 $n=2$ 时给出 $s=2/S-1=0.4286$；Karp–Flatt 度量 $e=\dfrac{1/S-1/n}{1-1/n}$ 在 $n=2$ 时同为 $0.4286$。两者说的是同一件事：

> **70% ⟺ 每步额外开销（通信 + 负载不均 + 调度）不超过单节点步时间的 21.4%（等速 TP），等价于不超过双节点理想步时间的 42.9%。**

### B.4 70% 作为工程阈值的出处

- **不是某条标准条文**，而是 HPC 并行效率的经验达标线：并行程序验收常取 60–80%，HPL 的 Rmax/Rpeak 典型 60–80%，通信库带宽效率通常以线速 70% 以上为"可用"。70% 是"开销控制在三成以内"这一工程直觉的数值化。
- 理论文献锚：Amdahl 1967 (AFIPS)；Gustafson 1988 (CACM，吞吐/可扩展负载视角——本指标用吞吐口径，属 Gustafson 型)；Sun & Chen 1990 (ICPP，异构)；Karp & Flatt 1990 (CACM)；α–β 通信模型 Hockney 1994；LogP Culler et al. 1993 (PPoPP)；可分负载均衡 Bertsekas & Tsitsiklis 1989。
- LLM 分布式推理文献锚：Megatron-LM (Narayanan et al., SC'21) ——张量并行应留在节点内高带宽域，跨节点用流水线/数据并行；Pope et al. (MLSys'23, *Efficiently Scaling Transformer Inference*) ——推理 TP/PP 的延迟-带宽权衡；GPipe (Huang et al., NeurIPS'19) 气泡公式；PipeDream (Narayanan et al., SOSP'19)；FlexGen (Sheng et al., ICML'23) ——解码受权重加载（访存）限制；vLLM/SGLang 分布式文档同样建议跨节点用流水线并行。

### B.5 LLM 解码的物理模型：70% 对跨节点到底意味着什么

**(1) 解码是访存受限**：每步时间 ≈ 每步读取的权重字节 / 显存带宽（+ KV cache 读取）。

**(2) 张量并行的通信量**：每层 2 次 AllReduce（attention 输出投影后、MLP 输出投影后），每步 $2L$ 次，每次 $B\times h\times s$ 字节（$B$ = 批内 token 数，$h$ = hidden size，$s$ = 每元素字节数）。两个验收模型的 `config.json` 实读值：

| 模型 | 层数 L | hidden h | 每步 AllReduce 次数 | 每 token 每卡线上字节（bf16） | 200Gb/s 线速串行化 |
| --- | --- | --- | --- | --- | --- |
| Qwen3.5-35B-A3B-FP8（MoE，256 专家 top-8，hybrid 线性注意力） | 40 | 2048 | 80 | 320 KiB | ≈13 µs，可忽略 |
| Qwen3.8-27B-FP8（dense，hybrid 线性注意力） | 64 | 5120 | 128 | 1.25 MiB | ≈52 µs，可忽略 |

→ 解码阶段 TP 通信是**延迟主导**（每次 AllReduce 的固定延迟 $c_{ar}$），不是带宽主导。

**(3) 等速两节点 TP=2 的效率表**：$\eta=\dfrac{t/2}{t/2+2L\,c_{ar}}$

| $c_{ar}$ \ $t$（单节点步时间） | 5 ms | 10 ms | 20 ms | 40 ms | 80 ms | 200 ms |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3.5-35B-A3B（80 次/步） | | | | | | |
| 10 µs | 0.758 | 0.862 | 0.926 | 0.962 | 0.980 | 0.992 |
| 20 µs | 0.610 | 0.758 | 0.862 | 0.926 | 0.962 | 0.984 |
| 30 µs | 0.510 | 0.676 | 0.806 | 0.893 | 0.943 | 0.977 |
| 50 µs | 0.385 | 0.556 | 0.714 | 0.833 | 0.909 | 0.962 |
| 100 µs | 0.238 | 0.385 | 0.556 | 0.714 | 0.833 | 0.926 |
| Qwen3.8-27B（128 次/步） | | | | | | |
| 10 µs | 0.661 | 0.796 | 0.887 | 0.940 | 0.969 | 0.987 |
| 20 µs | 0.494 | 0.661 | 0.796 | 0.887 | 0.940 | 0.975 |
| 50 µs | 0.281 | 0.439 | 0.610 | 0.758 | 0.862 | 0.940 |
| 100 µs | 0.163 | 0.281 | 0.439 | 0.610 | 0.758 | 0.887 |

**(4) 单次 AllReduce 的延迟预算**：$c_{ar}\le 0.2143\,t/(2L)$

| 单节点步时间 t | 10 ms | 20 ms | 40 ms | 80 ms | 200 ms |
| --- | --- | --- | --- | --- | --- |
| Qwen3.5-35B-A3B | 26.8 µs | 53.6 µs | 107 µs | 214 µs | 536 µs |
| Qwen3.8-27B | 16.7 µs | 33.5 µs | 67 µs | 134 µs | 335 µs |

解读：加速卡越慢（$t$ 越大），同一通信延迟下的 $\eta$ 越高。国产卡单卡解码步长在几十到几百 ms 量级，预算落在几十到几百 µs——RDMA 小消息可达的量级（裸 IB 实测延迟 1.8–2.4 µs），但跨厂商集合通信还要叠加 D2H/H2D、流同步与归约内核，这部分是攻关主体。

**(5) 异构速比的硬上限**：对称切分 TP 下，即使通信为零，$\eta_{\text{ideal}}=\dfrac{2}{1+r}$，$r=t_{\text{slow}}/t_{\text{fast}}$：

| r | 1.0 | 1.2 | 1.5 | 1.857 | 2.0 | 3.0 | 5.0 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| η_ideal | 1.000 | 0.909 | 0.800 | **0.700** | 0.667 | 0.500 | 0.333 |

两卡速度差超过 1.86 倍时，对称张量并行无论通信多快都到不了 70%。含通信的异构公式：$\eta=\dfrac{2/(t_{\text{slow}}+2c)}{1/t_{\text{fast}}+1/t_{\text{slow}}}$（$t_{\text{fast}}$=20ms 实例：r=1.5、c=4ms → 0.632；r=1.25、c=2ms → 0.766）。**因此异构场景的 70% 指标隐含"按算力比例切分负载"**——非对称 TP、按速度定切分点的流水线、或按卡放置专家的专家并行。

**(6) 流水线并行（PP）**：按速度选切分点（快节点多放层），理想吞吐 $=v_A+v_B$（任意 $r$），扣除气泡 $\dfrac{p-1}{m+p-1}$（$p$=2 级，$m$=在途微批）：m=8 → 88.9%，m=16 → 94.1%；**并发 1 时上限只有 50%**（m=1）。PP 每个微批只在切分点做一次 P2P（$h\times s$ 字节），通信次数比 TP 低 $2L$ 倍量级——异构双节点要达 70%，PP 是最稳的策略。

**(7) 数据并行（两份独立副本）**：$\eta\approx 100\%$，但不是"模型分布式推理"，不满足 RFP"借助节点间高性能通信设备完成模型分布式推理"的语义——K23 用"同一模型实例、参数分布于两节点"把这条路径排除。

**(8) MoE（Qwen3.5-35B-A3B）**：专家并行每层 dispatch/combine 两次 All-to-All，层间锁步受最慢节点限制；TP 仍是每层 2 次 AllReduce。MoE 的活跃参数少（每 token ~3.5B），单步 $t$ 更短，对通信延迟更敏感（同卡上 $\eta$ 比 dense 低）。

### B.6 一句话版（答辩用）

> 70% 是异构并行效率（实际吞吐 / 两节点速度之和）的达标线；数学上等价于"通信 + 不均衡 + 调度开销不超过理想时间的 42.9%"；能否达到取决于三件事——负载是否按算力比例切分、跨节点集合通信的小消息延迟是否在几十到几百微秒预算内、是否在吞吐口径（并发 ≥8）下测量。它是攻关目标值，不是既有实测结果。

### B.7 答辩红线

- 本项目（双节点异构分布式推理）**尚无实测数据**；70% 是路标目标值。
- kccl 现有可引用数据只在**带宽域**：1+1 64MiB AllReduce 7.15 ms（GPU 直连）/ 10.24 ms（重叠中转）/ 22.11 ms（host 中转）；跨机**小消息延迟未标定**（mixed41 重测挂账）；框架级 tp_cross 跨机未闭环（FEATURES pending）。
- 不宣称"已实现/已达标"；引用实验室数字必须带环境（.14 天数 × .15 沐曦，IB 200G，64MiB）。

---
*生成：2026-11-28 · 主会话（glm-5.4）· 模型 config 实读自 hf-mirror.com（Qwen/Qwen3.5-35B-A3B-FP8、Qwen/Qwen3.8-27B-FP8）；kccl 资产锚以仓内 README/REPRODUCE/PYTORCH-INTEGRATION 为准。*
