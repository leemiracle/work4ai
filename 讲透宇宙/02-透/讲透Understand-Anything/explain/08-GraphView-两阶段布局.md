# 08 · GraphView：两阶段 ELK 布局与 1581 行的分层图引擎

> 素材基于源码 @fb1356a 实读，行号锚指 `understand-anything-plugin/packages/dashboard/src/`（GraphView.tsx 简称 GV）。

## 一、角色定位

GraphView.tsx 是结构视图（viewMode=structural）的唯一渲染器，也是整个 dashboard 最复杂的单文件：1581 行里装着总览与层详情两级导航、Stage 1/Stage 2 两阶段 ELK 布局、边聚合与展开时的"边膨胀"、三类自动展开触发器、以及一套精心的视口管理。它要解决的根本矛盾是：知识图谱一层动辄数百节点，一次性布局+渲染必然卡死，而用户又要求展开文件夹时"原地生长"而不是全图重排。两阶段布局（容器原子化 + 惰性子布局 + 偏差回流）就是这个矛盾的答案，也是本仓应对 #102（4.8 MB 图谱在 overview 渲染时冻结）这类规模事故的核心机制。文件导出的默认组件只是薄薄一层 `ReactFlowProvider` 包裹（GV:1575-1581），真正主体是内部的 `GraphViewInner` 与三个 hook。

## 二、内部结构

文件自顶向下四层：**辅助组件**——`TourFitView`（GV:95-179）与 `SelectedNodeFitView`（GV:182-207），都是渲染 null 的"纯效果组件"；**`useOverviewGraph`**（GV:211-329）把每层压成一个 `layer-cluster` 节点，层间边经 `aggregateLayerEdges` 聚合、线宽按 `log2(count)` 缩放（GV:276）；**`useLayerDetailTopology`**（GV:365-902）是心脏，内部再分三段——同步结构构建 memo（GV:400-655）、异步 Stage 1 ELK effect（GV:666-773）、Stage 2 惰性展开 effect（GV:788-899）；**`useLayerDetailGraph`**（GV:960-1295）在拓扑之上做纯视觉 overlay（选中/搜索/tour 高亮与展开子女注入），最后 `GraphViewInner`（GV:1299-1573）装配 ReactFlow。节点类型注册表只有四种：custom/layer-cluster/portal/container（GV:57-62）。Stage 1 的输入是"原子集合"：容器（不透明矩形，尺寸由 `sqrt(childCount)×NODE_WIDTH×1.2` 估算并钳制在 800×600 内，GV:500-514）+ 未分组文件 + 跨层 Portal（GV:696-715）；Stage 2 只对刚展开且无缓存条目的容器跑 ELK，产出子女坐标表与 `actualSize`（含 +40/+60 的容器 chrome 边距，GV:846）。

## 三、外部连接

上游：store 的近 20 个 selector（结构组输入 topology，视觉组输入 overlay，布局组输入 Stage 2）；工具层 `deriveContainers`（容器推导）、`aggregateContainerEdges`（容器内/间边分桶）、`computePortals`+`findCrossLayerFileNodes`（跨层门户）、`computeLayerStats`（层复杂度聚合）。下游：四种自定义节点组件、Breadcrumb、以及 MiniMap/Controls。ELK 调用统一走 `applyElkLayout`（elk-layout.ts，strict 仅 DEV），布局修复类 issue 经 `appendLayoutIssues` 汇入 WarningBanner（GV:309-313）。`stage1Tick` 这个看似古怪的 store 字段是本文件的私藏开关：Stage 2 发现实际尺寸偏差超阈值时 bump 它，强制 Stage 1 effect 重跑（GV:662、773 的 deps）。

## 四、数据流

进入层详情后：结构 memo 先做五级过滤——层成员经 contains 边扩张（class 恒入、function 需开关，GV:412-425）、persona=non-technical 剔除函数/类（GV:439）、七类节点开关（GV:443-452）、focus 一跳邻域收缩（GV:461-474）——随后推导容器、聚合容器间边、生成 Portal，交给 Stage 1 ELK 摆放原子。用户点击容器展开 → store 记入 `expandedContainers` → Stage 2 effect 检出无缓存条目者，对该容器的子女单独跑 ELK，坐标写入 `containerLayoutCache`。视觉层随即把缓存坐标以 `parentId + extent:"parent"` 的 React Flow 子节点形式注入（GV:1000-1005），同时做"边膨胀"：聚合边两端任一展开时，替换为底层文件→文件边，但**收起一侧必须保持容器原子 id 作端点**，否则引用不存在节点、边会静默消失（GV:1186-1199 注释）；同容器内部边也在此刻才现身（GV:1237-1251）。若 Stage 2 实测尺寸与 Stage 1 估算偏差 >20%（GV:864-866），`bumpStage1Tick()` 触发 Stage 1 以缓存实测尺寸重排周边原子。

