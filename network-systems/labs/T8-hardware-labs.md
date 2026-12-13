# T8 · 硬件-网络交叉实验集

> 对应主题：[T8-hardware-network-intersection.md](../knowledge/topics/T8-hardware-network-intersection.md)（覆盖知识点指其 B1 表条目号）。环境准备见 [README.md](README.md)。**本集全部性能数字一律为"行为观察级，非生产结论"**（全局规则 12：WSL2 虚拟化网络栈与共享内核，绝对值不可外推——看数量级与相对差异）。

## E8.1 · 延迟数量级阶梯实测

- **覆盖知识点**：B1#1（延迟数量级表）、B1#6（存储层次分界）、B1#16（环回≠传播时延）。
- **目的**：用 python 计时对各层各测一档（DRAM 随机访问 / 页缓存读 / 磁盘小读 / 管道往返 / 环回 TCP RTT），与 B1 表对照**数量级**——建立"任何性能判断先放坐标系"的肌肉记忆。
- **原理预告**：相邻层差 2-3 个数量级；python 解释器每操作 ~100ns 级底噪，因此 L1（~1ns）/L2（~4ns）在本实验中**不可分辨**——测量工具自身的物理边界就是第一个教学点。
- **环境**：WSL2 + python3（一键：`bash labs/scripts/t8-latency-ladder.sh`，无需 root）。
- **步骤**：
  1. 内存档：64MB 数组随机索引逐字节读（索引预生成，避免 random 开销混入样本）；对照跑一遍 64KB 小数组；
  2. 页缓存档：同一 4KB 文件反复 open-read-close（已缓存）；
  3. 磁盘档：读前 `posix_fadvise(DONTNEED)` 尽力逐出页缓存，读 4KB 新写文件；
  4. 管道档：双管道 ping-pong（反射线程），测一次往返；
  5. TCP 档：环回连接上 1 字节 send/recv 往返（**两端都设 TCP_NODELAY**，防 T1 E1.4 的 40ms 延迟 ACK 混入）；
  6. 脚本对每档打印中位数/p90 与参考数量级并排对照。
- **预期观察**（数量级形态，非精确值）：
  ```
  DRAM 随机访问 64MB      ~100-300 ns 级   参考: DRAM ~100ns（含解释器底噪）
  小数组 64KB(命中缓存)    与上一行不可分辨   参考: L1/L2 1-4ns——被底噪淹没即符合预期
  页缓存 4KB 读            ~1-2 μs 级       内存档 + 一次 syscall
  磁盘小读(fadvise 后)     ~几十-几百 μs     参考: SSD ~100μs（WSL2 见判读②）
  管道往返                 ~5-20 μs 级      两次 syscall + 线程唤醒
  环回 TCP RTT(1B)         ~20-80 μs 级     协议栈两趟 + 调度（无传播/网卡 DMA）
  ```
  相邻档差 1-3 个数量级，与 B1#1 表吻合。
- **判读与排错**：①TCP 档出现 ~40ms → 延迟 ACK 混入（T1 E1.4 知识），确认两端 TCP_NODELAY；②磁盘档只有 μs 级 → WSL2 的 VHDX 被宿主机页缓存吸收、fadvise 未穿透虚拟化——如实标注"未穿透"，这本身就是虚拟化测量的边界（B1#6 的 secondary 需真 I/O）；③各档普遍偏大且抖动 → 后台负载干扰，加大迭代数看中位数。**行为观察级，非生产结论**。
- **优化与变体**：Q1：数组加到 256MB（超出 L3）随机访问延迟应怎么变？（升一档——缓存容量边界）；Q2：环回 RTT 是"网络延迟"吗？（否——无传播与网卡 DMA 路径，测的是栈+调度成本；真实 RTT 下限=传播时延，见 B1#16）；V：`time python3 -c pass` 感受解释器启动（ms 级）——同样是工具底噪；Q3：为什么不用 C 写就能测准？（可以，但结论数量级不变——先有坐标系再谈精度）。

## E8.2 · 零拷贝路径的 syscall 与指令观察

- **覆盖知识点**：B1#10（零拷贝=零 CPU 搬运）、B1#11（sendfile/splice 族）、B1#8（DMA 谱系）。
- **目的**：strace -c 对比 read+write 与 sendfile 两版"文件→socket"传输的 syscall 计数；perf stat 看指令数差异——用工具验证"零拷贝省的是 CPU 搬运与 syscall"。[11] 工程路线图原话即"用 sendfile/splice 改造文件传输，对比 strace 系统调用数"。
- **原理预告**：传统路径每块 read+write 两次 syscall、数据两次流经用户态（CPU 搬运）；sendfile 一次 syscall、页缓存直达 socket，CPU 不搬运、DMA 引擎做 [15][11]。
- **环境**：WSL2 + strace；perf 可选（需 `linux-tools-$(uname -r)` 与 WSL2 内核版本匹配，不可用则只跑 strace 部分）。一键：`bash labs/scripts/t8-zerocopy-strace.sh [readwrite|sendfile|both]`。
- **步骤**：
  1. 脚本自动生成 64MB 测试载荷 /tmp/t8payload.bin；
  2. 内嵌 python 双模式：服务器线程收流写 /dev/null；客户端按 256KB 块发完——模式 A `f.read()+send`，模式 B `os.sendfile()`；
  3. `strace -c -f` 分别统计两模式的 syscall 总表；
  4. （可选）`perf stat -e task-clock,instructions,context-switches python3 t8_zerocopy.py …` 两模式对比。
