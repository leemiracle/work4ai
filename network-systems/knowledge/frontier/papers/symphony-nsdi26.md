# SYMPHONY：LLM 服务的算存分离（NSDI'26）

## 元信息

- **论文**：Symphony: Enabling Compute-Memory Disaggregation in LLM Serving Systems
- **作者**：Saurabh Agarwal、Bodun Hu（UT-Austin）、Anyong Mao（UW-Madison）、Aditya Akella（UT-Austin）、Shivaram Venkataraman（UW-Madison）
- **venue**：USENIX NSDI 2026（第 23 届，2026-05，Renton WA；pp.2027–2041；shepherd：Ravi Netravali；致谢 Sarathi-Serve 一作 Nitin Kedia）
- **本地 PDF**：`data/venues/pdf/nsdi/2026/0998-symphony-enabling-compute-memory-disaggregation-in-llm-servi.pdf`（**无 arXiv 版**，pypdf 全文抽取 76K 字符通读）
- **实现**：约 2400 行 Python；scheduler↔node manager 走 gRPC，node manager 之间全互联支持按需 KV 迁移；与 vLLM 调度器集成做块管理

## 一句话与向外行解释

**一句话**：把多轮对话的"记忆"（KV cache）从 GPU 里搬出去存成分层大池子，靠"用户开始打字/agent 上游刚开跑"这类**应用层预告信号**（advisory requests）在请求真正到来之前把记忆提前搬回 GPU——数据搬运不上关键路径，服务因此可以做到无状态、请求级均衡。

**向外行解释**：连锁餐厅把常客档案从前台抽屉（GPU 显存，很小）搬到后仓（主机内存）甚至中央档案库（磁盘/对象存储）。问题是客人回来时翻档案要时间。Symphony 的办法：客人一抬手（在输入框打第一个字），服务员就提前去把他的档案调到台面上——等他真开口，档案已经在手边。打完字没发出去（假预告）也无妨，档案会被自动清走。

## 问题（为什么值得做）

1. **多轮负载本质有状态，HBM 装不下**：
   - ShareGPT 中 73.4% 会话是多轮（部分超 400 轮）；
   - LLaMA-3.1-70B @32K 上下文 KV 即 5GB（INT8），@128K 达 20GB；LLaMA-3-8B 批 54 个请求 HBM 就饱和——retain 路线直接死。
2. **recompute 与 swap 两难**：
   - recompute（vLLM/TensorRT-LLM）：ShareGPT 超 3 轮的会话 >50% prefill token 是浪费、整体 >99% token 需重算；
   - swap（InferCept/AttentionStore）：LLaMA-7B 上省 prefill 4.9×、decode 1.68×，但会话粘死在单节点——1024 用户/8 GPU 实测最忙节点达中位负载 3.1×、max-min 相差 300 个请求。
3. **主机内存也是墙**：LLaMA-3.1-405B 下 256GB 主机内存仅容 ~266K token ≈ 108 个平均 ShareGPT 会话（2.2K token/会话）——必须有慢层（SSD/远端/blob）与跨节点取数。
4. **分离的代价是搬运延迟**：用户面应用延迟预算不可协商，数据移动必须被藏掉——这是全文的 "core requirement"，也是类比 Snowflake/Aurora/Lambda 的算存分离在 LLM 场景能否成立的关键判据。

## 设计（3+1 件套）

1. **Advisory requests（核心洞察）**：交互/结构化负载自带未来请求的预告。
   - chatbot：输入框 3 行 JS 埋点，打字即发信号——ShareGPT 分析显示预告平均**领先推理请求 11.3s**；
   - agent（MetaGPT）：4×A100 profiling 10 条 prompt 约 12 分钟得到调用图，上游 agent 执行时即向下游发预告，平均领先 **5.8s**；RAG/工具调用同理可推；
   - 性质：**100% 真阳率**（有埋点则必先有预告）但可假阳（打字后放弃）；缺时序、缺排序、缺内存占用信息——不能直接当精确预取指令用。
