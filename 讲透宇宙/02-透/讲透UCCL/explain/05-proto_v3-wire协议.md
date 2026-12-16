# 05 · proto_v3.{h,cpp} —— bootstrap 线上协议：身份帧与 KV 帧的编解码

> 校准基线：commit 30cd98a（2026-11-19），覆盖重写 2749cb7 旧版；行号按当前 HEAD 核实。
> **勘误注记**：proto_v3.h:L9 段注释仍写「身份帧（230 字节）」——这是 M0 基础段旧值；M1/M2 三次尾部追加后实际 wire 尺寸为 **308 字节**（L43 `UCCL_IDENT_WIRE_SIZE = 308` 是唯一权威），读码时以常量为准。

## 1. 角色定位

一句话：**定义 UCCL 进程间一切字节怎么上线——308B 定长身份帧（ucclIdent）与 8B 头变长 KV 帧的 pack/unpack，以「wire 结构只许尾部追加 + 解码全程 bounds-checked 绝不 UB」两条铁律（spec 红线 2）守住协议面**。

15 层图谱中位于 **L3 bootstrap 线协议 v3**，是全库最靠下的纯逻辑层之一：上承 L7 bootstrap/kvstore（身份帧的产消双方）、L11 comm（ident 构建在 init 段），自身只依赖 L2 的 uccl_types.h（protoVer/caps 数值）。图谱 proto_v3.cpp 节点 in=4 / out=21——出边是七个 reader/encode 函数被四处消费。文件名里的 v3 = UCCL_PROTO_VER 3（uccl_types.h:L69），版本号进帧头，两侧不一致显式点名（bootstrap.h:L4-5「根治 kccl 零版本协商互等死锁」）。

## 2. 内部结构

**proto_v3.h（72 行）**：

- **ucclIdent（L10-42）——一部四次追加史**：基础段 230B（magic 'U''C' + protoVer + providerId + rsvd + originLibVer + caps + rank/world + pcieDigest + host[64] + pid + originId[128]）。**第一次尾追（M1，L23-32）**跨域传输素材：ibvOk/lid/gidLen/gid[16]/qpNum/rkey/stagedAddr/stagedBytes——QP 与 137MB staged 缓冲的素材嵌进身份帧免二次交换（comm.cpp:L204 注释「M1 钉版」）。**第二次尾追（M2，L33-36，2026-11-10）**kernelOk——GD 计算-回发协议的角色分派依据（comm.cpp:L194-202 探测后填入）。**第三次尾追（M2，L37-41，2026-11-13）**gdQps + gdQpn[4]——GD 多 QP 读数据面素材（额外 QP 号数组，前 gdQps-1 个有效）。L43 常量 308 与注释「同版本同构，protoVer 不变」——**尾部追加不动版本号**是刻意的：追加段对旧对端是尾部未知字节，bounds-checked 解码器照单全收。
- **bounds-checked 读取器（L50-58 声明）**：ucclReader{p,n,off,ok} 四字段，六个 Read 函数。
- **KV 帧（L60-72）**：wire 格式 `[u32 totalLen][u8 op][u8 rsvd][u16 ver]` + 载荷；四 op——'S'=SET{key[32] valLen val}、'G'=GET{key[32]}、'V'=VAL{status valLen val}、'E'=ERR{code}；UCCL_KV_MAX_FRAME=1MiB（L63）。

**proto_v3.cpp（186 行）**：

- **读取器六函数（L5-30）**：每个先查 `off+k > n`，越界置 ok=false 返回 0——**宁可读出假零也不越界**；U16/U32/U64 逐字节小端组装（L12/18/24），无对齐假设（wire 字节流任意偏移可解——这是能对「230B 旧帧+追加段」统一处理的前提）。
- **写入器（L33-47 匿名命名空间）**：wrPut/wrU8..wrU64，同样的 cap 检查镜像。
- **ucclIdentPack（L50-78）**：按冻结字段序逐段写入；L76 尾部 padding 归零（w.off 到 308 之间补 0——追加段未用的槽不漏栈垃圾）。
- **ucclIdentUnpack（L80-113）**：三段校验序——① 截断/越界（L81 长度下界 + L108 `!r.ok`）→ ucclInvalidArgument；② 坏 magic（L110）→ ucclProtoMismatch；③ protoVer != UCCL_PROTO_VER（L111）→ ucclProtoMismatch。L109 host[63]=0 NUL 保证（防御对端发满 64 字节无终止符）。
- **ucclKVEncode（L116-149）**：按 op 组帧；L119 帧长上界预检（防 valLen 溢出构造超限帧）；'S' 带 key[32]+valLen+val、'V' 带 status+valLen+val、'E' 只带 1 字节 code。
- **ucclKVDecode（L151-186）**：头 8B 解出 total/op/ver 后三道闸——**total != len → ucclProtoMismatch（L159，注释「帧长不一致=协议错误（kccl SSO 教训）」）**、total > 1MiB → ProtoMismatch（L160）、四 op 分支各自校验 `r.off == r.n` 收尾（帧内无残饵）；未知 op → ProtoMismatch（L185）。

