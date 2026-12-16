# explain-03 · Hilt 依赖注入链

## 一、角色定位

`di/` 两个文件加 `shared-test` 模块构成全仓装配线：屏幕不 new 对象、Repository 不知道 Room 从哪来、测试不碰生产代码就能整体换芯。Hilt 承担三件事——对象图组装（谁依赖谁）、生命周期托管（@Singleton）、多态绑定（接口→实现）。理解这条链，就理解了"为什么删掉任何 `@Binds` 全仓编译报错"的骨架。

## 二、内部结构

**三级注解入口**。应用级：`TodoApplication.kt:28` 的 `@HiltAndroidApp` 触发依赖图生成（onCreate 顺带种 Timber，L33）；入口级：`TodoActivity.kt:28` 的 `@AndroidEntryPoint`；ViewModel 级：`TasksViewModel.kt:57` 的 `@HiltViewModel` + `@Inject constructor`，屏幕侧 `hiltViewModel()` 按导航返回栈取实例。

**CoroutinesModule（di/CoroutinesModule.kt:44）**：一个 object 配三个 `@Qualifier`——`IoDispatcher`（L30-32）、`DefaultDispatcher`（L34-36）、`ApplicationScope`（L38-40），各自 `@Provides`：前两者指向 `Dispatchers.IO`/`Default`（L46-52），`ApplicationScope` 是 `CoroutineScope(SupervisorJob() + dispatcher)` 且注入 `@DefaultDispatcher`（L54-59）。限定符让"同一类型多实现"共存一张图。

**DataModules 三件套（di/DataModules.kt）**：`RepositoryModule` 用 `@Binds` 把 `DefaultTaskRepository` 绑到 `TaskRepository` 接口（L35-42）；`DataSourceModule` 同法绑 `TaskNetworkDataSource`→`NetworkDataSource`（L44-51）；`DatabaseModule` 用 `@Provides` 造 Room（`"Tasks.db"`，L59-65）+ `database.taskDao()`（L67-68）。@Binds（接口转实现，零新对象）与 @Provides（真构造）分工一目了然。

## 三、外部连接

**消费端 DefaultTaskRepository（data/DefaultTaskRepository.kt:44-48）**：构造函数收四依赖——`NetworkDataSource`、`TaskDao`、`@DefaultDispatcher dispatcher`、`@ApplicationScope scope`。调度器用在计算密集点：UUID 生成（L54 `withContext(dispatcher)`）与批量模型映射（L81、L158、L177）；scope 专供 fire-and-forget 的 `saveTasksToNetwork()`——`scope.launch`（L174）发完即返，`catch (e: Exception)` 静默吞错（L181）。**用 SupervisorJob 的动机正在此**：普通 Job 一个子协程失败会取消整个 scope，后台同步失败不该拖垮其余写网任务。

**测试侧整体换芯**：`CustomTestRunner`（shared-test/.../CustomTestRunner.kt:24-27）重写 `newApplication` 换 `HiltTestApplication`，经 `app/build.gradle.kts:36` 挂到全部 instrumented 测试。两个 `@TestInstallIn` 模块在 classpath 上自动生效：`DatabaseTestModule` 顶替 `DatabaseModule`（shared-test/.../di/DatabaseTestModule.kt:30-32），换 `inMemoryDatabaseBuilder` + `allowMainThreadQueries()`（L40-41）——测试库不落盘；`RepositoryTestModule` 顶替 `RepositoryModule`（shared-test/.../di/RepositoryTestModule.kt:28-30），`TaskRepository` 直接给 `FakeTaskRepository()`（L36-37）。

## 四、数据流

以"打开 App→列表显示"走完整链：`TodoApplication` 启动生成 SingletonComponent → `DatabaseModule` 建 Room → `provideTaskDao` 取 DAO → `RepositoryModule` 的 `@Binds` 让 `DefaultTaskRepository` 成为唯一实现 → 进列表页时 `hiltViewModel()` 触发 `TasksViewModel` 构造，Hilt 递归注入 Repository 与 SavedStateHandle → ViewModel 调 `getTasksStream()` 拿 Room Flow。

instrumented 测试同链路走分叉：`TasksScreenTest.kt:52` 标 `@HiltAndroidTest`，`HiltAndroidRule`（L57）+ `hiltRule.inject()`（L68）后，L63 `@Inject lateinit var repository` 拿到的是 Fake——屏幕测试全程不碰 Room/网络。纯单元测试不用 Hilt：`TasksViewModelTest.kt:65` 手动 `TasksViewModel(FakeTaskRepository(), SavedStateHandle())`——构造函数注入的红利：无 DI 容器也能拼装。

## 五、设计决策

- **@Binds vs @Provides 分工**：绑接口用 @Binds（编译期直连），造实例用 @Provides。
- **调度器走注入而非硬编码**：换测试可替换；`MainCoroutineRule`（shared-test/.../MainCoroutineRule.kt:35-51）用 `Dispatchers.setMain(UnconfinedTestDispatcher())` 从 Main 侧切入，与注入侧互补。
- **@TestInstallIn 顶整模块**：生产/测试切换只动 shared-test，`app` 零改动。
- **DatabaseTestModule 顶掉 DatabaseModule 连带顶掉 provideTaskDao**：TaskDao 从测试图消失——当前无测试注入 TaskDao（TaskDaoTest 自建 inMemory），成立但脆弱。

**勘误（与任务书冲突，以源码为准）**：任务书称有"IoDispatcher 使用点"，实际全仓 grep 仅定义（di/CoroutinesModule.kt:32）与 @Provides（L47）两处，**零注入消费者**；`DefaultTaskRepository` 注入的是 `@DefaultDispatcher`（DefaultTaskRepository.kt:47）。IoDispatcher 是"备而不用"的限定符，勿说"Repository 跑在 IO 线程池"。

## 六、新人提示

1. 读 Hilt 代码顺序：三级入口 → di/ 绑定 → 消费端构造函数，比从屏幕正向读快。
2. `shared-test` 是独立 Gradle 模块而非 androidTest 源集，CustomTestRunner/Fake/TestModule 供 unit 与 androidTest 共用（app/build.gradle.kts:179/193 两处依赖）。
3. 同类型多实现必须加 @Qualifier，否则编译期 duplicate binding——三个调度器注解就是模板。
4. instrumented 测试已换内存库，落盘 `Tasks.db` 只有生产 App 会写。
5. 新增 `scope.launch` 的方法，异常处理对齐 L181 静默策略或显式暴露错误流，别一半静默一半抛。
