# UNIX Network Programming, Volume 2: Interprocess Communications（第 2 版）深度笔记

# 书籍元信息

- **书名**：UNIX Network Programming, Volume 2: Interprocess Communications, 2nd Edition
- **作者**：W. Richard Stevens（Richard Stevens，UNIX 技术写作的一代宗师，另著有 TCP/IP Illustrated 三卷、APUE）
- **出版**：Prentice Hall PTR，1999；ISBN 0-13-081082-9（英文原版）；中文版《UNIX 网络编程 第 2 卷：进程间通信》
- **页数**：约 560 页（PDF 已验证 564 页）
- **定位**：与 Vol.1（Sockets 和 XTI，跨网络通信）互补，本书专注**单机之内**进程/线程间的通信与同步，是 POSIX/System V IPC 最权威的系统讲解。全书贯穿同一组生产者-消费者、客户-服务器示例，用同一基准程序在多种 IPC 机制间做对比（附录 A 性能测量），这是本书方法论上最大的特色：**不是 API 手册，而是用机制对比教会选型**。
- **配套源码**：书中所有程序基于作者的 `unpipc.h` 包装函数（首字母大写如 `Open`/`Mmap` 封装错误处理），原版源码可在随书网站获取。

## 全书结构脉络

五大部分 + 附录：

1. **Part 1 引言（Ch1–3）**：IPC 对象的三大正交维度——**持久性**（随进程/随内核/随文件系统）、**名字空间**、**fork/exec/exit 对 IPC 对象的影响**；POSIX IPC 命名规则（`/name`，`Px_ipc_NAME` 环境变量）；System V IPC 的 `key_t`/`ftok`、`ipc_perm`、标识符复用、内核限制。
2. **Part 2 消息传递（Ch4–6）**：管道与 FIFO → POSIX 消息队列 → System V 消息队列。
3. **Part 3 同步（Ch7–11）**：互斥锁与条件变量 → 读写锁（含用互斥锁+条件变量的实现、线程取消清理）→ fcntl 记录锁 → POSIX 信号量（含用 FIFO / 内存映射 I/O / System V 信号量三种自行实现）→ System V 信号量。
4. **Part 4 共享内存（Ch12–14）**：mmap 基础 → POSIX 共享内存（`shm_open`+`ftruncate`+`mmap`）→ System V 共享内存（`shmget`/`shmat`）。
5. **Part 5 远程过程调用（Ch15–16）**：Solaris Doors（同主机跨进程的快速过程调用〔已核·p.355：原文为 "the ability for a process to call a procedure (function) in another process on the same host"（p.361 补充：door_call "calls a server procedure that is executing in the address space of the server process"，且附录 A 将测得 doors 延迟最低）；原文无"进程内"之说，已改〕）与 Sun RPC（含批处理、广播、XDR、认证）。
6. **附录**：A 性能测量（各 IPC 机制吞吐/延迟对比）；B 线程入门；C 杂项（守护进程初始化等）；D 部分习题解答。

## 核心知识提炼

### 管道与 FIFO（Ch4）

- `pipe()` 返回两个 fd：fd[0] 只读、fd[1] 只写，内核维护环形缓冲（历史上容量 4096/512B/页大小不一，Pipe_BUF 保证写入原子性，Linux 默认 64KB 且可 `fcntl(F_SETPIPE_SZ)` 调整——后者超出本书年代）。
- 关键语义：**所有写端关闭后 read 返回 0（EOF）；所有读端关闭后 write 触发 SIGPIPE/EPIPE**。这是"传递 EOF"这一控制流信息的根基。
- 管道的局限：半双工、只能在有共同祖先（共享 file 结构）的进程间使用。跨进程传 fd 需借助 `sendmsg` 的 SCM_RIGHTS（本书 Ch15 Doors 一章也演示 descriptor passing）。
- `popen/pclose` = fork + exec shell + 管道的封装；`pclose` 中 waitpid 与 SIGCHLD 处理程序的交互是经典陷阱（wait 竞争导致返回 -1）。
- **FIFO（命名管道）**：`mkfifo` 在文件系统中有名字，无亲缘进程也能打开。坑：`open` 一个尚无写端的 FIFO 会**阻塞**（需 `O_NONBLOCK`，但非阻塞 open 的读写端语义不对称：只读非阻塞立即成功、只写非阻塞无读端则失败 ENXIO）。write 到 FIFO：≤PIPE_BUF 字节保证原子，超出则可能交错。
- 一个服务器多个客户（FIFO）的两种设计：每客户一个 FIFO（服务器打开客户 FIFO 回传）vs 广播/多路复用；书中强调**迭代型 vs 并发型服务器**在消息传递模型下的差别。

