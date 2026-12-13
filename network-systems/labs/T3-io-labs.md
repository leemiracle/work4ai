# T3 · I/O 模型与高并发服务器实验集

> 对应主题：[T3-io-models-and-concurrent-servers.md](../knowledge/topics/T3-io-models-and-concurrent-servers.md)（覆盖知识点指其 B1 表条目号）。环境准备见 [README.md](README.md)。纪律：本机（WSL2）结论止于**行为观察级**——机制存在性、相对差异成立；绝对性能数字不作生产结论（README 纪律 1）。

## E3.1 · 五种 I/O 模型最小程序对照（同任务五种写法）

- **覆盖知识点**：B1#1（两阶段与同步/异步判据）、B1#27（O_NONBLOCK/EAGAIN）。
- **目的**：把 A2 的"两阶段矩阵"跑成肌肉记忆——同一件"读 32 字节"的事，用阻塞/非阻塞/复用/信号驱动/异步 aio 五种写法各做一遍，观察等待点位置与 EAGAIN 语义。
- **原理预告**：五种写法的**输出相同**，差异全在"阶段①在哪里等"：阻塞等在 read；非阻塞轮询 EAGAIN；复用等在 poll；信号驱动等在 pause（SIGIO 到达后再 read）；aio 连 read 都不调——aio_suspend 等的是"完成"（含内核→用户拷贝）。
- **环境**：WSL2 + gcc（build-essential）。
- **步骤**：
  1. 一键编译并顺序运行五种模型：`bash labs/scripts/t3-five-models.sh`（脚本内嵌单个 C 文件，`./t3-five-models <1..5>` 选模型；1=阻塞 2=非阻塞 3=poll 复用 4=信号驱动 5=POSIX aio）。
  2. 依次运行 1→5，对照输出与每个模型打印的"等待点"标签。
  3. 变体观察：`strace -e trace=read,poll,pause,aio_suspend,sigaction ./t3-five-models 4` 看信号驱动版的真实 syscall 序列。
- **预期观察**：
  ```
  [model 1 blocking ] waiting in read()      ... got 32 bytes: <内容>
  [model 2 nonblock ] polling EAGAIN x N     ... got 32 bytes: <同内容>
  [model 3 poll    ] waiting in poll()       ... got 32 bytes: <同内容>
  [model 4 sigio   ] waiting in pause()      ... got 32 bytes: <同内容>
  [model 5 aio     ] waiting in aio_suspend()... got 32 bytes: <同内容>   ← 完成通知=已含拷贝
  ```
  非阻塞版在数据未到时可见若干次 EAGAIN 轮询（脚本内 sleep 制造窗口）。
- **判读与排错**：模型 4 无输出卡住 → O_ASYNC/F_SETOWN 设置顺序（先 signal/sigaction 再 fcntl）；模型 5 链接失败 → 确认 `-lrt`（老 glibc 需要）；模型 2 立刻成功 → 父进程写得太早，属正常（轮询窗口消失）。**行为级结论**：五者数据面等价、等待点不同；模型 5 是唯一"返回即已拷贝完成"的（B1#1 判据的实证）。
- **优化与变体**：Q1：把模型 3 的 poll 换成 select（fd 单个，语义差异不可见——体会"单 fd 时复用无收益"）；Q2：模型 2 的轮询加 `sched_yield()` 对比忙等的 CPU 占用（`time -v` 或 top）；V：`strace -c ./t3-five-models 2` 对比 `1`，看非阻塞版的 read 调用次数放大；Q3：为什么模型 4 的信号处理器里不直接 read 而只置 flag？（B1#16 异步信号安全——本例在 pause 返回后 read）。

## E3.2 · select / poll / epoll 基准对比（64/512/1024 fd 三档）