## 五、设计决策

**防死循环的 >20% 闸门**是全文件最值得咀嚼的注释（GV:881-885）：若每次 Stage 2 完都无条件 bump，就会陷入 Stage 1→Stage 2→bump→Stage 1 的死循环；有了 20% 门槛，重排后 `containerSizeMemory` 已持有实测尺寸，下一轮 Stage 2 偏差归零、循环自然终止——这是一个以"偏差收敛"为终止条件的反馈系统。**Stage 2 刻意不依赖 `built`**（GV:777-779 注释）：展开一个容器绝不触发周边原子重排，`expandedContainers` 的订阅被隔离在 Stage 2。**异步布局下的视口管理**：布局耗时 125ms+，固定延时 fitView 会在坐标到达前开跑，故改用 `pendingFitRef` 标记 + 等节点真正 populate（GV:1342-1360）；手动展开容器则用 1.2 秒的 `pendingFocusContainer` 视口锁定，让容器"原地生长"而不被回流甩出屏幕（GV:1367-1387）。**三类自动展开各有边界**：focus 命中即展开（GV:1396-1401）；tour 用 `tourBorrowedContainersRef` 记住"借来"的容器、只收回自己借的，用户手动展开的永不被自动收起（GV:1408-1436）；zoom 触发有 200ms 防抖+迟滞——只在用户主动放大（zoom>1.0 且确实增大）时全展开，程序性移动（event===null）与缩小一律跳过（GV:1449-1467）。**overlay 的对象恒等守卫**（GV:1125-1133、1159-1167）：视觉状态没变就返回原对象，配合 ContainerNode 的 memo 截断重渲染。**#102 性能冻结修复**落在 `computeLayerStats`（layerStats.ts:13-19）：旧写法 `graph.nodes.filter(n => layer.nodeIds.includes(n.id))` 每层 O(N×K)，数千节点×多层直接冻结 overview；新写法以 `nodesById` 索引按 `layer.nodeIds` 迭代，O(K) 收敛，且留有两条 50ms 预算的回归守卫测试（layerStats.test.ts:94 的 100 层×100 节点、filters.test.ts:137 的 10k 节点×100 层）。另外画布整体只读（`nodesDraggable/nodesConnectable/elementsSelectable` 全 false，GV:1532-1536）——布局是计算的产物，不是拖出来的。

## 六、新人提示

1. 改拓扑相关代码先分清三个 hook 的职责边界：结构变化进 topology（会触发 ELK），纯视觉变化进 overlay（绝不触发 ELK），放错层就是每秒数次的布局重算。
2. `stage1Tick` 是唯一允许"从 Stage 2 反向触发 Stage 1"的通道，别为了省事把 `expandedContainers` 加进 Stage 1 deps——那等于回到每次展开都全层重排的原始形态。
3. 偏差公式（GV:854-863）与 Stage 1 估算公式（GV:506-513）是硬同步关系，改任何一边的 sqrt 系数或 800/600 钳制值，必须两边同改，否则闸门失效、防死循环前提被破坏。
4. 调试"展开后边消失"先查 GV:1193-1199 的端点规则：收起侧必须用容器原子 id，这是 React Flow 的节点存在性约束，不是可选项。
5. TourFitView 的 240 帧轮询窗口（约 4 秒，GV:122）在大层 Stage 2 慢时会先落 fallback 整层 fitView，但 `fittedKeyRef` 故意不写入（GV:159-168）——之后节点真正落地仍会补一次精确高亮 fit，别把这当成重复触发 bug 修掉。
6. 复现 #102 场景做性能验证时，用 `scripts/generate-large-graph.mjs` 造大图（见第 12 篇），回归测试的 50ms 预算就是那时的地板。
