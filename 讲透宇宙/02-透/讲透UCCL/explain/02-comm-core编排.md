# 02 · comm.{h,cpp} —— core 编排：生命周期状态机与单域/混合域分岔

> 校准基线：commit 30cd98a（2026-11-19），覆盖重写 2749cb7 旧版；行号按当前 HEAD 核实。

## 1. 角色定位

一句话：**UCCL 的中枢神经——`ucclCommInit` 一条 436 行的主线把 provider 选择、bootstrap 身份交换、域划分、跨域链路建立、原厂 comm 创建全部串完；`ucclCollRun` 在每个集合调用上做「单域直走透传 / 多域转交 ucclMixedCollRun」的分岔**。

15 层图谱中位于 **L11 核心通信器与 score-map**，上承 L12 三前缀 API 门面（门面只做参数打包，语义入口在这里），下接 L6 provider、L7 bootstrap/KV、L8 ibv、L10 混合域算法。图谱 comm.cpp 节点 in=5 / out=23——出边全仓第二多。comm.h:L2-3 头注宣告**无全局单例**（kccl 病灶根治）：comm 自持全部状态，provider 才是进程级共享（经 refcnt）。

## 2. 内部结构

**comm.h 侧（97 行）——两个结构体一个契约**：

- **ucclXLink（comm.h:L13-22）**：本 rank 视角的跨域链路。peerDomain/peerLeaderRank/peerKernelOk（对端 merge/copy kernel 可用，ident 交换来——GD 协议角色分派依据）/chan（ucclXChan\*，tcp/ibv/mailbox 三态）/slot（接收槽；ibv 模式数据在 staged 半区经 chan->data() 暴露）。
- **ucclComm（comm.h:L24-65）**：全仓最大状态聚合体。**首字段 magic（L28）**=0x5543434c31434f4d（"UCCL1COMM"）——L25-27 钉版用途：preload 递归拦截下 nccl\* 接口收到的句柄可能实为 ixcclComm\*（origin 自调 ncclCommGetAsyncError 被拦回 uccl），凭 magic 判别直通原厂而非当 ucclComm 解引用（4 rank vLLM 真机段错误实证）。其余按块：身份（rank/world/provId/prov refcnt 持有/caps）；域模型（numDomains/domainOfRank/Dom{first,size,provId}/myDomain/myDomIdx/isLeader L41-49——first=域首 rank 即 leader 全局号）；混合域资产（domComm 域内子 comm、xlinks 仅 leader 有内容、scratch 暂存、devStage 分发暂存、stagedOwn ibv 137MB、devPeerBuf GD 收拉缓冲、devRsAg 2D 暂存、hostZero 清零源）；控制面（kvCli、kvServerKeep、mrc）。
- **ucclCollArgs（comm.h:L76-90）**：门面层统一参数包；L85 注释记录 AllToAllv 真形状（mccl 2.30.4 真头）：counts/displs 均 size_t 数组、单位=元素。

**comm.cpp 侧（634 行）——三段式**：

- **进程级路由位（L22-24）**：`g_active` 原子指针，GroupStart/End 这类无 comm 全局调用的路由依据；commInit 时 store（L152）。
- **uniqueId 端点模型（L27-117 匿名命名空间）**：UidWire=magic "UCCLID\\0\\1"+protoVer+host[64]+port（L28-34）；bindEphemeral（L36-47）占位取端口立即释放；providerIdFromEnv（L49-69）UCCL_PROVIDER > UCCL_GPU_TYPE 两级 env；ucclEndpointIdGen（L81-105）UCCL_COMM_ID 优先；ucclEndpointIdParse（L107-117）magic 校验。
- **ucclCommInit（L119-554，436 行主线）**：① provider 选择（L126-144）——env 指定则 acquire，否则按 nv→mx→ts→hg 探测（L134）。② PCIe 摘要 best-effort（L154-156）。③ bootstrap 段——world==1 快路径跳网络；**外源 uniqueId 降级（L162-180，2026-11-11 钉版）**：框架经非 interpose 路径生成 id（torch≥2.13 dlopen 懒加载 getUniqueId→真 nccl）时 id 无 UCCL 端点——退化为纯一致性 token，端点改取 UCCL_COMM_ID；ident 构建（L181-202）含 kernelOk 探测；**IB 前置段（L204-300）**——QP+staged 137MB 素材提前嵌入 ident 免二次交换（M1 钉版），UCCL_GD_QPS 1..5 多 QP 预建；原厂 uniqueId 统一取 rank0 的（L302-311——NCCL 系 bootstrap 解析 id 内 ip/port）；AllGather（L315-324）→ 域划分（L326-331）→ 混合域段（L334-515）：域表按 first 出现序（L336-341）→ 域内 origin 子 comm（**单 rank 域免创建** L346-355：domOp 对 size==1 全短路，且 1+1 场景 NV 侧 origin nccl 在受限容器 init 即段错误）→ leader 跨域链路（L370-513）：UCCL_XPLANE=tcp|ibv|mailbox|auto + **跨主机判据 crossHost→mailbox（L389-393）** + tcp 规则「较大端 listen、较小端 connect」（L416-436）+ ibv 直连对端素材从 ident 直取（L437-503，GD 多 QP 双侧同开才接线）。④ 原厂 comm（L524-535）：单域 originComm 即原厂句柄（外露契约）；混合域 originComm=domComm。⑤ KV server 保活移交（L536-540）+ 未移交 ibv 资源清理（L541-551，L542：ibvDev 已被 xlink/MRC 引用时不可释放——use-after-free 崩溃源）。
- **ucclCommFree（L556-588）**：逆序拆解，开头是 **mailbox 排空屏障**（L561-575）——rank0 提前杀 server 会截断对端最后的分块 GET（16MiB+ 真机确定性复现）；只收各域 leader 的 fin（L560：曾等全员 fin 白等 120s×N）。
- **ucclCollRun（L590-634）**：分岔点在 **L594**——`numDomains>1 → ucclMixedCollRun`；单域查 ucclPlanResolve → UNSUPPORTED 显式报错（L598-603，红线 1）→ switch 12 op 透传，四个可选 op 判空防御（L619-630）。

