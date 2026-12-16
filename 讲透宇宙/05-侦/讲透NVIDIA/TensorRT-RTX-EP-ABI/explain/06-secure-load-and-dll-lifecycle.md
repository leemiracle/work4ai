# 06 secure_load 安全装载：签名验证、delayLoadHook 与 DLL 生命周期

## 角色定位

Windows 上这个 EP 是一个会拖家带口的 DLL：它本身延迟加载（delay-load）一批 TensorRT 依赖 DLL，又活在宿主进程的 loader lock 语境里。这层代码处理两件 Windows 特有的深水问题：①**依赖 DLL 的装载安全**——TRT 依赖必须且只能从 EP 自己的目录加载，生产构建还要验证 NVIDIA 签名（防 DLL 投放/dll hijacking）；②**DLL 生命周期**——DllMain 里什么能做什么不能做（App Verifier 教训）。主角是 `src/secure_load.cc`（314 行）、`src/utils/security.h`（382 行）与 `src/dll_main.cc`。

## 内部结构（带行号）

**verifyDllSignature**（src/secure_load.cc:150，注释 :145-149 钉版两级语义）：目录强制**永远生效**，签名验证**仅生产构建**。流程：以自身函数地址为锚定位 EP 模块目录（`GetCurrentModuleDirectory(&verifyDllSignature)`，secure_load.cc:158）；目录定位失败即 `securityFailure`（:161）；DLL 不在 EP 目录 → :172；签名失败 → :181。分叉点在 `#ifdef TRT_RTX_EP_PRODUCTION_BUILD`（secure_load.cc:177）——生产路径调 `security::verifyPrimarySignerIsNVIDIA`（src/utils/security.h:167，注释 :163-166），非生产跳过签名但目录强制保留（:186 附近注释明示）。

**security.h 两大件**：①`verifyEmbeddedSignature`（src/utils/security.h:289）走 WinVerifyTrust 流程——动态拿 `WinVerifyTrust` 函数指针（security.h:81 类型定义+ :139 动态解析，不静态链接 wintrust）、组 `WINTRUST_FILE_INFO`（:295）与 `WINTRUST_SIGNATURE_SETTINGS` 强加密配置（:342）调用；②签名者主体校验：验证主签名者证书 subject 是 NVIDIA Corporation（security.h:163-171 注释），`LocalAllocDeleter`（:209）管 `CertNameToStr` 缓冲。

**delayLoadHook 双 hook**：`delayLoadNotifyHook`（secure_load.cc:203）在 `dliNotePreLoadLibrary`（:207）拦截：`isTrtRtxTarget`（secure_load.cc:61）判定是否 TRT 目标——非目标放行默认行为（:210-213）；目标是 TRT 则先 `verifyDllSignature`（:217，失败经 `securityFailure` [[noreturn]] :115 抛异常），再用 EP 目录绝对路径 `LoadLibraryExW` + `LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|LOAD_LIBRARY_SEARCH_SYSTEM32`（:241）**独占装载**。`delayLoadFailureHook`（:271）兜底 LoadLibrary/GetProcAddress 失败路径（:275/:285）。注册点：`__pfnDliNotifyHook2/__pfnDliFailureHook2`（secure_load.cc:308/311）——MSVC delay-load 机制的契约全局名。

**dll_main**（src/dll_main.cc:45 DllMain）：头注释（:16-31）自述两笔血泪账——①App Verifier `VERIFIER STOP 0x900`（APPLICATION_VERIFIER_LEAK_ALLOCATION，:22）：解法是**自钉**（self-pin），以 DllMain 自身地址做锚 `GetModuleHandleExW` 带 PIN 标记（:50-61），防止引用计数归零被动态卸载后静态对象析构线程出局；②`VERIFIER STOP 0x304`（:30）：**故意不调** `google::protobuf::ShutdownProtobufLibrary()`（:31）——protobuf 关闭路径用 absl 同步原语，在 loader lock 下等线程句柄是非法操作。

**条件编译形态**（图谱工程注记）：secure_load.cc 大部分在 `_WIN32`/生产宏块内，tree-sitter 对其 fns 提取为 0——图谱的结构关系全部来自批阶段源码重扫。生产开关是 CMake 选项 `TRT_RTX_EP_PRODUCTION_BUILD`（CMakeLists.txt:469 默认 OFF），打开后注入编译定义（CMakeLists.txt:576-577）。

## 外部连接

上游：EP DLL 被 ORT（或 Python wheel 的 `_preload` 家族，python/onnxruntime_ep_nv_tensorrt_rtx/__init__.py:326）装载即进 DllMain；首次触碰延迟导入的 TRT 符号即触发 notify hook。下游：`FileSystemUtils::GetCurrentModuleDirectory`（src/utils/filesystem_utils.h）是目录锚定的公共底座（其 const std::string& 重载一律 =delete，强制 ToPathString 边界）；签名验证消费 Windows wintrust/crypt32。同族：Linux 侧没有这层——`dladdr` 方案（factory.cc:2591 起的平台分支）承担"从 EP 自身目录定位"的等价职责，签名验证不存在。测试：`tests/test_tensorrt_rtx_dll_pin.cpp` 专测自钉行为。

## 数据流

装载期：宿主 LoadLibrary(EP) → DllMain（DLL_PROCESS_ATTACH：自钉，其余不做）→ ORT 调 CreateEpFactories → TRT builder 首次引用延迟导入符号 → linker 走 delayLoadNotifyHook → isTrtRtxTarget? → verifyDllSignature（目录+生产签名）→ EP 目录绝对路径装载 → 解析过程地址返回。卸载期：EP Release → 计数归零也不会真卸载（已 pin）——静态对象与 protobuf 状态活到进程退出，绕开 0x304。

## 设计决策

①**两级安全语义显式分离**（目录强制恒开、签名仅生产）：开发期不被签名挡路，发布期不欠安全债——代价是"非生产构建安全性弱"必须被发布管线理解（CMake 选项默认 OFF 的语义要读 CMakeLists.txt:469 注释）。②**hook 只拦 TRT 目标**：非目标 DLL 走默认路径，避免越权干预宿主的其它延迟加载。③`securityFailure` 用 [[noreturn]] 抛异常而非返回错误码：装载路径无处可回退，fail-fast 是唯一正确语义。④自钉是"引用计数补丁"而非重构：承认 Windows DLL 卸载语义与全局静态的现实冲突，选最小干预。⑤wintrust 动态解析（security.h:139）而非静态链接——减少导入表面积本身也是安全姿态。

## 新人提示

读这层先读三段注释再读代码：secure_load.cc:145-149（两级语义）、dll_main.cc:16-31（两条 Verifier 教训）、gpu_sync_allocator.h:42-46（同款"Windows 坑"文档化风格）。调试装载问题区分三态：目录错（:161/:172 报文直说）、签名错（:181）、LoadLibraryEx 失败（failureHook :275）；发布管线务必显式开 TRT_RTX_EP_PRODUCTION_BUILD 并在 CI 验证签名路径。Linux 开发者可整层跳过，但要保留"从 EP 目录定位依赖"的心智（factory.cc 的 dladdr 分支）。
