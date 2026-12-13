# T1 · TCP 连接管理与可靠性

> 一句话定位：在不可靠的 IP 之上建立"两端共享状态的可靠字节流"——连接的建立、维护、终止与复位，是所有排错工作的第一现场。｜主要来源：[04][07]｜次要：[01][02][05][11]｜前置：无（本主题是知识库的入口主题之一）｜配套实验：[labs/T1-tcp-labs.md](../../labs/T1-tcp-labs.md)

## A 区 · 体系叙述（理解用）

### A1 概念阶梯

从问题出发，每一级都在回答上一级暴露的缺陷：

1. **问题**：IP 尽力而为——会丢、会乱、会重复。要在这上面提供"可靠字节流"，两端必须**预先共享一组状态**（初始序号、窗口、参数）。这份共享状态的创建/同步/销毁，就是"连接管理"的全部 [04]。
2. **为什么需要握手**：不是"建立链路"（电路思维的历史残留），而是**同步初始序号（ISN）与协商选项**（MSS、窗口缩放、SACK、时间戳）——因为可靠传输依赖序号，而序号的起点不能假设 [04]。
3. **为什么三次够、两次不够**：两次（SYN→SYN/ACK 即完成）无法让服务端确认"自己发的序号对方收到了"；更致命的是**历史重复 SYN**（网络中滞留的旧连接请求）会让服务端单方面建立无效连接、白白分配资源 [04]。
4. **状态机是全图**：TCP 的一切行为都可以在 11+ 状态的有限状态机上定位（LISTEN/SYN_SENT/SYN_RCVD/ESTABLISHED/FIN_WAIT_1/FIN_WAIT_2/CLOSE_WAIT/LAST_ACK/CLOSING/TIME_WAIT/CLOSED）[04]。排错的第一步永远是问："此刻两端各处于什么状态？"
5. **挥手为什么要四次**：TCP 全双工，两个方向独立关闭。一方发 FIN 只表示"我不再发"，还能继续收（半关闭）——所以 FIN/ACK 交叉往复 [04]。
6. **TIME_WAIT**：主动关闭方在收到对方 FIN、发出最后 ACK 后，还要等 2MSL 才真正关闭。这是整个协议里被误解最多的状态（见 A2）。
7. **RST**：连接的"急杀"通道——不做优雅终止、丢弃排队数据、对端 read 立即 ECONNRESET [04][07]。
8. **连接的可靠性根基**（衔接 T2）：字节流分节 + 序号/确认 + 重传 + 窗口。教材用停等→GBN→SR 的阶梯从零推导这些机制为什么缺一不可 [01][02]；TCP 实际是"累计确认（GBN 式）+ 接收端缓存失序分节（SR 式）"的混合体 [04]。
9. **连接的内核化身**：4.4BSD 里一条连接 = socket → inpcb（四元组+端口哈希）→ tcpcb（全部状态变量与定时器数组）三层嵌套 [05]。"连接 = 状态"不是抽象，是三张结构体。
10. **连接的保活**：网络静默不等于连接健康——keepalive 探测与应用层心跳解决"半开连接"检测 [04][07]。

### A2 原理深化

**握手的报文级细节** [04]：
- SYN 携带客户端 ISN + 选项（MSS、WS 因子、SACK-permitted、TS）；SYN-ACK 携带服务器端 ISN 与其选项；第三个 ACK 确认服务器 ISN（该 ACK 本身不消耗序号），**可以捎带应用数据**。SYN 与 FIN 各消耗一个序号，纯 ACK 不消耗。
- ISN 随机化的原因不是协议需要，而是**安全**：可预测的 ISN 允许攻击者伪造序号注入数据（序号预测攻击）[04]。
- **同时打开/同时关闭**是状态机的两条边角路径（双方同时 SYN → 都进 SYN_RCVD；双方同时 FIN → CLOSING）——少见但真实存在，画状态机时不可省 [04]。

