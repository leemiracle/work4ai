# ClubHeap：可编程包调度的高速可扩展优先队列（NSDI'25）— 精读笔记

## 元信息

- **论文**：ClubHeap: A High-Speed and Scalable Priority Queue for Programmable Packet Scheduling
- **作者**：Zhikang Chen（清华）、Haoyu Song（Futurewei）、Zhiyu Zhang、Yang Xu（复旦）、Bin Liu（清华，通信作者）——与 Empower/RAPID 同一作者群（陈知康/宋昊宇/刘斌系）
- **venue**：USENIX NSDI 2025（22nd，Philadelphia，2025-04-28~30，proc. pp.1421–1436；本库语料 nsdi/2025）
- **本地 PDF**：`data/venues/pdf/nsdi/2025/0303-clubheap-a-high-speed-and-scalable-priority-queue-for-progra.pdf`（17 页；pypdf 抽取约 78K 字符，正文/表格/推论证明完整可读，图内数值以正文叙述口径为准）
- **代码**：开源（脚注 1：github.com/ClubHeap/ClubHeap）
- **原型**：919 行 Chisel，参数化（K/N/P/M）；Xilinx Alveo U280 FPGA 综合实现 + Synopsys Design Compiler 45nm 开源 toolchain（FreePDK45/CACTI/bsg_fakeram）ASIC 面积分析 @800MHz
- **读法**：全文通读——§2 三需求与三类现有实现、§3 数据结构（两条 Corollary 带证明）、§4 流水线架构、§5 实现、§6 评估（K 扫描 + N/P/M 三维对比 + 二叉 vs 多路）、§7 相关工作三分法
- **定位**：可编程数据面"调度器之下的数据结构"层——补完本库 Empower（包处理）/Horus（调度决策）/MTP（传输）/ClubHeap（PQ）四件套的最后一块；PIFO 抽象提出九年（SIGCOMM'16→NSDI'25）后硬件实现首次同时凑齐 CPR=1 + S.P/S.N/LP

## 一句话与向外行解释

给可编程交换机的"包调度器"造一颗跑得最快的排序心脏：PIFO 抽象（任入队、按优先级出队）的硬件实现此前卡在"每换一个队头必须等上一次换的结果"——ClubHeap 让树的每个节点装一小撮（K 个）已排好序的元素，下一个要出的元素永远已经备在上一级，从而把相邻操作间的数据依赖拆掉，实现每时钟周期完成一次"弹出+插回"（CPR=1，理论下限）。

外行比喻：原来每次只能从抽屉拿一张牌还要等上家翻完牌，现在每层抽屉都预存了下一张候选，流水线永不空转。

## 问题定义

- **PIFO 的 CPR=1 无人达到**：调度中 pop 出的流若还有未调度包会立即 push 回（pop-push 对 = replace 原语），吞吐指标 = Cycles-Per-Replace。SR-PIFO CPR=4；RPU-BMW CPR=3；APQ 靠 SIMD 达 CPR=1 但要 O(N) 比较器。此前**没有任何可扩展实现同时做到 CPR=1**（理论下限）。
- **三大需求**（§2.1）：
  - 吞吐——64×400GE SN5400 需 33.3 Bpps，超任何已知单调度器，需 PIFO mesh；SmartNIC 100GE=148.8Mpps（BBQ 勉强够 FPGA SmartNIC 用）；
  - 可扩展性——P（rank 常是 timestamp 需高精度；non-work-conserving 算法要长留存期）与 N（多租户数十万流）两个维度；
  - Logical Partitioning（LP）——k 口交换机只需 2k 个物理 PIFO vs 不带 LP 的 k²+k 个，k=64 时省 32.5 倍。
- **现有三类实现全有短板**（Table 1）：
  - 线性结构（SR-PIFO/OPQ/APQ）：O(N) 比较器不可扩展 N——SR-PIFO N=4096 就要 ~900K LUT（U280 的 ~70%）且只跑 40MHz→10Mpps；
  - 桶结构（BBQ）：S.N 可扩展但 P 受桶数限制——2^15 桶分给 256 个逻辑队列每队只剩 P=128，难以接受；
  - 堆结构（P-Heap/BMW-Tree/Pipelined Heap）：S.P/S.N 好但被操作间数据依赖卡住无法全流水，且多数不支持 LP。
