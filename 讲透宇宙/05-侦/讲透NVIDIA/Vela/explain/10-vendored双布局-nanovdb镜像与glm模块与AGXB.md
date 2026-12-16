# 10 vendored 双布局——nanovdb 两份 88 文件树、glm.cppm C++20 模块与 AGXB 动画格式

## 角色定位

external/ 的 20 个 `vela_*` 目录里，vela_nanovdb、vela_glm、vela_agx 三个各有一段值得单独讲的"布局/格式故事"：nanovdb 仓里同时躺着两份结构相同的 88 文件头树，一份是编译消费的平铺布局、一份是外部遗留副本；vela_glm 是带 CMake CONFIG 包与 C++20 模块接口（glm.cppm）的完整 glm 1.0.3 发行版镜像；vela_agx 则是 Vela 自有的两文件动画几何二进制格式 AGXB 的读写器。三者共同点：都以薄 INTERFACE 库挂进主构建（09 篇的 vendored 轨），对消费者隐藏内部布局细节。

## 内部结构

**nanovdb 双布局**：`external/vela_nanovdb/nanovdb/` 下有两棵树——①平铺树：`nanovdb/NanoVDB.h` 等核心头直接放在 `nanovdb/` 命名目录下，配 cuda/ io/ math/ tools/ util/ 子目录（共 88 个文件）；②`nanovdb/include/nanovdb/` 整树（也是 88 个文件）。逐一比对：两树相对路径 1:1 全对齐，87 个字节级相同，唯一差异是 PNanoVDB.h:1083 一行注释（平铺版 "Context Structures" vs include 版 "Core Structures"）。CMake 只把 `${CMAKE_CURRENT_LIST_DIR}`（= vela_nanovdb/）挂上 include 路径（vela_nanovdb/CMakeLists.txt:4,6），所以消费者 `#include <nanovdb/NanoVDB.h>` 解析到的永远是平铺树；include/ 子树不在任何 include 路径上，全仓构建文件零引用——它就是上游发行版自带的安装布局残留，纯死重（weight），升级时随包带来的。

**30 个弃用转发头**：平铺树的 util/ 子目录有 43 个文件，其中 30 个是转发头（include 副本同样 30 个）。形状固定三行：引老路径 Util.h、引新真身、打弃用标记，例如 util/IO.h 即 `#include <nanovdb/io/IO.h>` + `NANOVDB_DEPRECATED_HEADER("Include nanovdb/io/IO.h instead.")`（util/IO.h:3-7）；宏本体在 util/Util.h:114/118 按 GCC warning 与 MSVC 双分支定义。仍然"现役"住在 util/ 的只有 ForEach.h、Invoke.h、MorphologyHelpers.h、PrefixSum.h、Range.h、Reduce.h、Timer.h 等 7 个——util/ 不是弃用区，是"新旧混居、逐个迁移中"的上游现状快照。

**glm.cppm**：vela_glm 是完整 glm 发行版（include/ + lib/cmake/glm/ + LICENSE），版本 1.0.3（lib/cmake/glm/glmConfigVersion.cmake:10）。`include/glm/glm.cppm` 是 C++20 具名模块接口：全局模块片段引 glm.hpp/ext.hpp 后 `export module glm;`，再把 vec/mat/qua 等类型逐一 `using` 进导出命名空间（glm.cppm:1-10）。注意 Vela 全局 C++17（根 CMakeLists.txt:19），构建里没有 C++20 模块编译设置——cppm 是随 glm 1.0.3 附带的模块接口文件，当前仓内实际消费走的是经典头包含路径：animatedParticles demo 经 `#include <anari/anari_cpp/ext/glm.h>`（ANARI 的 glm 桥接头）用 `glm::vec3`（src/apps/interactive/demos/animatedParticles/particle_system.cu:13-30），链接经 09 篇的 vela::glm 包装。

**AGXB 动画格式**：vela_agx 只有一对 C 风格 API 头——agx_write.h（425 行）+ agx_read.h（563 行），定位 "animated geometry export, ANARI-style"（agx_write.h:5）。格式 v1、主机字节序：文件头 magic "AGXB" + version=1 + endianMarker=0x01020304（读侧 agx_read.h:346 用 memcmp 验 magic，端序靠标记自检）+ objectType/timeSteps/constantParamCount，可选 subtype 字符串，常量参数记录若干，随后每时间步一组参数记录（agx_write.h:7-43 注释即规范全文）。参数记录的值/数组二态与 ANARIDataType 枚举直接复用（:55 引 anari_enums.h）。消费者是 `src/vsr/io/importers/import_AGX.cpp`（04 篇 IO 导入线的成员）。

## 外部连接

