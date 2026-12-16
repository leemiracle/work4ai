# nvlog：aerial 全栈日志与事件框架

## 一、角色定位

nvlog 住在 `cuPHY/nvlog/`（include+src+test+config 共约 3700 行），但它服务的是整个 aerial 全家——事件枚举里有 cuMAC-CP、L2 adapter、RU emulator、pyaerial 的专属码。RAN 软件对日志的要求与普通应用截然不同：微秒级时延敏感（不能每条日志一次 syscall）、多线程高并发、故障现场要能触发受控退出而非 core dump。nvlog 的答案是三层结构：C 兼容层（nvlog.h/nvlog.c）、C++ fmtlog 高速层（nvlog_fmt.hpp/nvlog.cpp）、以及两个横切设施——事件码体系（aerial_event_code.h）与内存追踪互锁（memtrace.h）。上一篇（01）里 examples 的异常边界每层 catch 都调 NVLOGE_FMT，本篇拆开这个宏的全链路。

## 二、内部结构

**事件码层**最简单也最基础：`aerial_event_code_t` 枚举 32 个值（cuPHY/nvlog/include/aerial_event_code.h:25-59），按故障域分类——API 类（CUDA/DPDK/NVIPC/DOCA）、协议类（FAPI/ORAN_FH）、组件类（CUPHY/CUMAC/PYAERIAL）、以及 PTP 时钟错误收尾（AERIAL_PTP_ERROR_EVENT=31）。`nvlog_strerror` 把码翻回字符串，switch 每 5 个一组手工排列（cuPHY/nvlog/src/aerial_event_code.c:25 起，default 返回 "AERIAL_UNKNOWN"）。**C 层**（nvlog.h）提供七级日志（NONE..VERBOSE，nvlog.h:61-68）与 NVLOGV/D/I/W/C/E/F 宏族（:79-92），`NVLOGF` 是「致命三拍」：记日志→usleep 100ms（给日志落盘时间）→exit(1)（nvlog.h:85-90）。模块标签用「基号+偏移」制：19 个 NVLOG_TAG_BASE 常量（nvlog.h:39-58）从 nvlog 自留 10 到 cuMAC 的 1200，编号空间即组件地图。**fmt 层**（nvlog_fmt.hpp，612 行）才是主战场：`NVLOG_PRINTF` 宏五连防护——static_assert 校验 TAG 存在（nvlog_fmt.hpp:104）、按组件级数组 `g_nvlog_component_levels` 过滤（:105）、MemtraceDisableScope 包裹防递归（:107）、FMTLOG_ONCE 落队、catch(...)+EXIT_APP 兜底（:110-113）。组件表 `g_nvlog_component_ids` 是 inline constexpr 数组（nvlog_fmt.hpp:236 起），NVLOG.FMTLOG_NUM_TAGS 由 sizeof 推出（:513），查找函数 nvlog_component_is_valid/get_component_id 全部 constexpr 循环（nvlog_fmt.hpp:516、565）。还有一个巧思：泛型 enum formatter（:44-81）用 SFINAE 让任意枚举直接进 `{}` 格式化，注释明言「为 NVCC 兼容不用 C++20 concepts」。

## 三、外部连接

向上，消费面覆盖全仓：cuPHY 内部如 cuphy_common.cpp:316 的 `NVLOGE_FMT(NVLOG_TAG_BASE_CUPHY, AERIAL_CUPHY_EVENT, ...)` 双参形式（TAG+事件码）；examples/common/cuphy.hpp:171 的异常边界八连 NVLOGE_FMT。向下依赖 fmtlog（第三方 header-only 异步日志库，nvlog_fmt.hpp:23 include "fmtlog.h"，受 NVIPC_FMTLOG_ENABLE 门控）与 yaml-cpp（nvlog.cpp:270 `YAML::LoadFile` 解析配置）。横向有三个卫星件：**memtrace.h** 用 weak symbol 探测 mimalloc 追踪钩子（`mi_memtrace_get_config` 声明带 `__attribute__((weak))`，cuPHY/nvlog/include/memtrace.h:32-33），`MemtraceDisableScope` RAII 暂停追踪（:56-72）——日志分配本身不能被追踪，否则无限递归；且 set 路径检查 `AERIAL_MEMTRACE` 环境变量为开关（:48）。**exit_handler.hpp** 是单例退出口（getInstance，:34-40），管理 L1 三态机 RUNNING/RECOVERY/EXIT（:28-33 注释写明转换条件：cuPHY 对象连续不可用超阈值进 RECOVERY，RECOVERY 超 160ms 强制 EXIT），带看门狗线程做备份 exit（:52-53）。**stat_log.h** 是独立统计通道：counter/timer 双模式（stat_log.h:32-35），纯函数指针 vtable 接口（:40-60）。另有一个**分叉副本**：cuPHY-CP/e3agent-standalone/include/nvlog.hpp（70 行）是极简版，直接 `fmt::print` 到 stderr 与可选文件（:52-53）——e3agent 独立运行时不想拖整车轮子。

