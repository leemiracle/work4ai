# Sunflower 新人上手指南（ONBOARDING）

> 仓：android/sunflower @2a357a31 · 图谱：233 节点 / 381 边 / 14 层 / 16 步 tour
> 定位：Google 官方 Jetpack 架构示范园——一个园艺 App 演示 Compose + Room + WorkManager + Retrofit/Paging 3 + Hilt 如何协作。

---

## 1. 这个仓是什么

Sunflower 是 android 组织下的官方示例工程：展示"一个现代 Android App 长什么样"。它模拟园艺爱好者的两个核心场景——管理"我的花园"（已种植的植物）与浏览植物目录（按 USDA 生长区过滤），外加一个 Unsplash 图库画廊。仓的价值不在业务，而在**每个技术点都是官方推荐姿势的活样本**：单 Activity + Compose 导航、Room 关系投影、WorkManager 种子注入、Paging 3 分页、Hilt 模块化注入、macrobenchmark 性能工程。docs/MigrationJourney.md 记录了它从 View 体系逐步迁移到 Compose 的全过程——这解释了仓里为何还残留一个 View 布局文件（见第 5 节）。

README 一句话自述："a gardening app illustrating Android development best practices"。

## 2. 技术栈全景

- **UI**：Jetpack Compose + Material 3（`ui/Theme.kt` 浅深双主题、`Type.kt:23-51` 六档 Typography），HorizontalPager 做页签横滑。
- **数据**：Room（`data/AppDatabase.kt:36` `@Database version=1`，实体 Plant + GardenPlanting）。
- **后台**：WorkManager（`workers/SeedDatabaseWorker.kt`，CoroutineWorker + Gson 流式解析）。
- **网络**：Retrofit + Moshi（`api/UnsplashService.kt:43` BASE_URL 指向 api.unsplash.com）+ Paging 3（`data/UnsplashPagingSource.kt`）。
- **注入**：Hilt（`MainApplication.kt:23` `@HiltAndroidApp`；`di/` 两模块）。
- **图片**：Glide Compose（`PlantDetailView.kt` 的 PlantImage）。
- **性能**：独立 `:macrobenchmark` 模块 + `baseline-prof.txt`（9133 行 Hotspot Profile 规则）。
- **构建**：Gradle 版本目录 `gradle/libs.versions.toml` 集中全部依赖坐标；Kotlin DSL。

## 3. 目录地图（10 分钟建立空间感）

```
app/src/main/java/com/google/samples/apps/sunflower/
├── GardenActivity.kt      # 唯一 Activity，42 行
├── MainApplication.kt     # Hilt + WorkManager 配置
├── api/                   # UnsplashService（Retrofit 接口）
├── compose/               # 全部 Compose UI
│   ├── SunflowerApp.kt    # NavHost 三路由
│   ├── Screen.kt          # 路由 sealed class
│   ├── home|garden|plantlist|plantdetail|gallery/  # 五屏
│   └── utils/ Dimens/Modifiers
├── data/                  # Room + Paging + 仓库（15 文件）
├── di/                    # DatabaseModule / NetworkModule
├── ui/                    # M3 主题四件套
├── utilities/             # Constants / GrowZoneUtil
├── viewmodels/            # 5 个 ViewModel
└── workers/               # SeedDatabaseWorker
```

测试在 `app/src/test`（unit，5 个）与 `app/src/androidTest`（instrumentation，13 个）。性能在 `macrobenchmark/` 模块。

## 4. 启动链路：从进程到首页

1. **进程创建**：`MainApplication.kt:21` 的 `@HiltAndroidApp` 生成 Hilt 容器；它同时实现 `Configuration.Provider`（`MainApplication.kt:24-28`），给 WorkManager 提供按需初始化配置——DEBUG 构建打 DEBUG 日志、Release 只打 ERROR，这是 WorkManager 2.4+ 的推荐接法。
2. **唯一 Activity**：`GardenActivity.kt:27` 标 `@AndroidEntryPoint`；`onCreate` 里 `GardenActivity.kt:34` `enableEdgeToEdge()` 后 `setContent` 挂 Compose 树。
3. **导航图**：`compose/Screen.kt:23` sealed class 定义三条路由——`Home("home")`、`PlantDetail("plantDetail/{plantId}")`（`Screen.kt:29-35` 带 navArguments 与 `createRoute` 工厂）、`Gallery("gallery/{plantName}")`。`SunflowerApp.kt:47` 的 `NavHost` 把路由映射到屏幕 composable。
4. **首页**：`HomeScreen.kt:60-66` `SunflowerPage` 枚举绑定 MY_GARDEN/PLANT_LIST 两页的标题与图标资源；`HomeScreen.kt:131` `HorizontalPager` + `TabRow` 支持横滑与点选切换。

分享与外跳是平台互操作点：`SunflowerApp.kt:96-103` `createShareIntent` 用 ShareCompat.IntentBuilder 发文本；画廊照片点击走 `Intent(ACTION_VIEW)` 打开作者署名页。

## 5. 两条核心数据链路

