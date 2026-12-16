# UCCL 能力提炼卡（CAPABILITY.md）

> 处理仓库的目的=提升自己的能力（用户令 2026-11-19）。五类萃取：a)工程模式 b)领域心智模型 c)工具配方 d)方法论 e)反模式坑。
> 每条=模式名+一句话本质+本仓行号锚证+可迁移场景+建议去向（skill 候选/武器库/纯认知）。
> 素材源：knowledge-graph.json（**二轮 266n/626e/15 层/16 步@30cd98a2**）+ 9 批分析回执勘误 + NOTES-DIGEST 53 条（二轮）。
> 二轮（2026-11-19 夜）：L874 bug 修复后 HEAD 刷新触发全链重跑；旧轮 31 条全保留（源码仅一处 bug 修复，锚仍有效），新增 e9/e10/d3。

## a) 工程模式

### a1. 能力符号探测定级（dlopen 探测链）
- **本质**：不信任版本号，dlsym 逐符号探测存在性给 provider 定级——缺符号=nullptr，调用方必须判空，能力面在装载期一锤定音。
- **锚证**：`src/providers/provider.cpp:44-66` openCommLib 探测链；`provider.h` ucclOriginOps 全表"缺符号=nullptr"；comm.cpp:196-200 kernelOk 双符号探测。
- **可迁移**：任何"多后端可选依赖"场景（多 GPU 厂商/多数据库驱动/多压缩库）——用探测代替版本判断，版本号会说谎、符号不会。
- **去向**：**skill 候选**（已蒸馏进 multivendor-gpu-comms skill，本仓是源头实证）。

### a2. wire 尾部追加铁律（协议演进不死机）
- **本质**：线上协议结构只许尾部追加字段（旧读端按 size 截断、新读端 bounds-checked 解析），protoVer 不必 bump。
- **锚证**：`src/core/proto_v3.h:43` UCCL_IDENT_WIRE_SIZE=308——v3 起点 230B 经 M1（ibverbs 素材）/M2（kernelOk）/多 QP 三次尾追到 308B；解码"全程 bounds-checked 绝不 UB"（proto_v3.h:4）。
- **可迁移**：一切跨进程/跨机器二进制协议（RPC 框架/分布式训练握手/嵌入式总线），尤其不能强制同步升级的场面。
- **去向**：**武器库**（协议设计首则）。

### a3. SysV 大结构按值传参（ABI 陷阱实证）
- **本质**：C ABI 下 >16B 结构体走栈传值，换 void* 传指针会错位后续参数——128B uniqueId 必须按值。
- **锚证**：`src/providers/provider.h:8-10` 注释钉版"用 void* 传指针会错位后续参数，.11 真 NCCL 2.23.4 实证 rank 读到栈垃圾"。
- **可迁移**：对接任何 C ABI 动态库（尤其逆向/兼容层），函数指针表签名设计。
- **去向**：**武器库**（ABI 陷阱清单条目）。

### a4. 三层 dlopen 回退链（厂商实例宏模板）
- **本质**：一份 UCCL_DEVICE_INSTANCE 宏模板展开 4 厂商实例（nv/ts/mx/hg），每实例三层库名回退（如 hg 回退 libgalaxyhip.so.5）+streamCreate 双变体兼容。
- **锚证**：`src/device/device_cuda_family.cpp:89-151` 宏定义+4 处实例化展开 4×13 static 函数。
- **可迁移**：同名接口多实现多库名场景（GPU 后端/BLAS 后端/音频驱动），宏模板消复制粘贴。
- **去向**：**纯认知**+multivendor-gpu-comms skill 已收录配方。

### a5. GPU kernel 可插拔（运行时 dlopen 加载+CPU 回退）
- **本质**：主库不强链 CUDA——UCCL_KERNEL_LIB 环境变量指向 kernel so，dlopen+dlsym 拿 ucclMergeLaunch/ucclCopyLaunch，缺省优雅回退 CPU 归并。
- **锚证**：`src/xplane/coll_mixed.cpp:22-45`（copyKernel :29/mergeKernel :42 dlsym）；`kernels/merge_add.cu:33-65` 导出面；g_mergeTried 单次探测防重入。
- **可迁移**：加速器可选依赖（GPU/NUMA/压缩 offload），"有则加速无则正确"的正确性优先设计。
- **去向**：**武器库**。

