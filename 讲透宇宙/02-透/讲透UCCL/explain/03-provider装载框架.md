# 03 · src/providers/ —— 原厂库装载框架：dlopen 四栈收敛点

> 校准基线：commit 30cd98a（2026-11-19），覆盖重写 2749cb7 旧版；行号按当前 HEAD 核实。
> 本篇含 2026-11-19 当日落盘的 P0-a 勘误（GetVersion 探桩面结论反转），六篇中最新鲜的校准点。

## 1. 角色定位

一句话：**UCCL 与四家原厂通信库之间的唯一接触面——dlopen 原厂 so、dlsym 全表函数指针、符号存在性探测定级，把「四家形态各异的 NCCL 系库」归一成一张 ucclOriginOps 表 + 一个 caps 位图，以进程级单例+refcnt 供给 comm 层**。

15 层图谱中位于 **L6 原厂提供者加载**。上承 L11 comm 的 Acquire 调用，下接盘上四家原厂 so。形态定位（KCCL 先例对照）：不是 fork 上游源码，而是**门面+装载器**——原厂库按需装载，UCCL 自身零厂商代码（in=5 / out=12）。
## 2. 内部结构

**provider.h（83 行）——三类型一契约**：

- **ucclOriginUniqueId（provider.h:L9）**：128 字节结构体，CommInitRank **按值传参**——L7-8 钉版：SysV 大结构走栈，用 void\* 传指针会错位后续参数（.11 真 NCCL 2.23.4 实证 rank 读到栈垃圾）。全库最隐蔽的 ABI 坑之一，签名级防御。
- **ucclOriginOps（L13-45）**：26 个函数指针，签名按 2.28.9 公共面；缺符号=nullptr（调用方判空）。L31-32 记录 AllToAllv 真签名核对（mccl 2.30.4 真头）：counts/displs 均为 size_t 数组、sdispls/rdispls 缺一不可——**曾按 4 参形状预留，直接透传必 ABI 崩**。dt/op 一律 int 承载（红线 4，承接 01 篇）。
- **ucclProviderDesc（L47-53）**：name/id/commLibs[4]/runtimeLibs[4]/prefix。**ucclProviderCtx（L57-68）**：desc + 双库句柄 + ops + caps + originVer + refcnt + **fakeOrigin**（测试 fake 库标记，device 层据此禁真 GPU 路径）+ commPath[256]。

**provider.cpp（156 行）——装载与单例**：

- **四厂商 desc 表（L14-19）**：nv（libnccl.so.2→libcudart.so.12/11，prefix "nccl"）；mx（libmccl.so+libmcruntime.so，prefix "mccl"）；ts（libnccl.so.2+libcudart.so.10.2，prefix "nccl"——零改名 fork）；hg（librccl.so.1+libamdhip64.so，prefix "nccl"）。L10-13 注释「REVERSE-202611 逆向结论」——四栈血统是逆向实锤。
- **commDlopen（L36-42）**：`RTLD_NOW | RTLD_LOCAL` + **RTLD_DEEPBIND**——L33-34 钉版：原厂库内部 PLT 调用优先绑定自身符号，否则其内部 ncclCommGetAsyncError 会解析到 libuccl 导出的同名符号（.11 gdb 实证）；L38 条件编译：ASan/UBSan 构建下去掉 DEEPBIND（sanitizer#611）。
- **openCommLib（L44-66）**：env 优先链 UCCL_\<NAME\>_COMM_LIB > UCCL_ORIGIN_COMM_LIB > desc 列表；失败把 dlerror 细节存 g_lastLoadError。
- **openRuntimeLibImpl（L69-82）**：runtime 走 `RTLD_NOW | RTLD_GLOBAL`——**GLOBAL：满足通信库 DT_NEEDED 符号解析**（原厂库依赖的 libcudart.so.10.2 不在 ldconfig 时只有全局 runtime 能满足，.14 天数实证）。
- **ucclProviderLoad（L91-112）**：**runtime 先行**（L96 在 openCommLib 之前）——先全局铺 runtime 再 dlopen 通信库；失败组装「怎么修」诊断（L101-104）。
- **ucclProviderAcquire/Release（L114-147）**：g_singletons[5] 单例+mutex；Release 只减 refcnt，**M0 常驻不卸载**（L144-146：卸载在多 comm 场景有竞态；进程退出 OS 回收）。

**nccl_family.cpp（118 行）——符号装载与定级**：