- **操作间数据依赖**（§2.3，核心障碍）：连续 pop 时最小元素沿树形成依赖链（1 是 2 的父、2 是 3 的父……），第 i 次 pop 需要 L−i 层到根的 bypass 和 L 路比较，组合逻辑与线延迟随深度爆炸——L=16、P=2^16 时要一次比较 16 个 16-bit 值选最小，时钟频率被压死，堆深度因此受限。

## 设计解剖（Clustered Binary Heap 四件套）

1. **簇状二叉堆数据结构**：每节点存最多 K 个**按 rank 排好序**的元素（cluster），堆序定义放宽为"任一孩子簇的所有元素 ≥ 父簇所有元素"。
   - Corollary 1：父不满则子必空——元素总是紧凑地聚在上层、最小元素必在根；
   - Corollary 2：第 L 层非空节点数 ≤ N/K·(1−1/2^{L−1})+1（记 B1），比独立二叉树的 M×2^{L−1}（记 B2）紧；M=16 时 ∑S_L 仅 ∑B2 的 22.9%–30.5%——**内存需求有与 M 无关的上界**，这是 LP 能力的根源（比 BBQ 的均分桶强）。
2. **依赖消除的关键不变量**：每节点保证存有其子树至少 K−1 个最小元素；提升（promotion）候选的 rank ≥ 簇内剩余元素，故下一周期的 pop 不依赖本周期的提升结果——递归被分解成**无数据依赖的子操作序列**，只需相邻层数据通路，K≥2 即可成立。
3. **三级流水线（READ/CMP/WRITE）**：每原语在每层经历三阶段，操作逐周期向下传播；每层可同时处理 3 个处于不同阶段的操作（资源无竞争，每层每阶段一套硬件）。因上层 CMP 未出结果，下层 READ **投机读两个子节点**（堆结构保证目标必为其一）——完整流水达到 CPR=1。
4. **节点布局与内存组织**：
   - 每个子簇的最小元素**上提存到父节点**——比较在父层 CMP 完成，切断跨层依赖；
   - 簇内有序使"取最小"免比较器；子树元素数只存**差值字段**（省 logN−1 bit/节点）做插入平衡（总往元素少的子树插）；
   - 兄弟节点同址存放（一次 SRAM 读出双节点），每层一块双口 SRAM 即够；浅层静态分配（B2<B1，免指针），深层动态分配（B1<B2，free list 栈式管理空闲节点对，同周期回收+分配可行）；replace 原语一次通过 = "填空位 new_min + 插入新元素"两个动作。

## 评估要点（只列读到的数字）

- **K 的权衡**（Fig.10）：
  - 频率：N=2^12/2^13 时各 K 均 ~250MHz；N=2^17 时 K=32 达 207.25MHz，比 K=2（189.57MHz）高 ~10%（层数少、布线简单）；
  - 资源：K=32 的 LUT/FF 约 6 倍于 K=2（6.2% LUT、1.6% FF）；LUT/FF 随 N 增长近似 O(logN)（N 增 32 倍，K=2 仅 +33% LUT/+68% FF）；
  - BRAM：N=2^12 时 K=32 是 K=2 的 8.6 倍（浅层 BRAM 块利用率低），N=2^17 时只差 1.63 倍；推荐 K∈{2,4,8,16}。
- **对 N**（P=2^16, M=1，Fig.11）：吞吐为 CPR=3 的 BMW-Tree 的 3 倍；N=2^17 时比 BBQ 高 63%（K=2）/72%（K=16），且省 33%/39% BRAM；小 N 时与 BBQ 吞吐相当。三者小 N 时临界路径都是组合逻辑、大 N 时都转向 SRAM 访问——CPR 成为决定性因素。
- **对 P**（N=2^12, M=1，Fig.12）：
  - ClubHeap：P 从 2^16 到 2^20 频率仅降 <3%、LUT/FF 仅 +10%、BRAM 不变；可扩到 P=2^32（频率仅再降 5.5%）；
  - BBQ：P=2^20 时吞吐被 ClubHeap 压 3.28 倍，BRAM 是 ClubHeap(K=2) 的 70 倍；P 再大 **BRAM 耗尽无法综合**。
