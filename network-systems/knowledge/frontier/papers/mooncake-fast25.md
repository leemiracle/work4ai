# Mooncake: A KVCache-centric Disaggregated Architecture for LLM Serving — 精读笔记

- **作者**：Ruoyu Qin*（清华，月之暗面实习）、Zheming Li*（月之暗面，共同一作）、Weiran He、Mingxing Zhang（通信作者，清华）、Yongwei Wu、Weimin Zheng、Xinran Xu（*共同贡献）
- **会议**：USENIX FAST 2025（**最佳论文奖**）｜**链接**：[arXiv:2407.00079](https://arxiv.org/abs/2407.00079)，开源 trace 与代码：[kvcache-ai/Mooncake](https://github.com/kvcache-ai/Mooncake)

## 一句话与核心贡献（向外行解释）

把"读题"（prefill）和"写答案"（decode）两类性质完全不同的计算拆到两群机器上，再在中间修一个贯穿全集群的"记忆仓库"（KVCache 池）——任何人读过的题目前缀都存起来供下一个人复用，题还没读完答案就已开写。核心贡献四条：① KVCache 中心化的分离架构（Kimi 生产平台）；② chunked pipeline parallelism（CPP）多机长上下文 prefill；③ 缓存感知的全局调度 Conductor + 热spot迁移启发式；④ 面向过载场景的 early rejection（含负载波动问题的发现与预测式解决）。

## 问题定义

- **MaaS 的优化问题**：最大化"有效吞吐"（goodput——**只有完整完成的请求才算数**，中途被拒的请求其已耗 token 全浪费）为收益，约束是 TTFT（首 token 时延，prefill 侧）与 TBT（token 间时延，decode 侧）的 SLO（实验设 TTFT_P90=10×、TBT_P90=5× 相对无干扰基线；真实部署用固定值）。
- **两阶段计算特征差异**（论文 Fig.2 的定量刻画）：prefill 全 token 并行、计算受限，耗时随输入长度**超线性**增长（attention 二次、MLP 线性）；decode 每次仅一个 token、**内存带宽受限**，耗时随 batch **次线性**增长（连续批处理优化 MFU）。长上下文场景输入可达输出 10–100 倍（Kimi 平均输入 7590 token、输出 182，比值 ~720）。
- **overload 的独特性**：现有工作假设资源充足、所有请求都会被处理；GPU 供给受限的现实中 Kimi 持续过载，"拒绝谁/何时拒绝"成为一等公民问题——**拒绝越早，浪费越少**。

## 架构解剖

**分离资源池**：prefill 实例池、decode 实例池，加上把全集群闲置的 **CPU/DRAM/SSD/RDMA** 聚成分级 KVCache 池（近 GPU 的免费 prefix 缓存）。

**Conductor（全局调度器）**：按当前 KVCache 分布与负载派发请求；预判 KVCache 未来使用并做复制/换出（热块复制防取打拥塞、冷块换出省驻留成本）；对无法满足 SLO 的请求直接回 **HTTP 429**。

**请求四步流程**：① KVCache 复用（按块哈希从远端 CPU 内存加载前缀缓存，块=512 token，哈希=本块哈希⊕前缀哈希，天然去重）→ ② 增量 prefill（新 KVCache 回写 CPU 内存；未缓存 token 超过 `prefill_chunk`（>1000）则分块流水执行）→ ③ KVCache 传输（**Messenger** 常驻进程，GPUDirect RDMA 跨机传输，逐层流式异步）→ ④ decode（KVCache 全部落到目标节点 DRAM 后加入连续批处理；本地调度器**二次校验** TBT，不满足则拒绝——此时 prefill 成本已浪费，正是 early rejection 要解决的）。

**分等级缓存**：CPU 内存分页存储，LRU/LFU/按请求特征选择（trace 上 LRU 最优，命中率随容量 1k→50k 块从 30%→50% 后饱和；**>50% 块从未被访问而少数块被访问数万次**——热块复制必要性的实证）；对外还提供 context caching API。

## 关键机制

1. **CPP vs 序列并行（SP）**：长上下文 prefill 想用多机，但跨节点 TP 每层要两次 RDMA all-reduce；SP（Ring/Striped Attention）每层至少一次跨节点通信，仍拉低 MFU 且与 KVCache 传输抢网络，还需弹性调整组规模（LoongServe 式弹性 SP 复杂化 Conductor）。**CPP** 利用 decoder-only 的自回归性把输入切成 ≤prefill_chunk 的块，不同节点流水处理同一请求的不同块：跨节点通信只在流水段边界、可与计算重叠；短长上下文通吃、无需动态重分区。思想承自训练侧 TeraPipe，**首次用于推理**。
2. **Layer-wise prefill**：每层 attention 前 wait 本层 KV 异步加载、触发下层预取；算完即异步存。占用成本 S*T 中的 T 被传输重叠压掉，效果是 **prefill 调度可以完全无视 VRAM 容量**（只要装得下单请求），只看缓存分布与 DRAM。空闲 VRAM 的展望：把 batch API 类无 TBT 约束请求的 decode 也 inline 进 prefill 提 MFU。
3. **缓存感知调度（Algorithm 1）**：对每个请求算块哈希，与每个 prefill 实例的缓存键逐块比对得 prefix_len；估算 `TTFT = T_queue（排队中请求 prefill 时间累加）+ T_prefill（离线预测模型，Transformer 计算规律使误差可控）+ T_transfer（最难预测——取决于网络拥塞）`，选 TTFT 最小实例。**双阈值逻辑**：当本地 prefix_len 与最佳远程匹配之比低于 `kvcache_balancing_threshold` 走纯 cache-aware 分支；否则进入"取远程缓存到本地"的 balancing 分支——请求被派到非最优实例时，该实例主动把 KVCache 从持有者拉回本地，**顺带完成热块的自动复制扩散**（无需精确预测未来使用，作者明言精确预测在用户暴涨场景不可行，阈值目前手工调、未来自适应）。
4. **Early rejection 及其副作用**：负载定义不用请求数（耦合系统的粗proxy），而直接用**SLO 满足度**（预测最大 TTFT/TBT 对比约束）。把 decode 负载评估提前到 prefill 开始前 = Early Rejection，省掉"prefill 完成才被 decode 拒"的浪费。**但引发反相负载振荡**（20 机集群 20 分钟实测 + 理论模型）：prefill 打满→decode 打满→拒收→prefill 空→decode 空→再打满……根源是 decode 负载预测与其执行之间的**时间滞后**。解法 = 基于预测的 early rejection：请求级（预测每个请求输出长度——难且贵）vs **系统级**（假设每请求 decode 均匀耗时 t_d，推算 t 时刻 decode 实例的进出与 TBT 比值）——采用系统级，请求级留给未来。

## 评估要点

- **525% 的条件**：模拟数据（16k–128k prompt、50% 缓存率、Poisson 到达）下 Mooncake-[3P+1D] vs vLLM-[4M]——长上下文使 vLLM 被迫逐请求处理（批内 prefill 扰动 decode），分离架构从不破 TBT SLO，增益 50%–525%；公共数据集上仅 +20%（ArXiv 摘要，缓存率≈0）/ +40%（L-Eval，缓存率>80%）——**收益与上下文长度和缓存率强相关**，短上下文优势有限（2P+2D 反而因负载失衡 TTFT 变差）。
- **真实负载 +75%**：Mooncake-[10P+10D] vs vLLM-[20M] 回放 23,608 条真实 trace，同 TTFT（30s）/TBT（0.1s/token）约束下多承载 75% 请求。
- **可复现性设计**：全部实验用 **dummy LLaMA2-70B**（保架构不含真实权重）+ 脱敏 trace（仅时间戳/输入输出长度/重映射块哈希），首个可用于真实复用分析的开源数据集。
- **测试床**：8×A800-80GB 节点、NVLink 机内 + 800Gbps RDMA 机间。

## 批判性评估（Reviewer#2 视角）

- **数字的语境**：525% 是"vLLM 在长上下文下被迫串行"的对照产物；对强基线（DistServe/Splitwise 等同期分离系统）无端到端对比，只有架构讨论。+75% 真实负载对照的仍是耦合 vLLM。
- **通用性问题**：设计深度绑定 Kimi 负载画像（输入:输出≈720 的长上下文、~50% 理论缓存上限），论文自己承认复用率"高度依赖场景"（chat-to-paper 可达 90%）。
- **未解决**：请求级输出长度预测（系统级 t_d 均匀假设在输出长度方差大的场景误差如何？）；prefill/decode 实例比例静态预设（2P+2D 的失衡暴露了这点）；P:D 动态转换、优先级调度、部分命中/过期场景的专门驱逐策略均留未来；Conductor 单点故障与扩展性未讨论。
- **前瞻（§10 值得精读）**：异构分离——decode 的 attention 算子算术强度只随 head 数比增长、不随 batch 增长，可把 attention 与线性算子再分离；GDDR/LPDDR 的带宽性价比、存算一体/3D 堆叠做内存导向设备；与 MLA（DeepSeek-v2 直接提升算子强度）、KVCache 压缩（量化/重要 token/层间共享/无 KVCache 混合架构）正交互补。

## 与知识库的关联

- **UNP1（07）**：layer-wise prefill 的异步 load/store overlap = "I/O 与计算重叠"在 2024 年的化身；Messenger 的 RDMA 零拷贝即 UNP1 非阻塞 I/O 纪律在集群尺度的延伸；早期拒绝返回 429 = 显式背压取代 TCP 隐式拥塞信号——**应用层重造了传输层语义**（goodput≈有效吞吐、SLO≈QoS 约束下的准入控制）。
- **Peterson 系统方法（03）**：全文是"性能量化驱动设计"的典范——S*T 占用成本分析、MFU 权衡、Fig.2 的两阶段特征测量先行；分级存储池 = 存储层次的教科书应用；热块复制 = CDN/缓存层次思想在 KVCache 上的重演。
- **TraCT（对比）**：Mooncake 用 RDMA+CPU/DRAM/SSD 分级池（网络为中心），TraCT 用 CXL 共享内存消灭 NIC 跳（机架为中心）——同一"KV 传输是分离推理瓶颈"判断的两条技术路线，CXL 代表更激进的"内存即网络"边界重画。
- **学习提示**：本文是"工业系统论文"的范文——真实过载场景定义问题（而非假设资源无限）、开源脱敏 trace 保可复现、诚实的局限披露（阈值手工调、预测留未来）。

## 推荐后续动作

① 雪球：backward 读 Splitwise/DistServe/TetriInfer（分离架构三重奏）、vLLM PagedAttention、Orca 连续批处理、TeraPipe（CPP 思想源头）；forward 查被引（AttentionStore 并发工作）。② 与 BST/Meta-100K 笔记并读，补齐"训练网络 vs 推理网络"对照。③ 实验候选：用开源 trace 复现 LRU/LFU 命中率曲线（仅需缓存模拟，无 GPU）。
