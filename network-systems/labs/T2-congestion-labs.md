# T2 · 拥塞控制实验集

> 对应主题：[T2-congestion-control-and-performance.md](../knowledge/topics/T2-congestion-control-and-performance.md)（覆盖知识点指其 B1 表条目号）。环境准备见 [README.md](README.md)。netem 实验需 root 且内核带 sch_netem——WSL2 预检若报 NOTE，先 `sudo modprobe sch_netem`；仍不可用则该实验标〔需扩展环境〕改用真机 Linux。

## E2.1 · 用 ss -ti 观察慢启动与 cwnd 锯齿

- **覆盖知识点**：B1#1（min(cwnd,rwnd)）、B1#2（慢启动每 RTT 翻倍）、B1#3（超时减半）、B1#9（锯齿稳态）。
- **目的**：把教科书上的"cwnd 指数增长→线性增长→丢包减半"曲线变成屏幕上自己的数据；建立"一切拥塞行为可用 ss/tcpdump 实证"的直觉。
- **原理预告**：环回无丢包时 cwnd 只增不减（无 MD 事件）；加 netem delay+loss 后，每个丢包触发一次减窗，cwnd 呈现 W/2→W 的锯齿——慢启动段的斜率（每 RTT 翻倍）与拥塞避免段（每 RTT +1MSS）在时间轴上可直接分辨。
- **环境**：WSL2 + iperf3 + ss + netem（需 root）。
- **步骤**：
  1. 起服务端：`iperf3 -s -p 5301`（终端 A）
  2. 加劣化：`sudo tc qdisc add dev lo root netem delay 40ms loss 0.3%`
  3. 采样（终端 B）：`sudo bash labs/scripts/t2-cwnd-trace.sh 5301`（每 0.2s 抓一次 `ss -ti` 的 cwnd/rtt/retrans，输出时间序列）
  4. 采样的同时发起压测（终端 C）：`iperf3 -c 127.0.0.1 -p 5301 -t 15`
  5. 实验后清理：`sudo tc qdisc del dev lo root`
- **预期观察**：
  ```
  t(s)  cwnd(bytes/MSS≈段数)   形态
  0.2   cwnd:10                ← IW10 起点
  0.6   cwnd:20                ← 每 RTT(环回≈2×40ms=80ms，见判读) 翻倍：指数段
  1.0   cwnd:40 ...
  2+    线性爬升 → 某时刻骤降一半 → 再爬   ← 锯齿（AIMD）
  ss -ti 同行还可见 rtt:~80（=2×40ms，见判读）、retrans 随丢包递增
  ```
  慢启动段相邻样本近似×2，拥塞避免段近似 +MSS×(采样间隔/RTT)。
- **判读与排错**：若全程只见增长无锯齿——loss 未生效（`tc qdisc show dev lo` 确认）或丢包率太低（提到 1%）；若 cwnd 始终很小——`ss -ti` 里看 `send` 窗口字段确认是不是 rwnd/发送缓冲在钳制（B1#1：先分清哪个窗）。环回上 rtt 显示约 delay 的 **2 倍**而非 1 倍（lo 的出=入：数据包与 ACK 收发两个方向各过一次 egress qdisc、各吃一次 delay，单边 40ms 的 netem → RTT≈80ms）。**行为观察级结论**：慢启动指数段/避免线性段/丢包减半事件在时间序列中可辨识；**性能结论级**：WSL2+环回的锯齿周期与谷值不构成任何生产吞吐判断依据（规则 12）。
- **优化与变体**：Q1：把 loss 降到 0.05% 会怎样？（锯齿变稀变高——直观验证 p 与 W_max 的平方根反比 B1#9/10）；Q2：`sysctl net.ipv4.tcp_slow_start_after_idle`（先看当前值），iperf3 加 `--idle-state` 无——改为两次 `-t 5` 间隔 10s 的传输，第二次是否重走慢启动？（B4#12）；V：`iperf3 -c ... -J | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['end']['sum_sent']['retransmits'])"` 看重传计数。

## E2.2 · netem 丢包下的 Reno / CUBIC / BBR 行为对比