## 四、数据流

初始化流：`nvlog_fmtlog_init(yaml, name, exit_cb)`（cuPHY/nvlog/src/nvlog.cpp:220）先 atomic fetch_add 防重入（:222-226），随后三件事——起 exit watchdog 线程绑当前 CPU（:229-238）、注册致命退出回调（:241-244）、初始化组件级数组为 WRN（:247-249）；yaml 缺失时走默认并给 FHGEN 开 INFO 的小灶（FIXME 注释坦白是临时的，:251-263），yaml 存在则 LoadFile+版本检查（aerial::check_yaml_version，nvlog.cpp:270-271），五层 catch 分别处理 badFile/Parser/Exception/未知（:338-358）——日志系统自己出错时降级为 NVLOGE_FMT 而非抛出。运行时一条 NVLOGE_FMT 的路径：宏展开→static_assert（编译期）→level 数组比对（一次内存读）→MemtraceDisableScope 构造（关追踪）→FMTLOG_ONCE 把格式化结果压入无锁队列→后台线程批量写文件（压缩/轮转由 close 时统一处理，cuPHY/nvlog/include/nvlog.hpp:52-55 注释）；若格式化抛异常→catch→EXIT_APP→pExitHandler.test_trigger_exit（nvlog_fmt.hpp:90-100）→按 L1 状态机决定清理路径。C 层 nvlog_c_print 是另一条并存的路径（nvlog.c:108 起），级数字母表 `{"N","F","E","C","W","I","D","V"}`（nvlog.c:42）。

## 五、设计决策

其一，**编译期 TAG 校验**：static_assert(nvlog_component_is_valid)（nvlog_fmt.hpp:104）把「写错标签名」从运行期静默错误变成编译失败——constexpr 数组循环查找在编译期零成本。其二，**per-component 级别数组**而非全局级别：不同组件可独立调级（g_nvlog_component_levels[512+ 项]，nvlog.cpp:248 初始化），生产环境只放关注模块的 VERBOSE。其三，**weak symbol 探测内存追踪**：mimalloc 钩子在则用、不在则静默降级（memtrace.h:37-42 的 if 判空），部署面广（有无 mimalloc 都能跑）且 AERIAL_MEMTRACE 环境变量再锁一道，避免生产环境误开追踪的内存税。其四，**退出走状态机而非裸 exit**：exit_handler 的 L1_RECOVERY 态给了系统自愈窗口（cuPHY 对象短暂不可用不致死），看门狗线程保证回调卡死时仍有兜底 exit。其五，**日志库自身异常要兜住**：NVLOG_PRINTF 内层 try-catch（nvlog_fmt.hpp:106-113）——日志挂了不能带崩业务，最坏 EXIT_APP 受控死。

## 六、新人提示

第一，加日志先查组件表（nvlog_fmt.hpp:235 起的 g_nvlog_component_ids），没有你的 TAG 就 static_assert 报错；加新 TAG 同时要定基号（nvlog.h:39-58 的 NVLOG_TAG_BASE 族）。第二，事件码选型看 aerial_event_code.h:25-59 的分类，别自造字符串——FAPI/CONFIG/CUDA_API 都是现成的。第三，**别在热路径用 C 层 NVLOG 宏**：nvlog_c_print 走 printf 系；fmt 层的 FMTLOG_ONCE 队列才是为微秒级设计的。第四，调日志级别两条路：改 yaml（config/nvlog_config.yaml，路径常量在 nvlog.h:36）或代码里 nvlog_set_log_level；后者覆盖全部组件。第五，看到日志缺失先查两道闸：组件级数组（默认 WRN，INFO 以下全吞）与 NVIPC_FMTLOG_ENABLE 编译开关（没开则 fmt 层整体不存在，nvlog_fmt.hpp:22-24）。第六，exit_handler 是 new 出来永不析构的单例（exit_handler.hpp:36-39 注释言明「避免应用退出时自动析构」），别在 atexit 里依赖它的状态。第七，tree-sitter 对这套头文件提取良好，但两个 nvlog.hpp 同名异构（cuPHY/nvlog vs e3agent-standalone），符号索引里要靠路径区分。

