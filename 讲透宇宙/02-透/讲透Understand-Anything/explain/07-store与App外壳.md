# 07 · store 与 App 外壳：dashboard 的状态中枢与宿主骨架

> 本文素材基于源码 @fb1356a 实读核实，行号锚均指 `understand-anything-plugin/packages/dashboard/src/` 下文件。

## 一、角色定位

如果说 GraphView 是 dashboard 的"手"，那么 store.ts 就是"脑干"：全部 UI 状态——图谱数据、三视图模式、导航历史、筛选器、tour、diff、容器展开、布局缓存——都住在唯一一个 zustand store 里；App.tsx 则是"脊椎"，负责令牌门、五份数据文件的拉取校验、Provider 嵌套与桌面/移动双形态分流；MobileLayout 是移动端的完整替身布局。三者合计约 1732 行，构成所有可视化组件赖以生存的外壳。值得注意的是跨包边界：dashboard 对 `@understand-anything/core` 的**值导入全仓只有两处**——`store.ts:2` 的 `SearchEngine` 与 `App.tsx:2` 的 `validateGraph`（grep 实证，其余皆为 `import type`），这两个类因此被 vite 打进 dashboard chunk，是 monorepo 里 core 代码真正跑在浏览器侧的全部足迹。

## 二、内部结构

**store.ts（784 行）** 以 `create<DashboardStore>()` 单 store 组织（store.ts:289），可粗分六组状态：①数据组 `graph`+三张索引表（`nodesById`/`nodeIdToLayerId`/`nodeIdToLayerIds`）+`searchEngine`+`domainGraph`；②导航组 `navigationLevel`（overview/layer-detail）、`activeLayerId`、`selectedNodeId`、`nodeHistory`（上限 `MAX_HISTORY=50`，store.ts:98）；③交互组 tour 四件套、persona（non-technical/junior/experienced）、diff 覆盖、focus 一跳邻居、CodeViewer 三态；④筛选组 `FilterState`（21 种 NodeType/3 档 Complexity/8 类 EdgeCategory，`EDGE_CATEGORY_MAP` 把 31 种原始边类型归并为 8 大类，store.ts:31-40）+7 类 `nodeTypeFilters`；⑤布局组 `expandedContainers`/`containerLayoutCache`/`containerSizeMemory`/`stage1Tick`；⑥诊断组 `layoutIssues`。类型层最醒目的是 21 种 NodeType 的字面量联合（store.ts:14），是全 dashboard 类型系统的根。

**App.tsx（715 行）** 是三层洋葱：`App`（token 门，App.tsx:89-108）→ `Dashboard`（五个 fetch effect 拉数据，App.tsx:110-220）→ `DashboardContent`（键盘快捷键、侧栏、三区头部、双形态分流，App.tsx:222-713）。五个重量级组件 `CodeViewer`/`LearnPanel`/`PathFinderModal`/`KeyboardShortcutsHelp`/`OnboardingOverlay` 全部 `lazy()` 切块（App.tsx:29-35），且都用"仅打开时挂载"的写法按需载 chunk。

**MobileLayout（233 行）** 是三标签替身：graph/info/files 三面板常驻挂载、以 `invisible pointer-events-none` 轮换可见性（MobileLayout.tsx:148-181），配 `MobileBottomNav`+`MobileDrawer`+全屏 CodeViewer。

## 三、外部连接

上游：core 包的 `KnowledgeGraph`/`GraphNode` 类型与 `validateGraph`/`SearchEngine` 值；@xyflow/react 的 `ReactFlowInstance` 存进 store 供导出/适配视口（store.ts:144）。数据侧五文件经 `dataUrl()`（App.tsx:50-66）解析：demo 模式走 `VITE_GRAPH_URL` 等 envMap，本地模式拼 `?token=`；`meta.json` 的 `theme` 与 `config.json` 的 `outputLanguage` 分别喂给 `ThemeProvider`/`I18nProvider`（App.tsx:119-132、209-219）。下游消费者几乎覆盖全部组件：GraphView 读布局组、NodeInfo 读选择组、FilterPanel 读写筛选组、LearnPanel 读 tour 组。`diff-overlay.json` 做严格结构探测（`changedNodeIds`/`affectedNodeIds` 双数组齐全才生效，App.tsx:174-186）；`domain-graph.json` 校验失败仅 `console.warn` 不阻断（App.tsx:203）。`useIsMobile` 以 768px 断点 matchMedia 驱动双形态切换（useIsMobile.ts:3-6）。