**SYN 队列与 accept 的真实时序** [04][05][07]：
- 内核维护两条队列：未完成连接队列（收到 SYN、握手进行中）与已完成连接队列（收到最后 ACK）[05]：4.4BSD 中即 so_q0/so_q，由 sonewconn 挂接。
- `listen(backlog)` 历史上是两条队列之和的**提示值**（不同实现解释不同）[07]。
- **accept 不是三次握手的参与者**：握手完全由内核完成，accept 只是从已完成队列取一个连接 [07]。这条时序是理解"连接已建立但服务器还没 accept"现象（客户端 connect 成功、发数据成功、服务器却毫无反应）的钥匙。
- 未完成队列满时，新 SYN **被丢弃**（不是拒绝）——客户端表现为 SYN 超时重传 [04]。〔延伸〕Linux 现代行为：`tcp_syncookies=1`（默认）时可合成无状态握手扛过 SYN 洪水，队列满不再必然丢 SYN。
- 同时打开、SYN 洪水（半连接攻击）都是围绕这两条队列展开的现象 [04]。

**挥手与 TIME_WAIT 的完整逻辑** [04][07]：
- 收到 FIN 的一端内核立即 ACK，进入 CLOSE_WAIT——**这个状态停在"等应用调 close"**；应用 close 后发自己的 FIN，进 LAST_ACK。
- TIME_WAIT = 2×MSL（MSL=报文最大生存时间；实现取值 30s–2min 不等，故 TIME_WAIT 实际 60s–4min）。**存在两个理由**：①可靠地终止连接——最后一个 ACK 丢失时，能在对端重传 FIN 时**重发 ACK**（注意：重发的是 ACK，不是 FIN+ACK）[07 修正]；②让本连接的四元组旧重复报文在网络中自然消亡，防止污染随后复用同一四元组的新连接 [04]。
- 半关闭（shutdown(SHUT_WR) 后仍可读）与 FIN_WAIT_2：若对端永不关闭，FIN_WAIT_2 会永久滞留——4.4BSD 起实现通常加空闲超时 [05]：FIN_WAIT_2 空闲超时与 TIME_WAIT 共用 TCPT_2MSL 定时器。
- **两军问题划定了理论边界**：即使在完全可靠的信道上，也不存在"双方都确信对方已正确关闭"的完美释放协议——只能最佳努力 [01]。TCP 的选择是让主动方单方面多担 2MSL。

**RST 的语义与触发** [04][07][11]：
- RST 表示"连接不存在"或"异常终止"。典型触发：①访问未监听/已关闭的端口；②`SO_LINGER` 设 l_onoff=1、l_linger=0 后 close（abortive 关闭）；③向对端**已完全关闭**的连接发送数据（对端回 RST；注意对端仅 shutdown(SHUT_WR) 半关闭时不触发）[11 修正]；④异常终止（abort）；⑤中间设备强制清连接（防火墙 idle 超时、NAPT 表项老化）[04]。
- 收到 RST：排队数据全部丢弃；阻塞 read 返回 ECONNRESET；**继续 write 触发 SIGPIPE**（默认终止进程——服务器必 `signal(SIGPIPE, SIG_IGN)`）[07]。

**窗口管理与死锁防护** [04][05]：
- 接收方通告窗口为 0 后，发送方启动 **persist 定时器**，周期性发 1 字节零窗口探测，防止"接收方窗口恢复的通知丢失→双方互等"的死锁 [04]；4.4BSD 中 persist 与重传/keepalive/2MSL 同属 t_timer[] 慢速定时器组 [05]。
- 延迟 ACK：接收方延迟发送 ACK 以等待捎带/合并——Linux 典型 ~40ms，RFC 1122 上限 0.5s，BSD 系常见 ~200ms [04][TOPICS 修正]。
- Nagle：有未确认小数据在途时，后续小数据缓存（4.4BSD 实现中 `idle` 是布尔量：snd_max==snd_una 即无在途数据，**idle 恰是允许立即发小段的条件**；延迟条件="非 idle + 待发 < MSS + 非强制"）[05 修正]。与延迟 ACK 组合在"写-写-读"模式上互等，产生 40ms 级停顿——交互协议必设 TCP_NODELAY [04][07]。

