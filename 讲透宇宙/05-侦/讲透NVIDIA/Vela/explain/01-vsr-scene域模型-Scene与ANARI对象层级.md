# 01 · vsr scene 域模型：Scene、ObjectDatabase 与 ANARI 1:1 对象层级

## 角色定位

`src/vsr/scene/` 是 Vela 的"场景域"——把 ANARI 规范的对象宇宙（camera、geometry、material、sampler、volume、spatial field、light、surface、renderer、array 共十类）原样搬进宿主侧 C++ 数据结构，让上层应用在**不绑定具体渲染设备**的前提下描述"要渲染什么"。ANARI 是 Khronos 的渲染 API 抽象层：应用面对统一的 `anari::Device` 接口，底下可插拔 visrtx、VisGL 等后端。Vela 的 scene 层就是这条总线在应用侧的镜像——每个域对象对应一个 ANARI 对象类型，最终经 `makeANARIObject()` 落到真实设备上。

这个设计决定了 Vela 的分层哲学：`scene` 管数据与变更信号，`rendering` 管设备侧同步，`anari_vsr` 则让 VSR 场景自己也能被当成一个 ANARI 设备用。三层共享同一套域模型，而域模型的本体就在这里。

## 内部结构

中枢是 `Scene`（src/vsr/scene/Scene.hpp:85）。它持有四块状态：

1. **ObjectDatabase**（Scene.hpp:44-60）——"每个 ANARI 对象类型一个池"的扁平集合，十行成员恰对应十类 ANARI 对象：`array/surface/geometry/material/sampler/volume/field/light/camera/renderer`（:46-55），注释写明它是场景对象的 canonical storage。这个 1:1 对应在 `defragmentObjectStorage()` 再次显形——十次 `defragment()` 逐一标注 `ANARI_ARRAY/.../ANARI_RENDERER`（Scene.cpp:1038-1057）。
2. **LayerMap**（Scene.hpp:71）——`FlatMap<Token, LayerState>`，命名图层字典。
3. **MultiUpdateDelegate**（Scene.hpp:265）——变更信号多播分发器。
4. **MpiData**（Scene.hpp:280-284）——rank/numRanks，供分布式渲染标注归属（`Scene::mpiRank()` 在 Scene.cpp:338）。

池的本体是 `ObjectPool<T>`（src/vsr/core/ObjectPool.hpp:32)：**带空洞的对象数组**——`m_values` 存对象、`m_slots` 是 bool 占用标记、`m_freeIndices` 是空闲槽回收栈（:76-78），插入/擦除均 O(1)（`insert()` 优先弹回收栈，:222-235）。句柄 `ObjectPoolRef<T>`（:91）只存池指针+槽号（:122-123），每次解引用校验槽位占用——天然容忍对象被删，不会变野指针。

十类对象共享基类 `Object`（src/vsr/scene/Object.hpp:63）：继承 `ParameterObserver`，管理 `FlatMap<Token, Parameter>` 参数表（Object.hpp:65）、一棵 `DataTree` 元数据树（Object.hpp:199）和五类使用计数（`UseKind`：APP/PARAMETER/LAYER/ANIM/INTERNAL，Object.hpp:67）。十个子类全是薄壳：`Geometry`（objects/Geometry.hpp:18）、`Surface`（:19）、`Volume`（:18）、`SpatialField`（:20）、`Array`（:25，多一个 `MemoryKind` 枚举区分 HOST/CUDA/PROXY，Array.hpp:28）、`Camera/Light/Material/Renderer/Sampler`——各自只 override 一个 `makeANARIObject(anari::Device)`（Geometry.hpp:27）。唯一稍厚的是 `Surface`：持有 geometry+material 两个对象引用 setter（objects/Surface.hpp:26-27），对应"Surface = 几何 × 材质"的 ANARI 语义。

树的半边是 `Layer`（src/vsr/scene/Layer.hpp:22）：一颗 `Forest<LayerNodeData>`，根节点构造时就带单位矩阵（Layer.hpp:68）。节点载荷 `LayerNodeData`（src/vsr/scene/LayerNodeData.hpp:30）是个多态 `Any`：可装 mat4 变换、mat3 SRT、变换数组（instancing 用）、或**对象引用**（type+池下标对，LayerNodeData.hpp:61-62），外加启用开关与逐实例参数表（LayerNodeData.hpp:18）。注意树节点引用对象用 `(anari::DataType, size_t)` 下标而非指针——这是全库可碎片整理的前提。第三块基石 `DataTree`/`DataNode`（src/vsr/core/DataTree.hpp:61）在 core 层：命名节点持 Any 值+有序命名子节点，在本层充当 Object 的 metadata 存储，也是 `.vsr` 归档载体（二进制/文本双编码是 ADR 0039 的决定，DataTree.hpp:31-41）。

