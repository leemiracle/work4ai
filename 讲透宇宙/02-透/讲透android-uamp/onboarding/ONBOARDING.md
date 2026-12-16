# android/uamp 新人导航（ONBOARDING）

> Universal Android Music Player——Google 官方音频媒体应用样本。commit `9498d991`，图谱 242 节点/349 边/13 层/15 步 tour。所有行号锚均从源码核实。

## 1. 项目是什么

UAMP（uamp.next 世代）演示**一份代码服务七种形态**：手机/平板/Android Auto/Wear/TV/Google Cast/Assistant 行为一致的音频媒体播放器（`README.md` 定位声明，含官方弃用警告）。技术栈：Kotlin + ExoPlayer 2.11.7 + androidx.media + ViewModel/LiveData + 单 Activity 多 Fragment + 手工 DI。仓里没有一行音频解码代码——它教的是 **Android 媒体应用的标准接线方式**。

## 2. 模块与目录地图

- **app/**：手机端 UI。入口 `MainActivity.kt:34`，浏览列表 `fragments/MediaItemFragment.kt`、正在播放 `fragments/NowPlayingFragment.kt`、状态层 `viewmodels/` 三件套。
- **common/**：全形态共享层。核心 `media/MusicService.kt`（全仓心脏）、鉴权 `media/PackageValidator.kt`、通知 `media/UampNotificationManager.kt`、持久化 `media/PersistentStorage.kt`、UI 桥梁 `common/MusicServiceConnection.kt`、数据源 `media/library/` 四件套。
- **automotive/**：Android Automotive OS 车机壳，`AutomotiveMusicService.kt:55` 继承 MusicService 叠加登录门禁，外加整套登录流 fragment。
- 根目录：三模块 `settings.gradle`；版本集中在根 `build.gradle`（compileSdk 30/minSdk 19/Kotlin 1.3.72/ExoPlayer 2.11.7）。

## 3. 核心架构：一个服务，多个客户端

- **MusicService**（`MusicService.kt:93`，继承 `MediaBrowserServiceCompat`）在 `onCreate`（L168）搭六件套：MediaSession（L178）→ `sessionToken` 挂服务（L192）→ 通知管理器（L200）→ `MediaSessionConnector`（L214）+ Preparer/Navigator（L215-216）→ `switchToPlayer` 按投播状态选 CastPlayer/ExoPlayer（L218）→ `PackageValidator`（L224）。
- **客户端不直接碰服务内部**：UI 经 `MusicServiceConnection`（`MusicServiceConnection.kt:54`）包装 `MediaBrowserCompat`，`onConnected`（L110）里用 sessionToken 构造 `MediaControllerCompat`（L112）并挂观察者，把跨进程会话数据转成 LiveData。单例（companion L175），由 `InjectorUtils.provideMusicServiceConnection`（`InjectorUtils.kt:32`）注入各 ViewModel。
- 浏览协议三入口：`onGetRoot`（L267，鉴权+返回根 ID）、`onLoadChildren`（L315；RECENT 分支 L323）、`onSearch`（L354，语音搜索）。

## 4. 数据流：catalog.json 到屏幕

1. **JsonSource**（`JsonSource.kt:55`）下载 `catalog.json`，Gson 解析为 `JsonCatalog`（L179）/`JsonMusic`（L215）转 `MediaMetadataCompat`；`load()`（L69）推状态到 INITIALIZED/ERROR。
2. **MusicSource 抽象**（`MusicSource.kt:39`；`AbstractMusicSource` L90）：`state` setter（L92）到终态唤醒等待者；`whenReady`（L114）让服务挂起浏览应答直到数据就绪；`search`（L130）大小写不敏感过滤。唯一测试 `MusicSourceTest.kt` 覆盖 whenReady 两态与 search。
3. **BrowseTree**（`BrowseTree.kt:57`）在 `init`（L78）遍历曲目源：根 `"/"`（L155）下挂 Recommended/Albums 类别（封面走 `RESOURCE_ROOT_URI` L163），专辑名 `urlEncoded` 成 mediaId；`operator fun get`（L125）供 onLoadChildren 查表。
4. **UI 侧**：`MediaItemFragmentViewModel`（`MediaItemFragmentViewModel.kt:42`）经 `subscriptionCallback`（L60）把子节点映射成 `MediaItemData` 并观察会话状态刷行内播放图标；`MainActivityViewModel.rootMediaId`（L46）连接就绪触发首屏导航，`navigateToMediaItem`（L60，Event 防重放）驱动 `MainActivity.navigateToMediaItem`（`MainActivity.kt:102`）替换 fragment。
5. **封面代理**：`AlbumArtContentProvider.mapUri`（`AlbumArtContentProvider.kt:38`）把 HTTP 封面登记为 `content://` URI，`openFile`（L52）经 Glide 落缓存再回 fd——外部客户端无权直读应用缓存的解法。

## 5. 播放控制与通知

- `MediaSessionConnector` 转发命令给 Player；`UampPlaybackPreparer`（`MusicService.kt:470`）实现 onPrepareFromMediaId/Search（L493/L529）；`UampQueueNavigator`（L459）基于 Timeline 提供队列元数据。
- `PlayerEventListener`（L595）：播放中刷通知（L601），PAUSED/ENDED 隐藏通知停前台（L620）；`onPlayerError`（L639）按错误码弹 Toast。下载失败经会话事件 `NETWORK_FAILURE`（常量 L658）到 UI 的 networkError LiveData，浏览列表切断网红。
- **UampNotificationManager**（`UampNotificationManager.kt:44`）包装 ExoPlayer `PlayerNotificationManager`，入口 `showNotificationForPlayer`（L78）；**PersistentStorage**（`PersistentStorage.kt:52/76`）以 SharedPreferences 在 IO 协程存取最近歌曲供重启恢复。

## 6. 多形态扩展面

- **鉴权**：`PackageValidator.isKnownCaller`（`PackageValidator.kt:77`）在 onGetRoot 拦陌生调用方；白名单 `allowed_media_browser_callers.xml`（116 行）以 v1（L265）/v2（L279）两种标签收录 Auto(Gearhead)/Wear/Assistant 包名+签名 SHA-256，平台签名直接放行；`logUnknownCaller`（L155）打印可粘贴的 v2 标签供自查。
- **Cast**：`UampCastOptionsProvider` 用默认 Media Receiver 并关闭 Cast 自管 session/通知；`CastMediaItemConverter` 转换 MediaItem→MediaQueueItem；投播可用性变化触发 `switchToPlayer`（L398）切换播放器。
- **Automotive**：`requireLogin`（`AutomotiveMusicService.kt:101`）把会话置为 `ERROR_CODE_AUTHENTICATION_EXPIRED` 并附拉起登录页的 PendingIntent（登录态 `isAuthenticated` L91 读 USER_TOKEN，键 L183）；onCreate、登录失败与 LOGOUT 三处上锁（L66/L159/L171）；命令 LOGIN/LOGOUT（常量 L35/L38，`AutomotiveCommandReceiver` 分发 L141-142）经 `MusicServiceConnection.sendCommand`（`MusicServiceConnection.kt:89`）传输。登录流由 `SignInLandingPageFragment`（`SignInLandingPageFragment.kt:59`）四个编译期开关（L50-53）组合 Google/PIN/QR/账号密码，带 h900dp 大屏变体。

## 7. 测试与构建

全仓仅 1 个真测试：`MusicSourceTest.kt`（162 行 6 用例）。automotive 的 ExampleUnitTest/ExampleInstrumentedTest 是模板占位（期望包名不符勘误）。CI：`.github/workflows/android.yml` 经 `.github/scripts/gradlew_recursive.sh` 递归 `assembleDebug` 并 zip 上传；`copy-branch.yml` 把 main 合回 master。

## 8. 新人上手与易错点

1. **读码顺序**：docs/FullGuide.md → MusicService.onCreate → MusicServiceConnection → BrowseTree → 任一 ViewModel。
2. **换歌单**：只改 `MusicService.kt` 的 `remoteJsonSource` URI（L124-125；FAQs.md 唯一主题）。
3. **两个 root 别混**：`/`（浏览根）与 `__RECENT__`（最近播放根）并列（`BrowseTree.kt:155/159`），Auto 的 `EXTRA_RECENT` hint 在 onGetRoot（L293）分流。
4. **Live subtree**：onLoadChildren 只在订阅时回调一次，目录变更需客户端重订阅（本样本未演示）。
5. **Play Services**：Cast 与 Google 登录都依赖它，`checkPlayServices` 失败静默降级（`SignInLandingPageFragment.kt:186`）。
6. **弃用世代**：MediaBrowserCompat/ExoPlayer 2.x 均被 media3 取代，学接线思想可以，抄 API 不行。
7. **图谱使用**：13 层自底向上（L01 构建→L13 车机资源），tour 15 步为推荐阅读路径；explain/ 六篇覆盖 MusicService、MusicServiceConnection、BrowseTree、PackageValidator、NowPlayingFragmentViewModel、AutomotiveMusicService。