**内核实现的连接全景** [05]（[1995·4.4BSD]）：
- 连接查找：inpcb 双哈希（本地端口表 + 四元组表），入站分节 O(1) 定位连接 [05]。
- 定时器组：每连接 t_timer[] 数组——慢速 4 项（重传、persist、keepalive、2MSL/FIN_WAIT_2）由 500ms 全局 tick 轮询，+1 项延迟确认由 200ms fasttimo 驱动；对比现代每连接高精度定时器（Linux 内建 RTO/delack 定时器是同一语义的继承）[05]。
- tcp_input（1100 行）：头部预测快路径（下一序号+纯 ACK 或顺序数据，~90% 命中）→ 慢路径完整状态机 [05]。这一设计直接启发 Linux fast path/slow path 双路径。

### A3 跨书视角差

同一主题在五本书里是五个互补的切面——这是跨书阅读收益最大的主题：

- **TIME_WAIT 三视角**（复习三角之一）：[04] 给协议理由（2MSL 的因果推导）；[07] 给 API 对策（SO_REUSEADDR 让重启的服务器立刻绑定处于 TIME_WAIT 的端口）；[11] 给实战姿势（高并发服务器应**让对端先关闭**、`tcp_tw_reuse` 仅对主动发起方生效、`tcp_tw_recycle` 已于内核 4.12 移除[2013 书中尚存在，2024 已变]）。
- **握手：教材推导 vs API 时序 vs 内核实现**：[02] 用 rdt1.0→3.0 的阶梯先证明"校验+序号+ACK+重传缺一不可"，把握手理解为"端点状态的同步问题"；[01] 的两军问题给理论极限（完美释放不可能）；[07] 精确划定 connect/accept 与握手的时序边界（accept 非参与者）；[05] 展示 so_q0/so_q 双队列如何让"内核完成握手、用户态取货"成为可能。
- **RST：协议枚举 → API 后果 → 排错口径**：[04] 枚举触发条件与 Attacks 面；[07] 给 API 后果（ECONNRESET/SIGPIPE、SO_LINGER 的 abortive 语义）；[11] 给中文世界的排错口诀（三种典型场景 + 服务器必忽略 SIGPIPE）。
- **可靠性的根基分歧——GBN 还是 SR**：[01] 的滑动窗口阶梯（1-bit→GBN→SR，窗口与序号空间的约束推导）解释了为什么 TCP 的设计是混合体；[02] 的 rdt 序列用"逐步引入机制应对逐步暴露的故障模型"教学法，与 [01] 的"效率驱动"（1/(1+2a) 定量）互为补充——前者讲必要性，后者讲效率代价。
- **实现史解释 API 怪癖**：[07] 大量"Berkeley-derived 实现的坑"（非阻塞 connect 期间 EALREADY、select 满队列方言差异）只有在 [05] 展示的 4.4BSD 代码结构里才能找到根源——方言差异不是设计，是历史实现的化石。

### A4 工程细节与边界条件

**年代双层标注**——[1994/2011·04] 的协议行为多数仍有效，但周边工程已演进：