- **覆盖知识点**：B1#10（平方根定律）、B1#11（CUBIC 与 RTT 无关）、B1#13（BBR 不依赖丢包）、B1#14（Vegas 被挤出的对照背景）。
- **目的**：亲手复现"Reno 型吞吐随丢包率平方根反比塌陷、CUBIC 更稳、BBR 几乎不受误码丢包影响"的谱系差异——平方根定律的活体展示。
- **原理预告**：1.22·MSS/(RTT·√p)：RTT=40ms、MSS=65483（环回大 MSS，见判读）、p=1% 时 Reno 理论上限远低于链路速率；CUBIC 的增长由距上次丢包的时间驱动；BBR 根本不看丢包。
- **环境**：WSL2 + iperf3（≥3.1.5，支持 `-C`）+ netem；BBR 需 `sudo modprobe tcp_bbr`（内核 4.9+；不可用则该行标"环境缺失"跳过并记录）。
- **步骤**：
  1. `iperf3 -s -p 5302 &`
  2. 一键矩阵（自动遍历 算法×丢包率，改 qdisc、跑 5s、记录吞吐）：`sudo bash labs/scripts/t2-cc-compare.sh 5302 reno cubic bbr`
  3. 脚本输出形如 `reno  loss=1.0%  34.2 Mbits/s` 的表；结束后自动 `tc qdisc del`。
- **预期观察**（形态而非数值）：
  ```
  loss=0%   : reno ≈ cubic ≈ bbr ≈ 链路上限
  loss=0.5% : reno 明显回落，cubic 小降，bbr 基本不动
  loss=2%   : reno 塌到很低，cubic 仍可用，bbr 变化小
  loss=5%   : 三者差距拉到数量级
  ```
  reno 列随 p 增大大致按 1/√p 递减；用脚本输出的相邻两档比值对照 √(p2/p1)。**为何无用户态变体（2026-09-26 三轮尝试负结果留档，勿重蹈）**：①TCP 代理分段终结——leg1 的 ACK 由代理内核即时发出，用户态注入的时延对发送方 TCP 不可见（ss 实证 sender rtt 6ms≠注入的 100ms，curl 应用层探针才见 108ms）；②loopback GSO 使 iptables -m statistic 的丢包按 ~14 段聚合块发生（`ip link set lo gso_max_size 1400` 压回单段后减窗才真实生效：cwnd:8/ssthresh:5）；③直连 loopback RTT 仅 87μs——loss-limited（Mathis<容量，需 p≥10%）与算法分离（cwnd≈1.22/√p 需几十段，需 p≤0.1%）互斥，实测 p=10% 时 reno 5.7 vs cubic 5.9 Mbps 趋同（cwnd<4 段进入 RTO 主导区）。RTT/丢包/容量三者独立可调只有 netem——本实验必须〔需扩展环境〕。
- **判读与排错**：先查 `sysctl net.ipv4.tcp_available_congestion_control`——reno 若不在（新内核常只剩 cubic），`sudo modprobe tcp_veno` 无关，正确做法 `modprobe` 对应模块或退化为 cubic vs bbr 二元对比并记录；环回 MSS 很大（lo 的 MTU 65536），会让"每 MSS 计"的窗口语义失真——趋势可信、绝对值不可信；BBR 无 fq 时吞吐可能异常波动（`tc qdisc add dev lo root fq` 先装 fq 再测，测完删）。**行为观察级**：三种算法对同一丢包率的相对响应差异、趋势与理论方向一致即成功；**性能结论级**：本机数值不可外推为"生产上 BBR 比 cubic 快 X%"（虚拟化栈+环回+共享内核，规则 12）。
- **优化与变体**：Q3：把 delay 从 40ms 加到 120ms，reno 列怎么变？（按 1/RTT 再跌——吞吐 ∝ 1/(RTT·√p) 两因子分别验证 B1#10）；Q4：`ss -ti` 看 bbr 连接的 `bbr:` 行（pacing_rate 字样）——pacing 的直接证据（B1#13）；V：`nstat -az | grep -i retrans`（iproute2）对照累计重传；Q5：两流并发（`iperf3 -c ... -P 2 -C cubic`）改一 reno 一 bbr 各一条，观察谁占带宽（B4#3 混布陷阱的迷你版——行为观察级）。

## E2.3 · SACK 与乱序恢复（netem reorder）

