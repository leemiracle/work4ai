# Vela 新人入门指南（ONBOARDING）

> 基于仓库知识图谱（3041 节点/6507 边/15 层/15 步导览）与源码逐行核实撰写。
> 锚定 commit `8d89901c`，行号格式 `文件:行`，均从当前源码验证。

## ① 这个仓库是什么

Vela 是 NVIDIA 的 **C++17 实验性科学可视化场景运行时**，核心是 **VSR（Vela Scene Runtime）** 场景图库族：一份活的、可编辑的场景描述，可同时配对一个或多个 ANARI 渲染设备（README.md:4-9）——既是场景创作层，也是并排比较 ANARI 设备行为的试验台。实验项目，无 API/ABI 稳定性承诺（README.md:30-31）。

三条主线：

- **vsr 库族**（`src/vsr/`）：core→scene→io→rendering→app 分层依赖，可选 ui/mpi/network/lua（AGENTS.md:50-54）。`vsr_scene` 与 ANARI 1.1 规范对象层级 **1:1 对应**（README.md:23-25）——Geometry/Material/Camera/Volume 等对象族直接镜像 ANARI 概念，理解全仓建模的第一把钥匙。
- **anari_vsr**（`src/anari_vsr/`）：视角反转——把 VSR 实现成标准 ANARI device，任意 ANARI 宿主可动态加载，把宿主提交的状态镜像进 VSR 场景并落盘 `live_capture.vsr`，用于捕获检视其他应用真正提交了什么。
- **应用群**（`src/apps/`）：vsrViewer 通用查看器、SciVis Studio 科学可视化工作站（含 Remote 客户端-服务器版）、七个 CLI 工具、五个单文件教程、demos 实验场。

数据流单向漏斗：DataTree 词汇→场景对象→IO 进出→RenderIndex 翻译成 ANARI→ImagePipeline 出像素。

生态位：Vela 在 NVIDIA 生态中承担 Physical AI / GR00T 数据侧的可视化基座——仿真与传感器数据（体数据/点云/网格）的查看、审查与出图在仓内闭环（此为生态定位说明；仓内代码与文档不出现 GR00T 字样）。

## ② 仓库布局（五域）

按图谱 15 层归并为五大域，建立目录直觉：

1. **core/scene/animation 域**：DataTree 层级数据核心（1510 行单头）、Forest/FlatMap/ObjectPool 容器、Any/AnyArray 类型擦除；Scene/Layer/Object 对象模型与四类动画绑定。纯"词汇层"，无渲染概念。
2. **io 域**（`src/vsr/io/`，156 文件全仓最大子库）：importers/ 33 个 `import_XXX.cpp` 格式入口（OBJ/PLY/GLTF/USD/VTU/EnSight/NanoVDB…）、archives 归档与 ArchivePlan、exporters（SceneToUSD/NanoVDB sidecar）、procedural 生成器、ImageCache 解码。
3. **rendering/app/ui/算法 域**：RenderIndex 三实现把场景树翻译成 ANARI 对象集；ImagePipeline 串 pass 族；`algorithms/` 九族像素算法 cpu/cuda 逐对镜像；`app/Context.h` 聚合全局状态；`ui/imgui/` 窗口/模态组件库。
4. **anari_vsr + apps 域**：device 后端 20 文件；viewer/SciVis Studio（68 文件）/scivisStudioRemote（148 文件）/demos/教程/工具。
5. **external + 构建/测试 域**：20 个 `vela_*` vendored 组件+4 个 CMake fetch 件；superbuild 宏；74 个 Catch2 用例；CI。

`src/vsr/README.md:11-23` 官方库索引表、`CONTEXT-MAP.md` 六域关系图，迷路时的回锚点。

## ③ 怎么构建运行

CMake 3.21+，硬依赖 ANARI-SDK ≥0.15.0（CMakeLists.txt:104），out-of-source：

```bash
cd /path/to/vela && mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
cmake --build . --parallel
ctest -C Release --output-on-failure
```