## 3. 外部连接（对照图谱边）

- **被谁调用（in=5）**：L12 API 门面（uccl_api/nccl_compat/mccl_compat 的 comm 生命周期与集合入口）、CMake 编入、README/DECISIONS 文档锚点。
- **调用谁（out=23）**：providers/provider.h（Acquire/Release）、xplane/bootstrap.cpp、xplane/coll_mixed.cpp、xplane/xchan.h（三态链路工厂）、xplane/kvstore.h、xplane/ibv_transport.h、device/pcie_topo.h、core/score_map.h、kernels/merge_add.cu、obs/uccl_log.h。
- g_active 被 api 层 GroupStart/End 经 ucclActiveProvider()（L23）消费——无 comm 调用的路由闭环。

## 4. 数据流（一次 4 rank 双域 AllReduce 的 init+run 全程）

torch 以 UCCL_COMM_ID=<内网地址>:29520 起 4 进程（2 沐曦+2 天数）：各 rank ucclCommInit → providerIdFromEnv → ident 打包（308B）→ bootstrap AllGather 全员互见 → PartitionDomains 分出 2 域（rank0-1 域 MX、rank2-3 域 TS）→ 域表 doms=[{0,2,mx},{2,3,ts}]，rank0、rank2 成为 leader → 域内子 comm（originId 取本域 leader ident 内已带的）→ leader 建 xlink：同 host 且全员 ibvOk → ibv 直连（QP 素材从对端 ident 直取，L445-461）→ rank0 originComm=domComm。此后每次 `ucclCollRun` 在 L594 判 numDomains=2 → ucclMixedCollRun（04 篇）。单域对照组：4 rank 全 NV 时 numDomains=1，L596 起 plan 查表直透传——**用户代码完全同构，分岔对用户不可见**。

## 5. 设计决策

**为什么 init 全串在一条 436 行主线而不拆函数？** 混合域链路建立有严格的资源移交语义（ibvPreChan 成功时移交 commFree、失败时本地清理；gdExtraQps attach 后所有权归 XIbv）——L541-551 清理段与建立段是一对镜像，拆散会让「谁拥有什么」的审计变难。

**为什么 magic 放结构体首字段？** preload 拦截场景下 uccl 收到的「comm 指针」可能其实是原厂句柄（ixcclComm\*）——首字段 magic 一次内存读取即可判别，是符号共存坑的最低成本防御。

**为什么单 rank 域免 origin 子 comm？** 实质绕开整个 origin 依赖面——L348-350：1+1 跨厂商场景 NV 侧 origin nccl 在受限容器 init 即段错误（ctypes GetVersion 实证 RC=139）；domOp 对 size==1 全短路让豁免零功能损失。

**为什么跨主机强制 mailbox？** tcp 直连要每 leader 开 29700+rank 监听口，跨主机防火墙必拦；KV 总线是已建立的单一出站连接，代价是吞吐（分块转发）。

## 6. 新人提示（坑/勘误/上手顺序）

1. **读 init 按 L119→L554 顺序配两张纸**：一张记资源所有权（谁 new、谁移交、谁 delete），一张记域编号（doms 下标=域号，first=leader 全局 rank）。
2. **originComm 语义随域数变**：单域=原厂全局 comm；混合域=域内子 comm——外露给厂商私有符号时这是契约（comm.h:L33）。
3. **tcp 模式 listen/connect 别凭直觉**：较大端 listen、较小端 connect（L416-436）。
4. **UCCL_GD_QPS 单边开启不静默**：对端没开 WARN 退单 QP（L491-492）——「双侧同开同值」是硬约定。
5. **commFree 的 fin 屏障只等 leader**（L568-574）：曾按全员设计白等 120s×N。
6. 上手顺序：comm.h 结构体 → ucclCollRun（L590-634）→ init 单域段（L524-535）→ init 混合域段（L334-515）→ 04 篇算法层。

（完）