- **对 M**（N=2^12, P=2^16，Fig.13）：M 扩到 2^8 时 K=2 频率仅降 16.7%、K=16 无降；LUT/FF 反随 M 增大而降（更多内存被综合成 BRAM 而非 LUTMEM）；内存需求有与 M 无关的 B1 上界。
- **ASIC**（45nm @800MHz）：N=2^17/P=2^16/M=1 下 BBQ 27.23mm² vs ClubHeap 4.83mm²（K=2，17.7%）/6.15mm²（K=16，22.6%）；N=2^17/P=2^32/M=28 时 61.00–63.60mm²。BMW-Tree 开源 4-way 实现撑不到 N=2^17 故未列。
- **原型规格与总吞吐**：最多 2^17 元素、28 个逻辑 PIFO、32-bit 优先级精度；FPGA 上 ~200Mpps，最坏情况保 100Gbps 线速（64B 包 148.8Mpps）。
- **二叉 vs 多路**（§6.4）：簇状三叉/四叉堆频率始终低于二叉（new_min 选择比较更多、关键路径更长）且不省资源——二叉是正解。
- **公平性处理**：P-Heap 自称 CPR=2 但把 read/compare/write 三个依赖操作压进一周期，按 1:3 折算成 CPR=6；BBQ 自称 7nm 3.1GHz 被指忽略大 SRAM 访问瓶颈。

## 批判性评估（Reviewer#2 视角）

- **零真实流量端到端实验**：吞吐全部来自 FPGA **仿真**，评估里没有任何真实调度算法（WFQ/LSTF/SRPT）在硬件上跑线速包的验证——"精确 PIFO 语义"只有结构论证，没有调度保真度证据。对一个数据结构论文这可辩护，但 17 页里给 3 页 ASIC 面积却不给一条 correctness trace，头重脚轻。
- **对比面偏窄**：Table 1 列了 H-PQ（CPR=1~4、S.P/S.N 均可）却只用一句"真实流量可能连续访问同一 heap 导致不稳定"打发，无实测；同门的 PIPO（ICNP'21）/vPIFO（SIGCOMM'24）只进相关工作不入实验。CPR=1 的稀缺性主张因此缺少对 H-PQ 的实测背书。
- **200Mpps 的语境**：FPGA 频率 ~190–207MHz，CPR=1 才勉强过 100G 最坏线速（余量仅 ~1.35 倍），且单实例距交换机 33.3Bpps 聚合需求差两个数量级——论文自己说需要 mesh，但 mesh 互连的成本与吞吐聚合完全未展开；功耗数字缺失（45nm 面积有了，mW 没有）。
- **操作时延与抽象边界未讨论**：全流水意味着一个操作要走完 L 层（~L+2 周期）才落定，in-flight 操作数受流水深度约束；对 non-work-conserving 算法（论文以"P 大→留存期长"论证 S.P 重要性）所需的 rank 改写/元素撤销（PIEO 类需求）明确不支持——诚实地写进 §7，但与 S.P 卖点之间的张力没有展开。

## 与知识库的关联

- **可编程数据面四件套收官**：Empower/RAPID（nsdi24，包处理本体——同作者群陈知康/宋昊宇/刘斌）、Horus（nsdi24，调度决策上交换机）、MTP（nsdi25，网内计算传输）、ClubHeap（nsdi25，调度器底下的数据结构）——恰好覆盖"包处理/调度/传输/数据结构"四块，是 [TOPICS.md](../../TOPICS.md) "可编程数据面→T4 原则当代重演"映射的完整案例群。
- **InvisiFlow（nsdi25）**：同一命题的两面——交换机资源约束下的设计。InvisiFlow 把遥测塞进链路空闲带宽，ClubHeap 把优先队列塞进 LUT/BRAM/时钟频率预算；两篇方法论同构：先量化瓶颈资源（带宽 vs BRAM 与线延迟），再设计结构使需求有与规模无关的上界（梯度信道 vs B1 内存界）。
- **Horus 的硬件底座**：Horus 在 Tofino 上做微秒任务调度时受 PIFO 实现能力牵制（用 ingress pipeline 变通）；ClubHeap 这类 CPR=1 的 PQ 正是那类系统在 ASIC/FPGA 上真正可用的地基——读 Horus 时"调度器数据结构哪来的"这个悬念在此闭环。
- **机制/策略分离（T4）**：ClubHeap 只做机制（rank 已算好、入队出队），策略（rank 怎么算、层级怎么组织）完全留给上层——PIFO 抽象的 Unix 式分层在硅层的严格执行。

