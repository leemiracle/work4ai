# 02 · ForYou 与单向数据流——UDF 的教科书范本

## 一、角色定位

`feature/foryou/impl` 的 `ForYouViewModel`（`ForYouViewModel.kt:47`）是 Google 官方对"单向数据流（UDF）+ 状态提升"最标准的示范：**ViewModel 只暴露不可变的 `StateFlow`（状态向下），UI 事件只以方法调用形式向上（事件向上），两者永不交叉**。它同时是新人的"精读样本"——四个状态流、五个事件方法、一个 Assisted Factory，浓缩了本仓整个 presentation 层的写法约定。

状态源头在数据层：`UserNewsResourceRepository`（接口在 `UserNewsResourceRepository.kt:25`）把新闻流和用户偏好流**合并**成带用户态的新闻视图模型 `UserNewsResource`。这里有一个本仓最重要的甄别点：**接口的绑定实现是 `CompositeUserNewsResourceRepository`，不是某个 `OfflineFirstUserNewsResourceRepository`**——Hilt 绑定见 `UserNewsResourceRepositoryModule.kt:29-32`（`@Binds` 把 `CompositeUserNewsResourceRepository` 映射到接口），全仓**不存在** OfflineFirst 前缀的 UserNewsResource 实现（News/Topics/UserData 三个 Repository 才有 OfflineFirst 实现，见第 03 篇）。按名字猜实现是读这层最常见的错。

## 二、内部结构

### ViewModel：四流五事件一工厂

四个状态流全部 `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), ...)`——5 秒宽限意味着屏幕退后台不久就停订阅，回来再重启上游，省电且状态留存：

- `feedState`（`ForYouViewModel.kt:90-97`）：`userNewsResourceRepository.observeAllForFollowedTopics()` 直接 `map(NewsFeedUiState::Success)`，初值 `Loading`——数据层永远是"成功态流"，**Loading/空态的语义划分在 UI 层完成**；
- `onboardingUiState`（L99-114）：`combine(shouldShowOnboarding, getFollowableTopics())`，`shouldShowOnboarding` 是 `userDataRepository.userData.map { !it.shouldHideOnboarding }`（L58-59）——偏好反查，一条 map 代替一个专用查询；
- `isSyncing`（L83-88）：`syncManager.isSyncing` 直通；
- `deepLinkedNewsResource`（L61-81）：深链专用的**可变状态流**，源头竟是 `savedStateHandle.getStateFlow`（L61-64）——初值取自 NavKey 参数 `key.linkedNewsResourceId`，之后 `flatMapLatest` 按是否为 id 切换到 `observeAll(NewsResourceQuery(filterNewsIds = setOf(id)))`（L65-75）。用 SavedStateHandle 而不是 MutableStateFlow，使深链目标在进程死亡后仍可恢复。

五个事件方法全部同一形状——`viewModelScope.launch { userDataRepository.setXxx(...) }`：`updateTopicSelection`（L116-120，onboarding 选题）、`updateNewsResourceSaved`（L122-126，收藏）、`setNewsResourceViewed`（L128-132）、`dismissOnboarding`（L147-151）、`onDeepLinkOpened`（L134-145，唯一复合方法：清 `savedStateHandle` 键 L136 + 打点 L138 + 标记已读 L140-143）。**ViewModel 里没有一行 UI 代码，也没有任何"读状态"方法——读只能订阅流**。

`@HiltViewModel(assistedFactory = ForYouViewModel.Factory::class)`（L47）+ `@AssistedInject`（L48）+ `@Assisted key: ForYouNavKey`（L55）：这是 Navigation 3 时代的新姿势——ViewModel 构造参数里混入"每屏不同"的 NavKey，由 `@AssistedFactory`（L153-158）的 `create(key)` 生成工厂，入口在 `ForYouEntryProvider.kt:32`（`hiltViewModel<ForYouViewModel, ForYouViewModel.Factory> { it.create(key) }`）。

### 合并模型：UserNewsResource

`UserNewsResource`（`UserNewsResource.kt:25-36`）主构造器是 `internal`（L25），对外只开合并构造器（L37-53）：`UserNewsResource(newsResource, userData)` 把两条独立领域流焊成一条视图流——`followableTopics` 的 `isFollowed = topic.id in userData.followedTopics`（L48）、`isSaved = id in userData.bookmarkedNewsResources`（L51）、`hasBeenViewed = id in userData.viewedNewsResources`（L52）。配套扩展 `mapToUserNewsResources`（L56-57）供列表级合并。`internal` 构造器保证**合并规则只能写在这一处**，feature 层无法绕过仓库自己拼装。

### 合并仓库：CompositeUserNewsResourceRepository

`CompositeUserNewsResourceRepository`（`CompositeUserNewsResourceRepository.kt:33`）是纯函数式的"流连接器"：

- `observeAll(query)`（L41-47）= `newsRepository.getNewsResources(query).combine(userDataRepository.userData) { ... mapToUserNewsResources }`——数据库新闻任何一行变化或用户偏好任何一位翻转，都触发全列表重发；
- `observeAllForFollowedTopics()`（L52-59）是教科书级的查询联动：`userData.map { it.followedTopics }.distinctUntilChanged()`（L53）先只盯关注集合本身，变化了才 `flatMapLatest` 重建新闻查询（L54），且空集合直接 `flowOf(emptyList())` 短路（L55-57）避免一次无意义 SQL；
- `observeAllBookmarked()`（L61-68）完全同构，只是键换成书签集合。

`distinctUntilChanged + flatMapLatest` 这个组合在本仓数据层反复出现——**参数即查询**的模式：用户态变→查询对象变→上游冷流整体换血。

