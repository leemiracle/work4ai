# Now in Android（NIA）Onboarding

> 基线 commit `2982e63c`（2026-11-20）· 896 节点/2056 边 · 35 模块。锚为 basename:line（仓内唯一）。

## ① 仓库定位与一句话

**Google 官方现代 Android 参考应用——把 Compose、Hilt、offline-first、convention plugin、baseline profile 等最佳实践全塞进一个可安装的新闻 app，活的「现代 Android 百科全书」**。docs/ArchitectureLearningJourney.md 是官方架构叙事一手材料。AGENTS.md 是 agent 指令文件，但写 "Jetpack Navigation 2" 已滞后（见④）。根骨架：`settings.gradle.kts:18` includeBuild("build-logic")，`settings.gradle.kts:48-83` include 全部 35 模块。

## ② 顶层架构地图：35 模块

依赖单向：**app 壳 → feature（api/impl）→ core（ui/domain/model/navigation）→ data 底座（database/datastore/network）→ sync**。

- **app 壳**：唯一可安装模块。MainActivity `@AndroidEntryPoint`（`MainActivity.kt:65`）；NiaApp 按 WindowAdaptiveInfo 自适应（`NiaApp.kt:90`）+NavDisplay 渲染导航栈（`NiaApp.kt:268`）；顶层三目的地 TopLevelNavItem（FOR_YOU/BOOKMARKS/INTERESTS，`TopLevelNavItem.kt:48-62`）。
- **feature 六族**：foryou/interests/topic/search/bookmarks/settings，前五个均 api+impl 双模块。
- **core**：model/common/navigation/ui/domain/designsystem/data/database/datastore 族/network/analytics/notifications/testing。
- **外围**：sync、benchmarks、lint、app-nia-catalog、build-logic（included build 不占 include 数）。demo/prod 两 flavor：demo 读打包 JSON 可离线跑，prod 连真后端。

## ③ 核心数据流：ForYou 一轮

UDF 范本：ViewModel 暴露 StateFlow，Screen 纯渲染，事件上抛。

1. **组流**：`shouldShowOnboarding = userData.map { !it.shouldHideOnboarding }`（`ForYouViewModel.kt:58-59`）；深链新闻走 savedStateHandle StateFlow+flatMapLatest；`feedState = observeAllForFollowedTopics().map(Success)`（`ForYouViewModel.kt:90-97`）；onboarding 态 combine 两源；全 stateIn(WhileSubscribed(5_000))。
2. **事件**：onDeepLinkOpened 消费深链+埋点+标已读（`ForYouViewModel.kt:134-145`）；NavKey 经 @AssistedFactory 注入（`ForYouViewModel.kt:153-158`）——Navigation 3 的 key 参数化 ViewModel 范式。
3. **仓库双源合并**：CompositeUserNewsResourceRepository 把新闻流×用户数据流 mapToUserNewsResources 合并（`CompositeUserNewsResourceRepository.kt:33`/`CompositeUserNewsResourceRepository.kt:46`）；@Binds 装配（`UserNewsResourceRepositoryModule.kt:29-32`）——绑的是 Composite 非 OfflineFirst（勘误钉版）。
4. **持久化**：新闻/话题读 Room 流式查询（`OfflineFirstNewsRepository.kt:56-64`，PopulatedNewsResource::asExternalModel 映射）；偏好读 DataStore（`NiaPreferencesDataSource.kt:32`）；ForYouScreen.kt（606 行 LazyColumn）是渲染终点。

## ④ 关键机制深潜

**offline-first**：读只认本地库，网络仅作同步输入。骨架 SyncUtilities.kt：Synchronizer 管版本账本（`SyncUtilities.kt:28-31`）、Syncable 定义 syncWith、changeListSync 泛型算法（`SyncUtilities.kt:79-104`，注释自比 git fetch/pull/HEAD）。OfflineFirstNewsRepository.syncWith 首同步历史新闻全标已读、按 SYNC_BATCH_SIZE=40 分批拉（`OfflineFirstNewsRepository.kt:42`/`OfflineFirstNewsRepository.kt:66`）；OfflineFirstUserDataRepository 以 DataStore 为唯一真源转发偏好写。

**Navigation 3**（勘误：`AGENTS.md:14` 仍写 "Navigation 2"，源码 import 全为 androidx.navigation3.runtime，以源码为准）：状态内核 NavigationState 持 topLevelStack+每顶层子栈（`NavigationState.kt:70-88`）；Navigator.navigate 三分派——当前顶层清子栈/其他顶层切栈/否则压子栈（`Navigator.kt:33-39`），goBack 带 startKey 保护（`Navigator.kt:44-53`）。注册体系：api 定义 @Serializable NavKey（`ForYouNavKey.kt:22-25`，linkedNewsResourceId 即深链参数），impl 以 EntryProviderScope 扩展注册（`ForYouEntryProvider.kt:28-35`）。

**Hilt 双源集**：demo/prod 各放一个同 FQN 的 FlavoredNetworkModule（`FlavoredNetworkModule.kt:26-30` 两份，@Module+@Binds），变体互斥编译——契约不动换实现：Demo 读 assets（`DemoNiaNetworkDataSource.kt:39`）或 Retrofit（`RetrofitNiaNetwork.kt:74`）。同构模式亦用于 SyncModule/Analytics/Notifications。JvmUnitTestDemoAssetManager 故意无 package 以便 Class.getResource（`JvmUnitTestDemoAssetManager.kt:24`）。

