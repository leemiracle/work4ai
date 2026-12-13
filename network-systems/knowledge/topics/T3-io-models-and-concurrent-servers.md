# T3 · I/O 模型与高并发服务器

> 一句话定位：一条连接建立之后（T1）且能跑满带宽之后（T2），"一万条连接、一颗 CPU、一份内存"如何同时活着——I/O 模型回答"怎样等数据"，并发架构回答"怎样组织人与事"。｜主要来源：[07][09][11]｜次要：[05][08]｜前置：T1（连接管理）｜配套实验：[labs/T3-io-labs.md](../../labs/T3-io-labs.md)

## A 区 · 体系叙述（理解用）

### A1 概念阶梯

从问题出发，每一级都在回答上一级暴露的缺陷：

1. **I/O 的两阶段**：一次 read 实际包含两件事——①**等待数据就绪**（数据到达内核缓冲区）；②**把数据从内核拷到用户缓冲区**（这一阶段不可回避，同步/异步的分界线正在于此）[07]。"I/O 模型"的全部差异，都可以归结为这两个阶段由谁等、谁搬。
2. **五种模型的精确语义**（Stevens 经典谱系，[07] 在 socket 语境完整定义）：阻塞（两阶段全程阻塞）、非阻塞（阶段①轮询 EWOULDBLOCK、阶段②仍阻塞）、I/O 复用（把"等"外包给 select/poll/epoll，一个等待点守 N 个 fd）、信号驱动（就绪时内核发 SIGIO，阶段②仍自己 read）、异步 aio（两阶段全交内核、完成时通知——唯一"真异步"）[07]。**POSIX 判据：前四种都同步，因为阶段②（内核→用户拷贝）由进程自己执行**[07]。
3. **select/poll：复用的第一代**。select 用 fd_set 位图（读/写/异常三集合），poll 用 pollfd 数组——摆脱 FD_SETSIZE=1024，但每次调用**全量拷贝**进内核、返回后 **O(n) 遍历** [07][11]。
4. **epoll：把"注册"与"等待"拆开**。ctl 一次性挂进内核红黑树；数据到达回调把 fd 放入**就绪链表**；wait 只返回就绪事件——O(就绪数) 而非 O(总 fd 数) [11]。
5. **LT 与 ET：通知的两种纪律**。LT 只要缓冲区还有数据就反复通知；ET 只在状态跃迁时通知一次——**必须循环读到 EAGAIN，且 fd 必须非阻塞** [11]。"非阻塞+循环到 EAGAIN"范式在 ET 下从优化变成必需 [07 背景补充]。
6. **io_uring〔延伸〕**：2019 年后的第三代——提交/完成两个共享内存环，syscall 本身也被摊销，向"真异步"靠拢；语义上坐 [07] 谱系里 aio 的位置。
7. **并发模型谱系**：fork-per-conn（进程隔离）→ thread-per-conn（共享地址空间）→ Reactor 单线程事件循环（C10K 路线：非阻塞+就绪通知，nginx/redis 骨架）→ 主从 Reactor+线程池 → 半同步/半异步、领导者/追随者 [07][11]。
8. **定时器：事件循环的第四种事件**。连接超时、心跳、重试都要定时——排序链表/时间轮/最小堆三种实现各有分工 [11]。
9. **统一事件源**：信号也是事件——处理器只写 1 字节进管道（self-pipe），读端挂进 epoll，信号与 I/O 事件同循环处理 [09][11][08]。
10. **异步日志**：高并发下日志本身成瓶颈——前端写缓冲、后端批量落盘，"每条一锁一磁盘"摊销成"每批一次" [11]。
11. **C10K 的本质**：不是协议问题，是"每连接内存 × 10000 + 每事件 syscall 成本"的资源问题——答案必然是减少每连接状态、减少系统调用（复用/批量/零拷贝）[07 背景补充][11]；C10M 则把矛头再指向内核协议栈与上下文切换本身〔延伸〕。

### A2 原理深化

**五种模型的分阶段矩阵** [07]：
- 阻塞：两阶段都在 read 里——最简单，一个连接一个执行流。
- 非阻塞：阶段①轮询 EWOULDBLOCK/EAGAIN（CPU 空转是代价），阶段②照旧 [07]；O_NONBLOCK 经 fcntl(F_SETFL) 设置——改已打开 fd 标志的唯一途径 [09]。
- 复用：**阻塞点从 fd 转移到复用器**——一个 select/poll/epoll_wait 换 N 个连接的等待；阶段②仍是自己 read。
- 信号驱动：阶段①不阻塞，内核就绪发 SIGIO；但信号不排队、处理器受限（安全白名单），工程少用，多退化成"信号只记事实、循环再处理" [07][09]。
- 异步 aio：两阶段全交内核，通知"连拷贝都做完了"；Linux 的 POSIX aio/libaio 长期残缺，实战直到 io_uring 才补齐〔延伸〕。
- 判别法：**问阶段②执行时进程在干什么**——自己搬=同步；内核搬完才通知=异步 [07]。

