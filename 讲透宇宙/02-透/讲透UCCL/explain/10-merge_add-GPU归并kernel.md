# 10 · merge_add.cu：跨域 GPU 归并 kernel——一份模板四处编译的 65 行

> 本篇基于 commit 30cd98a 重写校准（旧版基于 2749cb7；消费方 coll_mixed.cpp 的 GD 前置条件段在两版间有细化，本版按现行源码重锚）。图谱 L9"跨域归并 kernel"层仅此 1 节点——全仓唯一 .cu。

## 1. 角色定位

一句话：**merge_add.cu 是混合域集合的"最后一公里算子"**——跨域交换回来的数据与域内结果做 `out[i] = a[i] ⊕ b[i]`（⊕∈{Sum,Max,Min}），外加 AllGather 段拼装的显存拷贝；它被编译成独立 .so（`/tmp/libuccl_merge.so`），由 coll_mixed 运行时按 `UCCL_KERNEL_LIB` 惰性 dlopen，缺省回退 CPU 归并。

在 15 层中：L9 单节点孤层，被 L10（coll_mixed——唯一消费者）经 dlopen/dlsym 弱连接引用。注意它**不在 CMake 主构建里**（全仓 CMakeLists 无 .cu 引用）——本机无 GPU SDK（D7），主产物必须无 SDK 可编；kernel 构建发生在真机（kernel_smoke.sh），是"probe 先行、能力可缺"哲学在构建体系的延伸。

## 2. 内部结构

**头注释即契约（`kernels/merge_add.cu:1-4`）**：三栈同源模板——天数 CoreX clang（`-x ivcore`）/ CUDA nvcc / 海光 hipcc / 沐曦 mxcc；导出面是 C ABI 两函数，op 数值"对齐 ucclRedOp"（0=Sum 2=Max 3=Min——注意没有 1，那是 ucclProd，kernel 不支持）。

**条件 include（L6-11）**：`__HIP__` 下显式引 `hip/hip_runtime.h`（注释：nvcc/ivcore 自带 CUDA 语义宏不引入）；`__MACA__` 下引 `mcc/mcc_global.h`——因为沐曦 mxcc **不提供 cudaStream_t 映射**（注释原文"报错 unknown type"），只能用原生 `mcStream_t`。这两段条件编译是全文件仅有的厂商分支。

**uccl_merge_f32（L13-24）**：`__launch_bounds__(256)` 钉死 block 尺寸上限；`i >= n` 越界返回（L17）；op 分支用三元表达式链（L20-22）而非 switch——Sum 加、Max/Min 比较三元，fp32 单精度。**out 可与 a 别名**=in-place 归并自身（头注释 L4），`__restrict__` 修饰下这是调用方契约（restrict 承诺无别名，但 out==a 时 a[i] 先读后写单线程内序一致，编译器只要不做跨线程重排就安全——每线程独立 i，天然满足）。

**uccl_copy_f32（L26-31）**：显存段拷贝，注释钉死"4 字节粒度"的理由链：dtype 元素天然 4 对齐 + AG 段偏移=rank*count*es 均为 4 倍数 + "非 4 倍尾部不支持，调用方保证"。

**ucclCopyLaunch（L33-47）**：入参校验三连——空指针/零字节返回 -1、`bytes % 4` 返回 **-3**（L35，4 对齐契约的显式错误码）、`blocks > 65535*32` 返回 -2（L38，grid 上限防御）。launch 语句三分支 `#if defined(__HIP__)/__MACA__/默认`，唯一差异是 stream 强类型转换（hipStream_t/mcStream_t/cudaStream_t）——L54 注释点破原因："三方 stream 强类型兼容（nvcc12/ivcore/hip/mxcc 均收紧——统一显式转）"，现代编译器不再接受 void* 隐式转 stream。

**ucclMergeLaunch（L49-65）**：同构的校验+三分支 launch。`blocks=(n+255)/256`（L52），上限 65535*32=2,097,120 blocks（L53 注释："grid 上限防御（超大消息分批=M2 优化）"——即现状单次 launch 有 2G 元素级上限，超出报 -2 而非静默截断）。

**消费方侧的加载器（`src/xplane/coll_mixed.cpp:12-47`）**：
- 两个函数指针类型 `MergeFn/CopyFn` + `g_mergeFn/g_copyFn` 与 `g_mergeTried/g_copyTried` 四静态量（L16-21）——`tried` 标志保证 dlopen 只试一次，失败不重试。
- `copyKernel()`（L22-32）：注释"与 merge kernel 同一 so（ucclCopyLaunch；缺=nullptr 回退）"——两个符号故意共库，一次 dlopen 双收益。
- `mergeKernel()`（L33-47）：读 `UCCL_KERNEL_LIB` env（L35），空则直接 nullptr（L36）；`dlopen(kl, RTLD_NOW|RTLD_GLOBAL)`（L37）——RTLD_GLOBAL 让符号进全局表（后续 copyKernel 的独立 dlopen 同句柄免二次加载）；失败打 ERROR 日志"回退 CPU 归并"（L39）；`dlsym` 取 `ucclMergeLaunch`（L42），符号缺同样回退（L43）。
- L14-15 注释钉死总语义："UCCL_KERNEL_LIB=dlopen so；缺省=回退 CPU 归并"——kernel 是**加速器而非依赖**，环境贫瘠时功能完整只是慢。

## 3. 外部连接