### System V 与 POSIX IPC 全对比（Ch2–3, 5–6, 10–11, 13–14）

这是本书的主轴，逐一对比三种对象（消息队列/信号量/共享内存）：

**命名与打开**
- System V：`ftok(路径, id)` 将 pathname 的 inode 设备号散列成 `key_t`，再由 `xxxget(key, flags)` 得到整数标识符。坑：ftok 只用 inode 低 16 位，不同文件可能碰撞；删除重建文件后 key 变化；标识符是**系统全局**的（ipcs 可见），无访问路径可言。
- POSIX：消息队列/信号量/共享内存用**名字**（`mq_open`/`sem_open`/`shm_open`），规则如同文件路径（必须以 `/` 开头、不能含多个 `/` 的可移植写法）；实现可能落在真实文件系统（Linux 挂载于 `/dev/mqueue`、`/dev/shm`）。更易管理、可 `ls`/`rm`。

**标识符语义与持久性**
- System V IPC 对象**随内核持久**：进程退出不释放，必须显式 `IPC_RMID`，否则泄漏到重启（经典事故源）。POSIX 消息队列同样随内核持久，需 `mq_unlink`。
- 两者都不能用 `open`+`fchown` 那样的常规文件权限模型精细控制（System V 用 `ipc_perm`，检查发生在 `xxxget` 时而非每次操作——与文件每次 open 检查不同）。

**消息队列**
- System V：`msgsnd/msgrcv`，消息 = 长 mtype + 正文；`msgrcv` 可按 type 正/负选择性接收（正=精确匹配、负=≤|type| 中最小）。坑：`msgsnd` 队列满默认**阻塞**，阻塞期间被信号中断时返回 EINTR（POSIX/SUSv3+ 与 Linux 语义）；经典 System V 实现则对被打断的 msgsnd/msgrcv **自动重启**（即使未设 SA_RESTART），两种行为都真实存在过——Stevens 强调的可移植性陷阱〔待核（已尝试回书，PDF 无法定位：原书仅记载 msgsnd/msgrcv 被捕获信号中断即返回 EINTR——p.132–133 "the calling thread is interrupted by a caught signal (in which case, an error of EINTR is returned)"，并在 p.149 的 SIGCHLD 例子中用重试循环处理 msgrcv 的 EINTR；全书未讨论 SA_RESTART 对 msgsnd/msgrcv 的作用，亦无"经典实现自动重启"之说，该差异无法据本书判定）〕；内核限制（msgmax 单条上限、msgmnb 队列字节上限、msgmni 队列数）在各系统差异极大且需重编内核调整（Linux 现已 `/proc/sys/kernel/msg*` 可调）。
- POSIX：`mq_send/mq_receive` 带**优先级**（0–MQ_PRIO_MAX-1，高优先先出，同级 FIFO）；`mq_notify` 可注册**信号/线程通知**实现异步到达通知（System V 队列做不到，只能阻塞 msgrcv 或轮询）；`mq_timedsend/receive` 超时版本。消息队列 + select/poll 的困难（fd 不是真正的文件描述符语义，System V 上 io 还会重排消息）——书中 6.9 节专门讨论。
- **Stevens 的著名结论**：消息队列相比管道+FIFO 或套接字并无性能优势，且存在上述怪异语义，**新应用不建议使用消息队列**（管道/Unix 域套接字更优）。这一定性至今仍被广泛引用。