**select 的精确代价与陷阱** [07][11]：
- 每次调用：构建 fd_set → 全量拷入内核 → 扫描 → 就绪集**就地改写**到传入的三集合上返回——所以每轮必须 FD_ZERO+重建；返回后 O(n) 遍历 FD_ISSET [07]。
- FD_SETSIZE=1024 是编译期常量（位图大小），非运行期限——fd 号 ≥1024 越界写坏栈 [07][11]。
- timeout：Linux 返回时改写为**剩余时间**（不可重用）；返回 0=超时 [07]。
- "读集"兼职连接完成判定——非阻塞 connect 的可写条件由此而来 [07]。
- 多线程各持**自身** fd_set 副本 select 同一批 fd 并非未定义（代价是唤醒归属）；致命的是**共享同一 fd_set** 被就地改写的数据竞争 [07 笔记修正]。

**poll 与 epoll 的语义台阶** [11]：
- poll：pollfd 数组无 1024 硬上限，但全量拷贝+线性扫描不变——只是"位图上限"换"数组上限"，复杂度同阶 [11]。
- epoll 三件套：create（实例本身是 fd）→ ctl(ADD/MOD/DEL)（红黑树注册一次终身有效）→ wait（只取就绪链表）[11]。每次等待的拷贝量与扫描量都 = 就绪事件数——**总开销与总连接数解耦**，扛 C10K 的机制根源 [11]。
- 注册状态驻留内核的工程后果：连接对象生命周期必须与注册项**严格同步**（close 前先 DEL，防 fd 号复用踩旧事件）[11]。
- EPOLLHUP/EPOLLERR 恒上报（无需注册）；EPOLLRDHUP=对端半关闭〔延伸：Linux 特有〕。

**LT/ET 深层逻辑** [11]：
- LT 的"宽容"：没读完下一轮还报——"读一次就走"也能工作（只是延迟处理剩余）。
- ET 的"契约"：通知只此一次，读不空的残留要等**下一次**跃迁——对端不再发则无限滞留；所以必须循环 read 到 EAGAIN，把**排空**定义为"处理完毕" [11]。
- ET 必须 fd 非阻塞：循环最后一次 read 时缓冲已空，阻塞 fd 会把事件循环**卡死在单个连接上**——正确性前提，非优化项 [11]。
- write 方向同理：写缓冲满（EAGAIN）后等 EPOLLOUT 跃迁——"剩余数据挂连接对象、改关注 EPOLLOUT"是标准写法 [11]（见 spd 数据面）。

**非阻塞 connect 的完成判定** [07]：
- connect 立即返回 EINPROGRESS（握手后台进行）；复用器报**可写**只说明"结果已出"——失败（RST/超时）同样可写。**必须** getsockopt(SOL_SOCKET, SO_ERROR) 取最终错误 [07]。
- Berkeley 系坑：未完成期间再次 connect 返回 EALREADY；可写后立即 read 不可移植 [07]。
- 失败语义沿用 T1#13：SO_ERROR 即 connect 本该返回的错误（ECONNREFUSED/ETIMEDOUT）[07]。
- 非阻塞 accept：select 报可读但 accept 返回 ECONNABORTED（连接完成后客户 RST 的竞态）——忽略继续；Berkeley（满队列报可读）与 SVR4（连接被忽略）方言差异是跨平台清醒剂 [07]。

**Reactor/Proactor 与并发模式** [11]：
- Reactor=同步 I/O 的事件分发："读事件到了**我**来读"（epoll+非阻塞+分发）[11]。Proactor=真异步："内核**读完**通知我"——Linux 原生缺 AIO，[11] 给出**模拟 Proactor**：主线程负责全部读写、工作线程只处理逻辑 [11]。
- 半同步/半异步：异步层（主线程 epoll 侦听+接受）+ 同步层（工作线程阻塞式处理）+ 队列衔接——"事件驱动收包 + 线程池计算"的折中 [11]。
- 半同步/半反应堆（[11] 线程池 Web 服务器即此）：主线程 Reactor 监听**所有** socket 事件、可读则把连接对象入请求队列、工作线程竞争取出——缺点：主线程是全部 I/O 的分发瓶颈+队列锁 [11]。"主从 Reactor"（主循环只 accept，从循环各管一组连接——Netty/Muduo 形态）是去瓶颈进化〔延伸〕。
- 领导者/追随者：多线程轮流当 Leader 等事件、其余 Follower 睡眠；Leader 侦测到事件后推举新 Leader、自己变处理线程——免队列免锁靠角色轮换 [11]（Thrift 非阻塞服务器较接近 [11 笔记注]）。
- 池化本质：**预创建省 fork/pthread_create 开销 + 复用上下文 + 控制并发上限防雪崩** [11]；进程池靠共享内存+信号量/管道（SCM_RIGHTS 传 fd）分发连接 [11][08]。

