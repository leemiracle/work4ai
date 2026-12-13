# T1 · TCP 连接管理实验集

> 对应主题：[T1-tcp-connection-management.md](../knowledge/topics/T1-tcp-connection-management.md)（覆盖知识点指其 B1 表条目号）。环境准备见 [README.md](README.md)。

## E1.1 · 三次握手与选项协商的抓包实证

- **覆盖知识点**：B1#1（SYN 消耗序号）、B1#4（握手在内核完成）、B1#12/13 前置。
- **目的**：亲眼看到 SYN → SYN-ACK → ACK 的报文序列、ISN 的随机性、选项协商内容；建立"一切理论都可以 tcpdump"的排错直觉。
- **原理预告**：握手三次报文中，前两次携带选项（MSS/WS/SACK/TS），第三次纯 ACK 可捎带数据；ISN 两端独立随机。
- **环境**：WSL2 + tcpdump + python3。
- **步骤**：
  1. 终端 A 起服务器：`python3 -m http.server 9001`
  2. 终端 B 抓包：`sudo tcpdump -ni lo 'tcp port 9001' -tttt`
  3. 终端 C 连接并立刻退出：`curl -s http://127.0.0.1:9001/ >/dev/null`
  4. 观察输出序列（或用 `bash labs/scripts/t1-handshake.sh 9001` 一键复现）。
- **预期观察**：
  ```
  ... SYN       seq <随机ISN>, win ..., options [mss ..., ws ..., sackOK, TS ...]
  ... SYN-ACK   seq <另一个随机ISN>, ack <ISN+1>, options [...]
  ... ACK       ack <ISN+1>          ← 不带 options（除TS），不消耗序号
  ... PSH/ACK   应用数据 ...
  ... FIN-ACK / ACK / FIN-ACK / ACK  ← 挥手四次（见 E1.2）
  ```
  两端 ISN 数值大且无明显规律（随机化）。
- **判读与排错**：若只看到 SYN 重传（1s→2s→4s 指数退避）而无 SYN-ACK → 服务器未监听/防火墙；若 curl 成功但抓不到包 → 抓在错误接口（WSL2 上 lo 与 eth0 的区分）。**行为观察级结论**：握手由内核完成——curl 进程在第三拍后才收到 connect 返回。
- **优化与变体**：Q1：用 `tcpdump -S`（绝对序号）与默认相对序号对比，理解"相对=减去客户端ISN"；Q2：`sysctl net.ipv4.tcp_window_scaling=0` 后重连，观察选项消失与窗口上限变化；V：`ss -tn dst 127.0.0.1:9001` 在连接存活瞬间可看到 ESTABLISHED 与随机本地端口。

## E1.2 · TIME_WAIT 的存在、时长与重发对象

- **覆盖知识点**：B1#2（2MSL 两理由、重发 ACK）、B1#15（TIME_WAIT 堆积=主动关闭）。
- **目的**：验证主动关闭方进入 TIME_WAIT、持续约 2MSL（Linux 默认 60s）、期间对 FIN 重的是 ACK。
- **原理预告**：短连接主动关闭 → TIME_WAIT；若对方重传 FIN，TIME_WAIT 方重发 ACK 并重置计时器。
- **环境**：WSL2 + ss + python3。
- **步骤**：
  1. 起服务器：`python3 -m http.server 9002 &`
  2. 建立并主动关闭一条连接：`curl -s http://127.0.0.1:9002/ >/dev/null`（curl 侧主动关）
  3. 立即观察：`ss -tan | grep 9002`；每 10s 再看一次直到消失；同时 `date +%s` 记时间差。
  4. 抓包版：`sudo tcpdump -ni lo 'tcp port 9002' | grep -E "F|R"` 看四次挥手的报文方向。
- **预期观察**：`TIME-WAIT` 状态行（curl 侧=本地端）存在约 **60s** 后消失；tcpdump 显示最后两个报文是 `FIN(服务器) → ACK(客户端)`，客户端不重发 FIN。
- **判读与排错**：若看到的是服务器侧 TIME_WAIT（http.server 对 keep-alive 超时后主动关）→ 换 `nc 127.0.0.1 9002 </dev/null` 控制；若 60s 不消失 → 检查是否 `tcp_fin_timeout` 语境混淆（该参数是 FIN_WAIT_2，不是 TIME_WAIT）。
- **优化与变体**：Q3：为什么是 2×MSL 而不是 1×？（ACK 去向 + 旧报文消亡各需一个 MSL）；V：`cat /proc/sys/net/ipv4/tcp_tw_reuse`（现代内核=2，仅主动方）；Q4：循环 `for i in $(seq 50); do curl -s 127.0.0.1:9002/ >/dev/null & done; wait` 后数 TIME_WAIT 条数，体会"每短连接一条"的资源代价。

## E1.3 · SO_REUSEADDR 与服务器重启