### a6. 防御判别器（三前缀门面的句柄守门）
- **本质**：一个进程可能同时载入原厂库与 UCCL——每个兼容 API 入口先 ucclHandleOurs() 判句柄归属，不是自己的立刻转原厂，绝不吞别人的调用。
- **锚证**：`src/api/nccl_compat.cpp:17` ucclHandleOurs；ixccl* 兼容面 ~40 函数（:148-392）全走此门。
- **可迁移**：一切"接管型中间件"（LD_PRELOAD hook/兼容 shim/代理库）的第一课：**先判是不是自己的，不是就完美转发**。
- **去向**：**skill 候选**（接管型中间件守门模式，torch-takeover 配方的 C 层对应物）。

### a7. 架构红线可执行化（lint 即架构）
- **本质**：把"src/api+include 禁 dlopen"这类架构约束写成 grep 门禁脚本进 CI——规则不留在文档里，留在可执行检查里。
- **锚证**：`scripts/lint-gates.sh`（src/api+include 禁 dlopen，当前全绿）+ ci-local.sh 串联。
- **可迁移**：任何分层架构防腐（禁跨层 import/禁特定 API/禁新依赖）。
- **去向**：**武器库**（+harness-engineering 互引：完成判定外部化）。

### a8. 双域平面架构（域内直转+跨域自建）
- **本质**：单域内绝不重造轮子（原厂库直转 12 op 函数指针），跨域才走自建 xplane（ibverbs+xchan+混合域算法）——分派点只有一个：ucclCollRun。
- **锚证**：`src/core/comm.cpp:590-634` ucclCollRun（多域→ucclMixedCollRun，单域→ucclPlanResolve→原厂直转）。
- **可迁移**：middleware 设计的核心判断——**哪里是现成能力的边界，哪里才开始自建**。
- **去向**：**纯认知**（架构判断力）。

## b) 领域心智模型

### b1. 集合通信=算法×协议×拓扑三维矩阵
- **本质**：allreduce 性能空间={Tree,Ring}×{LL,LL128,Simple}×尺寸×拓扑，选择器在矩阵上扫。
- **锚证**：`scripts/remote/algosweep.sh` 7 尺寸×3 算法×4 协议扫描矩阵；coll_mixed.cpp 混合域算法。
- **可迁移**：读懂任何集合通信库的性能调优面（NCCL/HCCL/RCCL 同构）；与 collective-quant skill 的时间模型互证。
- **去向**：**纯认知**（+collective-quant skill 交叉）。

### b2. "域"是拓扑事实不是配置
- **本质**：同 PCIe 拓扑摘要（pcieDigest）=同域=可用原厂域内通信；域划分由探测到的拓扑决定，bootstrap 阶段用身份帧交换+域 leader 选举固化。
- **锚证**：proto_v3.h ucclIdent.pcieDigest 字段；bootstrap.cpp ucclPartitionDomains（comm.cpp:318/326 调用）。
- **可迁移**：异构集群通信设计（GPU+CPU 混部/多芯粒集群）。
- **去向**：**纯认知**。

### b3. NCCL 兼容面=版本钉死+生态补全两条腿
- **本质**：签名按 2.28.9 公共面冻结（NCCL_VERSION_CODE 打包 22800 基线口径），同时补天数 ixccl* 兼容面与 NV torch 2.13 标准名（ncclCommFinalize/ncclAlltoAll 等）——兼容是三方工程：原厂+库自身+上层框架。
- **锚证**：`src/api/nccl_compat.cpp:148-392`（ixccl* ~40 函数+NV 补全 ~25 函数）；nccl_compat.h 冻结口径注释。
- **可迁移**：给任何 C ABI 库做兼容层的 scope 判断。
- **去向**：**武器库**。

## c) 工具配方

### c1. 一命令 CI 门（双 preset 构建→分级测试→lint 三段）
- **本质**：ci-local.sh 把 host-debug/host-san（ASan）双构建+t_l1_*/t_l2_* 分级测试+lint 闸串成一命令，UCCL_FAKE_DIR 假 provider 让无 GPU 环境也能跑。
- **锚证**：`scripts/ci-local.sh`；D9 noexec 备注入 languageNotes。
- **可迁移**：硬件依赖库的本机 CI 设计（fake 注入+sanitizer 矩阵）。
- **去向**：**武器库**。