**定时器三实现的复杂度分工** [11]：
- 排序链表：插入 O(n)、到期 O(1)（看头）——任务少、到期密集 [11]。
- 时间轮：tick 槽环形数组+散列链，插删 O(1)，一个滴答信号推进；多层（钟表进位式）支持大范围超时——Linux 内核级联时间轮即此；Nginx 用红黑树（取最左节点）[11]。
- 最小堆：插删 O(log n)，只看堆顶——**epoll_wait 的 timeout 取最近到期时间**即精确定时，Libevent 采用 [11]。
- 应用形态：非活跃连接超时断开——每连接挂定时器节点，keepalive 空闲即关；统一事件源里 SIGALRM 周期 tick [11]。

**统一事件源与信号纪律** [09][11]：
- 处理器在任意两条指令间插入执行：只能调异步信号安全函数（write/_exit 白名单），printf/malloc 禁止 [09]。正确范式：处理器只 write 1 字节进 pipe（self-pipe：pipe+O_NONBLOCK+复用器监听读端），主循环统一处理 [08][09][11]。
- [09] 的另一姿势：专线程 sigwait 同步等信号——不异步、无竞态 [09]。
- 统一事件源完整链路：SIGALRM/SIGCHLD → 处理器写管道 → epoll 监听管道读端 → 事件循环主体处理 [11]。
- SIGPIPE 必忽略（T1 纪律在服务器语境的重申）；EINTR 显式重试、勿依赖 SA_RESTART [07]。

**异步日志的双级结构** [11]：
- 同步日志：每条格式化+写文件——简单，但高并发下锁竞争是瓶颈 [11]。
- 异步日志：**前端写环形缓冲逐条入队、后端线程批量落盘**（生产者-消费者+条件变量），摊销调用方延迟与锁争用 [11]。区分：这是环形阻塞队列，与 Muduo **双缓冲**（两块大缓冲整块交换、仅换缓冲时短暂持锁）是两种机制 [11 笔记注]。
- 细节：单例（局部静态变量）、按天+超行滚动、localtime_r/vsnprintf 可重入格式化 [11]；条件变量 while 重查（虚假唤醒）[09][08]。

**零拷贝与高级 I/O 工具箱** [09][11]：
- readv/writev（scatter-gather）：一次 syscall 收发多缓冲——省调用数与拷贝 [09][11]。
- sendfile：文件→socket 内核直通，免"读入用户态再写出"的两次拷贝 [11]；mmap+write 适合"读出还要处理"的场景，mmap 防 SIGBUS（truncate 后访问映射页）[09]。
- splice：任意 fd↔管道零拷贝搬移、tee 管道复制 [11]；DMA/总线物理根据见 [15]（T8）。
- 有限状态机解析：主状态机（请求行→头部→体）驱动从状态机（逐字符 parse_line）——"解析到哪了"编码进连接状态，天然支持非阻塞读的分段到达 [11]。

### A3 跨书视角差

同一主题在三本书里是三个互补的切面（TOPICS 定义的分工）：