**开关体系**（CMakeLists.txt:39-83）：`VSR_BUILD_APPS/INTERACTIVE_APPS/UI_LIBRARY` 控应用；`VSR_USE_LUA`/`VSR_USE_CUDA`（非 Apple）/`VSR_USE_TBB` 常开；**大量格式导入器默认关**——ASSIMP/HDF5/OIIO/SILO/TORCH/USD/VTK/MINISCENE 各自独立开关，MPI/NETWORKING 默认 OFF，TURBOJPEG 依赖 NETWORKING。运行时"格式不支持"九成是构建开关没开（README.md:59-63）。

**superbuild 与 vendor**：`cmake/build_deps/superbuild_macros.cmake` 基于 ExternalProject 先建 ANARI-SDK 等外部依赖；vendored 库经 `Findvela_glm.cmake` 类模块以 `vela::` 前缀隔离，优先复用系统包。小件直接进仓（FLIP=单头 `external/vela_flip/FLIP.h`、stb、fmt、catch2）；大件不进仓——miniScene/lua/sol2/zlib 只有 CMakeLists.txt，`anari_sdk_fetch_project` 按 commit 拉取，miniScene 只编上游两个 .cpp（external/vela_miniscene/CMakeLists.txt:9-16，ADR 0042）。

**跑起来**：`vsrViewer` 主入口，设备列表来自 `VSR_ANARI_LIBRARIES` 环境变量（`[subtype@]library` 逗号分隔，ANARIDeviceManager.cpp:93）；anari_vsr 后端转发由 `ANARI_VSR_LIBRARY` 控制（默认 helide）。看库怎么组合先读 `src/apps/tutorial/` 五教程。

**CI 与 CUDA 版本管理**：.github/workflows/build-vela.yml 跑 linux×windows × Release×Debug 矩阵；build-cuda 作业再叠 CUDA 12.4.1/13.0.2 双版本（:67），复用 .github/actions/setup-cuda（`cuda-version` 输入，action.yml:4）与 build-anari-sdk 两个自定义 action。

**.studio 场景 DSL 测试体系**：scivisStudioRemote/test_client 的 `scenarios/*.studio`（20 个）是自含脚本——connect 开头、disconnect/shutdown 收尾，以 OK/EVT/FAIL 断言逐行驱动无头客户端，对 `scivisStudioServer --library helide` 的全新未存项目做协议级回归（src/apps/interactive/scivisStudioRemote/test_client/README.md:437 起）；覆盖会话、帧流（raw/turbojpeg）、数据集、rig、回放、拾取、直方图、断线恢复。改 Studio 协议必配一个 .studio 场景。

## ④ 核心概念地图（按 15 层）

| 层 | 名称 | 一句话本质 |
|---|---|---|
| L01 | core 基础 | DataTree+文本编码、容器族、Any/AnyArray、vort 涡度双实现——全仓词汇源头 |
| L02 | 场景与动画 | ANARI 1:1 对象层级；ObjectDatabase 十个 ObjectPool（Scene.hpp:44-56）；四类动画绑定按时间插值写回 |
| L03 | IO | 33 格式入口+归档（ArchivePlan 规划依赖）+procedural+exporters+ImageCache |
| L04 | 渲染 | RenderIndex 三策略同步场景到 ANARI；ImagePipeline=Source→有序 Pass→Sink（ImagePipeline.h:30-45 注释即权威定义） |
| L05 | 算法双后端 | 九族像素算法 cpu/cuda 同名镜像，`VSR_USE_CUDA` 切换；CUDA 降采样走 SPD |
| L06 | 应用骨架与 UI | Context 聚合启动状态（Context.h:35）；imgui 窗口/模态组件库 |
| L07 | 网络与脚本 | NetworkChannel 异步 TCP+分帧+七种 typed 消息（Message.hpp:42/65）；ReplicatedObject MPI 镜像；sol2 暴露 Lua |
| L08 | ANARI 设备后端 | Device 继承 helium::BaseDevice，16 个 new* 工厂（Device.cpp:16-152）+C 入口（:282） |
| L09 | SciVis Studio | Project/Dataset/Shot/Rig 资产模型；ModalAction 虚基类=单机/远程双宿主接缝 |
| L10 | Studio Remote | protocol 28 文件+StudioCodec；server 端 ProjectOpDispatcher/ServerTaskRunner；client 镜像水合（ADR 0028-0036） |
| L11 | 应用生态 | viewer、七 CLI 工具、五教程、demos（CUDA Jacobi 体渲染/viskores 执行图） |
| L12-13 | vendored | GLM 432 头 3D 数学底座；NanoVDB/fmt/stb/catch2 等 |
| L14 | 构建与治理 | superbuild、Find 模块、CODING_STANDARDS/AGENTS、43+ 条 ADR |
| L15 | 测试与 CI | 74 个 Catch2 用例分层设防；CI linux×windows × Release×Debug，CUDA 叠 12.4/13.0 |