## snowball 待读清单

1. **PIFO 原文**（Sivaraman et al., SIGCOMM'16 [51]）——抽象与 SR-PIFO 的源头，本领域的"机制/策略分离"宣言。
2. **BBQ**（Atre/Sadok/Sherry, NSDI'24 [4]）——最强直接对手，HFFS 桶路线的完整论证；本文所有 P/M 扩展性对比的参照系。
3. **BMW-Tree**（Yao et al., SIGCOMM'23 [62]）+ **vPIFO**（Zhang et al., SIGCOMM'24 [68]）——堆路线前作与同群后续（虚拟化层级调度），ClubHeap 的直接谱系。
4. **PIPO**（Zhang et al., ICNP'21 [66]）——同门扩展抽象（bounded-delay 调度），ClubHeap 自称可嵌入其中的宿主。
5. **SP-PIFO**（NSDI'20 [1]）/ **AIFO**（SIGCOMM'21 [64]）——近似路线代表：不造更好 PQ 而是绕开 PQ，与本文精确路线构成取舍两极。

## 实验扩展设计（挂 labs/T8-hardware-labs.md，E 级草案；本库无 FPGA/ASIC 工具链，全部本机 Python 软件级模拟，止于机制观察级）

- **E-A. 调度保真度验证（补论文缺口：真实算法 × ClubHeap 语义）**
  - 假设 H1：ClubHeap 是精确 PIFO（非近似），用 SRPT 与 LSTF 两种 rank 函数在包级离散事件模拟中调度，其完成顺序与"理想 PIFO"（每步全排序的参考实现）逐包一致。
  - 方法：Python 实现 ClubHeap（簇不变量 + 提升/插入递归），对照 sortedlist 参考实现；流量用 Poisson 到达 + 重尾流大小分布，记录每个包的出队序号差。
  - 判据与证伪点：任何一次出队顺序偏离即 H1 证伪（说明不变量实现有 bug 或结构本身有未披露的顺序破坏）；若一致，则把论文缺的"端到端调度正确性"证据在软件层补上。
- **E-B. Corollary 2 内存紧致界复现（B1 vs B2）**
  - 假设 H2：M 个逻辑 PIFO 共 N 元素时，第 L 层实际非空节点数贴合 B1 界而非 B2；M=16 下 ∑S_L/∑B2 落在论文声称的 22.9%–30.5% 区间附近（量级级，软件随机 rank 无法精确复现硬件最坏配置）。
  - 方法：随机/Zipf rank 注入的软件 ClubHeap，逐层统计非空节点数与占用率，扫描 M∈{1,4,16,64} × K∈{2,4,8}。
  - 判据与证伪点：若出现超过 B1 的实例即推翻 Corollary（实现 bug）；若实际占用远低于 B1（界太松、按 B1 配置内存仍有浪费），量化"理论上界 vs 实际占用"的缝隙——论文没做的内存利用率消融。
- **E-C. 依赖消除的操作代价画像（CPR=1 的软件侧影子实验）**
  - 假设 H3：簇化后单次操作的实际元素搬移次数（promotion/insertion 级联深度）在对抗性 rank 序列（单调递减入队、单调递增、随机）下分布稳定，最坏不超过每层一次搬移——依赖消除没有把代价转嫁到级联深度。
  - 方法：在 E-A 的实现上插桩统计每次 push/pop/replace 的搬移次数直方图，对照传统二叉堆同序列的 sift-down/sift-up 深度。
  - 判据与证伪点：若某对抗序列使 ClubHeap 每操作搬移次数显著超过传统堆同情形（如递减序列触发逐层换出 max 的长链），则"K 个缓冲槽吸收扰动"的直觉被量化证伪——顺带给出 K 与扰动幅度的临界关系，为选 K 补一条论文没有的负载数据。