- **五种 I/O 语义 vs 落地工具箱（[09]×[07]）**：[07] 在 socket 语境给五模型完整定义与 POSIX 判据（Ch.6/15–18）；[09] 高级 I/O 章（Ch.14）给**原语工具**——O_NONBLOCK 的 fcntl 设置、readv/writev、mmap/SIGBUS、记录锁。读 [07] 知"用哪种模型"，读 [09] 知"模型脚下的 syscall 语义"。TOPICS 的"[09] 定五种 I/O 语义与 mmap/readv"即指这对组合：语义谱系与工具箱在 Stevens 两书间天然连续。
- **可移植性纪律（[07] 独有）**：非阻塞 connect 的 EINPROGRESS→可写→**getsockopt(SOL_SOCKET, SO_ERROR)** 三步、EALREADY、accept 的 ECONNABORTED 重试、select 满队列方言、EINTR/SIGPIPE 纪律——把"Berkeley-derived 实现的化石"逐一标出的跨平台清醒剂 [07]。
- **完整工程落地（[11] 独有）**：[07]/[09] 成书于 epoll 前（[07·3e 2003] 出版时 Linux 2.6 未 GA），[11·2013] 补上 epoll 全语义（LT/ET/ONESHOT）、三种定时器、统一事件源、异步日志、池、sendfile/splice、webbench 闭环——"语义正确"到"高并发可用"之间隔着的整层工程 [11]。
- **"循环到 EAGAIN"的地位变迁**：[07]（select/poll 语境）里是健壮写法；[11]（ET 语境）里升级为**正确性必需**——同一句纪律，事件语义一变，性质从优化变成契约 [07][11]。
- **信号的两种归宿（[09]×[11]×[08]）**：[09] 给纪律（安全白名单、只置 flag/写管道、sigwait 专线程）；[11] 给工程集成（统一事件源：信号经管道汇入 epoll，与定时器共用事件总线）；[08] 补同步侧（sem_post 异步信号安全；条件变量 while 重查）。三者拼出信号驱动架构的完整图。
- **并发模型的演进叙事（[07]×[11]）**：[07] 亲历 fork-per-conn（Ch.4）→ pthread/预派生（Ch.26/30）两代；[11] 补 C10K 后的事件驱动代（Reactor/半同步半异步/领导者追随者+池）。[07] 笔记点破 nginx/redis 路线"正是本书第 15/16 章技术栈的组合拳"——两书合璧才是完整谱系 [07 笔记背景][11]。
- **IPC/同步底座（[08] 选读）**：线程池请求队列=互斥锁+条件变量（while 重查、锁管短时互斥/条件变量管长时等待 [08]）；进程池连接分发=共享内存+SCM_RIGHTS 传 fd [08][11]；self-pipe 的现代替身是 signalfd/eventfd/timerfd——把信号/事件/定时统一成可 epoll 的 fd〔延伸〕。

### A4 工程细节与边界条件

**年代双层标注**——[2003·07]/[2013·09·3e]/[2013·11] 的语义多数仍有效，但周边已演进：

- **epoll 的年代**：[07·3e 2003] 出版时 Linux 2.6 未 GA，书内只有 select/poll 与信号驱动；epoll/kqueue/io_uring 是其"逻辑直系进化"（O(n) 扫描→O(1) 事件表、ET）[07 笔记背景]。[11·2013] 是三书里唯一系统覆盖 epoll 的。
- **io_uring〔延伸〕**：[2019+·Linux] 提交/完成共享内存环+批量摊销 syscall；registered buffers 再消数据拷贝；SQ/CQ 环可视为 [08] 环形缓冲示例的内核级直系后裔。所有书未覆盖——底座：[07] 异步语义 + [08] 共享内存同步。
- **FD_SETSIZE 的现实**：编译期 1024 至今未变（glibc 默认仍 1024）；调大要重编 libc——生产代码不拿 select 扛海量连接 [07][11]。
- **epoll fd 真上限**：无 select 式硬上限，受 RLIMIT_NOFILE（`ulimit -n` 默认常见 1024）约束——C10K 前必调 [11]；配套 sysctl：somaxconn、tcp_max_syn_backlog、ip_local_port_range [11]。
- **accept 惊群与 EMFILE**：多进程阻塞 accept 内核只唤醒一个（惊群浪费）；〔延伸〕EPOLLEXCLUSIVE（4.5+）与 SO_REUSEPORT 多 worker 是现代解。EMFILE 时 accept 持续失败——预留 reserve fd 或接受后立即 close [11]。
- **epoll+fork 边界**：epfd 跨 fork 语义不安全（子进程继承同一内核实例）；跨进程分发用 SCM_RIGHTS 传 connfd〔延伸〕。
- **ET 写路径边界**：EAGAIN 后改关注 EPOLLOUT、剩余数据挂连接对象、写完 MOD 回 EPOLLIN——漏了则大响应随机卡死 [11]（spd 数据面：writev 写回+keepalive 重置定时器 [11]）。
- **EPOLLONESHOT 重挂纪律**：触发一次即摘除，处理完必须 MOD 重挂——忘 MOD 是"连接静默死"的直接原因 [11]。
- **信号驱动的现代地位**：SIGIO 不排队、处理器受限，实战被统一事件源取代；UDP 高频小包偶见 F_SETSIG 方案〔延伸〕。
- **POSIX AIO 的现实**：glibc aio_* 是用户态线程模拟、libaio 仅 O_DIRECT——Linux"真异步"长期名不副实，直到 io_uring〔延伸〕。
- **压测纪律（[11] 方法论）**：webbench 阶梯加码找拐点，vmstat/mpstat/strace 区分 CPU/IO/锁瓶颈；压测前调 ulimit -n/somaxconn；WSL2 结论止于行为观察级（D16）。

