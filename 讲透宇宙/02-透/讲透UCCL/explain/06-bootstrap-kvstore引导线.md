# 06 · bootstrap.cpp + kvstore.cpp —— 引导线：婚介所模型与 KV 控制面

> 校准基线：commit 30cd98a（2026-11-19），覆盖重写 2749cb7 旧版；行号按当前 HEAD 核实。

## 1. 角色定位

一句话：**分布式起跑线——rank0 起一个帧化 TCP KV server 当「婚介所」，各 rank SET 身份帧互相认识、GET 收齐全员、按 providerId 分域；撮合完成后单域场景控制面即退场，混合域 mailbox 模式下 KV 总线转正为常驻跨域消息通道**。

15 层图谱中位于 **L7 KV 控制面与 bootstrap**（两文件同层），上承 L11 comm（init 段调用）、下接 L3 proto_v3（帧编解码）。图谱 bootstrap.cpp in=6 / out=7、kvstore.cpp in=4 / out=36（出边全是自身方法群，L7 层内最密）。bootstrap.h:L2-5 头注钉版模型与版本协商纪律：「peer.protoVer != UCCL_PROTO_VER → ucclProtoMismatch 并点名（根治 kccl 零版本协商互等死锁——错误必须可读且点名，不许挂死）」。

## 2. 内部结构

**bootstrap.cpp（129 行）——两个函数**：

- **idKey（L8-11）**：32 字节定长零填充键生成——L7 注释钉版教训：曾因 snprintf 尾部栈垃圾致 SET/GET 键不匹配（集成测试抓出）。先 memset 清零再写，是这个 32B 键契约的防御底线。
- **ucclBootstrapAllGather（L13-113）**：① rank0 起 KV server（L18-27，port=0 时用内核分配的 actualPort）；② 全员连接（L29-41）——连接窗口随 bootstrap 超时自适应：retries = timeoutMs/20、夹在 [100, 6000]（L31-33，每次失败睡 10ms 即 kvstore.cpp:L184）——L33-35 注释钉版：曾帽 1000 次（10s），三栈混合域 rank0 冷启动（137MB staged MR 注册+GPU 探测）>10s，rank2 连不上确定性复现（2+1+1 实证），故上限提到 6000 对齐长超时窗；③ SET 自己的身份（L44-53，308B wire 经 proto_v3 pack）；④ GET 全员轮询（L55-83）——getWait 带 deadline、unpack 三段校验（ProtoMismatch 在 L68-72 翻译成人话「两侧 UCCL 版本不一致，请统一升级后重试——这是显式报错不是死锁」）、world 一致性校验（L77-81，各 rank nranks 不同直接点名）；⑤ **完成 barrier（L85-105）**——全员收齐后各 rank SET `rdy/<rank>`，rank0 收齐全员 rdy 才停 server（L85-86 注释：曾因 rank0 先拆 server 切断慢 rank 的 getWait 连接——1/8 复现竞态，集成测试抓出）；⑥ keepServer 移交（L107-111）——rank0 的 server 所有权交调用方（M1 mailbox/ibv 续用），否则 delete。
- **ucclPartitionDomains（L115-129）**：按 providerId 分组——seen[8] 首见序编号，同 provider 同域；返回 domainOfRank（每 rank 的域号）+ numDomains。

**kvstore.cpp（255 行）——server/client 双实现**：

- **resolveHost（L17-34）**：数字 IP 快路径（inet_pton）+ 主机名 getaddrinfo（greatwall-pc 这类非 IP 字面量）；passive 位区分 INADDR_ANY 与 LOOPBACK。
- **ucclReadN/ucclWriteN（L36-63）**：短读短写循环；EINTR 续传；write 用 MSG_NOSIGNAL（对端关闭不触发 SIGPIPE 杀进程）。
- **ucclKVServer**：start（L68-97）SO_REUSEADDR + port=0 内核分配 + **泵线程**（L91-95 while(running_) loopOnce）；stop（L102-107）幂等——L105 注释「loopOnce 50ms 上界 → join 必然返回」是停机确定性证明；**loopOnce（L109-166）**：poll(listener + ≤64 clients, 50ms)（L119「永不无限阻塞」）→ accept 新连接（TCP_NODELAY）→ 逐客户端**一问一答**处理一个完整请求：读 8B 头取 totalLen → 读齐 body → ucclKVDecode → 'S' 存 store_+回 ack 'V'/"OK"、'G' 查 store_→'V' 值或 'E'(code=1 not found)；畸形帧/goto drop=close+移除（**断连不是崩溃**）。
- **ucclKVClient**：connect_（L169-188）重试+TCP_NODELAY；set/get（L212-239）一问一答（sendFrame→recvFrame→decode）；**getWait（L241-255）**：deadline 循环——not found（InvalidArgument）继续轮询 20ms、网络/协议错误立即上抛（L246「不是所有失败都该等」）；L248 注释钉版：key 是 32B 且不保证 NUL 结尾，日志用 %.8s 限定长度（ASan 抓过越界读）。

## 3. 外部连接（对照图谱边）