- **覆盖知识点**：B1#10（REUSEADDR 绑 TIME_WAIT 端口）、B1#15。
- **目的**：复现"重启服务器 bind 失败 EADDRINUSE"，验证 SO_REUSEADDR 解决之。
- **原理预告**：TIME_WAIT 是**主动关闭方**的状态；若上代服务器进程主动关过连接，重启的 bind 会撞 TIME_WAIT 四元组地址。
- **环境**：python3（脚本内嵌，无需文件——`python3 -c` 单行起服务器）。
- **步骤**：
  1. 起一个会主动关闭连接的极简服务器（见下），记为 v1；`curl` 它一次后 kill 服务器；
  2. 立即原样重启 → 观察 `OSError: [Errno 98] Address already in use`；
  3. 给 socket 加两行 `s.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)` 后重启 → 成功绑定。
  ```bash
  # 无 REUSEADDR 版（对照组）
  python3 -c "from socket import *; s=socket(); s.bind(('127.0.0.1',9003)); s.listen(5)
  c,_=s.accept(); c.send(b'hi'); c.close()   # c.close 主动关 → 产生 TIME_WAIT
  s.close()"
  # 服务器退出后再运行一次同款 → 报 EADDRINUSE（TIME_WAIT 未过期）
  # 修复版：s=socket(); s.setsockopt(SOL_SOCKET,SO_REUSEADDR,1); s.bind(...)
  ```
- **预期观察**：对照组重启报 `Errno 98`；修复组正常监听。`ss -tan | grep 9003` 可见残余 TIME-WAIT 行（属已死进程的旧连接）。
- **判读与排错**：若对照组重启**不报错**：WSL2 内核对环回+同四元组的判定较宽，改用 `10.0.2.x`（NAT 口）或加 `--local` 参数换源端口制造同四元组；判读要点是**理解**撞的是 TIME_WAIT 而非其他进程占用（`ss -tlnp` 区分 LISTEN 占用 vs TIME_WAIT 残留）。
- **优化与变体**：Q5：SO_REUSEADDR 为什么不能让两个服务器**同时**监听？（那是 SO_REUSEPORT 的领域，对照 B1#10 两行）；Q6：TIME_WAIT 方如果是客户端（对端先关），服务器重启会撞吗？（不会——撞的总是主动关闭一侧持有的地址对）。

## E1.4 · Nagle × 延迟 ACK 的 40ms 停顿测量

- **覆盖知识点**：B1#7（写-写-读互等死锁）。
- **目的**：量化复现经典死锁：小包 write-write-read 模式下，Nagle 扣住第二包、延迟 ACK 扣住确认，产生约一个延迟 ACK 周期的停顿。
- **原理预告**：第一包未确认 → Nagle 缓存第二个小 write；接收方等第二段凑对/超时才发延迟 ACK；发送方等 ACK 才放行。Linux 上典型 ~40ms。
- **环境**：python3（服务器与客户端一体脚本）。
- **步骤**：
  ```bash
  python3 - <<'EOF'
  import socket, time, threading
  srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
  srv.bind(('127.0.0.1', 9004)); srv.listen(1)
  def server():
      c, _ = srv.accept()
      for _ in range(3):
          c.recv(1); time.sleep(0.001); c.recv(1); c.send(b'X')  # 读两次小包再回
  threading.Thread(target=server, daemon=True).start()
  time.sleep(0.2)
  c = socket.socket(); c.connect(('127.0.0.1', 9004))
  for label, nodelay in (("默认(Nagle开)", 0), ("TCP_NODELAY", 1)):
      c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, nodelay)
      t0 = time.perf_counter()
      c.send(b'A'); c.send(b'B')          # 写-写-读 模式
      c.recv(1)
      print(f"{label}: 单轮往返 {int((time.perf_counter()-t0)*1000)} ms")
  EOF
  ```
- **预期观察**：第一行约 **40ms** 量级（Linux 延迟 ACK 最小值），第二行 TCP_NODELAY 后 <2ms。多跑几轮取稳定值。
- **判读与排错**：若两行都快 → WSL2 内核 `tcp_delack_min`/quickack 行为差异或 already-ACK 状态；改打满 `c.send(b'A'*1)` 保持小包、加 `time.sleep(0.05)` 拉开轮次。若 40ms 不稳定 → 环回上 delack 计时器与处理重叠，看**数量级**（几十 ms vs 亚毫秒）即可，别抠精确值。
- **优化与变体**：Q7：把模式改成 write-读确认-write（每次等回执）还死锁吗？（不死——Nagle 的条件被 ACK 打断）；V：`ss -ti` 里看 `delack` 计数；Q8：为什么 RFC 1122 允许延迟 ACK 上限 0.5s 而 Linux 选 40ms？（交互性 vs 捎带效率的折中，读 B1#7 的平台差异行）。

## E1.5 · RST 三源复现