## B 区 · 速查（查阅用）

### B1 考点级事实表

| # | 事实 | 来源 |
|---|---|---|
| 1 | I/O 两阶段：①等数据就绪（内核缓冲区）②内核→用户拷贝；前四种模型（阻塞/非阻塞/复用/信号驱动）第②阶段都由进程自己执行——POSIX 判它们为同步 I/O，只有 aio 真异步 | [07] |
| 2 | ET 模式必须**循环读到 EAGAIN**（排空缓冲区），且 fd 必须非阻塞——否则最后一次 read 永久阻塞；未排空的数据要等下一次状态跃迁才再通知，对端不再发则无限滞留 | [11] |
| 3 | select 的三个 fd_set 集合在返回时被**就地改写**为就绪集——每轮必须 FD_ZERO+重建；返回后 O(n) 遍历 FD_ISSET | [07][11] |
| 4 | FD_SETSIZE=1024 是 fd_set 位图的编译期大小，fd 号 ≥1024 越界写坏内存；poll 用数组无此限但仍 O(n) | [07][11] |
| 5 | select 的 timeout 在 Linux 上返回时被改写为**剩余时间**，不可重用 | [07] |
| 6 | 非阻塞 connect：EINPROGRESS → 复用器报可写**不代表成功** → 必须 `getsockopt(SOL_SOCKET, SO_ERROR)` 取最终错误 | [07] |
| 7 | Berkeley 系坑：connect 未完成期间再次 connect → EALREADY；select 报可写后立即 read 不可移植 | [07] |
| 8 | 非阻塞 accept：select 报 listenfd 可读但 accept 可能返回 ECONNABORTED（连接完成后客户 RST）——忽略并继续循环 | [07] |
| 9 | epoll 三件套：create（实例本身是 fd）/ctl（红黑树注册一次终身有效）/wait（只取就绪链表）；每轮开销 O(就绪数) 与总连接数解耦——扛 C10K 的机制根源 | [11] |
| 10 | LT 只要缓冲区仍有数据就反复通知（容忍不读空）；ET 只在状态跃迁通知一次 | [11] |
| 11 | EPOLLONESHOT：事件只触发一次即被摘除，防止多线程并发操作同一 fd 的竞态（读到半条消息各自解析）；处理完必须 epoll_ctl(MOD) 重挂 | [11] |
| 12 | EPOLLHUP/EPOLLERR 永远上报（无需注册） | [11][延伸] |
| 13 | ET 写路径：write 返回 EAGAIN 后把剩余数据挂连接对象、改关注 EPOLLOUT，写完 MOD 回 EPOLLIN——漏掉则大响应随机卡死 | [11] |
| 14 | C10K 本质 = "每连接内存 × 10000 + 每事件 syscall 成本"的资源问题；解法：单线程事件循环+紧凑连接对象、复用/批量/零拷贝 | [07 笔记背景][11] |
| 15 | 定时器三实现：排序链表（插入 O(n)/到期 O(1)）、时间轮（插删 O(1)，Linux 内核级联；Nginx 用红黑树）、最小堆（O(log n)，Libevent；epoll_wait timeout=最近到期时间） | [11] |
| 16 | 信号处理器只能调异步信号安全函数（write/_exit 白名单），printf/malloc 禁止；正确范式=只置 flag 或写 self-pipe（pipe+O_NONBLOCK+复用器监听） | [09][08] |
| 17 | 统一事件源：SIGALRM/SIGCHLD 处理器只写 1 字节进管道，epoll 监听管道读端，信号与 I/O 事件在同一循环处理 | [11] |
| 18 | Reactor=同步事件分发"读事件到了我来读"；Proactor=真异步"内核读完通知我"；Linux 缺原生 AIO，[11] 用 epoll+非阻塞模拟 Proactor（主线程读写、工作线程逻辑） | [11] |
| 19 | 半同步/半异步=epoll 异步层+工作线程同步层+队列衔接；半同步/半反应堆=主线程 Reactor 分发全部事件+队列锁（主线程瓶颈）；领导者/追随者=角色轮换免队列免锁 | [11] |
| 20 | 池化本质：预创建省 fork/pthread_create 开销 + 复用上下文 + 控制并发上限防雪崩；进程池分发连接靠共享内存+SCM_RIGHTS 传 fd | [11][08] |
| 21 | 异步日志：前端写环形缓冲逐条入队、后端批量落盘（生产者-消费者+条件变量）；与 Muduo 双缓冲（整块交换、短暂持锁）是两种机制 | [11] |
| 22 | 条件变量必须 while 重查谓词（虚假唤醒）；互斥锁管短时互斥、条件变量管长时等待，职责不可互换 | [09][08] |
| 23 | readv/writev 一次 syscall 收发多缓冲；sendfile 文件→socket 内核直通零拷贝；splice fd↔管道零拷贝；mmap 防 SIGBUS（truncate 后访问映射页） | [09][11] |
| 24 | EINTR 慢系统调用显式重试（勿依赖 SA_RESTART）；SIGPIPE 必 SIG_IGN；信号不排队，处理器内循环处理（SIGCHLD 循环 waitpid） | [07] |
| 25 | 多线程各持自身 fd_set 副本 select 同一批 fd 并非未定义（代价是唤醒归属）；致命的是共享同一 fd_set 被就地改写的竞争 | [07 笔记修正] |
| 26 | epoll 无 select 式硬上限，真约束是 RLIMIT_NOFILE（ulimit -n）；C10K 前配套调 somaxconn/tcp_max_syn_backlog/ip_local_port_range | [11] |
| 27 | O_NONBLOCK 经 fcntl(F_SETFL) 设置——已打开 fd 改标志的唯一途径；非阻塞 read 未就绪返回 EAGAIN/EWOULDBLOCK | [09][07] |
| 28 | 专线程 sigwait 同步等信号是现代服务器处理信号的正确姿势之一（不异步、无竞争） | [09] |