三条贯穿线：**更新流**（场景变更→BaseUpdateDelegate→MultiUpdateDelegate 扇出给 RenderIndex/网络/UI）；**翻译流**（VSR↔ANARI 双向）；**序列化流**（DataTree 二进制/文本双编码 ADR 0039→.vsr→Application Dump）。

两把藏在表格里的钥匙：**pass 族双继承**——具体 stage 恰继承三角色之一，主渲染 pass 是 `AnariSceneRenderPass : ImageSource, PickableSource` 双协议（AnariSceneRenderPass.h:29），典型链=场景渲染→自动曝光→描边→色调映射→输出变换→SDL 拷贝（Viewport.h:15-22 的 include 即此链）。**协议消息族 12 个**——StudioProtocol.h:70 的 STUDIO_MESSAGE_TYPES X 宏总表是全协议单一事实源（枚举/toString/方向判定全由它派生，加消息=加一行），wire 值显式分段（会话 1..8/项目操作 20..64/回复 100..106/场景推送 120..123/乐观编辑 140..147/帧 160..165），DEFAULT_PORT=12345（:17）、PROTOCOL_VERSION=12（:48，12 个版本逐条注释在上方）；消息按 12 个族头组织（Session/ProjectRequests/ShotRigRequests/ProjectOpReply/ProjectSnapshot/Scene/SceneEdit/Viewport/Frame/Browse/Playback/Task Messages），payload 走 PayloadCommon.h 的 Writer/Reader+fields() 声明式编解码，对不可信输入不抛异常。

## ⑤ 关键文件 TOP10

| # | 文件 | 行数 | 为什么关键 |
|---|---|---|---|
| 1 | `src/vsr/core/DataTree.hpp` | 1510 | 数据词汇核心：DataNode（:61）命名节点持 Any 值，归档/网络消息/Studio 序列化的共同载体 |
| 2 | `src/vsr/scene/Scene.hpp` | 458 | 场景中枢：ObjectDatabase 十池（:44-56）规范存储全部对象；Layer=Forest 实例化 |
| 3 | `src/vsr/io/importers.hpp` | 228 | IO 总入口：全部导入器前置声明+ImporterType（:141）+import_file 分发签名 |
| 4 | `src/vsr/rendering/index/RenderIndex.hpp` | 139 | VSR→ANARI 同步心脏：BaseUpdateDelegate 子类（:32），增量维护 world 句柄缓存 |
| 5 | `src/vsr/rendering/pipeline/ImagePipeline.h` | 134 | 管线骨架 Source→Pass→Sink（:30-45），调 pass 必读 |
| 6 | `src/anari_vsr/Device.cpp` | 286 | 反向桥：16 个 new* 工厂+anariNewVsrDevice（:282） |
| 7 | `src/vsr/app/Context.h` | 217 | 应用胶水：CommandLineOptions（:35）；CLI 权威在 Context.cpp 的 parseCommandLine() |
| 8 | `src/vsr/network/NetworkChannel.hpp` | 301 | 异步 TCP+分帧+处理器注册表；Message 是 Studio 远程协议地基 |
| 9 | `src/apps/interactive/viewer/vsrViewer.cpp` | 384 | "库族组装成应用"的活样本 |
| 10 | `CMakeLists.txt`（根） | 129 | 全部 VSR_USE_*/VSR_BUILD_* 开关唯一权威（:39-83） |

配套：`AGENTS.md`（架构+设计模式）、`CONTEXT-MAP.md`（六域关系）、`docs/adr/`（43+ 条决策记录，0028 重号两篇）。

## ⑥ 新人最易踩的坑