- **唯一消费方**：coll_mixed.cpp（图谱 L9→L10 唯一边）——GD 路径的归并与 T3b AG 拼装。GD 前置条件段（`src/xplane/coll_mixed.cpp:325-332` 附近）明确要求 `allK`（全员 UCCL_KERNEL_LIB 可用）且 `dt == ucclFloat32` 且 redop∈{Sum,Max,Min} 且（RS 时）`count % world == 0`——注释"非 leader 切片需 copy kernel；不一致=序错位——实验路径红线 8 兜底"。
- **构建入口**：scripts/remote/kernel_smoke.sh——天数 CoreX 首栈配方五坑钉版（`scripts/remote/kernel_smoke.sh:3-8`）：`clang-18 -x ivcore`（-x cuda 不被支持）、wrapper 头在 `$C/lib64/clang/18/include`（非 lib）、kylin gcc triple 是 `aarch64-kylin-linux` 需 `--gcc-install-dir` 指认、cmath constexpr 冲突加 `-Xclang -fno-cuda-host-device-constexpr`、链接阶段也要 gcc-install-dir。产物 `/tmp/libuccl_merge.so` 以 `nm -D | grep ucclMergeLaunch` 验收（L25）。
- **间接联动**：path3_sweep/modelzoo_sweep 的 gd 臂前置 KLIB 符号检查（`nm -D $KLIB | grep -q ucclMergeLaunch`）——kernel 缺失时 gd 臂"预期失败，如实记"。
- **上游零依赖**：文件只 include stddef.h 与两家 runtime 头——不依赖仓内任何头文件，独立 .so 的自包含性是 dlopen 方案的前提。

## 4. 数据流

以"1+1 混合域 AllReduce、ibv+GD、fp32 Sum"为例：GD 前置全过 → coll_mixed 走 `mergeKernel()` 首次调用 → dlopen /tmp/libuccl_merge.so → dlsym 得 `ucclMergeLaunch` → 跨域 XIbv::writeGpu 已把本域 reduce 结果（显存直注册）交对端拉取 → 对端 `getOne` 拉回 → 双方各自在**自己 GPU** 上调 `ucclMergeLaunch(0=Sum, out, a, b, n, stream)` → `uccl_merge_f32` 以 256 线程/block 网格跑 `out[i]=a[i]+b[i]` → 域内 Broadcast 下发。RS 场景多一步：非 leader 的切片用 `ucclCopyLaunch(devPeerBuf+offset, hostChunk, bytes, stream)` 把 host 中转段搬上显存（T3d 混合序，注释 L332 附近）——这里 `bytes%4` 若非零会拿到 -3 返回值，GD 前置的 `count%world==0` 检查正是为了保证段偏移满足 4 对齐。

降级路径：UCCL_KERNEL_LIB 未设或 dlopen 失败 → `g_mergeFn=nullptr` → coll_mixed 走 `mergeElemsSerial` CPU 归并（L12 前向声明）——数据从显存 D2H 回来在 host 算，功能等价、带宽口径变差。

## 5. 设计决策

- **独立 .so 而非编进主库**：主库必须在本机（无 SDK）编译（D7），.cu 必须有 GPU 工具链；拆成运行时可选件让两条约束互不绑架。附带红利：换 kernel 不重链 libuccl——实验迭代只重编 65 行。
- **一份 .cu 四处编译 vs 四份 kernel**：防漂移。四家 CUDA 类语言的语法子集有差异（stream 类型、runtime 头），全文件把厂商差异压缩到 L6-11 两段 include + launch 处的类型转换，kernel 本体（L13-31）零分支——新增第四家时模板的改动面最小。
- **op 用 int 而非枚举**：跨 dlopen 边界的枚举是 ABI 陷阱（两边枚举定义可能漂移）；int + "对齐 ucclRedOp 数值"的注释约定是 C ABI 的常规防御。
- **错误码语义化（-1/-2/-3）**：-3 专表 4 对齐违约，调用方（coll_mixed）能区分"参数烂"与"消息超大"；比起统一 -1，排查 GD 前置为何拒绝时省一轮二分。
- **RTLD_GLOBAL 的取舍**：让 copy/merge 两个加载器共享句柄；代价是符号进全局命名空间——实践上该前缀足够独特，风险可忽略。

## 6. 新人提示

- **上手顺序**：先读头 4 行契约 → kernel 本体 20 行 → 消费方 coll_mixed.cpp L12-47 加载器 → 最后 kernel_smoke.sh 的五坑注释（那是最密集的实战经验）。
- **坑 1：fp32-only**——GD 前置 `dt == ucclFloat32` 是硬条件；bf16/fp16 梯度直接掉 host 回退，性能断崖先查 dtype。
- **坑 2：ucclProd（op=1）没实现**——AllReduce 用 Product 会静默走 CPU 路径（GD 前置 redop 检查不过）。
- **坑 3：单条上限 ~2G 元素**——`blocks > 65535*32` 报 -2，超大消息需调用方分批；MODEL 模式最大层梯度远未触及，但自定义巨 buffer 测试会撞。
- **坑 4：`/tmp/libuccl_merge.so` 是易失路径**——节点重启即消失，重跑实验前先跑 kernel_smoke.sh 或 path3_sweep 的 KLIB 检查步；.11（NV）与 .14（天数）的编译命令不同（mixed22.sh L7-8 注释钉版）。
- **勘误**：常被误记为"merge kernel 是 GD 必需依赖"——准确说法是 **GD 路径必需、混合域整体非必需**：不开 UCCL_GD 时全 host 路径，kernel 完全可以缺席；反之开了 UCCL_GD 而 KLIB 缺，GD 路径放弃转回 host（红线 8 实验路径兜底）。
- **map 文件提醒**：这 65 行是全仓唯一 GPU 源码——读图谱时 L9 层只有 1 节点属正常，别以为扫描漏了。
