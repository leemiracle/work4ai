# 审计报告：04-tcpip-vol1-protocols.md（TCP/IP Illustrated Vol.1, 2nd, Fall & Stevens）

- 审计角色：独立事实审计员（与笔记作者分离，不读原书 PDF，以领域知识为基准；RFC 6298/1122 关键数值已用 rfc-editor.org 原文核验）
- 审计日期：2026-09-23
- 审计对象：`C:\workspace\network\knowledge\books\04-tcpip-vol1-protocols.md`（201 行）

## 统计

| 维度 | 数量 |
|---|---|
| 知识性断言核查 | 约 190 条（重点区域 12 项全覆盖） |
| ❌ 事实错误 | 3 条 |
| ⚠️ 存疑/不精确 | 4 条 |
| 💡 补充建议 | 3 条 |
| [nn] 书号引用 | 全文无 `[nn]` 引用（唯一 `\[\d+\]` 匹配是 tcpdump 表达式 `tcp[13]`），维度④ N/A |
| 结构六要素 | 5/6（缺"与其他书目的关联"节，见末节） |

重点区域核验结论（正确，无需改）：TIME_WAIT=2MSL 两个理由与 MSL 取值（30s/2min 平台值）均正确；SACK/DSACK 语义与 3–4 块上限正确；以太网帧字段、64 字节最小帧推导、802.1Q 1522 均正确；IP 分片重组定时器（Linux 30s vs RFC 1122 60–120s）写法正确；DHCP DORA/T1=0.5/T2=0.875/中继 giaddr/DHCPv6 546-547 全对；ICMPv6 类型码（1/2/3/4、128/129、133–137、130–132/143）全对；IPv6 扩展首部链与 ND 职责、源端分片正确；拥塞控制四代算法（Tahoe/Reno/NewReno/SACK、CUBIC 特性、Mathis 公式）正确；keepalive 2h/75s/9 次正确；18 章章号映射全部与 2nd ed 实际目录一致。

## ❌错误

### E1. [V] 首次 RTT 测量的 RTO 写成 2R'，应为 3R'（第 118 行）

原文（笔记自标"标准方法（Jacobson/Karels，RFC 6298）"）："首次测量 RTO=2R'（2×无平滑）"。RFC 6298 §2.2 原文（已核验 rfc-editor.org）：首次测量时 `SRTT <- R；RTTVAR <- R/2；RTO <- SRTT + max(G, K·RTTVAR)`，其中 **K=4**，故 RTO = R' + 4×(R'/2) = **3R'**。"2R'" 是 Jacobson 1988 原始论文（RTO = SRTT + 2D）的口径，不是笔记所引 RFC 6298 的值。排错时按 2R' 估算首超时会低估。

### E2. [V] tcpdump 分片过滤器注释错误：`ip[6:2] & 0x3fff != 0` 匹配的是"全部分片"，不是"非首片"（第 175 行）

0x3fff 掩码同时覆盖 MF 位（0x2000）与 13 位片偏移，因此首片（MF=1、offset=0）也会命中。要匹配非首片应排除 MF 位，用 `ip[6:2] & 0x1fff != 0`（仅片偏移字段）。过滤器本身合法，注释语义错——排错时按注释理解会误判"命中的都是后续片"。

### E3. [V] ICMPv4 目的不可达 "13/14=过滤"：code 14 不是过滤（第 66 行）

code 13 = Communication Administratively Prohibited（管理性过滤），code 14 = **Host Precedence Violation**（主机优先级违例），code 15 = Precedence Cutoff in Effect。把 14 归为"过滤"是错的；且与第 181 行排错节"admin prohibited（code 13）"自相矛盾（叠加维度③）。

## ⚠️存疑

### S1. [R] 延迟 ACK 把 BSD/Windows 平台值 200ms 写成普遍上限（第 130–131、184 行）

"典型 ≤200ms"尚可，但"写-写-读……会被延迟最多 200ms"与排错节"成对的 200ms 延迟"把 200ms 当成了协议上限。RFC 1122 §4.2.3.2 原文（已核验）：延迟 ACK "MUST be less than **0.5 seconds**"，且满尺寸段流中"至少每 2 段 1 个 ACK"。实际平台：Linux 约 40ms（TCP_DELACK_MIN）、老 BSD 自适应约 50–200ms、Windows 200ms。200ms 是平台典型值非规范值，宜加限定（另见补充 B3 第 2 条无关，属 S1 范畴的"每 2 段"规则未提）。

### S2. [R] persist 探测定时器数值不可靠，且行内自带未解决的问号（第 133 行）

