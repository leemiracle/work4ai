# Beluga: A CXL-Based Memory Architecture for Scalable and Efficient LLM KVCache Management

- **作者**：Xinjun Yang, Qingda Hu, Junru Li, Feifei Li, Yicong Zhu, Yuqi Zhou, Qiuru Lin, Jian Dai, Yang Kong, Jiayu Zhang, Guoqiang Xu, Qiang Liu
- **出处**：[arXiv:2511.20172](https://arxiv.org/abs/2511.20172)（2025-11；作者团队含 Feifei Li——CXL 系统研究背景；工业界深度参与，硬件基于 XConn 首款商用 CXL 2.0 交换机）
- **来源说明**：本笔记基于 arXiv 全文（96,785 字符）核心 60K（动机/架构/表征与优化/KVCache 系统/端到端评估）撰写；2026-10 补深轮：arXiv HTML 重取（约 10.3 万字符），§7.2 敏感性分析、§7.3 收益分解、§8 未来工作三节全读并入，Exp#6–#11 数字均对原文核过。

## 一句话与向外行解释

**一句话**：用业界首款商用 CXL 2.0 交换机（XConn XC50256）构建多主机共享内存池，让 GPU 用 load/store 内存语义直接访问 TB 级 KVCache 池——替代 RDMA 网络路径，cache-hit 场景 TTFT −89.6%、QPS 7.35×。

**向外行解释**：大模型推理时，"对话记忆"（KVCache）大到本地显卡装不下，现方案是把它们放到远端服务器的内存里，用网络（RDMA）搬运——但网络是为传消息设计的，不是为当内存用的，搬一次要绕好几道弯、还要专门的协调。Beluga 换了一种思路：用一根"内存扩展总线"（CXL 交换机）把多台服务器和一大箱内存连成一个整体，每张显卡就像访问自己的内存一样直接读写它——不需要打包、不需要打招呼，拿起就用。

## 问题定义（与 TraCT/Mooncake 的差异）

论文对 RDMA 内存池（Dynamo/Mooncake/LMCache 一系）的批判建立在两条路径拆解上：

**数据面**：CPU 驱动模型（vLLM/MoonCake/LMCache 均如此）必须经"弹跳缓冲"——GPU→主机 DRAM→远端内存（读反向）；GPU 驱动（GPUDirect RDMA）虽绕开 CPU 但仅限 A100/H100 级网卡+数据中心卡。关键实测（H20）：16KB 传输总耗时 10.55μs，其中数据搬运仅 2.68μs——**~75% 的延迟是同步开销**（kernel 启动/等待完成），同步代价近 3× 数据传输本身。

**控制面**：RDMA 的轮询模型浪费资源（CPU 整核轮询或 GPU 专用 SM 轮询与推理争抢）；QP 排序语义与软件一致性检查复杂；更糟的是 KVCache 布局碎片化——Qwen-32B（GQA，64 层）单个 block 需 **128 个非连续 20KB 传输**，而 ConnectX-7 的 sglist 限 30 项，必须拆成多个请求；若利用 KV 稀疏性则退化为 1024 个 160B 小块的非连续到非连续读，触发 IOPS 瓶颈。

**结构性后果**：远慢于本地 → 系统被迫做 cache-aware 调度（按 KV 局部性路由请求）→ 调度复杂、负载不均、倾斜难恢复（对 Mooncake Conductor 与 Dynamo 路由器的直接批判）。

**与 TraCT 的差异**（见 papers/tract-cxl-kv.md）：TraCT 是 SK hynix 的**单机架两节点研究原型**（Niagara 2.0 CXL 设备 10.1GB/s），核心贡献在非一致内存上的同步协议（两级锁、clflush 可见性边界）；Beluga 则是**交换机级多主机池**（16 服务器/8TB/1TB/s 聚合），核心贡献在系统级表征与"扁平内存层级消灭 cache-aware 调度"的架构论证——两者共享"RDMA 不是内存总线"的诊断，但 Beluga 更激进：连元数据 RPC 也搬进 CXL 共享内存。

## 系统设计

### 硬件架构（§4）

每服务器双路 Xeon 8575C，每 socket 经 1 条 PCIe 5.0 x16 CXL 适配器接交换机（替代 4 块 RDMA NIC）；XConn XC50256 双芯片：每芯 256 lane / 2TB/s 转发，最小 64B 访问延迟 ~750ns；整机柜支持 16 服务器接 8TB 池、总带宽 1TB/s。**成本表**：CXL 适配器 $210 vs CX-7 双口 $1,745；交换机 $5,800 vs RoCE 交换机 $16,000；每 64GB/s 成本 $218.75 vs $800——单机架 TCO 优势明确。

**软件栈与统一地址空间（§4.2，补深）**：BIOS 启动即为 CXL 设备预留连续物理地址空间，池以 Direct Access（DAX）模式暴露为块设备，用户态进程用 mmap() 把整段内存直映射进自身虚拟地址空间——不同主机分配不同 offset 即得逻辑资源分区，多主机映射同一区域即得数据共享，全集群共享一个统一、对称的地址视图，资源切分与共享不需要任何协议层中介。访问接口四路：CPU load/store 直访、Intel DSA 硬件 DMA、GPU cudaMemcpy P2P、自定义 CUDA kernel 的细粒度非连续访问；数据传输 kernel 直接融入 GPU 原生 CUDA stream——控制面与计算同流排队，从根上消灭 RDMA 两派都要付的跨组件同步（CPU 驱动的外部 CPU 协调、GPU 驱动的专用 SM 轮询）。相关工作定位上论文点名华为 CloudMatrix：其 Unified Bus 同样是 CXL 类对称 fabric，但厂商专有设计限制普及——Beluga 站开放商用 CXL 2.0 标准生态，差异化正在于此。

### 表征与九条优化准则（§5，论文最有复用价值的部分）

CXL 2.0 无多主机硬件缓存一致，Beluga 用软件方法并实测选优（16KB 操作延迟表）：

- **写方保证可见**：CPU 用非临时存储 ntstore 最优（2.41μs）——绕过缓存直写；写后 CLFLUSH 族次之（8.50μs）；静态 Uncacheable 配置对 CPU store 是灾难（281.56μs，流水线停摆）但**对 DSA DMA 无此惩罚**（1.69μs 最优）；GPU D2H 禁 DDIO 直写（9.14μs）优于 CPU 事后刷（11.06μs）。
- **读方保证新鲜**：CPU load 前必须 CLFLUSH（5.98μs）；Uncacheable 的 CPU load 同样灾难（166.49μs）；DSA/GPU 从 Uncacheable 读均佳。
- **延迟优化**：CPU 小 I/O（<4KB）直接 load/store、更大用 DSA（16KB 处交叉）；GPU 传输合并为单 kernel 隐藏启动延迟（O5）；**<24KB 的 H2D 必须用自定义 CUDA memcpy kernel**——cudaMemcpy 对 Uncacheable 小传输会退化到 ~1.23ms（CUDA 运行时对小传输走 CPU 指令路径的坑）。
- **带宽优化**：瓶颈定位到 **CPU Root Complex 的 P2P 能力**（非 CXL 设备或链路本身）：GPU→CXL 只有 26GB/s（GPU 自身 PCIe 55.4GB/s），RC 侧 NIC↔GPU P2P 实验复现同值；多对并发线性扩展→是 per-lane 资源限制。对策：未来 GPU 直连 CXL 交换机（O7）、增加适配器（O8）、跨设备 2MB 粒度交错（O9，单设备 22.5GB/s 上限；Granite Rapids 将有硬件交错）。
- **负载行为**：zipf 倾斜下 CXL 中位延迟仅为 RDMA 的 10.2%–56.2%，16KB 写与本地 DRAM 相当；无交错时首设备成队列瓶颈；后台压力只影响同向 P99。

### Beluga-KVCache 三组件（§6）

1. **数据传输**：自定义 CUDA kernel 做任意 gather-write / scatter-read（GPU 多非连续区 ↔ CXL 连续块），无 sglist 30 项限制、天然适配 KV 稀疏性的非连续到非连续读——"从根上解决 KVCache 迁移瓶颈"。
2. **CXL-RPC**：元数据服务的 RPC 也走共享内存——生产者/消费者固定槽 + REQ_READY/RESP_READY 状态旗标轮询，ntstore 写 + 读前 CLFLUSH + mfence 批处理 + 缓存行对齐；全程用户态无内核切换，快于 RDMA/TCP RPC。
3. **cache-oblivious 调度**：因远端访问≈本地（cache-hit TTFT 与本地内存相当），调度器不再管理 KV 局部性，只做计算资源负载均衡——节点可随意增删、倾斜负载下吞吐稳定。这是对 Mooncake"Conductor 缓存感知调度"复杂度的正面回答。

## 评估（§7.1，两服务器 16×H20、16 个 vLLM 实例、Qwen-32B 未量化、LV-Eval 长上下文）

- **基线**：vLLM v0.8.5 裸机 / +MoonCake v3.2（LMCache v0.3.1）/ +Dynamo v0.4.1；池容量公平限制为 2TB。
- **Cache-populate（首轮，~30% 命中）**：Beluga 较 MoonCake TTFT −12.4%、QPS +21.5%——增量收益。
- **Cache-hit（次轮，全命中）**：**Avg TTFT 1.36s（−89.6%）、P99 5.02s、TPOT 0.15s、QPS 11.32（7.35×）**——碾压级；MoonCake 同场景 13.00s/1.54 QPS。
- 微观补充：写较 RDMA 低至 7.0×、读低至 6.3× 延迟；GPU HBM 内 KV 命中率峰值 14.6%（28.3GB 可用）。

### 敏感性分析（§7.2，补深轮，Exp#6–8）

- **请求率扫描（Exp#6）**：0.3–9.0 QPS 全段扫描，全命中场景（cache-bound，KV 读取即系统瓶颈）下 Beluga 对 MoonCake 的 TTFT/TPOT 优势全程保持——收益不是个别工作点的抽样。
- **上下文长度扫描（Exp#7）**：输入 2K/4K/8K 递增，Beluga 优势随之放大——KV 读写占端到端时延的份额随上下文变长而上升，长上下文负载是 CXL 路线的天然主场。
- **prefill-decode 分离部署（Exp#8）**：KV 先落池、再由 decode 节点装载的分离架构下，优化后的 load/store 路径取得 **3.41×–9.47× QPS** 优势（vs MoonCake）——分离式（本库主线叙事）场景收益比耦合部署更猛。
- **块粒度错位实验（Exp#8，对 Mooncake/LMCache 阵营最狠的一刀）**：vLLM 原生 16-token 块对 RDMA 传输过细，LMCache 被迫默认 256-token 超级块做索引与传输；实测 cache-hit 下 MoonCake@256 块 TTFT 13.0s，强行改用 16-token 块则恶化到 **76.8s——劣于首轮重算**；Beluga 以 vLLM 原生块径直运行、零操作批量化。RDMA 阵营在 GPU 显存管理粒度（16-token）与网络传输粒度（256-token）之间被迫维持的第二层"超级块"映射及其索引复杂度，在 CXL 路线里整个消失——这是"网络语义回归内存语义"论断在数据结构层的直接证据。
- **软件交错兑现（Exp#8）**：2 适配器/32 内存设备交错后 QPS 11.32 vs 无交错 8.49（**+33.2%**）——§5 的 O9 优化从微基准落到端到端。

### 收益分解（§7.3，补深轮，Exp#9–11）

- **稠密 scatter-gather（Exp#9）**：三种 KV 布局（Qwen3-32B GQA 128 非连续子块 / Llama-3.1-8B 64 子块 / Qwen3-32B-FP8）×16-token 块下，较 MoonCake 两步数据路径（GPU→Host→池）写延迟 **−36.2%**、读 **−38.7%**——bounce buffer 消灭的直接收益。
- **稀疏 KV 读（Exp#10，差距最悬殊处）**：attention 分数取 top-256 token（7942-token 序列），Qwen-32B 74%+ 高重要度 token 非连续；读 16 个稀疏 token：RDMA 需为非连续数据发海量高开销小请求，Qwen-32B 达 5260μs，Beluga 单 CUDA kernel 经 CXL 直映射仅 **211μs（−95.9%）**（Llama-3-8B：97μs vs 2670μs）。H2O/SnapKV 式算法稀疏化与 RDMA 内存池组合是"最坏剧本"、与 CXL 组合是"最佳剧本"——算法创新与传输介质的兼容性矩阵第一次被量化。
- **CXL-RPC（Exp#11）**：64B ping-pong，QD=1 往返 **2.11μs**（含 4 次内存操作与排队）vs RDMA-RC 8.39μs / RDMA-UD 8.83μs（约 4×）；QD=128 单线程吞吐 **12.13 Mops** vs 4.5 / 6.65 Mops（2.7×/1.8×）——CPU 缓存层级吸收突发写、摊薄协议开销。论文对此诚实标注：CXL-RPC 可靠性弱于 RDMA 传输层、依赖上层机制兜底，定位是机架内性能/成本优先，**自认非完整 RDMA 替代**。

## 批判性评估（Reviewer#2 视角）

1. **7.35× 的语境**：cache-hit 全命中场景是 CXL 的最佳剧本（预填充完全被缓存吸收）；populate 场景只有 12–21% 增量——生产混合负载的真实收益介于两端且依赖命中率。补深轮读毕 §7.2：30%–100% 之间的中间命中率仍无逐点扫描（缺口收窄），但 Exp#6/#7 给出两个单调性——越 cache-bound、上下文越长收益越大，长上下文占比高的生产负载会向上限端靠拢。
2. **带宽天花板**：GPU 经 RC 只有 26GB/s/适配器——对 decode 阶段高并发聚合带宽是否够，"直连 CXL 交换机"（O7）是 future work 而非本论文交付；RDMA 拓扑的聚合带宽（4×400G）在纯带宽维度其实更高。
3. **池规模与生态**：单机架 16 服务器/8TB 是"rack-scale"——跨机架仍要回到网络（与 TraCT 笔记"机架内 CXL/机架间 RDMA 分层共存"的判断一致）；XConn 单一供应商的量产与生态成熟度是部署风险。
4. **一致性协议单薄**：只处理"单写多读"的 KVCache 共享场景；通用多写者仍无解（CXL 3.x 承诺但未落地）。对比 TraCT 的两级锁协议，Beluga 的一致性设计刻意收窄了问题域。
5. **基线版本时效**：MoonCake v3.2/LMCache v0.3.1 迭代极快，论文自己注明其开销"社区正在持续修复"；7.35× 中有多少来自基线实现瑕疵需打折扣读。

## 与知识库关联：KV 传输三路线对比

| 维度 | RDMA 网络路径（Mooncake，见 papers/mooncake-fast25.md） | CXL 共享内存·设备对（TraCT，见 papers/tract-cxl-kv.md） | CXL 共享内存·交换机池（Beluga，本文） |
|---|---|---|---|
| 互连 | 400G RoCE，Transfer Engine | 单机架两节点直连 CXL Type-3（10.1GB/s） | XConn CXL 2.0 交换机，16 主机/8TB/1TB/s |
| 语义 | 网络协议：QP/sglist(30 项)/轮询完成 | load/store + 两级锁协议 | load/store + ntstore/CLFLUSH 准则 + CXL-RPC |
| 数据路径 | GPU↔bounce buffer↔远端 | GPU↔CXL DMA 直达 | GPU↔(RC)↔CXL 池，RC 是瓶颈（26GB/s） |
| 调度 | Conductor 缓存感知调度（复杂度高） | — | cache-oblivious（扁平层级红利） |
| 代表数字 | 长上下文吞吐 +525%（耦合 vLLM 基线） | TTFT −9.8×（2 节点/8B 模型） | TTFT −89.6%、QPS 7.35×（16×H20/32B/全命中） |
| 成熟度 | 生产（Kimi） | 研究原型 | 商用交换机+研究系统 |

三条路线共同确认的知识库判断：**"KV 是一等公民"的架构时代，传输语义正在从网络栈回归内存语义**（UNP1 零拷贝谱系的最新一环：sendfile→GPUDirect→CTran→CXL load/store）；而 Mooncake 笔记预言的"机架内 CXL / 机架间 RDMA 分层共存"正在成为三条路线的汇合点。Beluga 的 ntstore/CLFLUSH/DDIO 准则表（O1–O9）是可直接复用的系统调优手册，也是对 UNP2/APUE 缓冲与内存映射纪律在非一致共享内存上的延伸。

## 与知识库关联Ⅱ：内存池新家族与"搬运四正交轴"（2026-10 补深）

**与 d-HNSW 的同题异介质对照**：Beluga §8 未来工作白纸黑字点名向量库/图库——"HNSW 类全内存算法可借 CXL 池突破内存容量墙"。这与 [d-HNSW](d-hnsw-sigmetrics26.md)（SIGMETRICS'26，RDMA 单边读的分离向量检索引擎）构成同一问题的两种介质解：d-HNSW 为绕开图索引 pointer-chasing 的网络天敌，把 HNSW 切成可一次 RDMA_READ 拉走的紧凑分区，用预留间隙序列化布局 + doorbell 批量 + 三段流水线把网络搬运藏进计算——**整套机制都是"非连续小读在 RDMA 上是灾难"这一前提的对策**。而本篇 Exp#10（稀疏读 −95.9%）恰恰证明：换到 CXL 后该前提失效，d-HNSW 式紧凑布局与批量机制的必要性大幅下降。但反方向的坑同样存在：Beluga 自己测出 GPU 经 Root Complex 仅 26GB/s，向量检索每查询数百次的重随机读吃不吃得饱这个带宽，需要单独表征。介质换轨会重写分离式数据系统的整个设计空间——这是两篇对照阅读的最大收获。

**与 Symphony 的两极搬运哲学**：[Symphony](symphony-nsdi26.md)（NSDI'26）代表"搬得慢就藏"的一极——用应用层 advisory 预告信号（用户开始打字/agent 上游开跑）把 KV 搬运提前到请求真正到来之前，数据移动不上关键路径；Beluga 代表"搬得够快就不用藏"的另一极——远端≈本地后 cache-oblivious 调度直接把局部性问题作废。两极并非互斥而是可叠：CXL 让 Symphony 的内存层级数减少（远端≈本地后分层调度退化为负载均衡），也让预告式预取的单次成本更低（load/store 语义无协议开销）；反过来 Symphony 的 advisory 信号在 CXL 上的实现可以简单到"提前 mmap 预热一个区域"。

**搬运四正交轴（分离式推理解空间的坐标系）**：至此"KV 怎么搬"的解空间四条正交轴齐备——**语义轴**（传什么：CacheGen 压缩分档码流，见 [cachegen-sigcomm24.md](cachegen-sigcomm24.md)）、**介质轴**（走什么：TraCT/Beluga 的 RDMA→CXL 换轨）、**时机轴**（何时搬：Symphony 预告式预取 vs 请求时同步搬）、**路径轴**（怎么走：ARK 的 ECMP 象流整流，见 [ark-sigcomm26.md](ark-sigcomm26.md)）。任何新系统都可描述为四轴上取点的组合——例如 Mooncake 是"语义原样 + RDMA + 请求时 + 默认路由"的基线点，Beluga 把介质轴推到 CXL 后其余三轴的默认值随之松动（调度退化为负载均衡即时机轴的简化）。这一坐标系是本轮补深对知识库结构的一等贡献。

## snowball 待读清单

Mooncake Transfer Engine（对比基线实现细节）、NVIDIA Dynamo/NIXL（RDMA 阵营的最新形态）、LMCache、MemServe（弹性内存池）、Exploring CXL-based KV Cache Storage（Tang et al. 2024，Beluga 引用的直接前驱）、XConn 交换机论文（Yang et al. 2025b）、Demystifying CXL Memory（ISCA'23，CXL 硬件表征经典）。
