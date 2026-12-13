# 审计报告：09-apue.md（APUE 3rd, Stevens & Rago）

- 审计角色：独立事实审计员（与笔记作者分离，不读原书 PDF，以领域知识为基准）
- 审计日期：2026-09-23
- 审计对象：`C:\workspace\network\knowledge\books\09-apue.md`（125 行）

## 统计

| 维度 | 数量 |
|---|---|
| ❌ 事实错误 | 2 条（其中 E2 含 3 个子错误点） |
| ⚠️ 存疑/不精确/内部矛盾 | 7 条 |
| 💡 补充建议 | 3 条 |
| [nn] 书号引用 | 全文无 [nn] 引用，维度④ N/A |
| 结构六要素 | 齐全（见末节） |

重点区域（文件 I/O 原子性、fd/打开文件描述、fork/exec/waitpid、信号 sigaction/sigsuspend/异步安全、setsid/SIGHUP/双 fork 守护进程、线程同步与 fork+线程、readv/mmap/记录锁、pty）中，除下列条目外，其余断言经核验与 POSIX/书语义一致（O_APPEND/pread、三表模型与 dup 共享 offset、五原语、7 种文件类型、stdio 三种缓冲与 fork 复制陷阱、atexit LIFO、system 忽略 SIGINT/SIGQUIT、setsid 前提、daemon 步骤顺序与理由、sa_mask/SA_RESTART、sigsuspend 原子等待、SIGCHLD 循环 waitpid、self-pipe、spurious wakeup/while、专线程 sigwait、多线程 fork 后仅异步安全函数、pthread_atfork 局限、readv/writev、mmap SIGBUS、记录锁不防同进程其他 fd、pty_fork 会话语义均正确）。

## ❌错误

### E1. [W] 版本署名错误："第1/2版为 Stevens 独著"（第 3 行）

W. Richard Stevens 于 1999 年 9 月去世，第 2 版出版于 2005 年——不可能是 Stevens 独著。第 2 版实为 Stephen A. Rago 在第 1 版基础上的全面修订（出版方署名 Stevens & Rago / Rago 修订，视目录口径）。第 1 版（1992）确为 Stevens 独著。应改为"第 1 版 Stevens 独著；第 2 版（2005）由 Rago 修订"。

### E2. [W] exec 属性清单：把三处 fork 语义安到 exec 头上（第 54 行）

原文："exec 后保留：fd（除非 FD_CLOEXEC）、已忽略/默认的信号处置、进程 ID、未决信号被清除、锁不继承；重置为默认：捕捉的信号处置、共享内存脱离、itimer 清零。"

三个子错误点（经典 fork/exec 对，作者把方向写反了）：

1. **未决信号被清除** —— 错。POSIX 与 Linux `execve(2)` 均规定 pending signals **跨 exec 保留**；清空未决信号集的是 **fork 的子进程**（子进程 pending 集为空）。
2. **锁不继承** —— 在 exec 语境下错。fcntl 记录锁**不随 fork 被子进程继承，但跨 exec 保留**（APUE 14.3 原句即这一对：锁属主是"进程+文件"，exec 不改 PID）。
3. **itimer 清零** —— 错。`setitimer(2)`：interval timers 不被 fork 子进程继承，但**跨 execve 保留**。

另：这三项"被清除/不继承"的事实被列在"exec 后**保留**："引导词之下，句内自相矛盾（叠加维度③）。
该句正确的部分：fd/FD_CLOEXEC、忽略与默认处置保留、捕捉处置重置、System V 共享内存跨 exec 脱离（`shmat(2)` 原句）——均无误。

## ⚠️存疑

### S1. [R] "signal 已废"表述过强（第 66 行）

ISO C 至今仍标准化 `signal()`；APUE 10.22 的立场是"各实现历史语义不一（System V 重置+不阻塞 vs BSD 语义），可移植代码应使用 sigaction"，而非"已废弃"。宜弱化为"避免使用/以 sigaction 替代"。

### S2. [R] SIGHUP 收件人压缩不准确（第 61 行）

精确语义：终端（modem/网络）挂断时，SIGHUP 发给**控制进程（会话首长）本身**；**会话首长退出时**才向**前台进程组**发 SIGHUP+SIGCONT。原文把两个场景的收件人都写成前台进程组，是常见简化；后台任务被杀通常还叠加 shell 转发（huponexit）与孤儿进程组规则。结论方向对，机理压缩。

