# 审计报告：05-tcpip-vol2-implementation.md（TCP/IP Illustrated Vol.2, Wright & Stevens, 1995, 4.4BSD-Lite）

- 审计角色：独立事实审计员（与笔记作者分离，不读原书 PDF，以 4.4BSD-Lite/Net/3 领域知识为基准）
- 审计日期：2026-09-23
- 审计对象：`C:\workspace\network\knowledge\books\05-tcpip-vol2-implementation.md`（61 行）

## 统计

| 维度 | 数量 |
|---|---|
| 知识性断言核查 | 约 120 条（题设 9 个重点区域中 7 个有内容，2 个缺失，见 💡B2/B3） |
| ❌ 事实错误 | 2 条 |
| ⚠️ 存疑/不精确 | 4 条（其中 2 条叠加内部矛盾，维度③） |
| 💡 补充建议 | 3 条 |
| [nn] 书号引用 | 全文 0 个 `[nn]` 引用（grep `\[\d+\]` 无匹配）——不存在越界（01–15）问题，但关联维度缺失，见末节 |
| 结构六要素 | 4/6（缺"核心知识提炼"、"与其他书关联"两节；"代码阅读方法论"部分承担"独特视角"职能，见末节） |

重点区域核验结论（正确，无需改）：ifnet 职责与字段（if_name/if_unit/if_output/if_ioctl/if_start/ifqueue）、arpcom=ifnet+以太网私有字段的组合式继承、protosw 六函数指针与 pffindproto/pfslowtimo(500ms)/pffasttimo(200ms) 分工、inpcb 双哈希（本地端口表+四元组表）与 in_pcblookup、匿名端口从 1024 向上顺序分配（Net/3 著名行为，与 Linux 32768–60999 形成正确对照）、RTO 公式 srtt=7/8·srtt+1/8·rtt 与 rto=srtt+4·rttvar、t_rxtshift 上限 12、发送窗口 min(snd_wnd,snd_cwnd)、persist 1 字节探测、头部预测判定大意（下一序号+纯 ACK/顺序数据，双路径）、快重传/快恢复参数（3 个重复 ACK、ssthresh=min(snd_wnd,snd_cwnd)/2 下限 2×MSS、cwnd=ssthresh+3·MSS、期间每 dup ACK cwnd+=MSS——逐字符合 4.4BSD Reno）、超时后 ssthresh=win/2 且 cwnd=1×MSS、tcp_pulloutofband 函数名、so_q0（未完成）/so_q（完成）两队列与 sonewconn、线性期每 ACK 增量 MSS²/cwnd 主式、Reno 定性与现代 Linux 变量存活描述、sk_buff 对比的技术要点、pr_usrreq 大 switch。书号/元数据（ISBN 0-201-63354-X、1995、约 1174 页、32 章、RFC 1122 合规附录）均对。值得肯定：笔记没有把 syncache/SYN cookie 等现代机制安到 4.4BSD 头上（4.4BSD 无此机制）。

## ❌错误

### E1. [V] m_pullup 的"契约"表述错误：既非"60B+40B 固定保证"，MPFail 计数也不属于 4.4BSD（第 14 行）

原文："m_pullup 的对齐契约（保证首 mbuf 至少含 IP 头 60B + TCP 头 40B，否则丢包并 MPFail++）"。三处问题：

1. **[V] m_pullup 不做固定长度保证**。`m_pullup(m, len)` 只保证调用方请求的 len 字节连续地位于首 mbuf，各协议按实际需要调用：ipintr 先拉 `sizeof(struct ip)`（20B），再按 IP 头部长度（hlen，最大 60B）补拉；tcp_input 入口只拉 `sizeof(struct tcpiphdr)`（=40B，IP 基本头+TCP 基本头的叠加结构），需要 TCP 选项时才补拉 iphlen+off。不存在"无条件拉满 60+40"的代码路径。
2. **[V] "TCP 头 40B"上限数字错**。TCP 头最大 60B（20 固定+40 选项）；40B 恰是 tcpiphdr 的 sizeof，作者疑把两者混在一起。
3. **[R]** "MPFail++"（对应 mbstat.m_mpfail）是 FreeBSD 后期加进 m_pullup 失败路径的统计；4.4BSD-Lite 的 m_pullup 失败只返回 NULL，由各调用方计自己的协议统计（如 tcp_input 的 `tcps_rcvshort++`）。

