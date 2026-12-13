# 综述笔记：AI 集群网络架构四路线（2024–2026）

> 合成自四份精读笔记：[hpn7-sigcomm24](papers/hpn7-sigcomm24.md)（阿里 HPN 7.0，SIGCOMM'24）、[bst-sigcomm26](papers/bst-sigcomm26.md)（华为+上交 BST，SIGCOMM'26）、[dragonfly-ultra-sigcomm26ws](papers/dragonfly-ultra-sigcomm26ws.md)（中国移动+北大，SIGCOMM'26）、[meta-100k-ncclx](papers/meta-100k-ncclx.md)（Meta，SIGCOMM'26 + arXiv）。本文是对照层，机制细节回各笔记。

## 1. 共同的问题画像

LLM 训练/推理对网络的需求与传统云根本不同：

- **大流少量**：每主机几条 400Gbps 级周期性突发流（而非千万小流）→ ECMP 哈希极化成结构性风险（HPN 论文的出发点）；
- **集合通信主导**：AllReduce/AllGather/All-to-All（MoE）的完成时间由最慢路径决定，对非对称/绕行路径极敏感（BST 对 Dragonfly+ 的批评）；
- **同步迭代**：一次迭代所有 GPU 必须同步完成 → 单点故障代价极高（HPN 非堆叠双 ToR 的动机；Meta "故障从异常变常态"）；
- **规模跃迁**：单 Pod 1.5 万卡（HPN）→ 10 万卡跨楼栋（Meta）→ 26 万卡（Dragonfly-Ultra 外推）→ 物理延迟分层（Meta 楼间 30×）成为新现实。

## 2. 四路线对照总表

| 维度 | HPN 7.0（阿里） | BST（华为+上交） | Dragonfly-Ultra（中国移动） | Meta 100K（三层 Clos+mesh） |
|---|---|---|---|---|
| **核心思路** | 两层双平面 + rail 专属路径，**消灭选路问题** | 超图+Steiner 对称稀疏树，**逼近 Moore 界** | 直连拓扑组间全连接，**消灭组内绕行** | 沿用 Clos 但用软件栈驯服规模 |
| **层数/规模** | 两层，单 Pod 15K GPU | 三层交换中心，同 radix 为 Zettafly 1.7× | 两层，>260K GPU（外推） | 楼内三层 Clos + 楼间全连接 mesh，>100K GPU |
| **路由机制** | rail 亲和 + 精准选路（搜索空间小） | DiffR 差异化路由（最短为主+选择性绕行） | 双水线自适应路由 + 虚拟链路死锁规避 | 动态 QP 负载均衡（DQPLB，在 NCCLX 软件层） |
| **故障策略** | 非堆叠双 ToR 根除单点（堆叠方案占严重故障 40%+ 的教训） | DiffR 重路由（≤4–5% 链路失效内有效） | 论文重点在性能，容错着墨少 | Fault Analyzer 依赖推理 + CPU 仿真预演 |
| **成本声明** | （论文正文口径，摘要未见数字） | 同规模较 Clos **-50%** | 成本 82%/功耗 81%（vs 三层 Clos） | 未以成本为主线 |
| **生态绑定** | 自研 Solar-RDMA/ACCL | 昇腾 910B 测试床（24 NPU） | 面向 Broadcom Tomahawk 商用芯片 | NCCLX 自研栈（PyTorch 生态） |
| **证据强度** | 生产 8 个月+（最强之一） | 24-NPU 测试床 + 仿真 | **仅仿真**（4K 节点），无物理实验 | 10 万卡生产部署（最强） |
| **最大软肋** | 15K Pod 上限、跨 Pod 待解 | 大规模全面对比作者自认"仍是未来工作" | 无实测；机制细节未核验 | 生态绑定深、device-initiated API 未交付 |

## 3. 横向洞察

### 3.1 "换拓扑" vs "换软件"的分野
HPN/BST/Dragonfly-Ultra 走**结构性路线**（拓扑层面消灭问题），Meta 走**软件路线**（Clos 保持不变，用 NCCLX 的零拷贝/动态 QP 负载均衡驯服它）。两条路线都成立的前提不同：结构路线赌的是规模继续暴涨（新拓扑红利放大），软件路线赌的是生态兼容性（NCCL/PyTorch 存量）。

### 3.2 证据强度与声明强度的错位（跨论文批判）
- Dragonfly-Ultra 的 26 万卡声明最激进、证据最弱（纯仿真）；Meta 声明最保守、证据最强（生产）。
- BST 居中：有物理测试床但作者亲口承认与 Clos 的大规模全面对比未完成（作者 Q&A）。
- **读此类论文的纪律**：先查"声明的规模是实测、测试床、还是仿真外推"，再看成本口径（CAPEX/TCO/功耗是否同基线）。

### 3.3 集合通信的"亲和"成为一等设计约束
三篇 2026 论文都把 **rank/expert placement 与拓扑的亲和**（topology-affined placement）写进核心贡献——HPN 的 rail 亲和、BST 的拓扑亲和部署、Dragonfly-Ultra 的统一亲和编排。这标志着 AI 网络设计从"给通用流量修路"转向"为已知通信模式定制路网"——与 Peterson [03] 的交换拓扑设计传统相接，但约束从"未知流量矩阵"变成了"可预测的集合通信模式"。

### 3.4 可观测性是规模的正弦函数
15K 卡（HPN）几乎不谈观测；100K 卡（Meta）用 3072 台服务器 CPU 仿真预演 + Fault Analyzer；字节（Mycroft）为集合通信装"行车记录仪"。规模每上一个数量级，可观测性就从可选变成架构的一部分——见 [mycroft-sosp25](papers/mycroft-sosp25.md)。

## 4. 与知识库经典的挂接

- **Peterson（03）**：交换/桥接设计原则、"网络当分布式系统"——四路线都是该书设计空间讨论的当代实例；
- **Tanenbaum（01）**：互连网络拓扑章（度-直径-Moore 界）是 BST 数学构造的教科书前置；
- **体系结构（15）**：PCIe 容量反推 9 网卡 rail 设计（HPN）、HBM/内存墙是分离式架构（上层推理网络谱系）的物理根源；
- **TOPICS T8**：硬件-网络交叉主题域的当代展开。

## 5. 开放问题（下一步追踪）

1. BST vs Clos 的大规模全面对比（作者承诺的未来工作）——出结果即应更新本表；
2. Dragonfly-Ultra 的原型验证进展（中国移动 GSE 生态）；
3. 跨 Pod/跨楼栋东西向平面（HPN 的未竟部分 ↔ Meta 楼间 mesh 的实践）；
4. CXL/内存语义 fabric（TraCT 路线）会不会进入训练集群（当前只在推理侧验证）。
