# 网络知识库 · network-systems（五层体系 + 协议实验集）

> 一句话：以 15 本网络 / Unix 经典书为底座，经「审计 → 读薄读厚 → 实验」三段式打磨出的**五层网络知识体系**，外加 CS144 风格的 mini-TCP 与 36 个纯 stdlib 协议实验。
> 本目录是**领土**（知识本体）；学科**地图**（五问五章）在 [讲透计算机网络](../讲透宇宙/01-学/讲透计算机科学技术/讲透计算机系统结构/讲透计算机网络/README.md)——先读地图建立结构感，再按下表下钻。
> 沿革：2026-09-23 起始建于独立仓 `network`，2026-12-13 **完整收编**进 work4ai（档位与留存见 [§十](#十收编说明2026-12-13)）；全部规模数字为收编当日实测。

## 〇、全库总览（五层 + 语料）

| 层 | 位置 | 规模（2026-12-13 实测） | 性质 |
|---|---|---|---|
| **① 经典书层** | [knowledge/books/](knowledge/books/) | 15 份深度笔记（约 270 KB），已全量审计修正 | 原理底座（语言） |
| **② 主题域层** | [knowledge/topics/](knowledge/topics/) · 索引 [knowledge/TOPICS.md](knowledge/TOPICS.md) | T1–T8 八域，双区 9 节，约 175 KB | 跨书体系化（语法） |
| **③ 前沿精读层** | [knowledge/frontier/](knowledge/frontier/) | papers 123 篇（全文级，每篇 ≥2000 汉字，中位 3084）· decade 143 篇（十年论文地图）· 综述与谱系 11 篇 | 深度标本 + 广度地图 |
| **④ RFC 解析层** | [knowledge/rfc/](knowledge/rfc/README.md) | L0 全量索引 10035 条 · L1 深度解析 **258/258**（每篇 ≥2000 汉字）· L2 综合 8 篇 · 文献层 16 个论文群档案 | 协议事实标准（正典） |
| **⑤ 实验层** | [labs/](labs/README.md) · [labs/py/](labs/py/README.md) · [mini_tcp.py](mini_tcp.py) · [routing.py](routing.py) | bash 实验 8 篇 + 27 脚本 · Python 实验 **36 个**（9 个域）· mini-TCP / OSPF-BGP 演示 | 亲手让它发生 |
| 审计层 | [audits/](audits/AUDIT-REPORT.md) | 总报告 1 + 书审计 15 + 复检 3 | 可信度凭证 |
| 语料地图 | [corpus/](corpus/README.md) | 顶会顶刊精选 1000（元数据）· RFC 全量清单 | 原始语料的索引（语料本体不入库、本地亦不保留） |

> 三层读法（decade 索引里的原话）：**books 给你语言，decade 给你地图，papers 给你剖面的标本**；RFC 层回答「规范到底怎么写」，labs 让你亲手验证。

## 一、三条读法（按你来做什么）

| 你是 | 路线 |
|---|---|
| **要建立整个学科的结构感** | [讲透计算机网络](../讲透宇宙/01-学/讲透计算机科学技术/讲透计算机系统结构/讲透计算机网络/README.md) 五问五章（体系结构 → 近五年创新 → 语言特征 → 可构造 → 转代码）→ 按章末链接下钻 |
| **排错 / 写代码 / 面试速查** | [TOPICS.md 速查定位](knowledge/TOPICS.md) → 对应主题文件 B 区 → 对应 `labs/T*.md` 的「判读与排错」 |
| **做研究 / 追前沿** | [frontier/papers/README.md](knowledge/frontier/papers/README.md)（123 篇）+ [decade/README.md](knowledge/frontier/decade/README.md)（143 篇十年地图）+ [前沿专题卡 109](../前沿与媒体/109-AI与网络前沿专题.md)；协议史观读 [RFC 补丁考古](knowledge/rfc/synthesis/tcp-patch-archaeology.md) |

## 二、书籍总索引（按知识层次排列）

> 原始 PDF 书库（17 个 PDF = 15 种书）为个人藏书，不入本仓；两对同书不同语言版本已合并（Tanenbaum 中/英、Kurose 中/英）。

### 第 0 层 · 硬件与体系底座

| # | 笔记 | 书 | 一句话定位 |
|---|---|---|---|
| 15 | [15-computer-architecture-2024](knowledge/books/15-computer-architecture-2024.md) | Computer Architecture: From the Stone Age to the Quantum Age (Fox, 2024) | 历史叙事驱动的体系结构全景——理解网络性能的物理边界 |

### 第 1 层 · 网络原理（三本互补教材）

| # | 笔记 | 书 | 教学视角 |
|---|---|---|---|
| 01 | [01-tanenbaum-computer-networks](knowledge/books/01-tanenbaum-computer-networks.md) | Computer Networks (Tanenbaum, 5th) | **自底向上**：从物理层逐层向上，协议进化式推导 + 定量分析 |
| 02 | [02-kurose-top-down](knowledge/books/02-kurose-top-down.md) | 计算机网络：自顶向下方法 (Kurose & Ross, 8th) | **自顶向下**：从应用层向下，贴近应用与编程实验（配套 [第 8 版读书报告](reports/kurose-book-reading-report.md)） |
| 03 | [03-peterson-systems-approach](knowledge/books/03-peterson-systems-approach.md) | Computer Networks: A Systems Approach (Peterson & Davie, 5th) | **系统方法**：把网络当分布式系统，性能量化 + 设计原则 |

> 三书关系（03 笔记中提炼）：**Kurose 教你用，Tanenbaum 教你认识，Peterson 教你设计。**

### 第 2 层 · 协议事实标准（TCP/IP 详解三部曲）

| # | 笔记 | 书 | 内容 |
|---|---|---|---|
| 04 | [04-tcpip-vol1-protocols](knowledge/books/04-tcpip-vol1-protocols.md) | TCP/IP Illustrated Vol.1 (Fall & Stevens, 2nd) | 协议视角：链路层→ARP→IP→ICMP→DHCP→UDP→DNS→TCP 全字段 / 全状态机 / 全定时器 + 攻击面 |
| 05 | [05-tcpip-vol2-implementation](knowledge/books/05-tcpip-vol2-implementation.md) | TCP/IP Illustrated Vol.2 (Wright & Stevens) | 实现视角：4.4BSD 内核网络栈源码（mbuf / ifnet / inpcb / tcp 定时器与输入输出） |
| 06 | [06-tcpip-vol3-ttcp-http-unix](knowledge/books/06-tcpip-vol3-ttcp-http-unix.md) | TCP/IP Illustrated Vol.3 (Stevens) | T/TCP、HTTP/1.0、NNTP、Unix 域协议（SCM_RIGHTS 描述符传递） |

### 第 3 层 · 系统与网络编程（Stevens 编程三部曲）

| # | 笔记 | 书 | 内容 |
|---|---|---|---|
| 09 | [09-apue](knowledge/books/09-apue.md) | APUE (Stevens & Rago, 3rd) | Unix 系统编程底座：文件 I/O、进程、信号、线程、守护进程、pty |
| 07 | [07-unp-vol1-sockets](knowledge/books/07-unp-vol1-sockets.md) | UNP Vol.1 (Stevens 等, 3rd) | Sockets API 精确语义：五类 I/O 模型、select/poll、非阻塞 connect、原始套接字 |
| 08 | [08-unp-vol2-ipc](knowledge/books/08-unp-vol2-ipc.md) | UNP Vol.2 (Stevens, 2nd) | 进程间通信：管道 / 消息队列 / 共享内存 / 信号量 / 锁 / fork+线程陷阱 |

### 第 4 层 · 工程合成与设计哲学

| # | 笔记 | 书 | 内容 |
|---|---|---|---|
| 10 | [10-taoup](knowledge/books/10-taoup.md) | The Art of Unix Programming (Raymond, 2003) | Unix 17 条设计原则 + 模块度 / 透明性 / 微语言 + 对现代架构的可迁移智慧 |
| 11 | [11-linux-hp-server](knowledge/books/11-linux-hp-server.md) | Linux 高性能服务器编程 (游双) | 实战合成：epoll + Reactor + 定时器 + 异步日志 + 线程池 → spd 服务器完整构建 |

### 第 5 层 · 安全与架构演进

| # | 笔记 | 书 | 内容 |
|---|---|---|---|
| 12 | [12-zero-trust-2nd](knowledge/books/12-zero-trust-2nd.md) | Zero Trust Networks, 2nd (2024) | 边界模型失效、信任算法、PDP/PEP、四大信任支柱、NIST 800-207、落地路线 |
| 13 | [13-net-automation-2nd](knowledge/books/13-net-automation-2nd.md) | Network Programmability and Automation, 2nd | CLI→API、YANG/NETCONF/gNMI、Netmiko/NAPALM/Nornir/Ansible、NetBox、遥测、CI/CD |
| 14 | [14-lightning-network](knowledge/books/14-lightning-network.md) | Mastering the Lightning Network (2021) | 比特币 L2：支付通道 / 惩罚机制 / HTLC / 洋葱路由 / gossip / 流动性 / watchtower / eltoo |

## 三、主题域层（T1–T8）

同一主题在不同书中从不同视角出现——八篇跨书融合文件各分两区：**A 区体系叙述**（建立结构）+ **B 区速查**（考点表、陷阱、排错）。完整索引见 [knowledge/TOPICS.md](knowledge/TOPICS.md)。

| # | 主题 | 一句话定位 | 深读 | 实验 |
|---|---|---|---|---|
| T1 | TCP 连接管理与可靠性 | 不可靠 IP 上的可靠字节流——排错第一现场 | [主题](knowledge/topics/T1-tcp-connection-management.md) | [labs](labs/T1-tcp-labs.md) |
| T2 | 拥塞控制与性能 | 从拥塞崩溃到 BBR：AIMD 收敛、Reno→CUBIC→BBR、QoS 与 bufferbloat | [主题](knowledge/topics/T2-congestion-control-and-performance.md) | [labs](labs/T2-congestion-labs.md) |
| T3 | I/O 模型与高并发服务器 | 五种 I/O 模型→epoll→Reactor/线程池——C10K 的完整解法 | [主题](knowledge/topics/T3-io-models-and-concurrent-servers.md) | [labs](labs/T3-io-labs.md) |
| T4 | Unix 设计哲学 | 17 条原则、机制/策略分离、组合文化——网络工程的设计品味底座 | [主题](knowledge/topics/T4-unix-design-philosophy.md) | [labs](labs/T4-unix-philosophy-labs.md) |
| T5 | 网络安全 | 密码学工具箱→协议攻击面→零信任架构→经济惩罚式信任 | [主题](knowledge/topics/T5-network-security.md) | [labs](labs/T5-security-labs.md) |
| T6 | 网络自动化 | CLI→API→SoT→网络即代码：YANG/NETCONF/gNMI、遥测与流水线 | [主题](knowledge/topics/T6-network-automation.md) | [labs](labs/T6-automation-labs.md) |
| T7 | P2P 与新型网络协议 | DHT→覆盖网络→Lightning：通道 / 惩罚 / HTLC / 洋葱路由——协议思想博物馆 | [主题](knowledge/topics/T7-p2p-and-novel-protocols.md) | [labs](labs/T7-p2p-labs.md) |
| T8 | 硬件-网络交叉 | 延迟数量级坐标系、DMA 与零拷贝、互连谱系——网络性能的物理边界 | [主题](knowledge/topics/T8-hardware-network-intersection.md) | [labs](labs/T8-hardware-labs.md) |

**高频跨书三角**（复习单元）：TIME_WAIT 三角（T1）、epoll 三角（T3）、拥塞控制三角（T2）、身份与信任三角（T5）、设计原则三角（T4）——每篇主题文件的「关联」节给出汇合了哪几本书。

## 四、RFC 解析层：三层覆盖与一个核心观点

| 目录 | 内容 | 入口 |
|---|---|---|
| `index/` | L0 机械索引：全部 10035 条（已发布 9847） | [stats](knowledge/rfc/index/stats.md) |
| `analysis/` | L1 深度解析 258 篇，七节模板（定位 / 历史坐标 / 核心机制 / 协议细节 / 权衡批评 / 知识库锚点 / 实践速查） | [SELECTION.md](knowledge/rfc/SELECTION.md) |
| `synthesis/` | L2 综合：五时代报告 + T 域地图 + [SUMMARY](knowledge/rfc/synthesis/SUMMARY.md) | [TCP 补丁考古](knowledge/rfc/synthesis/tcp-patch-archaeology.md) |
| `papers/` | 文献层：为精选 RFC 配高引论文群（进行中） | [进度](knowledge/rfc/papers/PROGRESS.md) |

> **核心观点（本层的世界观）：RFC 是不断打补丁的过程。** 正典发布即冻结，一切演化走「选项、解释函数、子协议」三个插槽；每个补丁 RFC 的动机都指向一次具体事故。读任何单篇解析前先带着它——单篇是补丁，谱系才是协议。完整论证见 [TCP 补丁考古](knowledge/rfc/synthesis/tcp-patch-archaeology.md)。

## 五、实验体系（labs）

- **bash 轨**（[labs/](labs/README.md)）：T1–T8 每域一篇实验文档，统一 8 节（覆盖知识点 / 目的 / 原理预告 / 环境 / 步骤 / 预期观察 / 判读 / 优化与变体），命令可直接复制；[labs/scripts/](labs/scripts/) 27 个脚本；实跑记录见 [RUN-LOG.md](labs/RUN-LOG.md)。
- **Python 轨**（[labs/py/](labs/py/README.md)）：36 个 Windows 原生纯 stdlib 实验，**造协议本身**——报文编解码、状态机、算法离散模拟；每实验带 `--verify` 金标准断言。
- **CS144 风格模块**：[mini_tcp.py](mini_tcp.py)（字节流重组→三次握手→累积 ACK→AIMD）与 [routing.py](routing.py)（OSPF 链路状态 Dijkstra / BGP 路径矢量），见 [§九](#九cs-名校课程整合模块)。

```bash
# 以下命令均在 network-systems/ 目录下执行（RFC 工具使用当前目录相对路径）
python labs/py/run_all.py                 # 36/36 passed，exit 0 = 验收通过
python labs/py/t0_wire/e01_checksum.py --demo      # 单实验演示
python tools/rfc/verify_analysis.py        # 258/258，exit 0 = L1 层完整
NET_DATA_ROOT=<重新采集后的语料库 data 目录> python tools/venues/verify.py   # 采集完整时 ALL-CHECKS-PASSED（本地语料库已删除，需先重建，见 corpus/README.md）
python mini_tcp.py && python routing.py
```

**纪律**：本机（WSL2）实验结论止于「行为观察」级，不作生产性能结论；需多机 / 真机的实验标〔需扩展环境〕并给 netns 替代；攻击类实验仅在回环 / 自建 netns 内演示。

## 六、可信度：审计与来源标注

- 书笔记经**全量事实审计**：共查出错误 43 / 存疑约 82 / 补充 42（[audits/AUDIT-REPORT.md](audits/AUDIT-REPORT.md)）；❌ 级错误已按审计报告最小修正并经独立复检（A2 批次 34 条）；71 处〔待核〕已回书核对——67 处带页码落定、5 处合理残留。
- **来源标注纪律**（全库强制）：`[书号]` 指明出处；`[YYYY·作者]` 区分历史与现代；书外知识标 `〔延伸〕`；审计未闭合存疑标 `〔待核〕`（核对后转 `〔已核·页码〕`）。方法论文档见 [知识库审计手册](../工程化手册库/知识库审计手册/README.md)。
- 两份读书报告：[BBR 论文（技术方案 × 协议双框架）](reports/bbr-paper-reading-report.md) · [Kurose 第 8 版](reports/kurose-book-reading-report.md)。
- 收编成稿的独立复核实录：[audits/ingest-review-2026-12-13.md](audits/ingest-review-2026-12-13.md)——五问五章与两张桥接卡逐条回源复核的结论，及由此触发的本库勘误（含 Crossref 核验）。

## 七、工程账本与设计文档

| 文件 | 内容 |
|---|---|
| [PROGRESS.md](PROGRESS.md) | 工程账本：顶部为定格终态，其下为按阶段的全量日志（审计 → 主题层 → 实验层 → RFC 层 → 前沿层） |
| [DECISIONS.md](DECISIONS.md) | D1–D23 决策记录（是什么 / 为什么 / 否决了什么） |
| [docs/superpowers/](docs/superpowers/specs/) | 知识库工程的设计文档：主题层设计 · RFC 解析层设计 · Python 实验层设计 + 三份实施计划 |

## 八、学习路径

- **路径 A · 后端 / 基础设施工程师**：09 APUE → 07 UNP1 → 04 卷 1（排错必背的协议行为）→ 11 Linux 高性能服务器 → 选修 08 UNP2、10 TAOUP。
- **路径 B · 网络方向系统学习**：02 Kurose（或 01 Tanenbaum）→ 04 卷 1 → 06 卷 3 → 03 Peterson → 05 卷 2 → 12 零信任 + 13 网络自动化。
- **路径 C · 研究者 / 协议设计**：03 Peterson（端到端论证、软状态、沙漏）→ 01+02 交叉 → RFC 层（先读补丁考古）→ frontier/papers → 14 Lightning、15 体系结构。

**速查定位**：排错一个 TCP 问题 → [T1](knowledge/topics/T1-tcp-connection-management.md)；写一个并发服务器 → [T3](knowledge/topics/T3-io-models-and-concurrent-servers.md)；拥塞 / 吞吐问题 → [T2](knowledge/topics/T2-congestion-control-and-performance.md)；选型 IPC → 书 08；理解安全架构 → [T5](knowledge/topics/T5-network-security.md)；自动化网络设备 → [T6](knowledge/topics/T6-network-automation.md)；性能直觉校准 → [T8](knowledge/topics/T8-hardware-network-intersection.md)（延迟数量级表）。

## 九、CS 名校课程整合模块

> 用 **mini-TCP 项目**理解可靠传输，用**路由协议**理解数据包的旅程。核心：自己造一遍 TCP + 理解 OSPF/BGP，打通「传输层 + 网络层」。

| 来源 | 教什么 | 核心问题 |
|---|---|---|
| Stanford CS144 | 自己实现一个 TCP（5 个 milestone） | 如何在不可靠 IP 上造可靠字节流？ |
| Berkeley CS162 | 网络栈如何融入操作系统 | socket → 内核 → 网卡整条链怎么走？ |
| 路由（OSPF/BGP） | 数据包如何找到路 | 域内 Dijkstra vs 域间路径矢量 |

| 文件 | 主题 | 核心机制 | 可跑演示 |
|---|---|---|---|
| [`mini_tcp.py`](mini_tcp.py) | TCP 实现（CS144 风格） | 字节流重组 / 三次握手 / 累积 ACK 重传 / AIMD 拥塞控制 | 注入丢包观察重传 |
| [`routing.py`](routing.py) | 路由协议（OSPF + BGP） | 链路状态 Dijkstra / 路径矢量 AS_PATH | 6 路由器拓扑 + 5 AS 传播 |

零依赖，纯标准库：`python mini_tcp.py` 后 `python routing.py`；改 `LossyChannel(loss_indices={...})` 注入不同丢包，观察重传与拥塞控制行为变化。

**三个必懂的反直觉点**

1. **TCP 序列号是字节偏移，不是包编号**——`seq=1003` 指本段数据从字节流第 1003 字节开始。
2. **绕路可能更近**——链路状态里直连代价 4，绕道 1+2=3 反而更便宜；人眼容易看错，Dijkstra 不会。
3. **BGP 不一定走最短路**——域间路由靠**策略**（AS_PATH / LOCAL_PREF），可能故意走长路。

| 想深入 | 去这里 |
|---|---|
| TCP 状态机 / 重传 / RTO 的原理与排错 | [T1 主题](knowledge/topics/T1-tcp-connection-management.md) · [36 个协议实验](labs/py/README.md) · [讲透计算机网络](../讲透宇宙/01-学/讲透计算机科学技术/讲透计算机系统结构/讲透计算机网络/README.md) |
| 真实抓包与七层追踪实战 | [讲透计算机网络-七层追踪实战](../讲透宇宙/01-学/讲透计算机网络-七层追踪实战/README.md) |
| Dijkstra 算法本身 | [`../algorithms/algo_integration.py`](../algorithms/algo_integration.py) |
| 数据库的 MVCC / 事务（与 TCP 可靠传输思想相通） | [`../database-systems/db_integration.py`](../database-systems/db_integration.py) |
| 各校完整网络课程 | [`../top-cs-projects/`](../top-cs-projects/CS学习规划-课程地图.md) · [csdiy 桥](../code领域/01-学习路线/csdiy/bridge/计算机网络.md) |

## 十、收编说明（2026-12-13）

| 内容 | 处置 |
|---|---|
| 知识本体（书 / 主题 / 前沿 / RFC / 实验 / 审计 / 报告 / 工具 / 设计文档） | **全量入本目录**，目录间相对链接保持原布局；源仓 898 个跟踪文件逐一对账（blob 级） |
| 语料本体（RFC 全量 9847 篇 + 顶会 PDF 1751 篇，约 7 GB） | **不入库**（版权与体积红线）；收编时留本地，**2026-12-14 按用户裁决删除**——需要时按 [corpus/README.md](corpus/README.md) 重新采集；笔记中的 `data/...` 指针按语料库根解析 |
| 语料元数据（精选 1000 的打分与引用数、下载台账） | 入 [corpus/](corpus/README.md) |
| 未发表的研究子项目（手稿与实验结果） | **不入公开仓**，留本地 `network-private/` |
| 源仓全史 | `git bundle` 备份于本地 `network-private/` |

设计文档：[2026-12-13 network 完整收编](../docs/superpowers/specs/2026-12-13-network完整收编-design.md)。

## 十一、维护约定

- 书籍笔记编号 01–15；主题文件统一双区 9 节；实验文件统一 8 节；RFC 解析统一七节。新增书籍 / 主题 / RFC 解析时沿用各自模板并更新对应索引（本页、[TOPICS.md](knowledge/TOPICS.md)、[RFC 层 README](knowledge/rfc/README.md)）。
- **完成判定外部化**：改动知识内容后至少重跑 `python labs/py/run_all.py` 与 `python tools/rfc/verify_analysis.py`（均须 exit 0）；改动文档后跑仓库根的 `.research/linkcheck.py network-systems`。
- 规模数字一律实测后再写（本页数字口径：文件数与汉字数均为 2026-12-13 脚本统计）。