## 四、数据流

一次典型加载：URL 携 token → `resolveInitialToken()` 存 sessionStorage 并 `replaceState` 抹掉 URL 参数（App.tsx:72-87）→ 并发五 fetch → knowledge-graph 过 `validateGraph`，成功则 `setGraph()`。`setGraph` 是 store 最重的动作（store.ts:365-394）：重建 `SearchEngine`、按残留 query 重放搜索、`buildGraphIndexes` 重建三索引，并把导航/容器缓存全部归零——但若 domain 视图已加载则保留（`keepDomainView`，store.ts:371）。若 `data.kind === "knowledge"` 则切知识图谱模式（App.tsx:142-145）。此后用户每次交互走 store 动作：选节点推历史（selectNode，store.ts:396-407）；tour 走 `navigateTourToLayer`+`layerResetIfChanged` 双段补丁（store.ts:604-617）；布局问题经 `appendLayoutIssues` 按 `level|message` 去重累积（store.ts:770-781），最终在 `DashboardContent` 与校验 issues 合流成 `WarningBanner`（App.tsx:263-266）。

## 五、设计决策

**双层级索引**是 store 最精巧的一笔（store.ts:54-95）：`nodeIdToLayerId` 保留"首个匹配层获胜"语义服务导航（一个节点需要一个规范层），`nodeIdToLayerIds` 记录全部所属层服务筛选（L1+L2 双栖节点在只选 L2 时必须存活）——注释明言 collapsing to first-wins for filtering would be a silent regression。**容器缓存四元组重置**是贯穿性纪律：`containerLayoutCache`/`containerSizeMemory`/`expandedContainers`/`pendingFocusContainer` 在至少 9 个动作里成组清空（toggleNodeTypeFilter、setDetailLevel、setGraph、drillIntoLayer、setFocusNode、setPersona、layerResetIfChanged 等），根因是容器 id 跨层碰撞——`container:cluster-0` 在 API Contracts 和 Load Testing 两层同名（store.ts:264-271 注释），缓存不清就会渲染上一层的陈旧坐标。**Escape 级联**（App.tsx:286-309）用 `useDashboardStore.getState()` 在调用时读状态避免 stale closure，按 PathFinder→Filter→Export→CodeViewer→选中节点→层详情→tour 的次序逐层退场。**移动端保命细节**：三面板用 invisible 而非 display:none，注释直言 ReactFlow 需要真实尺寸，否则切标签时捏合缩放会塌（MobileLayout.tsx:144-147）；选中节点自动跳 info 标签（L57-59）。另外 `setSearchQuery` 里 searchMode 目前 `void mode` 仅占位——两模式同一 fuzzy 引擎，semantic 留给未来 embeddings（store.ts:527-529 注释）。

## 六、新人提示

1. 给 store 加状态前先想清楚它属于哪一组、哪些既有动作需要连带清容器缓存——漏一处就是跨层脏布局 bug，且只在特定层切换路径复现。
2. `DEFAULT_FILTERS` 里的 Set 在初始化时被逐字段深拷贝（store.ts:319），因为 Set 是引用类型，直接展开会让所有 reset 共享同一实例。
3. 改 App.tsx 时注意三个组件（App/Dashboard/DashboardContent）是层层包裹的，fetch 属于 Dashboard、快捷键属于 Content，放错层会重复请求或丢失 token。
4. demo 模式（`VITE_DEMO_MODE=true`）跳过 token 门且数据全走 envMap，本地联调图谱改 `public/` 下文件即可，不必碰令牌逻辑。
5. `?onboard=force` 可随时强开首访引导（App.tsx:45），配合 localStorage 键 `ua-onboarding-dismissed-v1` 调试。
6. 别忘了 SearchEngine 是值导入：改 core/src/search.ts 会直接改变 dashboard 打包产物，需重新 build core（根 package.json 的 `prepare` 脚本就是为此存在）。
