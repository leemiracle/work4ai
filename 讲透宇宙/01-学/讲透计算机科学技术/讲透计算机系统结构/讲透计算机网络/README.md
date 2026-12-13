# 讲透计算机网络 · 分层、分组与端到端之争(52030·40)

<!-- L2-MANIFEST:START (l2_manifest.py 2026-12-01) -->
> **智能体清单 L2**：🔥 先读 本 README 篇目表 + [00-体系结构.md](00-体系结构.md)。
> 🌤 正文 6 篇 md（目录共 6 文件），任务命中才读 · ❄️ 勿默认读：五幕「直觉」节。
<!-- L2-MANIFEST:END -->

> 定位句:这支负责的问题是「**比特怎么可靠地穿过不可靠的世界****——
  分层解耦、分组交换、协议栈;从 ARPANET 四机实验到今天数据中心
  的 RDMA/参数面网络。
> GB/T 13745-2009:520·52030·40 计算机网络。
> 家族:[讲透计算机系统结构](../README.md)
> **地图与领土(2026-12-13)**:本页五章是**地图**;知识本体(领土)在姊妹知识库
> [`network-systems/`](../../../../../network-systems/README.md)——15 本经典书笔记、T1–T8 主题域、
> 123 篇前沿精读 + 143 篇十年论文地图、RFC 三层解析(258 篇)、36 个纯 stdlib 协议实验。
> 五章里每一个下钻链接都指向那里。

## 诞生

📖 1969 ARPANET 四节点;1974 Cerf-Kahn TCP 论文(网络中立原则的出生纸:
  「网络只管搬运,不懂内容」);1983 TCP/IP 切换;1989 WWW;
  2010s 数据中心网络(TCP 拥塞控制进化/ECN/RDMA)成为 AI 集群的血管。

## 核心问题

已解决:
- **分层解耦**(OSI 七层→事实 TCP/IP 四层):每层只解决本层问题,
  接口稳定使整栈各层独立演进 50 年
- **分组交换**胜出电路交换:统计复用+无损降级
- 拥塞控制的进化史(KCP/TCP Reno→CUBIC→BBR):从「丢包=拥塞」到
  「测量带宽×时延积」的范式转移

未解决:
- 跨域路由的策略性(BGP 的信任模型=互联网的阿喀琉斯之踵)
- 尾延迟(tail latency)的系统性治理(见 [性能评价支](../讲透性能评价/README.md))

## ✨ 这支最美的一个事实

**端到端原则**(Saltzer-Reed-Clark 1984):「功能放尽可能低的层,
除非只有端点能做对」——一句话给整座协议塔定了立法哲学:
网络的智能该住在边缘。TCP 的可靠性在端点不在网络,恰是这条原则的化身。

## 假设与依赖

- 分层的代价:每层头开销+跨层信息失语(DCN 时代被 ECN/INT 局部打破)
- 假设链路会丢包(最坏情况设计)——数据中心无损网(RoCE)是
  对该假设的局部背叛,换来的是 PFC 死锁的新问题

## 教材锚

- Kurose & Ross《计算机网络:自顶向下》(→ [02 号书笔记](../../../../../network-systems/knowledge/books/02-kurose-top-down.md))
- Peterson《Computer Networks: A Systems Approach》(开源)(→ [03 号书笔记](../../../../../network-systems/knowledge/books/03-peterson-systems-approach.md))
- Tanenbaum《Computer Networks》(→ [01 号书笔记](../../../../../network-systems/knowledge/books/01-tanenbaum-computer-networks.md))
- 全部 15 本(网络原理 / TCP/IP 详解 / Unix 编程 / 设计哲学 / 安全与自动化)见[知识库总览](../../../../../network-systems/README.md)

