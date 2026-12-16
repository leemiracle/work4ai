# 讲透 TensorRT-RTX-EP-ABI（NVIDIA）

> NVIDIA TRT-RTX-EP-ABI——**onnxruntime 的 TensorRT-RTX 执行提供方 ABI**：两符号导出边界（.def/.lds）+工厂六 ORT_API_CALL（`CompileModelWithTrtRtx` 名勘误：实为测试辅助非导出符号）+EP 心脏（execution_provider.cc 6925 行：构造函数即分区器 ep.cc:2806-3443+GetSupportedList 递归分区+DFS 环检测+“判定与编译同源”不变量 :1834）+图改写五 pass（qdq_lowering 2291 行 policy/mechanic 分层）+EPContext 序列化（embed 双模/RFT1 refit 表/路径三分类）+三层分配器+secure_load（verifyDllSignature 两级语义+delayLoad 双 hook+0x900/0x304 血泪账）。

## 全链状态表

| 阶段 | 状态 | 产出 |
|---|---|---|
| understand 图谱 | ✅ 2026-11-18 | 仓内 `.understand-anything/knowledge-graph.json`：**763n/856e/13 层/14 步 tour**，双 validate 0/0，fingerprints 205@899e55f9 |
| onboarding | ✅ 2026-11-18 | `onboarding/ONBOARDING.md`（8 节 6500 字不计空格，53 锚） |
| explain 6 篇 | ✅ 2026-11-18 | `explain/01-06` 合计 **21115 字符**，160 锚（200 锚界内感知校验 0 坏+三处源考据修正） |

## 战况（16 批 25 件）

scanner 本仓 C/C++ 质量好（236 条仅漏 3）——盲区集中在**条件编译块**（dx/vk/secure_load/dll_pin 全空）与 ORT_API_CALL 宏方法/模板函数/994 行 header-only 大文件，均源码补齐；**根 CMakeLists 节点 id 遭 languageNotes 前缀污染**（NCCL 轮同型）已修复为 config:。

## 甄别精选（源码级实证）

1. **"判定与编译同源"不变量**（ep.cc:1834）：GetSupportedList 与 CompileModel 共用一套分区逻辑
2. **GpuSyncAllocator 堵死 cudaMallocAsync 的降级链**（bug 5509073）；BFC/mempool 三层分配器
3. **secure_load 双 hook**：DllMain 自钉+delayLoad；0x900/0x304 错误码血泪账；verifyPrimarySignerIsNVIDIA 实名（security.h:167）
4. EPContext embed 双模+RFT1 refit 表+SanitizeCacheFilename+symlink 限制（路径安全三件套）
5. qdq_lowering 的 policy/mechanic 分层（2291 行 45 函数）；五 pass 编排入口真行号 ：14
6. 两符号 ABI 边界双平台导出表+CreateEpFactories 四步
7. DirectCudaStreamReader pinned 双缓冲流读

## 分层速览（13 层，205 文件节点）

门面(7) → 构建(6) → ABI 边界(12) → EP 核心(11) → 内存(7) → 五 pass(13) → EPContext(10) → kernel 剖析(7) → utils(20) → C++ 测试(34) → Python 测试+wheel(31) → 示例基准(31) → 文档 CI(18)

*2026-11-18 · cuda-stack-第七轮会话（舰队 · 双仓 VIII 配对收官）*
