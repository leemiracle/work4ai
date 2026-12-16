# 07 · device：设备抽象与拓扑——四厂商 GPU runtime 的 vtable 化与 PCIe 公共底座

> 本篇基于 commit 30cd98a 重写校准（旧版基于 2749cb7）。src/device/ 六文件在 15 层图谱中横跨两层：GPU 设备抽象（L4，4 节点）与 PCIe 拓扑探测（L5，2 节点）——前者把"一块 GPU"抽象成 14 个函数指针，后者把"机器的 PCIe 布线"变成可哈希的指纹。

## 1. 角色定位

一句话：**src/device/ 是 UCCL 对"GPU 存在性"的唯一审判层**——所有要摸 GPU 的代码（providers、core 数据面、混合域归并）都不许 include 厂商 SDK，必须经 `ucclDeviceOps` vtable 间接访问；PCIe 拓扑则是 spec §7.5"四家公共互连底座"一等探测对象（`src/device/pcie_topo.h:2`）。

在 15 层中的位置：L4/L5 位于公共类型（L2）之上、原厂提供者加载（L6）之下——provider 找到原厂通信库之前，先要回答"这台机器有没有能用的 GPU runtime"，答案就在本目录（lint 门只禁 src/api/ 与 include/ 的 dlopen，`scripts/lint-gates.sh:6-9`）。

## 2. 内部结构

**device_api.h——14 槽 vtable 契约（`src/device/device_api.h:8-23`）**。`name` 五枚：`"null"|"nv"|"mx"|"ts"|"hg"`；头注释 L4 钉死语义："probe 先行——探测不到=显式不可用，绝不半初始化"。最值得注意的槽是 `peerAccess`（L22）——返回值就是 `UCCL_CAP_PCIE_P2P` 能力位的依据：P2P 判定靠 `*DeviceCanAccessPeer` 实测不靠猜。注册表四入口（L26-29）。

**device_api.cpp——匿名命名空间单例（35 行）**。`reg()` 函数内 static（`src/device/device_api.cpp:9-12`）——magic static 免 init-order 灾难。注册幂等：同名直接 return（L18-19）；容量 16（L6），现注册 5 个余量充足。

**device_cuda_family.cpp——本篇主角（157 行承载四厂商）**，三段式：

- `Fn` 结构 12 槽函数指针（`src/device/device_cuda_family.cpp:12-25`），`streamCreateF`（带 flags）与 `streamCreateNF`（老式无参）双变体并存（L20-21）——为 MACA 这类只提供老签名的 runtime 留位，`streamcreate` 先试 F 再试 NF（L130-131）。
- `DevState` 每实例独立状态（L27-35）。L2 头注释记录血泪史："曾有一版共享 pfn 表致四栈互染，已重构"——四栈同进程（混合域真实场景）共享表会互相覆写函数指针。
- `g_states[4]` 硬编码四厂商（L37-44）：nv→cuda 前缀→libcudart.so.12/11/裸名；ts→cuda 前缀→libcudart.so.10.2（天数 CoreX 的 CUDA 10.2 面）；mx→mc 前缀→libmcruntime.so；hg→hip 前缀→libamdhip64.so 加按名回退 libgalaxyhip.so.5（L41-43：2026-11-11 逆向实证 librccl 的 DT_NEEDED 直引真身 galaxyhip——libamdhip64 只是 symlink 面，缺失环境按名回退救探测）。

**三层 dlopen 回退链**在 `loadOnce`（L49-60）：第一层厂商专属 env（L53-54）；第二层全局 `UCCL_GPU_RUNTIME_LIB`（L56-57）；第三层遍历 `libs[]` 默认表（L59）。统一 `RTLD_NOW|RTLD_LOCAL`——NOW 让漏符号当场失败，LOCAL 防符号泄漏互染。符号解析 `sym()` 按前缀拼名（L62-64）：cuda/mc/hip+MemcpyAsync——"cuda 族"抽象的实质就是**四家 runtime 符号名只差前缀**。最小可用集只验三符号 malloc/free/memcpyAsync（L77），其余槽缺失时各 ops 以 `ucclDeviceUnavailable` 显式失败。`tried` 标志保证 dlopen 只试一次（L50-51）。

**UCCL_DEVICE_INSTANCE 宏（L89-151）**是单文件生成四套 ops 的核心技法：以 devname 为参数，展开出该厂商 14 个静态函数（probe 在 L91-95：状态+loadOnce+getCount 三重门槛）+ `devname##_ops` 常量（L146-150）+ `[[maybe_unused]] static const bool devname##_reg`（L151）——后者借静态初始化副作用在 main 之前完成注册。每实例经 `S_##devname = findState(#devname)` 绑定专属状态（L90）。文件末尾四连展开 nv/ts/mx/hg（L153-156）。memcpy kind 常量 `kKindH2D=1/kKindD2H=2`（L47）注释"MACA 镜像 CUDA 枚举"——四家 cudaMemcpyKind 数值兼容是前缀拼接方案成立的隐含 ABI 约定。

**device_null.cpp——host-only CI 哨兵（24 行）**。全部操作显式失败：probe 返回 -1、count 返回 0、alloc 返回 nullptr（`src/device/device_null.cpp:4-15`），头注释 L3 强调"绝不假装成功"。本机无 GPU SDK，CI 依赖它保证注册表非空、链接期可测分发逻辑。H2D/D2H 复用同一 `null_copy`（L20）。