- **GetVersion 探桩面（L28-44，本篇核心）**：版本探测优先 p 探桩面（"p"+prefix+"GetVersion"）。背景：NV nccl 2.29.7 的 ncclGetVersion 是**无 ENDBR 的 WEAK 桩——dlsym 间接调用必崩 SIGSEGV 139**（CET/IBT；另案矩阵实证三态全测，链接路径正常）；pncclGetVersion 为 GLOBAL 强符号探桩（同址、为外部探测设计）。**P0-a 勘误（2026-11-19，L39-43）**：NV 两代真库均含 T 强 pncclGetVersion（2.23.4/2.30.7 实测）——「真 NV 无 p 面」旧论断推翻，else 分支实际不触发（保留防御：老版无 p 面则放弃探测，绝不裸调弱桩）。真无 p 面的是沐曦（双代 0，但其 GetVersion 多月真机安全）。L36 钉版：判据用 name 非 prefix——ts 的符号前缀也是 "nccl"，prefix 判据曾误杀 ts。
- **UCCL_DLSYM 全表（L45-70）**：24 符号逐个 dlsym；alltoallv/alltoall/gather/scatter 四个可选（NCCL 上游无此符号，nullptr=UNSUPPORTED）。
- **必需集（L74-97）**：九符号（GetVersion/GetUniqueId/CommInitRank/CommDestroy/GroupStart/GroupEnd/AllReduce/Broadcast/AllGather）缺任一即判非可用——**点名缺哪个**（L87）。
- **能力位图（L99-112）**：has() 探测定级 SYMM_WIN/RMA_SIGNAL/ALLTOALL/SPLIT/SNDRCV/UBR；L101-103 注记 mx：mccl 2.16.5 已含 mcclCommSplit——旧四栈表「MX ❌」过时；对称内存 mx 域在独立 libmxshmem，不置位 SYMM_WIN 是正确语义。L112 海光 du\* 用 raw 名探测（不随 prefix 拼名，逆向 CONFIRMED 平行实现区）。
- **收尾（L114-116）**：fakeOrigin 标记 + GetVersion 实调取 originVer。

## 3. 外部连接（对照图谱边）

- **被谁调用**：comm.cpp（ucclCommInit 的 Acquire 探测链与 Release）、uccl_info 工具（一屏打四栈探测表）、tests/l2（fake 变体经 ResetForTest 重探）。
- **调用谁**：dlfcn（dlopen/dlsym 是全部外部依赖）+ obs 日志。nccl_family.cpp 被 provider.cpp 的 Load 尾部调用（L111）——两文件是「装载骨架 + 符号肌肉」关系。
- desc 表被 AGENTS.md/FEATURES.md 文档锚点引用（图谱 caller 边）。

## 4. 数据流（一次 MX provider 的装载全程）

用户设 UCCL_PROVIDER=mx + UCCL_MX_COMM_LIB=/opt/mx/lib/libmccl.so：ucclCommInit→providerIdFromEnv 解出 MX→ucclProviderAcquire(2)→ucclProviderLoad：① openRuntimeLib 先 dlopen libmcruntime.so（RTLD_GLOBAL 铺进全局命名空间）；② openCommLib 命中 env 路径（RTLD_NOW|RTLD_LOCAL|RTLD_DEEPBIND）；③ ucclProviderLoadSymbols：24 符号逐个入表→必需集九符号全在→能力探测 has("CommSplit") 置 UCCL_CAP_SPLIT→GetVersion 实调 originVer=23004。此后 comm 层拿到的 prov->ops.allreduce 就是直指 libmccl 内部 mcclAllReduce 的函数指针——**UCCL 自己的代码不在任何数据路径上**。

## 5. 设计决策

**为什么 runtime 先行 + RTLD_GLOBAL，而通信库 DEEPBIND + RTLD_LOCAL？** 两级对称反差是刻意的：runtime 要**让全世界看见**（满足后续任何库的 DT_NEEDED）；通信库要**只见自己**（内部 PLT 自绑定，防拦截回环——libuccl 导出的 nccl 兼容符号会劫持原厂内部调用）。若反过来：runtime LOCAL 则天数库 dlopen 直接失败；通信库 GLOBAL 则 preload 场景全库符号打架——这套组合是 .11/.14 两台真机的失败案例堆出来的。

**为什么单例常驻不卸载？** dlclose 在多 comm 场景（一个 Free 时另一个还在用）有竞态；卸载收益近零。refcnt=0 只表示无人使用，进程退出 OS 回收——**用最小复杂度换掉一整类 use-after-free**。

**为什么能力探测不做版本映射？** 探测成本是每次进程启动一次性 dlsym×十几个——微秒级；换「永不因版本表过时误判」。海光 du\* 的 raw 名探测是极端例证：按 prefix 拼名永远探不到，bit9 就成死位。

**为什么 GetVersion 小心翼翼？** 它是唯一在装载期就**实调**的原厂函数（L116），而 WEAK 桩+IBT 让「调用」本身成为风险动作。P0-a 勘误说明连「哪家的桩弱」这种结论都会被新版本推翻——防御性写法（宁可放弃探测也不裸调）比结论更长寿。

## 6. 新人提示（坑/勘误/上手顺序）

1. **别用 prefix 判断厂商**——ts 与 nv/hg 都用 "nccl" 前缀，判据必须是 desc.name（L36 曾栽过）。
2. **AllToAllv 签名是 9 参**（含 sdispls/rdispls 两组位移，provider.h:L33-35）——按 NCCL 头文件记忆写 4 参必 ABI 崩，真机实证过。
3. **UCCL_ORIGIN_COMM_LIB 是全局兜底 env**，UCCL_\<NAME\>_COMM_LIB 按厂商精确指定——多栈同机实验用后者，前者会把四家指到同一个库。
4. **san 构建的 DEEPBIND 差异**：ASan 下符号绑定异常先查 `__SANITIZE_ADDRESS__` 条件编译（L38）——同一份代码 san/非 san 行为不同是排障第一嫌疑人。
5. **加新原厂符号流程**：ucclOriginOps 加字段→UCCL_DLSYM 加行→必需集还是可选（可选则 caps 加位+调用方判空）→tests fake 库同步导出。
6. 上手顺序：provider.h 三结构 → provider.cpp 的 Load/Acquire → nccl_family.cpp 全表 → uccl_info.cpp 看探测呈现。

（完）
