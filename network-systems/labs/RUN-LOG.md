# labs 实跑季日志（2026-09-24，WSL2：5.15.153.1-microsoft-standard-WSL2，Ubuntu 22.04）

环境：工具全装（含补装 socat/iperf3/linux-tools-generic）；sudo 免密；**sch_netem 模块此内核不可用**（modprobe FATAL）。
纪律：全部结论为**行为观察级**（规则 12）；失败即修即重跑。

## 逐脚本结果（25 个）

| 脚本 | 结果 | 备注 |
|---|---|---|
| t1-handshake.sh | ✅（修复后） | 完整六报文：握手三 + 挥手三 + 选项（MSS/sackOK/TS/ws）。**修复 1**：原版无监听器只抓 SYN 且 grep 缺 [R]——改为自带 http.server 监听 + grep 补 RST |
| t2-cwnd-trace.sh | ✅（修复后） | cwnd 段数时间序列 + rtt + retrans。**修复 2**：ss 的 `cwnd:` 单位是段非字节，原版 /MSS 恒 0——列名与换算改正。另注：文档步骤中 `(cmd &)` 子壳后台在此环境偶发不启动，建议 nohup |
| t2-cc-compare.sh | ⛔〔需扩展环境〕 | 依赖 netem（本内核无 sch_netem）。裸 Linux 可跑。**用户态变体三轮尝试后判不可构造（负结果留档，见平台结论）** |
| t2-bufferbloat.sh | ⛔〔需扩展环境〕 | 同上。**用户态变体已实证可跑**：`bash labs/scripts/t2-bufferbloat-user.sh`（无需 root）——反压代理注入 8Mbps/40ms/向，队列 512KB(6.5×BDP) 满载探针 RTT **1037ms** vs 64KB(≈BDP) **124ms**，吞吐同为 8.0Mbps（同吞吐 8 倍延迟差，行为观察级） |
| t3-et-lostread.sh | ✅ | 教科书级：ET 单读滞留 136B 且后续事件=0；LT 再通知；ET+循环清零 |
| t3-oneshot-race.sh | ✅ | 无 ONESHOT 竞争轮=218/300 vs ONESHOT=1/300——Python 下竞争仍可观测 |
| t3-mux-bench.sh | ✅ | select 在 N=512 即 ValueError（fd 越界，B1#4 实证）；poll 1.6→24.8μs 线性 vs epoll 0.45→0.79μs 平坦 |
| t3-five-models.sh | ✅ | 五模型（阻塞/非阻塞轮询/poll/SIGIO/aio_suspend）各得 32B；gcc 编译仅 warn_unused_result 警告 |
| t4-microlanguage.sh | ✅ | make 微语言 vs python 对拍产物一致 |
| t4-pipeline-vs-monolith.sh | ✅ | 管道逐级可截流（head -3 可插桩）vs 单体不可 |
| t4-transparency.sh | ✅ | clear.py 管道下行 2 行（纯数据）vs opaque.py 4 行（banner 污染） |
| t5-hash-coll.sh | ✅ | 生日碰撞阶梯：16bit→251 次、24bit→8864 次（每 +4bit ≈×4） |
| t5-mtls.sh | ✅（修复后） | 三用例齐：持证书 Verify=0；无证书 **alert 40**（握手期显式失败）；不信任 CA code=19。**修复 3**：OpenSSL 3.x 默认 TLS1.3 把客户端证书失败延后——双侧强制 `-tls1_2`；另修 Python 文本模式 CRLF 污染（set pipefail\r 报错） |
| t5-pmtud-blackhole.sh | ✅ | 经典"小包通（0.04ms）/大包 DF 100% 丢"，ICMP type3/code4 被 INPUT 链吞 |
| t5-synscan.sh | ✅ | SYN 队列/backlog=128 操纵 + Syncookies 计数观察，自动恢复 |
| t5-arp-spoof.sh | ✅（修复后·2026-09-26） | 毒化实证 + 形态 A DoS（100% 丢）成立；**形态 B MITM 复现**：ping 0% 丢恢复 + tcpdump 攻击者接口 echo request 双线（收到一次+转发一次，转发痕迹）+ neigh 保持毒化 MAC。**修复 5**：真因=root ns iptables `FORWARD policy DROP`（Docker/Tailscale 链共存）——原"WSL2 网桥栈不支持 L3 转发"结论**勘误**（包死在 netfilter hook，未到路由层）；另毒化后台化覆盖观测窗口、send_redirects 两级全关（单级实测无效）+ victim accept_redirects=0 |
| t6-yang-tree.sh | ✅ | openconfig 模型树输出 |
| t6-netconf-mock.sh | ✅ | 全会话：hello→get-config→edit-config(merge)→get（**配置+状态，验证 get vs get-config 语义差**）→close-session |
| t6-config-pipeline.sh | ✅ | dry-run diff→apply→复跑幂等验证 |
| t7-openchannel.sh | 🔶 离线模式就绪 | 容器路径〔需扩展环境〕（无 docker alice）；--parse-tx 需提供 txid/rawhex 输入 |
| t7-htlc-timeout.sh --sim | ✅ | 逐跳 cltv_expiry_delta 扣减模拟：首跳 800160/末跳 800080——"给转发节点留上链窗口"可视化 |
| t7-gossip-inspect.sh --parse-update | ✅ | BOLT#7 channel_update 逐字段离线解析：fee_base=1000/fee_proportional=2500 直接可见——"拓扑通告与定价表合一"实证 |
| t8-irq-softnet.sh | ✅ | 32 CPU 的 NET_RX 分布 + softnet processed 计数（环回无硬中断，判读已注明） |
| t8-latency-ladder.sh | ✅ | 延迟阶梯：页缓存 1.2μs → 磁盘 1.4μs（虚拟盘被宿主吸收，判读已注明）→ 管道 35μs → 环回 TCP 40μs |
| t8-zerocopy-strace.sh | ✅ | strace -c syscall 对比（read 计数/sendfile 路径） |

