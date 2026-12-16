# 01 · uccl_types.h —— 类型契约底座

> 校准基线：commit 30cd98a（2026-11-19），覆盖重写 2749cb7 旧版；行号按当前 HEAD 核实。

## 1. 角色定位

一句话：**全库唯一的公共类型契约层——五组枚举 + 十位能力位图 + 两个版本常量，以「数值与 NVIDIA NCCL 上游对齐、禁止重排插值」的承载性约定（spec §6）把四家原厂库钉死在同一张数值表上**。

15 层图谱中位于 **L2 公共类型与日志**，是全仓被引最多的头文件（图谱 in=14 / out=10 条边，PageRank 全仓第 1、PR≈0.20）。从 L3 proto_v3 的身份帧到 L12 API 门面的对外签名，所有层最终都回落到这里的枚举数值——它不动声色地决定了「透传可以裸 cast」这个全库最核心的性能前提。

## 2. 内部结构（79 行逐段）

**ucclResult（uccl_types.h:L11-27）**：0..7 段与 NCCL 错误码逐值对齐（`ucclSuccess=0`、`ucclSystemError=2`、`ucclInProgress=7`），域内透传时原厂返回值直接 cast 回来。**>=100 是 uccl 扩展区**（L20 注释：永不与 nccl 数值撞车）：`ucclUnsupportedCapability=100`（红线 1：能力缺失显式报错，绝不静默 no-op）、`ucclNoProvider=101`、`ucclProtoMismatch=102`（bootstrap 协议不匹配点名诊断）、`ucclCrossDomainUnavailable=103`、`ucclBootstrapTimeout=104`、`ucclDeviceUnavailable=105`。这六个扩展码就是 uccl 六类「跨厂商才有的故障」的名牌，每一条在代码里都有对应的点名日志。

**ucclRedOp（L29）**：Sum/Product/Max/Min/Avg = 0..4。**ucclDataType（L31-35）**：Int8..Bfloat16 共 10 档 = 0..9，注意 Float16=6、Float32=7、Bfloat16=9——coll_mixed 的 CPU 归并（coll_mixed.cpp:L156-197）只实现 F32/F64/I32/I64 四档，FP16/BF16 显式返回 `ucclUnsupportedCapability` 而非错算（L194-195）。

**ucclProviderId（L37-43）**：NONE/NV/MX/TS/HG。四家注释本身就是逆向结论表：NV=标准 NCCL；MX=沐曦 MACA+MCCL（**全前缀改名 fork**，nccl→mccl）；TS=天数 CoreX+libnccl（**零改名 fork**，符号仍叫 nccl\*）；HG=海光 DTK+RCCL（AMD 系，**API 停 2.22**）。prefix 陷阱由此埋下——ts 的符号前缀与 nv 相同，nccl_family.cpp:L36 专门注明「判据用 name 非 prefix（ts 的符号前缀也是 nccl，prefix 判据曾误杀 ts provider）」。

**ucclCollOp（L45-53）**：9 个基础 op（AllReduce/Broadcast/Reduce/AllGather/ReduceScatter/Send/Recv/SendRecv/AllToAllV）之后，L49-51 注释记录 2026-11-07 的一次尾部追加：mccl 2.30.4 真头核对后新增 ALLTOALL/GATHER/SCATTER——NCCL 上游无此三符号，仅原厂有符号的栈（沐曦）可透传，其余走 UNSUPPORTED 优雅降级。**枚举只从尾部追加**与 wire 协议同一纪律，保证旧二进制语义不漂移。

**UCCL_CAP_\* 能力位图（L55-67）**：十位 bit0..bit9。SYMM_WIN/RMA_SIGNAL/GRAPH/FP8_COMM/UBR/ALLTOALL/SPLIT/SNDRCV/PCIE_P2P 按各自 `<p>符号族` 存在性探测。L55 注释写明 spec 红线 7：**「探测而非版本推断」**——版本号会撒谎（海光 API 停 2.22、沐曦 2.16.5 二进制已含 mcclCommSplit），符号存在性不会。bit9 DU_FASTPATH（L65-67）是 2026-11-11 逆向 CONFIRMED 的海光 duNccl\* 第二数据面：du 区间与 nccl\* 调用集零交叉、构建于标准 HIP 之上——非封装非别名，是平行实现区，**符号不随 provider prefix 走，探测用 raw 名**（nccl_family.cpp:L112 直接 `dlsym("duNcclAllToAll")`）。