### B2 排错决策路径

**症状：连接"莫名"不再来数据（事件不触发）**
```
ET 模式？──→ 上次 EPOLLIN 是否循环读到 EAGAIN？
    ├─ 否 ──→ 数据滞留事故：缓冲区有残留、无新跃迁 → 修复为循环读空（B1#2）
    └─ 是 ──→ 查 EPOLLONESHOT：处理完是否 epoll_ctl(MOD) 重挂？（忘 MOD=连接静默死，B1#11）
多线程共享 epfd？──→ 两线程同时取同一 fd 事件各自读一半 → ONESHOT 或单线程事件循环（B1#11）
EPOLLOUT 语义 ──→ 大响应写到 EAGAIN 后是否切换关注 EPOLLOUT？（漏切=写半截卡死，B1#13）
最后查 fd 生命周期：close 前是否 DEL/是否 fd 号复用后收到旧注册的事件
```

**症状：非阻塞 connect 行为诡异**
```
connect 返回 EINPROGRESS 后复用器报可写、但后续读写报错
  ──→ 跳过了 getsockopt(SOL_SOCKET, SO_ERROR)（可写≠成功，RST/超时也报可写，B1#6）
再次 connect 报 EALREADY ──→ Berkeley 系语义：连接未完成禁止重连（B1#7）
批量 connect 超时堆积 ──→ 检查临时端口耗尽（ip_local_port_range）/单线程循环等待点设计
```

**症状：连接数上不去（C10K 排查序）**
```
accept/fd 报 EMFILE ──→ RLIMIT_NOFILE 到顶 → ulimit -n / systemd LimitNOFILE（B1#26）
SYN_RECV 堆积 ──→ somaxconn/tcp_max_syn_backlog/backlog（衔接 T1）
内存线性增长先于连接数 ──→ 每连接成本：thread-per-conn 默认 8MB 栈 × 线程数 / 对象膨胀
    ──→ 换 Reactor 单线程或线程池（B1#14/19）
CPU 单核打满其余闲 ──→ 惊群/锁竞争/单循环瓶颈 → 主从 Reactor、SO_REUSEPORT 多 worker〔延伸〕
```

**症状：select 程序在 fd 变多后崩溃/错乱**
```
fd 号 ≥1024 崩溃 ──→ FD_SETSIZE 位图越界（B1#4）→ 换 poll/epoll
第二轮监听集为空/丢事件 ──→ 用了被上轮就地改写后的 fd_set 没重建（B1#3）
超时行为漂移 ──→ timeout 被改写为剩余时间后复用（B1#5）
多线程偶发集合损坏 ──→ 共享同一 fd_set 的数据竞争（B1#25）
```

**症状：服务器收到信号后卡死/死锁**
```
处理器里调了 printf/malloc/锁 ──→ 违反异步信号安全（B1#16）→ 只置 flag/写 self-pipe
SIGCHLD 只 wait 一次 ──→ 僵尸累积：循环 waitpid(WNOHANG)（B1#24）
定时器回调阻塞事件循环 ──→ tick 回调里只做轻量摘除，重活交工作队列
```

