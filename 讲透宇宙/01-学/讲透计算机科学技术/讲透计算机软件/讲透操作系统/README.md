# 讲透操作系统 · 资源虚拟化：机器的分身术

> 这支负责：**一台机器怎么变成千台**——进程（CPU 分身）、虚拟内存（内存分身）、
> 文件（存储分身）、并发（时间的分身）。OS 是软件家族里离硬件最近的宪法层。
>
> GB/T 13745：52040·操作系统与操作环境（支名轻规范化）。
> 家族：[讲透计算机软件](../README.md)。

## 诞生

Atlas 1962（虚拟内存，"一层抽象喂饱一代程序"）；UNIX 1969（Thompson/Ritchie，
从 Multics 的过度工程中提炼出"小而美"）；Linux 1991（一个学生的邮件宣告
开源时代的 OS 内核）；seL4 2009（第一个全功能正确性证明的内核——理论与工程的合流点）。

## 核心问题（已解决/未解决）

- ✅ 虚拟内存与页表：给每个程序"独占内存"的幻觉
- ✅ 进程/线程抽象与抢占式调度
- ✅ POSIX 标准：Unix 接口的行业宪法（1990 年二进制兼容至今）
- 🔄 调度器的公平-吞吐-延迟三角（没有最优解，只有场景站位）
- 🔄 内核验证（seL4 之后，主流内核的验证仍是长跑）
- ❌ 并发程序的正确性成本（竞态检查/无锁结构的可用性仍是手艺）

## 这支最美的一个事实

**"一切皆文件"三个字统一了磁盘/键盘/网络/进程间通信**——好抽象的力量：
一个 syscall 词汇表（open/read/write/close）覆盖所有 IO，四十年不过时。

## 假设与依赖

假设硬件提供特权级与中断（没有这两样，隔离是空谈）；信任边界=内核态。
上游：[../讲透编译系统/](../讲透编译系统)（可执行格式/ABI）；
下游：一切用户态软件。硬件面见计算机系统结构家族（52030，建族中）。

## 教材锚

- OSTEP（Arpaci-Dusseau 三部曲，免费在线，实验配套最佳）
- xv6（MIT 6.1810 教学内核——"自己写一个"的走廊入口）
- 《Linux 内核设计与实现》（Love，工程侧）
- **Unix 侧系统编程实战底座**（姊妹知识库 `network-systems/`）：[APUE 笔记](../../../../../network-systems/knowledge/books/09-apue.md) · [UNP v1](../../../../../network-systems/knowledge/books/07-unp-vol1-sockets.md) · [UNP v2](../../../../../network-systems/knowledge/books/08-unp-vol2-ipc.md) · [TAOUP](../../../../../network-systems/knowledge/books/10-taoup.md) → 跨书主题 [T4 Unix 设计哲学](../../../../../network-systems/knowledge/topics/T4-unix-design-philosophy.md)

<!-- csdiy-bridge -->
- csdiy 对应课程：CS162: Operating System · HIT OS: Operating System · MIT 6.1810 (原 6.S081): Operating System Engineering · NJU OS: Operating System Design and Implementation · UCB: Sysadmin DeCal · CS431: Concurrent Programming · CS110: Principles of Computer Systems · CMU CS15213: CSAPP → [bridge/操作系统](../../../../../code领域/01-学习路线/csdiy/bridge/操作系统.md) · [bridge/编程入门](../../../../../code领域/01-学习路线/csdiy/bridge/编程入门.md) · [bridge/计算机系统基础](../../../../../code领域/01-学习路线/csdiy/bridge/计算机系统基础.md)
- 在哪学：[中国大学 MOOC](https://www.icourse163.org/) · [MIT OCW](https://ocw.mit.edu/) · [哔哩哔哩知识区](https://www.bilibili.com/v/knowledge)
<!-- /csdiy-bridge -->

## 五问章目宪法（待产记账）

| # | 章 | 状态 |
|---|----|------|
| 00-04 | 体系结构/近五年创新/语言特征/可构造与结构/操作系统转代码 | 📝 |

## 上下游

- 上游：[../讲透软件理论/](../讲透软件理论)（并发语义）、计算机基础家族（52010）
- 下游：[../讲透数据库/](../讲透数据库)（存储引擎建在文件与页缓存上）、
  [讲透GPU与系统级](../../../讲透GPU与系统级/README.md)（性能的地板；原「讲透高性能计算」在 main 已并入此单元）、[讲透vLLM](../../../../02-透/讲透vLLM/README.md)
