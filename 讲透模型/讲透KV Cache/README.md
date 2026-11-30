# 讲透 KV Cache

> 自回归 LLM 推理的"记忆体"。**没有它每步重算（O(n²)），有了它增量计算（O(n)）；但它本身随上下文线性膨胀，到 2024-2026 成了推理显存第一大头**——vLLM 的 PagedAttention、SGLang 的 RadixAttention、DeepSeek 的 MLA、KV 量化全围绕它转。本系列把 KV Cache 从概念钻到工业实现。
>
> 配套实验：`experiments/`（纯 CPU + numpy，全部已实跑验证，数字都是跑出来的）

---

## 为什么单独开一个系列

- [`讲透GPU与系统级/03-推理引擎`](../../讲透GPU与系统级/03-推理引擎.md) 已经从**系统级视角**讲过 PagedAttention/continuous batching 的概览（84 行）。
- 但 KV Cache 本身的**数学、显存账、架构演进（GQA→MLA）、量化、分层存储**值得单独深钻——这是 2024-2026 推理优化最核心的战场。
- 本系列是「讲透GPU与系统级」的 KV Cache 部分的**深钻展开版**，并和 [`讲透公开课/03-AI Infra 源码导读`](讲透公开课/03-AI Infra 源码导读清单.md>) 的 vLLM/SGLang 源码条目无缝衔接。

---

## 篇目

| # | 标题 | 状态 | 核心 |
|---|------|------|------|
| **00** | [为什么 KV Cache 是推理的生命线](./00-为什么KV Cache是推理的生命线.md) | ✅ | 为什么需要、成本账、为什么是核心战场 |
| **01** | [KV Cache 的数学与内存账](./01-KV Cache的数学与内存账.md) | ✅ | 精确公式 + 思考题答案 + prefill/decode + MLA 对比 |
| **02** | [PagedAttention 深挖](./02-PagedAttention深挖.md) | ✅ | vLLM 怎么用 OS 虚存思想管 KV Cache |
| 03 | RadixAttention 深挖 | 🟡 待写 | SGLang 怎么用基数树复用共享前缀 |
| **04** | [MLA 深挖](./04-MLA深挖.md) | ✅ | DeepSeek 怎么把 KV 压缩 10-90x |
| **05** | [KV Cache 量化](./05-KVCache量化.md) | ✅ | FP8/INT4/1.58-bit 的代价与收益 |
| 06 | 分层 KV Cache | 🟡 待写 | GPU/CPU/SSD 三级存储 |
| 07 | 横评与选型 | 🟡 待写 | 不同场景该用哪种方案 |
| **08** | [KV Cache 不是一次性的：可编辑、可组合的"笔记"](./08-KV%20Cache不是一次性的：可编辑可组合的笔记.md) | ✅ | 范式收束章：摘抄/拼接/批注/删除/归档五动词 + 三组实测实验 |
| **09** | [谱系统一：KV Cache、SSM 与 TTT 是同一个数学对象的三种物化](./09-谱系统一：KVCache-SSM-TTT.md) | ✅ | 终章级：统一定理+精确边界（2602.21204 三篇一手）；E4 遗忘地板架构确认；E6 C1 证据 414k 图 |

> 📌 **篇目表增补说明（2026-08-25）**：新增 08 章，理由有三——① 2026-06 的 arXiv:2606.17107 正式提出"KV Cache 可编辑可组合"，是 [HISTORY §13](./HISTORY.md) 开放问题"下一次范式转移是什么"的第一个现实候选，值得单章承接；② 它把待写的 03（RadixAttention 复用=摘抄动词）与 06（分层存储=归档动词）统一进"笔记"隐喻，为后续写作提供骨架；③ 配套实验 `experiments/08_kv_notes.py` 用真模型（Qwen2.5-0.5B）实测复用等价性/拼接边界/编辑反转，补上本单元"复用与编辑无实验"的空白。

---

## 怎么用

- **只想要直觉**：看 [00](./00-为什么KV Cache是推理的生命线.md) 一、二节
- **想会算 KV Cache 账（面试常考）**：看 [01](./01-KV Cache的数学与内存账.md)
- **想读懂 vLLM 源码**：等 02 + 配 [`讲透公开课/03`](讲透公开课/03-AI Infra 源码导读清单.md>) 的 vLLM 条目
- **想理解 DeepSeek-V3 为什么能跑**：等 04（MLA）
- **想优化自己的推理服务**：等 05 + 06 + 07
- **想理解 2026 的前沿方向（KV 当数据结构管）**：看 [08](./08-KV%20Cache不是一次性的：可编辑可组合的笔记.md)，尤其是三组实测实验与生态谱系表

---

## 跑实验

```bash
cd experiments
python3 00_why_kv_cache.py          # O(n²) vs O(n) + 显存账
python3 01_kv_cache_accounting.py   # 思考题答案 + MLA 压缩比
python3 08_kv_notes.py              # 复用等价性/块拼接/字段编辑（需本地 Qwen2.5-0.5B，路径可用 QWEN_PATH 覆盖）
```

所有数字都是跑出来的，可复现。

---

## 配套资源

- 上游（系统级概览）：[`讲透GPU与系统级/03-推理引擎`](../../讲透GPU与系统级/03-推理引擎.md)
- 下游（源码导读）：[`讲透公开课/03-AI Infra 源码导读`](讲透公开课/03-AI Infra 源码导读清单.md>) 的 I1 vLLM / I2 SGLang 条目
- 地基课：[`讲透公开课/02`](../../讲透公开课/02-数理计算机神课清单.md) 的 C4 6.1810 OS（虚存）+ C8 15-213 CSAPP（缓存）

---

🔗 **交叉链接**：Stanford CS336 论文精读 · KV Cache 压缩路线（GQA/MLA 等）+ K8 显存账单实验，见 [`讲透公开课/06-CS336论文精读/B-Transformer架构.md`](../../讲透公开课/06-CS336论文精读/B-Transformer架构.md)；配套可运行验证实验见 [`其 experiments/`](../../讲透公开课/06-CS336论文精读/experiments)。

## 🔗 与其他宇宙的连接

- **[`激活大语言模型能力-总结.md`](../../激活大语言模型能力-总结.md)**：本单元担任 **S 结构前提 + L1 结构基础**——键值分离是长上下文能力的结构地基，MLA 表示压缩决定能力的可部署性
- **[`讲透DeepSeek/`](../../讲透Agent/讲透DeepSeek)**：工业界最激进的 KV 压缩实践：MLA 把投影矩阵压进潜在空间
- **[`讲透Agent/讲透上下文缓存/`](../../讲透Agent/讲透上下文缓存/README.md)**：08 章的 Agent/产品侧镜像——同一范式的缓存经济学（厂商计价/命中率/TTL），08 站模型/机制视角，它站工程/经济视角
- **[`讲透Agent/04-记忆机制`](../../讲透Agent/04-记忆机制.md)**：08 章第五动词"归档"的对照面——KV 记忆（存笔记本身）vs 向量库记忆（存原文重新阅读）的策略分野

<!-- csdiy-bridge -->
- csdiy 对应课程：CMU 11-868: Large Language Model Systems · CMU 15-779: Advanced Topics in Machine Learning Systems (LLM Edition) → [bridge/深度生成模型](../../code领域/01-学习路线/csdiy/bridge/深度生成模型.md)
<!-- /csdiy-bridge -->