- **覆盖知识点**：B1#5（abortive、ECONNRESET/SIGPIPE）、B1#6（五源中的三源）、B1#13。
- **目的**：亲手制造三种最常见 RST，掌握"从表象反推源"的定位能力。
- **原理预告**：RST 立即丢弃排队数据；客户端表象分别是 ECONNREFUSED（连接期）/ ECONNRESET（读写期）/ SIGPIPE（对端关后再写）。
- **环境**：python3 + nc。
- **步骤**：
  1. **源①未监听端口**：`python3 -c "from socket import *; c=socket(); c.connect(('127.0.0.1',9999))"` → 立即 `ConnectionRefusedError`；同时 `sudo tcpdump -ni lo 'tcp port 9999'` 可见 SYN→**RST, ACK**（对端直接回 RST 而非 SYN-ACK）。
  2. **源②SO_LINGER=0 关闭**：服务器端 `s.setsockopt(SOL_SOCKET, SO_LINGER, struct.pack('ii',1,0))` 后 close → 抓包看到 RST 而非 FIN；客户端 read 返回 ECONNRESET。
     ```bash
     python3 - <<'EOF'
     import socket, struct, threading, time
     srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR,1)
     srv.bind(('127.0.0.1',9005)); srv.listen(1)
     def server():
         c,_ = srv.accept(); time.sleep(0.3)
         c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii',1,0))
         c.close()                                  # RST 关闭
     threading.Thread(target=server,daemon=True).start(); time.sleep(0.1)
     c = socket.socket(); c.connect(('127.0.0.1',9005)); time.sleep(0.6)
     try: print("read:", c.recv(10))
     except ConnectionResetError as e: print("read: ECONNRESET", e)
     EOF
     ```
  3. **源③向已关闭连接写**：客户端先 `recv` 到 0（EOF，服务器已 close），再 `send` → 第一次触发 SIGPIPE（Python 抛 BrokenPipeError；C 程序默认直接死）。
- **预期观察**：三种场景分别得到 ConnectionRefused / ConnectionResetError / BrokenPipeError；tcpdump 中 RST 报文特点是**无后续任何报文**（连接立即蒸发，无 FIN、无重传）。
- **判读与排错**：Python 默认忽略 SIGPIPE（解释器转异常），C 里复现源③需写 `signal(SIGPIPE, SIG_DFL)` 的对照程序（gcc 现场编译 10 行即可）；tcpdump 里区分 RST 的 TTL/路径可定位**注入源**（中间设备 vs 端点）。
- **优化与变体**：Q9：为什么"对端 shutdown(SHUT_WR) 半关闭后我继续写"**不**触发 RST？（半关闭≠关闭，读方向仍开——对照 B3 的 close/shutdown 表）；V：`ss -tan | grep 9005` 看不到任何状态行=连接已销毁；Q10：源④⑤（abort、中间设备）如何在不能复现时取证？（双端同抓 + TTL 跳数分析）。

## E1.6 · 半开连接的静默与检测

- **覆盖知识点**：B1#9（keepalive 2h 不够用）、A1#10（半开=一端已死另一端不知）。
- **目的**：用 iptables 模拟"单通"，观察发送方毫无知觉地写'成功'，理解心跳的必要性。
- **原理预告**：本端 send 只是拷入发送缓冲即返回；ACK 永远不来则重传直至超时（~15min），期间应用毫无痛感。
- **环境**：WSL2 + iptables（需 root；不可用则用 netns 替代方案）。
- **步骤**：
  1. 建立连接后，静默丢弃对端方向：`sudo iptables -A INPUT -p tcp --sport 9006 -j DROP`
  2. 客户端循环 `c.send(b'x')` 每秒打印"send ok"；
  3. 另开终端 `ss -ti dst :9006` 观察重传计数（`retrans`/`backoff` 增长）与 `unacked`；
  4. 恢复：`sudo iptables -D INPUT -p tcp --sport 9006 -j DROP`。
- **预期观察**：send 连续成功 N 秒（>10s）而无任何异常——"写成功"只代表进了本地缓冲；ss 显示未确认数据堆积、重传退避指数增长（1s→2s→4s...）。
- **判读与排错**：WSL2 的 iptables 若不可用（内核模块缺失）：改 `sudo tc qdisc add dev lo root netem loss 100%`（对整个 lo，记得 `tc qdisc del dev lo root` 清理），语义等价（全部丢弃）；判读核心=**应用层无感知期**的长短取决于重传策略而非应用。
- **优化与变体**：Q11：给两端加 `SOL_KEEPALIVE`（`c.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)` + `/proc/sys/net/ipv4/tcp_keepalive_intvl` 调小到 5s）后多久能检出？（探测若干次失败→ETIMEDOUT）；Q12：应用层心跳为什么比 keepalive 优？（能测出"进程活着但死锁"——对照 B3 心跳表）；清理提醒：实验后务必删规则，否则后续实验全被坑。

---

## 实验与知识点的对齐总结

| 实验 | 覆盖 B1 条目 |
|---|---|
| E1.1 | #1 #4 #12 #13 |
| E1.2 | #2 #15 |
| E1.3 | #10 #15 |
| E1.4 | #7 |
| E1.5 | #5 #6 #13 |
| E1.6 | #9 + A1#10 |

未覆盖条目（#3 #8 #11 #14 #16–20）为纯记忆型或属 T2/内核实现主题（persist 探测在 T2 的零窗口实验、4.4BSD 定时器无运行环境）——已在主题文件中标注衔接去向。