### c2. 远程实验矩阵脚本家族（deploy 为基座）
- **本质**：deploy.sh 只做"rsync+远端 Release 构建"一件事，mixed/tp_cross/model_zoo/path3_sweep 全部复用 /tmp/uccl-r 基座拼实验臂——脚本家族=共享部署层+薄实验层。
- **锚证**：`scripts/remote/deploy.sh:17` /tmp/uccl-r；threshold_scan 对 deploy 的前置依赖；model_zoo 四臂 gdbase/gdqps2/d2tcp/d2ibv。
- **可迁移**：多机实验工作台（部署层只写一次）。
- **去向**：**武器库**。

### c3. 接管冒烟三验（编译+nm+运行）
- **本质**：kernel_smoke.sh 对 merge_add.cu 用 clang 直接编译+nm 双验符号（ucclMergeLaunch/ucclCopyLaunch）+真机跑——接管正确性三件套。
- **锚证**：`scripts/remote/kernel_smoke.sh:27`；modelzoo_sweep→kernel_smoke 血缘边（图谱 depends_on）。
- **可迁移**：动态库符号契约验证（torch-takeover 三件套配方的 kernel 版）。
- **去向**：**武器库**（与 uccl-torch-takeover-recipe memory 互引）。

## d) 方法论

### d1. 探测→定级→回退的优雅降级梯
- **本质**：一切外部能力（provider/kernel/ibverbs）都是"探测（一次）→定级（记结果）→回退（安全路径）"三步，失败不上抛而是降级。
- **锚证**：g_mergeTried/g_copyTried 单次探测标志（coll_mixed.cpp:20-21）；ibvOk 字段进身份帧（proto_v3.h）；device_null.cpp 空实现兜底。
- **可迁移**：任何可选依赖系统的容错骨架。
- **去向**：**纯认知**。

### d2. 正确性第一的优先级排序
- **本质**：AGENTS.md 钉版"正确性第一"落到每个决策：bounds-checked 解码绝不 UB、CPU 回退保正确、防御判别不吞调用、AllReduce-Sum 规避天数 Broadcast 缺陷（宁可换算法不做错）。
- **锚证**：AGENTS.md 定位行；coll_mixed.cpp languageNotes（AllReduce-Sum 规避）。
- **可迁移**：基础设施库的价值观排序（性能可测量地赢，正确性不可测量地输）。
- **去向**：**纯认知**。

## e) 反模式坑

### e1. tree-sitter C/C++ 盲区七类（本仓全实证）
- **本质**：静态提取对 C/C++ 的系统性盲区清单——纯声明头/宏两段式/条件编译块/void* 线程主函数/extern "C" 块/指针返回型函数定义/普通导出函数，全仓 9 批逐一踩中并人工补齐。
- **锚证**：批 1 回执（extern "C" 块 ~65 函数漏提）、批 3 回执（指针返回型工厂 4 个漏提）、批 4 回执（`*` 返回型 4 个漏提含 51 行大函数）、批 5 回执（普通导出 Find/At 漏提）、批 9 回执（.cu 全盲 4 函数补齐）。
- **可迁移**：understand 流水线 C/C++ 仓派发模板必带条款；任何基于 tree-sitter 的代码分析。
- **去向**：**skill 候选**（understand 流水线资产，DISPATCH-TEMPLATE C/C++ 特例升级）。

### e2. 跨批命名空间不统一→merge 悬空
- **本质**：不同批工人对同一文件用不同节点前缀（file:CMakeLists.txt vs config:CMakeLists.txt），merge 时后者 drop——9 条边靠前缀修回救活。
- **锚证**：merge 日志 13 issues；批 8 用 file: 批 6 用 config:。
- **可迁移**：并行工人产物的 schema 契约必须前置约定（工具-schema-契约三角对齐钉版的再现）。
- **去向**：**武器库**（派发模板加前缀约定条款）。

### e3. 注释/代码漂移
- **本质**：mixed22.sh 注释说 UCCL_KERNEL_LIB_A/B 分端指定，代码只透传统一 UCCL_KERNEL_LIB——注释描述的意图从未实现。
- **锚证**：`scripts/remote/mixed22.sh`（批 8 回执勘误 3）。
- **可迁移**：读代码以代码为准；写代码注释与实现对齐检查。
- **去向**：**纯认知**。