- **覆盖知识点**：B1#3（就地改写+重建）、B1#4（FD_SETSIZE）、B1#9（O(就绪数)）。
- **目的**：实测三个复用器的单次调用开销随**总 fd 数**的增长曲线，验证"select/poll O(n)、epoll O(就绪数)"的机制差异。
- **原理预告**：select/poll 每次都要把全部 fd 拷进内核并全量扫描——N 变大代价线性涨；epoll 的注册在内核持久，wait 只返回就绪链表——N 涨、就绪数不变则代价近似平坦。
- **环境**：WSL2 + python3（select 模块含三者；无需编译）。
- **步骤**：
  1. `bash labs/scripts/t3-mux-bench.sh`（内嵌 Python：建 N 对 socketpair，仅 1 个可读，三种复用器各跑 2000 次零超时等待取均值；N=64/512/1024 三档）。
  2. 记录每档三种复用器的单次 wait 微秒数。
  3. 复跑 2–3 次取稳定形态（首跑含页错误/预热，弃首跑）。
- **预期观察**（形态而非精确值）：
  ```
  N=64   : select ≈ poll ≈ epoll         （同一量级，都很快）
  N=512  : select ≈ poll ↑（~8x of 64）   epoll ≈ 持平
  N=1024 : select/poll 继续线性涨          epoll 仍持平
  ratio  : epoll(1024)/epoll(64) ≈ 1x     select(1024)/select(64) ≈ 8–16x
  ```
- **判读与排错**：曲线区分不出 → 检查脚本是否真的把 N 个 fd 都注册进了每次调用（select 要每轮重建 fd_set——这本身就是要测的代价）；1024 档 select 偶发崩溃/错乱 → 撞 FD_SETSIZE 边界（B1#4，Python 的 select 内部同样受 1024 限制，报 `ValueError` 或行为异常即证据）；WSL2 定时器噪声大 → 看**数量级与斜率**，不看单点。**性能观察级结论**：斜率差异（线性 vs 平坦）成立；绝对差值不作生产依据。
- **优化与变体**：Q4：把"1 个可读"改成"128 个可读"，epoll 代价怎么变？（随**就绪数**线性——O(就绪数) 的另一面）；Q5：`ulimit -n` 调到 4096 后跑 N=2048 档，select 会怎样？（FD_SETSIZE 越界——Python select 直接报错，实证 B1#4）；V：`python3 -c "import select; print(select.EPOLLIN)"` 确认 epoll 可用。

## E3.3 · ET 漏读事故复现（不循环读到 EAGAIN → 数据滞留）

- **覆盖知识点**：B1#2（ET 必须读到 EAGAIN）、B1#10（LT/ET 通知条件）。
- **目的**：亲手制造"ET 读一次就走 → 缓冲区残留 → 对端不再发 → 数据无限滞留"的经典事故，再用两种修法对照。
- **原理预告**：ET 只在状态跃迁（无→有）时通知一次。两次 send 在服务端 epoll_wait 之间到达，内核合并为一次"有数据"跃迁；只 read 一次留下的残留，不会再触发任何事件。
- **环境**：WSL2 + python3。
- **步骤**：
  1. `bash labs/scripts/t3-et-lostread.sh`（内嵌 Python：socketpair + EPOLLIN|EPOLLET；对端一次连发 2×100 字节；服务端只 read(64) 一次，然后静等 1.5s 打印滞留；随后演示修法 A：LT 模式、修法 B：ET+循环读到 EAGAIN）。
  2. 对照三个阶段（事故/修法 A/修法 B）的输出与滞留字节数。
- **预期观察**：
  ```
  [事故 ET 读一次 ] 本轮读到 64 B，缓冲区滞留 136 B，此后 1.5s 无任何事件 ← 数据卡死
  [修法A LT      ] 读 64 B 后下一轮 epoll_wait 立刻再报可读 → 继续读完
  [修法B ET+循环 ] 循环 read 直至 BlockingIOError(EAGAIN)，滞留 0 B
  ```
