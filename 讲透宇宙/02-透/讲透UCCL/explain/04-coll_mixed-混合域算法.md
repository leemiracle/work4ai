# 04 · coll_mixed.cpp —— 混合域集合算法（1035 行，全仓最大）

> 校准基线：commit 30cd98a（2026-11-19），覆盖重写 2749cb7 旧版；行号按当前 HEAD 核实。
> **本版关键校准：L874 的 host 版 Reduce leader 侧 syncUser 判据写反 bug 已由本 commit 修复**——本篇写修复后状态并交代 bug 脉络（L694/L823 同构对照、childMain4 漏跑 RD 段的存活根因）。

## 1. 角色定位

一句话：**UCCL 的灵魂文件——当一次集合通信的参与者横跨多个厂商域（如 2 沐曦+1 天数+1 海光），comm.cpp:L594 把控制权交到这里，由「域内走原厂 op、跨域走 leader 间 xchan、leader 负责域边界归并/拼装」的 leader 全交换算法完成语义，M2 再叠加 GD/2D/切片流水三条显式开启的快路**。

15 层图谱中位于 **L10 混合域集合与选路**（核心创新所在），上承 L11 comm 转交，下接 L8 ibv/xchan、L4 device、L9 merge kernel（in=5 / out=19）。头注 L48-55 列六 op 骨架并钉红线：Send/Recv/SendRecv/AllToAllV 跨域 M1 显式不支持（L1030-1033）。

## 2. 内部结构（按层拆解）

**基础设施（匿名命名空间 L11-262）**：

- **mergeKernel/copyKernel（L14-45）**：dlopen UCCL_KERNEL_LIB 取 ucclMergeLaunch/ucclCopyLaunch；g_\*Tried once 标记，缺符号=nullptr 回退 CPU。
- **DevIo（L59-93）**：设备 IO 适配器。gpu 判据=`probe()==0 && devAlloc && copyH2D && !fakeOrigin`（L64）。**toDevOn（L86-91）是流序生命线**：用户流 H2D 不 sync，靠流序与用户流上的域内原厂 op 串行——L83-85 钉版：内部流 H2D 与用户流 NCCL 内核竞态（4MiB 实测内核尚在读 send 时被抢先清零→全零）。syncUser（L67-70）显式同步用户流——本篇 bug 脉络的主角就是它的调用判据。
- **domOp（L97-126）**：域内原厂 op 快捷；单 rank 域短路（L100-113：AR/AG/RD=memcpy、BC/RS=恒等）——fake 无数据语义时唯一正确路径，也是单 rank 域免 origin comm 的算法侧依据。
- **mergeElems（L131-154）**：CPU 归并，≥1M 元素多线程分段（≤8 线程；单线程 4M float add ~15ms 是 16MiB AR 主瓶颈）；mergeElemsSerial（L156-197）四 op×F32/F64/I32/I64，FP16/BF16 显式不做。
- **域内分发族（L201-260）**：**用 AllReduce(Sum) 规避原厂 Broadcast 缺陷**（L201-204：天数 libnccl 2.28.9 Broadcast 双路径崩，M0 裸库定案）——真值方贡献数据、其余贡献恒零 devStage，和=广播。stageZero（L207-218）恒零暂存；domDistributeHost（L222-246）/Inplace（L249-260）两种真值形态。

**ucclDevStageFree（L264-276）**：释放 devStage/devPeerBuf/devRsAg 三块 GPU 资产。

**ucclMixedCollRun（L278-1035）按 op 分**：

- **AR/RS（L288-728，最长）**：选路序=GD 快路（L293-493，UCCL_GD=1 或 autoroute）→lazyRole 死分支（L494-519，`if(false)` 考古——非对称路径废弃）→2D RS-AG（L521-641，UCCL_2D=1，leader 中继三段：域内 RS+AG 中继→RS 半程 0x2D/AG 半程 0x2E→域内分发）→host 主路径（L642-727）。GD 要点：allK 全员 kernel 前提（L304-309：任一端缺整体禁 GD——非对称曾致 RDMA 双端崩+CPU 回退错值）；RS 语义陷阱 L336-339（a.count=recvcount，全量=×world，曾误发半量）；2D 三重禁用（计算-回发禁/单 rank 域禁 L369-373；c95b935 越界教训 L376-378）；P1 切片流水 UCCL_GD_SLICES（L380-387）；**gdTried 序位保护**（L405-408：GD 写失败回退时多 rank 域不重做域内 RD——序位已消耗，重做=错位死锁，mailbox 真机实证；L682-688 同款）。
- **BC（L729-798）**：三步走——全员域内分发（非 root 域播垃圾被步骤 3 覆盖——域内 collective 序要求全员一致，L736-738）→leader 跨域分发+**ack 背压**（L740-767：不 ack 则 root 无限超前撞半区）；GD 变体仅限 ibv（mailbox 的 getOne memcpy GPU dst=挂死，L744-746）。
- **RD（L799-898）**——**本篇 bug 所在分支**，详见第 5 节。
- **AG（L899-1028）**：域张量全交换+按域顺序拼世界张量；非均匀域收槽必须用**对端域尺寸**（L1004-1005：曾用本端 domBytes→双越界→堆损坏，真机实证）。
- **default（L1029-1034）**：P2P 跨域显式不支持+「怎么修」指引。

## 3. 外部连接（对照图谱边）

