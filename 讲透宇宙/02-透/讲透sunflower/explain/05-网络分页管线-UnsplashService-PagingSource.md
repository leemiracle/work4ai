# 05 · 网络分页管线：UnsplashService + UnsplashPagingSource + UnsplashRepository

## 角色定位
三个文件构成画廊功能的完整网络管线：`api/UnsplashService.kt`（59 行）是 Retrofit+Moshi 声明式接口；`data/UnsplashPagingSource.kt`（54 行）实现 Paging 3 的 `PagingSource` 分页协议；`data/UnsplashRepository.kt`（约 40 行）用 `Pager` 把两者包装成 Flow。这是官方"Paging 3 + Retrofit 挂起函数"标准配方的最短完整实现，适合整段抄走。

## 内部结构
UnsplashService：`:35-39` `suspend fun searchPhotos(query, page, perPage, @Query("client_id") clientId: String = BuildConfig.UNSPLASH_ACCESS_KEY)` 返回 `UnsplashSearchResponse`；companion 里 `:43` `BASE_URL = "https://api.unsplash.com/"`、`:45-55` `create()` 构造 `Retrofit.Builder().baseUrl().addConverterFactory(MoshiConverterFactory.create()).build()`。PagingSource：`:23` `UNSPLASH_STARTING_PAGE_INDEX = 1`；`load()`（`:30-43`）——`:31` `params.key ?: STARTING_PAGE_INDEX` 兜底首页，`:33-34` 调 `service.searchPhotos(query, page, params.loadSize)`，`:35-39` 组 `LoadResult.Page(data, prevKey, nextKey)`：prevKey 首页置 null（`:37`），nextKey 到 `response.totalPages` 截断（`:38`），异常 `:40-42` 捕获为 `LoadResult.Error`；`getRefreshKey()`（`:45-53`）取 `state.anchorPosition` 对应页的 prevKey，注释解释了 initialLoadSize 跨页对齐刷新的细节。Repository：`:29-32` `Pager(config = PagingConfig(enablePlaceholders = false, pageSize = NETWORK_PAGE_SIZE), pagingSourceFactory = { UnsplashPagingSource(service, query) }).flow`。Moshi 模型四个数据类：UnsplashPhoto/UnsplashPhotoUrls/UnsplashUser/UnsplashSearchResponse（results + totalPages）。

## 外部连接
凭据链横跨构建系统：`app/build.gradle.kts:38` `buildConfigField("String", "UNSPLASH_ACCESS_KEY", ...)` ← `app/build.gradle.kts:165-167` `getUnsplashAccess()` 读 gradle property `unsplash_access_key`（无则 null → 字面量 "null"）→ 服务默认参数消费 → `PlantDetailViewModel.kt:69` `hasValidUnsplashKey()` 反向判断。注入侧 `di/NetworkModule.kt:30-34` `@Singleton @Provides` 供 `UnsplashService.create()`。消费端 `GalleryViewModel.kt:40-54`：SavedStateHandle 取 plantName 作 query，`MutableStateFlow<PagingData<UnsplashPhoto>?>` + `filterNotNull()` 暴露流，`refreshData()` 里 `repository.getSearchResultStream(query).cachedIn(viewModelScope).first()`；UI 侧 GalleryScreen 以 LazyVerticalGrid + collectAsLazyPagingItems 消费。

## 数据流
下拉触发流：LazyVerticalGrid 滚动近底 → Paging runtime 调 `load(LoadParams.Refresh(key=getRefreshKey(state)))` → 上一锚点页的 prevKey → 请求该页 → 新 Page 插入；翻页流：`load(LoadParams.Append(key=lastPage.nextKey))` → page+1 请求；结束流：nextKey=null（页码 == totalPages）→ `LoadResult.Page(..., nextKey = null)` → Paging 声明 endOfPaginationReached。错误流：Retrofit 抛异常 → `LoadResult.Error` → LazyPagingItems.loadState.refresh/error 供 UI 展示重试。每页大小由 PagingConfig.pageSize（NETWORK_PAGE_SIZE）与 loadSize 倍数机制协同——首次 load 是 pageSize 的 3 倍（Paging 3 默认 initialLoadSize），`per_page` 传的是 `params.loadSize` 而非 pageSize，这是新手最常困惑的点。

## 设计决策
1. **key 用页码 Int 而非 continuation token**：Unsplash API 是页码式，`PagingSource<Int, UnsplashPhoto>` 的 Key 泛型选 Int 即可；若换 cursor 式 API（如 GraphQL）Key 泛型换 String，结构不变——泛型把分页协议抽象掉了。
2. **getRefreshKey 回退 prevKey 而非精确页**：注释（`:46-50`）解释 initialLoadSize 跨多页，从锚点前页加载天然居中且避免立刻 prepend——比"重新算 anchor 所在页"更稳。
3. **enablePlaceholders = false**：图片列表无需 null 占位闪烁，列表项少时关闭更省事。
4. **Repository 无缓存层**：教学仓明示"Paging + Room 远程中介请看 PagingWithNetworkSample"，此仓只演网络侧最短路径。
5. **key 缺省值设计**：clientId 有默认值意味着调用方（PagingSource）不用管凭据——但换 key 需重装/重编译，教学取舍。

## 新人提示
跑通画廊先在 `gradle.properties` 加 `unsplash_access_key=...`（Unsplash 开发者后台免费申请），无 key 不报错、入口静默消失，别当 bug 查。改每页数量调 UnsplashRepository 的 NETWORK_PAGE_SIZE（定义于文件顶部 const），注意 initialLoadSize 默认 3 倍首载。LoadResult.Error 不会自动重试——UI 层要消费 loadState.error 给重试按钮。写自己的分页抄本文件时最易漏 getRefreshKey 的注释细节：删掉它刷新会跳页。测试参考 GalleryViewModel 的 `cachedIn(viewModelScope)`——忘了 cachedIn 每次重组都新建流，是 Paging 3 头号新手坑。
