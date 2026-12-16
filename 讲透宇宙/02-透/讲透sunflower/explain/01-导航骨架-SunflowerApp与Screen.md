# 01 · 导航骨架：SunflowerApp.kt 与 Screen.kt

## 角色定位
`compose/SunflowerApp.kt`（103 行）与 `compose/Screen.kt`（约 50 行）构成 App 的导航层：前者是 NavHost 容器（路由→屏幕的映射表），后者是路由的"类型安全目录"。全 App 三个目的地（主页/植物详情/画廊）的定义、参数声明、跳转与平台互操作（分享/外跳浏览器）都收在这两个文件里，是阅读所有 UI 代码前的必经一站。

## 内部结构
`Screen.kt:23` 用 sealed class + data object 定义路由基类：`Home("home")` 无参（`:27`）；`PlantDetail` 带 `plantDetail/{plantId}` 模式与 `navArgument("plantId") { type = NavType.StringType }`（`:29-33`），并提供 `createRoute(plantId)` 工厂拼接实参路由（`:35`）；`Gallery` 同构（`:38-43`，参数是 plantName）。sealed 的意义：`when(pages[index])` 分支编译期穷尽，加新路由漏改分支直接编译失败。`SunflowerApp.kt:35-40` 是入口 composable，`rememberNavController` 后交给 `SunFlowerNavHost`；`:47` `NavHost(startDestination = Screen.Home.route)` 逐条注册 `composable(route, arguments)` 块。

## 外部连接
导航层向上被 `GardenActivity.kt:35` 的 `setContent { SunflowerTheme { SunflowerApp() } }` 挂载；向下把 HomeScreen/PlantDetailsScreen/GalleryScreen 三个屏幕 composable 串成图。回调穿透设计值得注意：NavHost 不直接操作数据，而是把 `onPlantClick`/`onBackClick`/`onShareClick`/`onGalleryClick`/`onPhotoClick`/`onUpClick` 六个 lambda 从 NavHost 层一路传进屏幕内部——屏幕不知道 NavController 的存在，可独立 Preview。

## 数据流
跳转流：HomeScreen 点击植物 → `onPlantClick` → `SunflowerApp.kt:50-56` `navController.navigate(Screen.PlantDetail.createRoute(it.plantId))`；详情页点画廊 → `:68-74` 带 `plantName` 跳 Gallery。参数流入：PlantDetail/Gallery 从 `navArguments` 取字符串参数交给 `hiltViewModel` 的 SavedStateHandle（如 `GalleryViewModel.kt:40` `savedStateHandle["plantName"]`）。非导航出向流两条：`SunflowerApp.kt:96-103` `createShareIntent` 用 `ShareCompat.IntentBuilder.setText(shareText).setType("text/plain").createChooserIntent()` 发系统分享（flag 用 NEW_DOCUMENT|MULTIPLE_TASK 允许多实例）；画廊照片点击 → `:83-85` `Uri.parse(it.user.attributionUrl)` 走 `Intent(ACTION_VIEW)` 给浏览器——Unsplash 署名合规的落地。

## 设计决策
1. **字符串路由而非类型安全导航库**：这是 navigation-compose 2.6 时代的官方姿势；`createRoute` 工厂把"模式串+实参"的拼接收敛到一处，避免调用方手拼出错。
2. **Activity 强转取 Context**：`SunflowerApp.kt:46` `(LocalContext.current as Activity)`——明知强转不优雅，但分享/启动浏览器需要 Activity 而非 Context，单 Activity 架构下这是官方示例接受的妥协。
3. **平台互操作集中在导航层**：分享与外跳都写在 SunflowerApp 里而不是屏幕里，屏幕保持纯 Compose 可测。

## 新人提示
读导航先读 Screen.kt 再读 NavHost，顺序别反。想加第四个屏（如设置页）：先在 Screen 加 data object（带参数则加 navArguments + createRoute），再在 NavHost 注册 composable——编译器会因 sealed 穷尽性提醒你补全所有 `when` 分支。调试路由问题用 `navController.currentBackStackEntry` 断点；分享文本模板在 `values/strings.xml` 的 `share_text_plant`（带 %1$s 占位），改文案别改 Kotlin。
