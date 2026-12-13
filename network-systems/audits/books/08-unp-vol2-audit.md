# 审计报告：08-unp-vol2-ipc.md（UNP Vol.2 IPC, 2nd）

- 审计角色：独立事实审计员（不读原书 PDF，以领域知识为基准）
- 审计日期：2026-09-23
- 审计对象：`C:\workspace\network\knowledge\books\08-unp-vol2-ipc.md`（159 行）

## 统计

- 通读全文，逐条核验知识断言约 130 条。
- ❌ 事实错误：**2**（1 条核心语义级：fcntl 锁跨 exec；1 条轻微：不存在的常量名 EUNLCK）。
- ⚠️ 存疑/不精确/过时：**8**（均标注 [R]：基于领域知识推理，高置信，未对书求证）。
- 💡 补充：3 条。
- 内部矛盾：1 处（L47 msgsnd 信号中断的自相矛盾表述，计入 ⚠️）。
- 总体评价：笔记质量高。管道/FIFO 方向性语义（L28/31）、msgrcv 类型选择、SEM_UNDO、shmat IPC_RMID 惯用法、条件变量 while 重判、PROCESS_SHARED、pthread_atfork 局限、单例守护锁文件、Stevens"新代码不用消息队列"结论等大量易错点均正确。选型排序（共享内存 0 拷贝最快 → 管道 2 拷贝 → 消息队列居后，同步原语无竞争不进内核）与 Stevens 附录 A 的实测结论方向一致，成立。

## ❌错误

### E1（严重）L74：fcntl 记录锁"不跨 exec"——方向说反了 [V]

> "(2) 锁**不可继承**到子进程，也不跨 exec（close-on-exec 之外的 fd 会释放锁）"

前半句对（fork 不继承），后半句错。POSIX 与 Linux/BSD 实现一致：**记录锁跨 execve 保留**（进程 ID 不变，锁属进程；fcntl(2) 明文 "Record locks are preserved across an execve(2)"）。真正的交互是反向的微妙点：exec 时被关闭的是**带 FD_CLOEXEC 的 fd**，而按规则 (1)"关闭任一该文件的 fd 即释放该文件上全部锁"，因此 CLOEXEC fd 在 exec 时关闭会连带释放该进程在该文件上的**全部**锁——即便还有其他无 CLOEXEC 的 fd 存活。笔记把两句都说反/说混了：既错判"锁不跨 exec"，又错标了"CLOEXEC 之外的 fd 会释放锁"。该句位于 Ch9 核心语义清单，是本笔记唯一的核心级事实错误。

### E2（轻微）L76：`l_type=EUNLCK`——无此常量 [V]

不冲突时 POSIX 将 flock 的 `l_type` 置为 **`F_UNLCK`**（亦写作 F_UNLCK/F_UNLOCK 家族）；不存在 `EUNLCK`。语义描述本身正确，仅常量名拼错，属笔误级事实错误。

## ⚠️存疑

按严重程度排序；均为 [R]（领域知识推理，高置信）。

### W1 L47：msgsnd 信号中断表述自相矛盾（内部矛盾，维度③）[R]

> "队列满默认**阻塞且不响应任何信号中断**的语义混乱（阻塞期间被信号中断返回 EINTR）"

主句说"不响应任何信号中断"，括号又说"被信号中断返回 EINTR"，直接互相矛盾。史实：经典 System V 实现对被信号打断的 msgsnd/msgrcv**自动重启**（即使未设 SA_RESTART），这正是 Stevens 强调的可移植性陷阱；POSIX（SUSv3+）与 Linux 则要求被打断时返回 EINTR（受 SA_RESTART 影响的细节各版本有差异）。两种行为都真实存在过，但笔记把两者压进一句互相打架的表述，读者无法得知正确语义。

### W2 L52："经典的 Dijkstra P/V 需要 semop(-1) + 等待 0（sem_op=0）组合"——概念混淆 [R]

Dijkstra P/V 就是 `sem_op=-1` / `sem_op=+1`，不需要与"等待 0"组合。笔记大概想说的是 Stevens 书中的互斥惯用法：因信号量创建/初始化非原子，书里把信号量初始化为 0，用 **sem_op=0（等零）→ sem_op=+1（加一）** 两步实现加锁——即"等零+加一"，而非"-1 加等待零"。按现文表述，读者会以为 P 操作需要两个 semop。

### W3 L98：读写锁标准化时间线错误 [R]

> "pthread_rdwr*（当时非 POSIX 标准，2012 入 POSIX 2008/pthread_rwlock_*）"

两处不准：(1) 1999 成书时 rwlock 并非无标准——已见于 Unix98/SUSv2（1997，X/Open 扩展）与 Solaris 等，只是未进 POSIX base；(2) `pthread_rwlock_*` 在 **POSIX.1-2001（Issue 6）** 已正式标准化，而非 2012 年；且 "POSIX 2008"（Issue 7）发布于 2008 年，"2012 入 2008" 自身时间线也拧了（2012 是 Issue 7 的 TC2 之类修正年份）。"书中自写 pthread_rdwr 包装、标准名是 pthread_rwlock"这一主体正确。

### W4 L130（对比表）：POSIX 消息队列"Linux futex 实现较好" [R]

Linux 的 POSIX 消息队列是**内核实现**（`ipc/mqueue.c`，挂 /dev/mqueue，mq_* 为系统调用，内核等待队列阻塞），不是 futex。futex 是用户态锁的无竞争快路径机制，适用于互斥锁/条件变量/信号量（glibc 用户态部分），与 mqueue 无关。该表格把"POSIX 信号量行"的正确论据（L132"无竞争不进内核"）错搬到了消息队列行；消息队列每次收发都是系统调用。