### e4. 文档悬空引用
- **本质**：AGENTS.md 文档路由表引用 docs/SOURCES.md 与 docs/ADR/，盘上不存在——文档自称的结构与实际脱节。
- **锚证**：`AGENTS.md:36/39`（批 6 回执勘误 1）；README "D1-D23" 实为 D1-D27、目录漏 router.cpp 同病。
- **可迁移**：文档可信度审查第一招——引用的目标存在吗？
- **去向**：**纯认知**。

### e5. 构建外孤儿符号
- **本质**：placeholder.cpp 在仓里、在扫描里、不在 add_library 里——零消费者死符号，图谱如实钉版不美化。
- **锚证**：`src/placeholder.cpp`（批 9 回执甄别 4；CMakeLists add_library 未收录）。
- **可迁移**：图谱/文档对死代码的诚实标注。
- **去向**：**纯认知**。

### e6. 双实现演化未迁移
- **本质**：kvstore.cpp:17 static resolveHost 与 net_help.h:7 inline ucclResolveHost 逐行同逻辑——共享件抽出后旧调用点没迁移，同逻辑两份。
- **锚证**：批 3 回执勘误 4（两节点 languageNotes 互指）。
- **可迁移**：重构"抽公共函数"必须全量迁移调用点，否则是负优化。
- **去向**：**纯认知**。

---

## 💎 explain 写手增量（12 篇 22 条标记，去重后精选 9 条并入）

### a9. 对齐段+扩展段双轨枚举（01 篇）
- **本质**：与 NCCL 逐值对齐的枚举段冻结不动，UCCL 扩展值从固定偏移起编号——兼容面零漂移，扩展面自由生长。
- **锚证**：`include/uccl/uccl_types.h`（五枚举对齐段+扩展段）。**可迁移**：任何 drop-in 兼容层的枚举设计。**去向**：武器库。

### a10. gdTried 序位保护（04 篇）
- **本质**：快速路径尝试只许消耗一次（rdGdTried 置位后回退主路径不再重试）——失败信息也是资源，重复尝试=重复踩坑。
- **锚证**：`src/xplane/coll_mixed.cpp:822-824`（rd 序位已消耗注释）。**可迁移**：一切"快路径+回退"结构的防重入。**去向**：武器库。

### a11. 恒零贡献源复用（04 篇）
- **本质**：归并中贡献恒为零的域直接复用目标缓冲不产生拷贝——代数性质（x+0=x）变成性能。
- **锚证**：coll_mixed.cpp 归并循环。**可迁移**：归并/聚合类算法。**去向**：纯认知。

### a12. 素材嵌身份帧免二次交换（05 篇）
- **本质**：跨域通信素材（IB LID/GID/QP 号/rkey）直接嵌进 bootstrap 身份帧——一次全员交换同时完成身份与连接素材分发，省一整轮 KV 往返。
- **锚证**：`src/core/proto_v3.h` ucclIdent 尾追段（lid/gidLen/gid/qpNum/rkey 字段）。**可迁移**：分布式握手协议设计。**去向**：武器库。

### a13. 读写器镜像+全消费校验（05 篇）
- **本质**：wire 写入器（wrU8/U16/U32/U64）与读取器镜像实现+读取端全量消费校验（读多少字节与写多少字节对账）——编解码对称性用结构保证。
- **锚证**：`src/core/proto_v3.cpp`（写入器匿名 ns+读取器导出）。**可迁移**：二进制协议编解码对。**去向**：武器库。

### a14. imm 位打包消灭二次素材交换（09 篇）
- **本质**：RDMA WRITE_WITH_IMM 的立即数位携带消息号/通道号——数据一次 WRITE、元数据搭车 imm 完成事件，零额外往返。
- **锚证**：`src/xplane/ibv_transport.cpp`（8B imm 双槽通知）。**可迁移**：RDMA/零拷贝协议设计。**去向**：武器库。

### a15. 剧本化实验+钉版注释（12 篇）
- **本质**：实验脚本头部固化端口预算表/占用硬闸/踩坑清单——实验床的运维经验零口传累积，全写进脚本。
- **锚证**：`scripts/remote/mixed.sh` 开跑卫生三件套；model_zoo.sh 容器加载姿势钉版（L80-83）。**可迁移**：一切共享实验环境。**去向**：武器库。