### B3 横向对比表

**五种 I/O 模型 × 两阶段** [07]

| 模型 | 等~就~绪（阶段①） | 内核→用户拷贝（阶段②） | 同步/异步 |
|---|---|---|---|
| 阻塞 | 阻塞在 read | 自己搬 | 同步 |
| 非阻塞 | 轮询 EAGAIN | 自己搬 | 同步 |
| I/O 复用 | 阻塞在 select/poll/epoll_wait | 自己搬 | 同步 |
| 信号驱动 | 不等，SIGIO 通知 | 自己搬 | 同步 |
| 异步 aio | 不等 | **内核搬完才通知** | 异步 |

**select / poll / epoll** [07][11]

| 维度 | select | poll | epoll |
|---|---|---|---|
| fd 上限 | FD_SETSIZE=1024（编译期） | 无硬上限（数组） | 无硬上限（RLIMIT_NOFILE） |
| 每次调用拷贝 | 全量三集合入内核 | 全量 pollfd 数组 | 无（注册一次持久） |
| 返回后找就绪 | O(总 fd) 遍历 | O(总 fd) 遍历 | O(就绪数)，直接给事件 |
| 集合改写 | 就地改写需重建 | 不改写（revents 独立） | events 数组由内核填 |
| 触发模式 | LT | LT | LT/ET 可选 |
| 海量连接适用性 | 差 | 中 | 好（C10K 主力） |

**LT vs ET** [11]

| 维度 | LT 水平触发 | ET 边缘触发 |
|---|---|---|
| 通知条件 | 缓冲区仍有数据就反复通知 | 仅状态跃迁一次 |
| 读纪律 | 读一次也可（下轮再报） | 必须循环读到 EAGAIN |
| fd 阻塞性 | 阻塞 fd 亦可工作 | 必须非阻塞（否则卡死循环） |
| 事件次数 | 多 | 少（性能更高） |
| 编程容错 | 宽容 | 严格（漏读=数据滞留） |

**定时器三实现** [11]

| 实现 | 插入 | 删除 | 到期检查 | 典型使用者/场景 |
|---|---|---|---|---|
| 排序链表 | O(n) | O(1)/O(n) | O(1)（看头） | 任务少且到期密集 |
| 时间轮 | O(1) | O(1) | 每槽链表 | Linux 内核（级联多层） |
| 最小堆 | O(log n) | O(log n) | O(1)（堆顶） | Libevent；配 epoll_wait timeout |
| 红黑树 | O(log n) | O(log n) | O(1)（最左） | Nginx |

**并发模型谱系** [07][11]

| 模型 | 每连接成本 | 隔离性 | 扩展瓶颈 | 代表 |
|---|---|---|---|---|
| fork-per-conn | 进程+COW 内存重 | 最强（地址空间独立） | 进程数/调度 | 经典 inetd 系 [07 Ch.4] |
| thread-per-conn | 线程栈（默认 8MB 级） | 弱（共享地址空间） | 线程数/锁 | [07 Ch.26] |
| Reactor 单循环 | 极低（连接对象） | 无（单线程免疫多数竞态） | 单核/单循环 | redis/nginx worker [07 背景补充] |
| 主从 Reactor+线程池 | 低 | 中（I/O 与计算分离） | 从循环数 | Netty/Muduo〔延伸〕 |
| 半同步/半反应堆 | 低 | 中 | 主线程分发+队列锁 | [11] 线程池 Web 服务器 |
| 领导者/追随者 | 低 | 中 | 角色轮换开销 | Thrift 非阻塞 [11] |

**同步日志 vs 异步日志** [11]

| 维度 | 同步（阻塞） | 异步（环形队列） |
|---|---|---|
| 调用方延迟 | 每条格式化+写文件 | 入队即返回 |
| 高并发瓶颈 | 锁竞争+磁盘 | 后端批量落盘摊销 |
| 丢失窗口 | 无 | 崩溃时队列内日志可能丢 |
| 复杂度 | 低 | 生产者-消费者+条件变量 |

### B4 陷阱清单

