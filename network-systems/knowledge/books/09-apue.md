# Advanced Programming in the UNIX Environment（UNIX 环境高级编程，第3版）

- **作者**：W. Richard Stevens & Stephen A. Rago（第3版，2013，Addison-Wesley；第1版（1992）为 Stevens 独著，第2版（2005）由 Rago 修订——Stevens 已于 1999 年去世）
- **定位**：Unix 系统编程的"底座书"——文件、进程、信号、线程、终端、守护进程的全部规范语义与陷阱。与 UNP 卷1/卷2 构成 Stevens 三部曲：**APUE 教你单机系统编程，UNP1 教网络，UNP2 教 IPC**。
- **适合谁**：所有写 C/C++/系统层代码、或需要理解容器 runtime/数据库/语言虚拟机底层行为的工程师。

## 全书结构脉络（第3版，21 章）

1. **UNIX 基础**（Ch.1–2）：体系、登录 Shell、文件与目录、I/O 原语、进程与线程概览、错误处理约定
2. **标准 I/O 与文件系统**（Ch.3–4）：文件 I/O、文件共享模型、原子操作、stat 族
3. **标准库**（Ch.5）：stdio 缓冲三模式
4. **系统数据与进程环境**（Ch.6–7）：口令文件、环境变量、main 启动与终止、内存布局
5. **进程控制**（Ch.8–10）：fork/exec/wait、竞态、会话与控制终端、信号
6. **终端与高级主题**（Ch.18–19）：终端 I/O、伪终端 pty〔已核·p.383/671/715：原文为"11. Threads"、"18. Terminal I/O"、"19. Pseudo Terminals"——Ch.11 是线程章，非终端主题〕
7. **线程**（Ch.11–12）：线程同步原语与信号交互〔已核·p.383/425/534：原文为"11. Threads"、"12. Thread Control"，Ch.15 是"15.2 Pipes"——"Ch.15 前后"无依据〕
8. **IPC**（Ch.15–17）：管道/FIFO、System V/POSIX IPC（UNP2 深化的概览版）
9. **守护进程与杂项**（Ch.13/14/20–21）：syslog、高级 I/O（readv/mmap）、数据库库、与网络通信概览

（实际第3版：Ch.11 线程、Ch.12 线程控制、Ch.13 守护进程、Ch.14 高级 I/O、Ch.15–17 IPC、Ch.18 终端 I/O、Ch.19 伪终端、Ch.20–21 数据库库/网络 IPC 概览——上面按主题重组。）

## 核心知识提炼

### 1. 文件 I/O 与共享模型（Ch.3 精髓）

- 五个原语：open/read/write/lseek/close。文件描述符=进程级句柄，指向内核 file 表项（含 offset 与 status flag），再指向 v-node/inode。
- **共享语义**：父子进程共享同一 file 表项（共享 offset——重定向与 shell 管道的根基）；独立 open 各有 offset。dup/dup2/fcntl(DUPFD) 复制 fd 共享表项。
- 原子操作：O_APPEND 保证 seek+write 原子（多进程追加日志的前提）；pread/pwrite 原子定位读写。
- 每进程 OPEN_MAX 限制（§2.5，p.43）；write 到管道满会阻塞（慢系统调用，§14.2）、文件系统满会部分写入（§14.7）——属 Ch.14–15 语义。〔已核·p.481/523：原文为"no room in the pipe"（慢调用阻塞场景）；"delayed allocation"全书零出现，非本书术语〕
- `O_CREAT|O_EXCL` 原子"不存在则创建"——锁文件单例检测的标准写法。

### 2. 文件与目录（Ch.4）

- stat 族逐字段：st_mode 的 7 种文件类型、权限位、setuid/setgid/sticky；umask 与权限计算的"反码"关系。
- 硬链接与符号链接：link/unlink/rename；**unlink 打开中的文件**（临时文件惯用法：open→立即 unlink→用 fd 到进程退出）——Linux 命名空间与容器镜像层数据的根基。
- 目录遍历、文件时间戳三元组（atime/mtime/ctime 各自何时变）、设备号（主/次）。

### 3. 标准 I/O 库（Ch.5）

- 三种缓冲：全缓冲（默认文件）、行缓冲（终端）、无缓冲（stderr）。**setvbuf 必须在首次 I/O 前调用**。
- fflush/fseek/ftell/rewind 的 offset 语义；`ftello/fseeko` 处理大文件 off_t；临时文件 tmpfile（原子创建+自动 unlink）。
- 经典陷阱：**fork 之前未 fflush 的 stdio 缓冲会被子进程复制一份**导致输出重复；混合 fileno 的 raw write 与 stdio 也会乱序。

### 4. 系统数据文件与进程环境（Ch.6–7）