- **判读与排错**：事故段 1.5s 后又有事件 → 两次 send 之间隔了 epoll_wait（跃迁发生了两次）——在两次 send 间加 `time.sleep(0.2)` 保证落在同一窗口；修法 B 报 `BlockingIOError` 未捕获 → 这正是终止条件，捕获计数即"排空证据"。**行为级结论**：ET 的通知语义=跃迁而非状态（B1#2/10 的可证伪验证）。
- **优化与变体**：Q6：事故段里对端再补发 1 字节，滞留数据出来吗？（出来——新跃迁触发，但依赖对端行为，不可靠性正是事故本质）；Q7：把 fd 设为阻塞后跑修法 B 会怎样？（最后一次空 read 卡死整个循环——B1#2 后半句的实证，可用 timeout 参数兜住观察）；V：注册时去掉 `EPOLLET` 跑事故段（即修法 A）对照事件计数。

## E3.4 · EPOLLONESHOT 多线程竞争演示（开/关对照）

- **覆盖知识点**：B1#11（ONESHOT 防竞争+MOD 重挂）、B1#25（多线程事件竞争）。
- **目的**：两worker 线程共享同一 epfd：不开 ONESHOT 时同一 fd 的事件可被两线程先后取走、各自读到"半条消息"；开 ONESHOT 后单线程独占，处理完 MOD 重挂。
- **原理预告**：epoll_wait 返回的是事件副本——同一 fd 的同一批就绪数据可被多个等待者竞争 read；无 ONESHOT 时两线程对同一 fd 各 read 一部分，消息拼装交错损坏。ONESHOT 把 fd 置为"一次性"，第二线程拿不到它。
- **环境**：WSL2 + python3（threading + epoll）。
- **步骤**：
  1. `bash labs/scripts/t3-oneshot-race.sh`（内嵌 Python：2 个 worker 线程各自 epoll_wait；主线程反复向 connfd 写一条 200B "消息"（分 2 片发）；对照组无 ONESHOT，实验组 ONESHOT+处理完 MOD；各跑 300 轮统计"同一条消息被两线程分读"的次数）。
  2. 记录两组的竞争计数与拼装完整率。
- **预期观察**：
  ```
  [无 ONESHOT ] 竞争次数 ~dozens/300，若干消息两线程各得碎片（完整性 < 100%）
  [ONESHOT+MOD] 竞争次数 0，300/300 消息由单线程完整拼装
  ```
- **判读与排错**：对照组竞争次数为 0 → GIL 使线程切换粒度太粗：把消息加大（2×4KB）或在两片之间 `sleep(0.001)` 拉开窗口；实验组消息丢失 → MOD 重挂遗漏某分支（异常路径也要 MOD——这正是 B1#11 纪律）。**行为级结论**：ONESHOT 的作用对象是"fd 事件的所有权"而非数据本身；Python 下竞争被 GIL 掩盖是观察噪声，C 下更剧烈（判读时以"0 vs >0"的定性差异为准）。
- **优化与变体**：Q8：ONESHOT 后忘记 MOD，下一轮消息能读到吗？（不能——静默死，衔接 B2 第一条排错路径）；Q9：改用"每线程一个独立 epfd、connfd 固定归属"的方案还要 ONESHOT 吗？（不要——所有权由架构保证，这正是主从 Reactor 的思路）；V：`/proc/<pid>/status | grep Threads` 确认线程数。

## E3.5 · C10K 每连接内存实测（RSS 增量 / fd 内核内存）

