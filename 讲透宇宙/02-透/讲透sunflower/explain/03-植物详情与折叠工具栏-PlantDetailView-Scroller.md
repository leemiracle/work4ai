# 03 · 植物详情与手写折叠工具栏：PlantDetailView.kt + PlantDetailScroller.kt

## 角色定位
这是全仓最复杂的 UI：`PlantDetailView.kt`（约 570 行）承载植物详情页——大图、FAB 种植按钮、浇水信息、HTML 描述与画廊入口；`PlantDetailScroller.kt`（约 200 行）是配套的手写折叠工具栏状态机。Material3 早期缺 CollapsingToolbarLayout 等价物，官方选择手写一套 `rememberPlantDetailsScrollerState` 教你"Compose 如何补齐成熟 View 组件"——这两个文件就是那堂课。

## 内部结构
PlantDetailView 三层：`PlantDetailsScreen`（`:112-146`）聚合三路状态——`plant`（LiveData `observeAsState`，`:119`）、`isPlanted`（Flow `collectAsStateWithLifecycle`，`:120`）、`showSnackbar`（`:121`），nonnull 判断后才渲染；`PlantDetails`（`:148+`，标 `@VisibleForTesting` 供 UI 测试直进）持 ConstraintLayout 布局与 scroller 状态；子组件 PlantImage（Glide Compose 加载 + RequestListener 监听完成）、PlantInformation（名称/浇水/描述）、FAB。回调收敛进 `PlantDetailsCallbacks` data class（`:105-110`：onFabClick/onBackClick/onShareClick/onGalleryClick 四个 lambda 打包），注释明言"避免多 Composable 传参时命名混淆"。Scroller 侧：`PlantDetailsScroller` data class（`PlantDetailScroller.kt:30`）持 `maxOffset` 与 `toolbarTransitionState: MutableTransitionState<ToolbarState>`（`:34`）；`getToolbarState(density)`（`:36-47`）按偏移阈值切 `ToolbarState.SHOWN/HIDDEN`（枚举在 `:56`）。

## 外部连接
上承 `SunflowerApp.kt:59-76` NavHost 的 plantDetail 路由（onBackClick/onShareClick/onGalleryClick 三回调注入）。数据依赖 `PlantDetailViewModel`——`plant` LiveData 来自 `PlantDao.getPlant(plantId)`，`isPlanted` Flow 来自 `GardenPlantingDao.isPlanted`，`addPlantToGarden()` → `GardenPlantingRepository.createGardenPlanting`（suspend）。`:133` `hasValidUnsplashKey()` 直连 `PlantDetailViewModel.kt:69` 的 `BuildConfig.UNSPLASH_ACCESS_KEY != "null"` 判断。资源侧两处特殊：`:524-525` `pluralStringResource(R.plurals.watering_needs_suffix, wateringInterval, ...)` 消费复数资源；`:550-551` `AndroidViewBinding(ItemPlantDescriptionBinding::inflate)` 嵌入 View 布局 item_plant_description.xml 渲染 Spanned HTML——注释直言 "This remains using AndroidViewBinding because this feature is not in Compose yet"，MigrationJourney 的混合迁移遗产。

## 数据流
滚动流是精髓：PlantDetails 记 `rememberScrollState`（`:159`），内容 `onGloballyPositioned` 上报名字位置 → scrollerState 累计 offset → `getToolbarState` 过阈值 → `toolbarTransitionState` 驱动 TopAppBar 与标题的 `animateContentSize` 淡入淡出；同时 imageHeight 随偏移收缩、FAB 以 `contentAlpha()`（`:251`）联动透明度。种植流：FAB onClick → callbacks.onFabClick → ViewModel.addPlantToGarden → 仓库 suspend 写 Room → `isPlanted` Flow 自动回推 → FAB 变"已种植"态（`:238` `if (!isPlanted)` 分支）+ Snackbar 经 `TextSnackbarContainer`（`:125-129`）弹出。

## 设计决策
1. **手写 scroller 而非等 M3**：当时（2023）M3 尚无折叠工具栏，官方用 60 行状态机示范 nestedScroll 之外的另一条路——测量驱动而非滚动劫持。
2. **LiveData 与 Flow 混用**：plant/showSnackbar 走 LiveData（observeAsState），isPlanted 走 Flow（collectAsStateWithLifecycle）——同一屏两套响应式并存，是迁移期 App 的真实样貌，也提醒新人：新代码选 Flow。
3. **@VisibleForTesting 敞开内部**：让 `PlantDetailComposeTest` 绕过 ViewModel 直接测 `PlantDetails` 纯函数层。
4. **AndroidViewBinding 保留一段 View**：HTML 富文本（img 标签内联图）当时 Compose 无等价物，官方示范"不硬迁，先互操作"。

## 新人提示
读这两个文件先抓 `PlantDetailsCallbacks` 与 `toolbarTransitionState` 两个聚合点，再顺事件流走。FAB 点击后 Snackbar 与按钮态的联动全部依赖 Room Flow 自动回推——没有手动 setState，改逻辑时别画蛇添足。复数资源改文案要动 14 个语言目录的 watering_needs_suffix；`plant_details_grow_zone_number` 同理。UI 测试抄 PlantDetailComposeTest 的姿势：直接调 `PlantDetails` 传 mock callbacks，不必构造 ViewModel。