- **SYN 洪水与 syncookies**：[04·2nd 2011] 时代队列满=丢 SYN；〔延伸〕[2024·Linux] `tcp_syncookies=1` 默认开启，抗半连接洪水（代价：部分选项不协商）。
- **TIME_WAIT 治理演进**：[2013·游双] 建议勿盲目改 `tcp_tw_reuse/recycle`；〔延伸〕[2024] `tcp_tw_recycle` 已于内核 4.12（2017）**移除**（NAT 下行为损坏），`tcp_tw_reuse` 仅对 connect 侧（主动发起方）生效且依赖 timestamps（默认开）。临时端口范围 `ip_local_port_range`（默认约 28232–65535）才是客户端侧的真正约束。
- **窗口缩放与缓冲**：SO_RCVBUF 必须在**连接建立前**设置才能影响窗口通告（WS 因子在 SYN 中协商）；〔延伸〕[2024·Linux] `tcp_moderate_rcv_buffer` 自动调优下，手动设置反而可能封顶（需同时调 `tcp_rmem` 上限）。
- **keepalive 参数**：默认 2h（`tcp_keepalive_time=7200`）+ 探测间隔 75s×9 次 [04][07]——生产环境等价于不可用，**应用层心跳是正解**（间隔要短于中间设备的 idle 超时，典型 NAT/防火墙 5–15min）[07][11]。
- **MSL 的实践值**：RFC 793 建议 2min；实现普遍 30s（Linux）至 2min 不等 [04]。"TIME_WAIT=2MSL=60s（Linux）"是排错时的默认直觉。
- **accept 队列的现代观测**：`ss -lnt` 的 Recv-Q/Send-Q（LISTEN 套接字上分别=已完成队列当前长度/backlog 上限）；`netstat -s | grep -i "SYNs to LISTEN"` 计数器是队列溢出的直接证据。〔延伸〕
- **SO_REUSEPORT**（Linux 3.9+）：多个套接字绑定同一端口由内核做连接级负载均衡——nginx 多 worker 的现代形态 [07 补充标注为延伸]。
- **平台差异清单**：延迟 ACK 时长（Linux ~40ms / BSD ~200ms）、MSL、backlog 解释、非阻塞 connect 的方言行为——跨平台代码与排错都要先问"哪个栈"。

## B 区 · 速查（查阅用）

### B1 考点级事实表

| # | 事实 | 来源 |
|---|---|---|
| 1 | SYN/FIN 各消耗一个序号；纯 ACK 不消耗 | [04] |
| 2 | TIME_WAIT=2MSL；两个理由：旧重复报文消亡 + 最后 ACK 丢失时可重发（重发的是 **ACK**，响应对方重传的 FIN） | [04][07] |
| 3 | SYN 队列满时 SYN 被**丢弃**（非拒绝），客户端超时重传；Linux syncookies 默认改变此行为 | [04][延伸] |
| 4 | accept 不是三次握手参与者；握手由内核在双队列中完成 | [07][05] |
| 5 | RST 丢弃排队数据（abortive）；read→ECONNRESET，write→SIGPIPE（默认杀进程） | [04][07] |
| 6 | RST 典型五源：未监听端口 / SO_LINGER=0 close / 向已完全关闭连接写数据 / abort / 中间设备清除 | [04][11] |
| 7 | Nagle+延迟 ACK 在写-写-读模式互等 → 停顿（Linux 典型 ~40ms；RFC 1122 上限 0.5s）——设 TCP_NODELAY | [04][07] |
| 8 | 零窗口时发送方 persist 定时器发 1 字节探测（防互等死锁） | [04] |
| 9 | keepalive 默认 2h+75s×9——生产必用应用层心跳 | [04][07] |
| 10 | SO_REUSEADDR：重启绑定 TIME_WAIT 端口（TCP 服务器事实标准）；SO_REUSEPORT（Linux 3.9+）：同端口多进程负载均衡 | [07][延伸] |
| 11 | SO_RCVBUF 须在建立前设置（影响 WS 窗口通告协商）；SO_SNDBUF 时机不影响 | [07] |
| 12 | 非阻塞 connect：EINPROGRESS → 可写**不代表成功** → 必须 getsockopt(SOL_SOCKET, SO_ERROR) | [07] |
| 13 | connect 失败语义：ECONNREFUSED=收到 RST（无监听）；ETIMEDOUT=SYN 无应答；EHOSTUNREACH=路由/ICMP | [07] |
| 14 | EINTR：慢系统调用被信号打断须显式重试（勿依赖 SA_RESTART） | [07] |
| 15 | CLOSE_WAIT 堆积=应用收到 FIN 后没调 close（代码 bug）；TIME_WAIT 堆积=主动关闭过多 | [11] |
| 16 | TCP 是"累计确认（GBN 式）+ 接收缓存失序（SR 式）"混合；SR 发送窗口 ≤ (序号空间)/2 | [01][04] |
| 17 | 停等信道利用率 1/(1+2a)（a=传播/传输比）；GBN 需序号空间 N+1 | [01] |
| 18 | 两军问题：即使可靠信道也无完美释放协议——TIME_WAIT 是"主动方多担"的工程取舍 | [01] |
| 19 | 4.4BSD 每连接定时器 4+1：重传/persist/keepalive/2MSL（500ms 慢速轮询）+ 延迟确认（200ms） | [05][1995] |
| 20 | `tcp_tw_recycle` 已移除（4.12）；`tcp_tw_reuse` 仅主动方+需 timestamps | [11 修正][延伸] |

