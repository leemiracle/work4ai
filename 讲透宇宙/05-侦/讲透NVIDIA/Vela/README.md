# 讲透 Vela

> NVIDIA Vela（C++17 科学可视化场景运行时 VSR）知识库。NVIDIA org 638 仓 understand 队列产物（2026-11-19，kylin-fusion-search 会话认领）。

## 全链状态

| 阶段 | 状态 |
|---|---|
| understand 图谱 | ✅ 3041 节点 / 6507 边 / 15 层 / 15 步 tour，双 validator 0 issues（内置+独立 cjs 双跑），fingerprints 1590 文件基线@8d89901c（图谱在仓内 `.understand-anything/knowledge-graph.json`）——**会话第四大图谱** |
| ONBOARDING | ✅ 10268 不计空格字符 8 节 53 锚（主会话抽验 3/3 行级命中；与并行实例并集增强——双实例只增不重复协议）`onboarding/ONBOARDING.md` |
| explain | ✅ 10 篇双组合计 **55404 字符 380 锚**（组 1 核心链路 01-04=27619/176 + 组 2 外围特色 05-10=27785/204 含三处任务书口径实证修正：25 场景脚本/560 行 README/30 弃用头+一处源码注释漂移勘误 ProjectOpDispatcher 实含 64）；另并行实例 7 篇归档 `_crosscheck-explain/` 交叉验证 |

## 仓库一句话

NVIDIA C++17 科学可视化场景运行时：**VSR 库族**（scene 域模型与 ANARI 1.1 对象层级 1:1/rendering pass 族/algorithms cpu+cuda 双后端/io 条件编译导入族）+ **anari_vsr**（ANARI device 实现）+ **SciVis Studio**（项目/镜头制科学可视化应用+远程协作协议）+ vendored 双布局（glm/fmt/nanovdb/stb）。GR00T/Physical AI 数据侧可视化基座（生态定位）。

## 勘误与甄别清单（源码级实证）

1. **nanovdb 双布局钉版**：`vela_nanovdb/CMakeLists.txt` include 根=`CURRENT_LIST_DIR` → **平铺布局**是 Vela 编译消费布局（src 经 `<nanovdb/...>` 实证）；`nanovdb/include/**` 88 文件 cmp 全同构（仅 1 行注释差）=外部布局遗留副本——不补边+节点标注；31 个 `NANOVDB_DEPRECATED_HEADER` 弃用转发头逐个锚定真实目标。
2. **`.studio` 场景 DSL**：25 个场景脚本（`scivisStudioRemote/test_client/scenarios/`）一场景一 ctest，`test_client/CMakeLists` 发 triggers 25 条+10 个 copy-fixture 场景 depends_on。
3. **X 宏协议单一事实源**：`StudioProtocol.h:70` `STUDIO_MESSAGE_TYPES(X)` 一个宏定义 12 个消息族——加消息=X 宏加行→fields() 声明式编解码→dispatcher→.studio 场景锁回归。
4. **AnariSceneRenderPass 双继承**：`pipeline/passes/AnariSceneRenderPass.h:29` `struct AnariSceneRenderPass : public ImageSource, public PickableSource`（双协议实证）。
5. **显式实例化 TU 族**：六个 `_XXX.cpp` 为 `computeScalarRangeImpl<ANARI_*>` 显式实例化——hpp 内注释实证「Thrust 编译慢拆 TU」。
6. **io/CMakeLists.txt:180/185 `authoring/` 路径不存在**（源码级勘误实锤——写手发现）。
7. **customField demo 引用 `spatial_field/`/`gpu/` 头在本仓不存在**（外部 VisRTX 布局遗留）——不补边+languageNotes。
8. **anari_vsr 对 helium 外部框架的继承只记 languageNotes 不发 inherits 边**（跨仓边界纪律）。
9. **vela_glm 无 CMakeLists**：Findvela_glm 走 CONFIG 模式直指内置 `lib/cmake/glm`。
10. **vela_agx**=Jefferson Amstutz 的 AGXB 动画几何交换格式读写器（类型系统复用 ANARIDataType）。
11. **miniscene/Scene.h 为 fetch 型外部头**（vela_miniscene 磁盘仅 CMakeLists）——外部布局遗留不补边。
12. **scalar_packing.inl 零字节空占位**；SUPPORT 类空文件甄别。
13. **glm.cppm 2678 行 C++20 命名模块**不被常规索引解析（languageNotes 标注）。

## C++ 语言盲区钉版（五语言谱系之 C++ 篇——本仓全量实证）

- **尖括号跨目录 include**（CMake include 根）：scanner 部分批全盲（批 1-3 补 36/批 13-20 补 134 含跨 app 引用/批 19 protocol 消息头族 74 条大头）——**但批 21+ 已覆盖**（可靠性按批次代际漂移，逐批对账不可省）
- **`.inl` 后缀**：glm 25+94+fmt 族 35 条（cutlass 轮同款）
- **条件编译块**：`#if VSR_USE_VTK/ASSIMP/TORCH/MINISCENE/SILO/HDF5/USD` 内 import_XXX 入口族 8 处零提取；`CopyToSDLTexturePass.cpp` 整文件 `#if ENABLE_SDL` 全盲补 8 方法
- **extraction 同名双条目陷阱**：前置声明 `[29,29]` 与实体跨百行——首匹配取到 fwd decl（DataTree/Object/Parameter 三处先例）→必须显式 range
- **中途 include 盲区**：文件中部 include（L12-17 连续块 6 条/test L79/批 41 protocol 头 20 条）
- **宏前缀函数全盲**：`GLM_FUNC_QUALIFIER` 前缀（glm/simd 正则补扫 51 取 18）；宏两段式定义（X_API 先声明后定义）
- **手扫完备性严格证明**：自扫 488 边=scanner 446 的严格超集（scanner 独有=0）——C++ 手扫方法论首次集合级证明
- **重载族规范**：同名函数 ID 碰撞由类节点承载（OSMO handle() 30+/Vela fill/jacobi3D 九族镜像）
- **vendor 克制口径**：catch.hpp 17959 行/stb 7762/tinyexr 14977=file 节点；mikktspace 1900 行=file+2 入口
- **PowerShell `.ps1`/`.cppm` 解析全盲**：源码补扫
- **贪心按边分区**：超限拆 part 用边均衡（均匀文件分区产生 134e>120 超 part——批 19 教训）

## 工程坑钉版（本仓新三条）

- **网络盘读缓存竞态**（/usr-data/data2 ext4 noexec）：同脚本同数据两次异果（幽灵 dup/悬空）——写后旧缓存回显，二次读收敛后处置；以 merge 工具输出为权威
- **双实例 explain 撞车处置**：同题异名两组并存→对方归档 `_crosscheck-explain/` 作交叉验证素材（Tai-e/AMGX 先例第 6 例）；ONBOARDING 则并集增强（只增不重复）
- **补录节点缺 tags**=validator issue（OSMO 同款）；正件+part 混排 merge 忽略正件（OSMO 同款——补录并入正件）