2. **双组件架构**：
   - **global scheduler**：三接口（inference/advisory/invalidation）；advisory 到达时就完成节点选择并把 KV 位置信息附给对应 node manager，真请求到来直接路由到同一节点 → 请求级（非会话级）负载均衡；默认均分，可插自定义策略（论文演示了优先级策略）；
   - **node manager**：每节点一个，管五层存储（GPU HBM → host → 本机 disk → 远端节点 disk → blob storage），处理 advisory/推理/跨节点取数/失效四类请求，对推理引擎透明。
3. **Priority-based KV cache management**：利用 transformer 逐层结构——低层 KV 先备好推理就能开跑、高层异步补——所以内存压力下按**层**定优先级：先逐出"最久未用请求的最后一层"；多个会话的 advisory 同时到也先各放低层。
4. **Cooperative memory management + layer-wise 读写**：
   - cooperative：node manager 机会主义把空闲 HBM 填满预取缓存，推理框架缺内存时可**零传输成本直接覆写**（慢层永远保有一份完整副本 + 后台线程持续回写新缓存；最低层按用户定义过期时间淘汰）；逐出顺序 = 先高层后 LRU；
   - layer-wise R/W：装载走逐层异步读写与逐层计算重叠（作者明言承自 AttentionStore）。

**运行示例（论文 §3.4 三案例，说清机制如何联动）**：Node-1 服务 2 请求、Node-2 服务 4 请求，Session-1 的 advisory 到来，scheduler 为均衡选 Node-1，Node-1 向 Node-2 要 KV——
- ① HBM 充裕：缓存直接铺到 GPU+host+disk 三层；
- ② 压力渐增：先铺满，框架要内存时按层优先级逐出，真请求到达后 layer-wise 异步读从 host 增量回补；
- ③ HBM 全满：只铺 host+disk，推理时逐层异步取。

假阳 advisory 的自愈路径同理：预取进来的缓存在压力下最先被 priority-based + cooperative 逐出，另有 invalidation API 供应用显式撤销。

**失效与降级语义**：advisory 100% 真阳率是构造使然（客户端埋点必先于请求触发）；网络丢包导致漏发（假阴）时退化为 best-effort；完全没有信号时优雅降级为有状态基线——这组语义把"预告信号"从强依赖降级为纯优化项，是设计上最稳的一步。

## 评估（要点，只写读到的数字）

- **测试床**：2 节点 × 4×A100-80GB、256GB DRAM、4TB SSD、节点间 100Gbps 以太网；模型 LLaMA-3.1-8B（128K ctx）与 LLaMA-2-13B（32K ctx）；trace 为 ShareGPT（1000 采样，**到达时间用文献的阅读/打字速度模型合成**）+ BurstGPT。
- **TPOT**：vs vLLM 1.4×–1.9×（8B）/1.31×–1.9×（13B）；vs InferCept 至 2.5×；vs Llumnix 至 1.8×；vs Llumnix+InferCept（增强基线）至 1.6×。
- **TTFT**：vs vLLM 与 InferCept 至 2.4×（摘要的"端到端 2.4×"即此口径）；Fig.12 图注另称 13B 上 TPOT/TTFT 至 2.6×/2.56×，正文数字为 1.31×–1.9×。
- **吞吐/承载**：同 TPOT 水平（~18 vs 20.5ms）下 vLLM 64 用户 vs SYMPHONY 512 用户（正文"up to 8×"；Fig.11 图注口径为 64→256 即 4×，摘要称 4× 请求仅 +1.3% 平均延迟）；vs InferCept 高载（1024 用户）4.2×；vs Llumnix+InferCept 1.9×。BurstGPT 上至 2.5×。
- **vs LMCache/CacheGen**：高载下快至 35%（对方解压在关键路径且干扰 GPU）；集成其压缩做多 tier 分离后再 +47%。
- **负载均衡**：256 用户下 InferCept max/median >3.1×，SYMPHONY 与 vLLM 均衡（注：vLLM 基线也配了 SYMPHONY 的全局调度器，作者刻意公平）。
- **Agent（MetaGPT，8 GPU）**：总时间 vs vLLM 2.8×、vs Parrot-Serve 1.7×。
- **消融**：关掉 cooperative → 慢 **>7×**；关掉 priority-based → 峰载吞吐 -21.7%；关掉 layer-wise → 重载 -18.4%。
- **鲁棒性**：10% advisory 缺失 → TPOT 21.3→24.4ms（约 +6%）；100% 缺失 → 退化为 InferCept 水平；+60% 假阳（1024 请求/13B/8 GPU）→ 仅 -2.1%。prefill-heavy 负载（1024-token 提示/1-token 回答，模拟分类/路由类应用）下 InferCept 与 Llumnix+InferCept 仍因失衡受限（后者因单 decode 步内来不及迁移）。优先级策略（10/30/50% 高优）下高优与普通请求 TPOT 均优于 vLLM 优先级调度——分离使高优请求可无成本跨节点摊开，而非在缓存所在节点上抢占。
- **方法论注意**：ShareGPT 无到达时间，作者用文献的阅读/打字速度参数合成（并论证 SYMPHONY 对该假设不敏感：请求完成即逐出、靠 advisory 重载）；BurstGPT 提供到达统计但无会话归属，同样要拼接。advisory 平均领先 11.3s（ShareGPT 合成）/5.8s（MetaGPT 实测）。

