# 02 · 主页双页签：HomeScreen.kt

## 角色定位
`compose/home/HomeScreen.kt`（205 行）是 App 的 startDestination：一个可横滑的双页签容器，左页"我的花园"右页"植物目录"，顶部 CenterAlignedTopAppBar 带条件显示的过滤按钮。它示范了 2023 后官方推荐的页签形态——`HorizontalPager + TabRow` 组合（View 时代 TabLayout+ViewPager2 的 Compose 等价物），以及顶栏随滚动收起的 enterAlways 行为。

## 内部结构
四个 composable 分层清晰：`HomeScreen`（`:69-96`）搭 Scaffold 骨架——`:77` `TopAppBarDefaults.enterAlwaysScrollBehavior()` 造滚动行为，`:80` `nestedScroll(scrollBehavior.nestedScrollConnection)` 接线，`:82-87` 顶栏 slot 引 `HomeTopAppBar`；`HomePagerScreen`（`:99-159`）是内容主体——`:110-128` TabRow 渲染页签（标题 stringResource + 图标 painterResource），`:131-157` HorizontalPager 按 `pages[index]` when 分发到 GardenScreen 或 PlantListScreen；`HomeTopAppBar`（`:162-191`）私有顶栏；`HomeScreenPreview`（`:194-205`）Preview。数据核心 `SunflowerPage` 枚举（`:60-66`）把每页的 `@StringRes` 标题与 `@DrawableRes` 图标绑成一个值。

## 外部连接
向上：被 `SunflowerApp.kt:48-57` 的 NavHost 注册为 home 路由，注入 `onPlantClick`。向下：`GardenScreen`（空态"添加植物"按钮 → `:140-143` `pagerState.scrollToPage(PLANT_LIST.ordinal)` 程序化翻页）与 `PlantListScreen`（点击植物上抛）。数据侧只注入一个 `PlantListViewModel`（`:73` `hiltViewModel()` 默认参），过滤按钮点击 → `:84` `viewModel.updateData()`。资源依赖四枚 drawable：两枚页签激活图标（ic_my_garden_active/ic_plant_list_active，`:64-65` 枚举里绑定）与过滤按钮 ic_filter_list_24dp（`:181`）。

## 数据流
UI 事件流两条：①页签切换——TabRow onClick → `:117` `coroutineScope.launch { pagerState.animateScrollToPage(index) }`（动画滑动），或用户直接横滑由 PagerState 自己驱动；②过滤——仅当 `pagerState.currentPage == PLANT_LIST.ordinal`（`:178`）显示按钮，点击 → `updateData()` → `PlantListViewModel.kt:89` 切换 growZone 状态。状态回读单一方向：TabRow selectedTabIndex 读 `pagerState.currentPage`，顶栏过滤器可见性也读它——PagerState 是本文件唯一状态源，无自建 state。

## 设计决策
1. **Pager 而非直接切屏**：保留"滑一半偷看下一页"的手势语义，代价是两页同时组合（可加 `beyondViewportPageCount` 调优），教学仓选择体验优先。
2. **过滤器按钮条件渲染而非两套顶栏**：`:178-187` 一行 if 搞定，比给 GardenScreen 配无按钮顶栏的方案省一个 composable；副作用是过滤语义绑定在"目录页"这一隐含约定上。
3. **pages 作为可注入参数**（`:74` `pages: Array<SunflowerPage> = SunflowerPage.values()`）：Preview 与测试可传子集，是可测性小技巧。
4. **animateScrollToPage vs scrollToPage**：页签点击用动画（`:117`），空态跳转用瞬切（`:142`）——后者语义是"带用户去找内容"而非"用户主动浏览"。

## 新人提示
改页签顺序只动 `SunflowerPage` 枚举声明序（MY_GARDEN 在前 = 启动默认页）。HorizontalPager 的 `pageCount = { pages.size }`（`:76`）是 lambda 版 API，传 int 的旧版已废弃。顶栏收起行为依赖内容真的会滚动——GardenScreen 空态时 enterAlways 不触发属预期。Preview 需要真 ViewModel 默认参，本地跑 `HomeScreenPreview` 若遇到 hViewModel 报错，看 `:74` pages 参数已把依赖隔离，直接抄这个模式。
