# 审计报告：07-unp-vol1-sockets.md（UNP Vol.1 3rd, Stevens/Fenner/Rudoff）

- 审计角色：独立事实审计员（与笔记作者分离，不读原书 PDF，以领域知识为基准）
- 审计日期：2026-09-23
- 审计对象：`C:\workspace\network\knowledge\books\07-unp-vol1-sockets.md`（129 行）

## 统计

| 维度 | 数量 |
|---|---|
| ❌ 事实错误 | 1 条 |
| ⚠️ 存疑/不精确 | 6 条 |
| 💡 补充建议 | 3 条 |
| [nn] 书号引用 | 全文无 [nn] 引用，维度④ N/A |
| 结构六要素 | 齐全，但"全书结构脉络"编号内部错乱（见末节） |

重点区域核验结论（均与书/POSIX 语义一致，[V]）：五 I/O 模型划分及"前四者同步、仅 aio 真异步"的 POSIX 定义精确；select 三集合就地改写为就绪集、返回后需 FD_ISSET 全遍历、FD_SETSIZE=1024 历史局限、Linux 改写 timeout 为剩余时间且不可重用、poll 无 1024 限制仍 O(n)；epoll/io_uring 与 SO_REUSEPORT 均已显式标注为"背景补充/第3版未及"（归属正确，未冒充书内容）；非阻塞 connect 流程（EINPROGRESS → select 可写 → 查 SO_ERROR，可写≠成功）语义正确（仅常量名错误，见 E1）；EINTR 显式重试优于依赖 SA_RESTART 的建议正确；SIGPIPE 默认终止进程 + `signal(SIGPIPE, SIG_IGN)` + EPIPE 正确；accept 返回前连接中止返回 ECONNABORTED 忽略重试正确；TIME_WAIT 两大存在理由基本正确；SO_REUSEADDR（重启绑定 TIME_WAIT 端口）与 SO_REUSEPORT（多进程同端口 LB）语义差正确；listen backlog = 未完成+已完成两队列之和、SYN 到达与 accept 无关正确；UDP connect 无握手、收益为异步错误回递/来源过滤/省路由查找（措辞见 W3）正确；双栈 ::ffff 映射 + IPV6_V6ONLY + AI_ADDRCONFIG 正确；daemon/inetd、keepalive 2 小时、Nagle+延迟 ACK 死锁、readn/writen、inet_addr 与 INADDR_NONE 歧义、ECONNREFUSED/ETIMEDOUT/EHOSTUNREACH 错误映射均正确。版本史正确（3e=2003 Fenner/Rudoff；1/2e 为 Stevens 独著——注意这与 09-apue 笔记的同类错误方向相反，本篇是对的）。章节锚点抽查一致：Ch.6 select/poll、Ch.7 套接字选项、Ch.9/11 名字解析两章、Ch.13 daemon/inetd、Ch.15–16 非阻塞、Ch.28–29 原始/链路层。

## ❌错误

### E1. [W] `getsockopt(SOL_ERROR)`：套接字层/选项名混构，API 不存在（第 82 行）

原文（加粗强调处）："**必须再用 getsockopt(SOL_ERROR) 查连接结果**"。

不存在 `SOL_ERROR` 这个常量。正确调用是 `getsockopt(sockfd, SOL_SOCKET, SO_ERROR, &error, &len)`——`SOL_SOCKET` 是套接字选项**层**（level），`SO_ERROR` 是该层下的**选项名**，作者把两者压缩成了一个不存在的符号。这正处在本笔记的核心命题（非阻塞 connect 完成判定"可写 + 查 SO_ERROR"）上，且被加粗标为必查要点，照抄即编译失败或误导。修为 `getsockopt(SOL_SOCKET, SO_ERROR)`。语义性结论（可写不代表成功、需查连接错误）本身正确。

## ⚠️存疑

### W1. [R] SO_SNDBUF 被并入"必须连接前设置才影响窗口通告"（第 48 行）

窗口通告是**接收方向**的事：窗口规模因子由 SO_RCVBUF 决定且须在连接建立（SYN 携带 Window Scale）之前设置——这半句对。但 SO_SNDBUF 是发送缓冲，不参与任何窗口通告协商，其设置时机不影响通告。两个选项并列共用一个括号说明属于半对半错。

### W2. [R] "保证最后一个 ACK 丢失时能重发 FIN+ACK"（第 33 行）

