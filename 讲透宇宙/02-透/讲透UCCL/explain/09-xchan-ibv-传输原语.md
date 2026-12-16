# 09 · xchan：跨域传输原语——TCP/Mailbox/IB 三实现与 READ-pull 协议

> 本篇基于 commit 30cd98a 重写校准（旧版基于 2749cb7；30cd98a 那笔混合域 host 版 Reduce 修复不在本文件，本层协议未变）。覆盖 `src/xplane/xchan.cpp`（480 行）与 `src/xplane/net_help.h`（24 行）。注意：`ibv_*` 符号来自仓外 verbs.h（`xchan.cpp:3` 直接 include），图谱不为其建节点——RDMA 生态是环境依赖不是仓内资产。

## 1. 角色定位

一句话：**xchan 把"点对点可靠消息"抽象成 `ucclXChan` 接口，给出三个可互换实现**——XTcp（帧化 TCP，无 HCA 也跑得通）、XMbox（复用 bootstrap KV 总线当信箱，防火墙最友好）、XIbv（RDMA 快路径）——让 coll_mixed 的跨域算法面对统一的 `write/getOne/waitArrivals` 编程面。

在 15 层中：L8"RDMA 跨域传输"5 节点，下接 L7（KV 总线与 XMbox 一线两用），上接 L10/L11（coll_mixed 与 comm.cpp 是全部消费者）。

## 2. 内部结构

### XTcp（`src/xplane/xchan.cpp:20-105`）

帧格式 `[u32 len][u32 imm][data]` 小端 8B 头（L32-34，"与协议 v3 风格一致"）。`write` 手工序列化头再 sendAll（L31-38）；`arrivals_` 语义是"发出即视为对端将收到（测试语义）"（L37）——`waitArrivals`（L40-53）实际在等**自己收到**的对端消息数追平 target，20ms 轮询+超时返回 ucclBootstrapTimeout。`recvOne`（L78-89）：poll→8B 头→`len > cap` 判"槽容量不足=协议错"（L85）→body。工厂：`ucclXChanTcpClient`（L107-118）先 `ucclResolveHost`——L109 注释"主机名必须可解析（greatwall-pc 实证坑）"；`ucclXChanTcpServeOnce`（L120-135）accept 单连接后立即 close 监听 fd（L132）——"只服务一次"是名字也是语义。

### XMbox（L138-237）

构造拿 `ucclKVClient*` 与双 rank（L141），key 格式 `xm/%08x/%08x`。**大消息分块**：kChunk=512KB（L143-144，"KV 帧 ≤1MB 安全边距"）；多块时首块带 `[u32 totalLen][u32 nChunks]` 8B 头（L155-160），余块顺序 SET。`getOne`（L182-224）：按 peer/expect_ 序列 getWait；L189 钉版错误语义："透传真实错误类型（连接断≠超时——排空屏障依赖可见性）"；blob<8B 视为旧格式小消息（L190-196）；拼接后 `got != totalLen` 报 ProtoMismatch（L219）。`waitArrivals` 只支持本地计数（L177-179）——"等对端"由 getWait 阻塞语义承担。

### XIbv（L240-422，本篇核心）

- **staged 布局**（L241-242）：`[0, 64KB)=通知落点 | 半区0 | 半区1`，两侧同构。
- **READ-pull 覆盖协议**（L244-253 注释，钉版 2026-11-06、.14/.15 真机）：① 发送=memcpy 进自身奇偶半区（第 k+2 条与第 k 条异区）→8B WRITE_WITH_IMM 通知（imm=字节数，单包可靠）；② 接收=按**消息号**等通知（独立 consumed_ 计数——免疫对端超前，"6/7 假死"根治理）→RDMA_READ 分块拉取（≤4MiB/WR 全 SIGNALED）→本端 CQE=数据可见；③ 奇偶双区+背压：双向 op 互为背压超前 ≤1，BC 单向流由算法层 ack 背压。**WRITE-push 被否决的实证**（L250-252）：响应端 16MiB+ 写入 CQE 已到而数据未全可见——国产 HCA 放置语义不可靠；拉取完成码在发起端，硬保证。
- `write`（L259-272）：`msgN & 1` 选半区；超单半区上限报 Unsupported（L264-268）；通知内容弃用（dummy WQE），imm=长度（L271）。
- **writeGpu/writeGpuSlot**（L277-306）：M2 GPU-direct——sendbuff 显存直接 `mrc_->reg()` 注册为 READ 源（零 D2H）；通知升级为自描述素材 12B=`{u32 rkey; u64 addr}` 写对端通知区（L298-300），imm 编码 `长度|bit31|slot<<29`（L302-304）。**双槽**（0=raw/1=result）防多层连发时 raw_N+1 覆写 result_N 素材（L285-286，MODEL 62 层连发实证）。L280-281 钉版前提："发送方在 getOne 返回前不得改写 sendbuff（互背压 skew≤1 保证）；流式改写需 M3 加 ack 背压"。
- `getOne`（L309-355）：① 等第 `consumed_+1` 条通知（L312）；② 解码 raw imm：bit31=gd 标志、bit29-28=槽号、bit28-0=长度（L316-318）；③ 拉取源二选一：gd 则读本端通知区槽内 {rkey,addr}（L327-330），否则 host 路径=对端 slotAddr+kNotifyZone+奇偶偏移（L332-335）；④ rdConns_ 空走单 QP read+waitReads（L337-339），非空走 **M2-T1 多 QP 分流**：整缓冲一次 MR，`ucclGdChunkPlan` 切 4MiB 块 round-robin 散到全部 QP、末尾等全（L341-349，"QP 间无完成序依赖"）；⑤ `*imm = raw` 透传（L353，AG 非均匀域需要 peer 域张量长度）。
- `skipOne`（L357-366）：**通知级丢弃**——等 imm 计数但不 READ；T3c 定向交换里非 root 的 RD 消息只保序不需内容——READ-pull 独特红利。
- `attachRdQps`（L369-389）：多 QP 尾接，rdConns_[0]=主 QP（L376）；幂等闸（L371）；失败收缩回单 QP（L381-383），日志点名"UCCL_GD_QPS 需对端同开同建"（L382）。自由函数：工厂（L424-431）、SetPeer（L434-452，留档 lid/gid 供 attachRdQps 复用）、GetSelf（L461-470）、SetStaged（L472-479）。

