# TraCT: Disaggregated LLM Serving with CXL Shared Memory KV Cache at Rack-Scale

- **作者**：Dongha Yoon（一作，SK hynix 实习期间工作；Virginia Tech）, Younghoon Min, Hoshik Kim, Sam H. Noh, Jongryool Kim
- **出处**：[arXiv:2512.18194](https://arxiv.org/abs/2512.18194)（SK hynix America + Virginia Tech）
- **来源说明**：本笔记基于 arXiv 全文（59,297 字符，含被工具截断的 §3.3–4.2 设计章节二次提取）撰写，无二手材料。

## 一句话与向外行解释

**一句话**：把分离式 LLM 推理中 prefill→decode 的 KV Cache 传输从"走网卡"改成"走机架共享内存"（CXL Type-3 设备），GPU 直接 DMA 读写共享内存池，同时该内存池本身就是机架级 prefix 缓存——传输与缓存合一，网络跳彻底消失。

**向外行解释**：餐厅（decode）需要的食材（KV 数据）由厨房（prefill）备好后，现在的做法是打包快递寄过去（RDMA 网络），命中缓存也要寄。TraCT 的做法是厨房和餐厅共用一个冰箱（CXL 共享内存）：厨房做完直接放冰箱，餐厅直接从冰箱拿——快递员（网卡）、中转仓（主机 DRAM 缓冲）全都不需要了。

## 问题定义

- **分离式 serving 的传输瓶颈**：prefill（计算密集、可批量）与 decode（时延敏感、内存受限）解耦后（DistServe/Splitwise/Preble/NVIDIA Dynamo），每个请求仍须把 KV 张量从 prefill 传到 decode worker——大模型长上下文下**每请求数百 MB**，KV 传输成为时延与吞吐的一阶因素。
- **RDMA 路径的固有开销**：即使 prefix 命中，KV 块仍要穿过两端 NIC 队列、主机 DRAM 缓冲和分层传输协议——NIC 串行化开销 + 额外内存拷贝 + 网络拥塞敏感性。LMCache（多后端 KV 层）与 Mooncake（CPU/SSD 全局 KV 池）改善了复用，但**跨节点 KV 流量仍全部走网络**。
- **背景量级**：Llama3-405B（126 层×8 头×128 维）每 token KV 需 504KB——KV 管理是"计算吞吐×内存容量×通信效率"三方耦合的第一性问题。

## CXL 机遇与挑战

**机遇**：CXL Type-3 设备提供大容量字节寻址内存池，多主机可并发以 load/store + DMA 语义直接映射访问，完全不经过网络栈。

**三大硬件现实（当前设备，且非一代产品的临时缺陷）**：

1. **无跨节点原子操作、无全容量一致性**——传统锁/原子原语不可用；Tigon（OSDI'25）等实证：snoop 一致性即便存在也只限设备小区域，TB 级 CXL 上做全局 snoop filter 因功耗与流量不可行。
2. **私有缓存陈旧可见性**——即使软件互斥成立，不同节点的 CPU 缓存仍可能观察到旧值，需要显式 flush/失效。
3. **只有裸字节内存**——多节点虚拟基址不同（指针不可跨节点解引用），对象/元数据共享要自己建。

**现有方案的不足**：CXL-SHM 依赖设备侧 CAS（特定硬件）；cMPI 用 N×N 生产者-消费者队列（O(N²) 内存 + 扫描开销）；Beluga 用集中元数据服务器——但"在共享内存上放一个元数据服务器"自相矛盾：每次 prefix 查找都要跨节点找服务器，把 CXL 要消除的通信又请回来了。

## TraCT 设计

### 三目标

① 无网络 KV 传输（GPU↔CXL 直通 DMA，走 PCIe/CXL fabric 而非 NIC）；② 机架级 KV 复用（KV 块与 prefix 元数据直接驻留共享内存，零拷贝复用）；③ **去中心化 KV 管理**（无元数据服务器/协调者，所有 worker 直接 load/store 操作共享元数据）。

### 两级锁：无原子指令下的节点间互斥（§3.3）

- **本地层**（节点内互斥）：每节点维护 DRAM 中的常规锁数组（pthread_mutex）——先取本地锁，保证**每节点同一时刻至多一个进程去竞争全局锁**。参与者上界=节点数（机架内几十），锁管理器无需扫描无界动态的进程集合。
- **全局层**（节点间仲裁）：进程取本地锁后，把 CXL 共享内存中自己的 `global_lock` 槽位（每节点一槽）置 WAITING 并自旋轮询；后台一个轻量 **lock_manager** 线程（常驻某节点）扫描各锁条目，选一个 WAITING 节点置 LOCKED——**管理器不持锁，只指定谁可进入**；观察到 LOCKED 后进入临界区。
- **释放**：全局槽复位 IDLE + 释放本地锁。

### 非一致内存上的正确可见性（§3.4）

- **元数据可见性**：共享元数据紧凑存放，只对**修改过的 cacheline 做细粒度 flush**（发布 KV 条目、改引用计数、分配器状态都先写回再放行）。
- **载荷可见性——关键洞见**：KV 载荷（百 KB～数十 MB）**从不经过 CPU 访问**，GPU-CXL 直通 DMA 绕开 CPU 缓存，天然无需 flush。于是**以元数据发布（置 READY）为可见性边界**：元数据在 DMA 完成后 flush + 有序，载荷即保证全局可见。
- **clflush 而非 clflushopt 的理由**（论文给出反例代码）：clflushopt 是异步的——即使配 mfence，flush 可能仍滞留在 store buffer；锁释放后别的节点可能读到旧引用计数，破坏互斥正确性。clflush 指令完成前 cacheline 一定已驱逐，延迟更高但正确性有保证。这是对 cMPI 论文"flush 开销大"结论的直接反驳与取舍说明。
- **布局纪律**：元数据 cache-line 对齐防 false sharing；高频写字段隔离、只读字段聚合；编译期布局一致性检查。

### 共享分配器与对象库（§3.5）

- **分配器两级**（与锁同构）：全局 chunk 分配器（CXL 内 bitmap，分配固定大小 chunk）+ 每节点本地 heap（DRAM free-list，cacheline 粒度）——把元数据竞争从节点间下沉到节点内。
- **对象库**：只发布**少量根对象**（如 prefix 索引哈希表），内部结构用 offset 链接；offset-based addressing（`ptr = base + off`，各节点维护本地基址）解决跨进程指针失效。对比 cMPI Arena 把每个树元素都注册为独立对象的做法，对层级结构（树/多级索引）高效得多。

### Prefix 缓存与实现（§4）

- 请求流程 12 步：prefill 查 prefix 索引→命中部分 CXL→GPU 直读；missed 部分计算后 GPU→CXL 直写并发布条目；decode worker 直接从共享内存取全部 prompt KV。LRU 驱逐只更新紧凑元数据（引用计数=0 的最旧条目），同步开销小（更优替换策略留作未来工作）。
- **绕过 CUDA bounce buffer**：朴素 cudaMemcpy 会经驱动分配的主机 DRAM 中转缓冲（多一次拷贝）——TraCT 用 CUDA host-memory registration 把整个 CXL 区域 pin 住，变成 page-locked host memory，DMA 引擎直访，实现真零拷贝。
- **NUMA 绑定**：CXL 设备挂在特定 CPU socket 的 PCIe root complex 上，lock manager 与 KV connector 线程全部绑定到直连 NUMA 节点。
- 实现量：约 5K 行 C/C++（CXL 库 + KV connector）+ 少量 Python 接入 Dynamo-vLLM；承诺发表后开源。

## 评估要点（§5）

- **环境**：2 台服务器；A6000 48GB + 512GB DRAM；基线 NIXL/UCX 用 100Gbps Mellanox NIC；TraCT 用 **Niagara 2.0** CXL Type-3 设备（实测 640ns 时延 / 10.1GB/s 带宽 / 配 64GB 共享区）。软件 Dynamo v0.5 + vLLM v0.10.1，模型 DeepSeek-R1-Distill-Llama-8B。三配置：NIXL（无缓存网络基线）、LMCache（48GB DRAM 缓存）、TraCT（同尺寸 CXL 缓存）；所有实验关闭 GPU 内存 prefix 缓存以隔离变量。
- **CXL 可替代 RDMA 做传输**（无缓存对照）：四个输入长度（1500–6000 token）下 TTFT CDF 全面左移，输入越长优势越大；6000 token 各负载下吞吐与 RDMA 相当——纯传输路径的胜利（避开 NIC 队列/主机拷贝/传输层）。
- **缓存后的完整收益**：峰值吞吐较 LMCache 最高 **+1.6×**（QPS=3.0，且 hit rate 相当甚至更低——收益来自结构而非命中率）；平均 TTFT 最高 **−9.83×**、P99 **−6.2×**。两个来源：GPU-CXL DMA 比 RDMA 更快更稳；**缓存命中的 KV 块完全不用重传**（LMCache 命中也得把块传给 decode worker）。
- **分解与资源**：decode 的 KV read 时间在负载上升时几乎不变（LMCache/NIXL 持续增长）；prefill SM 占用下降（命中免重算）、decode RX 带宽稳定更高；**功耗下降**（执行时间短 + SM 活动低）→ TCO 路径。

## 批判性评估（Reviewer#2 视角）

1. **规模与带宽的错位**：Niagara 2.0 实测仅 10.1GB/s，而 100Gbps NIC≈12.5GB/s——单看原始带宽 CXL 并无优势；论文的胜利来自**路径语义**（免 NIC 队列/拷贝/拥塞方差），但若换 400Gbps RDMA 基线，结论是否保持未验证。机架级（论文声称 rack-scale）验证只有 2 节点，锁管理器与全局 bitmap 在几十节点下的扩展性未实测。
2. **CXL 生态成熟度**：多主机共享 Type-3 的实际部署"极其有限"（论文自述）；调研性原型与生产可用之间隔着设备生态、交换型 CXL fabric（CXL 3.0 交换）落地时间表。
3. **lock_manager 单点**：去中心化叙事下仍有一个集中授权者（虽不持锁），其故障/迁移未讨论；轮询式 WAITING/LOCKED 自旋在竞争高时的 CXL 带宽消耗未量化。
4. **LRU 朴素**：作者自认仅简单 LRU，命中率低于 LMCache 却仍赢——说明结构性收益大，但也意味着缓存策略维度未探索。
5. **与 RDMA 路线的长期竞争**：Mooncake 路线（RDMA+多层池，已生产化、集群级）与 TraCT 路线（CXL，机架级，原型）不是同一重量级——TraCT 的真正贡献是证明"共享内存语义可行且收益可观"，为 CXL fabric 普及后的架构选型铺路；两者更可能分层共存（机架内 CXL、机架间 RDMA）。

## 与知识库的关联

- **与 Mooncake 笔记（papers/mooncake-fast25.md）构成 RDMA vs CXL 路线对照**：Mooncake 的 Conductor 缓存感知调度把"传输成本"作为调度输入（跨节点取 KV 的时延 vs 本地重算），并在 RDMA 上层重造流控/背压（429 早拒绝）；TraCT 则釜底抽薪——传输本身变成 load/store，调度器无需再为传输距离付智力的税。Mooncake 笔记的批判（"应用层重造传输层语义"）在 TraCT 里得到另一种回答：把传输层下沉回内存语义。两者的共同前提判断一致：**KV 是一等公民**。
- **UNP1（07）零拷贝语义谱系**：sendfile/mmap/MSG_DONTWAIT 的"消灭中间拷贝"纪律 → NCCLX 的 CTran 零拷贝（GPU 集合通信）→ TraCT 的 pin CXL 区域绕过 CUDA bounce buffer——同一思想在三个时代的重演；`cudaMemcpy` 隐式 bounce buffer 正是"stdio 缓冲复制"（APUE 09）的 CUDA 版。
- **UNP2（08）/APUE（09）的回归**：无原子指令的软件锁、cacheline flush 可见性、offset-based 共享内存寻址——本质是在**非一致分布式内存上重新发明多线程编程纪律**；clflush vs clflushopt 的正确性论证是"异步接口+内存屏障不足以保证远端可见"的经典案例，可与 Peterson 锁/内存序教学并置。
- **T8 硬件-网络交叉**：CXL fabric 是"互连网络"的新成员（与 NoC/InfiniBand/Ethernet 并列，见 15 号笔记）；TraCT 代表"存储-网络-内存三者融合"的最新一环。

## 推荐延伸（snowball 清单）

Beluga（arXiv:2511.20172，CXL KV 管理的元数据服务器路线——TraCT 的反面）、Tigon（OSDI'25，CXL pod 数据库的一致性实证）、cMPI（SC'25）、CXL-SHM、Splitwise（ISCA'24，逐层 KV 传输重叠）、DistServe（OSDI'24，goodput 视角）、Preble（ICLR'25）、LMCache（arXiv:2510.09665）、vLLM PagedAttention（SOSP'23）、SGLang RadixAttention、Niagara CXL 设备论文。