**链路 A：本地种子注入（首次启动）**
`AppDatabase.kt:59-64`——Room `onCreate` 回调里用 `OneTimeWorkRequestBuilder<SeedDatabaseWorker>()` 入队 Worker，通过 `workDataOf(KEY_FILENAME to PLANT_DATA_FILENAME)` 传文件名。`SeedDatabaseWorker.kt:35` `doWork` 切到 `Dispatchers.IO`，`:40-42` 用 Gson `JsonReader` 流式解析 assets/plants.json（12 株植物），`:45` `plantDao().upsertAll()` 幂等入库。**为什么绕 WorkManager？** 因为 Room 回调运行在 SQLite 线程，直接写库会死锁——用 Worker 把"建库后灌初始数据"解耦到受管后台线程，这是官方钦点的教学案例。Constants.kt:22-23 的 `DATABASE_NAME`/`PLANT_DATA_FILENAME` 是这条链的常量。

**链路 B：网络分页（画廊）**
`api/UnsplashService.kt:35` `searchPhotos` 挂起函数，`:39` `@Query("client_id")` 默认值取 `BuildConfig.UNSPLASH_ACCESS_KEY`——该字段由 `app/build.gradle.kts:38` 的 `buildConfigField` 注入，源头是 `app/build.gradle.kts:165-167` 的 `getUnsplashAccess()`（读 gradle property `unsplash_access_key`）。缺省时是字面量 `"null"`，`PlantDetailViewModel.kt:69` `hasValidUnsplashKey()` 据此隐藏画廊入口。分页核心 `data/UnsplashPagingSource.kt:23` 起始页 1、`:38` `nextKey` 由 `response.totalPages` 截断、`:45` `getRefreshKey` 用 anchorPosition 对齐刷新；`UnsplashRepository.kt:29-32` 用 `Pager(PagingConfig).flow` 包装；`GalleryViewModel.kt:40-54` 消费 `cachedIn(viewModelScope)` 流。

## 6. UI 架构的三个看点

**看点多合一手写折叠工具栏**：Material3 早期没有 CollapsingToolbarLayout 等价物。`PlantDetailScroller.kt:30` `PlantDetailsScroller` 用 `onGloballyPositioned` 测量、`:56` `ToolbarState{HIDDEN,SHOWN}` 状态机驱动标题淡入淡出，配 `compose/Modifiers.kt` 的 `VisibleModifier` 条件显隐。这是"Compose 如何补齐成熟 View 组件"的最佳教材。

**看点二 Compose/View 混合活化石**：`PlantDetailView.kt:550-551` 注释直言 "This remains using AndroidViewBinding because this feature is not in Compose yet"——植物描述区用 `AndroidViewBinding(ItemPlantDescriptionBinding::inflate)` 嵌入 View 时代布局 `res/layout/item_plant_description.xml`（Spanned HTML 文本渲染）。MigrationJourney 的一站。

**看点三响应式过滤**：`PlantListViewModel.kt:41-45` `growZone: MutableStateFlow<Int>` 经 `flatMapLatest` 切换 DAO 查询流——切区时自动取消旧查询。过滤按钮只在列表页显示（`HomeScreen.kt:178-181` 按 `pagerState.currentPage` 条件渲染），点击调 `updateData()`。

## 7. Room 细节与 i18n

- **关系投影**：`GardenPlantingDao.kt:41-43` `getPlantedGardens()` 标 `@Transaction` 返回 `Flow<List<PlantAndGardenPlantings>>`——一次查询拿"植物+其种植记录"嵌套结构，避免 N+1。
- **DAO 全响应式**：`PlantDao.kt:30/33/36` 返回 `Flow`，GardenPlantingDao:32 返回 `Flow`，`:39` `upsertAll` 是 suspend。
- **仓库层**：`GardenPlantingRepository.kt:27-37` 的 `createGardenForPlanting/removeGardenPlanting` 是 suspend 函数收敛写操作。
- **i18n**：14 个 `values-*` 目录（bn→zh-rTW）；复数资源范本在 `app/src/main/res/values/strings.xml:39-46`（watering_needs_suffix/watering_next），消费侧 `PlantDetailView.kt:524-525` `pluralStringResource`。

## 8. 上手建议与三个坑

1. **跑起来要 key**：画廊功能需在 `gradle.properties` 配 `unsplash_access_key=<你的 Unsplash key>`，否则 App 不崩、画廊入口静默消失（hasValidUnsplashKey 判 "null"）。新人最常以为"功能坏了"。
2. **测试类名是烟雾弹**：`androidTest/worker/SeedDatabaseWorkerTest.kt` 文件名与内部类名不一致（内部实为 RefreshMainDataWorkTest，工人源码核实），按文件名 grep 会扑空。
3. **CI 的注释任务**：`.github/workflows/android.yml` 的 macOS 模拟器 instrumentation 任务整段被注释保留——这是历史包袱的诚实呈现，别以为 instrumentation 在 CI 里跑着；它只在本地跑。

上手顺序建议：README → 本文档第 4 节启动链 → 跟图谱 tour T05-T07 走三屏 → 钻第 5 节两条数据链 → 有余力再看 macrobenchmark（T14）。

---

*锚共 30+ 处，全部源码核实（2026-11-13，commit 2a357a31）。*