**总计：✅ 22 + 1 变体 / 🔶 1（模式就绪） / ⚠️ 0 / ⛔ 2→1 有效缺口的内核版（其中 bufferbloat 已有用户态变体补位）**（2026-09-26：arp-spoof 形态 B 修复复现 ⚠️ 清零；netem 缺口一半闭合）

## 实跑季修复清单（4 项，均已重跑验证）

1. t1-handshake：自带监听器 + grep 补 `[R]`
2. t2-cwnd-trace：cwnd 单位更正（段，非字节）
3. t5-mtls：强制 `-tls1_2`（OpenSSL 3.x 客户端证书失败不出现在握手期）+ CRLF 行尾修复
4. t5-arp-spoof：rp_filter 三处关闭 + WSL2 网桥限制诚实标注（**该限制结论已于 2026-09-26 勘误并修复，见修复 5**）
5. t5-arp-spoof 形态 B（2026-09-26）：FORWARD policy DROP 归因修复（插 br_t5→br_t5 ACCEPT，与 pmtud 实验同坑）；send_redirects 两级全关 + victim accept_redirects=0；毒化后台化。重跑实证：形态 B 0% 丢 + 攻击者接口 request 双线 + neigh 保持毒化

## 平台结论

- 本 WSL2 内核（5.15.153.1-microsoft-standard）**无 sch_netem**（2026-09-26 复查：qdisc 全景只有 pfifo——tbf/htb/fq/netem 全未编译，`tc qdisc add dev lo root netem` 报 "Specified qdisc kind is unknown"，模块目录亦无）：netem 实验标〔需扩展环境〕，裸 Linux/自编译内核可解；bufferbloat 主题已有用户态变体（t2-userspace-netem.py 反压代理）补位；
- **cc-compare 用户态变体不可构造（2026-09-26 负结果，三轮尝试）**：①TCP 代理分段终结→时延注入对发送方 TCP 不可见（ss 实证 rtt 6ms≠100ms）；②loopback GSO 丢包按 ~14 段块（`ip link set lo gso_max_size 1400` 可压回单段，cwnd:8/ssthresh:5 证明减窗才真实生效）；③87μs RTT 下 loss-limited（需 p≥10%）与算法分离（需 cwnd≥几十段即 p≤0.1%）互斥——p=10% 实测 reno 5.7 vs cubic 5.9 Mbps 趋同（RTO 主导区）。RTT/丢包/容量三者独立可调唯 netem。失败脚本已删，教训入库 E2.2 判读；
- ~~WSL2 网桥 L3 转发路径异常（arp-spoof 形态 B）~~ **勘误（2026-09-26）**：形态 B 不通与网桥/WSL2 无关——真因是 root ns `iptables -P FORWARD DROP`（Docker/Tailscale 链共存环境常见），插实验网桥 ACCEPT 规则后完整复现 MITM。教训：netfilter hook 层的失败会被误归因为"网桥/路由不支持"，排障应先 `iptables -S FORWARD`；附带发现 `send_redirects` 须 all 与接口两级同关；
- 其余实验在本机完整复现，与实验文档"预期观察"一致——设计态实验升级为**已验证实验**。