### E2. [V] Nagle 判定方向写反，且引入不存在的 "idle > MSL" 比较（第 26 行）

原文："Nagle 算法 `if (idle > MSL && small) 延迟`"。4.4BSD tcp_output 中 `idle` 是布尔量（无未确认数据，snd_max == snd_una），不是可与 MSL 比较的时长。Nagle 的延迟条件是：**有**未确认数据（即非 idle）+ 本次待发数据 < MSS + 非强制发送（未置 TF_NODELAY、也非窗口受限下的最大可发段）；`idle`（无在途数据）恰恰是允许立即发小段的条件，笔记写成了它的反面。与 idle **时长**（t_idle）比较的是 keepalive、FIN_WAIT_2 空闲等定时器逻辑（tcp_timers/tcp_slowtimo 侧），与 Nagle 无关——作者疑把两条线混为一谈。这是题设重点区域（tcp_output 的 Nagle 判定）内的方向性错误。

## ⚠️存疑

### S1. [R] 定时器"4+1"分工与条目列举不一致（第 25 行）

原文："每连接 4+1 定时器数组 t_timer[]——重传、persist、keepalive、FIN_WAIT_2 与 2MSL，由全局 500ms tick（tcp_slowtimo）轮询驱动"。两点不精确：(1) **FIN_WAIT_2 空闲超时与 2MSL 是同一个定时器 TCPT_2MSL 的两种用途**，不是两个定时器——列举成五项后"4"就对不上，构成轻度的自相矛盾。(2) "+1"（TCPT_DELACK）由 **200ms 的 tcp_fasttimo** 驱动（经 pffasttimo 注册），不是文中一句话涵盖的 500ms tcp_slowtimo；慢速四项（REXMT/PERSIST/KEEP/2MSL）才归 tcp_slowtimo。建议拆开写清。

### S2. [R] 慢启动初始 cwnd 自相矛盾，线性期公式注解费解（第 26 行）

原文："snd_cwnd 初始 1×MSS（实为 2 段：cwnd += MSS）"——前半"1×MSS"与括号"实为 2 段"直接矛盾（维度③），且未解释机制。可自洽的写法：4.4BSD 在 MSS 确定后将 snd_cwnd 置为 1×MSS；由于完成三次握手的那次 ACK 也会走慢启动路径使 cwnd += MSS，紧随其后实际可连发 2 段——若作者指此应写明因果。另："每 ACK cwnd += MSS - old_cwnd/cwnd 型逼近"不是可计算的式子（正确的是每 ACK cwnd += MSS·MSS/cwnd，笔记主式已对，括号注解反而错）。

### S3. [R] mbuf 尺寸"128/256B"与 4.4BSD 不符，且与本笔记第 14 行自相矛盾（第 44 行）

4.4BSD-Lite 的 mbuf 统一为 128B（MSIZE=128，内部数据区 108B），256B 不是 4.4BSD 的设定（疑与簇大小 MCLBYTES=2048/1024 或其他系统混淆）。笔记第 14 行已正确写"m_hdr + 108 字节内部数据"，第 44 行又写"128/256B"，前后不一（维度③）。

### S4. [R] "两阶段 connect（先插四元组表、失败回滚）"无法对应到可核验的 4.4BSD 机制（第 22 行）