**信号量**
- System V 信号量是**信号量集合**（`semget` 一次建 n 个），核心价值在 `semop` 的**原子多元操作**：操作数组一次执行，且可指定 `SEM_UNDO`（进程崩溃时内核自动回退调整量——防死锁的杀手锏）、`IPC_NOWAIT`、以及"若任一操作不可行则整体等待"的集合原子性（这是实现其他同步原语的基石）。Dijkstra P/V 即"测试递减/递增"：System V 下对应 `semop(-1)`/`semop(+1)`（书中 Ch10 用 System V 实现信号量即单条 semop，Fig 10.56/10.57，p.276–277），"等待 0"（`sem_op=0`）是 System V 信号量超出 P/V 的额外操作〔已核·p.220：原文为 P=wait（"originally it was called P by Edsger Dijkstra"，测试并递减）、V=post（递增）；p.286："the latter allows operations of only -1 (sem_wait) and +1 (sem_post)…also allow waiting for the semaphore value to be 0"——原笔记"P/V 需要 -1 与等零组合"为误记，已改〕；申请资源操作的 `undo` 结构与释放操作的配对是正确性关键。坑：信号量创建与初始化**不是原子的**（semget 与 semctl(SETVAL) 之间崩溃会让后来者拿到未初始化的信号量——书中给出文件锁辅助方案）；semaphore limits（semvmx=32767 等）。
- POSIX 信号量：`sem_open`（命名，返回 `sem_t*`）/ `sem_init`（可用 `pshared=1` 做进程间匿名信号量）/ `sem_wait/try_wait/timedwait/post`/`sem_getvalue`。语义简单（只有 P/V，无集合无 undo），出错返回 -1 并设 errno 而**不返回错误码**。Linux 早期用线程实现（`pshared` 命名信号量性能差），glibc 2.3+ 命名信号量改为 futex 实现。书中 Ch10 用 FIFO、内存映射 I/O、System V 信号量**三种方式手工实现 POSIX 信号量**，是理解信号量语义最好的练习。
- `sem_post` 是**异步信号安全**的，可在信号处理程序中调用——这使信号量成为信号处理与主循环交互（self-pipe 之外）的合法通道。

**共享内存**
- POSIX：`shm_open` 得到 fd → `ftruncate` 定长 → `mmap(MAP_SHARED)`。匿名映射：`mmap(NULL, len, PROT_RW, MAP_SHARED|MAP_ANONYMOUS, -1, 0)`（4.4BSD 风格，父子共享）；SVR4 老方法是 `open("/dev/zero")` 再映射。
- System V：`shmget(key, size, flags)` + `shmat`（挂载地址可选、只读挂载可选）+ `shmdt` + `shmctl(IPC_RMID)`。坑：**标记 IPC_RMID 后段并不立即消失**，要等最后一个 attach 脱离（nattch 归零）；因此惯用法是创建后立即 IPC_RMID，让内核在无人使用时自动回收（"自杀式删除"，POSIX shm 用 `shm_unlink` 同理）；书中 shmctl 仅给出 IPC_RMID/IPC_SET/IPC_STAT 三个命令，未述 SHM_LOCK/SHM_UNLOCK，更无任何 flush 操作（System V shm 不落盘、无 msync 等价物）〔已核·p.345：原文为 "Three commands are provided: IPC-RMID / IPC-SET / IPC-STAT"——原笔记"lock/flush 控制"有误，已改〕。
- 共享内存是**最快的 IPC**（无内核参与的数据拷贝，改一个字即对方可见），但**自身不带任何同步**——必须配消息队列/信号量/互斥锁/文件锁，这是 Ch12 的中心论点。