- **覆盖知识点**：B1#7（SACK 块格式/DSACK）、B1#6（NewReno partial ACK 的对照）、B1#8（Limited Transmit）。
- **目的**：制造可控乱序，亲眼看到"重复 ACK 携带 SACK 块"与"SACK 关/开的恢复代价差异"——把 T1 的累计确认语义与本主题的恢复机制接起来。
- **原理预告**：乱序到达 → 接收方反复发同一 ack 号的重复 ACK，并在 SACK 选项里列出"已收到但空洞在前"的块（左右边缘各 32 位）；发送方据此只补空洞；关闭 SACK 后发送方只剩"重复 ACK 计数+超时"两种粗粒度信号，恢复更慢、重传更多。
- **环境**：WSL2 + tcpdump + netem reorder + sysctl（需 root）。
- **步骤**：
  1. `iperf3 -s -p 5303 &`
  2. 抓包：`sudo tcpdump -ni lo 'tcp port 5303' -w /tmp/t2sack.pcap &`
  3. 乱序注入：`sudo tc qdisc add dev lo root netem delay 15ms reorder 25% 50% gap 3`
  4. 传数据：`iperf3 -c 127.0.0.1 -p 5303 -t 10`；记录 `netstat -s | grep -iE 'reorder|SACK|retrans'` 前后差值
  5. 对照组：`sudo sysctl -w net.ipv4.tcp_sack=0` 重复 3–4 步；恢复 `sysctl -w net.ipv4.tcp_sack=1`
  6. 清理：`sudo tc qdisc del dev lo root`
  7. 看证据：`tcpdump -r /tmp/t2sack.pcap -nn 'tcp[13] & 0x10 != 0 and tcp[8:4] = tcp[8:4]'` 不可靠——直接 `tcpdump -r /tmp/t2sack.pcap -nn | grep -c 'sack'`，再取一行含 `sack` 的完整输出看块结构。
- **预期观察**：
  ```
  ... IP .5303 > .xxxx: . ack 123456, win ..., options [nop,nop,TS ...,sack 1] [left_edge:right_edge]
  （同一 ack 号连发的重复 ACK；sack 后跟 1–3 个 [左缘:右缘] 块 = B1#7 的选项格式）
  对照组（sack=0）：同样的乱序下 retrans 计数明显更高、吞吐更低
  ```
  `netstat -s` 中 `TCPSACKRecovery`/`reorder found` 类计数器增长。
- **判读与排错**：tcpdump 版本旧时不打印 `sack` 字样——换 `sudo tcpdump -r ... -vvv` 或装新 tcpdump，以 Wireshark 打开 pcap 看 TCP options 的 SACK 字段最稳；若 sack 计数为 0——reorder 参数太温和（`reorder 40% 75% gap 5` 加大）；`tcp_sack=0` 在极新内核可能已不可写（记为"参数不可用"即可，别硬凑）。**行为观察级**：SACK 块出现在重复 ACK 的选项中、开关对照的重传计数差成立；**性能结论级**：恢复快多少个百分点不外推（环回 reorder 的分布与真实路径无关）。
- **优化与变体**：Q6：`iperf3 -c ... -C reno` 重复本实验——乱序对 Reno 快恢复的干扰（虚假快重传）能否观察到？（对照 B1#5）；Q7：为什么乱序也能触发 3dup-ACK？（重复 ACK 只意味着"空洞仍在"——丢包与乱序在发送方看是同一种症状，这正是 B4#1"信号歧义"的另一面）；V：`ss -ti` 的 `sacked` 字段实时看重排块数。

## E2.4 · bufferbloat 复现：大缓冲下 RTT 膨胀 vs 吞吐 〔需扩展环境〕

