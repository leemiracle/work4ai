# android/architecture-samples（todoapp Compose 分支）上手指南

> 依据本地仓 `ee66e15` 源码核实撰写；所有 `路径:行号` 锚均经 Read/grep 实证。

## 1. 项目定位与背景

Google 官方 Android 架构示范仓：同一 todo 应用以多分支呈现不同架构组合，本地主线分支技术栈为 **Compose + 单 Activity + Navigation Compose + MVVM（每屏一 ViewModel）+ Hilt + Room + 假远端 + Flow/coroutines**。



README 七条要点声明这套组合（`README.md:5-13`），并划清三重边界（`README.md:23-26`）：**不是模板、不是 UI 示范（界面刻意简陋）、不是生产应用**（无真实网络/鉴权，生产级参考 Now in Android）。本仓价值在每处"为什么这样分层"的决策痕迹。

## 2. 快速上手

按 `README.md:33-43`：clone 后 Android Studio 打开仓根即可。要点：

- **构建**：JDK 17（`app/build.gradle.kts:86-87`）、compileSdk 35/minSdk 21（`libs.versions.toml:34`）；版本集中于该 toml 共 142 条（versions/libraries/plugins = 55/77/10），仓库源由 `settings.gradle.kts:25` 的 `FAIL_ON_PROJECT_REPOS` 锁定。
- **包名分叉**：`applicationId = "...blueprints.main"`（`app/build.gradle.kts:30`）而 `namespace = "...todoapp"`（`:26`）——包结构/`R` 类按 namespace，装机按 main。
- **shared-test 模块**（`settings.gradle.kts:33`）：独立 android library，承载测试 Runner、协程规则、三个假替身与两个 TestModule，经 `app/build.gradle.kts:179/:193` 挂进两类测试。

## 3. 架构总览（14 层地图）

图谱 14 层自外向内：**治理文档 → 构建 → 清单入口 → 主题资源 → 导航 → 屏幕 → 共享组件 → ViewModel → util → 仓库 → 数据源 → Hilt → shared-test → 测试 CI**。

- 入口：`TodoApplication.kt:28` 挂 `@HiltAndroidApp`（DEBUG 植 Timber，`:33`）；`TodoActivity.kt:34-37` onCreate 里 `setContent { TodoTheme { TodoNavGraph() } }`——单 Activity，切换全交 Navigation。基线 AGP 8.7.3 / Kotlin 2.1.10 / Compose BOM 2024.12.01 / Room 2.6.1 / Hilt 2.53.1（`libs.versions.toml:5/:40/:36`）。
- 屏幕层四页无状态渲染；共享组件有 `TodoDrawer.kt:55` AppModalDrawer、TopAppBars、`ComposeUtils.kt:38` LoadingContent。
- **依赖方向铁律**：UI → ViewModel → Repository → DataSource 单向；UI 不碰数据源、Repo 不碰 Compose。对外模型 `Task` 全 `val` 不可变（`Task.kt:30`），`LocalTask`（`LocalTask.kt:32`，`var` 字段）与 `NetworkTask` 仅在 data 层存活，经 12 个扩展函数互转（`ModelMappingExt.kt`）。

## 4. 核心数据流

**读路径**：Room `TaskDao.observeAll()`（`TaskDao.kt:36`，Flow）→ `getTasksStream()` map 成外部模型（`DefaultTaskRepository.kt:86-92`，当前无内存缓存，Room Flow 即唯一观察源）→ 与过滤流 combine（`TasksViewModel.kt:70`）→ `stateIn` 成 `uiState`（`:96-100`）→ Screen 订阅渲染（`TasksScreen.kt:97`）。

**写路径（先库后网）**：`createTask` 先 `upsert` 落 Room（`DefaultTaskRepository.kt:62`）再推网络（`:63`）——推送在注入 scope 里 launch（`:174`），catch 为空、静默失败（`:181-184`）。

**refresh 全量覆盖**：`DefaultTaskRepository.kt:157-163` 拉远端全量 → `deleteAll()` 清库 → `upsertAll` 灌入；KDoc 坦承是教学简化。

**结果码回流**：AddEdit 保存后经 `TodoNavGraph.kt:96-100` 把结果码塞进回列表的导航参数（常量 `:117-119`）；`TasksViewModel.kt:124-130` 译成 Snackbar 文案、`TasksScreen.kt:114` 消费清零。

## 5. 关键模块深读

**DefaultTaskRepository（双源编排）**：`@Singleton`（`DefaultTaskRepository.kt:43`），构造注入 NetworkDataSource/TaskDao/`@DefaultDispatcher`/`@ApplicationScope`（`:44-49`）——调度器与 scope 全经 Hilt 注入，测试可换。