**api/impl 双模块**：api 只放 NavKey 契约，impl 装屏幕与 ViewModel，feature 互依只打薄 api（`feature/foryou/impl/build.gradle.kts:30-33`，foryou 依赖面最宽）。

## ⑤ 构建体系

- **convention plugin 16 家族**：build-logic 以 gradlePlugin{} 注册 16 个 `nowinandroid.*` 插件（`build-logic/convention/build.gradle.kts:62` 起：application/library/compose/flavors/jacoco/firebase/hilt/room/test/lint/feature-api/feature-impl/jvm 等）。KotlinAndroid 统一 compileSdk=37（`KotlinAndroid.kt:38`）+minSdk=24。Graph.kt 是 README 模块图生成器，作者自注非最优（递归收集、配置期执行，`Graph.kt:44`）；Spotless 版权头（`Spotless.kt:40`）。
- **typesafe accessors**：`settings.gradle.kts:47` 开启后依赖写 `projects.core.ui` 而非字符串，改名编译期报错；`app/build.gradle.kts:19-24` 叠 8 个插件+29 处 projects.*。BACKEND_URL 从 local.properties 注入 BuildConfig（`core/network/build.gradle.kts:52-65`）。

## ⑥ 数据层演化

- **Room 14 版**：@Database version=14（`NiaDatabase.kt:45`），AutoMigration 1→14 全链（`NiaDatabase.kt:47-58`）；三个带 spec 手工迁移：Schema2to3 RenameColumn（`DatabaseMigrations.kt:33-38`）、Schema10to11 删 episodes 两表（`DatabaseMigrations.kt:44-52`）、Schema11to12 删多对多表（`DatabaseMigrations.kt:54-62`）。schemas/ 的 1-14.json 是 exportSchema 迁移测试基线——「数据库即版本化契约」活教材。
- **proto 三代史**：reserved 2（`user_preferences.proto:26`）+ deprecated_int_followed_topic_ids（`user_preferences.proto:27`）记录 int→string ID 迁移，字段 8/12 是迁移标志位；proto3 无 Set 用 map<string,bool> 模拟（`user_preferences.proto:38-43`）；should_hide_onboarding（`user_preferences.proto:48`）。ChangeListVersions 同步游标也存此。
- demo 资产 news.json 4580 行。

## ⑦ 质量体系

- **调度器测试件**：TestDispatchersModule @TestInstallIn replaces 生产 DispatchersModule，IO/Default 全指 TestDispatcher（`TestDispatchersModule.kt:31-38`）；NiaTestRunner 换装 HiltTestApplication（`NiaTestRunner.kt:29`）；MainDispatcherRule。
- **自研 lint**：NiaIssueRegistry（`NiaIssueRegistry.kt:24-29`）；DesignSystemDetector 拦 Material 原生件映射 Nia* 等价物（"Button"→"NiaButton"，`DesignSystemDetector.kt:79`）——设计系统机械守卫。
- **性能**：StartupBaselineProfile includeInStartupProfile=true（`StartupBaselineProfile.kt:30-36`）；ScrollForYouFeedBenchmark 覆盖滚动；Utils.kt flingElementDownUp 带 1/5 边距防系统手势。
- **截图与目录**：captureMultiTheme 跑明暗×动态色×字缩放矩阵（core/screenshot-testing）；Catalog.kt 373 行组件实机预览（`Catalog.kt:60`，`app-nia-catalog/build.gradle.kts:47` 钉死 demo 维度）。Theme.kt 四套 ColorScheme（`Theme.kt:39-135`），NiaTheme 三分支含动态色（`Theme.kt:193-207`）。
- **同步可观测**：SyncWorker @HiltWorker 并发同步 topics+news 按结果 retry/success（`SyncWorker.kt:66`），enqueueUniqueWork KEEP 防并发（`SyncInitializer.kt:27-36`）；SyncConstraints 要网络（`SyncWorkHelpers.kt:35-38`）；isSyncing 流给 UI 进度条（`WorkManagerSyncManager.kt:39`）；DelegatingWorker 反射路由（`DelegatingWorker.kt:60`）。

## ⑧ 新人上手路径（tour 16 步）与常见坑

**16 步**：T01 settings 全景→T02 app 壳→T03 Navigation 3→T04 ForYou UDF→T05 offline-first 仓库→T06 Room→T07 DataStore→T08 network 双源集→T09 sync→T10 designsystem→T11 feature api/impl→T12 build-logic→T13 typesafe accessors→T14 benchmarks→T15 lint+testing→T16 catalog 收官。建议 T01→T03→T04→T05 先打通主链。

**常见坑（勘误钉版）**：
1. **文档滞后**：AGENTS.md:14 写 "Navigation 2"，源码已是 Navigation 3；AGENT.md 与 AGENTS.md 逐字节相同（重复文件）。
2. **绑定误读**：UserNewsResourceRepository 绑 Composite 非 OfflineFirst 系——别按前缀猜家族。
3. **demo/prod 同 FQN**：FlavoredNetworkModule 等 Hilt Module 两源集各一份（互斥非重复定义）；测试默认 demo 读假数据，别误判网络层坏了。
4. **JvmUnitTestDemoAssetManager 无 package**：故意留根包，非坏味。
5. **TopLevelDestination 已不存在**：现名 TopLevelNavItem，对照旧博文注意改名。
6. **偏好只走 DataStore**：Room 只有新闻/话题/最近搜索，别往 Room 找用户偏好。
7. **Graph.kt 配置期执行**：每构建配置阶段递归跑（单项目 <1ms），勿盲目模仿到超大仓。
