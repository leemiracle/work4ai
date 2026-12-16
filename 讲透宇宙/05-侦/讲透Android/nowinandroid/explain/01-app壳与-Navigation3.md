# 01 · app 壳与 Navigation 3——单 Activity 时代的导航状态内核

## 一、角色定位

`app` 模块是 Now in Android 的"壳"：全应用只有一个 `MainActivity`（`app/src/main/kotlin/com/google/samples/apps/nowinandroid/MainActivity.kt:66`），页面全在它 `setContent` 之后的 Compose 树里，壳层管主题边到边、SplashScreen、深链冷启动与 `CompositionLocal` 注入。

导航本体拆两处：UI 骨架在 `ui/NiaApp.kt`（`NiaApp.kt:90`），**状态内核下沉到 `core/navigation`**（`NavigationState.kt:70`、`Navigator.kt:26`），零 UI 依赖可单测。

> **勘误钉版（文档滞后）**：仓内 `AGENTS.md:14` 写 "Navigation is handled by **Jetpack Navigation 2** for Compose"，但源码 19 个 Kotlin 文件共 35 处 `import androidx.navigation3.*`（`MainActivity.kt:35-37`、`NiaApp.kt:64-66` 的 `NavKey`/`entryProvider`/`NavDisplay`、`NavigationState.kt:26-32`）——上游已完成 2→3 迁移、AGENTS.md 未同步的实锤。**读导航代码一律以 import 为准**：Navigation 2 的 `NavController`/route 字符串已不存在，现在是 `NavKey` 类型安全 key 体系。

## 二、内部结构

### NavigationState：双层返回栈

NavigationState（`NavigationState.kt:70-89`）是**一层顶层栈 + 每顶层目标一个子栈**的双层结构：

- `topLevelStack: NavBackStack<NavKey>`（L72）——只装顶层 key（ForYou/Bookmarks/Interests，见 `TopLevelNavItem.kt:69-73`）；
- `subStacks: Map<NavKey, NavBackStack<NavKey>>`（L73）——每个顶层 key 独享子栈，即多返回栈（multiple back stacks）：Interests 里点进 Topic 再切 Bookmarks，回来子栈原样保留。

三个派生属性全用 `derivedStateOf`（L75 的 `currentTopLevelKey`、L86 的 `currentKey`、L88 的 `isAtTopLevel = currentSubStack.size == 1`）——**导航状态本身就是 Compose 状态**。

创建入口 `rememberNavigationState`（`NavigationState.kt:42-61`）为每个顶层 key 各 `rememberNavBackStack(firstKey)`（L48-52），底层是可保存的 `SnapshotStateList`，配置变更与进程死亡可恢复。深链也在这一层注入（L50 替换子栈首键）。

### Navigator：三分支事件解释器

`Navigator`（`Navigator.kt:26`）是纯 Kotlin 类，把导航事件翻译成栈操作。`navigate(key)` 三分支（`Navigator.kt:33-39`）：**当前**顶层 key → `clearSubStack()`（L85-89，`subList(1, size).clear()`，再点一次标签回子栈根）；**其他**顶层 key → `goToTopLevel`（L69-80，remove 后 add 保证在栈顶，startKey 特判整栈清空）；**其余** → `goToKey`（L58-64，压当前子栈，先 remove 再 add 去重置顶）。`goBack()` 三分支（L44-53）：子栈未到根先弹子栈；到根且是 startKey 抛错（L47-48）；否则弹顶层栈。

### NiaApp：自适应骨架与注册体系

`NiaApp.kt` 是组装现场。外层公共函数（`NiaApp.kt:90`）铺背景（渐变只在 ForYou 显示，L95-106）、注册离线 Snackbar（L113-120）、把 `SnackbarHostState` 塞进 `LocalSnackbarHostState`（L121）。内层 `internal` 版本（L142）是主体：

1. `Navigator` 组合内 `remember`（L161）；
2. `NiaNavigationSuiteScaffold`（L163-190）遍历 `TOP_LEVEL_NAV_ITEMS` 渲染导航项，`windowAdaptiveInfo`（L93）驱动自适应套件——窄窗底部栏/中窗侧栏/宽窗导航轨一个组件全包；
3. 顶层目标才有 TopAppBar（L224 `isAtTopLevel` 判定，找不到顶层项直接 `error`，L228）；搜索按钮 `navigator.navigate(SearchNavKey)`（L244）；
4. 导航渲染 L258-272：`rememberListDetailSceneStrategy<NavKey>()`（L258）注册 list-detail 策略，`entryProvider { forYouEntry(navigator); ... }`（L260-266）注册五个 feature 的 entry，`NavDisplay(entries = appState.navigationState.toEntries(entryProvider), onBack = { navigator.goBack() })`（L268-272）。

### xxxEntry：feature 的注册单元