- **被谁调用**：bootstrap.cpp 被 comm.cpp（init 段 L318 AllGather、L326 PartitionDomains）；kvstore.cpp 被 bootstrap.cpp（server/client）+ comm.cpp（mailbox 模式 kvCli 常驻，L396-403）+ xchan 的 mailbox 通道（ucclXChanMailbox 拿 kvCli 做数据面）+ tests/l1。
- **调用谁**：proto_v3（一切帧）、系统 socket API。图谱 bootstrap 的 callees 含 kvstore.h——两层是「流程编排 + 传输实现」分工。
- **双实现演化注记**：kvstore 同时服务两任——bootstrap 期是婚介所登记簿，mailbox 期是跨域消息总线。这决定了它比「一次性 bootstrap 工具」多出来的三件事：stop 幂等（commFree 异步拆）、连接保活（长生命周期）、1MiB 帧上限（承载分块数据，见 05 篇）。

## 4. 数据流（一次 4 rank 冷启动）

torch 起 4 进程（UCCL_COMM_ID=host:29520）：rank0 init→AllGather→起 KV server 于 29520（或内核分配）→ rank1-3 connect_ 重试直至窗口（rank0 可能在做 137MB MR 注册，>10s 属正常）→ 各自 SET id/00000001..03（308B 身份帧）→ 各自 GET id/00000000..03 轮询至收齐（getWait deadline=bootstrap 超时）→ protoVer/world 校验过 → 各自 SET rdy/\<rank\>，rank0 收齐 4 份 rdy → **此时婚介完成**：PartitionDomains 按 providerId 分出域表 → 单域：server 即刻 delete（bootstrap.cpp 交给 comm.cpp:L536-537 的 keepKv 判定）；混合域+跨主机：server 移交 c->kvServerKeep 常驻、全员 kvCli 保留——后续每次跨域集合的 mailbox 分块 GET 都走这条老连接（commFree 时有 fin 排空屏障，见 02 篇）。

## 5. 设计决策

**为什么选 KV store 而不是全员 TCP 全连接或 MPI bootstrap？** 全连接需要每 rank 开 world-1 个监听口（防火墙灾难）；MPI 引依赖。KV 模型=单一汇聚点：各 rank 只出站连 rank0 一个地址（UCCL_COMM_ID），广播语义由「SET+全员 GET 同键」合成——部署面最小化。代价：rank0 单点+串行转发，但 bootstrap 一生只跑一次、308B 帧，瓶颈不存在。

**为什么服务端单线程 poll 而不是 thread-per-connection？** kvstore.h:L3-6 钉版「kccl NetStore 教训的反面」三条：单线程 poll 循环零阻塞 wait（**服务端永不互锁**——它不等待任何客户端，客户端轮询）；畸形帧=断连不是崩溃；全部操作带超时上界（无 300s 无限阻塞）。50ms poll 上界让 stop 的 join 有确定性——这三条让「控制面卡死全家」这类 kccl 时代故障在结构上不可能。

**为什么 getWait 区分错误类型？** not found 是「对端还没到」——正常竞态该等；网络错/协议错是「信道坏了」——等下去必超时，立即上抛把故障提前 120s 暴露（L246）。混在一起的后果就是 kccl 式「所有错都等成超时」。

**为什么完成 barrier 用 rdy 键而不是直接收尾？** 若 rank0 收齐自己要的 4 份 id 就停 server，慢 rank 的 getWait 连接会被切断（1/8 复现竞态，L85-86 注释）——rdy 是「我也收齐了」的反向确认，rank0 只有全员确认后才拆台。这是把「汇合点」从数据面挪到控制面的经典 barrier 手法。

## 6. 新人提示（坑/勘误/上手顺序）

1. **bootstrap 超时三处联动**：默认 300s（comm.cpp:L77）可被 UCCL_BOOTSTRAP_TIMEOUT_MS 覆盖 → connect 窗口=retries×10ms（上界 60s）→ getWait deadline=同一 timeoutMs。改一处想清楚另两处，否则「连接窗口比总超时还长」类的怪象出现。
2. **注释与代码的一处小漂移**（本篇勘误注记）：bootstrap.cpp:L30-31 注释写「20ms/次重试；下限 2s 上限 10s」，代码实为 retries∈[100,6000]×10ms=1s..60s（L31-33+kvstore.cpp:L184）——L33-35 又说「对齐 bootstrap 超时窗（120s→6000×10ms）」，6000×10ms 实为 60s。三段注释互相打架，**以代码为准**；排障时按 60s 连接上界预期。
3. **key 必须 32B 定长**：新键照抄 idKey 的 memset+snprintf 形态（bootstrap.cpp:L8-11），裸 snprintf 不清零=尾部栈垃圾=SET/GET 键不匹配（历史坑）。
4. **mailbox 模式的排空语义在 commFree**：rank0 杀 server 前必须等各域 leader 的 fin（comm.cpp:L561-575）——16MiB+ 大消息对端还在分块 GET 时拆台=数据截断（真机确定性复现）。改 server 生命周期前先读那段。
5. **getWait 的 %.8s**（kvstore.cpp:L249）：32B 键打日志必须限长——ASan 实证过越界读，新日志语句照抄此形态。
6. 上手顺序：kvstore.h 三条设计钉版 → loopOnce（一问一答模型）→ bootstrap.cpp AllGather 主线 → 回 02 篇看 keepKv/crossHost 怎么决定它的生死。

（完）