### e7. RTLD_DEEPBIND 符号共存坑（03 篇）
- **本质**：接管库与原厂库同名符号共存时，原厂内部 PLT 自调可能解析进接管库——DEEPBIND 强制原厂用自己的符号（ASan 构建须去掉）。
- **锚证**：`src/providers/provider.cpp:36-42`（#if !__SANITIZE_ADDRESS__ 条件编译）。**可迁移**：一切 LD_PRELOAD/兼容层加载。**去向**：**skill 候选**（并入 multivendor-gpu-comms ABI 陷阱节）。

### e8. 文档功能开关不存在（组 2 新勘误）
- **本质**：vendor_probe.md:17-18 声称 UCCL_INFO_JSON=1 输出 JSON，uccl_info.cpp 全文无此分支——文档描述了从未实现的功能。
- **锚证**：`tools/vendor_probe.md:17-18` vs `tools/uccl_info.cpp`（grep 零命中）。**可迁移**：e4 文档悬空引用同族。**去向**：纯认知。

### e9. 盲区⑦跨轮复现：普通导出函数漏提（二轮 merge）
- **本质**：tree-sitter 对"普通导出函数"（无 static/匿名 ns/奇形返回值的常规定义）也会漏——ucclActiveProvider/ucclProviderSetLoadError/openRuntimeLib 三函数两轮各漏一次，路径不同结果相同。盲区清单不能指望一轮补净，**merge 悬空边是盲区的探测器**（calls 边指向不存在节点=批工人漏建目标）。
- **锚证**：二轮 merge 3 悬空 calls 边（src/core/comm.cpp:23 / src/providers/provider.cpp:87/:81 源码核实后补建）。
- **可迁移**：一切"生成器+人工补齐"的流水线——把悬空边当免费审计信号读。**去向**：e1 C/C++ 盲区清单补强。

### e10. 工具间 schema 契约漂移（二轮坑）
- **本质**：community_layers.py 吃 {nodes,edges}，phase4_prep.py 吐 {fileNodes,importEdges,allEdges}——同流水线上下游工具 schema 不一致，直接串联 IsADirectoryError/KeyError 二连。上轮首用时人工转换过但没固化，二轮重新踩。
- **锚证**：二轮 phase4/5 实录（转换脚本 /tmp/uccl_comm_input.json 5 行 json.dump 打通）。
- **可迁移**：一切自研工具链——**工具间 schema 契约要么同源要么在编排层写死适配**。**去向**：纯认知（pipeline-bin 待修：community_layers 加格式自适应）。

### d3. 旧图谱人工资产搬回配方（增量轮方法论）
- **本质**：小改动的增量重跑（HEAD 只动一个文件）时，上轮人工补齐的盲区节点是现成资产——old-only 节点集 diff 出来，剔除变更文件相关者后全量搬回+关联边两端存在性回补，比重新人工补齐快一个量级且零漏。本轮 56 节点+203 边 5 分钟收编，图反超上轮（243→266）。
- **锚证**：二轮 merge 实录（old-only=56：kvstore/xchan 指针返回型、compat extern "C"、types.h 声明头——全是上轮人工补的硬骨头）。
- **可迁移**：一切"轮次制"知识工程（图谱/文档/评测基线的版本化增量）。**去向**：**武器库**（understand 流水线增量轮标准步）。

### d4. 对照孤立差异法（04 篇💎，bug 发现方法论）
- **本质**：同构代码群是最强 bug 探测器——三处逐字同构（L349/L694/L823 syncUser 判据）逐字比对揪出第四处异类（L874 写反）。同构意味着"应该相同"，任何一处偏离即嫌疑；配套纪律=任何一处改动三处联审、新增第四处直接复制正确版。
- **锚证**：coll_mixed.cpp L874 修复 commit 30cd98a（本流水线 explain 精读发现→TDD 红绿→ci-local ALL GREEN）。
- **可迁移**：一切有模板/复制粘贴演化史的代码库审计。**去向**：**武器库**（对照六查的代码版；practice-methodology §互引）。

### d5. 测试矩阵漏格=bug 藏身处（04 篇💎）
- **本质**：childMain4 测了 AR/BC/AG/RS 四 op 唯独漏 RD——bug 恰在漏掉的那格活了半个月。五 op×单/多 rank 域×GD on/off 的矩阵里，"注释写了代码没跑"的格子是结构性盲区。**测试也会注释/代码漂移**。
- **锚证**：tests/l2/t_mixed.cpp childMain4（L155 起）修复同 commit 补 RD Max root=0 段，修复前 [rk0] RD r=2 红。
- **可迁移**：一切参数矩阵型测试（op×拓扑×开关）——审计时先画矩阵找零覆盖格。**去向**：**武器库**。