- **覆盖知识点**：B1#18（bufferbloat 定义）、B1#15（RED/AQM 动机）、B1#16（drop-tail lockout/同步）、B1#24（BDP 定缓冲）。
- **目的**：复现"吞吐不降、时延爆炸"——过大的 FIFO 缓冲藏住拥塞信号，交互流量先死；再用小缓冲/AQM 对照"时延回落而吞吐基本保住"。真机/路由器环境效果最真实；单机用 netem 的 limit 参数或 ip netns+veth 模拟。
- **原理预告**：netem 的 `limit N` 即该 qdisc 的排队上限（包数）。瓶颈整形为 `rate 10mbit delay 50ms` 时 BDP≈10Mbit/s×50ms≈62.5KB≈42 包（1500B 帧）——limit 5000 是"病态大缓冲"（可存一个数量级于 BDP 的队列，排队时延上秒），limit 50≈BDP 是"合理缓冲"。
- **环境**：WSL2 + netem + ping + iperf3（单机版）；或 ip netns+veth（`labs/scripts/t2-bufferbloat.sh`，更真实的双向链路模拟）。标〔需扩展环境〕的原因：真实 bufferbloat 的受害者是同一路径上的**其他设备**的交互流量（语音/游戏），单机只能自伤自测。**无 netem 内核的 WSL2（本机）可跑用户态变体**：`bash labs/scripts/t2-bufferbloat-user.sh`（无需 root，瓶颈搬进用户态代理 `t2-userspace-netem.py`：反压队列+令牌桶+时延注入）——2026-09-26 实证：队列 512KB（6.5×BDP）满载探针 RTT **1037ms** vs 64KB（≈BDP）**124ms**，吞吐同为 8.0Mbps——"同吞吐、8 倍延迟差"的行为观察级复现。
- **步骤**（单机版）：
  1. 病态大缓冲：`sudo tc qdisc add dev lo root netem delay 50ms rate 10mbit limit 5000`
  2. 后台持续测 RTT：`ping -i 0.5 127.0.0.1 | tee /tmp/t2rtt-bloat.txt &`
  3. 打满 20s：`iperf3 -c 127.0.0.1 -p 5304 -t 20`（先起 `iperf3 -s -p 5304`）——记录吞吐
  4. 停 ping，看 RTT 序列：基线 ~100ms（lo 双向各过一次 qdisc=2×50ms，见判读）→ 满载时膨胀多少
  5. 换合理缓冲：`sudo tc qdisc change dev lo root netem delay 50ms rate 10mbit limit 50`，重复 2–4
  6. 再换 AQM：`sudo tc qdisc del dev lo root && sudo tc qdisc add dev lo root fq_codel limit 50 target 50ms` 重复 2–4
  7. 清理：`sudo tc qdisc del dev lo root`
- **预期观察**：
  ```
  limit=5000：iperf 吞吐≈10Mbit/s（打满），ping RTT 从 ~100ms（2×50ms）膨胀到数百 ms~秒级且高抖动
  limit=50  ：吞吐仍≈10Mbit/s（或略低），RTT 膨胀被钳在 ~100ms+小队列
  fq_codel ：吞吐基本不变，RTT 低且稳——"AQM 保吞吐压时延"的活证据（B1#15/18）
  ```
- **判读与排错**：RTT 不膨胀——iperf 没打满瓶颈（确认 rate 生效：`tc qdisc show dev lo` 有 rate 10Mbit）；WSL2 内核若无 fq_codel（`tc qdisc add` 报错）——改 `codel` 或仅做 limit 5000 vs 50 对照并记录；ping 自身也被同一 qdisc 排队（这正是要测的——它就是"同路径受害者"）；lo 上收发双向各过一次 qdisc，RTT 基线即 2×delay（50ms→~100ms），别把翻倍当成实验失败。**行为观察级**：大缓冲→RTT 膨胀、吞吐不掉；小缓冲/AQM→RTT 回落且吞吐基本保持；**性能结论级**：膨胀的具体毫秒数是 netem 参数的函数，不构成对任何真实链路的结论——定性行为（B1#18 的两条断言）成立即达标。
- **优化与变体**：Q8：把 limit 从 5000 逐步减半，RTT 膨胀与吞吐的拐点在哪附近？（对照 BDP≈42 包的估算——B1#24 的实验版）；Q9：大缓冲下再叠加 `loss 0.1%`，cwnd 锯齿还出现吗？（队列深→大多数丢包被缓冲吸收后才轮到 MD——信号被推迟正是 bufferbloat 的机理）；V：netns 版 `sudo bash labs/scripts/t2-bufferbloat.sh`（ns1/ns2 经 veth 互联，瓶颈与测量分居两端，语义更接近真机）；V2：用户态版 `bash labs/scripts/t2-bufferbloat-user.sh`（无 netem 环境专用，探针为应用层 curl 而非 ICMP——内核版 ping 探针的对照差异本身是思考题：为什么代理架构下只能用应用层探针？〔leg 终结，IP 层探针绕过瓶颈〕）。

## E2.5 · ECN 的观察与开关对照