### S3. [R] system() 对 SIGCHLD 是"阻塞"而非"处理"（第 57 行）

APUE 8.13 教科书实现：调用者侧**忽略 SIGINT/SIGQUIT**、并在 system 执行期间**阻塞 SIGCHLD**（防止调用者的 waitpid 被干扰），"处理 SIGCHLD"易被读成安装 handler。

### S4. [R] "pthread_mask" 函数名错误（第 73 行）

应为 `pthread_sigmask`；`pthread_mask` 不存在。

### S5. [R] 章节归类内部矛盾（第 14–15 行 vs 第 19 行）

第 14 行把 Ch.11 归入"终端与高级主题（Ch.11, 18–19）"，但 Ch.11 是线程；与第 15 行"线程（Ch.11–12）"及第 19 行"Ch.11 线程"自相矛盾（第 19 行是对的，属文档内部自愈）。另第 15 行"Ch.15 前后"无依据——线程恰为 Ch.11–12，Ch.15 是管道/FIFO。

### S6. [R] "延迟分配（write 到管道满/文件系统满的行为）"表述混乱（第 28 行）

"写满阻塞"属 Ch.15 管道语义，"延迟分配"非 APUE 术语（更像 ext4 delayed allocation 概念混入），二者拼在一行且挂在 Ch.3 之下，所指不明。

### S7. [R] "与 UNP1 卷3 的 Unix 域协议呼应"引用错位（第 82 行）

UNP 没有卷 3；Unix 域协议在 **UNP1 Ch.15**。卷 1/2/3 的三部曲是《TCP/IP 详解》。与库内 06-tcpip-vol3 混淆。

## 💡补充

### B1. [V] vfork 完全缺失（重点区域明确列出而笔记未覆盖）

APUE 8.10 的 vfork 语义：子进程**共享父进程地址空间**（非复制）、父进程**挂起**直到子进程 `_exit`/`exec`；SUSv4（POSIX.1-2008）将其标记为 obsolescent；Linux 实现为 `CLONE_VM|CLONE_VFORK` 的语义优化。这是 fork 章的高频考点，建议在"进程控制"节补一段。

### B2. [V] Ch.14 遗漏 select/poll（I/O 多路复用）

笔记的"高级 I/O"节覆盖 readv/writev、mmap、记录锁、O_NONBLOCK，但缺 APUE 14.4–14.5 的 **select/poll 多路复用**——它是该章核心之一，也是通往 UNP1 Ch.6（epoll 前身概念）的关键衔接点。

### B3. [V] "信号不排队"宜限定范围

笔记多处说"标准信号多次到达只投递一次"（正确）；可补一句边界：POSIX 实时信号（SIGRTMIN–SIGRTMAX，经 `sigqueue` 发送）**按队列排队**且可携带 `siginfo_t`（配 SA_SIGINFO），排队上限 `RLIMIT_SIGPENDING`。

## 结构与引用检查

- **[nn] 书号引用（维度④）**：全文 grep 无任何 `[nn]` 引用 → 无 01–15 越界问题，N/A。
- **结构六要素（维度⑤）**：与兄弟笔记（04/07/08）模板一致，六要素齐全——① 书籍元信息/定位（头部）② 全书结构脉络 ③ 核心知识提炼 ④ 经典陷阱速查 ⑤ 与其他书目的关系 ⑥ 推荐精读章节。结构合格。
- **章节号核对**：第 19 行的第 3 版章节映射正确（Ch.11 线程 / 12 线程控制 / 13 守护 / 14 高级 I/O / 15–17 IPC（15 管道、16 套接字、17 高级 IPC）/ 18 终端 / 19 pty / 20 数据库库 / 21 网络打印机）；"21 章"总数正确；推荐精读章节的 8 个章节号全部正确。
- **小笔误**（不影响知识正确性）：第 47 行 "bbs" 应为 "bss"；第 12 行 "stdiobuf 缓冲三模式" 措辞怪异（应为 "stdio 缓冲三模式"）；第 102 行陷阱表 "unlink 前提" 悬空无解释。