- /etc/passwd、shadow、group、hosts 的 API（getpwnam/getpwuid——建议每次整条获取，反向索引无标准）；nsswitch 的可插拔顺序。
- environ 全局变量与 getenv/setenv；**环境只能被子进程继承，修改父进程环境不可能**（shell 配置文件要 source 的原因）。
- C 程序内存布局：text/data/bss/heap/stack；共享库 mmap 区；size 命令；setjmp/longjmp 的非局部跳转语义（volatile 变量、栈帧回收规则）。
- main 启动链：exec 装载→运行时启动例程（链接器设置）→ main；退出路径五条；atexit LIFO 处理器（exit 调用而 _exit 不调用——**fork 子进程里用 _exit 避免触发父进程的 atexit/flush 的原因**）。

### 5. 进程控制（Ch.8 核心中的核心）

- fork 语义：子进程得到父进程数据/堆/栈的**副本**（现代 COW 实现），共享正文段与 file 表项；返回值两次区分父子；**fork 之后 fd、信号处置、COW 内存各自如何继承**是反复考的点。
- 写时复制（COW）的意义：fork+exec 组合的廉价化——这正是 shell/多进程服务器（nginx master-worker、Redis RDB 子进程）的模型基础。
- exec 六函数族：路径/文件/PATH 搜索 × argv 列表/数组 × 环境。exec 后保留：fd（除非 FD_CLOEXEC）、已忽略/默认的信号处置、进程 ID、未决信号集、fcntl 记录锁、interval timer（itimer）；重置为默认：捕捉的信号处置；System V 共享内存跨 exec 脱离。对照 fork：子进程未决信号集为空、不继承记录锁与 itimer。
- wait/waitpid：僵尸态消除；WNOHANG 轮询 vs SIGCHLD + 循环 waitpid（**循环**是关键——多个子进程同时退出信号不排队）；WEXITSTATUS 宏族。
- 竞态条件：fork 后父子执行顺序不定，需同步机制（信号、管道、轮询 TELL_WAIT 范式）。
- system 的正确实现：fork+exec+/bin/sh+waitpid，必须忽略 SIGINT/SIGQUIT 并阻塞 SIGCHLD——书中给出教科书级实现。〔已核·p.367（§10.18）：原文为"POSIX.1 requires that system ignore SIGINT and SIGQUIT and block SIGCHLD"〕

### 6. 进程关系（Ch.9）

- 会话/进程组/控制终端三概念；setsid 建会话（调用者不能是进程组长——所以 daemonize 里先 fork）；SIGHUP 终端挂断时发给控制进程（会话首长）本身，会话首长退出时才发给前台进程组每一进程（孤儿进程组场景伴发 SIGCONT，p.309）——**nohup/终端断开杀后台任务的原因**。〔已核·p.297/318：原文为"the hang-up signal is sent to the controlling process (the session leader)"、"if the session leader terminates...sent to each process in the foreground process group"〕
- 作业控制：SIGTSTP/SIGCONT，tcsetpgrp；孤儿进程组（对停止进程的影响）。

### 7. 信号（Ch.10 必背）

- 避免 signal（ISO C 仍标准化，但语义随实现不一），用 `sigaction`：sa_handler/sa_mask（处理期间额外阻塞）/sa_flags（SA_RESTART/SA_NOCLDSTOP/SA_SIGINFO）。〔已核·p.323：原文为"Because the semantics of signal differ among implementations, we must use the sigaction function instead"〕
- 可靠信号语义：未决/阻塞两个字位集合；信号不排队（标准信号多次到达只投递一次）；kill/raise/alarm/pause/sigsuspend。
- **异步信号安全**：信号处理器里只能调用异步信号安全函数（write/_exit 等白名单），printf/malloc 都不安全——正确范式是处理器只置 flag/写 self-pipe/eventfd，主循环处理（self-pipe trick 是 libevent 之前的标准技巧）。
- sigsuspend 的原子"解除阻塞+等待"（pause 会引入竞态窗口的经典错误）；SIGCHLD 必须循环 waitpid；SIGPIPE 处理（服务器 SIG_IGN）；reentrant 函数与 errno 保存恢复。

### 8. 线程与线程控制（Ch.11–12）

- pthread 创建/join/detach/exit；**信号与线程**：信号处置进程级、未决信号与 mask 线程级；pthread_sigmask/sigwait 同步等待范式（**专线程 sigwait 是现代服务器处理信号的正确姿势**）。〔已核·p.453：原文为"Threads have to use the pthread_sigmask function instead"〕
- 同步原语：互斥锁/条件变量（spurious wakeup——必须 while 而非 if 重查谓词）/读写锁/自旋锁/屏障；生产者消费者标准范式。
- 取消：取消状态/类型（异步 vs 推迟取消点）、清理 handler 栈（pthread_cleanup_push/pop）。
- 线程与 fork 的致命组合：子进程只复制调用线程、锁可能被永久持有——**多线程程序 fork 后只能调用异步信号安全函数直到 exec**；pthread_atfork 的加锁序补丁及其局限。
- 线程安全与可重入的区别；单例初始化 pthread_once；线程私有数据 TSD。

