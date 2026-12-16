# explain-02 · Compose 屏幕与状态管理

## 一、角色定位

这层是 todoapp 的"脸面"：四个 Compose 屏幕——`TasksScreen`（列表）、`AddEditTaskScreen`（新增/编辑）、`TaskDetailScreen`（详情）、`StatisticsScreen`（统计）——加各自 ViewModel，构成官方 MVVM + Compose 单向数据流（UDF）范本。屏幕不持业务数据，只把 UiState 渲染成 UI、把事件回调给 ViewModel 或 NavGraph。所有可变状态真源（source of truth）上移到 ViewModel，屏幕保持无状态+可预览。

## 二、内部结构

**无状态屏幕+状态上移**。四屏幕签名如出一辙：参数全是回调（`tasks/TasksScreen.kt:68` 的 `onAddTask`/`onTaskClick`/`onUserMessageDisplayed`/`openDrawer`），仅 `viewModel` 与 `snackbarHostState` 两个默认参数带状态入口。`TasksContent`、`TaskItem` 等 private 子组件不感知 ViewModel，可直接被 `@Preview` 喂假数据。

**TasksScreen 细节**：主体 `LazyColumn` + `items(tasks)`（`tasks/TasksScreen.kt:162`）；`TaskItem` 的 `Checkbox(checked = task.isCompleted)` 与标题 `TextDecoration.LineThrough` 划线联动（`tasks/TasksScreen.kt:201-205`）——完成态视觉只由数据驱动。空态由 `TasksEmptyContent`（`tasks/TasksScreen.kt:210`）渲染 96.dp 图标+文案，随 ALL/ACTIVE/COMPLETED 过滤切换，与 loading、列表构成三态。

**可编辑状态真源在 VM**：`AddEditTaskViewModel` 注释直言可编辑 Task 的真源是 ViewModel（`addedittask/AddEditTaskViewModel.kt:56-59`），`MutableStateFlow` 经 `asStateFlow()` 暴露只读视图，`updateTitle` 用 `_uiState.update { it.copy(...) }` 原子改写。屏幕两个 `OutlinedTextField` 直接绑 `uiState.title`——输入过程本身就是流，屏幕连本地草稿都没有。

**加载态双实现**：列表/详情/统计共用 `util/ComposeUtils.kt:37` 的 `LoadingContent`——empty 优先显示 `emptyContent`，否则包 accompanist `SwipeRefresh`（`util/ComposeUtils.kt:49-54`），loading 直接作刷新指示。而 `AddEditTaskScreen` 用 Material3 原生 `PullToRefreshBox`（`addedittask/AddEditTaskScreen.kt:117-125`），`onRefresh` 是 `DO NOTHING`——同仓新旧两代下拉刷新并存，组件演进的活化石。

## 三、外部连接

向上，四屏幕由 `TodoNavGraph` 按路由组装，导航事件以 lambda 注入；`TasksScreen` 还接收导航回来的 `userMessage` 结果码。向下，屏幕经 `hiltViewModel()` 取 ViewModel，VM 再依赖 `TaskRepository`。`Async` 密封类（`util/Async.kt:22-28`，Loading/Error/Success）是 VM 内异步结果统一包装。

## 四、数据流

1. 订阅：`viewModel.uiState.collectAsStateWithLifecycle()`（`tasks/TasksScreen.kt:97`）——生命周期感知收集，与 VM 侧 `stateIn(WhileUiSubscribed)` 配对（`util/CoroutinesUtils.kt:32`，5 秒超时：旋转不重启上游流，长驻后台才停）。
2. 事件上行：勾选 → `viewModel::completeTask` → repository → Room Flow 自动重发 → 新 UiState 下行。
3. 一次性消息：`uiState.userMessage?.let` 触发 `LaunchedEffect` 弹 Snackbar，弹出后调 `viewModel.snackbarMessageShown()` 置 null（`tasks/TasksScreen.kt:112-118`）——事件转状态再转事件的标准解法，旋转不重播。
4. 导航结果：NavGraph 传入的 `userMessage` 由第二个 `LaunchedEffect` 监听，`rememberUpdatedState` 防回调过期（`tasks/TasksScreen.kt:121-127`），处理后 `onUserMessageDisplayed()` 通知清参。

`TasksViewModel` 的 UiState 是四流合流（`tasks/TasksViewModel.kt:76-100`）：`combine(_filterUiInfo, _isLoading, _userMessage, _filteredTasksAsync)` 按 `Async` 三态折叠成单一 `TasksUiState`，再 `stateIn(viewModelScope, WhileUiSubscribed, TasksUiState(isLoading = true))`。过滤选择本身也是流——`savedStateHandle.getStateFlow(...)`（`tasks/TasksViewModel.kt:63-64`），`setFiltering` 只往 SavedStateHandle 写枚举（L102-104），进程死亡后过滤自动还原。

## 五、设计决策

- **状态上移**：宁可在 VM 多写 data class，不让 Composable 持业务状态，换来 Preview/测试双自由。
- **SavedStateHandle 当持久化**：过滤条件不写 SharedPreferences，顺带获得进程死亡恢复。
- **事件"置位+消费清零"而非 SharedFlow**：Snackbar 消息是 UiState 字段，旋转不丢不重播，代价是必须记得调 `snackbarMessageShown()`。
- **`WhileUiSubscribed(5000)`**：资源与响应取平衡（`util/CoroutinesUtils.kt:21-32`）。

**勘误（与任务书前提冲突，以源码为准）**：复制粘贴 bug 函数体在 `taskdetail/TaskDetailScreen.kt:168-185` 的 `EditTaskContentTaskCompletedPreview`——名为"已完成预览"却传 `isCompleted = false`（L178），与上一个 Preview 完全相同，永远渲染不出勾选划线态；187 行起是 `EditTaskContentEmptyPreview`，给空态传了完整 Task 数据（被 `empty=true` 短路忽略），同属复制痕迹但无害。

## 六、新人提示

1. 先抄两件事：无状态屏幕签名 + `LaunchedEffect` 消费一次性消息的配对写法——官方范式最小内核。
2. `TasksScreen.kt` 有 **5 个** `@Preview`（L230/280/299/312/330）——Preview 密度是无状态设计的红利。
3. `statistics/StatisticsScreen.kt:125-131` 的 `StatisticsContentEmptyPreview` 直接调带 `hiltViewModel()` 的真屏幕，Preview 缺 Hilt 环境渲染不出——反模式，别学。
4. 两套下拉刷新并存提示向 Material3 迁移（accompanist 已 deprecated）。
5. `Async.Error` 分支丢弃 filter/isLoading 信息（`tasks/TasksViewModel.kt:83-85`），改 UiState 时注意。