**坑 1：NanoVDB 双布局，改错副本白改。** `external/vela_nanovdb/nanovdb/` 下并存两套完整头：平铺布局（NanoVDB.h 等 176 文件）与嵌套 `include/nanovdb/`（88 文件）。**编译消费平铺布局**——external/vela_nanovdb/CMakeLists.txt:6 把 INTERFACE include 根设为组件目录本身，`#include <nanovdb/NanoVDB.h>` 命中平铺副本；`include/nanovdb/` 是逐字节相同（diff 验证）的上游遗留副本，改它零效果。定修改点前确认路径不含 `include/`。

**坑 2：同名双条目与前置声明。** 三处高危：① `importers.hpp` 里 `import_ENSIGHT` 五条同名前置声明（:38-64），`import_VTU`/`import_SILO` 各两条同名条目——void 场景导入版（:92/:85）与 SpatialFieldRef 空间场版（:110/:111），签名只差一个 `AnimationManager&`，参数对不齐会编译错甚至静默选错重载；新增导入器务必在此声明并与实现签名对齐。② SciVis Studio 数据集 extraction：遗留项目源文件清单存两份（数据集节点持久清单+旧运行时绑定副本），ADR 0006 钉版**只有持久清单权威**，读取侧只标 `pendingExtraction`（ProjectSerialization.cpp:208-209），下次显式保存才抽出成独立资产。③ DataTree 的 `operator[]` 取**第一个**同名子节点（DataTree.hpp:828-832），`append()` 才新建——写出同名双条目后 `n["x"]` 未必读到刚 append 的那条。

**坑 3：条件编译的 import_XXX 入口族。** 导入器函数**永远在 importers.hpp 声明**，条件编译在实现与 CMake 源列表两层：`import_MINI` 注释"Needs VSR_USE_MINISCENE; logs an error otherwise"（:77）——开关没开时桩只打 logError，**不是编译错误**；VSR_USE_VTK 在 importer_common.hpp:14 整段包裹。排查格式加载失败要同时看运行日志与构建开关。

**坑 4：CMake include 根解析，尖括号跨目录。** vsr 各库 PUBLIC include 根统一是 `src/`（src/vsr/core/CMakeLists.txt:24），跨库引用一律 `#include "vsr/scene/Scene.hpp"`；vendored 库根是 `external/vela_X/`，`<nanovdb/...>` 经 INTERFACE 路径跨目录解析——源文件旁边找不到头文件是正常的，别按同目录直觉找。

**坑 5：vendored 克制口径。** external/ 只收小而稳的件；miniScene/lua/sol2/zlib 一律 fetch 按 commit 拉取（ADR 0042）。**不要塞新的大第三方件，也不要深改 vendored 源**——上游更新时手工改动全丢；定制优先在 vsr 侧包一层。

**坑 6：FMT_HEADER_ONLY 条件尾 include。** `external/vela_fmtlib/include/fmt/base.h:3074` 尾部 `#ifdef FMT_HEADER_ONLY → #include "format.h"` 是条件回环包含——静态分析的 include 图在这里出现条件环；本仓消费的是静态库形态（vela_fmtlib/CMakeLists.txt 编 `src/format.cc` 聚合 TU，非 header-only），别按 header-only 假设推展开序。

**坑 7：.cppm 模块文件不被常规索引解析。** `external/vela_glm/include/glm/glm.cppm` 是 2678 行 C++20 命名模块（:10 `export module glm`），tree-sitter/常规代码索引工具不解析；它是 include/glm 头体系的包装而非独立实现——改 GLM 行为改 `include/glm/` 头，模块层零需碰。

## ⑦ 常见任务切入点

**加一个 ANARI 对象类型**：① `src/vsr/scene/objects/` 新建头/源（对齐 ANARI 1.1 命名，参照 Volume/SpatialField 族）；② Scene.hpp:44-56 ObjectDatabase 加 `ObjectPool<T>`；③ `RenderToAnariObjectsVisitor` 补翻译；④ 需被 anari_vsr 捕获则在 Device.cpp 工厂加入口；⑤ 归档侧补 ObjectArchive/SceneArchive 分支与 test_ObjectArchive 用例。