**pcie_topo.cpp——纯 sysfs 解析（76 行）**。`ucclPcieScan` 遍历 `/sys/bus/pci/devices/*`（L42-44），每设备读 `current_link_speed/current_link_width/numa_node`（L50-52），无链路信息的桥/虚拟设备跳过。`ucclPcieGenFromSpeedText`（L8-20）把 "8.0 GT/s" 文本映射代际 1-6，超出已知代际显式返回 0"不猜测"（L19）。`ucclPcieDigest`（L64-75）对 (bdf,gen,width) 做 FNV-1a，注释点明用途："拓扑摘要进身份帧（两机拓扑差异可被观测）"。BDF 用 `snprintf("%.15s")` 限长防截断告警（L54）。`ucclPcieLink` 四字段 bdf[16]/gen/width/numa（`src/device/pcie_topo.h:9-14`），头注释注明"GPU↔BDF 关联由 provider 层补充（SMI/env）"——本层不知道哪条链路属于哪块 GPU。

## 3. 外部连接

- **被 providers/ 消费**：provider 探测原厂库时经 `ucclDeviceFind("nv"/"mx"/"ts"/"hg")` 取 vtable 验 GPU（图谱 L4→L6 边）。
- **被 core/comm.cpp 消费**：混合域数据面取 stream/copyH2D/hostAlloc 槽做 host↔device 搬运（L4→L10/L11 边）。
- **pcie_topo 双消费者**：`src/api/uccl_api.cpp:80-82`（QueryProviders 填 pcieDigest）与 `tools/uccl_info.cpp:26-34`（打印 links 与 Gen4/Gen5 计数）——L5→L12/L13 两条边。
- **上游依赖**：仅 uccl_types.h 与 obs/uccl_log.h，零厂商头文件——本机无 SDK 即编出四栈通用产物（D7）。null 设备由 CI 消费（`scripts/ci-local.sh:7-15`）。

## 4. 数据流

以"沐曦节点 uccl_info 探测 mx 可用性"为例：main 调 `ucclQueryProviders`（`src/api/uccl_api.cpp:77`）→ provider 层 dlopen libmccl.so 成功后验 GPU → `ucclDeviceFind("mx")` 命中宏展开的 `mx_ops`（注册发生在 main 前的静态初始化）→ `mx_probe()`（`src/device/device_cuda_family.cpp:92-94`）→ `loadOnce(g_states[2])`：专属 env 未设 → 全局 env 未设 → dlopen "libmcruntime.so" 命中 → dlsym 拼 "mc"+"GetDeviceCount" 等 12 符号 → 最小可用集通过 → `mcGetDeviceCount(&n)` 得 n>0 → probe 返回 0 → 该行 available=YES。同一调用里 PCIe 线并行：`ucclPcieScan` 读 sysfs → `ucclPcieDigest` → 随 ProviderInfo 打印。失败路径同样确定：runtime 在但零卡 → count 得 0 → probe 返回 -1；dlopen 全链失败 → `tried=true` 缓存短路后续 probe——绝无半初始化 ops 被返回。

## 5. 设计决策

- **vtable 而非条件编译**：四厂商 × 14 操作若走 #ifdef 需四份构建产物，违背 D7"本机构建即四栈通用产物"；vtable 让四套实现共存一个二进制、按名取用，注册表静态数组又免动态注册的锁与顺序问题。
- **每实例独立 DevState**：L2 注释记录的"四栈互染"事故——共享 pfn 表在 nv+mx 同进程时后加载者覆写前者符号；独立状态后各家 handle/函数表互不可见。
- **三层回退链排序**：专属 env 最 specific（实验钉版本）、全局 env 次之（运维一刀切）、默认表兜底（标准安装路径）。hg 的 galaxyhip 回退是逆向驱动的补丁。
- **前缀拼接的隐含约定**："四家符号签名一致"（参数序、kind 枚举值，L46-47 钉版）；若第五家不镜像 CUDA 枚举，需加签名变体槽而非硬塞 Fn 模子。
- **PCIe digest 而非全量拓扑序列化**：身份帧要小且可比；64 位摘要足以让"两机拓扑不一致"在 bootstrap 期暴露，差异细节再看 uccl_info 输出。

## 6. 新人提示

- **上手顺序**：`device_api.h`（30 行契约）→ `device_null.cpp`（24 行失败语义）→ `device_cuda_family.cpp` 宏。pcie_topo 独立随时读。
- **坑 1：Fn 加函数要宏同步**——`UCCL_DEVICE_INSTANCE` 十四个函数体是文本展开，漏改一个槽编译期不报错，运行期该槽 null 调用即崩。
- **坑 2：libs[6] 容量**——第五家厂商默认库候选名超 5 个需扩容（6 含 nullptr 终止）。
- **坑 3：`hostAlloc` "pinned 尽力而为"**——各厂 MallocHost 是否真 pin 有差异，别默认可 DMA。
- **勘误**：null 设备不是"内存模拟器"——它什么都不模拟，只是注册表占位+显式失败面（`src/device/device_null.cpp:3`）；真 host 回退路径在 coll_mixed 的 CPU 归并，与本文件无关。
- **GPU↔BDF 关联不在本层**：想知道"GPU0 挂哪条链路"去 provider 层（SMI/env），pcie_topo 只给全设备清单——图谱 L5 仅 2 节点正是这个原因。
