# 08 · api：nccl/mccl/uccl 三前缀门面——对外 ABI 的诚实性工程

> 本篇基于 commit 30cd98a 重写校准（旧版基于 2749cb7；其间新增 torch 2.13 标准名补全面与 ixccl 私有面，本版全覆盖）。三文件约 770 行，图谱 L12"三前缀 API 门面"6 节点中的三个实现节点。

## 1. 角色定位

一句话：**src/api/ 是 UCCL 暴露给世界的三份 ABI 契约的翻译层**——`uccl*` 原生面（uccl_api.cpp）、`nccl*` 兼容面含天数 `ixccl*` 私有面（nccl_compat.cpp，393 行最厚）、`mccl*` 兼容面（mccl_compat.cpp）——只做参数翻译与转发，决策一律下沉 core（`src/api/uccl_api.cpp:104` 注释："集合操作：统一走 core 分发（score-map 唯一裁决点）"）。`mccl_compat.cpp:1` 钉版设计律："两符号面即两契约，独立文件不共享宏"。

在 15 层中：L12 上接用户进程（torch c10d / vLLM pynccl / LD_PRELOAD），下接 L11（comm+score_map）与 L6（provider）。厚度不在逻辑而在**诚实性**：每个"原厂有而 uccl 没有"的符号都显式报错绝不静默成功（红线 1）。

## 2. 内部结构

### uccl_api.cpp（226 行）

- 引导面：`ucclGetUniqueId`→`ucclEndpointIdGen`（L11-13）；InitRank/InitRankConfig 收敛到私有 `commInit`（L15-28），config 只取 timeoutMs（L26）。
- **混合域哨兵模式**：`ucclCommGetAsyncError`（L43-51）对 `originComm==null`（单 rank 域免 origin 子 comm）直接 `*asyncError=0`——L46-48 钉版动机："裸转发 null 给原厂=InvalidArgument→torch watchdog 误杀 PG（跨厂商 TP 实证 NCCLUtils.cpp:450/461）"。`UCCL_COMM_INT_QUERY` 宏（L53-59）把"本地值兜底→原厂透传"三态展开成 Count/UserRank/CuDevice 三函数（L60-62），CuDevice 本地值恒 0。
- `ucclCommOriginHandle`（L73-75）：仅 `numDomains==1` 返回 originComm，混合域不透明——上层原厂特判的唯一合法窗口。
- `ucclQueryProviders`（L77-102）：每 provider 经 Acquire 真探测回填四字段，统一盖 `pcieDigest`（L80-82）。
- 十二个集合操作（L105-180）：一律"填 `ucclCollArgs`→`ucclCollRun`"两行式，零本地逻辑。
- `ucclCommSplit`（L193-214）：缺符号返回 Unsupported（L197-199 点名 RCCL 2.22）；成功复制父字段并 Acquire 加 refcnt（L206）；L208 自曝 M0 近似："派生 comm 的 rank 沿用父"。
- GroupStart/End（L182-191）与 Register/Deregister（L216-225）走 ActiveProvider 透传。

### nccl_compat.cpp（393 行，诚实性档案）

- 枚举直 cast：`DT/OP` 两行（L10-11），依据"枚举数值与上游对齐（uccl_types.h 承载性约定）"。
- **魔数句柄判别**（L17-19）：`ucclHandleOurs` 查首字段 `magic == 0x5543434c31434f4dULL`（"UCCL1COM"）。L13-16 注释解释这是 **preload 递归拦截防护**：LD_PRELOAD 抢占后原厂内部经 PLT 自调公共符号（ixcclCommEnsureReady→ncclCommGetAsyncError）也会被拦进 uccl，句柄实为 ixcclComm*——凭魔数判"非我方=原厂内部回调，直通"，否则解引用即段错误（4rank vLLM 实证：enqueue.cc:3085→init.cc:416）。六个 comm 查询/销毁函数（L51-96）全部先判别再分流。
- `ncclGetVersion`（L28-33）：优先透传 `ucclActiveProvider()->originVer`（D10——报原厂真版本让 torch 版本分支按原厂走），无 provider 才回落编译常量。
- **ixccl\* 私有面**（L148-272，2026-11-11 钉版）：L150-156 记录背景——corex torch 的 c10d 直调 `ixcclCommInitRankConfig`（libtorch_cuda.so 未定义符号 34 个；gdb 栈 init.cc:2337 实证 bootstrap 卡 origin 临时端口被 .14 白名单拒死），"标准 nccl* 面对 corex torch 完全不生效——此前 LD_PRELOAD/文件替换 uccl arm 实为 origin 假接管"。约 30 符号与 nccl* 同委托；`ixcclCommInitRankConfig` 把 v21700 布局错位的 config 显式 nullptr 化（L165-169）；InitAll 逐卡循环（L175-183）；GroupSimulateEnd 是 corex 仿真桩（L252-254）。
- **nccl 标准名补全面**（L273-392，2026-11-12 钉版）：torch 2.13 有 41 个 nccl* 未定义符号经依赖链落到真 nccl——若真调用（如 ncclCommFinalize@shutdown）即类型混淆段错误；"全面补齐=彻底杜绝真库收到 ucclComm 指针"（L276-279）。`ncclCommFinalize` 特意 no-op（L279-283）：torch shutdown 会 finalize+destroy 连击，映射 Destroy 即 UAF（gdb 实证）。
- **显式拒绝组**（ixccl 侧 L231-270 / nccl 侧 L323-391）：MemAlloc/MemFree/RedOpCreatePreMulSum/CommShrink/Window 系/DevComm 系/Signal 系……每个都 `UCCL_LOG(ERROR, "… 暂未实现（M3 面）")` 后返回 InvalidUsage。例外：RedOpDestroy 幂等成功（未创建过无副作用，L248-251）；Suspend/Resume/MemStats 按 uccl 同步语义如实报"无可挂起/零映射"（L303-316）。