原文："指数退避至 5 分钟上限，典型 1,1,2,4…**分钟？**Linux 5–6 次至 60s 间隔"。三处问题：① 行内问号说明作者未定稿即入库（笔记作为"排错事实源头"不应带未决标注）；② "1,1,2,4…分钟"量级可疑——探测起点是秒级，Linux 首次探测延迟约 5s（TCP_RESOURCE_PROBE_INTERVAL）；③ Linux 探测间隔上限为 TCP_RTO_MAX=120s，"60s 间隔上限"与"5 分钟上限"均未证实出处。"永不放弃"的定性正确。

### S3. [R] ARP 缓存时间表述平台值混杂、无归属（第 38 行）

"典型完整条目约 20 分钟–数分钟"是老 BSD 值（书 1st/2nd ed 的描述对象）；现代 Linux 为 base_reachable_time 默认约 30s（随机化），Windows 数十秒量级，与"20 分钟"差一个数量级。"每 20s 左右若仍被使用则保留"无明确出处（疑与 Linux 垃圾回收机制混淆）。方向对，但作为排错事实源应标注平台。

### S4. [R] TCP flags 写"9"位却只枚举 8 个，漏 NS（第 97 行）

"flags(9：CWR/ECE/URG/ACK/PSH/RST/SYN/FIN）"——9 位扩展标志字段包含 **NS**（Nonce Sum，RFC 3540），枚举缺 NS 导致位数与清单不符（RFC 793 原生 6 个 + NS/CWR/ECE = 9）。

## 💡补充

### B1. [R] SYN 队列/全连接队列满的平台行为差异（对应审计重点，笔记仅有 SYN Cookie 一句）

建议补：Linux 半连接（SYN）队列满时——`tcp_syncookies=1`（默认）用 cookie 回 SYN-ACK 不占内存；`=0` 静默丢弃新 SYN（客户端重传）；全连接（accept）队列满时默认丢弃入队 ACK（客户端表现 SYN 重传后连上或超时），`tcp_abort_on_overflow=1` 则回 RST（表现为 connection refused）。BSD 系传统行为是静默丢弃。SYN cookie 的历史代价：部分 TCP 选项（WS/TS/SACK）无法在握手期协商。这是"connect 失败排错"分叉判断的关键事实。

### B2. [R] NAT/STUN/TURN 内容近缺（第 7 章对应块，笔记仅目录级两处提及）

作为审计重点区域但几乎未提炼。建议至少补：NAT 映射四类型（全锥/受限锥/端口受限锥/对称）与打洞可行性；STUN 绑定响应发现公网映射（RFC 3489→5389/8489）；TURN 中继分配（打洞失败兜底，代价带宽）；ICE 候选收集+连通性检查的协商框架。排错场景：对称 NAT 双侧打洞必败。

### B3. [R] RST 触发条件枚举补全（第 107 行）

笔记枚举了"不存在端口的 SYN（回 RST+ACK）"、SO_LINGER abort、窗口外/未知连接段三组，可补：到达无监听端口的**非 SYN 段**同样回 RST（此时 RST 不带 ACK 确认位，seq 取入侵段 ack）；TIME_WAIT 收到新 SYN/旧数据段回 RST（与 TWA 条目呼应）；防火墙 REJECT 也产生 RST（与第 183 行排错语义闭环）。

## 结构与引用检查

- **[nn] 书号引用（维度④）**：全文 grep `\[[0-9]{1,2}\]` 仅命中 tcpdump 代码块中的 `tcp[13]`，无任何书号引用 → 无 01–15 越界问题，N/A。
- **结构六要素（维度⑤）**：5/6——① 书籍元信息 ✓ ② 全书结构脉络（六大块，1–18 章无遗漏）✓ ③ 核心知识提炼（14 小节）✓ ④ 抓包与排错要点（对应"经典陷阱速查"位）✓ ⑤ **与其他书目的关联：缺失**（兄弟笔记 07-unp-vol1 有"## 与其他书目的关联"节；本篇应至少关联 [07] UNP 套接字层、[05] Vol2 内核实现、[06] Vol3 TCP 事务）⑥ 推荐精读章节 ✓。
- **章节号核对**：推荐精读的 13/14/15/16/5/3–4/11/6–7/8/9/12/17/18 与 2nd ed 实际章节一一对应，全部正确；"每章 Attacks 小节"的 2nd ed 编排特征描述正确。
- **小笔误/悬空引用**（不影响主体知识）：第 88 行 "4=_notify" 应为 "4=NOTIFY"；第 120 行 "RFC 69 Draft" 是残缺引用（无对应 RFC，疑为 RFC 6298 或某 Internet-Draft 的截断），应写明或删除；第 133 行行内问号见 S2；第 1 行 H1 为"书籍元信息"而非书名（兄弟笔记以书名为 H1）。