**总体比较**（贯穿全书的三维）：
| 维度 | System V | POSIX |
|---|---|---|
| 命名 | key_t + 整数 id | 路径名 |
| 打开权限检查 | 仅 xxxget 时 | 打开时 |
| 持久性 | 随内核（易泄漏） | 消息队列/shm/命名信号量均随内核，内存型信号量随进程；POSIX 三类"至少随内核，视实现可为随文件系统"〔已核·p.6–7：原文为 "Posix message queues, semaphores, and shared memory must be at least kernel-persistent, but may be filesystem-persistent, depending on the implementation"，Fig 1.3 中三者均为 kernel——原笔记"shm 随名字"无独立类别，已改〕 |
| 出错返回 | 0/-1 + errno（部分老实现无 errno） | -1 + errno（信号量）或返回错误码 |
| 复杂度 | 高（集合、undo、多命令） | 低（贴近直觉） |
| 可移植性 | 所有 Unix 都有 | 1990s 早期系统缺失，现已普及 |

### 记录锁 fcntl 与死锁（Ch9）

- `fcntl(fd, F_SETLK/F_SETLKW/F_GETLK, &flock)`：`flock` 结构指定 `l_type`(RDLCK/WRLCK/UNLCK)、`l_start/l_whence/l_len`（len=0 表示到 EOF，可为负）——**锁的是"字节区间"而非记录**，名字是历史误称。
- 关键语义：**锁与进程+文件描述关联**。(1) 进程终止或任意 fd 关闭时，该进程在该文件上的**全部**锁被释放（内核遍历该进程的 file 结构删锁）——"close 任一个 fd 就丢全部锁"是最大陷阱；(2) 锁**不可继承**到子进程（fork 不继承），但**跨 execve 保留**（进程 ID 不变、锁属进程，fcntl(2) 明文 "Record locks are preserved across an execve(2)"）；真正的陷阱是 CLOEXEC 交互：exec 时被关闭的是带 FD_CLOEXEC 的 fd，而按规则 (1) 关闭任一该文件的 fd 即释放其上全部锁——因此 CLOEXEC fd 在 exec 时关闭会连带释放该进程在该文件上的**全部**锁，即便还有其他未设 CLOEXEC 的 fd 存活；(3) 同一进程对同一区间重复加锁会**替换**而非递归；(4) 读锁共享、写锁互斥，且任一时刻一个字节区间上不能同时有读锁与写锁；(5) `F_SETLKW` 死锁检测：内核发现环形等待时选一个进程返回 EDEADLK。
- **建议锁（advisory）vs 强制锁（mandatory）**：默认建议锁只约束配合的程序，不合作进程照常读写——书中 9.4 用 `locknone` 演示无视锁的进程照样更新序列号导致交叉错误；强制锁（打开 setgid、关组执行位 + 挂载 mand）会让 read/write 被阻塞，但坑多（仅影响 read/write 不影响 mmap，且性能差），Linux 已弃用。
- `F_GETLK` 的返回坑：若存在冲突锁，flock 被改写为冲突锁信息（含持有者 pid），不冲突则 l_type=F_UNLCK；F_GETLK 与紧接的加锁之间有 TOCTOU 竞争，不要用它做"先测后加"。
- 锁的范围分裂/合并：相邻同类型锁自动合并，解锁会把相交锁**分裂**成多段；文件截断（truncate）会删除被截部分的锁。
- 死锁实践：F_SETLKW 的内核死锁检测只覆盖 fcntl 锁；多锁按**全局固定顺序**获取是唯一普适解。

### mmap 内存映射与同步（Ch12）