这是题设重点区域（inpcb/tcp 查找与隐式绑定）。4.4BSD connect 的实际序列是：PRU_CONNECT → in_pcbconnect →（未绑定则**隐式 in_pcbbind**：选临时端口、必要时 in_pcbladdr 选本地地址）→ in_pcblookup 查四元组唯一性 → 置 inp_faddr 并改挂连接哈希。"著名的两阶段 connect + 失败回滚"这一命名与回滚叙述在书中没有明确对应（若是作者对 in_pcbbind 端口冲突重试或 TCP soisconnecting→in_pcbconnect 顺序的转述，已失真）。建议改写为上述隐式绑定+唯一性检查的表述，或补出处页码。

## 💡补充

1. **[V] 半开连接资源模型（题设"SYN cache 与 accept 队列"重点的补全）**：建议显式注明 4.4BSD **没有** syncache/SYN cookie——每个收到 SYN 的半开连接都要 sonewconn 分配一个完整 socket 并挂 so_q0，backlog 打满后新 SYN 直接被丢；syncache 是 OpenBSD（约 1998）/FreeBSD 4.5（2002）以后的机制。笔记未错述，但补一句能阻断"现代行为回投射"的误读，并把 so_q0/so_q 与 backlog 的语义讲全。
2. **[V] mbuf 类型与 M_PKTHDR（题设重点，笔记缺失）**：mbuf 一节可补 m_type 的 MT_DATA/MT_HEADER 区分（供 mbstat 统计与分配策略）及 M_PKTHDR 标志——仅链首 mbuf 携带 pkthdr（报文总长 mh_len/pkt_len 与入接口指针，供接口层与 BPF 使用），这是"链式 mbuf 表示一个包"的关键设计，也是第 14 行 108B/MHLEN 差值的由来。
3. **[V] 接收窗口与 sbspace/SB_MAX（题设重点，笔记缺失）**：笔记只写了发送侧 min(snd_cwnd,snd_wnd)，未提接收窗口通告的来源：sb_hiwat − sbspace(sb)（sbreserve 受 SB_MAX 上限约束，sbspace 同时按 sb_cc/sb_mbcnt 双记账限制），即流控窗口与 socket 缓冲区占用的直接耦合——这是 Vol.2 第 15/26 章联动的重要机制，建议在"结构脉络"或新设的"核心知识提炼"节补上。

## 结构与引用检查

- **[nn] 引用（维度④）**：全文 0 个 `[nn]` 书号引用，不存在超出 01–15 范围的问题；但也意味着与其他笔记零互链（对比 04/07 号笔记正文均有关联节）。建议至少补 3 处天然互链：mbuf/sk_buff 对比 → [11-linux-hp-server]；socket 层与并发模型 → [07-unp-vol1]；TCP 协议行为侧 → [04-tcpip-vol1]。
- **结构六要素（维度⑤）**：按 README 统一模板（元信息→结构脉络→核心知识提炼→独特视角/工程陷阱→与其他书关联→推荐精读章节）核对为 **4/6**：①书籍元信息 ✓；②全书结构脉络 ✓；③核心知识提炼 ✗（知识点散落在章评里，无独立提炼节）；④独特视角/工程陷阱 △（"代码阅读方法论"+"现代意义"承担了独特视角，但无 4.4BSD 特有 bug/陷阱类内容，如著名的 sosend 小写残留、ARP 克隆路由的副作用等）；⑤与其他书关联 ✗（无该节、无 [nn]）；⑥推荐精读章节 ✓。
- **内部矛盾（维度③）汇总**：第 14 行 108B vs 第 44 行"128/256B"（S3）；第 26 行"1×MSS"vs"实为 2 段"（S2）；第 25 行"4+1"vs 慢定时器列举五项（S1）。
- **时代混淆（维度②）总体评价**：全笔记的 4.4BSD/现代区分意识良好（500ms 轮询 vs 每连接定时器、radix→FIB/RCU、AF_ROUTE→netlink、select→epoll 均标注了演进方向）；仅 E1 的 MPFail（FreeBSD 后期统计）和 S3 的"256B"两处把后世/他系统细节混入 4.4BSD；Nagle/E2 属纯机制错误而非时代混淆。