### a16. 实验脚本头注口径污染（12 篇💎）
- **本质**：mixed22.sh L2 宣称「2+1+1 三域三栈、三厂商同场史上首次」，runRank 实际只有 .14×2+.11×2——沐曦从未参与，L51 读 C 节点 r3.log 必空；L3 注释自解「可改回 2+2」——现网就是 2+2 头注未同步。**引用实验结论必须按实际拓扑口径，头注会撒谎**（这类口径错若进论文=可复现性事故）。
- **锚证**：scripts/remote/mixed22.sh L2-3 vs L43-47/L51。
- **可迁移**：一切脚本驱动实验的论文工程。**去向**：**武器库**（paper-writing-discipline 互引：数字归属先问全量/实际口径）。

### e11. 注释-代码漂移家族（二轮写手💎合集）
- **本质**：本轮新坐实一族「注释滞后于代码」——proto_v3.h:L9 化石 230B（真值 L43=308）、bootstrap.cpp L30-35 三段注释互相打架（20ms/2s-10s vs 代码 1s-60s vs 120s 口径）、README「沤曦」错字×3（L3/L41/L95）、router.cpp:L4 定标 7.86 vs L18 代码 8.32、nccl_compat.h 22800 vs D12 打包口径 22809、旧版「14 脚本」实为 13、AGENTS.md:L39 悬空引用 docs/SOURCES.md（真身 docs/specs/2026-11-05-uccl-design.md:253 附录 A）**上轮记过至今仍在**。共性教训：**数值口径一律以常量/代码为准，注释只作考古素材**。
- **锚证**：见各篇勘误注记（01/02/05/06/08/11/12）。
- **可迁移**：读任何高演化速度的仓。**去向**：纯认知（README 勘误清单同步扩容）。

## 💎 二轮 driver 会话增量（2026-11-19 22:5x，与总控线并行收官的撞号裁决：本会话 e11 并入总控版同号条目、a16 独有改号 a17）

### a17. 同构锚点联审（04 篇二轮，874 bug 的方法论沉淀）
- **本质**：同一模式在全库复制粘贴出 N 处时（三处 syncUser 判据），任何一处改动必须 N 处联审——30cd98a 的教训是同构模式会「差一处」；review/审计时把同构组当最小审计单元，对照孤立差异法（N 处逐字比对揪异类）是免 token 的 bug 探测器。
- **锚证**：coll_mixed.cpp:L349/L694/L874 三处同构（第四处曾反转）；explain 精读发现→commit 30cd98a 修复。
- **可迁移**：一切复制粘贴型代码库的 review 规程；understand 流水线 explain 阶段的标准动作。**去向**：**武器库**（d4 对照孤立差异法的执行侧规程，与 code-review skill 互引）。

### b4. 假 provider 测试经济学（二轮图谱+脚本复核）
- **本质**：UCCL_FAKE_DIR 假 provider 让无 GPU 环境跑全回归（ci-local），而 874 bug 恰在「fake 回归∩真机多卡混合」的差集里漏网——fake 测试守住接口语义，覆盖不了厂商域真机时序；两层测试是交集不是替代，触发面分析（fake∩真机）应进测试设计文档。
- **锚证**：childMain4 跑 AR/BC/AG/RS 漏 RD（t_mixed.cpp:L155 补段后红转绿）；scripts/ci-local.sh。
- **可迁移**：一切「模拟层+真机层」双轨测试的覆盖账本记法。**去向**：纯认知（d2 正确性第一的测试面补充）。

## 去向汇总（终版）

| 去向 | 条目 |
|---|---|
| skill 候选 | a1（multivendor-gpu-comms 已收）、a6（接管守门）、e1（C/C++ 盲区清单，e9 补强） |
| 武器库 | a2、a3、a5、a7、a9、a10、a12、a13、a14、a15、a16、a17、b3、c1、c2、c3、d3、d4、d5、e2 |
| 纯认知 | a4、a8、a11、b1、b2、b4、d1、d2、e3、e4、e5、e6、e8、e10、e11 |

> 二轮终版 **40 条**（上轮 31+二轮 9：总控线 e9/e10/d3/d4/d5/a16/e11 + driver 线 a17/b4；双实例并行收官撞号 e11 并入总控版、a16 改号 a17——Tai-e 协议第 6 例）。