- `mmap(addr, len, prot, flags, fd, off)`：`MAP_SHARED`（写穿透到底层对象）vs `MAP_PRIVATE`（COW）。`munmap` 解除；**`msync(MS_SYNC/MS_ASYNC/MS_INVALIDATE)`** 是共享映射写回文件的唯一同步点——不 msync 也最终由内核回写，但对崩溃一致性无保证。
- 页对齐：off 与 addr 必须 sysconf(_SC_PAGESIZE) 对齐；映射长度按页向上取整，**尾页超出文件末尾的字节读写触发 SIGBUS**（书中 12.6 用 ftruncate 逐步扩文件并观察 ptr[i] 读出 0 或 SIGBUS 的实验，PDF 已验证）。信号处理程序从 SIGBUS 恢复需 siglongjmp。
- mmap 家族用途：内存映射文件（省一次 read 拷贝）、匿名共享内存（父子）、`/dev/zero` 映射（SVR4）、以及作为 POSIX shm 的实现底座。fork 时映射**继承**（shared 保持共享，private 各自 COW），exec 丢失——IPC 持久性框架的应用实例。
- 与 read/write 对比：随机访问小数据 mmap 快（无系统调用），顺序大文件 read/write 因预读往往不差；mmap 的缺页与 TLB 抖动是隐性成本。

### POSIX 信号量：匿名与命名（Ch10）

- `sem_init(&sem, pshared, value)`：pshared=1 时信号量可供**fork 出的进程**（先 init 再 fork）在共享内存中使用；`sem_open("name", ...)` 用于无亲缘进程，返回 `sem_t*`（勿 free，用 `sem_close`）。
- 命名信号量的引用计数坑：`sem_unlink` 后已打开的引用仍有效（类似文件 unlink），所以惯用法是"open 之后立即 unlink"，让信号量随最后一个 close 消失。
- `sem_wait` 可被信号中断（EINTR），重试循环必要；`sem_post` 异步信号安全；`sem_getvalue` 在有等待者时返回 0（POSIX 只保证非负或 0，不承诺精确计数，SUSv3 后规定 sem value 语义）。多生产者-多消费者环形缓冲区：三个信号量（mutex 用 1 值信号量替代、empty 计数、filled 计数）是标准解（书中 10.6 多缓冲示例）。

### 互斥锁/条件变量/读写锁/自旋锁；进程间共享（PTHREAD_PROCESS_SHARED）

- **互斥锁**：`pthread_mutex_lock/trylock/unlock`；生产者-消费者中"上锁-判断-操作-解锁"次序；**条件变量**必须配合循环（`while (条件不满足) pthread_cond_wait`）防虚假唤醒与多消费者竞争；`pthread_cond_wait` 内部原子地"放锁+睡眠"，被唤醒后重新持锁。**锁与等待的分离**（7.4）是本书名段：互斥锁用于"短时互斥"，条件变量用于"长时间等待某条件成立"，二者职责不可互换（拿互斥锁去自旋等待是错误设计）。
- **属性对象**：`pthread_mutexattr_setpshared(PTHREAD_PROCESS_SHARED)` + 把互斥锁放在共享内存中（mmap/MAP_ANONYMOUS 或 shm）→ **进程间互斥锁**，与信号量互为替代；条件变量、读写锁同理各有 `setpshared`。前提：所有进程映射**同一段物理内存**且偏移一致。
- **条件变量**：`signal`（至少唤醒一个）vs `broadcast`（唤醒全部，配合 while 重查）；`pthread_cond_timedwait` 用绝对时间（CLOCK_REALTIME，坑：系统调时会跳）。
- **读写锁**（Ch8）：`pthread_rwlock_*`（当时不属于 1996 年 Posix.1：由 Unix 98 定义，Aspen Group 1995 年开发，Posix 1003.1j 工作组制定中；其后续并入 POSIX 的具体时间线超出本书年代，PDF 无法核实——原笔记"2012 入 POSIX 2008"自身矛盾，已删）〔已核·p.178：原文为 "The functions that we describe in this chapter are defined by Unix 98 because read-write locks were not part of the 1996 Posix.1 standard"〕，读共享写独占；实现要点（书中用 mutex+cond 手写）：饥饿问题（写者饿死/读者饿死取决于唤醒策略）；线程取消时须 `pthread_cleanup_push` 恢复锁状态（Ch8.5 的 cancellation 处理是全书写得最细的工程细节之一）。
- **自旋锁**：本书年代属内核概念（用户态自旋浪费 CPU），在多核 + 持锁极短的场景才合理；现代 Linux 用户态通过 futex（见现代视角）实现了自适应的"先自旋后睡眠"互斥锁。