### 9. 守护进程（Ch.13）

- 规范步骤（与 UNP1 Ch.13 同源）：umask(0)→fork+父退出→setsid→再 fork 防重新获得控制终端→chdir("/")→关闭/重定向 0/1/2（/dev/null）→syslog 初始化。
- syslog：openlog/syslog/setlogmask；facility/priority；rsyslogd 与 /dev/log（Unix 域套接字——与 UNP1 的 Unix 域协议呼应〔已核·p.952/470：原文为"UNIX Network Programming, Volume 1...split into two volumes"，无卷3；UNP 内具体章号本书无法核实〕）；单例守护：lock 文件 + O_CREAT|O_EXCL 或记录锁。

### 10. 高级 I/O（Ch.14）

- **readv/writev（scatter-gather）**：一次系统调用收发多个缓冲——AF_ALG/网络零拷贝、Redis SDS 输出的常用优化。
- 存储映射 I/O mmap：共享/私有映射；msync/munmap；SIGBUS（文件被 truncate 后访问映射页）；mmap+write vs read/write 的取舍（小文件+频繁随机访问适合映射）。
- fcntl 记录锁（ Advisory 锁；l_type/l_whence 偏移区间；锁在 fd 关闭/进程退出时自动释放；**不能阻止自身其他 fd 访问**——同一进程锁不互斥自己）。
- fcntl 非阻塞标志 O_NONBLOCK 的设置方式；stream I/O（ioctl 在 POSIX 时代的角色）。

### 11. IPC 概览与伪终端（Ch.15–19）

- 管道单向、缓冲区有限（写满阻塞）；popen/pclose 实现；FIFO 命名管道（open 阻塞直到有对端）；管道的四个测试案例（父子/兄弟进程、exec 传递）。
- System V 与 POSIX IPC 三件套概览（深入在 UNP2）：key/名字、权限、ipcs。
- 终端 I/O（Ch.18）：termios 结构（输入/输出/控制/本地四标志组）、canonical vs raw 模式（**波特率、VMIN/VTIME——串口/交互式工具的底层**）。
- 伪终端 pty（Ch.19）：master/slave 对；**pty fork（pty_fork）打开伪终端并成为会话首长**——telnet/ssh/sshd/xterm/expect/script/tmux 的共同原理；script(1) 命令的书中实现。

## 精髓：经典陷阱速查

| 陷阱 | 后果与对策 |
|---|---|
| fork 后 stdio 缓冲复制 | 输出重复：fork 前 fflush；子进程 exit 走 _exit |
| 信号处理器调 printf/malloc | 死锁/损坏：只置 flag 或写 pipe/eventfd |
| SIGCHLD 只 wait 一次 | 剩余子进程变僵尸：循环 waitpid(WNOHANG) |
| 多线程 fork 后用锁 | 死锁：fork 后只调异步安全函数直到 exec |
| 条件变量用 if 判断 | 虚假唤醒丢失条件：while 重查 |
| unlink 前提、记录锁"保护自己" | 假安全感：advisory 锁不防自己进程的其他 fd |
| 终端断开 SIGHUP | 后台任务死：nohup/setsid/daemonize |
| 未设 FD_CLOEXEC 就 exec | fd 泄漏给子进程（安全漏洞：特权升级）|

## 与其他书目的关系

- **UP 门**：APUE → UNP1（网络 API）→ UNP2（IPC 深化）→ TCP/IP 详解（协议侧）→ 《Linux 高性能服务器编程》（合成实战）。
- Stevens 文风：每个断言都给可运行验证程序——本书的错误处理包装（err_sys 等）即其方法论体现。
- 现代对应：Linux 特有的新增（epoll、eventfd、memfd、pidfd、io_uring）都是在本书语义上的扩展；读 systemd/containerd/LLVM runtime 源码时，本书概念出现频率极高。

## 推荐精读章节

1. **Ch.3 + Ch.8**（文件共享模型 + 进程控制——全书的枢纽）
2. **Ch.10 信号**（sigaction/异步安全/处理器范式）
3. **Ch.11–12 线程**（同步原语与信号交互、fork+线程陷阱）
4. **Ch.7 进程环境**（内存布局、main 启动与退出路径）
5. **Ch.13 守护进程 + Ch.18–19 终端与 pty**（服务器与交互工具的根基）
6. 次优先：Ch.4 stat、Ch.5 stdio、Ch.14 readv/mmap。