vela_nanovdb 的 INTERFACE 库按需附加两件事：`VSR_USE_TBB` 时链 TBB::tbb 并定义 NANOVDB_USE_TBB；`VSR_NANOVDB_USE_ZIP`（默认 ON）时链 vela_ext_zlib 并定义 NANOVDB_USE_ZIP——注释说清了语义边界："zlib decompresses ZIP-encoded .nvdb files at read time. ANARI always receives the decompressed in-memory grid buffer — the codec only affects on-disk storage"（vela_nanovdb/CMakeLists.txt:9-19）。消费方是 vsr_io：`project_include_directories(... vela_ext_nanovdb)` 且 "Always use nanovdb" PRIVATE 链接（src/vsr/io/CMakeLists.txt:106,115-116），实文件如 importers/import_NVDB.cpp、import_volume.cpp、procedural/computeVorticity.cpp。vela_agx 头经 `${CMAKE_CURRENT_LIST_DIR}/include` 暴露（vela_agx/CMakeLists.txt:4-5）。vela_glm 的对外面是 Findvela_glm 的 vela::glm（09 篇），仓内唯一直接消费者即 animatedParticles demo。

## 数据流

以 .nvdb 体数据导入为例：import_NVDB.cpp 从平铺树引 `nanovdb/io/IO.h` 等头 → 读网格（ZIP 压缩文件经 NANOVDB_USE_ZIP 路径用 vela_ext_zlib 解压）→ 未压缩的内存网格缓冲交给 ANARI→ 体数据进 Scene。AGXB 线：导出侧 agx_write.h 把几何逐时间步序列化（常量参数一次、每步参数重复记录），导入侧 import_AGX.cpp 读回并重放为动画几何；字节序异常时读侧靠 endianMarker 检测拒绝。glm 线：demo 的 CUDA 模拟内核以 glm::vec3 布局粒子状态，anari 的 glm 扩展头保证这些类型能直接作为 ANARI 数组元素类型过线——数学库、扩展桥、格式头三者在 demo 场景里闭环。

## 设计决策

1. **平铺树为真、include 树为影**：上游 NanoVDB 的现役源码布局是 `nanovdb/*.h`（含 io/ tools/ 等子域），Vela 的 CMake include 根使消费者的包含路径与上游文档一致；include/ 副本不删也不引，保留了"diff 上游发行包即可同步"的升级通道——代价是仓里永久躺着 ~88 个冗余文件。
2. **弃用转发头是上游兼容策略，不是本仓债务**：30 个转发头让老代码的 `nanovdb/util/IO.h` 包含仍可编译且立刻收到编译器警告，迁移节奏交给消费者；本仓消费者全部用新路径，不受影响。
3. **格式规范写进头文件注释**：AGXB 没有独立 spec 文档，agx_write.h:7-43 的注释就是规范（含"unknown ANARIDataType 写零字节负载"这类边界行为），读写两侧同一作者、同一文件族，漂移面最小。
4. **vendored glm 保留完整发行版形态**：不裁掉 lib/cmake（CONFIG 包是 Findvela_glm 兜底路径的必需品）也不裁 glm.cppm（上游资产原样保留，未来开 C++20 时零成本切换）。
5. **ANARIDataType 复用而非自造枚举**：AGXB 参数记录直接以 ANARI 类型枚举标记负载类型（agx_write.h:30-31），使格式与 ANARI 生态天然互通，代价是格式语义绑定 ANARI 版本。

## 新人提示

- 勘误与再确认：任务口径中的"31 弃用转发头"实测为每份树各 30 个（grep NANOVDB_DEPRECATED_HEADER 计数）；"88 文件同构"实为 88:88 路径全对齐、87 字节相同、PNanoVDB.h:1083 一行注释差——写报告或对账时用这三个精确数。
- 升级 nanovdb 的检查单：整目录替换后必须同时替换两棵树（它们应来自同一发行包），再跑 `cmp` 抽验两树一致性；只换一棵会出现"编译用的是新版、include/ 是旧版"的隐性分叉。
- 给 vsr_io 新增 nanovdb 消耗时，包含路径一律写 `nanovdb/<域>/<头>`（如 nanovdb/tools/CreateNanoGrid.h），别引 util/ 下的老路径——那会吃到弃用警告并可能在下次上游清理中消失。
- glm.cppm 当前是"存在但未启用"状态：Vela C++17、无 CXX_MODULE 设置。若未来切模块，须全局升 C++20 且 CMake ≥3.28 的模块支持，改动面在构建层而非源码层。
- AGXB 读写改动必须先改 agx_write.h:7-43 的注释规范再动代码，并升 version 字段——读侧对 version 的容忍策略决定了旧档兼容性；新增参数类型时记住"未知类型写零字节"是规范定义的降级行为。