### robust 锁（现代补充，超出本书年代）

进程持锁期间崩溃 → 锁永不释放 → 其余进程死等，是 PTHREAD_PROCESS_SHARED 的经典灾难。POSIX.1-2008 引入 **robust mutex**：`pthread_mutexattr_setrobust(PTHREAD_MUTEX_ROBUST)`，持锁者死亡后，下一个 lock 返回 `EOWNERDEAD`，需调 `pthread_mutex_consistent()` 恢复一致性后 unlock（或直接 unlock 使锁永久损坏 ENOTRECOVERABLE）。POSIX 信号量的 robust 等价物：命名信号量无此语义（sem_post 崩溃残留问题依旧），需应用层心跳或改用 robust mutex。robust fcntl 锁不需要——内核自动释放进程的文件锁，这正是 fcntl 锁在多进程崩溃场景的相对优势。

### 信号：sigaction / 可重入 / 异步信号安全

- `signal` 语义历史上分歧（System V 复位为 SIG_DFL、可能不阻塞自身、不重启系统调用），**`sigaction` 是唯一可移植写法**：`sa_handler`/`sa_sigaction`、`sa_mask`（处理期间额外阻塞的信号集）、`SA_RESTART`（自动重启慢系统调用，程序级决策而非默认）、`SA_SIGINFO`（带 siginfo_t 与 ucontext）。`SIGPIPE` 的处理是网络/管道程序必做动作（忽略或捕获）。
- **可重入与异步信号安全**：信号处理程序在任意两条指令间插入执行，只能调用异步信号安全函数（write/_exit 等，APUE 的表）；绝不可在处理程序中调用 printf/malloc/free（malloc 持锁时被中断再 malloc → 死锁）。errno 竞争：处理程序中先保存后恢复 errno（除非不调用任何设 errno 的函数）。
- 访问共享变量：`volatile sig_atomic_t` 是唯一有写入原子性保证的类型；跨处理程序与主流程的状态传递标准手法是**设标志位 + 主循环检查**，或 self-pipe（pipe + O_NONBLOCK + select/poll）把信号事件汇入 I/O 多路复用。书中多处（mq_notify、线程目标）用到 `sigwait`/`sigwaitinfo` 同步等待信号的替代方案——不异步、无竞争，优先考虑。

### 线程与 fork：pthread_atfork

- `fork` 在多线程进程中的语义是最大陷阱：**子进程只有调用线程一个**，但它继承了**全部内存与全部锁的当前状态**——其他线程持有的 mutex/全局锁在子进程中**永远无人释放**。若子进程随后调用需要这些锁的函数（典型：malloc 使用堆锁、stdio 使用内部锁），立即死锁。
- 规则：**fork 之后子进程只应调用异步信号安全函数直到 exec**；要在子进程做更多事，唯一干净的出路是让 fork 专门发生在"没有其他线程持关键锁"的单线程阶段。
- `pthread_atfork(prepare, parent, child)`：prepare 在 fork 前由父进程调用（惯用法： acquiring 所有锁），parent/child 在 fork 返回前分别调用（释放锁）。它只能缓解显式已知的应用锁，**无法覆盖 libc 内部锁**，且多次注册按 LIFO/顺序执行的语义让它在复杂库组合下脆弱——实践中被视为"聊胜于无"，正确设计仍是 fork+exec。
- 相关：`exec` 会清空所有信号处理（恢复默认）并带走整个地址空间；线程与信号的全局语义（信号递送到进程，由未阻塞该信号的任一线程处理；`pthread_kill` 定向）决定多线程程序应在初始化时统一 `pthread_sigmask` 并用专门线程 `sigwait`。