- **覆盖知识点**：B1#14（C10K 本质=每连接内存+syscall 成本）、B1#26（RLIMIT_NOFILE 是门票）。
- **目的**：把"C10K 本质是资源问题"变成数字：一万条空闲连接吃掉多少用户态内存与内核内存。
- **原理预告**：Reactor 模型下每连接成本 = 连接对象+缓冲（用户态，KB 级）+ struct socket/tcp_sock/socket buffer（内核态，KB 级）；对照 thread-per-conn 的默认栈预留（`ulimit -s`×10000）即可见模型差距。
- **环境**：WSL2 + python3；`ulimit -n` 先调 `ulimit -n 65535`（B1#26）。
- **步骤**：
  ```bash
  python3 - <<'EOF'
  import socket, select, os, resource
  resource.setrlimit(resource.RLIMIT_NOFILE, (65535, 65535))
  def rss(): return int([l for l in open('/proc/self/status') if 'VmRSS' in l][0].split()[1])
  srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
  srv.bind(('127.0.0.1', 9305)); srv.listen(21000)
  ep = select.epoll(); ep.register(srv.fileno(), select.EPOLLIN)
  conns = []                                  # 必须持有 conn 对象的引用：被 GC 即关 fd
  r0 = rss()
  for _ in range(10000):                      # 拉起 1 万条空闲连接
      c = socket.socket(); c.connect(('127.0.0.1', 9305)); c.setblocking(False)
      conn, _ = srv.accept(); conns.append(conn)      # 不留引用 → 语句结束即被 GC，fd 立刻关闭
      ep.register(conn.fileno(), select.EPOLLIN)
      c.close()
  import time; time.sleep(0.5)
  print(f"用户态 RSS 增量: {rss()-r0} KB ≈ {(rss()-r0)/10000:.1f} KB/conn")
  print(open('/proc/net/sockstat').read())     # 内核 TCP 内存（页为单位）
  EOF
  ```
  （客户端对象即时 close；服务端 conn 对象存入 `conns` 列表保活——只留 fd 不留对象引用的话，CPython 引用计数会在语句结束后立刻回收 socket 并关闭 fd，"一万条连接"瞬间归零，这是本实验最大的坑。）另开终端：`grep -E "TCP|sock" /proc/slabinfo | head`（需 root）看每 sock 对象字节数；`ulimit -s` 读线程栈默认值，手算 10000 线程的预留上限。
- **预期观察**：用户态增量约 **2–6 KB/conn**（Python 对象较 C 膨胀数倍；C 实现可低至数百字节）；`/proc/net/sockstat` 的 `tcp mem`（页）上涨 ≈ 每连接数 KB；`ulimit -s` 典型 8192KB——**thread-per-conn 一万条的栈预留即 ~80GB 虚拟内存量级**（实际按触触碰页，但上限摆在那）。
- **判读与排错**：connect 报 `Too many open files` → 临时端口或 RLIMIT_NOFILE（先 `ulimit -n`、再查 `ip_local_port_range`——环回上四元组可复用不同源端口）；slabinfo 无权限 → sudo 或只看 sockstat；RSS 增量为负/0 → 先确认 `conns` 列表真的持有全部 conn 对象（对象被 GC 会立刻关 fd，连接数实为 0——本实验头号坑），排除后再考虑延迟分配，加 `time.sleep` 与第二轮测量。**行为观察级结论**：每连接成本是 KB 级的**乘法**问题（×10000 → 数十 MB），线程模型乘的是 MB 级——数量级差异即结论，绝对值不作生产依据。
- **优化与变体**：Q10：把连接对象换成 `__slots__` 类或 C 结构估算，每连接能压到多少？（紧凑对象+固定缓冲=百字节级，Nginx 路线）；Q11：连接数到 20000 会先撞什么？（fd 上限或临时端口——B1#26 的两个旋钮）；V：`ss -s` 看汇总；Q12：epoll_wait 每轮 timeout=0 轮询 1 万连接的 CPU 对照 timeout=None（syscall 成本面）。

## E3.6 · sendfile vs read+write 的 syscall 计数（strace -c）

