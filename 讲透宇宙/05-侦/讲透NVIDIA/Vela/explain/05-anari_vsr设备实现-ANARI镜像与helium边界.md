# 05 anari_vsr 设备实现——ANARI 对象镜像、helium 框架边界与标量域算法 TU 拆分

## 角色定位

`anari_vsr` 是 Vela 对外提供的 ANARI 设备后端：任何 ANARI 应用把设备库换成 `vsr`，就能把应用提交的全部渲染状态（相机/几何/材质/体数据/灯光/渲染器/世界）原样镜像进一个 VSR `vsr::scene::Scene`，供离线检视——"检视一个 ANARI 应用实际提交了什么，独立于应用自身的 UI/调试工具"（src/anari_vsr/README.md:19-21）。它不是渲染器：内部模式下帧渲染转发给"替身"后端设备（默认 `helide`），自己只做状态镜像与 `live_capture.vsr` 存档落盘（README.md:33）。组件很薄：8 个 .cpp + 8 个 .h 共 1594 行（wc 统计）。

它同时是 Vela 与 ANARI-SDK 基础设施的接合部：设备骨架继承 SDK 的 helium 基类族，查询表由 `anari_generate_queries` 从 `experimental_device.json` 代码生成（src/anari_vsr/CMakeLists.txt:23-29），库入口由 `ANARI_DEFINE_LIBRARY_ENTRYPOINT` 宏生成（src/anari_vsr/Library.cpp:41-44）。

## 内部结构

文件按 ANARI 对象类型一字排开：`Device`/`DeviceGlobalState` 是中枢；`Object`+`VSRObject` 承载九类"参数袋"对象；`Array`/`Group`/`Instance`/`World`/`Frame` 是有专属行为的五类。两条主链：

**对象创建链**：`Device::newCamera/newGeometry/newMaterial/...` 全部走同一模板——`initDevice()` 后 `new VSRObject(ANARI_XXX, deviceState(), subtype)`（src/anari_vsr/Device.cpp:79-156）。`VSRObject` 构造函数里一个 switch 把 ANARI 类型映射为 `s->scene->createObject<vsr::scene::Camera>(subtype)` 等 VSR 场景对象，并自动命名 `camera0`、`geometry1`……计数器存在 `DeviceGlobalState`（src/anari_vsr/Object.cpp:50-95；DeviceGlobalState.h:43-52）。创建失败只告警不抛异常（Object.cpp:100-104）。

**参数镜像链**：`VSRObject::commitParameters()` 遍历 helium 参数迭代器，对象型参数转 `setParameterObject`、`name` 字符串特判改 `setName`、未知类型跳过并告警（Object.cpp:111-148）。注意 120-122 行的 `#if 0 // for now let removed parameters persist`——被移除的参数在镜像里故意保留，这是"存档器"语义而非"实时同步"语义的直接证据。

`Frame` 是转发核心：构造时替身设备上建一个真 ANARI Frame（Frame.cpp:14-18）；`finalize()` 把自己的非对象参数逐个 `anari::setParameter` 转发，对象参数（renderer/camera/world）则经 `RenderIndex` 换算成替身侧句柄再提交（Frame.cpp:64-100）；`renderFrame/map/unmap/wait/discard` 全部原样转发（Frame.cpp:119-200）。`World` 拥有层（layer）结构：每个 World 在 VSR 场景里建一层，`updateLayer()` 按 instancing 版本号守卫重建层树——实例节点挂 Group 展开的子树，未实例化对象收进名为 `zero-instance` 的兜底节点（src/anari_vsr/World.cpp:64-90）。

## 外部连接

**helium 边界（向上）**：helium 是 ANARI-SDK 的设备基础库，本组件对其的引用集中在继承与工具两类：`Device : helium::BaseDevice`（Device.h:13）、`Frame : helium::BaseFrame`（Frame.h:14）、`Object : helium::BaseObject`（Object.cpp:14）、`DeviceGlobalState : helium::BaseGlobalDeviceState`（DeviceGlobalState.cpp:9）、`helium::ObjectArray` 参数袋读取（World.cpp:50-53）、`helium::writeToVoidP` 属性写回（Device.cpp:266-269）。CMake 链接 `project_link_libraries(PUBLIC vsr_app vsr_io anari::helium)`（CMakeLists.txt:16）。helium 不在本仓，由 superbuild 从 ANARI-SDK 一并产出（cmake/build_deps/CMakeLists.txt:17-27）。