每个 feature 一个 `xxxEntryProvider.kt`，ForYou 范例仅 8 行（`ForYouEntryProvider.kt:28-35`）：扩展 `EntryProviderScope<NavKey>`，`entry<ForYouNavKey> { key -> ForYouScreen(...) }` 绑定 key 类型到屏幕，ViewModel 用 `hiltViewModel<ForYouViewModel, ForYouViewModel.Factory> { it.create(key) }`（L32）按 key 参数化创建。**feature 只暴露 NavKey（api 模块）与 entry 函数（impl 模块）**——壳层 import 五个 entry（`NiaApp.kt:77-85`）即完成接线。

## 三、外部连接

- **core/navigation ← app**：`NiaAppState.kt:49-53` 调 `rememberNavigationState(startKey = ForYouNavKey(), topLevelKeys = TOP_LEVEL_NAV_ITEMS.keys, deepLinkKey)`；
- **feature × 5**：`NiaApp.kt:77-85` import 各 feature entry 与 NavKey；`TopLevelNavItem.kt:23-25` import 三个顶层 NavKey（api 模块产物）；
- **core/data**：`NiaAppState` 注入 `UserNewsResourceRepository` 派生未读徽标流（`NiaAppState.kt:93-105`），徽标是 `notificationDot()` 修饰符（`NiaApp.kt:282-299`，圆心按 indicator pill 64dp 硬算，L293-296）；
- **core/notifications**：`DEEP_LINK_URI_PATTERN` 与 `ForYouNavKey.serializer()` 组成顶层 `UriDeepLinkMatcher`（`MainActivity.kt:60-63`）；
- **core/analytics、core/ui**：`CompositionLocalProvider(LocalAnalyticsHelper provides ..., LocalTimeZone provides ...)`（`MainActivity.kt:163-166`）；导航埋点 `TrackDisposableJank`（`NiaAppState.kt:119-124`）。

## 四、数据流

冷启动深链：`intent.data` 有 URI 且 `savedInstanceState == null`（`MainActivity.kt:145-151`，重建不吃深链防旋转重复跳转）→ `forYouDeepLinkMatcher.match(...)?.key`（L147）产出 NavKey → `rememberNiaAppState`（L154-159）→ `rememberNavigationState` 设为 ForYou 子栈首键（`NavigationState.kt:50`）。

常驻流单向：`Navigator.navigate`（事件）→ 栈变更 → 派生属性失效 → `toEntries()`（`NavigationState.kt:94-113`）重算装饰后 entry 列表 → `NavDisplay` 重组。`toEntries` 给每条子栈挂两个装饰器（L99-102）：`rememberSaveableStateHolderNavEntryDecorator` 保 UI 状态、`rememberViewModelStoreNavEntryDecorator` 保 ViewModel——**返回栈的状态恢复不是免费的，是显式装饰出来的**，这是 Navigation 3 相对 NavHost 的差异点。

## 五、设计决策

1. **Navigation 3 而非 2（源码实证）**：`NavKey` 是 `@Serializable` 值对象，类型即路由；`NavDisplay` 只做渲染，栈管理在应用侧——可测性的代价是多返回栈必须自己搭，本仓用双层栈交付。
2. **状态内核下沉 core/navigation**：`NavigationState`/`Navigator` 零 UI 依赖，`NavigatorTest`/`NiaAppStateTest` 直接单测栈逻辑。
3. **entry 集中注册于壳**：feature 互不知晓，新增 feature = api 模块加 NavKey + impl 模块加 entry + 壳里一行——但 `NiaApp.kt:260-266` 是**编译期硬编码清单**，无自动发现。
4. **`remember` 键纪律**：`NiaAppState` 列全五依赖（`NiaAppState.kt:57-63`）；`rememberNavigationState` 用 `remember(startKey, topLevelKeys)`（`NavigationState.kt:54`）——键变整套重建，有意行为。
5. **已知问题就地绕**：`NiaApp.kt:248-256` 的 `consumeWindowInsets` 是 issuetracker 338478720 的 workaround，别当冗余删。

## 六、新人提示

- **入门顺序**：`TopLevelNavItem.kt` → `NavigationState.kt` → `Navigator.kt` → `NiaApp.kt` → 任一 `xxxEntryProvider.kt`。
- **加页面三步**：api 模块定义 `@Serializable` NavKey → impl 模块写 `xxxEntryProvider.kt` → `NiaApp.kt:260` 注册；进底部导航还要改 `TOP_LEVEL_NAV_ITEMS`。
- **回退速查**：同标签重点击=清子栈回根（`Navigator.kt:35`）；子栈深层返回=逐层弹（L46）；顶层间返回=回上一标签（L51）；ForYou 是 startKey，其子栈根再返回直接抛错（L48）。
- **AGENTS.md 的模块叙事以源码 import 为准**（Navigation 2 之误是已知文档代差）；`NiaApp.kt:87` 的 `import ... as settingsR` 是跨模块资源别名模式。
- 测试入口：`app/src/testDemo/.../NiaAppStateTest.kt`、`NiaAppScreenSizesScreenshotTests.kt`、`core/navigation` 的 `NavigatorTest.kt`——改栈逻辑先看这三处。