### net_help.h（L7-24）

`ucclResolveHost` 三级：空/0.0.0.0→passive?INADDR_ANY:LOOPBACK（L10-12）；inet_pton 快路径（L14）；getaddrinfo 兜底（L15-23）。bootstrap 与 xchan TCP 共用。

## 3. 外部连接

- **唯一消费方 src/core/comm.cpp**（L8→L11 主边）：`ucclXChanIbv` 建 ibv 预连接（`src/core/comm.cpp:242`）、`ucclXChanMailbox` KV 降级信道（L414）、`ucclXChanTcpClient/ServeOnce` 组 TCP 数据面（L426/L433）。coll_mixed 经 comm 持有的指针间接调用。
- **依赖 L7**：XMbox 的 `ucclKVClient*` 来自 kvstore——KV 总线既 bootstrap 又 mbox，一线两用。
- **姊妹文件 ibv_transport**（同层节点）：XIbv 的 verbs 细节全委托 `ucclIbvConn/Device/MrCache`；边界=协议在 xchan、机制在 transport。verbs.h 仓外=图谱里没有 ibv_post_send 调用链——RDMA 性能问题直接读 transport 源码。

## 4. 数据流

混合域 AllReduce 跨域段、ibv+GD、单 QP：leader `writeGpu(sendbuff_gpu, len)`（L282）→ reg 注册显存 MR → 12B 素材写对端通知区、imm=长度|0x80000000（L302-304）→ 对端 `getOne`（L309）：等第 consumed_+1 条 imm → 解出 gd=1 → 从**本端**通知区读对端刚写的 {rkey,addr}（L327-330）→ `conn_->read` 从对端显存直拉到 dst → waitReads 等 CQE。非 GD 的 M1 路径同入口：对端半区地址=slotAddr+kNotifyZone+(msgN&1)*halfSz（L332-334）。若这条消息对我是"非 root 的 RD 副本"，算法层改调 `skipOne`——通知消费掉、零传输。失败路径：len>cap 报 ProtoMismatch 提示"两侧缓冲形态不一致"（L319-322）；GD MR 注册失败报 Unsupported 提示回退 host 路径（L291-294）。

## 5. 设计决策

- **三实现并存**：XTcp 保算法全链可测（无 HCA 的 CI 跑语义）；XMbox 过防火墙（KV 端口已被 bootstrap 打通，免新增白名单）；XIbv 出性能。8 方法接口是三者公分母。
- **READ-pull vs WRITE-push**：核心权衡在**数据可见性保证的归属端**。push 完成码在发送端、可见性在接收端，两端分裂；国产 HCA 上"CQE 已到、数据未全可见"的反例直接否决 push。pull 的 CQE 在发起端即数据齐，代价是多一次方向翻转时延——小消息吃亏、大消息稳赢。
- **奇偶双区而非环形队列**：靠"互背压 skew≤1"保证第 k+2 条不撞第 k 条（L252-253）；环形需四指针同步与更重背压，双区把不变量缩到一行"getOne 返回前不改写"。
- **imm 编码三用**（长度/GD 位/槽号）：WRITE_WITH_IMM 的 imm_data 是免费搭车的 4 字节，省掉两跳；借用后长度剩 29 位——半区上限远小于 512MiB，够用。
- **skipOne 只在 pull 下成立**：push 里数据已被写进我的缓冲（带宽已付）；pull"不 READ 即零传输"让 T3c 白拿优化。
- **TCP 的 arrivals 取"测试语义"**（L37）：不引入 ACK 协议，正确性由对端 getOne 收满保证——防被误用于性能口径。

## 6. 新人提示

- **上手顺序**：xchan.h 接口 → XTcp 100 行 → XIbv 的 L244-253 协议注释（全仓最值钱的注释之一）→ writeGpuSlot/getOne 位编码。
- **坑 1**：ibv 单条上限=halfSz（L264-268）——MODEL 某层梯度超限报 Unsupported，解法在调用方分批。
- **坑 2**：GD 写后不能立即改 sendbuff——L280-281 是硬约束，流式覆写需等 M3 ack 背压。
- **坑 3**：多 QP 需双侧同开 UCCL_GD_QPS（L382）——单侧开只是白建 QP。
- **坑 4**：TCP `waitArrivals` 不是"对端收到了"而是"我收到了对端的"——做排空屏障想清楚方向。
- **勘误**：XMbox 的 imm 被显式丢弃（L152/L174 `(void)imm`）——KV 总线无 imm 通道，门面签名统一但语义打折；依赖 imm 传业务语义的代码在 mbox 路径静默失真。
- **图谱盲区**：ibv_* 调用不建节点——"谁调 ibv_post_send"类问题图谱帮不上，直接读 ibv_transport.cpp。