**协议版本常量（L69-70）**：`UCCL_PROTO_VER=3`（wire 只许尾部追加，红线 2）、`UCCL_API_VERSION=1`。前者是身份帧 protoVer 字段的合法值，也是 bootstrap 版本协商判据（见 06 篇）。

**四个纯函数声明（L72-75）**：`ucclResultString/ucclDataTypeSize/ucclCollName/ucclProviderName`——实现在 src/types.cpp，此处是 C 门面出口。整个头被 `extern "C"`（L7-9）包裹，保证 C 门面（L12 三前缀 API）与 C++ 内核共享同一套 ABI 稳定枚举。

## 3. 外部连接（对照图谱边）

- **被谁引用（in=14）**：L3 proto_v3（身份帧嵌 providerId/caps/protoVer）、L6 provider 框架（desc 表与能力探测）、L11 comm（域划分按 providerId 分组、透传 switch 用 op）、L12 API 门面（ucclDataType 直接外露）、L10 coll_mixed（redop/dt 数值判据）、tests/l1 与 tests/l2（fake 库按同表造假）。
- **调用谁（out=10）**：只有 types.cpp 的四个实现函数与 include 链传导。它不调用任何人——**底座的定义就是不被任何人定义**。
- 数值契约最典型的消费端是 comm.cpp:L610-630 的透传 switch：`(ucclResult)o.allreduce(...)` 裸 cast 成立的唯一理由就是本文件 L3-4 的承载性约定。

## 4. 数据流（一次类型数值的全程路径）

以 vLLM 经兼容门面调 `ucclAllReduce(..., ucclFloat32, ucclSum, ...)` 为例：dt=7、redop=0 以 int 进入 ucclCollArgs（comm.h:L76-90）→ ucclCollRun 透传时原样传给原厂函数指针（provider.h:L25 签名就是 int）→ 原厂库按**自己的**枚举解释 7=Float32、0=Sum——数值表两侧一致，零转换。跨域混合路径上同一对数值进 mergeElems（coll_mixed.cpp:L158 起 switch(dt)）按 uccl 枚举归并，GD 路径再由 GPU kernel 按同表解释。**一次类型数值从用户 API 到对端 GPU kernel 全程不换算**，就是本文件存在的意义。

## 5. 设计决策

**为什么数值与 NCCL 对齐而不自定义一套？** 替代方案是「入参转内部枚举、出参转回」——每 op 两次映射，四厂商 × 13 op 的映射矩阵是纯错误面积。对齐后单域路径纯透传（comm.cpp:L609-631 一个 switch 直调），映射代码为零。代价是**永久放弃重排自由**：NCCL 若改枚举值 uccl 必须跟进，所以 L3-4 用「任何情况下禁止」的绝对语气钉死。

**扩展错误码为什么从 100 起？** 与 nccl 未来增长留 92 的间隔，同时让上层一行判断「这是 uccl 自己的跨厂商诊断（>=100）」还是「原厂透传错误（0..7）」。

**能力为什么用位图+符号探测而不是版本映射表？** 旧四栈表「MX ❌ CommSplit」被 2026-11-11 逆向推翻（mccl 2.16.5 已含符号，见 nccl_family.cpp:L101-103 注注）——版本表是快照会过时，符号探测是事实。位图形式让 caps 可整体塞进身份帧的 64 位字段（proto_v3.h:L16）随 bootstrap 一次广播全员。

## 6. 新人提示（坑/勘误/上手顺序）

1. **先读 L2-4 承载性约定再读任何枚举**——不理解的以为这是普通枚举，理解了的每次改动前先问「这个数值 nccl 是多少」。
2. **UCCL_COLL_COUNT（L52）是哨兵不是功能 op**：comm.cpp:L631 的 switch 用它兜底，新增 op 必须插在 COUNT 之前。
3. **跨域 Avg 的语义空洞**：单域透传时原厂支持 Avg（=4），但跨域 host 路径 mergeElemsSerial 四个分支都不认 Avg → 元素不归并原样放行（非崩、非显式拒绝）。读源码时留意这个 M1 边界——GD 门（coll_mixed.cpp:L328）只放行 Sum/Max/Min，Avg 会落进 host 路径。
4. **改本文件检查清单**：枚举只许尾部追加；能力位只增不重排；UCCL_PROTO_VER 只在 wire 破坏性变更时 +1，且必须面对旧新互连的 ProtoMismatch 显式报错路径（bootstrap.cpp:L68-72）。
5. 上手顺序：本文件 → types.cpp 四个实现（看错误字符串怎么写）→ provider.h 的 ops 签名（看 int 承载枚举的形态）。

（完）