### W5 L148："System V IPC 仍在（POSIX 保证……）" [R]

System V IPC（msgget/semget/shmget 家族）是 SUS 的 **XSI 选项**（XSI_IPC），不是 POSIX base 的保证项——纯 POSIX.1 profile 的系统可不提供。正确表述是"所有主流 Unix/Linux 都提供（事实标准），但规范层面属 XSI 可选项"。这也正是任务关注点"System V IPC 现代可用性"的精确答案。

### W6 L58：System V shm"独有的 lock/flush 控制" [R]

shmctl 只有 `SHM_LOCK`/`SHM_UNLOCK`（锁页/限制换出），**没有任何 flush 操作**——System V shm 本就不落盘、无 msync 等价物（这正是它比 POSIX mmap 快的原因之一）。"flush"一词会误导读者以为存在 SHM_FLUSH 类命令。

### W7 L66（对比表）：POSIX 持久性分类自造类别，与 Stevens 框架不一致 [R]

> "消息队列随内核，shm 随名字，sem 随内核"

POSIX 共享内存（shm_open）与命名信号量持久性行为相同：名字存在即存活、unlink 且全部引用关闭后消失、重启消亡——按 Stevens 的三分类同属**随内核持久**，POSIX 没有独立于内核的"随名字"持久性类别（FIFO 的"名字随文件系统"才是文件系统持久性的例子，且笔记 L128 对 FIFO 的表述是对的）。对 shm 与 sem 用两套标签，分类学上不自洽。

### W8 L20/L159："Solaris Doors（进程内线程级 RPC）"措辞误导 [R]

Doors 是**同主机跨进程** RPC（door_call 从客户进程陷入服务进程），不是"进程内"调用；其特点是服务端以**线程池**承接调用、切换代价接近线程切换。写成"进程内"与 IPC 主题自相矛盾（进程内无需 IPC）。应作"同主机跨进程、线程级开销的 RPC"。

## 💡补充

### S1 POSIX 消息队列容量限制：历史下限 vs 实际值（笔记只写了 MQ_PRIO_MAX 无数值）[V]

POSIX 规定的最低下限：`_POSIX_MQ_OPEN_MAX = 8`（每进程可打开队列数）、`_POSIX_MQ_PRIO_MAX = 32`（优先级数）。实际值：Linux `MQ_PRIO_MAX = 32768`，队列数量不做 8 个的实义限制（仅受内存与 `/proc/sys/fs/mqueue/queues_max`、`msg_max`、`msgsize_max` 约束）。这正是"历史值 vs 实际值"差异最典型的案例，建议补入 L48 段。

### S2 shmat 与 fork 的继承规则（笔记只写了 mmap 一侧，缺 System V 侧）[V]

进程 attach 一段 System V 共享内存后再 fork：子进程**自动继承该 attach**（同一共享段，nattch 加一），exec 后子进程的 attach 被丢弃、父进程不受影响。这与 L84 对 mmap 的描述（fork 继承、exec 丢失）平行，是"fork/exec/exit 对 IPC 对象影响"框架（笔记 L16 自称全书脉络）在 Ch14 的落点，却缺席了。

### S3 fcntl 锁的所有权粒度：进程级而非线程级（任务重点"记录锁与线程锁的关系"未点透）[V]

fcntl 记录锁属**进程**：同进程内任一线程对该文件的任何 fd 关闭都会释放全部锁，且同进程另一线程对已锁区间再加锁会"替换"成功而非阻塞——因此 **fcntl 记录锁不能用于同进程多线程互斥**（笔记 L74 的 (1)(3) 两条其实已隐含此结论，但从未明说这层推论）。与 PTHREAD_PROCESS_SHARED 互斥锁的分工是：进程间/文件粒度用 fcntl，进程内或共享内存细粒度用 pthread 锁。

## 结构与引用检查

1. **[nn] 书号引用（维度④）**：全文 0 个 `[nn]` 形式的跨书引用，仅使用本书内部章节引用（Ch1–16、6.9、9.4、10.6、12.6、Ch8.5、附录 A–D）——不存在超出 01–15 范围的问题。核查兄弟笔记（07、09）同样不使用 [nn] 惯例（全库仅 04 的 `tcp[13]` 假阳性一处），故"无 [nn]"不构成缺陷。
2. **章节引用一致性 [V]**：所引章节拓扑（Ch1–3 引言 / Ch4 管道与 FIFO / Ch5–6 消息队列 / Ch7 互斥+条件变量 / Ch8 读写锁 / Ch9 记录锁 / Ch10–11 信号量 / Ch12–14 共享内存 / Ch15 Doors / Ch16 Sun RPC / 附录 A 性能 B 线程 C 杂项 D 习题）与 UNPv2 第 2 版实际目录一致；Ch10 用 FIFO/mmap/System V 三种方式自实现 POSIX 信号量、Ch15 演示 descriptor passing、附录 C daemon_init 等专项细节亦与原书对应。
3. **结构六要素（维度⑤）**：具备 标题+元信息 / 全书结构脉络 / 核心知识提炼 / 选型对比表 / 现代视角 / 推荐精读章节 六要素，达标。轻微偏差：(a) 元信息用了与主标题并列的一级标题 `# 书籍元信息`，兄弟笔记惯例是元信息直接列于主标题下（07/09 均如此）；(b) 缺少兄弟笔记普遍有的"与其他书目的关联"独立小节（07、09 均有），其功能部分由"现代视角"承担——作为 Vol.1 的姊妹卷且自引 APUE/UNPv1 语境多处，建议补一小节。
4. **元信息**：书名/作者/出版社/1999/ISBN 0-13-081082-9 与记忆一致；页数标注"PDF 已验证 564 页"属可自查声明，不审计。