### B2 排错决策路径

**症状：连接建立失败**
```
connect 立即 ECONNREFUSED ──→ 对端无监听 / 防火墙 REJECT（收到 RST）→ 查对端 ss -lnt、监听地址（127.0.0.1 vs 0.0.0.0）
connect 超时（ETIMEDOUT，~2min）──→ SYN 无应答：丢包 / 防火墙 DROP / 队列满 →
  ├─ 对端 netstat -s | grep -i "SYNs to LISTEN"（队列溢出计数↑？）→ 加 backlog / 查 SYN 洪水
  ├─ 路径上 tcpdump 看有无 SYN / SYN-ACK / 重传（客户端 SYN 1s→2s→4s 指数退避）
  └─ 中间设备 idle/会话表策略
连接成功但对端无响应 ──→ "已建立未 accept"：握手完成在内核、应用未取 → 查 accept 循环/线程池打满
```

**症状：建立后卡死/无数据**
```
ss -ti 看 window ──→ 接收窗口 0：对端应用不读（缓冲满）→ 对端查 CLOSE_WAIT/应用阻塞
发送侧持续 1 字节探测（persist）──→ 确认零窗口死锁侧在对端
读超时静默 ──→ 半开连接（对端崩溃/网络单通）→ keepalive/心跳本就不该缺
```

**症状：连接被重置（ECONNRESET/SIGPIPE）**
```
按 RST 五源定位：①对端监听消失（服务重启？）②对端 SO_LINGER=0 或 abort ③本端向已关闭连接写（对端已 close 而本端还在发——查应用生命周期）④中间设备 idle 超时（NAT/LB，查 idle 配置）⑤安全设备注入
证据手段：tcpdump 双端同时抓（RST 的 TTL 可判断注入源与真源的距离）
```

**症状：端口/TIME_WAIT 耗尽**
```
ss -tan state time-wait | wc -l ──→ 海量 TIME_WAIT=本端主动关闭过多 → 架构上让对端先关 / 长连接复用
bind: EADDRINUSE ──→ 重启时撞 TIME_WAIT → SO_REUSEADDR（必设）
客户端 connect: EADDRNOTAVAIL ──→ 临时端口耗尽 → 扩 ip_local_port_range / 降连接速率
```

### B3 横向对比表

| 维度 | FIN（优雅关闭） | RST（异常复位） |
|---|---|---|
| 数据保证 | 排队数据尽量送达 | 立即丢弃排队数据 |
| 对端感知 | read 返回 0（EOF） | read 返回 ECONNRESET |
| 触发方状态 | TIME_WAIT/CLOSE_WAIT 等正常路径 | 无 TIME_WAIT，直接销毁 |
| 生成方式 | close/shutdown 正常路径 | SO_LINGER=0、到已死连接写、abort、设备注入 |

| 选项 | 作用域 | 典型用途 | 误用 |
|---|---|---|---|
| SO_REUSEADDR | 本机同端口 | 重启绑定 TIME_WAIT 端口 | 以为是负载均衡 |
| SO_REUSEPORT | 多套接字同端口 | 多 worker 内核级均衡（Linux 3.9+） | 不加锁直接多 bind（旧内核） |
| SO_LINGER | close 行为 | 确保数据发出后关（l_linger>0）/ 立即 RST（=0） | 设 0 后抱怨数据丢失 |

| | close | shutdown(fd, how) |
|---|---|---|
| 粒度 | 整个描述符（引用计数归零才发 FIN） | 方向性（SHUT_WR/SHUT_RD/SHUT_RDWR） |
| 半关闭支持 | 否 | 是（SHUT_WR 后仍可读——FIN_WAIT_2 语义） |
| 多进程/多线程 | fork 后共享计数，close 只减引用 | 直接作用于套接字，影响所有共享者 |