- **覆盖知识点**：B1#23（sendfile 零拷贝、readv/writev）、B1#14（减少 syscall 成本）。
- **目的**：用 strace -c 量化"read+write 循环"与"sendfile"传输同一文件的系统调用数与字节拷贝路径差异。
- **原理预告**：read+write：每块两次 syscall + 数据走"页缓存→用户缓冲→socket 缓冲"两次拷贝；sendfile：一次 syscall、页缓存→socket 直通（免用户态往返）。
- **环境**：WSL2 + strace + python3。
- **步骤**：
  1. 备 20MB 测试文件：`dd if=/dev/zero of=/tmp/t3.bin bs=1M count=20`。
  2. 起两版一次性服务器（各传 20 次即退出）：
     ```bash
     # A 版：sendfile（Python socket.sendfile 底层即 os.sendfile）
     strace -c -f python3 -c "
     import socket
     s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
     s.bind(('127.0.0.1',9306)); s.listen(1); c,_=s.accept()
     with open('/tmp/t3.bin','rb') as f:
         for _ in range(20): f.seek(0); c.sendfile(f)
     c.close()"
     # B 版：read+write 循环（8KB 块）
     strace -c -f python3 -c "
     import socket
     s=socket.socket(); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
     s.bind(('127.0.0.1',9307)); s.listen(1); c,_=s.accept()
     for _ in range(20):
         with open('/tmp/t3.bin','rb') as f:
             while True:
                 b=f.read(8192)
                 if not b: break
                 c.sendall(b)
     c.close()"
     ```
     （客户端：另开终端 `for i in $(seq 20); do nc -q1 127.0.0.1 9306 >/dev/null; done`——或脚本内自连。）
  3. 对比两份 strace -c 汇总里 read/write 与 sendfile 的调用次数与总时间占比。
- **预期观察**：B 版 `read`+`write`(sendto) 各 ~2560 次（20MB/8KB×20）；A 版 `sendfile` ~20 次、read/write 为 0——**syscall 数差两个数量级**；A 版无用户态数据拷贝（拷贝路径差异须读原理，strace 不可见——判读时注意这条边界）。
- **判读与排错**：nc 客户端未消费导致 server 阻塞 → 客户端重定向到 /dev/null 并 `-q1`；strace -c 无 sendfile 行 → Python 版本走了回退路径（`socket.sendfile` 无 os.sendfile 时退化为 send——用 `strace -e trace=sendfile` 单独确认）；时间列噪声大 → 只取**调用次数**为结论（行为级），时间仅参考。
- **优化与变体**：Q13：B 版块大小改 64KB/1B，syscall 数怎么变？（与块大小成反比——syscall 成本是 per-call 的）；Q14：为什么说 sendfile 顺带省了用户缓冲的内存？（数据不过用户态——衔接 E3.5 的每连接内存）；V：`strace -e trace=%memory,file` 看 mmap 变体；Q15：readv/writev 在"响应头+体两缓冲"场景省了什么？（两次 write 合一次——B1#23）。

## E3.7 · self-pipe 统一事件源（信号进 epoll 循环）

- **覆盖知识点**：B1#16（异步信号安全）、B1#17（统一事件源）、B1#24（信号不排队、循环处理）。
- **目的**：实现 [11] 的统一事件源最小版：SIGUSR1/SIGALRM 处理器只写管道 1 字节，epoll 同时监听管道与 socket，事件循环统一分发——验证"信号与 I/O 事件汇入同一循环"。
- **原理预告**：处理器内只 `os.write(pipe_w, b'\x01')`（异步信号安全的全部工作）；epoll 报管道可读 → 读空字节 → 主循环按位分派动作。信号不排队 → 一次写 1 字节即可表达"至少发生一次"，循环读空（B1#24 同款纪律）。
- **环境**：WSL2 + python3。
- **步骤**：
  ```bash
  python3 - <<'EOF' &
  import socket, select, signal, os, time
  pr, pw = os.pipe(); os.set_blocking(pw, False)
  srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
  srv.bind(('127.0.0.1', 9308)); srv.listen(4); srv.setblocking(False)
  def on_sig(s, f): os.write(pw, b'\x01')          # 处理器唯一动作：写字节（安全白名单内）
  signal.signal(signal.SIGUSR1, on_sig); signal.signal(signal.SIGALRM, on_sig)
  ep = select.epoll(); ep.register(pr, select.EPOLLIN); ep.register(srv.fileno(), select.EPOLLIN)
  signal.alarm(2); t0 = time.time()
  while time.time() - t0 < 6:                        # 事件循环：I/O 与信号同一分发点
      for fd, ev in ep.poll(1.0):
          if fd == pr:
              n = len(os.read(pr, 64)); print(f"[{time.time()-t0:4.1f}s] signal 事件 x{n}")
          else:
              c, _ = srv.accept(); c.close(); print(f"[{time.time()-t0:4.1f}s] conn 事件")
  EOF
  sleep 1; nc -q0 127.0.0.1 9308 </dev/null; kill -USR1 <该PID>; sleep 3
  ```
  （后台 PID 用 `jobs -p` 或重定向脚本取。）观察三类事件（conn/USR1/ALRM）在同一循环里按到达顺序打印。