## 3. 外部连接（对照图谱边）

- **被谁调用（in=4+3）**：bootstrap.cpp（AllGather 里 pack 自己/unpack 对端）、kvstore.cpp（server 的 loopOnce 与 client 的 set/get 全走 KV 帧编解码）、comm.cpp（ident 字段填充——它不直接调 pack，经 bootstrap 间接）、tests/l1（协议单测）。
- **调用谁（out=21）**：七个公开函数互相之间 + 上游 include。零系统调用、零分配（除 KV 帧的 std::string）——**纯函数层，可被任何线程任意并发调用**。
- 数值依赖回到 01 篇：protoVer/providerId/caps 的合法值域都在 uccl_types.h。

## 4. 数据流（一帧身份的全生命周期）

rank2（天数）启动：comm.cpp 构造 ucclIdent（L181-202 填身份、L237-295 ibv 前置段填 QP/staged 素材、L196-202 kernelOk）→ bootstrap.cpp:L46 ucclIdentPack 进 308B 栈缓冲 → KV 'S' 帧封装（bootstrap.cpp:L49 set）→ 经 TCP 到 rank0 的 KV server → server 存储转发 → 各 rank getWait 取回 → ucclIdentUnpack（bootstrap.cpp:L67）：长度够、magic 对、protoVer=3 → 逐字段小端还原，追加段（qpNum/rkey/stagedAddr/kernelOk/gdQpn）与基础段一视同仁。跨域链路建立时 comm.cpp:L445-452 直接从 `all[peerLeaderRank]` 的 ident 取对端 QP 素材——**身份帧是混合域的配置数据库**。

## 5. 设计决策

**为什么定长 308B 而不是 TLV 变长？** 身份帧每进程只发一次、字段全体必发，定长的「一次 memcpy + 固定偏移读」成本最低；TLV 的解析灵活性在「字段顺序冻结」前提下毫无收益。追加需求由尾部追加纪律满足——代价是 rsvd 填充字段的存在（rsvd/rsvd2[3]/rsvd4[7]/rsvd5[3]）与**头注 230 旧值滞后**（本篇勘误注记的来源）。

**为什么解码宁可返回假零也不 UB？** 对端可能是旧版本、被截断、甚至恶意构造成员（fuzz 防线，proto_v3.h:L49 注释明示）。错误策略分层：结构问题（截断/残饵）→ InvalidArgument（数据面被污染，查网络）；身份问题（magic/protoVer）→ ProtoMismatch（两侧 UCCL 版本不一致，点名请统一升级）——bootstrap.cpp:L69-71 把后者翻译成人话「这是显式报错不是死锁」，直接对标 kccl 互等死锁旧伤。

**为什么 total != len 判 ProtoMismatch 而不是 InvalidArgument？** kccl SSO 教训（L159 注释）：帧长与载荷不一致意味着两侧对帧边界的认知分裂——继续读必然错位连环，这是协议级断裂而非单帧损坏，归 ProtoMismatch 让上层按「版本/实现对不上」排查。

**为什么 KV 帧限 1MiB？** 身份帧 308B、fin/rdy 8B——控制面消息天然小；1MiB 上限给 mailbox 模式的分块数据留余量（16MiB 消息切 64 块），同时防畸形 totalLen 触发巨量分配。

## 6. 新人提示（坑/勘误/上手顺序）

1. **头注 230B 是化石**（本篇勘误注记）：引用 wire 尺寸一律用 UCCL_IDENT_WIRE_SIZE（308），别抄 L9 注释。追加史在 L23/L33/L37 三段注释里有精确日期，考古以此为准。
2. **小端是 wire 字节序约定**（L12 逐字节组装）——与主机序无关，跨架构（x86/ARM 混集群）安全；写新字段时照抄 wrU\*/ucclReadU\* 工具，不要 reinterpret_cast 结构体（对齐+序双坑）。
3. **追加字段的解码顺序必须与编码顺序逐字节一致**——pack/unpack 是手写镜像（L50-78 vs L80-107），新增字段两处同改，漏一处就是静默错位（unpack 永远成功只是值错，最难查）。
4. **KV 帧的 op 是字符不是枚举**（'S'/'G'/'V'/'E'）——调试抓包时可直接读；新增 op 记得 decode 的 else 分支兜 ProtoMismatch。
5. 上手顺序：读取器六函数（5 分钟）→ IdentPack/Unpack 对照读 → KV 帧四 op → 到 06 篇看这些帧怎么在婚介所里跑起来。

（完）