## 三、外部连接

- **core/data**：注入 `UserDataRepository`（写路径四方法 `UserDataRepository.kt:39/44/49/69` 全是 suspend）与 `UserNewsResourceRepository`；**core/domain**：`GetFollowableTopicsUseCase`（`GetFollowableTopicsUseCase.kt:30`，`operator fun invoke` 让用例像函数一样调用，L37-46 同样是 `combine(userData, topics)` 出 `FollowableTopic` 列表）；
- **core/analytics**：`logNewsDeepLinkOpen` 扩展函数（`ForYouViewModel.kt:161-172`）构造 `AnalyticsEvent(type = "news_deep_link_opened", ...)`；
- **core/ui**：`NewsFeedUiState` 密封类（Loading/Success）是跨 feature 共享的 UI 状态词汇；
- **core/notifications**：`DEEP_LINK_NEWS_RESOURCE_ID_KEY`（L30、L62）同时用作 SavedStateHandle 键和 analytics 参数键，通知→深链→阅读标记一条线贯通；
- **UI 侧消费**（`ForYouScreen.kt:113-116`）：四个 `by viewModel.xxx.collectAsStateWithLifecycle()` 一次性收集；事件全部方法引用下传（L120、L127、L129、L131），例如 `onNewsResourceViewed = { viewModel.setNewsResourceViewed(it, true) }`。

## 四、数据流

以"用户在 onboarding 勾选一个话题"为例走一遍闭环：UI 复选框 → `onTopicCheckedChanged = viewModel::updateTopicSelection`（`ForYouScreen.kt:127`）→ `updateTopicSelection`（`ForYouViewModel.kt:116-120`）→ `userDataRepository.setTopicIdFollowed`（suspend 写 DataStore）→ `userData` 流发出新 UserData → **三条流同时响应**：①`CompositeUserNewsResourceRepository.observeAllForFollowedTopics` 的 `distinctUntilChanged` 放行 → `flatMapLatest` 重建查询 → `feedState` 发新列表；②`onboardingUiState` 无关但 `GetFollowableTopicsUseCase` 的 combine 也重发（isFollowed 变 true）；③书签 Tab 若在订阅中同样经 `observeAllBookmarked` 重算。**一次写动作沿流网络扇出，UI 无需任何手动刷新**——这就是 UDF 的"数据流即控制流"。

首帧节奏由 `ForYouScreen.kt:148-152` 控制：`ReportDrawnWhen { !isSyncing && !isOnboardingLoading && !isFeedLoading }` 告诉系统"三态齐稳才算绘制完成"，配合 SplashScreen（`MainActivity.kt:143`）形成冷启动链。

## 五、设计决策

1. **合并放仓库而非 ViewModel**：`UserNewsResource` 的 join 逻辑在 core/data 而不是 feature——Bookmarks/搜索/ForYou 三个 feature 复用同一合并语义（`NiaAppState.kt:93-105` 的未读徽标也直接消费 `observeAllForFollowedTopics`）。
2. **OfflineFirst 家族有意缺席**：Composite 不持有任何本地存储——它是纯内存流路由器，离线能力由其上游（OfflineFirstNewsRepository 的 Room 流 + OfflineFirstUserDataRepository 的 DataStore 流）提供。**"OfflineFirst"修饰的是数据来源，不是视图合并**。
3. **WhileSubscribed(5_000) 而非 Eagerly**：所有流共享这个策略，切后台超 5 秒停上游；`initialValue` 保证重订阅瞬间 UI 有旧值不闪白。
4. **深链状态进 SavedStateHandle**：`deepLinkedNewsResource` 是 ViewModel 里唯一的"可变"状态，选 SavedStateHandle 换取进程死亡恢复（L61-64），并在消费后手动清键（L136）——可变状态越少越好，且必须可恢复。
5. **用例层克制**：只有 `GetFollowableTopicsUseCase` 一个真用例；follow/unfollow 这类"转发即用例"的操作直接调仓库，不为对称性硬造 UseCase 类。

## 六、新人提示

- **先读 `ForYouViewModelTest`**（`feature/foryou/impl/src/test/.../ForYouViewModelTest.kt`）：官方演示了如何用 `TestDispatcher`+`runTest`+`first()` 断言 StateFlow，是给 ViewModel 写测试的模板。
- 写新 ViewModel 时照抄本文件骨架：`@HiltViewModel(assistedFactory=...)`、状态全 `stateIn(WhileSubscribed(5_000))`、事件全 `viewModelScope.launch`；**不要**在 ViewModel 持有 MutableStateFlow 除非有深链这类恢复需求。
- 找"为什么我的列表没刷新"时记住：feedState 刷新 = Room 流变化（sync 写库）或 userData 变化（自己写），**两路都不动就不刷新**——先看 sync 状态（`isSyncing`）再看查询过滤条件（`NewsResourceQuery` 的构造点）。
- `hasBeenViewed` 只在 `onDeepLinkOpened`（L140-143）和 UI 曝光回调（`ForYouScreen.kt:131`）置 true；徽标逻辑消费它（第 01 篇 `NiaAppState.kt:97-98`），改"已读"判定时两处消费端都要核对。
- 图谱统计的 `tested_by` 边显示本链路测试最厚：`ForYouViewModelTest`/`ForYouScreenScreenshotTests`/`CompositeUserNewsResourceRepositoryTest`/`UserNewsResourceTest` 四层各测一段——改合并逻辑（`UserNewsResource.kt:37-53`）时四个测试文件都会被点名。
