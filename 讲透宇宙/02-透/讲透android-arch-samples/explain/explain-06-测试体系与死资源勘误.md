# explain-06 测试体系与死资源勘误

> android/architecture-samples（官方 todoapp，ee66e15）；锚点已复核。

## 一、角色定位

测试体系是官方示例的可信度锚点，分层与替身设计最值得照抄。本篇覆盖 `app/src/test` 六件 46 @Test、`app/src/androidTest` 七件 38 用例、`shared-test` 模块，并给出 8 条死资源/化石勘误——官方示例同样有化石层，照抄会连化石一起抄走。

## 二、内部结构（测试金字塔全景）

单测 46 例：TasksViewModelTest 10、DefaultTaskRepositoryTest 16、AddEditTaskViewModelTest 6、TaskDetailViewModelTest 7、StatisticsViewModelTest 3、StatisticsUtilsTest 4（纯函数）。仪器 38 例：TasksScreenTest 12（图谱 summary 曾误写 11，grep 实数 12）、AppNavigationTest 5、TaskDaoTest 8、TasksTest 8（Espresso 端到端，`TasksTest.kt:79` editTask）、AddEditTaskScreenTest 2、TaskDetailScreenTest 2、StatisticsScreenTest 1。

CI：`.github/workflows/build_test.yaml:15` timeout-minutes 30、`:18` api-level [29]、`:52` :app:connectedCheck。

## 三、外部连接（shared-test 与 Hilt 顶替）

shared-test 独立 module 双端复用：`app/build.gradle.kts:179` testImplementation、`:193` androidTestImplementation。仪器入口 `app/build.gradle.kts:36` 指向 CustomTestRunner，`CustomTestRunner.kt:26` 把 Application 换成 HiltTestApplication，`@HiltAndroidTest` 得以工作。

协程控制：`MainCoroutineRule.kt:42` 默认 UnconfinedTestDispatcher，`:47` Dispatchers.setMain 劫持 Main。生产图由两个 @TestInstallIn 顶替：`DatabaseTestModule.kt:32` replaces DatabaseModule（`:40` 内存 Room）；`RepositoryTestModule.kt:30` replaces RepositoryModule（`:37` 返回 FakeTaskRepository）。

## 四、数据流（一条 ViewModel 测试的旅程）

TasksViewModelTest：MainCoroutineRule 劫持 Main → 注入 FakeTaskRepository（LinkedHashMap 内存态，`FakeTaskRepository.kt:36`）→ addTasks 播种、setShouldThrowError（`FakeTaskRepository.kt:47`）注入故障 → getTasksStream → StateFlow 断言。三 Fake 故障语义不同：shouldThrowError="仓库层异常"；FakeTaskDao 的 observeAll/observeById 故意 `TODO("Not implemented")`（`FakeTaskDao.kt:73/:77`，Repository 只走挂起方法，用不到观察口）；FakeNetworkDataSource 以 `tasks = null` 表达"远端不可用"（`FakeNetworkDataSource.kt:22`，null 即抛）。

## 五、设计决策与化石勘误（本篇重点）

主线 fakes over mocks：全仓零 Mockito（build/catalog/测试三处 grep 零命中），但教学仓也积了化石：

1. **缓存架构化石**：DefaultTaskRepositoryTest 用例名 `:82` getTasks_repositoryCachesAfterFirstApiCall、`:117/:136` getTasks_WithDirtyCache_*、`:178/:193` completeTask_*UpdatesCache 描述已删除的内存缓存层。当前 `DefaultTaskRepository.kt:86-92` 直接 `localDataSource.observeAll().map`，全文件 grep "cache" 零命中；"caches" 实指 Room（单测=FakeTaskDao）兜底持久化。按用例名反推架构会出错。
2. **MockMaker 死配置**：`app/src/test/resources/mockito-extensions/org.mockito.plugins.MockMaker`（mock-maker-inline）无 Mockito 依赖，永不生效。
3. **IdlingResource 化石**：`SimpleCountingIdlingResource.kt`（util 包）View 时代 Espresso 配套，全仓零引用。
4. **drawable 17 文件 11 个零引用**（10 个 View 时代 xml + trash_icon.png）：drawer_item_color/ic_add/ic_assignment_turned_in_24dp/ic_done/ic_edit/ic_menu/ic_statistics_100dp/ic_statistics_24dp/list_completed_touch_feedback/touch_feedback。仍被消费 6 个：`TasksViewModel.kt:170-182` 三张空态图（logo_no_fill/ic_check_circle_96dp/ic_verified_user_96dp）、`TopAppBars.kt:86` ic_filter_list、`TodoDrawer.kt:89/:98` ic_list/ic_statistics。ic_statistics 同名前缀变体易误配，grep 须词边界。
5. **复制粘贴 Preview bug**：`TaskDetailScreen.kt:168-185` EditTaskContentTaskCompletedPreview 的 `:178` isCompleted=false 与首个 Preview（`:158`）除函数名外全同，"已完成预览"名不副实。
6. **Compose Preview 反模式**：`StatisticsScreen.kt:125-131` EmptyPreview 调真屏幕 `StatisticsScreen({})`（`:129`），默认参 `viewModel = hiltViewModel()`（`:47`）在 Preview 环境无 Hilt 图；正解是 `:111` 调纯 content 函数。
7. **TaskDao 从测试图消失**：DatabaseTestModule 顶替 DatabaseModule 时连带顶掉 provideTaskDao（生产版 `DataModules.kt:68`）。无人受伤只因 TaskDaoTest 自建内存库（`TaskDaoTest.kt:43`）不走 Hilt；一旦有测试 @Inject TaskDao 即暴露，当前成立但脆弱。
8. **TasksScreen 实有 5 个 @Preview**（`TasksScreen.kt:230/:280/:299/:312/:330`）。

## 六、新人提示

- 计数不信二手来源：grep -c @Test 30 秒定案（本篇 13 文件已现盘复核）。
- 用例名≠当前架构，先 grep 生产源码（勘误 1）。
- 新增测试三件套：`@get:Rule` mainCoroutineRule + FakeTaskRepository 播种 + runTest；仪器测试加 `@HiltAndroidTest`。
- 动 DatabaseTestModule 前想 TaskDao 顶替链（7）；删 drawable 前词边界 grep（4）——示例仓源码优先、锚点核实。