### 守护进程与单例守护锁文件（附录 C）

- 经典 daemonize 序列：fork + 父退出（脱离 shell）、`setsid`（新会话首进程，失去控制终端）、再 fork（确保永不重获终端）、`chdir("/")`、`umask(0)`、关闭/重定向 0/1/2 到 /dev/null，工作目录与锁文件处理。
- **单例守护（write-lock 技巧）**：守护进程启动时 `open(锁文件, O_RDWR|O_CREAT)` 后立即 `fcntl(fd, F_SETLK, 写锁整个文件)`；拿不到锁说明已有实例，报错退出；**不写任何内容进锁文件，也不删除它**（删除引入竞态）。持锁到进程退出由内核自动释放——fcntl 锁"随进程消亡"的特性在这里恰好是正确语义（robust 的天然来源）。pid 可写入文件供诊断，但互斥本身靠锁不靠 pid 检查（pid 复用会误判）。

## 各 IPC 机制选型对比表

| 机制 | 数据拷贝 | 内核参与/性能 | 语义/同步 | 持久性 | 典型场景 |
|---|---|---|---|---|---|
| 管道 | 2 次（用户→内核→用户） | 快，流式字节 | 单向流，自带 EOF/SIGPIPE 流控 | 随进程 | 父子进程、shell 管线 |
| FIFO | 2 次 | 同管道 | 同上，命名可寻址 | 随进程（名字持久） | 无亲缘进程、客户-服务器请求队列 |
| System V 消息队列 | 2 次 | 中，且有系统级队列数/字节限制 | 消息边界 + 类型选择接收；无就绪通知 | **随内核**（易泄漏） | 遗留系统；Stevens 不推荐新用 |
| POSIX 消息队列 | 2 次 | 中（Linux futex 实现较好）〔待核（已尝试回书，PDF 无法定位：本书示例仅用 Solaris 2.6 与 Digital Unix 4.0B，Linux 的 POSIX 消息队列实现属 1999 年后之事，全书无 futex/Linux mqueue 实现内容可供核验）〕 | 优先级 + mq_notify 异步通知 + 超时 | 随内核（需 unlink） | 需要优先级消息与异步通知的队列 |
| System V 信号量 | — | 中（系统调用进入内核） | 集合原子操作 + SEM_UNDO 崩溃回退 | 随内核 | 复杂多资源互斥、老代码资源分配 |
| POSIX 信号量 | — | 快（无竞争时不进内核，Linux） | 纯计数 P/V；post 信号安全 | 命名随内核/匿名随内存 | 生产者-消费者计数、信号处理交互 |
| 互斥锁/条件变量（PROCESS_SHARED） | 0 | **最快**（无竞争不进内核） | 最丰富：优先级继承、robust、递归、超时 | 随共享内存段 | 多进程共享数据结构的细粒度同步 |
| fcntl 记录锁 | — | 慢（每锁一次系统调用，锁表开销） | 字节区间、建议性、崩溃自动释放 | 随进程 | 多进程文件协作、单例守护锁 |
| 共享内存（shm/mmap） | **0** | 最快的数据通道 | 无同步，需外配 | 随内存段/名字 | 大块高频数据（数据库缓冲、环形日志） |
| Doors / Sun RPC | 多次 | 中/慢（跨进程/跨机） | 函数调用语义、跨机 | 随服务 | 时代产物；今由 gRPC/本地套接字等替代 |

选型速记：**小消息流 → 管道/FIFO；大块共享数据 → 共享内存 + PROCESS_SHARED 互斥锁；需要崩溃安全 → fcntl 锁/SEM_UNDO/robust mutex；新代码不碰 System V IPC**。

## 现代视角：本书之后的新机制