**加一个 IO 格式**：① `importers/import_XXX.cpp` 实现（签名对齐家族约定 Scene&+AnimationManager&+filename+location）；② importers.hpp 加前置声明（小心坑 2 同名重载）；③ ImporterType（:141）加项；④ import_file.cpp 分发链（:91 起 else-if 链）挂接；⑤ src/vsr/io/CMakeLists.txt 挂源文件；带外部依赖加 `VSR_USE_XXX` 开关+桩 logError。

**加一个渲染 pass**：① `pipeline/passes/` 新建 Pass 继承 `ImagePass`（ImagePass.h:150；Source :118/Sink :173 是另两种角色；参照 AnariSceneRenderPass.h:29 的双协议写法可同时实现 PickableSource）；② ImagePipeline.h 头部 include；③ 用法照抄 :37-44 注释示例 `addPass<ToneMapPass>()`；④ 需要的像素算法下沉 algorithms/（见下条）；⑤ 补 test_ImagePipeline 断言。

**加一个 CUDA 算法（双后端镜像）**：① `algorithms/cpu/` 与 `algorithms/cuda/` 各放同名 .hpp+.cpp/.cu，**签名完全同构**（对齐九族现役模式，如 toneMap.hpp 两侧对照）；② 两边 CMakeLists 挂源（CUDA 侧由 VSR_USE_CUDA 门控）；③ CPU 用 `cpu/detail/parallel_for.h` 的 parallel_for/parallel_reduce，CUDA 侧给默认流+显式流重载、跨帧 scratch 参考 cuda/downsample.hpp 的 MeanLogLuminanceScratch（grow-only 免逐帧分配）；④ 公共数学进 `algorithms/math/`；⑤ test_Algorithms 模式加断言。

**加一个协议消息**：① StudioProtocol.h:70 X 宏表加一行（显式 wire 值+方向，别复用 107 这类已弃值）；② 对应 12 个族头之一里以 fields() 声明字段（PayloadCommon.h 积木）；③ server 侧 ProjectOpDispatcher/ServerPushDelegate 或 client 侧 EditorContext/MirrorUpdateDelegate 接收处理；④ test_client 加 .studio 场景脚本锁回归；⑤ StudioProtocol.h:48 上方追加版本注释，不兼容变更才 bump PROTOCOL_VERSION。

## ⑧ 进一步阅读

- **CONTEXT-MAP.md**：六域上下文索引（core/io/app/rendering/scivisStudio/scivisStudioRemote），每域独立 `CONTEXT.md` 术语表——写代码/docs 用词必须对齐术语表（AGENTS.md:15-21 硬约定）。
- **docs/adr/**：43+ 条决策记录，改项目布局/归档 schema/图像朝向/USD 导入前必读相关篇（AGENTS.md:23-25）。重点：0014 图像朝向、0015/0018 USD、0028 ImagePipeline 单源、0028-0036 Studio 远程拆分线、0039 文本编码。
- **src/tests/（74 用例）**：core 单测、归档兼容（test_ArchiveCompatibility）、USD 往返（test_UsdImport 系列+test_UsdExport）、Studio 全链（test_StudioProtocol 分篇、test_StudioRemoteE2E）；11 个 fake server/helper 头撑起无 GUI 测试。跑法 `ctest -C Release -R test_Forest`。
- **教程与脚本**：`src/apps/tutorial/` 五例是库组合官方教材；`scripts/examples/` Lua 实例配 `src/vsr/scripting/README.md`。
- **external/vela_agx（AGX 动画几何交换格式）**：`include/agx/agx_read.h`/`agx_write.h` 是 import_AGX（importers.hpp:33）的底层——时间步化的 ANARI 对象参数+端序标记的紧凑二进制；`python/merge_agx_timeseries.py` 是配套数据侧脚本。
- **docs/scivis-studio-architecture.md**（附可交互 HTML atlas）与 **docs/scivis-studio-client-server.md**：Studio 单机与远程版的两份设计长文。

> 入门路线：tutorial 五例跑一遍（动手）→ vsrViewer 打开 OBJ/NanoVDB（体感）→ 顺 ⑦ 五条任务线读调用链（源码）→ 术语卡住回 CONTEXT.md。
