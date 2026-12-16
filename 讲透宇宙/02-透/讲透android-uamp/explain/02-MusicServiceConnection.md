# 02 · MusicServiceConnection.kt——UI 与服务的跨进程桥梁

## 角色定位
`common/src/main/java/com/example/android/uamp/common/MusicServiceConnection.kt`（197 行）是 UI 进程侧访问 MusicService 的**唯一通道**：包装 `MediaBrowserCompat` 的连接生命周期，连接成功后构造 `MediaControllerCompat`，并把跨进程的会话数据（连接状态/播放状态/元数据/网络失败）翻译成 LiveData 供 ViewModel 观察。全 app 不允许直接 new MediaBrowser——DI 入口 `InjectorUtils.provideMusicServiceConnection`（InjectorUtils.kt:32）保证全进程单例。

## 内部结构
- 双 LiveData 门面：`isConnected`（L55）与 `networkFailure`（L57 附近），加 `rootMediaId`（L60，`get() = mediaBrowser.root`）、`playbackState`/`nowPlaying` 两个会话数据 LiveData。
- 订阅代理：`subscribe(parentId, callback)`（L78）/`unsubscribe`（L82）原样转发 MediaBrowserCompat。
- 命令通道：`sendCommand`（L86 简版 / L89 带回调版）——`mediaController.sendCommand` 配 `ResultReceiver(Handler())`，把 LOGIN/LOGOUT/SEEK_TO 这类自定义命令发往服务侧 `MusicService.onCustomCommand`；未连接时返回 false（L93 的 `if (mediaBrowser.isConnected)`）。
- 内部类 `MediaBrowserConnectionCallback`（L174 附近声明，实现在其后）：`onConnected`（L110）里 `MediaControllerCompat(context, mediaBrowser.sessionToken)`（L112）并 `registerCallback` 挂 `onPlaybackStateChanged`（L136）/`onMetadataChanged`（L140）两个观察者翻译进 LiveData；`onConnectionSuspended` 时把 isConnected 置回 false 并通知挂起的订阅（L171）。
- 单例：companion object（L175）`@Volatile instance` + 双检锁 `getInstance`（L180 附近），DCL 完整写法。

## 外部连接
上游消费者：三个 ViewModel（MainActivity/MediaItemFragment/NowPlayingFragment）与 Automotive 的 SignInActivityViewModel（LOGIN 命令即经 sendCommand 发出）；服务端契约方是 MusicService——浏览走 subscribe/onChildrenLoaded，命令走 MediaController.sendCommand ↔ onCustomCommand。`InjectorUtils` 用 `MusicServiceConnection.getInstance(context, ComponentName(context, MusicService::class.java))` 指名绑定服务类。

## 数据流
连接期：ViewModel 构造时拿到 connection → MediaBrowserCompat.connect() 异步发起 → 服务 onGetRoot 放行 → onConnected 回调（主线程）→ MediaControllerCompat 建立 → isConnected=true → `MainActivityViewModel.rootMediaId`（MainActivityViewModel.kt:46-49）map 出根 ID 触发首屏导航。数据期：服务侧 playbackState/metadata 每次变更 → registerCallback 的两个观察者 → LiveData → `observeForever` 的 ViewModel 合成 UI 状态。命令期：UI 事件 → sendCommand → 服务 onCustomCommand 分发 → ResultReceiver 回传结果码。

## 设计决策
1. **连接回调是建 Controller 的唯一地点**（类注释 L44 明说）：sessionToken 只有连上后才拿得到，提前构造必炸。
2. **观察者用 LiveData 而非直接回调**：配置旋转/fragment 重建下自动重订阅，配合 ViewModel 天然防泄漏。
3. **DCL 单例而非注入框架**：样本刻意零依赖 DI 框架，用 `object InjectorUtils` 手工装配，可读性优先。
4. **命令带 ResultReceiver**：自定义命令跨进程无返回值，借 ResultReceiver 把服务侧执行结果送回 UI（Automotive 登录错误提示即走此路）。

## 新人提示
- `subscribe` 只是转发，真正的 `onChildrenLoaded` 回调在调用方（MediaItemFragmentViewModel.kt:60 的 subscriptionCallback）实现，别在这找列表逻辑。
- `isConnected` 是 LiveData 不是属性直读——初始值 false，观察才有时序保证。
- networkFailure 经 `MusicService` 的 `sendSessionEvent(NETWORK_FAILURE)`（MusicService.kt:334/L658）到达 `onSessionEvent`，这条链是字符串对齐的，重命名要两边同步。
- 未连接时 sendCommand 静默返回 false，调用方（如登录按钮）不做提示就是"点了没反应"，Automotive 样本未处理这个边界。