- **futex（2002+，Linux）**：本书出版时 pthread 互斥还是用户态信号量/系统调用实现；futex 让无竞争路径纯用户态（一次原子 CAS），仅竞争时进内核等待，使互斥锁/条件变量成为最快的同步原语，也支撑了后来一切（含 POSIX 信号量在 glibc 中的重实现）。POSIX_PROCESS_SHARED 互斥锁因此从"理论可行"变为"实践最优"。
- **eventfd/timerfd/signalfd（Linux 2.6.22+）**：把"事件计数/定时/信号"统一成**可 select/poll/epoll 的 fd**，补上了本书时代 mq_notify 那样别扭的通知机制；signalfd 让信号处理回到统一 I/O 循环，self-pipe 技巧的现代替代。
- **memfd_create（2014, Linux）**：匿名内存获得**可传递的 fd**（无需文件系统名字），mmap 后即共享内存；结合 `MFD_CLOEXEC`/`MFD_ALLOW_SEALING`（seals 防截断，根治 mmap SIGBUS 崩溃问题——正对书中 12.6 的痛点），已成为进程间（及 VM/容器）共享内存首选，逐步取代 System V shm。
- **io_uring（2019+）共享环**：提交/完成环本身就是一对 mmap 的共享内存环形缓冲——把"共享内存 + 内存序 + fd 事件"融合成单一机制，是本书"管道 vs 共享内存"对立面的现代合体；registered buffers 进一步消去 I/O 数据拷贝。io_uring 的 SQ/CQ 环可视为本书环形缓冲示例（Ch10.6）的内核级直系后裔。
- **robust futex / PI futex**：EOWNERDEAD 语义的底层；`PTHREAD_MUTEX_ROBUST`、优先级继承（`PTHREAD_PRIO_INHERIT`，缓解优先级反转——本书提及的 Mars Pathfinder 教训的工程答案）。
- **O_CLOEXEC 普及**：本书年代靠逐 fd fcntl(FD_CLOEXEC)，新代码一律 open 时带 O_CLOEXEC（尤其配合 fork+exec 的守护进程）。
- **System V IPC 的现状**：仍在（Posix.1-1996 未定义、由 Unix 98/SUS 强制要求〔Fig 1.5〕，ipcs/limits 仍存在；审计所指 SUS 的 XSI 选项为 SUSv3 后术语，超出本书年代）〔已核·p.9：原文为 Fig 1.5 中 System V message queue/semaphore/shared memory 的 Posix.1-1996 列均为 "(not defined)"、Unix 98 列均为 "mandatory"——原笔记"POSIX 保证"有误，已改〕，但新项目应选 POSIX + memfd + eventfd 组合；消息队列的"优先级+通知"生态位多被 ZeroMQ/NATS 或 Redis Streams 取代。

## 推荐精读章节

1. **Ch1 §1.3–1.4 持久性与 fork/exec 影响**：全书分析框架，读懂后一切 IPC 讨论有了坐标系。
2. **Ch4 管道与 FIFO**：字节流语义、原子性边界、多客户服务器模式——基本功。
3. **Ch7 互斥锁与条件变量 + Ch10 POSIX 信号量**：同步的两大支柱；Ch10 的三种信号量自实现是全书最好的思维训练。
4. **Ch9 记录锁**：fcntl 锁与描述符/进程的关系、"close 任意 fd 丢全部锁"等坑，多进程文件协作必读。
5. **Ch12 共享内存引论**：mmap/msync/SIGBUS/匿名映射，配合 Ch13 `shm_open` 流程。
6. **Ch3 System V IPC 概论**：ftok、ipc_perm、标识符复用——维护遗留系统时的导航图。
7. **附录 A 性能测量**：各机制吞吐对比及"如何测 IPC 性能"的方法论本身。
8. 选读：Ch15 Doors（Solaris 已死但其"同主机跨进程快速过程调用"思想活在 io_uring/本地 RPC 中〔已核·p.355：原文为 "the ability for a process to call a procedure (function) in another process on the same host"——"进程内"与原书不符，已改〕）；Ch16 Sun RPC（理解 ONC/XDR 历史与 gRPC 的先声）。