- **被谁调用**：comm.cpp:594（numDomains>1 转交）与 comm.cpp:580（commFree→ucclDevStageFree）；tests/l2/t_mixed.cpp（4 rank 双域回归）；CMake/文档锚点。
- **调用谁（out=19）**：xchan.h（write/writeGpu/getOne/skipOne/data）、router.h（E2 自动选路）、device/device_api.h、kernels/merge_add.cu（merge/copy kernel 符号）、内部函数群。
- env 面：UCCL_GD/UCCL_2D/UCCL_GD_QPS/UCCL_GD_SLICES/UCCL_AUTOROUTE/UCCL_KERNEL_LIB/UCCL_MIXED_DEBUG/UCCL_XPLANE——全部显式开启（红线 8：未全量 L3 不进默认选路）。

## 4. 数据流（2+2 双域 16MiB AR 的 host 主路径）

rank0（MX 域 leader）视角：scratch 扩到 16MiB（L679）→ 多 rank 域 domOp 域内 REDUCE 落 leader 的 GPU recvbuff（L690-691，复用用户 recvbuff 零额外显存）→ **L694 syncUser + L695 toHost** 把域内和搬进 scratch → 跨域全交换：每条 xlink write(scratch)（L703-704）再 getOne 收对端域和（L705-708，ibv 数据在 staged 半区）→ mergeElems 逐链接归并（L712）→ domDistributeHost 域内 AllReduce-Sum 分发（L727）。GD 对照：同样域内 RD 后 sync（L349），但发送源显存直注册（writeGpu L393）、收侧 kernel 归并直写 recvbuff（L456）——零 D2H/H2D。

## 5. 设计决策 + L874 bug 脉络（本篇核心）

**syncUser 判据的三处同构与一处写反**。多 rank 域的域内原厂 op 在用户流上异步提交，leader 把 recvbuff 当数据源（toHost 或 writeGpu）前必须先同步用户流，否则读到内核完成前的旧值。全库共三处该模式：

- AR host 主路径 **L694**：`if (io.syncUser(a.stream) != ucclSuccess) return ucclSystemError;`——正确写法；
- AR/RS GD 快路 **L349**、RD GD 快路 **L823**：同款正确写法；
- **RD host 主路径 L874**：曾写成 `!= ucclSystemError`——**判据完全反转**：sync 成功返回 ucclSuccess(0)，`0 != 2` 为真→好端端的同步被误报 ucclSystemError；sync 真失败返回 2，`2 != 2` 为假→真失败反而放行，toHost 在未同步的流上读数据。即「成功反而报错、真失败反而放行」。

**触发面与发现过程**：触发条件=混合域+多 rank 域+Reduce+未开 GD（host 主路径 else 分支 L869-877）——恰是 fake 回归与真机多卡混合的交集。修复由 understand 流水线 explain 精读发现（对照孤立差异法：三处同构逐字比对揪出第四处异类），commit 30cd98a 一行改回 `!= ucclSuccess`（当前 L874 即修复后状态）。**测试侧补丁同步落地**：tests/l2/t_mixed.cpp 的 childMain4（t_mixed.cpp:L155）补 RD Max root=0 段——修复前 `[rk0] RD r=2`（红），修复后 7 test 0 failure（绿），ci-local ALL GREEN。

**bug 存活根因钉版**（PROGRESS.md 记档）：childMain4 跑了 AR/BC/AG/RS 唯独漏 RD——**测试也会注释/代码漂移**：四个 op 都测了恰恰漏掉出 bug 的那一个，触发分支零覆盖。这解释了 2749cb7 时代无人察觉。

**其余设计决策速记**：① 域内分发用 AllReduce-Sum 而非 Broadcast——单点缺陷（天数 BC 崩）换全栈最稳 op；② gdTried 序位保护——GD 回退不能重做域内 collective（序位错位死锁），宁可 leader 只补 toHost；③ 单 rank 域禁 2D（L369-373）——2D 只 merge 对端段、自身段靠域内 RD 预填兜底，单 rank 域没兜底→自身段=未初始化显存（1+1 两次复现互证）；④ allK 全员 kernel 前提——非对称 GD 的 RDMA 双端崩+CPU 回退错值均真机实证，根治=不走非对称路径。

## 6. 新人提示（坑/勘误/上手顺序）

1. **注释即病历本**：几乎每个分支都埋着真机实证注记（全零结果/堆损坏/段错误/死锁），是复现过的失败模式清单——改动前先 grep 相邻注释。
2. **三处 syncUser 判据（L349/L694/L874）是同构锚点**：任何一处改动三处联审——30cd98a 的教训是同构模式会「差一处」；新增第四处直接复制正确版。
3. **RS 的 count 口径**：a.count 是 recvcount（切片），全量=×world（L336-339/L642）——别按 AR 直觉写。
4. **调参速查**：UCCL_MIXED_DEBUG 打 mixdbg 探针；UCCL_IBV_PRE=0 排查 mailbox 被 ibv 预初始化干扰。
5. **测试漂移警惕**：childMain4 加新 op 段时检查分支覆盖——五 op×单/多 rank 域×GD on/off 矩阵里 L874 恰藏在漏掉的那格。
6. 上手顺序：DevIo+domOp+mergeElems → domDistribute 族 → AR host 主路径（L642-727，最完整叙事）→ GD 快路（L293-493）→ RD 分支（L799-898，对照 L874 读）→ BC/AG。

（完）