## 批判性评估（Reviewer#2 视角）

- **头条增益建立在合成时序上**：论文自认无公开 trace 含 typing 行为，11.3s 领先量是从阅读/打字速度文献模型**合成**的；真实用户"读完即发"的占比、语音输入/API 直连客户端（无打字信号）场景未知——advisory 的普适性只论证了存在性，没论证覆盖面。
- **该比的没比**：layer-wise 异步读写直接承自 AttentionStore，却只对比了 InferCept/Llumnix/LMCache；AttentionStore、CachedAttention、Mooncake 全缺席。"compute-memory disaggregation"的实际形态是以太网上的分层 KV 存储 + 跨节点按需取数——无 RDMA、无独立内存节点，"内存独立扩展"的主张没有对应实验（2 节点也谈不上 scale）。
- **写放大未量化**：慢层永远保全量副本 + 每个请求的后台回写，意味着所有推理流量在磁盘/blob 上至少翻倍、且持续占用 100Gbps 链路——这笔带宽账全文未算。
- **小疵与安全**：基线命名混用 CacheGen[21]/LMCache（同一引用号两个名字）；spurious advisory 可被 DDoS（作者承认非本文焦点）；agent profiling 的调用图假设静态（12 分钟 profiling 只对固定 workflow 有效，动态分支/工具调用会破坏预告）。

## 与知识库关联

- **[mooncake-fast25.md]（对照核心：谁分离什么、用什么互连）**：Mooncake 分离 **prefill/decode 算力池** + RDMA KVCache 池（Kimi 生产规模，Conductor 被动看缓存分布调度）；SYMPHONY **不动算力布局**，只分离**状态**（Ethernet 分层池 + advisory 主动提前搬运）。两者共享"layer-wise 异步 IO 藏延迟"的纪律；差异在信号来源——Mooncake 靠缓存感知调度事后反应，SYMPHONY 靠应用语义层的事前预告。
- **[tract-cxl-kv.md] / [beluga-kv.md]**：硬件路线是"换更快的路"（CXL load/store 消 NIC 跳），SYMPHONY 是"路不变、更早出发"（应用 hint 预取）——藏延迟的两条正交轴，理论上可叠（CXL 池 + advisory 预取）。
- **[mell-infocom25.md] / [spin-infocom25.md]**：资源受限推理双子星——MELL 管 KV 放置省卡、SPIN 投机解码省算力、SYMPHONY 管 KV 生命周期省重算，同一"HBM 稀缺"前提的三个正交面。
- **[splitwise-distserve.md]**：SYMPHONY 明确指出 prefill/decode 分离一系（DistServe/Splitwise）假设请求无状态——算力分离与状态分离正交可叠。
- **[cachegen-sigcomm24.md]**：本文的直接基线（LMCache 即其库）+ 集成对象（+47%），压缩与预取调度互补的实证。
- **TOPICS T8（成本阶梯/延迟数量级坐标系）**：KV 在 HBM/DRAM/SSD/blob/以太网间的搬运是教科书式存储层次权衡；advisory 预取 = "I/O 与计算重叠"（T3/UNP1 纪律）上移到应用语义层重演——与 Mooncake 笔记的 UNP1 关联同源。