| | TCP keepalive | 应用层心跳 |
|---|---|---|
| 默认周期 | 2h+75s×9 [04] | 自定（秒~分钟级） |
| 检测粒度 | 网络层连通 | 应用真实健康（进程死/死锁也测得出） |
| 中间设备 | 可能被 NAT 吞 | 走数据通道，与业务同命运 |
| 结论 | 不够用 [07] | 生产正解 [07][11] |

### B4 陷阱清单

1. **TIME_WAIT 期间重发的是 ACK**（响应对方重传的 FIN），不是"重发 FIN+ACK"——高频误记 [07 修正]。
2. **accept 与握手解耦**：客户端 connect 成功≠服务器应用已就绪；"连接成功但无响应"先查 accept 队列 [07][05]。
3. SYN 队列满的客户端表象是**超时**（不是拒绝）——别按"对端拒绝"排错方向走 [04]。
4. Nagle×延迟 ACK 死锁只咬"写-写-读"模式的小数据交互——设 TCP_NODELAY 前先确认不是模式问题 [04]。
5. 非阻塞 connect 的"可写"≠成功——必须 `getsockopt(SOL_SOCKET, SO_ERROR)` [07]。
6. select 报可读后连接可能已被客户端 RST——accept 返回 ECONNABORTED 应**忽略并重试** [07]。
7. 忘记 `signal(SIGPIPE, SIG_IGN)` 的服务器，第一个客户端异常断开就整进程退出 [07][11]。
8. SO_RCVBUF 在连接建立后才设置=对窗口通告无效（WS 已协商完）[07]。
9. CLOSE_WAIT 堆积是**应用 bug**（漏 close），调内核参数没用 [11]。
10. `tcp_tw_recycle` 在现代内核**不存在**（4.12 移除）；`tcp_tw_reuse` 只救主动发起方 [11 修正][延伸]。
11. `write` 返回值 < 请求量是正常的（缓冲满/信号），必须循环写满（writen）[07]。
12. 四次挥手的 FIN 也消耗一个序号——"最后的 ACK 没到"与"数据没到"在序号上是同一问题 [04]。
13. keepalive 的 2h 默认让"半开连接"在生产中几乎必然漏检——心跳是架构问题不是选项问题 [07][11]。

## 关联

**复习三角**：
1. TIME_WAIT 三角：[04]（协议为什么）+ [07]（API 怎么办）+ [11]（服务器重启实战）
2. 握手推导三角：[02]（rdt 必要性阶梯）+ [07]（connect/accept 时序）+ [05]（内核双队列实现）
3. 可靠性根基三角：[01]（停等→GBN→SR 定量推导）+ [02]（rdt1.0–3.0 故障模型教学法）+ [04]（TCP 的混合式现实）

**深读链接**：
- 协议事实全貌 → [../books/04-tcpip-vol1-protocols.md](../books/04-tcpip-vol1-protocols.md)（Ch.12–13 连接管理、Ch.17 keepalive）
- API 精确语义 → [../books/07-unp-vol1-sockets.md](../books/07-unp-vol1-sockets.md)（Ch.5–7、Ch.16）
- 内核实现 → [../books/05-tcpip-vol2-implementation.md](../books/05-tcpip-vol2-implementation.md)（Ch.22 inpcb、Ch.25–26 定时器与输出）
- 实战陷阱集 → [../books/11-linux-hp-server.md](../books/11-linux-hp-server.md)（Ch.3 TCP 协议要点、Ch.16 优化）

**主题间衔接**：连接上的数据可靠性与吞吐 → T2（拥塞控制与性能）；用这条连接写并发服务器 → T3（I/O 模型）。

**动手验证**：本主题全部考点配 6 个可运行实验 → [T1-tcp-labs.md](../../labs/T1-tcp-labs.md)（握手抓包、TIME_WAIT 实证、SO_REUSEADDR、Nagle×延迟 ACK 停顿测量、RST 三源复现、半开探测）。