<!-- csdiy-bridge -->
- csdiy 对应课程：CS144: Computer Network · CS 168：Introduction to the Internet: Architecture and Protocols · Computer Networking: A Top-Down Approach · USTC Computer Networking:A Top-Down Approach → [bridge/计算机网络](../../../../../code领域/01-学习路线/csdiy/bridge/计算机网络.md)
- 在哪学：[Coursera](https://www.coursera.org/) · [中国大学 MOOC](https://www.icourse163.org/)
<!-- /csdiy-bridge -->

## 章目宪法(五问→五章 · 2026-12-13 成稿)

| # | 章 | 内容 | 状态 |
|---|----|------|------|
| 00 | [00-体系结构.md](00-体系结构.md) | 协议栈地图 + 每层一句话宪法;三本书与 15 本书的层次;T1–T8 主题域;五层知识库的读法;学习路径 | ✅ |
| 01 | [01-近五年创新.md](01-近五年创新.md) | 拥塞控制三条支线(换传感器)、AI 集群网络四路线、协议层四条立法线、LLM×网络谱系 | ✅ |
| 02 | [02-语言特征.md](02-语言特征.md) | 报文=词汇、状态机=语法、定时器=语用;分层=信息隔离;规范语言三级台阶;「RFC 是不断打补丁的过程」 | ✅ |
| 03 | [03-可构造与结构.md](03-可构造与结构.md) | 36 个协议实验的可构造性阶梯;金标准先行与负结果协议;四个数学校准点;CS144 路线 | ✅ |
| 04 | [04-转代码.md](04-转代码.md) | 读包/写包/调栈三条走廊;可机械化边界;代码走廊清单;五面排错口诀墙 | ✅ |

成稿纪律:五章各由独立上下文撰写,事实逐条回溯到知识库源文件(数字一律实测、摘要级与负结果保留限定词),再由独立评估者复核([复核实录](../../../../../network-systems/audits/ingest-review-2026-12-13.md));体例沿用本家族「五问」章(开篇场景 → 编号小节 → 不足层 → 认知升维 → 收束 → 练习)。

## 知识库导航(领土)

| 你要做什么 | 入口 |
|---|---|
| 先看整个知识库长什么样 | [知识库总览](../../../../../network-systems/README.md)(五层体系 + 三条读法) |
| 查一个主题的体系叙述与速查 | [T1–T8 主题索引](../../../../../network-systems/knowledge/TOPICS.md) |
| 查某个 RFC 到底怎么写的 | [RFC 解析层](../../../../../network-systems/knowledge/rfc/README.md)(L0 全量 10035 条 / L1 258 篇 / L2 综合) |
| 读一篇论文的机制与批判 | [前沿精读 123 篇](../../../../../network-systems/knowledge/frontier/papers/README.md) · [十年论文地图 143 篇](../../../../../network-systems/knowledge/frontier/decade/README.md) |
| 亲手让协议发生一次 | [bash 实验(WSL2)](../../../../../network-systems/labs/README.md) · [Python 36 实验(Windows 直跑)](../../../../../network-systems/labs/py/README.md) |
| 看多节点环境里的真实抓包 | [讲透计算机网络-七层追踪实战](../../../讲透计算机网络-七层追踪实战/README.md)(姊妹实战单元) |
| 追 AI×网络的前沿 | [前沿卡 109](../../../../../前沿与媒体/109-AI与网络前沿专题.md) |
| 想知道这些笔记凭什么可信 | [审计总报告](../../../../../network-systems/audits/AUDIT-REPORT.md) · [知识库审计手册](../../../../../工程化手册库/知识库审计手册/README.md) |

## 上下游

- 上游:[../讲透计算机系统设计/](../讲透计算机系统设计/README.md)
- 下游:[../讲透分布式处理系统/](../讲透分布式处理系统/README.md)(网络的可靠性=共识的前提)、
  [讲透分布式AI系统·通信优化](../../../讲透分布式AI系统/06-通信优化.md)(参数面实勘)、
  [讲透集合通信](../../../讲透集合通信/README.md)、[讲透操作系统](../../讲透计算机软件/讲透操作系统/README.md)(socket 的一侧)