- **预期观察**：输出交替出现 `conn 事件` 与 `signal 事件`（ALRM 在 ~2s 处、USR1 在你 kill 的时刻）——**同一事件循环、同一次 epoll_wait 分发**；若在信号到达的同一轮有连接，两者并列输出。
- **判读与排错**：kill -USR1 报无进程 → 后台 PID 捕获方式改 `echo $!`；信号无输出 → Python 信号处理器只在主线程字节码间隙执行——若事件循环阻塞在 C 层会延迟（本例 poll 1s 超时保证回流，判读时知道这是 Python 运行时差异，C 的 self-pipe 无此限制）；连发 3 次 USR1 只见 1 次事件 → 信号不排队、合并写 3 字节——`x3` 计数即是证据（B1#24）。**行为级结论**：统一事件源成立——信号被降格为"管道上的可读事件"。
- **优化与变体**：Q16：把处理器改成 print 会怎样？（Python 掩盖差异；C 下即违反 B1#16——对照 E3.1 模型 4 的纪律）；Q17：〔延伸〕用 `signalfd` 替换 self-pipe：`signal.sigwait`/signalfd 把信号直接变 fd，省一层管道——WSL2 内核支持，改写并对比；V：`strace -e trace=write,pipe2,epoll_wait` 看字节写入与事件分发次序；Q18：alarm 改成 0.5s 周期 + 升序链表超时踢连接（[11] Ch.11 的完整定时器形态，作为课程设计级变体）。

---

## 实验与知识点的对齐总结

| 实验 | 覆盖 B1 条目 | 级别 |
|---|---|---|
| E3.1 | #1 #27 | 行为 |
| E3.2 | #3 #4 #9 | 性能（相对差异） |
| E3.3 | #2 #10 | 行为 |
| E3.4 | #11 #25 | 行为 |
| E3.5 | #14 #26 | 性能（数量级） |
| E3.6 | #23 #14 | 行为+计数 |
| E3.7 | #16 #17 #24 | 行为 |

未覆盖条目为纯记忆型或无 WSL2 运行环境：#5/#7/#8（select timeout 剩余时间改写、EALREADY、ECONNABORTED——select 方言属跨平台历史行为，可在 macOS/Solaris 对照环境做，标〔需扩展环境〕）；#12（EPOLLHUP 恒上报已并入 E3.3 判读参考）；#15（定时器三实现复杂度是数据结构推导，无运行验证必要——Q18 给实现方向）；#18–22（架构模式与日志属设计级，E3.4/E3.7 提供其构件的行为验证）；#28（sigwait 专线程见 Q17 延伸）。io_uring 全部标〔延伸〕不设实验（WSL2 内核 5.15+ 名义支持但版本差异大，留专门环境）。

**〔需扩展环境〕清单**：E3.2 的 Q5 跨平台 select 方言对照（macOS/BSD）、E3.4 的 C 语言版竞争放大（GIL 掩盖效应需原生多线程）、io_uring 实验族（独立内核版本要求）。
