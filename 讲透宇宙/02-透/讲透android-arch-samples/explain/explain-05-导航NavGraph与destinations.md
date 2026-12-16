# explain-05 · 导航：NavGraph 与 destinations

## 一、角色定位

导航由两个文件撑起：`TodoNavigation.kt` 是"常量+动作"层——路由字符串全收敛为三段式常量表，再包成强类型回调；`TodoNavGraph.kt` 是"装配"层，用 NavHost 声明四个 composable 目的地。整个 app 单 Activity：`TodoActivity.kt:36` 是 `TodoNavGraph()` 唯一挂载点，"页面"全是 nav destination。深链未配置，导航即应用内路由。

## 二、内部结构

**常量表三段式**（`TodoNavigation.kt`）：①`TodoScreens` 私有 object，四路由名 `tasks`/`statistics`/`task`/`addEditTask`（`TodoNavigation.kt:32-37`）——private 让屏幕层连裸路由名都摸不到；②`TodoDestinationsArgs` 参数键 `userMessage`/`taskId`/`title`（`TodoNavigation.kt:42-46`）；③`TodoDestinations` 路由模式串，三种参数形态俱全：`"tasks?userMessage={userMessage}"` query 形态（`TodoNavigation.kt:52`）、`"task/{taskId}"` path 形态（`TodoNavigation.kt:54`）、`"addEditTask/{title}?taskId={taskId}"` 混合形态（`TodoNavigation.kt:55`）。

**动作层**：`TodoNavigationActions(navController)` 四组强类型回调（`TodoNavigation.kt:61`）——`navigateToTasks(userMessage)`/`navigateToStatistics()`/`navigateToTaskDetail(taskId)`/`navigateToAddEditTask(title, taskId?)`，签名即文档，屏幕不接触字符串拼接。

**装配层**：`TodoNavGraph`（`TodoNavGraph.kt:46-114`）——`rememberNavController` 默认参数注入（`TodoNavGraph.kt:49`，可测试性关键）；`startDestination = TASKS_ROUTE`（`TodoNavGraph.kt:52`）；`currentBackStackEntryAsState` 订阅当前路由（`TodoNavGraph.kt:57`）；NavHost（`TodoNavGraph.kt:60`）内四 composable 目的地在 65/81/86/104 行。

## 三、外部连接

向下：四个 Screen 全以回调注入，屏幕不知道 NavController 存在。抽屉线：`AppModalDrawer` 在 tasks 与 statistics 目的地内包裹内容（`TodoNavGraph.kt:71/82`），抽屉按钮直接调 `navigationActions` 两个回调（`TodoDrawer.kt:67-68`），按 `currentRoute == TodoDestinations.XXX_ROUTE` 高亮当前项（`TodoDrawer.kt:91/100`）——抽屉与 NavHost 共用同一套常量，无第二份路由表。测试线：`AppNavigationTest` 用 HiltTestActivity + setContent 直接挂 `TodoNavGraph`（`AppNavigationTest.kt:182-188`），不经 TodoActivity。ViewModel 线：destination arguments 会被灌进该目的地的 `SavedStateHandle`，`TaskDetailViewModel` 用 `savedStateHandle[TASK_ID_ARG]` 读参数（`TaskDetailViewModel.kt:57`）。

## 四、数据流

正向流：屏幕回调 → navActions → `navigate(拼接路由)`；参数类型在 NavHost 声明——tasks 的 `userMessage` `NavType.IntType` + `defaultValue = 0`（`TodoNavGraph.kt:67-69`），addEditTask 的 title IntType、taskId StringType nullable（`TodoNavGraph.kt:88-91`）。

结果回传链最值得读：三个结果码 = `Activity.RESULT_FIRST_USER + 1/+2/+3`（`TodoNavGraph.kt:117-119`）；保存成功 → `navigateToTasks(结果码按新增/编辑区分)`（`TodoNavGraph.kt:96-99`）→ 结果码作为 `userMessage` query 参数随路由抵达 tasks → `LaunchedEffect(userMessage)` 调 `showEditResultMessage`（`TasksScreen.kt:124`）→ `when(result)` 翻译成三条 Snackbar 文案（`TasksViewModel.kt:124-129`）→ `onUserMessageDisplayed` 置 0 防重组复读（`TodoNavGraph.kt:74`）。

**勘误（任务书 vs 源码）**：任务书称结果经 `previousBackStackEntry?.savedStateHandle` 回传——本版本不成立：grep 全仓 main 零处 `previousBackStackEntry`（老版 Fragment 世代机制），当前结果通道就是路由参数本身；SavedStateHandle 只用于读导航参数与持久化筛选器（`TasksViewModel.kt:64`）。

## 五、设计决策

1. `navigateToTasks` 的 popUpTo 四件套（`TodoNavigation.kt:70-75`）：`popUpTo(findStartDestination().id)` + `inclusive = !navigatesFromDrawer` + `saveState/restoreState = navigatesFromDrawer` + `launchSingleTop`。带结果码返回时 inclusive=true 清栈防返回键回到已完成的编辑页；抽屉切 tab 时保住列表滚动位置——官方抽屉导航状态保持范式。
2. `title` 传 Int（R.string 资源 id）而非 String：标题随语言切换，且不把可变文本放进路由。
3. 结果码沿用 `RESULT_FIRST_USER` 基偏移：单 Activity 下没有 `startActivityForResult`，码空间不与系统结果码冲突。
4. 详情/编辑不清栈（无 popUpTo），物理返回逐层回退。`AppNavigationTest` 五用例全覆盖：抽屉双向切换（`AppNavigationTest.kt:72-89`）、两屏汉堡开合（:91-107/:109-128）、UI "<-" 与 `pressBack` 物理返回双路径两次回退 编辑→详情→列表（:130-157/:159-180）。
5. namespace（`app/build.gradle.kts:26` `...todoapp`）与 applicationId（:30 `...main`）分叉：包名与进程身份解耦。

## 六、新人提示

- 改路由只改 `TodoNavigation.kt` 常量表；`TodoScreens` 是 private，编译器替你把关字符串散落。
- userMessage 消费后置 0（`TodoNavGraph.kt:74`）是防 Snackbar 复读的关键，删掉它消息会随返回/重组反复弹。
- 写导航测试照抄 AppNavigationTest 模式：HiltTestActivity + setContent 挂 TodoNavGraph，无需启动真 Activity。
- 加深链需自己在 `composable()` 里补 `navDeepLink` 并配 manifest intent-filter；当前零深链，找不到属正常。