**TasksViewModel（SavedStateHandle + combine）**：过滤状态存 `savedStateHandle.getStateFlow(...)`（`TasksViewModel.kt:63-64`，键 `:189`），进程死亡可恢复；四条流 combine 成单一 `TasksUiState`（`:76-95`），数据流失败被 catch 翻成 `Async.Error`（`:74`）；`Async<T>`（`Async.kt:22-28`）是全仓统一三态装载器。

**TodoNavigation（常量表）**：四路由名/参数键/带参模式串分列 `TodoNavigation.kt:32/:42/:51`——路由拼写集中成纯常量，UI 与抽屉共用同一词汇表；`TodoNavigationActions`（`:61`）封装四个强类型导航回调，以 popUpTo+saveState+restoreState（`:70-75`）防栈膨胀。

**数据源**：TaskDao 11 方法（`TaskDao.kt:28-109`，观察型 Flow、操作型 suspend）；ToDoDatabase 单表 v1（`ToDoDatabase.kt:27`）；假远端内存态+Mutex，读写 delay 2000ms 模拟网络（`TaskNetworkDataSource.kt:52`）。

## 6. 测试体系与质量工程

**shared-test 基建**：`CustomTestRunner` 换 `HiltTestApplication`（`CustomTestRunner.kt:24-28`）；`MainCoroutineRule` 换主调度器（`MainCoroutineRule.kt:41-48`）；`FakeTaskRepository` 实现 13 接口方法、可注入异常；`RepositoryTestModule.kt:28-31`/`DatabaseTestModule.kt:30-32` 用 `@TestInstallIn` 顶替生产绑定，库换 `inMemoryDatabaseBuilder`（`:40`）。

**三层测试（@Test 实测）**：JVM 单测六件 46 用例（TasksViewModelTest 10、DefaultTaskRepositoryTest 16、其余四件 20）；仪器七件 38 用例（TasksScreenTest 12、TasksTest/TaskDaoTest 各 8、AppNavigationTest 5、其余 5）。VM 注入 Fake 即无库无网跑通——接口隔离红利。

**CI**：push/PR 触发，API 29 模拟器跑 `:app:connectedCheck`（`.github/workflows/build_test.yaml:46`），30 分钟超时（`:15`）。

## 7. 设计决策与演进痕迹（勘误清单）

1. **三模型 + @JvmName**：三模型各守一层（语义见 `ModelMappingExt.kt:24-34` KDoc）；类型擦除下同名 List 扩展需 `@JvmName`，共 4 处（`:58/:69/:85/:91`）。
2. **WhileUiSubscribed 5 秒**（`CoroutinesUtils.kt:21`）：UI 停止观察后上游保活 5 秒扛旋转等变更，超时停上游留缓存。
3. **@Preview 复制粘贴 bug（实证）**：`TaskDetailScreen.kt:168` 的 `EditTaskContentTaskCompletedPreview` 名字承诺"已完成"，`:178` 却仍是 `isCompleted = false`，与 `:148` 首个 Preview 完全相同——预览里勾选框永远不打勾。
4. **View 时代化石**：`SimpleCountingIdlingResource.kt:32`（Espresso 计数器）全仓零引用；mockito-extensions 下 MockMaker 文件在全仓无 Mockito 依赖下属死配置。
5. **死资源**：drawable 17 文件中 11 个零引用（ic_add/ic_done/ic_edit/ic_menu/ic_statistics 两尺寸/ic_assignment_turned_in_24dp/drawer_item_color/两个 touch_feedback/trash_icon.png）；仍被 Compose 引用的仅 ic_check_circle_96dp/ic_verified_user_96dp/ic_filter_list/ic_list/ic_statistics 五 xml 与 logo_no_fill.png（`TasksViewModel.kt:170`）。
6. **数字口径校正**：strings.xml 实测 45 条（含空标签 `no_data_description`，`strings.xml:66`），非部分资料的 42。

## 8. 新人上手路线

四步由外向内：

1. **入口链**：`TodoActivity.kt:31-38` → `TodoNavGraph.kt:60-113`（四目的地）→ `TodoNavigation.kt`（路由常量）。
2. **主屏全链**：`TasksScreen.kt:68`（hiltViewModel）→ `TasksViewModel.kt:63-100`（SavedStateHandle 流+两级 combine+stateIn）→ `Async.kt` 三态驱动三种 UI。
3. **数据层**：`TaskRepository.kt`（契约）→ `DefaultTaskRepository.kt`（先库后网/refresh/静默推送）→ `ModelMappingExt.kt` → `DataModules.kt`/`CoroutinesModule.kt:44-59`（Hilt）。
4. **测试验证**：`TasksViewModelTest` 看 Fake 替换真实现 → `DefaultTaskRepositoryTest` 反推写路径契约 → 跑 connectedCheck 对照 CI。

带三问读效率最高：为什么 Repository 要有接口？为什么三套模型？为什么 UI 状态只经单一 StateFlow 下发？答案即本仓全部教学意图。