### mccl_compat.cpp（150 行，同构姊妹面）

- `mcclGetVersion` 同款 originVer 透传（L13-18）。`mcclCommInitRankConfig` 对真头 v21400 的处理："仅 blocking 可定制——uccl init 本就同步，语义等价"（L29-36）——比 ixccl 面干净，因 mcclConfig 恰无字段需承载。
- **mccl 独有面**（L84-102）：AllToAllv/AllToAll/Gather/Scatter 在 mccl ABI 是标准面——透传 uccl，注释"原厂有符号的栈真跑；NCCL 系栈 score_map 判 UNSUPPORTED"，能力差异交裁决层。
- **Ext 系列显式拒绝**（L104-149）：9 个 Ext 后缀 + RedOpCreate×2 + Destroy/InitAll/InitRankMulti/Finalize 共 16 个一律 Unsupported。注意与 nccl 面差异：nccl 侧 RedOpDestroy 幂等成功，mccl 侧直接 Unsupported（L143）——mccl 的 RedOpCreate 本就不支持，无"配对 destroy"语义。

## 3. 外部连接

- **上层**：torch c10d（LD_PRELOAD 或文件级替换命中 nccl*/ixccl* 面）、vLLM pynccl（dlopen+dlsym 按名取符号）、tests/compare_origin（逐位对拍）。
- **下层**：`core/comm.h`（ucclCollRun/Init/Free）、`core/score_map.h`、`providers/provider.h`、`device/pcie_topo.h`——L12→L11/L6/L5 三组边。
- nccl/mccl 两文件互相不 include，`DT/OP` 各一份——"独立文件不共享宏"的落实；魔数字段定义在 ucclComm 首字段——门面与 core 的契约点。

## 4. 数据流

corex torch 单机 4 卡 DDP：c10d 调 `ixcclCommInitRankConfig`（nccl_compat.cpp:165）→ config 显式丢弃走默认（L168）→ uccl_api.cpp:24 → commInit → core 建域。每训练步 `ixcclAllReduce`（L196）→ `ncclAllReduce`（L110）→ `ucclAllReduce` 填 args → ucclCollRun 进 score-map（单域透传原厂 or 混合域走 xplane）。健康检查每步 `ncclCommGetAsyncError`：若混进原厂内部 PLT 自调（句柄非我方），魔数判别失败→直通原厂（L66-69）。关停时 Finalize no-op + Destroy 真释放（L51-57）。

## 5. 设计决策

- **门面零决策**：if-else 集中在 score_map，门面才敢做"全面补齐 41 符号"的大动作——翻译层薄=ABI 扩张不引入新 bug 面。
- **版本号报原厂真值（D10）**：上层按 nccl 版本走特性分支，报 uccl 自己的号会让上游走错分支；originVer 让 uccl 在版本探测上隐身。
- **显式拒绝 vs no-op 的判据**：看"调用方拿返回值做什么"——错误能触发降级就报错（MemAlloc 类）；错误只会引发误杀就成功（Suspend/RedOpDestroy 配对）。
- **魔数放首字段**：任何指针解引用头 8 字节即可判别，不需完整类型信息；ASCII 可读可 grep。
- **两份重复而非模板**：ABI 面是外部契约，宏共享=一次宏 bug 打穿两契约；重复是隔离成本，远低于连锁回归。

## 6. 新人提示

- **上手顺序**：uccl_api.cpp 最短先读；nccl_compat.cpp 按头注释三段钉版史（ixccl 面 L150-156 → 补全面 L276-279）顺读——每段都是真机事故结晶。
- **坑 1**：给门面加逻辑的冲动——任何"顺手判一下"都会造成两路径分叉，正确位置在 core。
- **坑 2**：`UCCL_COMM_INT_QUERY` 的 CuDevice 恒 0（L62）——不是真设备号，别拿它做 per-device 逻辑。
- **坑 3**：CommSplit 的 rank 是父 comm 的（L208 M0 近似）——依赖 split 后 rank 排序的上层会踩坑。
- **勘误**："LD_PRELOAD libuccl.so 即可接管 corex torch"在 2026-11-11 已证伪（L153-155 假接管）——corex 必须文件级替换+patchelf（tp_cross 配方），preload 只是三件套之一。
- `ncclGetLastError` 返回常量串（L97-100，"M0：无持久错误串"）——是现状不是 bug，排障靠 UCCL_LOG_LEVEL=info 日志面。
