# 讲透分布式 AI 系统

<!-- L2-MANIFEST:START (l2_manifest.py 2026-12-01) -->
> **智能体清单 L2**：🔥 先读 本 README 篇目表 + [00-为什么必须分布式.md](00-为什么必须分布式.md)。
> 🌤 正文 7 篇 md（目录共 7 文件），任务命中才读 · ❄️ 勿默认读：五幕「直觉」节。
<!-- L2-MANIFEST:END -->

> 单卡装不下大模型——Llama-70B 训练要 ~840GB 显存（权重+梯度+optimizer state），H100 单卡只有 80GB。**分布式不是"锦上添花"，是"训练大模型的物理必需"**。本系列从显存账讲到 ZeRO/TP/PP，把"万亿参数怎么在万卡上训起来"的工程钻透。
>
> 配套：[`讲透公开课/02-6.5840 Spring 2026`](../讲透公开课/02-数理计算机神课清单.md)（分布式系统地基，Raft lab）+ [`讲透公开课/03`](<../讲透公开课/03-AI Infra 源码导读清单.md>) 的 Megatron/DeepSpeed/Ray

---

## 篇目

| # | 标题 | 状态 | 核心 |
|---|------|------|------|
| **00** | [为什么大模型必须分布式](./00-为什么必须分布式.md) | ✅ | 显存账、单卡瓶颈、四范式总览、通信代价 |
| **01** | 数据并行 DDP / FSDP | ✅ | DDP 原理、FSDP=ZeRO-3 的 PyTorch 原生版 |
| **02** | ZeRO 三阶段（DeepSpeed）| ✅ | 分 optimizer/gradient/parameter 的渐进消除冗余 |
| **03** | Tensor / Pipeline Parallel（Megatron）| ✅ | 层内切矩阵（TP）、层间切模型（PP）、interleaved |
| **04** | [Ray 分布式调度](./04-Ray调度.md) | ✅ | Task/Actor/Object + Ray Train |
| 05 | 推理分布式（vLLM/SGLang TP+EP）| 🟡 | 配 [`讲透KV Cache`](../讲透KV Cache/) |
| **06** | [通信优化（NCCL / 计算通信重叠）](./06-通信优化.md) | ✅ | Ring AllReduce、NVLink/IB 拓扑 |

---

## 怎么用

- **想懂大模型怎么训**：00 → 01 → 02 → 03（数据并行 + ZeRO + 模型并行三主线）
- **想搞 AI Infra**：全部 + 配 [`讲透公开课/03`](<../讲透公开课/03-AI Infra 源码导读清单.md>)
- **想用 PyTorch FSDP 微调**：00 + 01（FSDP 是最实用的）
- **想读 Megatron 源码**：03 + 配 03 的 T1 条目

---

## 配套

- 课：[`讲透公开课/02-C3 6.5840`](../讲透公开课/02-数理计算机神课清单.md)（Raft lab，分布式地基）
- 原理：「讲透高性能计算」单元（物理层：Amdahl/Roofline/通信数学/数值格式 + MLSys 2019–2026 全 448 篇论文库——本地资产，暂未入公开仓）
- 系统：[`讲透公开课/02-C7 15-418`](../讲透公开课/02-数理计算机神课清单.md)（并行）+ [`讲透GPU与系统级`](../讲透GPU与系统级)
- 源码：[`讲透公开课/03`](<../讲透公开课/03-AI Infra 源码导读清单.md>) 的 T1 Megatron / T2 DeepSpeed / D1 Ray

---

## 🔗 理论锚点（§12-15 横向打通）

> 本系列讲"DDP/FSDP/ZeRO/TP"的分布式训练工程；这门课把**并发正确性**公理化：
> 枢纽：[`§12-15 整合`](../§12-15%20理论·形式化·安全·可信AI%20整合.md) §21

| 课程 | 产物 | 公理化的内容 |
|---|---|---|
| §13.2 Cambridge Hoare Logic | [`hoare_logic.py`](../top-cs-projects/cambridge-cs-projects/topic4-compiler/hoare_logic.py) | CSP 进程代数（Hoare 1978）+ trace 等价 + 死锁检测——分布式系统并发正确性的形式根基（C.A.R. Hoare 的学术遗产）|

---


---

## 🎭 欺骗动力学视角：拜占庭节点欺骗

> 承接 [`欺骗动力学-社会进步的隐秘引擎.md`](../欺骗动力学-社会进步的隐秘引擎.md) §5。

### 三问

1. **讲透分布式AI系统 防的是什么欺骗？** → 集群中部分节点故障或恶意（拜占庭将军问题）。
2. **被什么攻破？** → 网络分区 / 时钟不同步 / 女巫攻击。
3. **沉淀进哪条主链？** → 冗余主链——拜占庭容错 / 共识协议 = 把节点可能撒谎当默认假设。

### 一句话

> 分布式系统的根本难题是「节点可能骗你」，BFT/共识算法全是反节点欺骗的产物。


---

🔗 **交叉链接**：Stanford CS336 论文精读 · 分布式训练（GPipe/Megatron/ZeRO/3D 并行/Megascale，6 篇），见 [`讲透公开课/06-CS336论文精读/F-分布式训练.md`](../讲透公开课/06-CS336论文精读/F-分布式训练.md)；配套可运行验证实验见 [`其 experiments/`](../讲透公开课/06-CS336论文精读/experiments)。

<!-- csdiy-bridge -->
- csdiy 对应课程：CSE234: Data Systems for Machine Learning → [bridge/机器学习系统](../code领域/01-学习路线/csdiy/bridge/机器学习系统.md)
<!-- /csdiy-bridge -->