- **预期观察**：
  ```
  模式 A（read+write）: read   ~256 次   send/sendto ~256 次（客户端侧）
  模式 B（sendfile）  : read       0 次   sendfile   ~256 次
  客户端侧 syscall 总数 B ≈ A 的一半；perf（若可用）：B 的 instructions 明显更少
  ```
- **判读与排错**：①strace 使吞吐下降一个数量级——**绝对时间不可信，只看调用结构**（本实验最重要纪律）；②python 的 send 在 strace 里可能显示为 sendto（libc 映射）——看计数不看名字；③sendfile 报 EINVAL → out_fd 必须是 socket（Linux 语义；管道场景用 splice，B1#11）；④perf 报权限/版本不匹配 → 先 `sudo apt install linux-tools-$(uname -r)`，仍失败只交 strace 结论并标注〔perf 不可用〕；⑤环回+strace 噪声大，勿对比吞吐，只对比计数。**行为观察级，非生产结论**。
- **优化与变体**：Q4：sendfile 之后 /proc/PID/io 的 read_bytes 增长吗？（不——数据没离开页缓存进用户态）；Q5：mmap+write 版 syscall 结构如何？（mmap 一次 + write N 次，介于两者之间，B1#11）；V：把块从 256KB 降到 4KB，syscall 数量怎么变？（线性放大——块大小就是 syscall 预算）；Q6：为什么加密/压缩场景零拷贝失效？（数据必须经过 CPU 变换——回到 B1#10 的"本质是 CPU 搬运"）。

## E8.3 · 中断与软中断的分布观察（RSS 多队列）

- **覆盖知识点**：B1#8（中断/DMA 谱系）、B1#13 前置（软中断与 epoll 的 CPU 成本关联）、B1#4（功耗墙后靠核数分摊）。
- **目的**：iperf3 打流前后对照 /proc/interrupts、/proc/softirqs（NET_RX）与 /proc/net/softnet_stat——看见"包从网卡到 CPU 的路径"：硬中断（每队列一个 IRQ）→软中断 NET_RX（协议栈）→应用就绪；理解 RSS 多队列把收包分散到多核的机制。
- **原理预告**：网卡多队列各有一个 IRQ，RSS 按包头哈希把流分到队列→各自亲和的 CPU；协议栈处理在 NET_RX 软中断里做；softnet_stat 每行前三个十六进制列：processed/dropped/time_squeeze（budget 用尽）。多队列是"频率不涨、靠核数分摊"（B1#4）的直接应用 [15]。
- **环境**：WSL2 + iperf3（README 已装）。一键：`bash labs/scripts/t8-irq-softnet.sh [目标(默认127.0.0.1)] [时长秒(默认10)]`。注意：WSL2 网卡多为 virtio/Hyper-V 虚拟网卡，队列形态与物理机不同——判读节处理。
- **步骤**：
  1. 基线快照：/proc/interrupts（脚本过滤网卡相关行）、/proc/softirqs 的 NET_RX 行、/proc/net/softnet_stat；
  2. 起 `iperf3 -s`，打流 `iperf3 -c 127.0.0.1 -P 4 -t 10`（环回版）；有独立 IP 时改打 eth0 做对照；
  3. 打流结束立即再快照，脚本差分并打印各 CPU 的 NET_RX 增量与 softnet_stat 三列增量、interrupts 行差异；
  4. 观察增量集中在哪些 CPU。
- **预期观察**：打流后 NET_RX 增量集中在**少数几个 CPU**；/proc/interrupts 中 virtio/net 相关行计数增长（打真实网卡时）；softnet_stat 的 processed 大增、dropped 通常为 0、time_squeeze 可能增长。多队列可见时，不同队列的 IRQ 分布在不同 CPU 上。
- **判读与排错**：①环回流量**不走网卡**（无 DMA、无硬中断）——只看 NET_RX 软中断分布，这本身是教学点（与 E8.1 环回 RTT 判读同源：环回测的都是软件路径）；②WSL2 virtio 网卡可能只有 1 个 RX 队列，看不到"分布"——改观察 NET_RX 落在哪个 CPU，再用 `taskset` 把 iperf3 客户端绑到别的核看分布变化；③dropped 非零 = softnet 队列满（CPU 收不过来）——行为观察级证据，不是生产告警；④快照要紧贴打流结束（计数持续变化）；⑤脚本结束时自动清理 iperf3 服务端。**行为观察级，非生产结论**。
- **优化与变体**：Q7：RSS 多队列为什么能缓解单核 softirq 打满？（呼应 B1#4：频率不涨，把收包摊到多核）；Q8：把 iperf3 客户端与服务器 `taskset` 到同一核会怎样？（软中断与用户态争同一核，吞吐下降）；V：`watch -d -n1 'grep NET_RX /proc/softirqs'` 实时观察；Q9：`ethtool -l eth0` 看队列数（WSL2 可能不支持——物理机可看 combined 队列，标注〔需扩展环境〕）。

---

## 实验与知识点的对齐总结

| 实验 | 覆盖 B1 条目 |
|---|---|
| E8.1 | #1 #6 #16 |
| E8.2 | #8 #10 #11 |
| E8.3 | #4 #8 #13 前置 |

未覆盖条目（#2/3/5/7/9/12/14/15/17-23）为历史/协议/纯记忆型考点（两条定律表述、互连谱系、GPU/DSA、字节序等）或需真实硬件环境（InfiniBand、GPU SASS、NoC、物理多队列网卡——标〔需扩展环境〕）——已在主题文件中标注衔接去向与〔延伸〕标记。