**VSR 场景侧（向内）**：`DeviceGlobalState` 同时持有 `localScene`（内部模式自建）与外部注入指针 `scene`（DeviceGlobalState.h:27-29）。外部模式经设备参数 `"scene"`（`ANARI_VOID_POINTER`）注入 `vsr::scene::Scene*`（Device.cpp:255），此时不再创建替身设备、不做帧通道映射，纯做镜像（Device.cpp:221-225；Frame.cpp:151-152）。替身设备的选择由环境变量 `ANARI_VSR_LIBRARY` 控制，默认 `helide`（Device.cpp:231-232），经 `state->anari.loadDevice` 加载（Device.cpp:234）。

**computeScalarRange 六 TU**：镜像进来的 `structuredRegular/Rectilinear` SpatialField 在 `computeValueRange()` 里消费 `computeScalarRange(*a)`（src/vsr/scene/objects/SpatialField.cpp:154-175）。该算法的模板实现 `computeScalarRangeImpl<ANARI_ENUM_T>` 对 CUDA 数组走 `thrust::minmax_element`、CPU 数组走 `std::minmax_element`（detail/computeScalarRangeImpl.hpp:20-51）。头文件里留着关键注释：`NOTE(jda) - Expand the template in separate TUs due to long Thrust compile times`——所以 detail/ 下有六个各 10 行的 TU（`computeScalarRange_{ufixed8,ufixed16,fixed8,fixed16,float32,float64}.cpp`），每个显式实例化一种元素类型；调度器 `computeScalarRange()` 先处理"对象数组"递归（Apple-array 逐子数组求并集，computeScalarRange.cpp:23-34），再按类型 switch 分发（同文件:36-64）。

## 数据流

调用流：`anariNew/New*` 建对象 → VSR 侧同步建镜像并自动命名 → `setParameter/commit` 由 helium 缓冲 → `renderFrame()` 先 `commitBuffer.flush()`（Frame.cpp:122）、`updateLayer()` 刷层树 → 以 `lastObjectFinalization()` 对比水位线 `m_lastCommitFlushOccured`，有新 finalize 就 `save_SceneArchive(*state->scene, "live_capture.vsr")` 落盘（Frame.cpp:127-139）→ `anari::render` 转发替身（Frame.cpp:141-142）。**每次渲染帧若观察到新提交就重写存档**，检视器盯住这个文件即可。数组侧：共享内存数组 `map()` 直接返回应用指针（Array.cpp:46-54），`unmap()` 经 `syncSharedData()` 同步进 VSR 数组（Array.cpp:56-60），`privatize()` 释放应用侧内存（Array.cpp:63-65）。

## 设计决策

1. **镜像优先、渲染转发**：本设备不实现任何渲染算法，把帧通道整体委托给替身设备，把力气全花在"忠实记录"上——如 `#if 0` 保留已删参数的存档语义选择（Object.cpp:120-122）。
2. **两种模式一套代码**：内部/外部场景只差 `state->scene` 指向与 `usingExternalScene()` 分支，Frame 的每条转发路径都重复一次该判断（Frame.cpp:16,24,64,129,141,151,166,190,198），避免了模式分叉出两套类。
3. **Thrust 编译时间换 TU 数**：六类型显式实例化是典型的编译期工程决策——thrust 模板展开极慢，拆成六个 TU 后可并行编译、增量编译只重编受影响类型（computeScalarRangeImpl.hpp:56-57 注释自证）。
4. **层树而非平铺**：镜像结果落在 VSR 的 Layer/LayerNode 树上（World.cpp:75-86），使 vsrViewer 里能按"世界→实例→组→对象"层级检视，zero-instance 兜底保证 ANARI 允许的"世界直挂对象"写法不丢对象。

## 新人提示

- 读码顺序：README → Device.cpp（211-256 双构造+initDevice 是双模式的钥匙）→ Object.cpp（镜像语义）→ Frame.cpp（转发与落盘触发）；World/Group/Instance 涉及层结构再精读。
- 改参数镜像行为时先看 `#if 0` 那段（Object.cpp:120-122）：它不是死代码彩蛋，而是刻意的策略开关，取消注释会改变"删除参数"在存档中的表现。
- 给 SpatialField 支持新元素类型时，六个 detail TU 要同步加一个文件并在 computeScalarRange.cpp 的 switch 里挂 case；直接在头文件里隐式实例化会让任何包含它的 TU 都背上 thrust 编译成本。
- 查询表非手写：对象子类型/参数信息全部由 `experimental_device.json` 生成（CMakeLists.txt:23-29），改能力清单改 JSON 重跑 CMake，别手改 `vsr_device_queries.h`。
- `anari_library_vsr` 是可安装的 SHARED 库、`vsr_device` 是静态 OBJECT 库（CMakeLists.txt:9-21,33-37）：前者给 ANARI 运行时 dlopen，后者给仓内 `vsrViewer` 等目标直接链接，两者并存是有意的。