1. **ET 读一次就走**：残留数据等不到下次通知——必须循环读到 EAGAIN（排空=处理完毕）[11]。
2. **ET 配阻塞 fd**：循环最后一次 read 把整个事件循环卡死在一个连接上——非阻塞是前提 [11]。
3. **EPOLLONESHOT 忘 MOD 重挂**：连接处理完永远静默——"事件不再来"先查 ONESHOT [11]。
4. **非阻塞 connect 以"可写"当成功**：RST/超时也报可写——必须 getsockopt(SOL_SOCKET, SO_ERROR) [07]。
5. **fd_set 跨轮复用**：上轮被就地改写，本轮监听集是错的——每轮重建 [07]。
6. **fd 号 ≥1024 还在用 select**：位图越界写坏栈内存，崩在无关处 [07]。
7. **select timeout 复用**：Linux 改写为剩余时间，第二轮超时是随机值 [07]。
8. **多线程共享同一 fd_set**：数据竞争——各持副本或单线程化 [07 笔记修正]。
9. **信号处理器里 printf/malloc**：死锁/状态损坏——只 write/self-pipe/置 flag [09]。
10. **accept 的 ECONNABORTED 当致命错**：连接完成后客户 RST 的正常竞态——忽略重试 [07]。
11. **条件变量用 if 判断**：虚假唤醒+多消费者竞争——while 重查 [09][08]。
12. **拿互斥锁自旋等条件**：设计错误——锁管短时互斥、条件变量管长时等待 [08]。
13. **写方向漏配 EPOLLOUT**：大响应 EAGAIN 后不切换关注，写半截卡死 [11]。
14. **close 未 DEL + fd 号复用**：旧注册项收到新 fd 的事件——连接对象与注册项同生共死 [11][延伸]。
15. **C10K 只调 ulimit**：fd 上限只是门票；每连接内存与每事件 syscall 成本才是本质——架构不换，调参无用 [07 背景][11]。
16. **异步日志当无丢失**：崩溃瞬间环形队列未落盘的日志会丢——关键路径要同步或 flush 语义 [11]。
17. **mmap 不防 SIGBUS**：truncate 后访问映射页直接收信号死——用 seals/长度校验 [09]〔延伸：memfd MFD_ALLOW_SEALING〕。
18. **把 Reactor 当 Proactor**：epoll 是"就绪通知"非"完成通知"——模拟 Proactor 的读写仍在你的线程里 [11]。

## 关联

**复习三角**：
1. 五模型语义三角：[07]（Ch.6/15 五模型定义与 POSIX 判据）+ [09]（Ch.14 工具箱：O_NONBLOCK/readv/mmap）+ [11]（Ch.8–9 工程化落地：epoll/LT/ET）
2. 非阻塞纪律三角：[07]（connect+SO_ERROR、EINTR/SIGPIPE、Berkeley 方言）+ [09]（异步信号安全、sigwait）+ [11]（统一事件源、EPOLLONESHOT 竞态）
3. 并发架构三角：[07]（fork/thread 两代模型）+ [08]（线程池底座：互斥锁/条件变量/传 fd）+ [11]（Reactor/半同步半异步/领导者追随者+池）

**深读链接**：
- 五模型与复用语义 → [../books/07-unp-vol1-sockets.md](../books/07-unp-vol1-sockets.md)（§9–10：I/O 模型与 select/poll、非阻塞 connect）
- 高级 I/O 与信号纪律 → [../books/09-apue.md](../books/09-apue.md)（Ch.10 信号、Ch.14 readv/mmap/O_NONBLOCK、Ch.11–12 线程）
- epoll/定时器/日志/池全落地 → [../books/11-linux-hp-server.md](../books/11-linux-hp-server.md)（Ch.6 零拷贝、Ch.8–9 框架与复用、Ch.10–11 信号与定时器、Ch.15 池）
- 线程池同步底座（选读）→ [../books/08-unp-vol2-ipc.md](../books/08-unp-vol2-ipc.md)（互斥锁/条件变量节、SCM_RIGHTS、self-pipe）

**主题间衔接**：连接的建立与终止 → T1；连接上的吞吐与拥塞 → T2；零拷贝的 DMA/总线物理根据 → T8（[15]）；本主题的事件循环是 Unix 组合哲学的运行时形态 → T4。

**动手验证**：本主题考点配 7 个可运行实验 → [T3-io-labs.md](../../labs/T3-io-labs.md)（五模型对照、select/poll/epoll 基准、ET 漏读事故、EPOLLONESHOT 竞争、C10K 内存实测、sendfile syscall 计数、self-pipe 统一事件源）。

**前沿延伸**：零拷贝的现代远亲——CXL/远端内存池化谱系（KV-Direct→DirectCXL→Ditto）与 AI 推理 I/O 路径（Mooncake/Splitwise）→ [decade 主题读法·CXL](../frontier/decade/README.md)、[papers/ 精读索引](../frontier/papers/README.md)。