TIME_WAIT 一侧在收到对端重传的 FIN 时重发的是**对 FIN 的 ACK**，它自己不会再发 FIN（FIN 早已发出并确认）。"重发 FIN+ACK"读起来像本端要发一个 FIN+ACK 合并段，误导。这是 checklist 核心区（TIME_WAIT 语义）内的措辞级不精确。

### W3. [R] UDP connect 收益写成"内核可做负载均衡过滤"（第 42 行）

UNP 列的内核收益是**来源过滤**：connect 后内核只把来自所指定对端的数据报投递给该套接字，其余丢弃——与"负载均衡"无关。术语错乱（疑为"来源过滤"的误植），其余两条收益（异步错误回递、路由查一次）正确。

### W4. [R] "MSG_TRUNC 可查丢弃量"未标平台（第 41 行）

POSIX/UNP 语义中 `recvmsg` 的 `msg_flags` 里 `MSG_TRUNC` 只**指示发生了截断**，不返回丢弃字节数（多余数据静默丢弃是全部可见信息）。"查丢弃量"（recv 传入 MSG_TRUNC 标志返回真实数据报长度）是 Linux 私有扩展。作为不加限定的通用陈述不精确。

### W5. [R] "多线程同时 select 同一 fd 的未定义行为"（第 77 行）

POSIX 并未把"多线程对同一 fd 各自调用 select"定义为未定义行为：各线程用**各自的 fd_set 副本**调用是完全合法的（真实代价是惊群/唤醒归属，Ch.30 预派生模型讨论过）。真正危险的是两线程**共享同一个 fd_set** 被就地改写产生数据竞争——但那与 fd 是否同一无关。且此条列为"书中强调的可移植细节"，出处存疑。

### W6. [R] "PF_PACKET+SOCK_PACKET（Linux）"两代 API 混为一谈（第 96 行）

数据链路访问的 OS 归属（BPF=BSD、DLPI=SVR4、Linux）正确，但 Linux 侧把旧新两代写成并列或混称：`SOCK_PACKET` 是 2.0 时代旧式包套接字（UNP 3e 成书时使用的正是它），`PF_PACKET`（AF_PACKET + SOCK_RAW/SOCK_DGRAM）是 2.2+ 的现代等价物（libpcap 现用）。谱系表述不精确。

## 💡补充

1. [V] SO_LINGER 三种数值组合未展开（笔记只写了 RST 一种）：`l_onoff=0`（默认，close 立即返回，内核后台尝试送达剩余数据+FIN，优雅）；`l_onoff=1, l_linger>0`（close 阻塞至多 l_linger 秒等数据+FIN 被确认，超时返回 EWOULDBLOCK 且剩余数据被丢弃）；`l_onoff=1, l_linger=0`（立即 RST，弃数据，对端 ECONNRESET）。
2. [V] getsockname/getpeername 使用时机全篇缺席：connect 后用 getsockname 查内核选定的临时端口/外出地址（多宿主机源地址问题）；服务器 bind 通配地址时 getpeername 未必必要（accept 已给对端），但要得知**本地目的地址**须 getsockname（配合 IP_RECVDSTADDR/IPV6_PKTINFO）——UNP §4.10 典型场景。
3. [V] IPv6 兼容宏一笔带过：除 sockaddr_storage 容器外，双栈代码还依赖 `IN6_IS_ADDR_V4MAPPED`、`IN6_ARE_ADDR_EQUAL` 等测试宏判断映射地址（Ch.10/附录 D），可与现有 ::ffff 描述互补。

## 结构与引用检查

- **[nn] 书号引用（维度④）**：全文 grep 无任何 `[nn]` 引用 → 无 01–15 越界问题，N/A。本篇以章节号（Ch.x）为引用粒度，对单书笔记合理。
- **结构六要素（维度⑤）**：与兄弟笔记模板一致，六要素齐全——① 书籍元信息/定位（头部）② 全书结构脉络 ③ 核心知识提炼（12 小节）④ 经典工程陷阱（面试高频）⑤ 与其他书目的关联 ⑥ 推荐精读章节。合格。
- **内部矛盾（维度③）**："全书结构脉络"（第 13–18 行）声称"可分六大块"，实际列出 5 块且编号为 1、5、3、4、6——缺"2"，序号乱序，是显性的编号校对缺陷。
- **小笔误**：第 15 行"select/poll（第6版语境）"应为"第 6 章"；第 118 行"spd 实战"缩写悬空无解释；第 24 行"写法安全"疑为"类型安全"。均不影响知识正确性。
