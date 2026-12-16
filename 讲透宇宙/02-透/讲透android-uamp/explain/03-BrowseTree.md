# 03 · BrowseTree.kt——URL 编码 mediaId 的浏览树构建器

## 角色定位
`common/src/main/java/com/example/android/uamp/media/library/BrowseTree.kt`（163 行）把扁平的曲目列表组织成**可浏览的两层目录**：根 `/` → 类别节点（Recommended/Albums）→ 专辑节点 → 曲目。它是 `MusicService.onLoadChildren`（MusicService.kt:315）背后的查表结构——服务对外呈现的整个"媒体库形状"由这一个类决定。

## 内部结构
- 构造即全量建树：`init`（L78）先造根列表——Recommended/Albums 两个类别 `MediaMetadataCompat`（id 用 `UAMP_RECOMMENDED_ROOT`/`UAMP_ALBUMS_ROOT`，封面经 `RESOURCE_ROOT_URI`（L163）拼 `android.resource://com.example.android.uamp.next/drawable/` 指向 ic_recommended/ic_album 占位 vector，L84/L92），置 `FLAG_BROWSABLE` 后挂到 `mediaIdToChildren[UAMP_BROWSABLE_ROOT]`（L99）。
- 遍历曲目源（L100-118）：每首歌的专辑名 `urlEncoded` 成 albumMediaId（L101，扩展函数在 JavaLangExt.kt），专辑首次出现则 `buildAlbumRoot` 造专辑节点并入根列表；`trackNumber == 1L` 的首曲同时进 Recommended 类别（L108-113）；若 `mediaItem.id == recentMediaId`（构造参数，来自 PersistentStorage）则挂进 `__RECENT__` 根（L115-117）。
- 查询接口就一个：`operator fun get(mediaId)`（L125），Kotlin 操作符重载让 `browseTree[UAMP_BROWSABLE_ROOT]` 像数组一样取子列表。
- 三个根常量（文件尾）：`UAMP_BROWSABLE_ROOT = "/"`（L155）、`UAMP_RECENT_ROOT = "__RECENT__"`（L159）、`RESOURCE_ROOT_URI`（L163）；另有 `searchableByUnknownCaller = true`（L65）——允许不在白名单的客户端（如某些助手）使用搜索但不可浏览。

## 外部连接
上游：`MusicSource`（Iterable，实际是 JsonSource）提供曲目流；`PersistentStorage.loadRecentSong` 的结果作为 `recentMediaId` 传入。下游：MusicService 在 onCreate lazy 持有（MusicService.kt:118）并在 onLoadChildren（L329 `browseTree[parentMediaId]`）与 onGetRoot（L281 读 searchableByUnknownCaller、L294 选根）消费。

## 数据流
一次冷启动：JsonSource 下载解析完成 → MusicService 构建 BrowseTree（lazy 首次访问触发）→ init 遍历全曲目 → 三个根就位 → 客户端 onGetRoot 拿 `/` 或 `__RECENT__` → 每次点击 onLoadChildren 用 mediaId 查 map → 返回子列表（类别节点返回专辑、专辑节点返回曲目、`__RECENT__` 返回单元素最近播放列表）。树一旦建好不再刷新——数据静态样本的合理取舍。

## 设计决策
1. **mediaId 即路径**：专辑名 `urlEncoded` 而非自增 ID，好处是 onPrepareFromSearch/onPrepareFromMediaId 侧可从 ID 逆向定位专辑（配套 `containsCaseInsensitive` 搜索），坏处是专辑重名会互相吞并——样本曲库无重名，生产不可照抄。
2. **构造期全量建树**：没有增量更新接口，简单压倒灵活；目录动态变更需客户端重订阅，本样本不涉及。
3. **Recommended 用 trackNumber==1 近似**：没有真实推荐算法，取每专首曲充数，教学意图明确。
4. **占位封面走 resource URI**：类别节点的封面不打网络请求，`RESOURCE_ROOT_URI` 让 Auto/车机直接按资源 ID 取图。
5. **搜索对陌生调用方开放、浏览不开放**：searchableByUnknownCaller 单开关（L65）+ onGetRoot 鉴权组合出两级暴露面。

## 新人提示
- 树的形状改动（加"艺术家"层）只需扩 mediaIdToChildren 的键空间并配套常量，onLoadChildren 零改动——查表设计的红利。
- `urlEncoded` 是自定义扩展（JavaLangExt.kt），不是 `URLEncoder.encode`，语义是应用侧约定。
- `__RECENT__` 根只装**一首**最近歌（L116 `mutableListOf(mediaItem)`），不是播放历史队列。
- MusicService 里 BrowseTree 是 `by lazy`，若 JsonSource 失败 BrowseTree 仍是空树+STATE_ERROR，UI 表现为空列表加 NETWORK_FAILURE 事件，不会崩。