- **覆盖知识点**：B1#17（CE→ECE→CWR 链路、三方支持）、B1#15（AQM 与标记的关系）。
- **目的**：看见 ECN 的三块证据——握手协商（SYN 带 ECE/CWR 能力标志）、拥塞时的 CE 标记转化为 ECE 回告、发送端 CWR 确认减窗；并验证"标记代替丢弃"对重传计数的改变。
- **原理预告**：两端 TCP 在 SYN/SYN-ACK 里带 ECE+CWR 宣告能力；数据包 IP 头以 ECT(0) 发出；拥塞的 AQM 不丢包而是改 IP 头为 CE；接收端回 `ACK+ECE`，发送端下一个包带 CWR 并执行减窗——全程零丢包零重传完成一次拥塞反馈（B1#17）。
- **环境**：WSL2 + tcpdump + netem（`ecn` 选项）+ sysctl（需 root）。
- **步骤**：
  1. 开 ECN：`sudo sysctl -w net.ipv4.tcp_ecn=1`（两端都是本机，一处生效）
  2. 抓包：`sudo tcpdump -ni lo 'tcp port 5305 or icmp' -w /tmp/t2ecn.pcap &`
  3. 标记型"丢包"：`sudo tc qdisc add dev lo root netem delay 30ms loss 1% ecn`（ecn 把 loss 事件转为 CE 标记）
  4. 传数据：`iperf3 -s -p 5305 & iperf3 -c 127.0.0.1 -p 5305 -t 10`；记录 `nstat -az | grep -iE 'ecn'` 或 `netstat -s | grep -i ecn` 前后差
  5. 对照组：`sudo sysctl -w net.ipv4.tcp_ecn=0`，重复 3–4（同样 loss 1%，这次是真丢）
  6. 清理：`sudo tc qdisc del dev lo root; sudo sysctl -w net.ipv4.tcp_ecn=2`（恢复默认）
  7. 证据检查：`tcpdump -r /tmp/t2ecn.pcap -nn -vvv | grep -E 'flag.*[EC]|ECT|CE' | head`（形态见下）
- **预期观察**：
  ```
  ... Flags [S,E]        ← SYN 带 ECN 能力宣告（ECE+CWR）
  ... Flags [S.,E]       ← SYN-ACK 应答能力
  ... Flags [.], ECT(0)  ← 数据包 IP 头带 ECT（tcpdump -vvv 可见）
  ... Flags [E]          ← 接收端回 ECE（收到 CE 后）
  ... Flags [C] 或 [.,C] ← 发送端 CWR（"我已减速"）
  开 ECN：重传计数≈0（"丢包"全被标记替代），吞吐高于对照组
  关 ECN：同样 loss 1% 下 retrans 显著增长、吞吐按平方根定律回落
  ```
- **判读与排错**：SYN 上看不到 E——`tcp_ecn=1` 没生效（`sysctl net.ipv4.tcp_ecn` 复查；iperf3 起在改参之前的进程不受影响，改完重起两端）；数据包看不到 ECT/CE——tcpdump 需 `-vvv` 才解析 IP 头 ECN 位，或版本过旧（升级/换 Wireshark 看 DSCP 处的 ECN 字段）；iperf3 吞吐两组无差——netem `ecn` 选项要求同时有 `loss`（无丢包事件则无标记），且 `tc qdisc show` 确认 `ecn` 关键字在。**行为观察级**：SYN 能力协商、ECT/CE/ECE/CWR 四类比特出现、开关对照的重传差成立；**性能结论级**：ECN 带来的吞吐增益百分比不外推（标记阈值是 netem 的简化模型，非真实 RED 参数）。
- **优化与变体**：Q10：只开一端 `tcp_ecn=1`（本机两端需用两个 netns 或两台机器才能真做——单机时可读 `/proc/sys/net/ipv4/tcp_ecn` 思考为什么环回两端同参）——ECN 为什么必须两端都同意？（能力协商防止对不理解 CE 的老栈发 ECT，B1#17 三方支持）；Q11：把 fq_codel 的 `ecn` 打开（`tc qdisc add dev lo root fq_codel ecn`）替代 netem ecn——AQM 主动标记与"loss 转 CE"的时机差异？（阈值驱动 vs 事件驱动）；V：`ss -ti` 输出中的 `ecn` 状态字段。

---

## 实验与知识点的对齐总结

| 实验 | 覆盖 B1 条目 |
|---|---|
| E2.1 | #1 #2 #3 #9 |
| E2.2 | #10 #11 #13 #14（对照背景） |
| E2.3 | #6 #7 #8 |
| E2.4 | #15 #16 #18 #24 |
| E2.5 | #17 #15 |

未覆盖条目（#4 #5 #12 #19–23 #25 #26）为纯记忆型（Tahoe/Reno/Compound 历史、令牌桶/IntServ/公平指数等 QoS 理论与 [15] 物理边界——无本机运行环境，标〔需扩展环境〕的排队设备/真路由器才能实证）或已由 T1 实验（RTO/Karn 的重传观察）部分承载——均在主题文件中标注衔接去向。全部实验的"判读"均区分行为观察级与性能结论级结论（全局规则 12：WSL2 本机只下行为结论）。