## snowball 待读清单

1. **InferCept**（Abhyankar et al., ICML'24）——swap 基线直系前驱，其截断式拦截与多轮支持细节值得一读。
2. **AttentionStore / CachedAttention**（Gao et al., ATC'24 系）——layer-wise 异步读写与分层多轮缓存的真正源头，本文最该比而未比的对象。
3. **Llumnix**（Sun et al.）——迁移式动态调度的完整设计（本文只取其调度器做基线）。
4. **ServerlessLLM**（Fu et al.）——serverless 局部性路线：检查点加载与本文 blob tier 的关系。
5. **Parrot**（Lin et al., OSDI'24）——LLM 应用的 semantic variable/请求图抽象，agent 服务调度对比的另一半。

## 实验扩展设计（挂 labs，E 级草案）

**E-SY1 advisory 提前量的预取可行性仿真**（labs/py 风格，纯 stdlib）
- 假设 H1：合成 ShareGPT 会话长度分布 + T8 延迟数量级坐标系的各层带宽（HBM/DRAM/SSD/100Gbps 以太网）下，11.3s 量级的领先时间足以覆盖典型 KV（数百 MB–数 GB）的全量跨层搬运；
- 方法：蒙特卡洛扫描领先时间分布（0–15s）× 假阳率（0–60%），计算"预取完成率"与"关键路径暴露时间"，并测假阳预取的内存占用-驱逐代价；
- 判据：中位领先时间 > 中位搬运时间且 P75 也覆盖；证伪点：若领先时间分布与搬运时间分布中位交叉（完成率 <50%），则论文收益依赖尾部幸运，预取主张大幅缩水。

**E-SY2 层优先部分预取的 TTFT 收益仿真**
- 假设 H2：只预取前 k 层 KV + layer-wise 异步补齐，TTFT 对 k 在一个宽区间内不敏感（低层就位即可起跑）；
- 方法：模拟 L 层 transformer 的逐层执行时间与每层 KV 装载时间（按层带宽），对比全量阻塞读 vs k 层预取 + 异步续读的 TTFT，扫描 k/L 与快慢层带宽比；
- 判据：存在 k* << L 使 TTFT ≤ 全预取的 1.1×；证伪点：若 TTFT 随 k 近似线性下降（无平坦区），层优先的省内存主张不成立。

**E-SY3 会话粘性 vs 请求级均衡的负载形态实验**（WSL2 + ip netns + netem）
- 假设 H3：hash(session) 粘性路由在到达波动下产生远超请求级 least-loaded 路由的 per-node 队长失衡（复现 3.1× max/median 形态），且"迁移后才能均衡"的滞后使在线迁移（Llumnix 式）在高突发下来不及；
- 方法：netns 起 8 个"节点"，重放合成会话到达（Synthetic burst），粘性 vs 均衡两种路由对比队长分布；给迁移加 netem 延迟惩罚后观察恢复时延；
- 判据：粘性路由 max/median 显著 >1.5× 而均衡路由 ≈1×，加迁移惩罚后恢复时间 > 突发持续时间；证伪点：若两者队长分布无显著差异，则"粘性是主要失衡源"的动机叙事（论文 Fig.1）在合成负载下不成立。〔行为观察级结论，纪律同 labs README〕