## 外部连接

向下是 ANARI 设备：`Object::updateAllANARIParameters()`（Object.hpp:162）把参数表翻译成 `anari::setParameter` 调用，`AnariHandleCache`（src/vsr/scene/AnariHandleCache.hpp）缓存设备句柄；真正消费它们的是渲染层 RenderIndex。向上消费者有四家：SciVis Studio 的 DatabaseEditor/LayerTree 窗口直接编辑数据库与图层；io 层各 import_XXX 灌外部格式；animation 层经 ANIM 使用计数挂时间维度；`anari_vsr` 设备（src/anari_vsr/）把整个 Scene 包成一个 ANARI 后端。变更出口是 `BaseUpdateDelegate`（src/vsr/scene/UpdateDelegate.hpp:35）的 17 个纯虚信号（signalObjectAdded/signalParameterUpdated/signalLayerStructureUpdated 等，:40-57），`MultiUpdateDelegate`（:127）把它们多播给任意多个订阅者。

## 数据流

一次典型的对象生命周期：`scene.createObject<Geometry>(tokens::geometry::sphere)`——泛型入口在 Scene.hpp:294 用 static_assert 把关（禁止直接造 Array/Renderer，须走 `createArray`/`createRenderer`，:298-301），实际工作在 `createObjectImpl`（Scene.hpp:415-425）：池里 emplace、回填 `m_scene/m_index`、挂 delegate、发 `signalObjectAdded`。随后 `insertChildObjectNode` 把 (type, index) 写进某层的树节点；渲染层收到信号后在 RenderIndex 建镜像。

垃圾回收与压实是本层最精巧的数据流。`removeUnusedObjects`（Scene.cpp:990）先钉住默认材质/相机（:996-997），再按**依赖序**清零引用对象：surface→volume→light→geometry→material→field→sampler→array（:1003-1010）——先删消费者再删被引用者，逐轮 UseCount 归零自然传播。`defragmentObjectStorage`（:1038）把十池压实，拿到 remapping 表后做三件事：跑注册的 defrag 回调、让每个对象自记的 `m_index` 对齐新槽位（:1090-1107）、发 `signalInvalidateCachedObjects`。最关键的两条回调在 Scene 构造时就注册好（:212）：一条遍历所有 Layer 树节点改写对象下标（:218-228），另一条遍历所有对象参数值、把参数持有的对象引用重定向（:230 起）。`cleanupScene`（:1113）= 前两者连招。

## 设计决策

- **池 + 下标引用，而非指针图**：整个 scene 域没有裸对象指针构成的图——树节点、参数值、动画轨道全部以 (type, index) 间接寻址。代价是访问多一次查池，收益是碎片整理可整体搬移对象、`.vsr` 序列化天然是数组+下标、分布式场景下标可跨 rank 复制。
- **ANARI 类型 1:1 镜像**：十池、十次 defragment、按 anari::DataType 存引用——域模型不发明自己的类型系统，忠实跟随 ANARI，设备无关代码与设备代码之间零翻译层；`parseANARIObjectInfo`（Object.hpp:231-235）甚至能从运行中的设备反向读参数表构造 VSR 对象。
- **变更信号与批次解耦**：`beginLayerEditBatch`（Scene.hpp:211-212）批量期间**扣住**结构信号、结束统一 flush；`beginUpdateBatch`（Scene.hpp:217-218）语义不同——信号照发，delegate 侧重建工作被合并（可嵌套）。两种批次对应两类开销：UI 树刷新贵在信号处理，设备重建贵在下游响应。
- **默认对象常驻**：构造函数第一件事就是 `defaultMaterial(); defaultCamera();`（Scene.cpp:214-215），removeUnusedObjects 永远跳过它们——任何 Surface 不给材质也有兜底。

## 新人提示

先读 Scene.hpp 顶部两段 doc comment（36-83 行），它给 ObjectDatabase 和 Scene 各配了三行示例，是最好的 API 速览。三条红线：①永远不要缓存裸 `Object*` 跨过任何可能触发 cleanupScene 的调用点——用 `ObjectPoolRef` 或 (type, index) 对，池句柄会自己校验失效；②新增 ANARI 对象参数要走 `setParameter(Token, ...)` 而不是直改 ParameterMap，否则信号不发、渲染层不知情；③`insert_at`（ObjectPool.hpp:245）在槽位被占时静默返回空句柄，跨进程序列化重建池时务必检查返回值。调试时 `objectDBInfo`（Scene.cpp:194）能打印十池统计；UseCount 五分类各有明确责任方：LAYER 由 LayerNodeData 构造/析构维护（LayerNodeData.hpp:91-92），PARAMETER 由参数值持有逻辑维护，APP 归调用者——归零信号（Scene.cpp:980-985）只是通知，不自动删除。
